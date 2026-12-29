# Bausatz Amsterdam (Benelux, deutsche Nord- und Ostseeküste, Dänemark). Drei Teile-Bilder, acht Spielarten; je Teile-Bild ein Netz (amsterdam.glb, amsterdam_neu.glb, amsterdam_hanse.glb), die anderen Spielarten verweisen darauf:
#   amsterdam            Grachtenhäuser: schmal und hoch, dunkler oder gestrichener Ziegel, große weiße Schiebefenster fast bündig in der Mauer und dicht an dicht, nach oben immer niedriger, Rollschicht über jedem Fenster,
#                        Treppen-, Hals-, Glocken-, Tuit- und Lijstgiebel, an zwei von drei Häusern mit Hebebalken, Freitreppe mit Eisengeländer, Kellerfenster, dunkelgrüne Türen
#   amsterdam_laden      dieselben Häuser an der Ladenstraße: ebenerdig, unten Ladenfronten aus Holz mit Schildband und niederländischen Ladenschildern
#   amsterdam_lager      Speicher (Pakhuizen, Hamburger Speicherstadt): breite Felder, kleine Bogenfenster, in der Mitte je Geschoss eine Ladeluke mit Klappläden
#   amsterdam_hanse      Lübeck, Stralsund, Wismar: Backsteingiebel mit hohen Staffeln und Blendnischen (rund oder spitz), dunkel glasierte Schichten, großes Rundbogenportal; daneben geschlämmte Häuser und breite Schweifgiebel aus weißem Putz
#   amsterdam_bruegge    Brügge, Gent, Antwerpen: Treppengiebel mit vielen kleinen Stufen, gelber und roter Backstein, Fenster in flachen Bogennischen, die durch mehrere Geschosse laufen, Steinkreuze; dazwischen helle Traufhäuser
#   amsterdam_neu        Backstein-Zeilen von 1900 bis 1935 (Amsterdamer Schule, Hamburg, Bremen): breite dreiteilige Fenster mit Oberlichtern, Erker, Kastenrinne, Gauben
#   amsterdam_nord       Dänemark und die Küstenstädte: Putz in kräftigen Farben oder gelber und roter Ziegel, bündige Sprossenfenster, steiles rotes Ziegeldach zur Straße
#   amsterdam_nord_laden dasselbe an der Einkaufsstraße: große Schaufenster in der Putzwand, dänische Ladenschilder
# Aufruf: blender -b --factory-startup -P amsterdam.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_SATZ=a, b oder c: nur das eine Teile-Bild (a = Grachtenhäuser, b = neu und nord, c = Hanse und Brügge). RAMPE_ROH=1: nichts backen, nur die Formen rendern (<Vorschaubild>-<satz>-<n>.png)
# RAMPE_REGELN=1: nicht backen, nur Regeln und Teilelisten der Spielarten neu schreiben (Sekunden statt einer Stunde)
import ast, math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import rampe
from rampe import Bausatz, Knoten as Stoff, argumente, bogen, lade, halb, nach_srgb, von_srgb, schreibe

R = math.radians
a = argumente()
LIB, AUS = a[0], a[1]
BILD = a[2] if len(a) > 2 else None
SATZ = os.environ.get('RAMPE_SATZ', 'abc')
ROH = bool(os.environ.get('RAMPE_ROH'))
REGELN = bool(os.environ.get('RAMPE_REGELN'))   # nur die Regeln und Teilelisten der Spielarten neu schreiben; Bilder und Netze bleiben (braucht <satz>.alle.json vom letzten Backen)

ZIEGEL, ZBREIT = 'waal', 1.5             # dunkler Klinker; 23 Schichten auf 1,5 m: das schmale Waalformat
KLOSTER, KBREIT = 'kloster', 2.0         # großer roter Backstein der Hansestädte und Flanderns
HELL = .60                               # Helligkeit, auf die alle Wandbilder farblos gestellt werden: die Hausfarbe kommt von der Seite
DACHHELL = .55                           # Helligkeit der farblosen Dachpfannen
ROTDACH, GRAUDACH = ['#dc9482', '#cb8773', '#bd7d6b', '#d6987f'], ['#8d8984', '#77746f', '#98918a']      # Pfannen naturrot oder blaugrau gedämpft (gemessen an Fotos von Herengracht: Sättigung 38 %)
TL, KB = .05, .075                       # Tiefe der Laibung (die Fenster sitzen fast bündig), Breite des Blockrahmens


# ---------- Eigene Texturen: gerechnet, abgelegt wie die Sätze der Sammlung ----------
EIGEN = os.path.join(os.path.dirname(os.path.abspath(AUS).rstrip('/\\')), 'tex')
HERKUNFT = {'waal': 'brick_wall_10', 'kloster': 'Bricks085', 'daenisch': 'Bricks105', 'zeile': 'Bricks101', 'hohlpfanne': None}      # eigener Satz: Foto, aus dem Umriss, Korn und Relief stammen, None = ganz gerechnet
FERTIG = set()


def weich(b, r):
    """Weichzeichnen auf einer Kachel: läuft über den Rand herum"""
    n = b.shape[0]
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing='ij')
    return np.real(np.fft.ifft2(np.fft.fft2(b) * np.exp(-2 * (np.pi * r) ** 2 * (fx * fx + fy * fy))))


def wolken(z, n, r):
    """Kachelbares Rauschen: Mittel 0, Streuung 1, r = Weichheit in Bildpunkten"""
    b = weich(z.standard_normal((n, n)), r)
    return (b - b.mean()) / b.std()


def nummern(maske):
    """Nummeriert die zusammenhängenden Flächen einer kachelbaren Maske: jeder Stein bekommt eine eigene Zahl, 0 = Fuge"""
    l = np.where(maske, np.arange(1, maske.size + 1).reshape(maske.shape), 0)
    while True:
        m = l
        for ax in (0, 1):
            for r in (1, -1):
                m = np.maximum(m, np.where(maske, np.roll(m, r, ax), 0))
        if (m == l).all():
            return l
        l = m


def mauerwerk(lin, disp, art, fuge=.82, streu=.24, brand=.07, korn=.6, stich=.05, saat=5):
    """Neue Farben für ein Ziegelfoto, das selbst nur noch Umriss und Korn gibt: jeder Stein bekommt seinen eigenen Brand (streu: wie verschieden sie sind, brand: Anteil fast schwarzer, stich: Farbstich rot oder grau),
    die Fuge das `fuge`-fache der mittleren Helligkeit. Im Foto von brick_wall_10 waren die Steine schwarz und die Fugen hell: aufgehellt gab das ein weißes Netz, das ab zehn Metern als schräge Schraffur flimmerte.
    Fast farblos, die Hausfarbe kommt von der Seite"""
    n = disp.shape[0]
    z = np.random.default_rng(saat)
    g = lin.mean(2)
    if art == 'farbe':       # Steine satt oder sehr dunkel, Fugen grau
        satt = (lin[:, :, 0] - lin[:, :, 2]) / np.maximum(lin.max(2), .01)
        s = weich(np.maximum((satt - .46) / .2, (.10 - g) / .05), 1.2)
    else:                    # Steine stehen vor
        s = weich((disp - weich(disp, n * .02)) / .06, 1.) + .45
    m = np.clip(s, 0, 1)
    kern = weich(m, 1.5) > .80
    l = nummern(kern)
    for _ in range(9):       # die Nummern wachsen bis in die Fuge hinein
        w = np.maximum.reduce([np.roll(l, r, ax) for ax in (0, 1) for r in (1, -1)])
        l = np.where(l == 0, w, l)
    zahl, wo = np.unique(l, return_inverse=True)
    wo = wo.reshape(l.shape)
    k = len(zahl)
    ton = np.exp(np.clip(z.normal(0, streu, k), -2 * streu, 2 * streu))
    ton = np.where(z.random(k) < brand, ton * z.uniform(.42, .62, k), ton)
    warm = z.normal(0, stich, k)
    ton[0], warm[0] = 1, 0
    fein = np.clip(g / np.maximum(weich(g, 9), .004), .5, 1.7) ** korn
    c = (ton[wo] * fein)[:, :, None] * np.stack([1 + warm[wo], np.ones((n, n)), 1 - 1.1 * warm[wo]], 2)
    f = fuge * (1 + .05 * wolken(z, n, 1.2) + .07 * wolken(z, n, 14))
    c = c * m[:, :, None] + f[:, :, None] * (1 - m[:, :, None]) * np.array([1.01, 1., .97])
    c = c * (1 + .06 * wolken(z, n, 26))[:, :, None]
    return c / c.mean(), k


def ausrichten(h, m):
    """Normalenbild aus einer Höhenkarte (Meter), m = Meter je Bildpunkt"""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * m), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m)
    nn = np.stack([-gx, -gy, np.ones_like(gx)], 2)
    return nn / np.linalg.norm(nn, axis=2, keepdims=True) * .5 + .5


def ablegen(tex, **karten):
    os.makedirs(os.path.join(EIGEN, tex), exist_ok=True)
    for karte, b in karten.items():
        b = np.asarray(b, np.float32)
        schreibe(os.path.join(EIGEN, tex, karte + '.png'), b if b.ndim == 3 else np.repeat(b[:, :, None], 3, 2))


def eigene(K):
    """Rechnet die eigenen Texturen (einmal je Aufruf) und lässt den Bausatz sie finden"""
    tex0 = K._tex

    def tex(name, karte):
        if name not in HERKUNFT:
            return tex0(name, karte)
        if HERKUNFT[name]:
            tex0(HERKUNFT[name], 'color')       # Quellenangabe des Fotos
        p = os.path.join(EIGEN, name, karte + '.png')
        return p if os.path.exists(p) else None
    K._tex = tex
    if FERTIG or REGELN:
        return
    FERTIG.add(1)

    def foto(name, karte, stapel):
        x = lade(tex0(name, karte), 1024, karte != 'color')[:, :, :3]
        return np.concatenate([x.reshape(512, 2, 1024, 3).mean(1)] * 2, 0) if stapel else x      # Fotos, die doppelt so breit wie hoch sind, zweimal übereinander: so behalten die Ziegel ihre Verhältnisse
    for name, stapel, art, kw in (('waal', 0, 'relief', dict(fuge=.80, streu=.27, stich=.035)), ('kloster', 1, 'farbe', dict(fuge=1.02, streu=.23, stich=.035, brand=.05)),
                                  ('daenisch', 1, 'relief', dict(fuge=.88, streu=.11, brand=0, korn=.3, stich=.015)), ('zeile', 0, 'farbe', dict(fuge=.86, streu=.22, stich=.03, brand=.05))):
        f = HERKUNFT[name]
        c, k = mauerwerk(von_srgb(foto(f, 'color', stapel)).astype(np.float64), foto(f, 'disp', stapel)[:, :, 0].astype(np.float64), art, **kw)
        print('Mauerwerk', name, k, 'Steine')
        ablegen(name, color=nach_srgb(np.clip(c * .40, 0, 1)), **{q: foto(f, q, stapel) for q in ('normal', 'ao', 'rough', 'disp') if tex0(f, q)})
    # Hohlpfannen: dieselbe gerechnete Kachel wie im Bausatz Fachwerk (eine liegende S-Welle je Pfanne, durchgehende Rippen vom First zur Traufe)
    baum = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fachwerk.py'), encoding='utf-8').read())
    raum = {'np': np, 'weich': weich, 'wolken': wolken, 'ausrichten': ausrichten, 'nach_srgb': nach_srgb, 'ablegen': ablegen}
    exec(compile(ast.Module([f for f in baum.body if isinstance(f, ast.FunctionDef) and f.name == 'hohlpfanne'], []), 'fachwerk.py', 'exec'), raum)
    raum['hohlpfanne']()


# ---------- Vorlagen: Stücke, die mehrere Teile gemeinsam haben ----------
# Ein halber Giebel, eine Ladenfront oder eine Luke wird einmal gebacken und oft benutzt: so reicht das Bild für mehr als doppelt so viele Punkte je Meter
VORL, ZWILLING, FREI = {}, {}, set()     # Vorlagen; Giebel ohne Hebebalken {Name: Name des Giebels mit Balken}; Teile, die ohne Rückwand gebacken werden
BALKEN = ('balken', 'balkeng')


def vorlage(K, name, frei=False, **meta):
    b = K.teil('v_' + name, 'anbau_vorlage', **meta)
    VORL[name] = b
    if frei:
        FREI.add(b.name)
    return b


def leihe(b, name, dx=0., dy=0., dz=0., spiegel=False):
    """Das Teil b bekommt die Vorlage dazu, auf Wunsch an x = 0 gespiegelt, dann um (dx, dy, dz) verschoben"""
    b.leihen = getattr(b, 'leihen', []) + [(name, dx, dy, dz, spiegel)]


GRENZEN0 = rampe.Bau.grenzen


def grenzen(b, ohne=()):
    lo, hi = GRENZEN0(b) if b.v else (np.full(3, 1e9), np.full(3, -1e9))
    for name, dx, dy, dz, sp in getattr(b, 'leihen', ()):
        if name in ohne:
            continue
        l, h = GRENZEN0(VORL[name])
        if sp:
            l, h = np.array([-h[0], l[1], l[2]]), np.array([-l[0], h[1], h[2]])
        lo, hi = np.minimum(lo, l + (dx, dy, dz)), np.maximum(hi, h + (dx, dy, dz))
    return lo, hi


rampe.Bau.grenzen = grenzen


def zusatz(K, b, ort):
    """Kopien der geliehenen Vorlagen als Blender-Objekte am Platz des Teils (Flachbilder und Formbilder)"""
    from mathutils import Matrix
    aus = []
    for name, dx, dy, dz, sp in getattr(b, 'leihen', ()):
        t = VORL[name]
        if not hasattr(t, 'ob'):         # nur beim schnellen Blick auf die Formen: dort legt niemand die Vorlage an
            t.ob = K._objekt(t, 0)
            t.ob.hide_render = True
        me = t.ob.data.copy()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        me.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        me.transform(Matrix.Translation((dx, -dz, dy)) @ (Matrix.Scale(-1, 4, (1, 0, 0)) if sp else Matrix.Identity(4)))
        if sp:
            me.flip_normals()
        o = bpy.data.objects.new('leihe', me)
        o.location = ort
        K.sc.collection.objects.link(o)
        aus.append(o)
    return aus


def netze(K):
    """Setzt beim Schreiben jedes Teil aus seinen eigenen und den geliehenen Flächen zusammen; Vorlagen selbst kommen nicht in die Datei"""
    roh_, merk = K._netz, {}

    def blass(b):   # die Seite bleicht ihre Wände stellenweise aus; die gebackenen Ziegel nehmen darum die Hausfarbe zu 98,5 % an, dann passen Giebel, Erker und Brüstung zur Wand
        if b.name not in merk:
            d = roh_(b)
            d['col'][:, 0] = np.where(d['col'][:, 0] == 255, 251, d['col'][:, 0])
            merk[b.name] = d
        return merk[b.name]

    def ganz(b, ohne=()):
        ds = [blass(b)] if len(b.ob.data.polygons) else []
        for name, dx, dy, dz, sp in getattr(b, 'leihen', ()):
            if name not in ohne:
                q, f = blass(VORL[name]), np.array((-1 if sp else 1, 1, 1), np.float32)
                ds.append({**q, 'pos': q['pos'] * f + np.array((dx, dy, dz), np.float32), 'nor': q['nor'] * f, 'idx': q['idx'].reshape(-1, 3)[:, ::-1].reshape(-1) if sp else q['idx']})
        ab = np.cumsum([0] + [len(d['pos']) for d in ds])
        return {'name': b.name, **{k: np.concatenate([d[k] for d in ds]) for k in ('pos', 'nor', 'uv', 'col')}, 'idx': np.concatenate([d['idx'] + o for d, o in zip(ds, ab)]).astype(np.uint32)}
    K._netz = ganz
    schreibe0 = rampe.schreibe_glb

    def schreiben(pfad, teile):
        nach = {t.name: t for t in K.teile}
        zw = [{**ganz(nach[n], BALKEN), 'name': z} for z, n in ZWILLING.items()]
        K.zwillinge = {z['name']: len(z['idx']) // 3 for z in zw}
        try:
            schreibe0(pfad, [t for t in teile if not t['name'].startswith('v_')] + zw)
        finally:
            rampe.schreibe_glb = schreibe0
    rampe.schreibe_glb = schreiben


def anfang(name):
    """Neuer Bausatz mit eigenen Texturen und leeren Vorlagen"""
    for d in (VORL, ZWILLING, FREI):
        d.clear()
    K = Bausatz(name, LIB, AUS)
    eigene(K)
    alt = K._wand
    K._wand = lambda b, v, lo, hi: None if b.rolle == 'krone' or b.name in FREI else alt(b, v, lo, hi)      # Giebel und Dachteile werden ohne Rückwand gebacken: die Wand stünde mitten im Giebel und machte seine Flanken dunkel
    return K


# ---------- Stoffe ----------
BILDALT = Stoff.bild


def matt(K, tex, kontrast=1., bunt=1.):
    """Bis zum nächsten matt(K, None) nehmen neue Stoffe das Foto tex mit weniger Helligkeitsunterschieden (kontrast) und weniger eigener Farbe (bunt)"""
    if tex is None:
        Stoff.bild = BILDALT
        return
    mittel = tuple(float(x) for x in K._mittel(tex))
    grau = max(.02, .2126 * mittel[0] + .7152 * mittel[1] + .0722 * mittel[2])

    def bild(k, pfad, breite, daten=False, hoehe=None):
        r = BILDALT(k, pfad, breite, daten, hoehe)
        return r if daten else gedaempft(k, r, mittel, grau, kontrast, bunt)
    Stoff.bild = bild


def gedaempft(k, r, mittel, grau, kontrast, bunt):
    if bunt < 1:
        h = k.math('DIVIDE', k.grau(r), grau)
        r = k.mix(1 - bunt, r, k.farbmal(k.vek(h, h, h), mittel))
    return k.mix(1 - kontrast, r, mittel) if kontrast < 1 else r


def stoffe(K, ziegel=ZIEGEL, zbreit=ZBREIT, kontrast=1., rand=.5, dichte=.95):
    """rand: Kontrast der Ziegel in Laibung und Rollschicht; sie sitzen auch auf gestrichenen Häusern"""
    matt(K, ziegel, kontrast)
    K.foto('ziegel', ziegel, zbreit, tint='wand', hell=HELL * 1.30, schmutz=.4, var=.08, streifen=.2, relief=1., kante=.004, dichte=dichte)    # Giebel und Erker: wie die Wand, die die Seite zeichnet, und fast so scharf
    K.foto('ziegelh', ziegel, zbreit, tint='wand', hell=HELL * 1.3, schmutz=.6, var=.1, streifen=.4, relief=1., kante=0, dichte=.25)       # Rückseiten
    matt(K, ziegel, .18, 0.)
    K.foto('ziegela', ziegel, zbreit, tint='wand', hell=HELL * 1.42, schmutz=.3, var=.05, streifen=.2, relief=1., kante=.004, dichte=dichte * .8)   # dasselbe Mauerwerk unter Anstrich, für die gestrichenen Giebel
    matt(K, ziegel, rand)
    K.foto('leib', ziegel, zbreit, tint='wand', hell=HELL * 1.3, schmutz=.45, var=.06, streifen=.1, relief=1., kante=.003, dichte=.8)
    matt(K, None)
    K.foto('kaminz', ziegel, zbreit, hell=.15, farbe=(1.35, .85, .68), schmutz=.7, var=.15, streifen=.5, relief=1., kante=.004, dichte=.6)   # Kamine sind nie gestrichen
    k = K._neu('strek', 'wand', 1.6)      # Rollschicht: dieselben Ziegel hochkant
    m = k.n('ShaderNodeMapping')
    k.setze(m.inputs[0], k.ort)
    m.inputs['Rotation'].default_value = (0, R(90), 0)
    m.inputs['Scale'].default_value = (1 / zbreit,) * 3
    t = k.n('ShaderNodeTexImage', projection='BOX')
    t.projection_blend = .1
    t.image = bpy.data.images.load(K._tex(ziegel, 'color'), check_existing=True)
    k.setze(t.inputs[0], m.outputs[0])
    zm = tuple(float(x) for x in K._mittel(ziegel))
    c = k.farbmal(gedaempft(k, t.outputs[0], zm, max(.02, .2126 * zm[0] + .7152 * zm[1] + .0722 * zm[2]), rand, 1.), tuple(float(HELL * 1.2 / max(x, .02)) for x in zm))
    c, r, nrm = K._altern(k, c, .85, .45, .08, .25, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, r, nrm)
    K.foto('stein', 'Marble005', 1.6, hell=.70, farbe=(1., .95, .84), schmutz=.8, var=.12, streifen=.55, relief=.5, kante=.006, rau_fest=.75, patina=.3)        # Bentheimer Sandstein, cremeweiß gestrichen
    K.foto('steing', 'Marble005', 1.6, hell=.70, farbe=(1., .95, .84), schmutz=.85, var=.12, streifen=.55, relief=.5, kante=.008, rau_fest=.75, patina=.3, dichte=.8)
    K.foto('hart', 'Granite002B', 1.0, hell=.10, farbe=(.90, .97, 1.08), schmutz=.5, var=.08, streifen=.3, moos=.45, relief=.6, kante=.008, rau_fest=.62, dichte=.6)   # belgischer Blaustein: Sockel, Stufen, Fensterbänke
    matt(K, 'PaintedWood009C', .4)      # frisch gestrichen, nicht verwittert
    K.foto('weiss', 'PaintedWood009C', 1.1, hell=.86, farbe=(1., .975, .91), schmutz=.32, var=.04, streifen=.08, relief=.25, kante=.003, abrieb=.06, abriebfarbe=(.42, .36, .28))   # das gebrochene Weiß der Fensterrahmen
    K.foto('weissg', 'PaintedWood009C', 1.1, hell=.84, farbe=(1., .975, .91), schmutz=.42, var=.05, streifen=.18, relief=.35, kante=.004, abrieb=.10, abriebfarbe=(.42, .36, .28), dichte=.55)   # große Gesimse
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.22, abrieb=.12, dichte=.9)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.13, schmutz=.35, abrieb=.3, dichte=.8)
    matt(K, None)
    K.glas('glas', vorhang=.28)
    k = K._neu('schau', None, .6)        # Ladentür: man sieht in den dämmrigen Laden, die Scheibe spiegelt nur halb
    k.fertig(k.mix(k.spanne(k.y, .2, 2.2), (.070, .052, .036), (.030, .024, .019)), .08, None, glas=.5)
    k = K._neu('vitrage', None, .5)      # Store hinter der Scheibe
    f = k.spanne(k.rauschen(11, 2, sx=1, sy=.04, versatz=3.3), .3, .7, .62, 1.)
    k.fertig(k.farbmal((.60, .58, .53), k.vek(f, f, f)), .3, None, glas=.5)
    K.farbton('bluehrot', (.55, .045, .06), rau=.7, schmutz=0, var=.4, dichte=3.)
    k = K._neu('bleiglas', None, .9)     # kleine Scheiben in Bleiruten
    li = lambda v, w: k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', v, w)), .5)), .40, .46, 0, 1)
    blei = k.math('MAXIMUM', li(k.x, .085), li(k.y, .115))
    k.fertig(k.mix(blei, k.mix(k.spanne(k.rauschen(9, 2, versatz=2.2), .3, .7), (.03, .04, .045), (.09, .10, .09)), (.10, .10, .10)), k.spanne(blei, 0, 1, .08, .6), None, glas=k.math('SUBTRACT', 1., blei))
    K.eisen('eisen')
    K.farbton('messing', (.58, .42, .14), rau=.35, schmutz=.3, var=.1, dichte=2.6)    # winzige Teile brauchen mehr Bildpunkte, sonst färbt die Nachbarschaft ab
    K.farbton('dunkel', (.030, .026, .023), rau=.9, schmutz=0, var=0, dichte=.3)
    K.farbton('zink', (.40, .43, .45), rau=.5, schmutz=.5, var=.15)
    K.farbton('schelle', (.36, .39, .41), rau=.5, schmutz=.3, var=.1, dichte=2.6)
    K.farbton('ton', (.50, .24, .14), rau=.8, schmutz=.6, var=.15)
    matt(K, 'hohlpfanne', 1., .35)
    k, hm = K._neu('pfanne', 'akzent', .75), K._mittel('hohlpfanne')      # farblos wie die Dachkachel: Teile mit dachton bekommen die Dachfarbe des Hauses
    c, r, nrm = K._altern(k, k.farbmal(k.bild(K._tex('hohlpfanne', 'color'), 2.35), tuple(float(DACHHELL / max(x, .02)) for x in hm)), .85, .3, .1, .15, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, k.relief(k.grau(k.bild(K._tex('hohlpfanne', 'disp'), 2.35, True)), 1., .045, nrm))
    matt(K, None)
    K.foto('dunkelgruen', 'PaintedWood009C', 1.1, hell=.026, farbe=(.62, 1.15, .80), schmutz=.3, var=.08, streifen=.2, relief=.4, kante=.003)          # Luken, Hebebalken und Gauben an Teilen, deren Akzentfarbe das Dach braucht
    for name, b1, b2, b0 in (('blatt', (.66, .035, .045), (.72, .16, .26), (.25, .01, .02)), ('blattw', (.72, .68, .60), (.72, .50, .08), (.40, .34, .22))):
        k = K._neu(name, None, 1.7)      # Laub im Kasten: dunkle Lücken, helle Blattränder, dazwischen runde Blüten
        lb = k.rauschen(34, 3, versatz=5.)
        gr = k.mix(k.spanne(lb, .36, .66), (.012, .034, .008), (.115, .23, .05))
        bl = k.mix(k.spanne(k.rauschen(7, 2, versatz=8.7), .45, .55), b1, b2)
        v = k.n('ShaderNodeTexVoronoi', feature='F1')
        v.inputs['Scale'].default_value = 17.
        k.setze(v.inputs['Vector'], k.ort)
        kopf = k.mal(k.spanne(v.outputs['Distance'], .34, .44, 1, 0), k.spanne(k.grau(v.outputs['Color']), .44, .46))
        k.fertig(k.mix(kopf, gr, k.mix(k.spanne(v.outputs['Distance'], .05, .16), b0, bl)), .72, k.relief(lb, 1., .05))


def auslage(K, art, y0, dichte=2.):
    """Auslage im Schaufenster ab y0, 72 cm hoch: zwei Reihen großer Ware, so fein gebacken, dass man sie aus drei Metern erkennt. Das Glas davor spiegelt nur schwach. Darüber liegt der dunkle Laden (Stoff innen)"""
    name = 'ware_' + art
    if name in K.mats:
        return name
    k = K._neu(name, None, dichte)
    y = k.math('SUBTRACT', k.y, y0)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')

    def zelle(breit, hoch):
        fx, fy = k.math('DIVIDE', k.plus(k.x, 5.), breit), k.math('DIVIDE', y, hoch)
        k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', fx), k.math('FLOOR', fy), 0.))
        return k.mal(k.math('SUBTRACT', k.math('FRACT', fx), .5), breit), k.mal(k.math('FRACT', fy), hoch), w.outputs['Value']
    kasten = lambda u, v, b, h, s=.004: k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', u), b), 0, s, 1, 0), k.spanne(k.math('SUBTRACT', v, h), 0, s, 1, 0))      # stehendes Rechteck, halbe Breite b, Höhe h
    ring = lambda u, v: k.math('SQRT', k.plus(k.mal(u, u), k.mal(v, v)))
    grund, brett = (.030, .023, .018), (.24, .17, .10)
    hoch = .36
    if art == 'buecher':     # Bücher mit dem Deckel nach vorn: satte dunkle Farben, heller Titel, ein Bild
        u, v, z = zelle(.205, hoch)
        z2, z3 = k.math('FRACT', k.mal(z, 7.3)), k.math('FRACT', k.mal(z, 13.7))
        c = (.36, .055, .035)
        for t, farbe in ((.22, (.030, .070, .16)), (.40, (.52, .40, .17)), (.55, (.045, .13, .075)), (.70, (.60, .57, .48)), (.85, (.17, .055, .075))):
            c = k.mix(k.spanne(z, t, t + .01), c, farbe)
        titel = k.mix(k.spanne(z, .55, .56), (.70, .62, .42), k.mix(k.spanne(z, .69, .70), (.70, .62, .42), (.07, .05, .04)))
        h = k.plus(.215, k.mal(z2, .06))
        for y1, y2, b in ((.175, .190, .058), (.150, .162, .040), (.035, .043, .034)):
            c = k.mix(k.mal(k.mal(k.spanne(v, y1, y1 + .002), k.spanne(v, y2, y2 + .002, 1, 0)), k.spanne(k.math('ABSOLUTE', u), b, b + .002, 1, 0)), c, titel)
        c = k.mix(k.mal(k.spanne(z3, .5, .51), k.spanne(ring(u, k.math('SUBTRACT', v, .095)), .032, .035, 1, 0)), c, titel)
        da = kasten(u, v, k.plus(.074, k.mal(z3, .012)), h)
        c = k.farbmal(c, k.vek(*[k.spanne(k.math('ABSOLUTE', u), .066, .078, 1., .62)] * 3))
    elif art == 'wein':      # Flaschen Schulter an Schulter: Glas, Etikett, Kapsel
        u, v, z = zelle(.108, hoch)
        breite_ = k.spanne(v, .19, .235, .039, .0135)
        c = k.mix(k.spanne(z, .42, .44), (.022, .050, .018), k.mix(k.spanne(z, .74, .76), (.075, .014, .016), (.26, .20, .065)))
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', u, -.018)), .003, .007, .45, 0), c, (.34, .36, .30))        # Glanzlicht auf der Schulter
        c = k.mix(k.mal(k.spanne(v, .055, .057), k.spanne(v, .145, .147, 1, 0)), c, k.mix(k.spanne(z, .55, .57), (.66, .60, .46), (.50, .40, .24)))
        c = k.mix(k.mal(k.mal(k.spanne(v, .105, .107), k.spanne(v, .118, .120, 1, 0)), k.spanne(k.math('ABSOLUTE', u), .024, .026, 1, 0)), c, (.20, .05, .04))
        c = k.mix(k.spanne(v, .262, .264), c, k.mix(k.spanne(z, .3, .31), (.42, .30, .09), (.24, .03, .03)))
        da = k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', u), breite_), 0, .003, 1, 0), k.spanne(v, .312, .315, 1, 0))
    elif art == 'dosen':     # Blechdosen und Schachteln mit farbigem Band und rundem Etikett
        u, v, z = zelle(.165, hoch)
        z2, c = k.math('FRACT', k.mal(z, 7.3)), (.62, .54, .38)
        for t, farbe in ((.24, (.52, .30, .07)), (.40, (.42, .075, .045)), (.54, (.05, .16, .09)), (.68, (.045, .080, .19)), (.80, (.66, .63, .55))):
            c = k.mix(k.spanne(z2, t, t + .01), c, farbe)
        h = k.plus(.165, k.mal(z, .11))
        ek = ring(u, k.math('SUBTRACT', v, .085))
        c = k.mix(k.spanne(ek, .044, .047, 1, 0), c, (.68, .60, .42))
        c = k.mix(k.spanne(ek, .024, .027, 1, 0), c, (.16, .06, .04))
        c = k.mix(k.spanne(k.math('SUBTRACT', h, v), .018, .022, 1, 0), c, (.40, .37, .30))      # Deckel
        c = k.farbmal(c, k.vek(*[k.spanne(k.math('ABSOLUTE', u), .030, .066, 1.08, .55)] * 3))
        da = kasten(u, v, .064, h)
    elif art == 'brot':      # Laibe mit Einschnitten, dazwischen runde Brötchen in Körben
        u, v, z = zelle(.31, hoch)
        a_ = k.plus(.112, k.mal(z, .022))
        d = k.plus(k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', u), a_), 2.4), k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', v, .100)), .085), 2.4))
        c = k.mix(k.spanne(d, .05, 1.), k.mix(z, (.74, .43, .15), (.55, .27, .09)), (.17, .065, .020))
        schn = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(u, k.mal(v, .5)), .062)), .5))
        c = k.mix(k.mal(k.spanne(schn, .07, .12, 1, 0), k.spanne(v, .105, .118)), c, (.84, .62, .32))
        da = k.spanne(d, .97, 1.03, 1, 0)
        grund = (.050, .034, .022)
    elif art == 'kaese':     # runde Laibe: teils aufrecht mit dem Anschnitt nach vorn, teils flach gestapelt, einige in rotem Wachs
        px, py, z = zelle(.31, hoch)
        py = k.math('SUBTRACT', py, .022)
        d = ring(px, k.math('SUBTRACT', py, .135))
        g = k.math('FRACT', k.math('DIVIDE', py, .092))
        ecke = k.mal(k.math('POWER', k.mal(k.math('ABSOLUTE', k.math('SUBTRACT', g, .5)), 2.), 4.), .030)
        stapel = k.mal(k.spanne(k.plus(k.math('ABSOLUTE', px), ecke), .128, .131, 1, 0), k.mal(k.spanne(py, .0, .003), k.spanne(py, .184, .187, 1, 0)))
        steht = k.spanne(z, .55, .56)
        wachs = k.spanne(k.math('FRACT', k.mal(z, 5.7)), .70, .71)
        laib = k.mix(wachs, k.mix(k.math('FRACT', k.mal(z, 9.1)), (.72, .43, .07), (.60, .29, .04)), (.42, .035, .022))
        flach = k.mix(k.plus(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', g, .5)), .22, .47, 0, .5), k.spanne(k.math('ABSOLUTE', px), .06, .13, 0, .4)), laib, (.09, .045, .015))
        rund = k.mix(k.spanne(d, .108, .114), k.mix(k.spanne(d, .0, .11, 0, .3), (.80, .56, .15), (.46, .23, .04)), laib)
        c = k.mix(steht, flach, rund)
        da = k.plus(k.mal(steht, k.spanne(d, .130, .133, 1, 0)), k.mal(k.math('SUBTRACT', 1., steht), stapel))
        grund = (.050, .034, .022)
    elif art == 'blumen':    # Zinkeimer mit dichten Sträußen, jeder in einer Farbe
        hoch = .72
        u, v, z = zelle(.31, hoch)
        vo = k.n('ShaderNodeTexVoronoi', feature='F1')
        vo.inputs['Scale'].default_value = 15.
        k.setze(vo.inputs['Vector'], k.vek(k.x, k.y, 0.))
        busch = k.spanne(k.plus(k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', u), .15), 2.), k.math('POWER', k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', v, .43)), k.plus(.20, k.mal(z, .06))), 2.)), .94, 1.06, 1, 0)
        gruen = k.mix(k.spanne(k.rauschen(26, 2, versatz=1.1), .4, .6), (.012, .040, .010), (.08, .19, .045))
        farbe = k.mix(k.spanne(z, .3, .31), (.72, .05, .08), k.mix(k.spanne(z, .55, .56), (.80, .74, .62), k.mix(k.spanne(z, .78, .79), (.82, .50, .05), (.72, .26, .38))))
        kopf = k.mal(k.spanne(vo.outputs['Distance'], .40, .50, 1, 0), k.spanne(v, .30, .36))
        c = k.mix(kopf, gruen, k.mix(k.spanne(vo.outputs['Distance'], .05, .30), k.farbmal(farbe, (.45, .40, .40)), farbe))
        eimer = k.mal(k.spanne(k.math('SUBTRACT', k.math('ABSOLUTE', u), k.spanne(v, 0, .24, .075, .105)), 0, .004, 1, 0), k.spanne(v, .235, .240, 1, 0))
        c = k.mix(eimer, c, k.mix(k.spanne(k.math('ABSOLUTE', u), .02, .10), (.46, .49, .50), (.17, .19, .20)))
        da = k.math('MAXIMUM', busch, eimer)
        grund = (.028, .030, .022)
    elif art == 'gast':      # Gaststube: halbhohe Scheibengardine an der Messingstange, darunter die Holzbrüstung
        f = k.math('ABSOLUTE', k.math('SINE', k.mal(k.x, 34.)))
        c = k.mix(k.spanne(f, .1, .9), (.36, .33, .28), (.74, .70, .60))
        c = k.mix(k.mal(k.spanne(y, .10, .102), k.spanne(y, .125, .127, 1, 0)), c, (.42, .06, .05))
        c = k.mix(k.mal(k.spanne(y, .15, .152), k.spanne(y, .16, .162, 1, 0)), c, (.42, .06, .05))
        c = k.mix(k.mal(k.spanne(y, .565, .567), k.spanne(y, .585, .587, 1, 0)), c, (.62, .45, .14))
        da = k.spanne(y, .586, .588, 1, 0)
        grund, brett, hoch = (.034, .025, .018), (.74, .70, .60), .72
    else:                    # Kunst und Altes: gerahmte Bilder dicht an dunkler Wand
        hoch = .72
        u, v, z = zelle(.46, hoch)
        n = k.rauschen(9, 3, versatz=4.)
        bild = k.mix(k.spanne(n, .42, .50), k.mix(k.spanne(z, .4, .45), (.07, .12, .06), (.12, .065, .035)), k.mix(k.spanne(z, .6, .65), (.52, .44, .28), (.18, .29, .42)))
        b, h = k.plus(.13, k.mal(z, .055)), k.plus(.44, k.mal(k.math('FRACT', k.mal(z, 5.3)), .16))
        c = k.mix(k.mal(k.mal(k.spanne(k.math('SUBTRACT', b, k.math('ABSOLUTE', u)), .034, .036), k.spanne(v, .074, .076)), k.spanne(k.math('SUBTRACT', h, v), .034, .036)), (.50, .33, .10), bild)
        da = k.mal(kasten(u, v, b, h), k.spanne(v, .038, .040))
    c = k.mix(da, grund, c)
    if art not in ('gast', 'bilder'):
        c = k.mix(k.spanne(k.math('FRACT', k.math('DIVIDE', y, hoch)), .020 / hoch * .9, .020 / hoch, 1, 0), c, brett)      # Brett, auf dem die Ware steht
        s = k.spanne(k.math('FRACT', k.math('DIVIDE', y, hoch)), .72, 1., 1., .5)                       # Schatten unter dem nächsten Brett
        c = k.farbmal(c, k.vek(s, s, s))
    k.fertig(c, .16, None, glas=.18)
    return name


def innen(K, unten=1.2, breit=.72):
    """Der Laden hinter der Scheibe, über der Auslage: dämmrig, zwei Lampen, ein Regal im Hintergrund; die Scheibe spiegelt. unten: Unterkante, breit: halbe Breite des Regals"""
    k = K._neu('innen', None, .7)
    c = k.mix(k.spanne(k.y, unten, unten + 1.3), (.052, .038, .026), (.022, .019, .017))
    regal = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .30)), .5)), .44, .46), k.spanne(k.math('ABSOLUTE', k.x), breit, breit + .01, 1, 0))
    c = k.mix(k.mal(regal, .6), c, (.11, .075, .045))
    for lx, ly in ((-breit * .58, unten + (.82 if breit > .6 else .46)), (breit * .53, unten + (.90 if breit > .6 else .52))):
        dx, dy = k.math('SUBTRACT', k.x, lx), k.math('SUBTRACT', k.y, ly)
        d = k.math('SQRT', k.plus(k.mal(dx, dx), k.mal(dy, dy)))
        c = k.mix(k.spanne(d, .05, .34, .40, 0, weich=True), c, (.55, .32, .12))
        c = k.mix(k.spanne(d, .060, .070, 1, 0), c, (1., .82, .54))
    k.fertig(c, .08, None, glas=.55)


# ---------- Hilfen ----------
def Q(b, x0, y0, x1, y1, z, mat):
    """Viereck in der Wandebene, nach vorn gerichtet"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def beide(b, pkt, mat):
    """Dünnes Blatt, von beiden Seiten zu sehen. Die Rückseite liegt gut einen Millimeter dahinter: deckungsgleiche Punkte legt rampe.py zusammen und verwirft dabei die zweite Fläche"""
    p = np.array(pkt, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n *= .0014 / (np.linalg.norm(n) or 1)
    b.flaeche(pkt, mat)
    b.flaeche([tuple(q - n) for q in p[::-1]], mat)


def stange(b, p, q, d, mat, n=4):
    """Stab von p nach q in beliebiger Richtung, d = Kantenlänge"""
    p, q = np.array(p, float), np.array(q, float)
    t = q - p
    l = float(np.linalg.norm(t))
    t /= l
    h = np.array((0, 1., 0)) if abs(t[1]) < .9 else np.array((1., 0, 0))
    u = np.cross(t, h)
    u /= np.linalg.norm(u)
    v = np.cross(t, u)
    r = d / (2 * math.sin(math.pi / n)) if n == 4 else d / 2
    w = 2 * r * math.sin(math.pi / n)
    o = b._insel()
    for i in range(n):
        a0, a1 = 2 * math.pi * (i + .5) / n, 2 * math.pi * (i + 1.5) / n
        e0, e1 = (u * math.cos(a0) + v * math.sin(a0)) * r, (u * math.cos(a1) + v * math.sin(a1)) * r
        b.viereck(tuple(p + e0), tuple(p + e1), tuple(q + e1), tuple(q + e0), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])


def spiegle(b):
    """Spiegelt ein fertiges Teil an der Mitte (x = 0)"""
    b.v = [(-x, y, z) for x, y, z in b.v]
    b.f = [(idx[::-1], m, uv[::-1] if uv else None) for idx, m, uv in b.f]


def bezier(p0, c1, c2, p3, n):
    return [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * c1[i] + 3 * (1 - t) * t * t * c2[i] + t ** 3 * p3[i] for i in (0, 1)) for t in (j / n for j in range(n + 1))]


def kreis(b, cx, cy, r, z, mat, n=8, ry=None):
    b.flaeche([(cx + r * math.cos(2 * math.pi * i / n), cy + (ry or r) * math.sin(2 * math.pi * i / n), z) for i in range(n)], mat)


def walze(b, cx, cy, r, z0, z1, mat, n=12, ort=None, hinten=False):
    """Runde Platte mit Rand von z0 bis z1. ort(u, v, w) dreht sie in eine andere Ebene"""
    P = ort or (lambda u, v, w: (cx + u, cy + v, w))
    k = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    b.flaeche([P(u, v, z1) for u, v in k], mat)
    if hinten:
        b.flaeche([P(u, v, z0) for u, v in reversed(k)], mat)
    for (ua, va), (ub, vb) in zip(k, k[1:] + k[:1]):
        b.viereck(P(ua, va, z1), P(ua, va, z0), P(ub, vb, z0), P(ub, vb, z1), mat)


def nach(b, pkt, richtung, mat):
    """Fläche, die in die angegebene Richtung zeigt, egal wie herum die Punkte stehen"""
    q = np.array(pkt, float)
    b.flaeche(pkt if float(np.cross(q[1] - q[0], q[2] - q[0]) @ np.array(richtung, float)) > 0 else pkt[::-1], mat)


def bank(b, W, mat='hart', ueber=.045, aus=.05, d=.055, y=0.):
    """Schmale Fensterbank aus Blaustein"""
    b.profil([(0, y - d), (aus - .008, y - d), (aus, y - d + .012), (aus, y - .012), (0, y + .004)], -W / 2 - ueber, W / 2 + ueber, mat, enden=True)


def fluegel(b, x0, x1, y0, y1, z, nx, ny, glas='glas', fb=.045, sb=.022, rahmen='weiss', seiten=0.):
    """Ein Fensterflügel: Rahmen und Sprossen als flache Leisten vor dem Glas. seiten: Anteil der Breite, den links und rechts ein Vorhang deckt"""
    Q(b, x0, y0, x1, y0 + fb, z, rahmen)
    Q(b, x0, y1 - fb, x1, y1, z, rahmen)
    Q(b, x0, y0 + fb, x0 + fb, y1 - fb, z, rahmen)
    Q(b, x1 - fb, y0 + fb, x1, y1 - fb, z, rahmen)
    xa, xb, ya, yb, u = x0 + fb, x1 - fb, y0 + fb, y1 - fb, fb * .7     # u: so weit reicht die Scheibe unter den Rahmen, sonst sähe man schräg durch den Spalt ins Freie
    if seiten:
        w = (xb - xa) * seiten
        Q(b, xa - u, ya - u, xa + w, yb + u, z - .012, 'vitrage')
        Q(b, xa + w, ya - u, xb - w, yb + u, z - .012, glas)
        Q(b, xb - w, ya - u, xb + u, yb + u, z - .012, 'vitrage')
    else:
        Q(b, xa - u, ya - u, xb + u, yb + u, z - .012, glas)
    for i in range(1, nx):
        x = xa + (xb - xa) * i / nx
        Q(b, x - sb / 2, ya, x + sb / 2, yb, z - .006, rahmen)
    for j in range(1, ny):
        y = ya + (yb - ya) * j / ny
        Q(b, xa, y - sb / 2, xb, y + sb / 2, z - .006, rahmen)


def blockrahmen(b, L, kb=KB, tl=TL, tief=.055, leib='leib'):
    """Laibung aus Ziegel und der breite weiße Rahmen, der fast bündig in der Mauer sitzt"""
    b.zug([(0, 0), (0, -tl)], L, leib)
    b.zug([(0, -tl), (-kb, -tl), (-kb, -tl - tief)], L, 'weiss')


def schuif(b, W, H, nx, no, nu, oben=.44, auf=0., gard=None):
    """Schiebefenster: der obere Flügel sitzt vorn, der untere dahinter. nx Scheiben nebeneinander, no und nu Reihen oben und unten; oben = Anteil des oberen Flügels.
    auf: der untere Flügel ist so weit hochgeschoben. gard: 'store' (Store hinter dem unteren Flügel) oder 'seiten' (zur Seite gezogene Vorhänge)"""
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    blockrahmen(b, L)
    xa, xb, ya, yb = -W / 2 + KB, W / 2 - KB, KB, H - KB
    ym, zo, zu = yb - (yb - ya) * oben, -TL - .02, -TL - .045
    fluegel(b, xa, xb, ym, yb, zo, nx, no, seiten=.2 if gard == 'seiten' else 0)
    fluegel(b, xa, xb, ya + auf, ym + auf, zu, nx, nu, glas='vitrage' if gard == 'store' else 'glas', seiten=.2 if gard == 'seiten' else 0)
    b.viereck((xa, ym, zu), (xb, ym, zu), (xb, ym, zo), (xa, ym, zo), 'weiss')     # Unterseite des oberen Flügels
    if auf:
        zh, zv = -TL - .16, -TL - .056                                             # dunkler Kasten hinter der Öffnung, sonst sieht man schräg durch das Haus
        Q(b, xa - .03, ya - .03, xb + .03, ya + auf + .03, zh, 'dunkel')
        for x, r in ((xa, 1), (xb, -1)):
            nach(b, [(x, ya, zh), (x, ya, zv), (x, ya + auf, zv), (x, ya + auf, zh)], (r, 0, 0), 'dunkel')
        nach(b, [(xa, ya, zh), (xb, ya, zh), (xb, ya, zv), (xa, ya, zv)], (0, 1, 0), 'weiss')
        nach(b, [(xa, ya + auf, zh), (xb, ya + auf, zh), (xb, ya + auf, zu), (xa, ya + auf, zu)], (0, -1, 0), 'weiss')
    bank(b, W)
    return L


def strek(b, W, H, h=.18, ueber=.07):
    """Rollschicht über der Öffnung: hochkant gestellte Ziegel, leicht gespreizt"""
    b.viereck((-W / 2 - ueber * .4, H, .008), (W / 2 + ueber * .4, H, .008), (W / 2 + ueber, H + h, .008), (-W / 2 - ueber, H + h, .008), 'strek')


def laterne(b):
    """Wandlaterne an schmiedeeisernem Arm"""
    b.quader(-.012, 0, 0, .012, .03, .42, 'eisen', ohne='h')
    b.quader(-.012, -.22, 0, .012, -.19, .03, 'eisen', ohne='h')
    b.flaeche([(-.012, -.19, .03), (-.012, -.21, .03), (-.012, 0, .40), (-.012, .0, .37)][::-1], 'eisen')
    b.flaeche([(.012, -.19, .03), (.012, -.21, .03), (.012, 0, .40), (.012, .0, .37)], 'eisen')
    b.dreh([(.0, -.36), (.06, -.34), (.10, -.10), (.11, -.08), (.03, -.02), (.0, -.02)], 0, .40, 6, 'glas')
    b.dreh([(.11, -.08), (.12, -.07), (.04, .0), (.0, .04)], 0, .40, 6, 'eisen')


def blumen(K):
    """Zwei Blumenkästen unter der Fensterbank: Holz auf Eisenwinkeln, rote Geranien oder weiße und gelbe Margeriten"""
    K.farbton('bluehweiss', (.78, .74, .64), rau=.7, schmutz=0, var=.1, dichte=3.)
    K.farbton('winkel', (.030, .030, .034), rau=.6, schmutz=.2, var=.1, dichte=3.5)     # dünnes Eisen: fein gebacken, sonst färbt die Nachbarschaft im Bild ab
    K.farbton('kasten', (.105, .085, .065), rau=.75, schmutz=.5, var=.2, dichte=1.2)
    for name, laub, bluete in (('anbau_blumen', 'blatt', 'bluehrot'), ('anbau_blumen_b', 'blattw', 'bluehweiss')):
        b = K.teil(name, 'anbau', platz='fenster', hoehe=-.25, anteil=.05, geschosse='og')
        b.quader(-.44, 0, .02, .44, .15, .19, 'kasten', ohne='ho')
        for x in (-.30, .30):
            b.quader(x - .012, -.022, 0, x + .012, 0, .185, 'winkel', ohne='h')
            b.quader(x - .012, -.16, 0, x + .012, -.022, .022, 'winkel', ohne='ho')     # vor dem Gesimsband (.018)
        h = (.10, .19, .14, .23, .16, .21, .12, .20, .13)          # buschiger Bewuchs: hinten, Kamm, vorn, überhängend
        v = (.02, -.03, .02, .01, -.02, .02, -.01, .02, -.02)
        g = [[(-.45 + .1125 * i + v[i], .12 + h[i] * .55, .015), (-.45 + .1125 * i - v[i], .14 + h[i], .10 + v[i]), (-.45 + .1125 * i + v[i], .13 + h[i] * .45, .225 + v[i]), (-.45 + .1125 * i - v[i], .13 - h[-i] * .45, .235)] for i in range(9)]
        for i in range(8):
            for j in range(3):
                b.viereck(g[i][j + 1], g[i + 1][j + 1], g[i + 1][j], g[i][j], laub)
        b.flaeche([g[0][3], g[0][2], g[0][1], g[0][0]], laub)
        b.flaeche([g[8][0], g[8][1], g[8][2], g[8][3]], laub)
        for x, y, z, r in ((-.37, .245, .10, .034), (-.27, .21, .19, .030), (-.17, .29, .11, .036), (-.06, .215, .20, .030), (.05, .30, .09, .034), (.15, .22, .20, .031), (.25, .285, .11, .036), (.36, .245, .15, .032)):   # kleine Blütenbälle, halb im Laub
            b.dreh([(r * .6, -r * .8), (r, 0), (r * .65, r * .75), (0, r)], x, z, 6, bluete, y0=y)


def seit(b, ab, fn):
    """Versetzt alle Punkte, die seit dem Stand ab dazugekommen sind: so entstehen Fenster in Seitenwänden und offen stehende Flügel"""
    b.v[ab:] = [fn(*q) for q in b.v[ab:]]


def offen(b, x0, x1, y0, y1, z, winkel, rahmen='weiss', **kw):
    """Nach außen aufgeschlagener Flügel, Band an der Seite x1. Er hat Rahmen, Sprossen und Glas auf beiden Seiten und ist 3 cm dick: mit einer blinden Rückseite sah er aus wie ein schwarzes Brett"""
    xa, xb, zi = min(x0, x1), max(x0, x1), z - .10
    Q(b, xa, y0, xb, y1, zi, 'dunkel')
    b.viereck((xa, y0, zi), (xa, y0, z), (xa, y1, z), (xa, y1, zi), 'weiss')     # Laibung des Blendrahmens, sonst sieht man seitlich ins Haus
    b.viereck((xb, y0, z), (xb, y0, zi), (xb, y1, zi), (xb, y1, z), 'weiss')
    b.viereck((xa, y0, zi), (xb, y0, zi), (xb, y0, z), (xa, y0, z), 'weiss')
    b.viereck((xa, y1, z), (xb, y1, z), (xb, y1, zi), (xa, y1, zi), 'dunkel')
    w, c, s, D = abs(x1 - x0), math.cos(R(winkel)), math.sin(R(winkel)), .030
    pv, pf = len(b.v), len(b.f)
    fluegel(b, 0, w, y0, y1, 0, rahmen=rahmen, glas='scheibe2', **kw)
    for idx, m, uv in b.f[pf:]:          # Rückseite: dasselbe noch einmal, gespiegelt
        o = len(b.v)
        b.v += [(b.v[i][0], b.v[i][1], -D - b.v[i][2]) for i in idx[::-1]]
        b.f.append((list(range(o, o + len(idx))), m, None))
    for p, n in (([(0, y0, 0), (0, y1, 0), (0, y1, -D), (0, y0, -D)], (-1, 0, 0)), ([(w, y0, 0), (w, y1, 0), (w, y1, -D), (w, y0, -D)], (1, 0, 0)), ([(0, y0, 0), (w, y0, 0), (w, y0, -D), (0, y0, -D)], (0, -1, 0)), ([(0, y1, 0), (w, y1, 0), (w, y1, -D), (0, y1, -D)], (0, 1, 0))):
        nach(b, p, n, rahmen)
    if x1 > x0:
        seit(b, pv, lambda x, y, zz: (x1 + (x - w) * c + zz * s, y, z - (x - w) * s + zz * c))
    else:
        seit(b, pv, lambda x, y, zz: (x1 + x * c - zz * s, y, z + x * s + zz * c))


def bogenband(b, L, h, mat, z=.008):
    """Band, das dem Bogen einer Öffnung folgt (Rollschicht oder gestrichene Einfassung)"""
    ob, aus = L[2:], []
    for i, (x, y) in enumerate(ob):
        xa, ya = ob[max(0, i - 1)]
        xb, yb = ob[min(len(ob) - 1, i + 1)]
        l = math.hypot(xb - xa, yb - ya)
        aus.append((x + (yb - ya) / l * h, y - (xb - xa) / l * h))
    for i in range(len(ob) - 1):
        b.viereck((ob[i][0], ob[i][1], z), (aus[i][0], aus[i][1], z), (aus[i + 1][0], aus[i + 1][1], z), (ob[i + 1][0], ob[i + 1][1], z), mat)


def kuppel(b, cx, cy, r, z, hoch, mat, n=6):
    """Halbkugel auf einer Fläche: Früchte, Knäufe"""
    P = lambda i, f, h: (cx + r * f * math.cos(2 * math.pi * i / n), cy + r * f * math.sin(2 * math.pi * i / n), z + hoch * h)
    for i in range(n):
        b.viereck(P(i, 1, 0), P(i + 1, 1, 0), P(i + 1, .72, .68), P(i, .72, .68), mat)
    b.flaeche([P(i, .72, .68) for i in range(n)], mat)


def spirale(b, cx, cy, r0, z, hoch, mat, um=1.6, n=16, breit=.075, ab=0.):
    """Eingerollte Volute: ein erhabenes Band, das sich zur Mitte hin aufrollt und dabei schmaler wird. ab: Winkel des äußeren Endes"""
    pk = []
    for i in range(n + 1):
        t = i / n
        r, w, q = r0 * (1 - .80 * t), ab + 2 * math.pi * um * t, breit * (1 - .45 * t)
        c, s = math.cos(w), math.sin(w)
        pk.append(((cx + r * c, cy + r * s), (cx + (r - q) * c, cy + (r - q) * s), z + hoch * (.75 + .25 * t)))
    for (a0, i0, z0), (a1, i1, z1) in zip(pk, pk[1:]):
        b.viereck((*a0, z0), (*a1, z1), (*i1, z1), (*i0, z0), mat)
        b.viereck((*a0, z), (*a1, z), (*a1, z1), (*a0, z0), mat)
        b.viereck((*i1, z), (*i0, z), (*i0, z0), (*i1, z1), mat)
    kuppel(b, cx, cy, r0 * .22, z, hoch * 1.15, mat)


def gehaenge(b, pfad, radien, z, mat):
    """Fruchtgehänge aus Sandstein: Halbkugeln an einer Linie, abwechselnd nach links und rechts versetzt, dazwischen Blätter"""
    for i, ((x, y), r) in enumerate(zip(pfad, radien)):
        v = r * .28 * (-1) ** i
        kuppel(b, x + v, y + v * .5, r, z, r * 1.05, mat)
        if i % 2:
            for s in (-1, 1):            # Blatt schräg nach außen
                q = [(x + s * r * .4, y - r * .5), (x + s * r * 1.75, y - r * .25), (x + s * r * 1.5, y + r * .55), (x + s * r * .4, y + r * .5)]
                nach(b, [(u, w, z + (.045 if j in (0, 3) else .015)) for j, (u, w) in enumerate(q)], (0, 0, 1), mat)


def sturz(b, W, H):
    """Heller Steinsturz mit Schlussstein"""
    b.quader(-W / 2 - .08, H, 0, W / 2 + .08, H + .13, .03, 'stein', ohne='hu')
    b.flaeche([(-.07, H, .055), (.07, H, .055), (.10, H + .18, .055), (-.10, H + .18, .055)], 'stein')
    b.viereck((.07, H, .055), (.07, H, .03), (.10, H + .18, .03), (.10, H + .18, .055), 'stein')
    b.viereck((-.07, H, .03), (-.07, H, .055), (-.10, H + .18, .055), (-.10, H + .18, .03), 'stein')


def kachel(K, schluessel, tex, breite, hell=None, orm=False, n=1024, kontrast=1., relief=None, bunt=1., eben=0.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (amsterdam_k_<Schlüssel>): die Bilder anderer Bausätze bleiben unberührt.
    eben: so weit verschwinden große helle und dunkle Flecken, die sich auf langen Dächern sichtbar wiederholen. bunt: Anteil der eigenen Farbe des Fotos.
    kontrast unter 1: gestrichenes Mauerwerk, die Farbunterschiede der Steine verschwinden unter dem Anstrich. relief: Reliefbild einer schon geschriebenen Kachel mitbenutzen"""
    d = 'amsterdam_k_' + schluessel
    dn = 'amsterdam_k_' + (relief or schluessel) + '_n.webp'
    if REGELN:
        K.kacheln[schluessel] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite, **({'n': dn} if K._tex(tex, 'normal') else {}), **({'orm': d + '_orm.webp'} if orm else {})}
        return

    def hol(karte, daten):
        p = K._tex(tex, karte)
        return lade(p, n, daten)[:, :, :3] if p else None
    c = hol('color', False)
    if eben:
        lin = von_srgb(c)
        g = lin.mean(2)
        c = nach_srgb(np.clip(lin * ((g.mean() / np.maximum(weich(g, n * .06), .01)) ** eben)[:, :, None], 0, 1).astype(np.float32))
    if hell:
        lin = von_srgb(c)
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02)
        lin = lin * bunt + lin.mean(2, keepdims=True) * (1 - bunt)
        c = nach_srgb(np.clip((1 + (lin - 1) * kontrast) * hell, 0, 1).astype(np.float32))
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        if not relief:
            schreibe(os.path.join(K.aus, dn), nm, 84)
        e['n'] = dn
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = np.maximum(x[:, :, 0], .55) if karte == 'rough' else x[:, :, 0]   # unter .3 gäbe es weiße Funkelpunkte auf dem Dach
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 82)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


NL = ['BAKKERIJ', 'BOEKEN', 'BLOEMEN', 'KAAS', 'KOFFIE', 'WIJN', 'THEE', 'ANTIEK']            # nur Warengattungen, keine Namen; je Sprache acht
DK = ['BAGERI', 'BOGHANDEL', 'BLOMSTER', 'OSTE', 'CAFE', 'VINHANDEL', 'KOLONIAL', 'KUNST']
DE = ['BÄCKEREI', 'BÜCHER', 'BLUMEN', 'KÄSE', 'CAFE', 'WEIN', 'TEE', 'KUNST']
WORTE = list(dict.fromkeys(NL + DK + DE))
WAREN = ['brot', 'buecher', 'blumen', 'kaese', 'gast', 'wein', 'dosen', 'bilder']               # was im Fenster liegt, in derselben Reihenfolge wie die Wörter
kurz = lambda w: w.lower().translate(str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue'}))
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(AUS)), 'amsterdam_schrift.png')


def schriftbogen():
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 5:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.size, c.space_character = w, 1, 1.1
        c.materials.append(m)
        o = bpy.data.objects.new('t', c)
        sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [q[0] for q in o.bound_box], [q[1] for q in o.bound_box]
        f = min(4.5 / (max(xs) - min(xs)), .62 / (max(ys) - min(ys)))
        o.scale = (f, f, f)
        o.location = (-(min(xs) + max(xs)) / 2 * f, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * f, 0)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k'))
    cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', max(5, n), (0, 0, 5)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples = 'CYCLES', 16
    sc.render.resolution_x, sc.render.resolution_y = 640, 128 * n     # ein Streifen je Wort
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath, sc.render.image_settings.file_format = SCHRIFT, 'PNG'
    bpy.ops.render.render(write_still=True)


def schildstoff(K, wort, y0, b0=1.5, h0=.30, grund=(.70, .66, .56), schrift=(.035, .05, .09)):
    """Gemaltes Schildband mit einem Wort: b0 x h0 Meter um die Teilmitte, Unterkante y0. Daneben geht der Grund weiter"""
    k = K._neu('schild_' + wort.lower(), None, 1.5)
    c = grund
    if not (REGELN or ROH):
        K.quellen['schrift'] = {'id': 'Bfont', 'quelle': 'https://www.blender.org (eingebaute Schrift, abgeleitet von Bitstream Vera Sans; Aufschrift der Ladenschilder)', 'lizenz': 'Bitstream Vera (frei, ähnlich MIT)'}
        t = k.n('ShaderNodeTexImage', extension='CLIP')
        t.image = bpy.data.images.load(SCHRIFT, check_existing=True)
        k.setze(t.inputs[0], k.vek(k.plus(k.math('DIVIDE', k.x, b0), .5), k.math('DIVIDE', k.plus(k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h0), WORTE.index(wort)), len(WORTE)), 0.))
        c = k.mix(k.grau(t.outputs[0]), grund, schrift)
    c, r, nrm = K._altern(k, k.mix(0., c, c), .42, .25, .05, .1, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)
    return 'schild_' + wort.lower()


# Wort: Ware im Fenster, Grund und Schrift des Schildbands
SCHILD = {'brot': ((.66, .61, .50), (.10, .045, .025)), 'buecher': ((.018, .022, .020), (.62, .47, .20)), 'blumen': ((.68, .65, .56), (.03, .11, .05)), 'kaese': ((.58, .38, .09), (.05, .03, .02)),
          'gast': ((.045, .028, .020), (.70, .65, .54)), 'wein': ((.10, .018, .022), (.66, .56, .36)), 'dosen': ((.020, .030, .055), (.62, .50, .26)), 'bilder': ((.030, .045, .035), (.66, .60, .48))}
LADEN = {w: (ware, *SCHILD[ware]) for l in (NL, DK, DE) for w, ware in zip(l, WAREN)}


FARBEN = {'bluehrot': (.7, .1, .12), 'weiss': (.85, .83, .76), 'weissg': (.85, .83, .76), 'stein': (.78, .73, .62), 'steing': (.78, .73, .62), 'hart': (.24, .27, .31), 'glas': (.06, .09, .12), 'schau': (.05, .07, .09), 'vitrage': (.62, .62, .56), 'bleiglas': (.14, .19, .18),
          'eisen': (.04, .04, .05), 'messing': (.62, .45, .15), 'dunkel': (.01, .01, .01), 'zink': (.42, .45, .47), 'ton': (.5, .25, .15), 'pfanne': (.50, .26, .18), 'blatt': (.1, .3, .08), 'stoff': (.7, .64, .5), 'innen': (.05, .04, .03), 'glasur': (.05, .06, .05), 'kalk': (.85, .83, .76), 'putzw': (.86, .84, .78),
          'reifen': (.03, .03, .03), 'radlack': (.05, .06, .08), 'korb': (.42, .30, .18), 'speiche': (.3, .31, .32), 'beton': (.62, .61, .58), 'teer': (.07, .07, .08), 'schiefer': (.3, .31, .33), 'dunkelgruen': (.05, .12, .08), 'strek': (.42, .20, .14), 'ziegelw': (.62, .34, .24), 'ziegela': (.8, .78, .7), 'kaminz': (.4, .2, .15), 'schelle': (.42, .45, .47), 'winkel': (.04, .04, .05), 'bluehweiss': (.85, .82, .72), 'kasten': (.2, .16, .12), 'blattw': (.1, .3, .08), **{'ware_' + a: (.3, .2, .1) for a in WAREN}}


def roh(K, pfad, je=6):
    """Rendert die rohen Teile in schlichten Farben, ohne zu backen und ohne Cycles: schneller Blick auf die Form (Sekunden, auch wenn die Grafikkarte belegt ist)"""
    sc = K.sc
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity, sh.cavity_type, sh.shadow_intensity = 'STUDIO', 'MATERIAL', True, True, 'BOTH', .45
    sh.show_object_outline = False
    sc.display.light_direction = (.45, -.5, .74)
    sc.display.render_aa = '8'
    for n_, m in K.mats.items():
        m['mat'].diffuse_color = (*((.36, .17, .12) if m['tint'] == 'wand' else (.05, .16, .09) if m['tint'] == 'akzent' else FARBEN.get(n_, (.5, .5, .5))), 1)
    K._grau().diffuse_color = (.50, .30, .24, 1)
    sc.world.color = (.75, .82, .9)
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    cam.data.type = 'ORTHO'
    sc.collection.objects.link(cam)
    sc.camera = cam
    nur = os.environ.get('RAMPE_NUR')
    teile = [t for t in K.teile if not t.name.startswith('v_') and (not nur or any(t.name.startswith(x) for x in nur.split(',')))]
    print('Dreiecke:', ' '.join('%s %d' % (t.name, sum(len(f[0]) - 2 for f in t.f)) for t in K.teile), 'zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile))
    mi = {m['i']: m.get('dichte', 1.) for m in K.mats.values()}
    ges = 0.
    for t in K.teile:
        v, gew = np.array(t.v, float), 0.
        for idx, m, _ in t.f:
            q = v[idx]
            gew += sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2 * mi[m] ** 2
        ges += gew
        lo, hi = t.grenzen()
        print('  %-18s %5.2f x %5.2f x %5.2f  gewichtet %5.1f m2' % (t.name, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], gew))
    print('Gewichtete Fläche %.1f m2: bei 65 %% Füllung etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.65 / ges)))
    from mathutils import Vector
    seite = 0
    while teile:
        gruppe, x, hoch, tief = [], 0., 0., 0.
        while teile and (len(gruppe) < je * 2 and x + (teile[0].grenzen()[1][0] - teile[0].grenzen()[0][0]) < 20 or not gruppe):
            b = teile.pop(0)
            lo, hi = b.grenzen()
            ob = K._objekt(b, 0)
            wd = K._wand(b, 0, lo, hi) if b.rolle not in ('anbau',) else None
            dx = x - lo[0] + (1.3 if wd else .2)
            ob.location.x = dx
            ob.location.z = -min(lo[1], 0) if not wd else 0
            if wd:
                wd.location.x = dx
                wd.scale = (1, 1, 1)
            gruppe += [ob] + ([wd] if wd else []) + zusatz(K, b, ob.location)
            x += hi[0] - lo[0] + (2.6 if wd else .5)
            hoch = max(hoch, hi[1] - min(lo[1], 0) + (.5 if wd else 0))
            tief = min(tief, lo[1])
        mitte = Vector((x / 2, 0, hoch / 2 - .2))
        cam.location = mitte + Vector((-.38, -1, .30)).normalized() * 60
        cam.rotation_euler = (mitte - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(x * 1.08, (hoch + 1.5) * 16 / 9 * 1.05)
        seite += 1
        sc.render.filepath = pfad.replace('.png', '-%s-%d.png' % (K.name, seite))
        bpy.ops.render.render(write_still=True)
        print('Roh:', sc.render.filepath)
        for o in gruppe:
            bpy.data.objects.remove(o)


def verbunden(K):
    """Blender backt gewählte Objekte eines nach dem anderen und richtet dafür jedes Mal die ganze Szene neu ein. Hier backen alle Teile als ein verbundenes Abbild in einem Zug: Minuten statt einer halben Stunde, gleiches Ergebnis.
    Die Stoffe rechnen im Raum des einzelnen Teils (Streifen, Schrift): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Stoffe lesen ihn beim Backen von dort"""
    einzeln = K._backe

    def backen(art, bild, proben, obs, aktiv=None, rand=8, **kw):
        for o in bpy.context.selected_objects:
            o.select_set(False)
        kopien = []
        if aktiv:                        # Flachbilder: die geliehenen Stücke stehen mit an ihrem Platz
            nach_ = {t.ob.name: t for t in K.teile}
            kopien = [o for ob in obs for o in zusatz(K, nach_[ob.name], ob.location)]
        for o in obs:
            c = o.copy()
            c.data = o.data.copy()
            K.sc.collection.objects.link(c)
            co = np.empty(len(c.data.vertices) * 3, np.float32)
            c.data.vertices.foreach_get('co', co)
            c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
            o.hide_render = True
            kopien.append(c)
        for c in kopien:
            c.select_set(True)
        bpy.context.view_layer.objects.active = kopien[-1]
        bpy.ops.object.join()
        ein, um = bpy.context.view_layer.objects.active, []
        for m in K.mats.values():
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
            einzeln(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)
        finally:
            for t, von, zu in um:
                t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
            me = ein.data
            bpy.data.objects.remove(ein)
            bpy.data.meshes.remove(me)
            for o in obs:
                o.hide_render = False
    K._backe = backen


def spielart(K, name, namen, regeln, kacheln, anders=None):
    """Schreibt eine Spielart: dieselben Bilder, dasselbe Netz (Feld glb), eine Auswahl der Teile (ein Teil darf mehrfach vorkommen), eigene Regeln.
    anders: {Teilname: geänderte Angaben}"""
    js = json.load(open(os.path.join(K.aus, K.name + '.alle.json'), encoding='utf-8'))
    nach_ = {t['name']: t for t in js['teile']}
    for t in K.teile if REGELN else ():  # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
        for n in [t.name] + [z for z, q in ZWILLING.items() if q == t.name]:
            if n in nach_:
                nach_[n].update(rolle=t.rolle, **{k: v for k, v in t.meta.items() if k != 'loch'})
    teile = []
    for n in namen:
        n, mehr = (n, {}) if isinstance(n, str) else n
        t = dict(nach_[n])
        for k2, v in {**(anders or {}).get(n, {}), **mehr}.items():
            if v is None:
                t.pop(k2, None)
            else:
                t[k2] = v
        teile.append(t)
    js.update(name=name, teile=teile, regeln=regeln, kacheln={k: K.kacheln[k] for k in kacheln})
    if name != K.name:
        js['glb'] = K.name
    json.dump(js, open(os.path.join(K.aus, name + '.json.neu'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in {t['name']: t for t in teile}.values())))


def backe(K, kasten=None):
    """Backt das Teile-Bild und legt die Grunddatei beiseite. kasten: {Teilname: (x0, y0, x1, y1)}: nur dieser Ausschnitt zählt für die Seite"""
    if REGELN:
        return
    netze(K)
    verbunden(K)
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    K.fertig(None)
    pfad = os.path.join(K.aus, K.name + '.json')
    js = json.load(open(pfad, encoding='utf-8'))
    js['teile'] = [t for t in js['teile'] if not t['name'].startswith('v_')]
    for t in js['teile']:
        if kasten and t['name'] in kasten:
            x0, y0, x1, y1 = kasten[t['name']]
            k, f = t['kasten'], t['flach']
            u = lambda x: f[0] + (f[2] - f[0]) * (x - k[0]) / (k[3] - k[0])
            v = lambda y: f[1] + (f[3] - f[1]) * (y - k[1]) / (k[4] - k[1])
            t['flach'] = [round(u(x0), 5), round(v(y0), 5), round(u(x1), 5), round(v(y1), 5)]
            t['kasten'] = [x0, y0, k[2], x1, y1, k[5]]
    teile = {t.name: t for t in K.teile}
    for z, n in ZWILLING.items():        # derselbe Giebel ohne Hebebalken: eigenes Netz, aber dasselbe Bild für die Ferne
        lo, hi = grenzen(teile[n], BALKEN)
        t = json.loads(json.dumps(next(t for t in js['teile'] if t['name'] == n)))
        assert abs(lo[0] - t['kasten'][0]) < .002 and abs(hi[1] - t['kasten'][4]) < .002, (z, lo, hi, t['kasten'])
        t.update(name=z, dreiecke=K.zwillinge[z], kasten=[*t['kasten'][:2], round(float(lo[2]), 3), *t['kasten'][3:5], round(float(hi[2]), 3)])
        js['teile'].append(t)
    json.dump(js, open(os.path.join(K.aus, K.name + '.alle.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.remove(pfad)


def fertig(K, namen):
    """Erst wenn alle Spielarten geschrieben sind, die Dateien umbenennen"""
    for n in namen:
        os.replace(os.path.join(K.aus, n + '.json.neu'), os.path.join(K.aus, n + '.json'))


# =====================================================================================================================
# Teile, die mehrere Sätze brauchen: Türen, Ladenfronten, Bänder, Anbauten
# =====================================================================================================================
def tuer_holz(K):
    """Haustür: dunkelgrün, mit Oberlicht und weißer hölzerner Umrahmung samt Gesims"""
    WT, HT, HF = 1.04, 2.41, 2.0
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.05, gewicht=3, boden=1)
    b.zug([(0, 0), (0, -.05)], LT[1:] + LT[:1], 'weiss', zu=False)
    b.zug([(0, -.05), (-.07, -.05), (-.07, -.13)], LT[1:] + LT[:1], 'weiss', zu=False)
    xa, xb = -WT / 2 + .07, WT / 2 - .07
    b.quader(xa, HF, -.13, xb, HF + .06, -.05, 'weiss', ohne='hlr')
    Q(b, xa, 0, xb, HF, -.12, 'lack')
    for x0, x1 in ((xa + .09, -.04), (.04, xb - .09)):   # Füllungen
        b.quader(x0, .22, -.12, x1, .82, -.105, 'lack', ohne='h')
        b.quader(x0, 1.02, -.12, x1, HF - .14, -.105, 'lack', ohne='h')
    Q(b, -.11, .89, .11, .95, -.117, 'messing')           # Briefschlitz
    b.dreh([(.0, 0), (.03, .0), (.04, .025), (.025, .05), (.0, .055)], xb - .05, -.12, 6, 'messing', y0=1.0)
    Q(b, xa, HF + .06, xb, HT - .07, -.115, 'glas')       # Oberlicht mit Fächer
    for i in range(1, 6):
        t = math.pi * i / 6
        c, s = math.cos(t), math.sin(t)
        r0, r1 = .10, min((xb - .01) / max(abs(c), 1e-6), (HT - .07 - HF - .07) / max(s, 1e-6))
        b.viereck((r0 * c + s * .009, HF + .06 + r0 * s - c * .009, -.11), (r1 * c + s * .009, HF + .06 + r1 * s - c * .009, -.11), (r1 * c - s * .009, HF + .06 + r1 * s + c * .009, -.11), (r0 * c - s * .009, HF + .06 + r0 * s + c * .009, -.11), 'weiss')
    b.flaeche([(.10 * math.cos(math.pi * i / 6), HF + .06 + .10 * math.sin(math.pi * i / 6), -.108) for i in range(7)], 'weiss')
    for s in (-1, 1):   # Pilasterbretter
        x0, x1 = sorted((s * WT / 2, s * (WT / 2 + .18)))
        b.quader(x0, 0, 0, x1, HT, .03, 'weiss', ohne='hu')      # beginnt auf der Schwelle: darunter lägen beide in einer Ebene
    b.profil([(0, HT), (.035, HT), (.035, HT + .06), (.07, HT + .08), (.13, HT + .12), (.13, HT + .16), (.10, HT + .19), (0, HT + .19)], -WT / 2 - .19, WT / 2 + .19, 'weiss', enden=True)
    b.quader(-WT / 2 - .18, -.05, -.14, WT / 2 + .18, 0, .30, 'hart', ohne='hu')      # die Schwelle reicht bis unter das Türblatt


def tuer_zwei(K):
    """Zweiflüglige Tür des 19. Jahrhunderts mit vergitterten Scheiben, Steinrahmen"""
    WD, HD, HG = 1.24, 2.40, 2.0
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LD, sitz=.05, gewicht=2, boden=1)
    b.zug([(.15, 0), (.15, .035), (0, .035), (0, -.14)], LD[1:] + LD[:1], 'stein', zu=False)
    b.quader(-WD / 2, HG, -.14, WD / 2, HG + .06, -.08, 'weiss', ohne='hlr')
    Q(b, -WD / 2, HG + .06, WD / 2, HD, -.125, 'glas')
    Q(b, -.012, HG + .06, .012, HD, -.119, 'weiss')
    Q(b, -WD / 2, 0, WD / 2, HG, -.13, 'lack')
    b.quader(-.02, 0, -.13, .02, HG, -.105, 'lack', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .07, s * (WD / 2 - .07)))
        b.quader(x0, .18, -.13, x1, .80, -.115, 'lack', ohne='h')
        Q(b, x0, .98, x1, HG - .14, -.126, 'glas')
        for i in range(4):
            x = x0 + (i + .5) * (x1 - x0) / 4
            Q(b, x - .008, .98, x + .008, HG - .14, -.12, 'eisen')
        Q(b, x0, 1.45, x1, 1.47, -.12, 'eisen')
        b.dreh([(.0, 0), (.025, .0), (.035, .02), (.02, .045), (.0, .05)], s * .045, -.105, 6, 'messing', y0=1.02)
    b.quader(-WD / 2 - .16, HD + .15, 0, WD / 2 + .16, HD + .21, .08, 'stein', ohne='h')
    b.quader(-WD / 2 - .15, -.05, -.15, WD / 2 + .15, 0, .30, 'hart', ohne='hu')


def tuer_bogen(K):
    """Bogentür des 17. Jahrhunderts: Sandsteingewände mit Schlussstein, breite Kassettentür, Fächer im Bogen"""
    WC, HC, SC, ZC = 1.12, 2.02, .24, .14
    LC = bogen('segment', -WC / 2, WC / 2, 0, HC, SC, n=8)
    b = K.teil('eg_tuer_c', 'eg', art='tuer', loch=LC, sitz=.04, gewicht=1.8, boden=1)
    b.zug([(0, 0), (0, -.16)], LC[1:] + LC[:1], 'stein', zu=False)
    bogenband(b, LC, ZC, 'stein', .02)
    for s in (-1, 1):
        x0, x1 = sorted((s * WC / 2, s * (WC / 2 + ZC)))
        b.quader(x0, 0, 0, x1, HC, .02, 'stein', ohne='hou')
        b.quader(x0 - (.015 if s < 0 else -.004), HC - .06, 0, x1 + (.015 if s > 0 else -.004), HC + .04, .05, 'stein', ohne='h')     # Kämpferstein
    b.flaeche([(-.07, HC + SC - .02, .05), (.07, HC + SC - .02, .05), (.10, HC + SC + .19, .05), (-.10, HC + SC + .19, .05)], 'stein')
    for s in (-1, 1):
        nach(b, [(s * .07, HC + SC - .02, .05), (s * .07, HC + SC - .02, .0), (s * .10, HC + SC + .19, .0), (s * .10, HC + SC + .19, .05)], (s, 0, 0), 'stein')
    nach(b, [(-.10, HC + SC + .19, .0), (.10, HC + SC + .19, .0), (.10, HC + SC + .19, .05), (-.10, HC + SC + .19, .05)], (0, 1, 0), 'stein')
    b.scheibe(LC, -.15, 'glas')
    KC = 1.86
    Q(b, -WC / 2, 0, WC / 2, KC, -.13, 'lack')
    b.quader(-WC / 2, KC, -.15, WC / 2, KC + .06, -.09, 'weiss', ohne='hlr')
    for i in range(1, 6):
        t = math.pi * i / 6
        c, s_ = math.cos(t), math.sin(t)
        r1 = min(.54 / max(abs(c), 1e-6), (HC + SC - KC - .07) / max(s_, 1e-6))
        Pf = lambda r, q: (r * c + q * s_, KC + .06 + r * s_ - q * c, -.143)
        b.viereck(Pf(.02, .009), Pf(r1, .009), Pf(r1, -.009), Pf(.02, -.009), 'weiss')
    for s in (-1, 1):                    # Kassetten: je Seite drei Felder
        x0, x1 = sorted((s * .05, s * (WC / 2 - .08)))
        for y0, y1 in ((.14, .56), (.66, 1.12), (1.22, 1.76)):
            b.quader(x0, y0, -.13, x1, y1, -.112, 'lack', ohne='h')
    b.dreh([(.0, 0), (.028, .0), (.038, .022), (.022, .046), (.0, .05)], .42, -.13, 6, 'messing', y0=1.17 - .0)
    b.quader(-WC / 2 - ZC, -.04, -.16, WC / 2 + ZC, 0, .28, 'hart', ohne='hu')


def tuer_kloen(K):
    """Klöntür: quer geteilte Brettertür unter einer Rollschicht, für niedrige Häuser und Speicher"""
    WK_, HK_ = 1.0, 2.0
    LK_ = bogen('gerade', -WK_ / 2, WK_ / 2, 0, HK_)
    b = K.teil('eg_tuer_n', 'eg', art='tuer', loch=LK_, sitz=.04, gewicht=.7, boden=1)
    b.zug([(0, 0), (0, -.05)], LK_[1:] + LK_[:1], 'leib', zu=False)
    b.zug([(0, -.05), (-.07, -.05), (-.07, -.13)], LK_[1:] + LK_[:1], 'weiss', zu=False)
    xa, xb = -WK_ / 2 + .07, WK_ / 2 - .07
    Q(b, xa, 0, xb, 1.06, -.12, 'bretter')
    b.quader(xa, 1.06, -.12, xb, 1.12, -.09, 'lack', ohne='hlr')                       # Tropfleiste auf der unteren Hälfte
    Q(b, xa, 1.12, xb, HK_ - .07, -.12, 'bretter')
    fluegel(b, -.24, .24, 1.28, HK_ - .20, -.105, 2, 2, fb=.035, sb=.02)
    for y in (.22, .86):
        Q(b, xa, y - .025, xb - .18, y + .025, -.115, 'eisen')
    b.quader(xb - .13, .95, -.12, xb - .09, 1.02, -.08, 'eisen', ohne='h')
    strek(b, WK_, HK_, h=.16)
    b.quader(-WK_ / 2 - .05, -.04, -.14, WK_ / 2 + .05, 0, .24, 'hart', ohne='hu')


def tor(K):
    """Speichertor: Bogen, zwei Brettflügel mit langen Bändern"""
    WP, HP = 1.9, 2.15
    LP = bogen('segment', -WP / 2, WP / 2, 0, HP, .28, n=8)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LP, sitz=.04, gewicht=2, boden=1, breit=1)
    b.zug([(0, 0), (0, -.14)], LP[1:] + LP[:1], 'leib', zu=False)
    bogenband(b, LP, .20, 'strek')
    b.scheibe(LP, -.14, 'bretter')
    b.quader(-.015, 0, -.14, .015, HP + .27, -.115, 'bretter', ohne='hou')
    for s in (-1, 1):
        for y in (.35, 1.1, 1.85):
            x0, x1 = sorted((s * WP / 2, s * .25))
            Q(b, x0, y - .03, x1, y + .03, -.134, 'eisen')
        for h_ in (.5, HP - .1):   # Prellsteine und Angelsteine aus Blaustein
            b.quader(s * WP / 2 - .09, h_ - .12, 0, s * WP / 2 + .09, h_ + .12, .03, 'hart', ohne='h')
    b.quader(-WP / 2 - .1, -.04, -.16, WP / 2 + .1, 0, .2, 'hart', ohne='hu')


BL = 2.0                                 # Breite eines Ladenfelds; die Seite dehnt es auf die Feldbreite


def laeden(K, woerter):
    """Ladenfronten aus Holz: füllen das ganze Feld vom Boden bis zur Decke, mehrere Felder ergeben eine durchgehende Front. Rahmen, Schildband und Oberlicht sind für alle gleich, nur die Auslage wechselt"""
    innen(K)
    z0, xa, xb = -.16, -BL / 2 + .07, BL / 2 - .07
    k = K._neu('stoff', None, .6)        # Markisentuch: Ecru mit graugrünen Streifen
    st = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .24)), .5)), .23, .27, 0, 1)
    c, r, nrm = K._altern(k, k.mix(st, (.70, .64, .50), (.26, .33, .28)), .85, .4, .1, .2, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)

    b = vorlage(K, 'ladenkopf', voll=1, boden=1)
    for s in (-1, 1):                    # schmale Pfosten am Feldrand
        x0, x1 = sorted((s * BL / 2, s * (BL / 2 - .07)))
        b.quader(x0, 0, z0, x1, 3.0, .04, 'lack', ohne='hou')
    b.profil([(0, 3.0), (.05, 3.0), (.05, 3.46), (.09, 3.50), (.20, 3.56), (.22, 3.62), (.22, 3.68), (.18, 3.70), (0, 3.70)], -BL / 2, BL / 2, 'weissg', enden=True)   # Schildband und Gesims
    Q(b, -BL / 2 + .1, 3.07, BL / 2 - .1, 3.40, .053, 'lack')
    b = vorlage(K, 'ladenfenster', voll=1, boden=1)
    b.quader(xa, 0, z0, xb, .52, -.02, 'lack', ohne='hlru')     # Brüstung mit zwei Füllungen
    for x0, x1 in ((xa + .10, -.05), (.05, xb - .10)):
        b.quader(x0, .10, -.02, x1, .42, -.006, 'lack', ohne='h')
    b.quader(xa, .52, z0, xb, .58, .0, 'hart', ohne='hlr')
    Q(b, xa, 1.30, xb, 2.36, z0 + .02, 'innen')                  # über der Auslage: der dämmrige Laden
    Q(b, xa, .58, xa + .04, 2.36, z0 + .03, 'lack')
    Q(b, xb - .04, .58, xb, 2.36, z0 + .03, 'lack')
    b.quader(xa, 2.36, z0, xb, 2.44, -.04, 'lack', ohne='hlr')
    fluegel(b, xa, xb, 2.44, 3.0, z0 + .04, 5, 1, glas='bleiglas', rahmen='lack', fb=.035, sb=.025)

    def laden(name, tuer=False, ware='dosen', markise=False, **meta):
        b = K.teil(name, 'eg', art='laden', voll=1, breite=BL, boden=1, **meta)
        zi = z0 - (.25 if tuer else 0)
        nach(b, [(-BL / 2, 3.0, .0), (BL / 2, 3.0, .0), (BL / 2, 3.0, zi), (-BL / 2, 3.0, zi)], (0, -1, 0), 'weiss')     # Decke hinter dem Schildband
        leihe(b, 'ladenkopf')
        if tuer:
            Q(b, xa, 0, xb, 3.0, zi, 'schau')                    # zurückgesetzter Eingang
            nach(b, [(xa, 0, zi), (xa, 0, z0), (xa, 3.0, z0), (xa, 3.0, zi)], (1, 0, 0), 'weiss')     # nur bis zum Pfosten: davor liegt dessen Seite in derselben Ebene
            nach(b, [(xb, 0, z0), (xb, 0, zi), (xb, 3.0, zi), (xb, 3.0, z0)], (-1, 0, 0), 'weiss')
            nach(b, [(xa, .02, zi), (xb, .02, zi), (xb, .02, .0), (xa, .02, .0)], (0, 1, 0), 'hart')
            for x0, x1 in ((xa, -.48), (.48, xb)):
                Q(b, x0, 0, x1, 3.0, zi + .005, 'lack')
            Q(b, -.48, 2.2, .48, 2.28, zi + .01, 'lack')
            fluegel(b, -.44, .44, .0, 2.2, zi + .02, 1, 1, fb=.09, rahmen='lack', glas='schau')
            Q(b, -.35, .09, .35, .50, zi + .014, 'lack')
            b.dreh([(.0, 0), (.02, .0), (.02, .30), (.0, .30)], .30, zi + .04, 4, 'messing', y0=.95)
        else:
            leihe(b, 'ladenfenster')
            Q(b, xa, .58, xb, 1.30, z0 + .02, auslage(K, ware, .58))
        if markise:
            MY, MZ = 2.98, 1.15
            beide(b, [(-BL / 2 + .02, MY - .55, MZ), (BL / 2 - .02, MY - .55, MZ), (BL / 2 - .02, MY, .06), (-BL / 2 + .02, MY, .06)], 'stoff')
            beide(b, [(-BL / 2 + .02, MY - .72, MZ), (BL / 2 - .02, MY - .72, MZ), (BL / 2 - .02, MY - .55, MZ), (-BL / 2 + .02, MY - .55, MZ)], 'stoff')
            for x in (-BL / 2 + .05, BL / 2 - .05):
                stange(b, (x, MY - .56, MZ), (x, MY - .9, .06), .02, 'eisen')
    for ware in WAREN:
        laden('eg_laden_' + ware, ware=ware, markise=ware in ('blumen', 'kaese'), gewicht=.8)
    laden('eg_laden_tuer', tuer=True, gewicht=1.6, neutral=1)
    for w in dict.fromkeys(woerter):     # Wort auf dem Schildband: genauso gelegt und gedehnt wie der Laden darunter
        ware, *malen = LADEN[w]
        b = K.teil('anbau_wort_' + kurz(w), 'anbau', platz='mitte', dehnen=1, an=['eg_laden_' + ware], anteil=1, geschosse='eg', vorn=1, fern=1)
        Q(b, -BL / 2 + .1, 3.07, BL / 2 - .1, 3.40, .060, schildstoff(K, w, 3.085, 1.5, .30, *malen))


def baender(K):
    b = K.teil('sims', 'sims', breite=1.6)       # schmales weißes Gesims am Fuß des Giebels und unter der Traufe
    b.profil([(0, -.19), (.03, -.19), (.03, -.11), (.09, -.07), (.12, -.03), (.10, 0), (0, 0)], 0, 1.6, 'weiss')
    b = K.teil('sims_t', 'sims', breite=1.6, traufe=1)       # hölzerner Rinnenkasten unter einer wirklichen Traufe; bleibt unter der Dachfläche
    b.profil([(0, -.32), (.03, -.32), (.03, -.24), (.13, -.21), (.17, -.17), (.17, -.115), (.15, -.115), (0, .02)], 0, 1.6, 'weiss')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)     # Blaustein
    b.profil([(0, 0), (.04, 0), (.04, .26), (.025, .30), (0, .30)], 0, 2.0, 'hart')
    b = K.teil('band', 'band', breite=2.0)       # Specklage: heller Steinstreifen im Ziegel
    b.profil([(0, -.045), (.018, -.045), (.018, .045), (0, .045)], 0, 2.0, 'stein')


def kamin(K, name='dach_kamin'):
    b = K.teil(name, 'dach', art='kamin', gewicht=1)
    b.quader(-.30, -.9, -.24, .30, 1.45, .24, 'kaminz', ohne='uo')
    b.quader(-.34, 1.45, -.28, .34, 1.53, .28, 'stein')
    for x in (-.14, .14):
        b.dreh([(.085, 1.53), (.10, 1.57), (.075, 1.86), (.09, 1.89), (.06, 1.90), (.06, 1.84)], x, 0, 6, 'ton')
        nach(b, [(x + .06 * math.cos(math.pi * i / 3), 1.845, .06 * math.sin(math.pi * i / 3)) for i in range(6)], (0, 1, 0), 'dunkel')


def eisenanker(K):
    b = K.teil('anbau_anker', 'anbau', platz='grenze', hoehe=.0, anteil=.92, geschosse='og')   # Maueranker auf Höhe der Balkenlage
    b.quader(-.017, -.24, 0, .017, .24, .03, 'eisen', ohne='h')
    b.quader(-.05, -.03, 0, .05, .03, .022, 'eisen', ohne='h')


def lampe(K, hoehe=2.75, anteil=.07):
    laterne(K.teil('anbau_lampe', 'anbau', hoehe=hoehe, anteil=anteil))


def ausleger(K):
    K.farbton('gold', (.62, .42, .10), rau=.35, schmutz=.35, var=.12, dichte=1.6)
    K.farbton('tafel', (.020, .034, .026), rau=.45, schmutz=.3, var=.1, dichte=1.2)
    for name, bild_ in (('anbau_schild', 'brezel'), ('anbau_schild_b', 'tasse')):     # Aushängeschild am Eisenarm, quer zur Wand: die goldene Brezel der Bäcker oder eine Tasse
        b = K.teil(name, 'anbau', platz='grenze', hoehe=3.62, anteil=.09, geschosse='eg')
        stange(b, (0, .42, .0), (0, .42, .88), .025, 'eisen')
        stange(b, (0, .10, .0), (0, .42, .42), .02, 'eisen')
        b.quader(-.04, -.02, 0, .04, .50, .015, 'eisen', ohne='h')
        P = lambda u, v, w: (w, .06 + v, .54 - u)
        for u in ((-.13, .13) if bild_ == 'brezel' else (0,)):
            stange(b, P(u, .17 if bild_ == 'brezel' else .25, 0), P(u, .36, 0), .014, 'eisen')
        if bild_ == 'brezel':
            m = 20
            q = [P(-.088 * (math.sin(t) + 2 * math.sin(2 * t)), -.088 * (math.cos(t) - 2 * math.cos(2 * t)) * .92, .028 * math.sin(3 * t)) for t in (2 * math.pi * i / m for i in range(m))]
            for i in range(m):
                stange(b, q[i], q[(i + 1) % m], .062, 'gold')
        else:
            walze(b, 0, 0, .27, -.018, .018, 'tafel', 14, ort=P, hinten=True)
            for w_ in (-1, 1):
                nm = (w_, 0, 0)
                nach(b, [P(u, v, w_ * .022) for u, v in ((-.10, -.10), (.08, -.10), (.13, .06), (-.15, .06))], nm, 'gold')
                nach(b, [P(u, v, w_ * .022) for u, v in ((-.17, -.15), (.15, -.15), (.12, -.12), (-.14, -.12))], nm, 'gold')
                for (ua, va), (ub, vb) in (((.115, .04), (.18, .03)), ((.18, .03), (.175, -.05)), ((.175, -.05), (.095, -.06))):
                    d = np.array((vb - va, ua - ub)) / math.hypot(ub - ua, vb - va) * .011
                    nach(b, [P(ua - d[0], va - d[1], w_ * .022), P(ub - d[0], vb - d[1], w_ * .022), P(ub + d[0], vb + d[1], w_ * .022), P(ua + d[0], va + d[1], w_ * .022)], nm, 'gold')
                for u in (-.06, .0, .06):
                    nach(b, [P(u - .010, .09, w_ * .022), P(u + .008, .09, w_ * .022), P(u + .022, .17, w_ * .022), P(u + .006, .17, w_ * .022)], nm, 'gold')


def gaube(K, name, GW, GH, neig, giebel=0., nx=2, ny=2, teile=1, gewicht=1, holz='weiss', luke_=False):
    """Dachgaube: Ursprung auf der Dachfläche, x längs der Traufe, z zur Traufe hin. giebel: Neigung des eigenen Satteldachs in Grad, 0 = flaches Zinkdach (die breite holländische Dakkapel). holz: Anstrich, luke_: Ladeluke mit Hebebalken statt Fenster"""
    tan, ZG = math.tan(R(neig)), .30
    YR = -tan * ZG                       # Dachfläche unter der Front
    YT = YR + GH
    e_ = GW / 2 + .09                    # Umriss von vorn für die Ferne
    kern = [[-GW / 2, YR], [GW / 2, YR], [GW / 2, YT], [e_, YT - .09 * math.tan(R(giebel))], [0, YT + GW / 2 * math.tan(R(giebel))], [-e_, YT - .09 * math.tan(R(giebel))], [-GW / 2, YT]] if giebel else [[-GW / 2, YR], [GW / 2, YR], [e_, YT + .12], [-e_, YT + .12]]
    b = K.teil(name, 'dach', art='gaube', gewicht=gewicht, neigung=neig, kern=[[round(q, 3) for q in r] for r in kern], kernton='#d9d4c8' if holz == 'weiss' else '#2c3f33', **({'dachton': 1} if giebel else {}))
    for s in (-1, 1):                    # Wangen, reichen etwas unter die Dachfläche
        x = s * GW / 2
        nach(b, [(x, YR - .14, ZG), (x, YT - .02, -(YT - .02) / tan), (x, YT - .02, ZG)], (s, 0, 0), holz)
    if luke_:
        Q(b, -GW / 2, YR - .14, GW / 2, YT - .10, ZG, holz)
        leihe(b, 'lukeg', dy=YR + .13, dz=ZG)
        # kein Hebebalken: Er reicht vom Dach nicht über die Fassade, und das Haussystem hielte seine Länge in der Ferne für die Gaubenfront
    else:
        Q(b, -GW / 2, YR - .14, GW / 2, YR + .12, ZG, holz)
        wb = (GW - .12) / teile
        for i in range(teile):
            fluegel(b, -GW / 2 + .06 + i * wb, -GW / 2 + .06 + (i + 1) * wb, YR + .12, YT - .10, ZG, nx, ny, fb=.05)
        Q(b, -GW / 2, YR + .12, -GW / 2 + .06, YT - .10, ZG, holz)
        Q(b, GW / 2 - .06, YR + .12, GW / 2, YT - .10, ZG, holz)
    if not giebel:
        Q(b, -GW / 2, YT - .10, GW / 2, YT, ZG, holz)
        b.quader(-GW / 2 - .09, YT, -(YT + .0) / tan - .05, GW / 2 + .09, YT + .12, ZG + .12, 'weissg', ohne='ho')
        b.viereck((-GW / 2 - .09, YT + .12, ZG + .12), (GW / 2 + .09, YT + .12, ZG + .12), (GW / 2 + .09, YT + .12, -(YT + .12) / tan), (-GW / 2 - .09, YT + .12, -(YT + .12) / tan), 'zink')
        return b
    tg, e = math.tan(R(giebel)), GW / 2 + .09
    YF, ye, zf = YT + GW / 2 * tg, YT - .09 * tg, ZG + .10
    b.flaeche([(-GW / 2, YT - .10, ZG), (GW / 2, YT - .10, ZG), (GW / 2, YT, ZG), (0, YF, ZG), (-GW / 2, YT, ZG)], holz)
    for s in (-1, 1):
        nach(b, [(s * e, ye, zf), (s * e, ye, -ye / tan), (0, YF + .01, -YF / tan), (0, YF + .01, zf)], (s, 1, 0), 'pfanne')
        nach(b, [(s * e, ye, zf), (0, YF + .01, zf), (0, YF - .07, zf), (s * e, ye - .07, zf)], (0, 0, 1), holz)   # Windbrett
    return b


# ---------- Giebel ----------
ZF, ZR = .03, -.28                       # Vorder- und Rückseite der Giebelscheibe


def oben_bei(pfad, x):
    """Höhe des Giebelumrisses an der Stelle x"""
    ys = [ya + (yb - ya) * (x - xa) / (xb - xa) for (xa, ya), (xb, yb) in zip(pfad, pfad[1:]) if min(xa, xb) <= x <= max(xa, xb) and abs(xb - xa) > 1e-9]
    return max(ys) if ys else 0.


def breite_bei(pfad, y):
    """Linker und rechter Rand des Giebels in der Höhe y"""
    xs = [xa + (xb - xa) * (y - ya) / (yb - ya) for (xa, ya), (xb, yb) in zip(pfad, pfad[1:]) if min(ya, yb) <= y <= max(ya, yb) and abs(yb - ya) > 1e-9]
    return min(xs), max(xs)


def durchbrochen(b, umriss, loecher, z, mat):
    """Ebene Fläche mit Löchern, nach vorn gerichtet"""
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    alle = [umriss] + list(loecher)
    pk = [q for p in alle for q in p]
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in p] for p in alle]):
        d = [pk[i] for i in t]
        if abs((d[1][0] - d[0][0]) * (d[2][1] - d[0][1]) - (d[2][0] - d[0][0]) * (d[1][1] - d[0][1])) > 1e-7:
            nach(b, [(x, y, z) for x, y in d], (0, 0, 1), mat)


def halbgiebel(K, name, h, tan, re, vorn='ziegel', flanke='ziegelh', mitte=(), nischen=(), grund='kalk', tiefe=.10, leib='leib', deckt=True):
    """Rechte Hälfte einer Giebelscheibe als Vorlage, x von der Mitte aus gezählt; der Giebel setzt sie zweimal, einmal gespiegelt. re: Umriss von (h, 0) hinauf bis zur Mitte (0, oben).
    mitte: Nischen auf der Mittelachse, nischen: Nischen daneben (Umrisse gegen den Uhrzeigersinn), grund: Stoff ihrer Rückseite"""
    b = vorlage(K, name, frei=True)
    for i in range(1, 40) if deckt else ():      # der Giebel muss das Dach dahinter überall decken
        x = h * i / 40
        assert oben_bei(re, x) >= (h - x) * tan + .13, (name, x, oben_bei(re, x), (h - x) * tan)
    um, haelften = [(0, 0)] + list(re), []
    for L in sorted(mitte, key=lambda L: -L[0][1]):
        q = [(0, L[0][1])] + [p for p in L[1:] if p[0] > 1e-6] + [(0, max(p[1] for p in L))]
        haelften.append(q)
        um += q[::-1]
    durchbrochen(b, um, nischen, ZF, vorn)
    b.flaeche([(x, y, ZR) for x, y in reversed([(0, 0)] + list(re))], 'ziegelh')
    if flanke:
        b.zug([(0, ZR), (0, ZF)], re, flanke, zu=False)
    for q in haelften:
        b.zug([(0, ZF), (0, ZF - tiefe)], q, leib, zu=False)
        b.scheibe(q, ZF - tiefe, grund)
    for L in nischen:
        b.zug([(0, ZF), (0, ZF - tiefe)], L, leib)
        b.scheibe(L, ZF - tiefe, grund)
    return b


def staffeln(h, c, n, tan, auf, oben):
    """Umriss eines halben Treppengiebels: n Stufen zwischen h und der halben Breite c des Aufsatzes"""
    sw = (h - c) / n
    ys = [(i + 1) * sw * tan + auf for i in range(n)]
    re = [(h, 0)]
    for i in range(n):
        re += [(h - i * sw, ys[i]), (h - (i + 1) * sw, ys[i])]
    return re + [(c, oben), (0, oben)], ys, sw


def platten(b, h, c, sw, ys, oben, mat, d=.065, ueber=.035):
    """Abdeckplatten auf den Stufen"""
    for i, y in enumerate(ys):
        b.quader(h - (i + 1) * sw, y, ZR - .02, h - i * sw + ueber, y + d, ZF + .04, mat, ohne='ul')
    b.quader(0, oben, ZR - .02, c + ueber, oben + d, ZF + .04, mat, ohne='ul')


def paar(b, name, h):
    """Beide Hälften eines Giebels: die Vorlage rechts und ihr Spiegelbild links"""
    leihe(b, name, dx=h)
    leihe(b, name, dx=h, spiegel=True)


def luke(b, cx, y0, w, h, z=ZF, rahmen='weiss', mat='bretter'):
    """Bodenluke im Giebel: zwei Brettläden in der Akzentfarbe im weißen Rahmen"""
    b.quader(cx - w / 2 - .07, y0 - .07, z, cx + w / 2 + .07, y0 + h + .07, z + .03, rahmen, ohne='h')
    b.quader(cx - w / 2, y0, z + .03, cx - .008, y0 + h, z + .045, mat, ohne='h')
    b.quader(cx + .008, y0, z + .03, cx + w / 2, y0 + h, z + .045, mat, ohne='h')
    for s in (-1, 1):   # Bänder
        for y in (y0 + h * .2, y0 + h * .8):
            Q(b, cx + s * w / 2 - (.30 if s > 0 else 0), y - .02, cx + s * w / 2 + (.30 if s < 0 else 0), y + .02, z + .05, 'eisen')


def giebelfenster(b, cx, y0, w, h, nx=2, ny=3, z=ZF, rahmen='weiss'):
    b.quader(cx - w / 2 - .07, y0 - .07, z, cx + w / 2 + .07, y0 + h + .07, z + .03, rahmen, ohne='h')
    fluegel(b, cx - w / 2, cx + w / 2, y0, y0 + h, z + .046, nx, ny, fb=.04)      # die Scheibe liegt 12 mm hinter den Sprossen und muss noch vor dem Rahmenbrett bleiben


def anker(b, x, y, z=ZF, h=.42):
    """Maueranker: das Eisen, das die Balken hält"""
    b.quader(x - .016, y - h / 2, z, x + .016, y + h / 2, z + .03, 'eisen', ohne='h')


def lukenvorlagen(K, gruen=True):
    """Ladeluken und Hebebalken: einmal gebacken, an jedem Giebel benutzt"""
    luke(vorlage(K, 'luke'), 0, 0, .95, 1.47, z=0)
    luke(vorlage(K, 'lukek'), 0, 0, .56, .79, z=0)
    if gruen:                            # an Teilen, deren Akzentfarbe das Dach braucht
        luke(vorlage(K, 'lukeg'), 0, 0, .70, 1.02, z=0, mat='dunkelgruen')
    for name, mat in (('balken', 'lack'),) + ((('balkeng', 'dunkelgruen'),) if gruen else ()):
        b, lang = vorlage(K, name), 1.02
        b.quader(-.065, -.085, 0, .065, .085, lang, mat, ohne='h')       # der Balken, an dem Möbel und Waren in die Häuser gezogen werden, mit Haken
        b.quader(-.09, -.11, 0, .09, .11, .05, 'weiss', ohne='h')
        stange(b, (0, -.085, lang - .13), (0, -.40, lang - .13), .022, 'eisen')
        b.quader(-.04, -.47, lang - .15, .04, -.40, lang - .11, 'eisen')


def walmgiebel(K, name, B, tan, gewicht, fuell, auf=.14, holz='weissg', **meta):
    """Gerades Kranzgesims (Lijstgevel), darüber fällt das Dach als Walm zur Straße: mit denselben Hohlpfannen und in derselben Farbe wie das Hauptdach. fuell(b, mitte, gy): was in der Gaube sitzt"""
    b = K.teil(name, 'krone', breite=B, gleich=1, gewicht=gewicht, dachton=1, **meta)
    b.profil([(0, 0), (.06, 0), (.06, .46), (.10, .52), (.34, .58), (.40, .66), (.40, .76), (.36, .82), (0, .82)], 0, B, holz, enden=True)
    n = round((B - .9) / 1.38)
    for i in range(n + 1):               # Konsolen
        x = .45 + i * (B - .9) / n
        b.flaeche([(x - .07, .52, .06), (x - .07, .52, .32), (x - .07, .34, .26), (x - .07, .10, .10), (x - .07, .10, .06)][::-1], holz)
        b.flaeche([(x + .07, .52, .06), (x + .07, .52, .32), (x + .07, .34, .26), (x + .07, .10, .10), (x + .07, .10, .06)], holz)
        b.viereck((x - .07, .10, .10), (x + .07, .10, .10), (x + .07, .34, .26), (x - .07, .34, .26), holz)
        b.viereck((x - .07, .34, .26), (x + .07, .34, .26), (x + .07, .52, .32), (x - .07, .52, .32), holz)
        if i < n:                        # Felder im Fries
            m = x + (B - .9) / n / 2
            b.quader(m - (B - .9) / n * .31, .14, .06, m + (B - .9) / n * .31, .40, .075, holz, ohne='h')
    x0, m, spitze = (.82 - auf - .04) / tan, B / 2, B / 2 * tan + .04 + auf      # die Dachfläche folgt dem Dach dahinter eine Handbreit darüber und schließt oben und an den Graten an: so bleibt auch von hinten nichts offen
    b.flaeche([(x0, .82, .30), (B - x0, .82, .30), (m, spitze, .02)], 'pfanne')
    for s in (-1, 1):
        X = lambda x: m + s * (m - x)
        nach(b, [(X(x0), .82, .30), (m, spitze, .02), (m, spitze, -.26), (X(x0), .82, -.26)], (s, 1, 0), 'zink')
        nach(b, [(X(x0), .82, -.26), (m, spitze, -.26), (m, spitze - .22, -.26), (X(x0), .60, -.26)], (0, 0, -1), 'zink')
        nach(b, [(X(0), 0, -.02), (X(x0), 0, -.02), (X(x0), .82, -.02), (X(0), .82, -.02)], (0, 0, -1), 'zink')   # Rückseite des Gesimses über der Traufe
        stange(b, (X(x0 - .04), .80, .27), (m, spitze + .03, .02), .11, 'zink')           # Gratblech
    b.quader(m - .08, spitze - .04, -.30, m + .08, spitze + .08, .10, 'zink', ohne='u')
    gx, gy = .66, 2.52                   # Gaube auf der Mittelachse
    b.quader(m - gx, .82, .05, m + gx, gy, .36, holz, ohne='hu')
    b.profil([(.05, gy), (.36, gy), (.44, gy + .05), (.44, gy + .10), (.05, gy + .16)], m - gx - .08, m + gx + .08, holz, enden=True)
    b.flaeche([(m - gx - .08, gy + .10, .44), (m + gx + .08, gy + .10, .44), (m, gy + .52, .44)], holz)
    for s in (-1, 1):
        nach(b, [(m + s * (gx + .08), gy + .10, .44), (m + s * (gx + .08), gy + .10, .05), (m, gy + .52, .05), (m, gy + .52, .44)], (s, 1, 0), 'zink')
    fuell(b, m, gy)
    return b


# =====================================================================================================================
# Satz a: Grachtenhäuser, Ladenstraße, Speicher
# =====================================================================================================================
GB = 6.4                                 # Bezugsbreite der Giebel
NEIG = 50                                # Dachneigung
TAN = math.tan(R(NEIG))
AH = GB / 2 * TAN + .04                  # Firsthöhe über der Wandkrone bei der Bezugsbreite


def kruis(b, W, H, zu=False):
    """Kreuzstockfenster des 17. Jahrhunderts: schwerer Rahmen mit Kreuz, oben Bleiglas, unten Flügel oder geschlossene Läden"""
    kb, L = .085, bogen('gerade', -W / 2, W / 2, 0, H)
    blockrahmen(b, L, kb=kb, tief=.07)
    xa, xb, ya, yb, yk = -W / 2 + kb, W / 2 - kb, kb, H - kb, H * .60
    b.quader(-.04, ya, -TL - .07, .04, yb, -TL, 'weiss', ohne='hou')
    for x0, x1 in ((xa, -.04), (.04, xb)):
        b.quader(x0, yk - .04, -TL - .07, x1, yk + .04, -TL, 'weiss', ohne='hlr')
        Q(b, x0, yk + .04, x1, yb, -TL - .05, 'bleiglas')
        if zu:
            b.quader(x0 + .006, ya + .006, -TL - .06, x1 - .006, yk - .046, -TL - .025, 'bretter', ohne='h')
        else:
            fluegel(b, x0, x1, ya, yk - .04, -TL - .04, 1, 2, fb=.04)
    bank(b, W)
    strek(b, W, H)


def lagerteile(K):
    """Speicher: Ladeluke in der Mittelachse, kleine Bogenfenster"""
    WL, HL = 1.25, 1.95
    LL = bogen('segment', -WL / 2, WL / 2, 0, HL, .16, n=6)

    bogenstrek = lambda b, L, h=.20: bogenband(b, L, h, 'strek')   # Rollschicht, die dem Bogen folgt

    def ladeluke(b, offen):
        b.zug([(0, 0), (0, -.10)], LL, 'leib')
        b.zug([(0, -.10), (-.07, -.10), (-.07, -.16)], LL, 'weiss')
        bogenstrek(b, LL)
        b.quader(-WL / 2 - .05, -.07, 0, WL / 2 + .05, 0, .06, 'hart', ohne='h')
        innen = [(x * (WL - .14) / WL, .07 + y * (HL + .16 - .14) / (HL + .16)) for x, y in LL]
        if offen:   # Läden auf, dahinter Glastüren und ein Geländer
            b.scheibe(innen, -.15, 'glas')
            b.quader(-.03, .07, -.15, .03, HL + .08, -.12, 'weiss', ohne='hou')
            for x0, x1 in ((-WL / 2 + .07, -.03), (.03, WL / 2 - .07)):
                Q(b, x0, .07, x1, .16, -.14, 'weiss')
                Q(b, x0, HL * .55, x1, HL * .55 + .03, -.14, 'weiss')
            for s in (-1, 1):
                xa, xb = sorted((s * (WL / 2 + .02), s * (WL / 2 + .62)))
                b.quader(xa, .02, .012, xb, HL - .02, .05, 'bretter', ohne='h')
                for y in (.3, HL - .3):
                    Q(b, xa, y - .025, xb, y + .025, .054, 'eisen')
            stange(b, (-WL / 2, .95, -.03), (WL / 2, .95, -.03), .03, 'eisen')
            stange(b, (-WL / 2, .12, -.03), (WL / 2, .12, -.03), .025, 'eisen')
            for i in range(7):
                x = -WL / 2 + (i + .5) * WL / 7
                beide(b, [(x - .008, .12, -.03), (x + .008, .12, -.03), (x + .008, .95, -.03), (x - .008, .95, -.03)], 'eisen')
        else:
            b.scheibe([(x, y, ) for x, y in innen], -.12, 'bretter')
            b.quader(-.012, .07, -.12, .012, HL + .09, -.10, 'bretter', ohne='hou')
            for y in (.35, 1.0, 1.65):
                Q(b, -WL / 2 + .07, y - .03, -.05, y + .03, -.114, 'eisen')
                Q(b, .05, y - .03, WL / 2 - .07, y + .03, -.114, 'eisen')
    b = K.teil('og_luke', 'og', loch=LL, sitz=.07, gewicht=3, balkon=1)
    ladeluke(b, False)
    b = K.teil('og_luke_auf', 'og', loch=LL, sitz=.07, gewicht=2, balkon=1)
    ladeluke(b, True)

    WB, HB = .86, 1.12
    LB = bogen('segment', -WB / 2, WB / 2, 0, HB, .13, n=6)

    def bogenfenster(b, zu=False):
        b.zug([(0, 0), (0, -.09)], LB, 'leib')
        b.zug([(0, -.09), (-.06, -.09), (-.06, -.14)], LB, 'weiss')
        bogenstrek(b, LB, .19)
        innen = [(x * (WB - .12) / WB, .06 + y * (HB + .13 - .12) / (HB + .13)) for x, y in LB]
        if zu:
            b.scheibe(innen, -.105, 'bretter')
            for y in (.3, HB - .15):
                Q(b, -WB / 2 + .06, y - .025, WB / 2 - .1, y + .025, -.10, 'eisen')
        else:
            b.scheibe(innen, -.13, 'glas')
            for x in (-.12, .12):
                Q(b, x - .012, .06, x + .012, HB + .06, -.124, 'weiss')
            for y in (.34, .62, .90):
                Q(b, -WB / 2 + .06, y - .012, WB / 2 - .06, y + .012, -.124, 'weiss')
        bank(b, WB, d=.06)
    b = K.teil('og_bogen', 'og', loch=LB, sitz=1.0, gewicht=5, familie='lager')
    bogenfenster(b)
    b = K.teil('og_bogen_zu', 'og', loch=LB, sitz=1.0, gewicht=1.2, familie='lager')
    bogenfenster(b, True)


def stoep(K, SH):
    """Freitreppe: Podest vor der Tür, die Stufen laufen an der Wand entlang hinunter; Eisengeländer, darunter die Tür zum Souterrain. Beide Laufrichtungen teilen sich ein Stück"""
    b = vorlage(K, 'stoep', boden=1)
    n, tr, px, pz = 4, .25, .62, 1.0
    st = SH / (n + 1)
    b.viereck((-px, SH, 0), (-px, SH, pz), (px, SH, pz), (px, SH, 0), 'hart')
    Q(b, -px, 0, px, SH, pz, 'hart')
    b.viereck((-px, 0, 0), (-px, 0, pz), (-px, SH, pz), (-px, SH, 0), 'hart')
    stirn = [(px, 0), (px + n * tr, 0)]
    for i in range(1, n + 1):
        x, y, yo = px + (i - 1) * tr, SH - i * st, SH - (i - 1) * st
        b.viereck((x, y, pz), (x, y, 0), (x, yo, 0), (x, yo, pz), 'hart')
        b.viereck((x, y, 0), (x, y, pz), (x + tr, y, pz), (x + tr, y, 0), 'hart')
    for i in range(n, 0, -1):
        stirn += [(px + i * tr, SH - i * st), (px + (i - 1) * tr, SH - i * st)]
    stirn.append((px, SH))
    b.flaeche([(x, y, pz) for x, y in stirn], 'hart')
    xe = px + n * tr
    b.viereck((xe, 0, pz), (xe, 0, 0), (xe, st, 0), (xe, st, pz), 'hart')
    # Geländer
    gh, zg = .92, pz - .04
    pf = [(-px + .04, SH), (px - .04, SH), (xe - .06, st)]
    for x, y in pf:
        b.quader(x - .02, y, zg - .02, x + .02, y + gh + .06, zg + .02, 'eisen', ohne='u')
        b.dreh([(.0, 0), (.035, .02), (.04, .05), (.0, .10)], x, zg, 4, 'eisen', y0=y + gh + .06)
    stange(b, (pf[0][0], SH + gh, zg), (pf[1][0], SH + gh, zg), .03, 'eisen')
    stange(b, (pf[1][0], SH + gh, zg), (pf[2][0], st + gh, zg), .03, 'eisen')
    stange(b, (pf[0][0], SH + .14, zg), (pf[1][0], SH + .14, zg), .02, 'eisen')
    for i in range(1, 6):
        x = pf[0][0] + (pf[1][0] - pf[0][0]) * i / 6
        beide(b, [(x - .009, SH + .14, zg), (x + .009, SH + .14, zg), (x + .009, SH + gh, zg), (x - .009, SH + gh, zg)], 'eisen')
    for i in range(1, n):
        x = px + (i - .5) * tr
        y0 = SH - i * st
        y1 = SH + gh + (st - SH) * (x - pf[1][0]) / (pf[2][0] - pf[1][0])
        beide(b, [(x - .009, y0, zg), (x + .009, y0, zg), (x + .009, y1, zg), (x - .009, y1, zg)], 'eisen')
    stange(b, (-px + .04, SH + gh, zg), (-px + .04, SH + gh, .02), .03, 'eisen')
    for z in (.3, .62):
        beide(b, [(-px + .04, SH, z - .009), (-px + .04, SH, z + .009), (-px + .04, SH + gh, z + .009), (-px + .04, SH + gh, z - .009)], 'eisen')
    for name in ('treppe', 'treppe_l'):
        b = K.teil(name, 'treppe', boden=1, gewicht=1, kernton='#55585c')     # kernton: Blaustein auch für den einfachen Körper in der Ferne
        b.quader(-.40, .10, pz, .30, .66, pz + .012, 'bretter', ohne='hu')     # Kellerluke unter dem Podest
        b.quader(-.46, .66, pz, .36, .73, pz + .025, 'hart', ohne='hu')
        Q(b, -.40, .22, .18, .26, pz + .016, 'eisen')
        Q(b, -.40, .50, .18, .54, pz + .016, 'eisen')
        leihe(b, 'stoep', spiegel=name == 'treppe_l')
        if name == 'treppe_l':
            spiegle(b)


def hollandrad(K):
    """Abgestelltes Hollandrad: schwarzer Rahmen, dünne Speichen, Schutzbleche, Kettenkasten, Licht und ein Weidenkorb am Lenker. Steht parallel zur Wand, Hinterrad bei x = 0"""
    K.farbton('reifen', (.02, .02, .022), rau=.8, schmutz=.3, var=.1, dichte=1.2)
    K.farbton('speiche', (.26, .27, .28), rau=.45, schmutz=.2, var=.1, dichte=2.4)
    K.farbton('radlack', (.03, .035, .04), rau=.4, schmutz=.3, var=.2, dichte=1.2)
    k = K._neu('korb', None, 1.8)        # Weidengeflecht: waagerechte Ruten, je Staken versetzt
    fx, fy = k.math('DIVIDE', k.plus(k.x, k.z), .026), k.math('DIVIDE', k.y, .017)
    hoch = k.spanne(k.math('ABSOLUTE', k.math('SINE', k.mal(k.plus(fx, k.math('FLOOR', fy)), math.pi / 2))), .0, .9, .35, 1.)
    rute = k.mal(hoch, k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', fy), .5)), .28, .5, 1., .35))
    k.fertig(k.mix(rute, (.050, .028, .013), (.46, .28, .125)), .75, None)
    b = vorlage(K, 'rad', boden=1)
    z0, neig = .7, R(5)                  # .7 m vor der Wand gebacken: die eigene Rückwand soll es nicht verdunkeln
    cn, sn, rr, n = math.cos(neig), math.sin(neig), .345, 14
    P = lambda u, v, w=0.: (u, v * cn, z0 + w - v * sn)
    kr = lambda ax, r, t, w=0.: P(ax + r * math.cos(t), rr + r * math.sin(t), w)
    for ax in (0., 1.08):
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            beide(b, [kr(ax, rr - .032, t0), kr(ax, rr, t0), kr(ax, rr, t1), kr(ax, rr - .032, t1)], 'reifen')
        for i in range(8):
            t, d = math.pi * i / 8 + .15, .0035
            c, s = math.cos(t), math.sin(t)
            q = [(ax + f * (rr - .034) * c + g * s * d, rr + f * (rr - .034) * s - g * c * d) for f, g in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
            beide(b, [P(*p, (-.004 if i % 2 else .004)) for p in q], 'speiche')
        stange(b, P(ax, rr, -.05), P(ax, rr, .05), .05, 'speiche')
        for i in range(5):               # Schutzblech
            t0, t1 = (R(-15 + 41 * i), R(-15 + 41 * (i + 1))) if ax == 0 else (R(20 + 34 * i), R(20 + 34 * (i + 1)))
            beide(b, [kr(ax, rr + .022, t0, -.028), kr(ax, rr + .022, t0, .028), kr(ax, rr + .022, t1, .028), kr(ax, rr + .022, t1, -.028)][::-1], 'radlack')
    HR, VR, TL_, SI, KO, KU = (0, rr), (1.08, rr), (.44, .30), (.30, .84), (.86, .93), (.90, .70)
    for p, q in ((HR, TL_), (HR, SI), (TL_, SI), (SI, KO), (TL_, KU), (KU, VR), (KU, (.84, 1.10)), (SI, (.27, .97))):
        stange(b, P(*p), P(*q), .03, 'radlack')
    nach(b, [P(-.05, .30, .035), P(.50, .24, .035), P(.50, .37, .035), P(-.05, .40, .035)], (0, 0, 1), 'radlack')      # Kettenkasten
    stange(b, P(.82, 1.10, -.27), P(.82, 1.10, .27), .022, 'speiche')        # Lenker
    for w in (-.27, .27):
        stange(b, P(.82, 1.10, w), P(.66, 1.08, w), .028, 'reifen')
    b.flaeche([P(.14, .99, -.08), P(.14, .99, .08), P(.42, 1.0, .03), P(.42, 1.0, -.03)][::-1], 'reifen')   # Sattel
    for w in (-1, 1):
        nach(b, [P(.14, .99, w * .08), P(.42, 1.0, w * .03), P(.40, .95, w * .025), P(.16, .92, w * .05)], (0, 0, w), 'reifen')
    b.flaeche([P(.16, .92, -.05), P(.16, .92, .05), P(.40, .95, .025), P(.40, .95, -.025)], 'reifen')
    for w in (-.065, 0, .065):           # Gepäckträger aus drei Stäben
        stange(b, P(-.30, .74, w), P(.20, .74, w), .012, 'radlack')
    beide(b, [P(-.30, .735, -.07), P(-.30, .735, .07), P(-.24, .735, .07), P(-.24, .735, -.07)], 'radlack')
    stange(b, P(-.02, rr, .05), P(-.26, .74, .05), .014, 'radlack')
    stange(b, P(.50, .30), P(.42, .02, .16), .018, 'speiche')                # Ständer
    walze(b, 0, 0, .045, 0, .07, 'speiche', 8, ort=lambda u, v, w: P(.965 + w, .985 + v, u))      # Scheinwerfer
    kreis_ = [P(1.037, .985 + .033 * math.sin(2 * math.pi * i / 8), .033 * math.cos(2 * math.pi * i / 8)) for i in range(8)]
    nach(b, kreis_, (1, 0, 0), 'weiss')
    u0, u1, o0, o1, bu, bo, y0, y1 = 1.02, 1.30, .98, 1.36, .15, .20, .92, 1.17                  # Korb: unten schmaler als oben
    ring = lambda uu0, uu1, bb, y: [P(uu0, y, -bb), P(uu1, y, -bb), P(uu1, y, bb), P(uu0, y, bb)]
    un, ob_ = ring(u0, u1, bu, y0), ring(o0, o1, bo, y1)
    for i in range(4):
        beide(b, [un[i], un[(i + 1) % 4], ob_[(i + 1) % 4], ob_[i]], 'korb')
        stange(b, ob_[i], ob_[(i + 1) % 4], .022, 'korb')
    beide(b, un, 'korb')


def kellerteile(K):
    """Kellerfenster im Sockel; zwei Spielarten mit abgestelltem Fahrrad davor"""
    WK, HK = .84, .40
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)

    def kellerfenster(b):
        b.zug([(0, 0), (0, -.07)], LK, 'leib')
        b.zug([(0, -.07), (-.045, -.07), (-.045, -.11)], LK, 'weiss')
        Q(b, -WK / 2 + .045, .045, WK / 2 - .045, HK - .045, -.105, 'glas')
        Q(b, -.012, .045, .012, HK - .045, -.10, 'weiss')
        for i in range(5):
            x = -WK / 2 + (i + .5) * WK / 5
            Q(b, x - .008, 0, x + .008, HK, -.02, 'eisen')
        b.quader(-WK / 2 - .06, HK, 0, WK / 2 + .06, HK + .07, .02, 'hart', ohne='hu')
    b = K.teil('keller', 'keller', loch=LK, sitz=.12, gewicht=5)
    kellerfenster(b)
    b = K.teil('keller_rad', 'keller', loch=LK, sitz=.12, gewicht=1.1)
    kellerfenster(b)
    leihe(b, 'rad', dx=-.62, dz=.58)
    b = K.teil('keller_rad_b', 'keller', loch=LK, sitz=.12, gewicht=.5)
    kellerfenster(b)
    leihe(b, 'rad', dx=.46, dz=.60, spiegel=True)
    return {n: (-WK / 2 - .06, 0, WK / 2 + .06, HK + .07) for n in ('keller_rad', 'keller_rad_b')}


def grachtengiebel(K):
    """Die Giebel der Grachtenhäuser. Jeder besteht aus zwei gleichen Hälften; an einem von drei Häusern fehlt der Hebebalken (Name mit _o)"""
    h = GB / 2
    lukenvorlagen(K)

    def krone(name, gewicht, **meta):
        b = K.teil(name, 'krone', breite=GB, gleich=1, gewicht=gewicht, **meta)
        ZWILLING[name + '_o'] = name
        return b

    # Tuitgiebel: schlichte Schräge mit Schultern, oben ein gerader Aufsatz mit Steinabdeckung (Speicher und einfache Häuser)
    tw, th = .40, AH + .85
    b = halbgiebel(K, 'g_tuit', h, TAN, [(h, 0), (h, .50), (h - .32, .50), (h - .32, .72), (tw, (h - tw) * TAN + .34), (tw, th), (0, th)])
    b.quader(h - .37, .50, ZR - .02, h + .05, .57, ZF + .04, 'stein')
    b = krone('krone_tuit', 4)
    paar(b, 'g_tuit', h)
    b.quader(h - tw - .06, th, ZR - .03, h + tw + .06, th + .08, ZF + .05, 'stein')
    for z, r in ((ZF + .03, 1), (ZR, -1)):
        nach(b, [(h - tw - .02, th + .08, z), (h + tw + .02, th + .08, z), (h, th + .34, z)], (0, 0, r), 'stein')
    for s in (-1, 1):
        nach(b, [(h + s * (tw + .02), th + .08, ZF + .03), (h + s * (tw + .02), th + .08, ZR), (h, th + .34, ZR), (h, th + .34, ZF + .03)], (s, 1, 0), 'stein')
        anker(b, h + s * 1.35, 1.0)
    leihe(b, 'luke', h, .50, ZF)
    leihe(b, 'lukek', h, 2.45, ZF)
    leihe(b, 'balken', h, AH + .30, ZF)

    # Treppengiebel: fünf Stufen je Seite mit Sandsteinplatten, helle Bänder, Aufsatz mit Bekrönung
    c, top = h * .11, AH + .62
    re, ys, sw = staffeln(h, c, 5, TAN, .24, top)
    b = halbgiebel(K, 'g_stufe', h, TAN, re)
    platten(b, h, c, sw, ys, top, 'stein')
    for y in (ys[0] - .30, ys[1] + .12, ys[2] + .25, ys[3] + .30):
        Q(b, 0, y, breite_bei(re, y + .04)[1], y + .085, ZF + .012, 'stein')
    anker(b, 1.5, 1.05)
    b = krone('krone_stufe', 3)
    paar(b, 'g_stufe', h)
    b.quader(h - .13, top + .065, ZR + .05, h + .13, top + .30, ZF, 'stein', ohne='u')
    b.dreh([(.0, 0), (.10, .03), (.12, .12), (.06, .22), (.0, .30)], h, (ZF + ZR) / 2 + .02, 6, 'stein', y0=top + .30)
    leihe(b, 'luke', h, .22, ZF)
    leihe(b, 'lukek', h, 2.32, ZF)
    leihe(b, 'balken', h, AH + .12, ZF)

    # Halsgiebel: hoher schmaler Hals aus Ziegel, links und rechts Klauenstücke aus Sandstein, darüber ein Segmentgiebel
    hw, hy = 1.28, AH + .50
    kurve = bezier((h - .08, .46), (h - .10, 1.35), (h - 1.25, 1.55), (hw, 3.2), 9)
    for i in range(1, 40):
        x = hw + (h - .1 - hw) * i / 40
        assert oben_bei(kurve, x) >= (h - x) * TAN + .10, (x, oben_bei(kurve, x))
    b = vorlage(K, 'klaue', frei=True)   # das Klauenstück: Platte, gerundeter Rand, eingerollte Volute und ein Fruchtgehänge, 8 bis 15 cm hoch herausgearbeitet
    b.flaeche([(x, y, ZF + .02) for x, y in [(hw - .01, .46)] + kurve], 'steing')
    b.flaeche([(x, y, ZR) for x, y in reversed([(hw - .01, .46)] + kurve)], 'ziegelh')
    b.zug([(.03, ZR), (.03, ZF + .06), (-.01, ZF + .10), (-.09, ZF + .10), (-.14, ZF + .06), (-.14, ZF + .02)], kurve, 'steing', zu=False)
    b.quader(hw + .002, .38, ZR, h + .03, .47, ZF + .12, 'steing', ohne='hu')
    spirale(b, h - .52, .87, .33, ZF + .02, .12, 'steing', um=1.7, n=18, breit=.085, ab=R(-60))
    spirale(b, hw + .17, 2.72, .13, ZF + .02, .09, 'steing', um=1.2, n=9, breit=.04, ab=R(200))
    gehaenge(b, bezier((hw + .15, 2.42), (hw + .18, 1.85), (hw + .48, 1.38), (h - 1.0, 1.16), 6), (.065, .085, .105, .12, .115, .10, .08), ZF + .02, 'steing')
    r_ = ((hw + .14) ** 2 + .52 ** 2) / (2 * .52)
    bog = [(r_ * math.sin(t), hy + .12 + .52 - r_ + r_ * math.cos(t)) for t in np.linspace(math.asin((hw + .14) / r_), 0, 6)]
    b = vorlage(K, 'halskopf', frei=True)
    um = [(hw + .14, hy), (hw + .14, hy + .12)] + bog[1:] + [(-x, y) for x, y in reversed(bog[:-1])] + [(-hw - .14, hy + .12), (-hw - .14, hy)]
    um = [p for i, p in enumerate(um) if i == 0 or p != um[i - 1]]
    b.flaeche([(x, y, ZF + .03) for x, y in um], 'steing')
    b.flaeche([(x, y, ZR) for x, y in reversed(um)], 'ziegelh')
    b.zug([(0, ZR), (.03, ZR + .02), (.05, ZF + .10), (.02, ZF + .13), (-.05, ZF + .11), (-.09, ZF + .03)], um, 'steing', zu=False)
    b.quader(-hw - .20, hy - .03, ZF, hw + .20, hy + .10, ZF + .15, 'steing', ohne='h')
    kreis(b, 0, hy + .37, .19, ZF + .045, 'steing', 12, ry=.15)
    kuppel(b, 0, hy + .37, .145, ZF + .045, .08, 'steing', 10)
    for s in (-1, 1):                    # Akanthus: je zwei Voluten und Früchte neben der Kartusche
        spirale(b, s * .46, hy + .31, .15, ZF + .03, .08, 'steing', um=1.3 * s, n=9, breit=.05, ab=R(90 - s * 60))
        gehaenge(b, [(s * .72, hy + .25), (s * .86, hy + .22), (s * .98, hy + .19)], (.075, .06, .045), ZF + .03, 'steing')
    for e, zg in (('', 'ziegel'), ('_a', 'ziegela')):
        halbgiebel(K, 'g_hals' + e, h, TAN, [(h, 0), (h, .45), (hw, .45), (hw, hy), (0, hy)], vorn=zg, deckt=False)
        b = krone('krone_hals' + e, 3)
        for v in ('g_hals' + e, 'klaue'):
            paar(b, v, h)
        leihe(b, 'halskopf', h)
        leihe(b, 'luke', h, .62, ZF)
        leihe(b, 'balken', h, AH - .08, ZF)
        kreis(b, h, 3.02, .33, ZF + .03, 'steing', 14, ry=.26)
        b.zug([(0, ZF), (0, ZF + .03)], [(h + .33 * math.cos(2 * math.pi * i / 14), 3.02 + .26 * math.sin(2 * math.pi * i / 14)) for i in range(14)][::-1], 'steing')
        kreis(b, h, 3.02, .25, ZF + .04, 'glas', 14, ry=.18)
        Q(b, h - .012, 2.84, h + .012, 3.20, ZF + .046, 'weiss')
        for s in (-1, 1):
            anker(b, h + s * .9, 1.2)

    # Glockengiebel: geschwungener Umriss mit Sandsteinkante, Voluten auf den Schultern, runder Kopf mit Bekrönung
    schw = bezier((h, .80), (h - .60, .95), (h - 1.50, 1.70), (h - 1.72, 2.85), 6)
    kopfb = bezier((1.40, 4.05), (1.40, 4.78), (.75, 5.02), (0, 5.02), 5)
    re = [(h, 0)] + schw + kopfb
    b = vorlage(K, 'glockrand', frei=True)
    b.zug([(.03, ZR), (.03, ZF + .06), (-.01, ZF + .10), (-.09, ZF + .10), (-.15, ZF + .06), (-.15, ZF)], re, 'steing', zu=False)
    spirale(b, h - .30, 1.02, .25, ZF, .15, 'steing', um=1.6, n=15, breit=.075, ab=R(60))
    walze(b, h - .30, 1.02, .22, ZR + .03, ZF + .03, 'steing', 14, hinten=True)
    gehaenge(b, bezier((h - 1.86, 2.75), (h - 1.80, 2.05), (h - 1.40, 1.55), (h - .92, 1.24), 5), (.055, .075, .09, .095, .085, .07), ZF, 'steing')
    for e, zg in (('', 'ziegel'), ('_a', 'ziegela')):
        halbgiebel(K, 'g_glocke' + e, h, TAN, re, vorn=zg, flanke=None)
        b = krone('krone_glocke' + e, 3)
        for v in ('g_glocke' + e, 'glockrand'):
            paar(b, v, h)
        b.quader(h - .34, 5.03, ZR + .04, h + .34, 5.11, ZF + .06, 'steing', ohne='u')
        b.dreh([(.0, 0), (.13, .02), (.17, .14), (.09, .28), (.05, .36), (.0, .44)], h, (ZF + ZR) / 2 + .02, 6, 'steing', y0=5.11)
        leihe(b, 'luke', h, .78, ZF)
        leihe(b, 'balken', h, AH + .22, ZF)
        giebelfenster(b, h, 2.78, .62, .70, 2, 2)
        for s in (-1, 1):
            anker(b, h + s * .95, 1.4)

    # Lijstgiebel: gerades weißes Holzgesims auf Konsolen, darüber die steile Dachfläche mit der Hebegaube
    def hebegaube(b, m, gy):
        leihe(b, 'lukeg', m, 1.12, .36)
        leihe(b, 'balkeng', m, gy + .26, .36)
    walmgiebel(K, 'krone_lijst', GB, TAN, 2.2, hebegaube)
    ZWILLING['krone_lijst_o'] = 'krone_lijst'


def satz_a():
    K = anfang('amsterdam')
    stoffe(K)
    G, EG = 3.2, 3.5                     # die Seite staucht Geschosse auf bis zu 78 Prozent und die Fenster dann mit

    # ---------- Fenster: schmal und hoch; im ersten Obergeschoss (edel) und unten 2,24 m, darüber 1,92 m, ganz oben 1,40 m ----------
    W = 1.16

    def fenster(name, fam, H, sitz, gewicht, rolle='og', schein=None, **kw):
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        no, nu = {2.24: (3, 3), 1.92: (2, 3), 1.40: (2, 2)}[H]
        b = K.teil(name, rolle, loch=L, sitz=sitz, gewicht=gewicht, familie=fam, **(schein or {}))
        if fam == 'schuif':              # Schiebefenster des 18. Jahrhunderts mit kleinen Scheiben
            schuif(b, W, H, 3, no, nu, **kw)
            strek(b, W, H)
        else:                            # 19. Jahrhundert: große Scheiben, Steinsturz
            schuif(b, W, H, 2, 1, 1 if H < 1.5 else 2, oben=.44 if H < 1.5 else .36, **kw)
            sturz(b, W, H)
    for fam, gard in (('schuif', 'seiten'), ('empire', 'store')):
        fenster('og_hoch_' + fam, fam, 2.24, .36, 4, schein={'edel': 1, 'ab': 3})
        fenster('og_hoch_' + fam + '_gard', fam, 2.24, .36, 3, schein={'edel': 1, 'ab': 3}, gard=gard)
        fenster('og_' + fam, fam, 1.92, .44, 5, schein={'ab': 3})
        fenster('og_' + fam + '_gard', fam, 1.92, .44, 2.4, schein={'ab': 3}, gard=gard)
        fenster('dg_' + fam, fam, 1.40, .62, 3, rolle='dg')
    fenster('og_schuif_auf', 'schuif', 1.92, .44, .7, schein={'ab': 3}, auf=.36)     # unten hochgeschoben
    for name, gew, zu in (('og_kruis', 4, False), ('og_kruis_zu', 1.3, True)):
        kruis(K.teil(name, 'og', loch=bogen('gerade', -W / 2, W / 2, 0, 1.92), sitz=.44, gewicht=gew, familie='kruis', ab=3), W, 1.92, zu)

    # niedrige Häuser: kleinere Fenster, die sich mit dem Geschoss dehnen (rahmen=1), damit auch in 2 bis 4 m hohen Geschossen nie ein Fenster ausfällt
    HN, YN = 1.62, .80
    LN = bogen('gerade', -W / 2, W / 2, YN, YN + HN)
    for name, fam, gew, kw in (('og_klein', 'klein', 4, dict(nx=3, no=2, nu=2)), ('og_klein_gard', 'klein', 2, dict(nx=3, no=2, nu=2, gard='seiten')),
                               ('og_klein_e', 'klein_e', 3, dict(nx=2, no=1, nu=2, oben=.38)), ('og_klein_e_gard', 'klein_e', 2, dict(nx=2, no=1, nu=2, oben=.38, gard='store'))):
        b = K.teil(name, 'og', loch=LN, rahmen=1, breite=1.60, gewicht=gew, familie=fam, bis=2)
        schuif(b, W, HN, **kw)
        (sturz if fam == 'klein_e' else strek)(b, W, HN)
        seit(b, 0, lambda x, y, z: (x, y + YN, z))
        for y0 in (0, G - .02):          # hinter der Wand versteckt: macht den Kasten so hoch wie das Geschoss
            Q(b, -.01, y0, .01, y0 + .02, -.02, 'leib')

    lagerteile(K)
    for f in (tuer_holz, tuer_zwei, tuer_bogen, tuer_kloen, tor):
        f(K)
    laeden(K, NL)
    SH = .90
    stoep(K, SH - .004)                  # 4 mm unter der Türschwelle: in einer Ebene flimmern beide
    hollandrad(K)
    kasten = kellerteile(K)
    baender(K)
    grachtengiebel(K)
    gaube(K, 'dach_gaube', 1.5, 1.22, NEIG, nx=1, ny=2, teile=2)                     # die breite holländische Dakkapel
    gaube(K, 'dach_gaube_luke', 1.0, 1.36, NEIG, giebel=38, holz='dunkelgruen', luke_=True, gewicht=.6)
    kamin(K)
    eisenanker(K)
    lampe(K)
    blumen(K)
    ausleger(K)

    if ROH:
        roh(K, BILD or os.path.join(AUS, 'roh.png'))
        return
    kachel(K, 'ziegel', ZIEGEL, ZBREIT, hell=HELL)
    kachel(K, 'anstrich', ZIEGEL, ZBREIT, hell=.72, kontrast=.18, bunt=0., relief='ziegel')
    kachel(K, 'dach', 'hohlpfanne', 2.35, hell=DACHHELL, bunt=.35, orm=True, eben=.5)

    # ---------- Regeln ----------
    DUNKEL = ['#957f70', '#8a7466', '#a08777', '#7c685d', '#a68974', '#907c6c', '#9c7c6e', '#74645c', '#ac917d', '#927e68', '#a58474', '#a07866']   # graubraun bis rotbraun, gemessen an sonnigen Mauern der Herengracht (Farbton 20 bis 35, Sättigung 18 bis 34 %)
    AKZ = ['#17301f', '#122619', '#1b3a26', '#23322e', '#17301f', '#4f1714', '#1c2b3f', '#122619', '#2e2118']   # Grachtengrün, Schwarz, Ochsenblut, dunkles Blau
    grund = {
        'feld': [1.5, 1.6], 'geschoss': G, 'erdgeschoss': EG, 'rand': .3,
        'wand': {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .6, 'gewicht': 3},
        'waende': [{'name': 'anstrich', 'kachel': 'anstrich', 'abplatzen': 0, 'feucht': .25, 'algen': .25, 'flecken': .2, 'laufspuren': .35, 'gewicht': 1, 'farben': ['#e8dfca', '#dcd6c8', '#f0ebdc', '#bab6ac', '#8f908c', '#4b463f', '#dccca6', '#c6ccc8']}],   # gestrichene Fassaden, etwa jede vierte
        'farben': {'wand': DUNKEL, 'akzent': AKZ},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': .12, 'zurStrasse': 1, 'kachel': 'dach', 'farben': ROTDACH + GRAUDACH, 'rand': '#4c463f', 'kamine': .8, 'gauben': {'anteil': .75, 'abstand': 3.2, 'hoch': .3}},
        'haus': {'breite': [4.4, 7.2], 'traufsprung': 1.8}, 'hochparterre': [.85, 1.05],
        'balkon': 0, 'edel': 1, 'band': .3, 'baender': 'alle', 'dg': 1, 'krone': 1, 'symmetrie': .45,
        'tueren': {'abstand': 9, 'mitte': .25, 'wand': 2.4}, 'hof': {'fenster': .7}, 'glas': {'spiegel': .34},
    }
    K.regeln = grund
    backe(K, {'treppe': (-.62, 0, 1.62, SH), 'treppe_l': (-1.62, 0, .62, SH), **kasten})
    T = lambda n, **k: (n, k)
    mal = lambda liste: [T(n + e, gewicht=round(g * f, 2), **k) for n, g, k in liste for e, f in (('', 2), ('_o', 1))]       # mit und ohne Hebebalken, zwei zu eins
    GROSS = ['og_hoch_schuif', 'og_hoch_schuif_gard', 'og_hoch_empire', 'og_hoch_empire_gard']
    FENSTER = GROSS + ['og_schuif', 'og_schuif_auf', 'og_schuif_gard', 'og_empire', 'og_empire_gard', 'og_kruis', 'og_kruis_zu', T('dg_schuif', familien=['schuif', 'kruis']), T('dg_empire', familien=['empire']), 'og_klein', 'og_klein_gard', 'og_klein_e', 'og_klein_e_gard']
    UNTEN = lambda **k: [T(n, rolle='eg', art='fenster', edel=None, ab=None, familie=None, **k) for n in ('og_hoch_empire', 'og_hoch_empire_gard', 'og_hoch_schuif_gard')]
    TUEREN = ['eg_tuer', 'eg_tuer_b', 'eg_tuer_c']
    Z, A = {'waende': ['ziegel']}, {'waende': ['anstrich']}
    GIEBEL = mal([('krone_lijst', 1.4, {}), ('krone_hals', 1.35, Z), ('krone_glocke', 1.35, Z), ('krone_hals_a', 1.35, A), ('krone_glocke_a', 1.35, A), ('krone_stufe', 1.1, Z), ('krone_tuit', .7, Z)])   # die ältesten Giebel sind nie gestrichen
    KAESTEN = [T(n, familien=['schuif', 'empire']) for n in ('anbau_blumen', 'anbau_blumen_b')]       # nie vor den geschlossenen Läden der Kreuzstockfenster
    REST = [T('sims', nur='giebel'), 'sims_t', 'band', 'dach_kamin', 'dach_gaube', 'dach_gaube_luke', 'anbau_lampe'] + KAESTEN
    spielart(K, 'amsterdam', FENSTER + UNTEN() + TUEREN + ['eg_tuer_n', 'treppe', 'treppe_l', 'keller', 'keller_rad', 'keller_rad_b'] + GIEBEL + REST + ['sockel', 'anbau_anker'], grund, ['ziegel', 'anstrich', 'dach'])
    laden = json.loads(json.dumps(grund))
    del laden['hochparterre']
    laden.update(erdgeschoss=3.6, tueren={'abstand': 7, 'mitte': .1, 'wand': 2.4})
    spielart(K, 'amsterdam_laden', FENSTER + [*['eg_laden_' + w for w in WAREN], 'eg_laden_tuer', *['anbau_wort_' + kurz(w) for w in NL], T('og_hoch_empire_gard', rolle='eg', art='fenster', edel=None, ab=None, familie=None, gewicht=.7, sitz=.45)] + TUEREN + GIEBEL + REST + [T('anbau_anker', hoehe=.34), 'anbau_schild', 'anbau_schild_b'], laden, ['ziegel', 'anstrich', 'dach'])
    lager = json.loads(json.dumps(grund))
    del lager['hochparterre']
    lager.update(feld=[2.6, 3.2], rand=.5, balkon=1, balkonGeschosse=list(range(1, 12)), band=.15, symmetrie=1, edel=0, dg=0, haus={'breite': [5.4, 8.6], 'traufsprung': 2.0},
                 tueren={'abstand': 14, 'mitte': .2, 'wand': 3}, farben={'wand': ['#9a7664', '#8e6a59', '#a27d6b', '#a8806d', '#9b7869', '#82685c', '#ad8876'], 'akzent': ['#17301f', '#3b2a1e', '#4f1714', '#23322e', '#2b3a44', '#5a4a36']})
    del lager['waende']
    lager['dach']['kamine'] = .15
    lager['dach']['gauben']['anteil'] = .3
    spielart(K, 'amsterdam_lager', ['og_bogen', 'og_bogen_zu', 'og_luke', 'og_luke_auf', T('eg_tor', gewicht=2.5), T('og_bogen', rolle='eg', art='fenster', sitz=1.2, gewicht=3, familie=None), T('og_bogen_zu', rolle='eg', art='fenster', sitz=1.2, gewicht=1.5, familie=None),
                                    T('eg_tuer_b', gewicht=1), T('eg_tuer_c', gewicht=1), T('eg_tuer_n', gewicht=2), T('krone_tuit', gewicht=5), T('krone_tuit_o', gewicht=1), T('krone_stufe', gewicht=1), T('sims', nur='giebel'), 'sims_t', 'sockel', 'band', 'dach_kamin', 'dach_gaube_luke', 'anbau_anker', 'anbau_lampe'], lager, ['ziegel', 'dach'])
    fertig(K, ['amsterdam_laden', 'amsterdam_lager', 'amsterdam'])


# =====================================================================================================================
# Satz c: Hansestädte (amsterdam_hanse) und Flandern (amsterdam_bruegge). Kein Hebebalken, keine Hals- und Glockengiebel
# =====================================================================================================================
BB = 7.4                                 # Bezugsbreite der Giebel: die Häuser sind breiter als in Amsterdam
NEIGC = 52
TANC = math.tan(R(NEIGC))
AHC = BB / 2 * TANC + .04


def nische(cx, w, y0, yk, art='segment', stich=.14, n=6):
    """Umriss einer Blendnische um die Achse cx: Breite w, Unterkante y0, Kämpfer yk"""
    return [(x + cx, y) for x, y in bogen(art, -w / 2, w / 2, y0, yk, stich, n=n)]


def steinkreuz(b, x0, x1, y0, y1, z, kb=.09, zu=False, gard=False, bogenoben=None):
    """Flämisches Kreuzfenster: Rahmen und Kreuz aus hellem Stein, oben Bleiglas, unten Holzflügel, auf Wunsch mit geschlossenen Läden in der Akzentfarbe"""
    cx, yk = (x0 + x1) / 2, y0 + (y1 - y0) * .60
    for xa, xb in ((x0, x0 + kb), (cx - .045, cx + .045), (x1 - kb, x1)):
        b.quader(xa, y0, z - .06, xb, y1, z + (.0 if xa == x0 or xb == x1 else .012), 'stein', ohne='hou')
    for ya, yb in ((y0, y0 + kb * .8), (yk - .045, yk + .045), (y1 - kb, y1)):
        for xa, xb in ((x0 + kb, cx - .045), (cx + .045, x1 - kb)):
            b.quader(xa, ya, z - .06, xb, yb, z, 'stein', ohne='hlr')
    for xa, xb in ((x0 + kb, cx - .045), (cx + .045, x1 - kb)):
        Q(b, xa, yk + .045, xb, y1 - kb, z - .045, 'bleiglas')
        if zu:
            b.quader(xa + .004, y0 + kb * .8 + .004, z - .05, xb - .004, yk - .049, z - .018, 'bretter', ohne='h')
            for y in (y0 + .24, yk - .22):
                Q(b, xa + .02, y - .018, xb - .02, y + .018, z - .013, 'eisen')
        else:
            fluegel(b, xa, xb, y0 + kb * .8, yk - .045, z - .035, 1, 3, fb=.04, sb=.02, seiten=.28 if gard else 0)


def kreuzstock(b, W, H, yk, gard=None, oben=None, z=-TL):
    """Norddeutsches Kreuzstockfenster: weißer Holzrahmen mit Mittelpfosten und Kämpfer, vier Flügel mit Sprossen. oben: Umriss der Öffnung, wenn sie einen flachen Bogen hat"""
    kb = .06
    xa, xb, ya, yb = -W / 2 + kb, W / 2 - kb, kb, H - kb
    b.quader(-.035, ya, z - .055, .035, yb, z + .008, 'weiss', ohne='hou')
    for x0, x1 in ((xa, -.035), (.035, xb)):
        b.quader(x0, yk - .035, z - .055, x1, yk + .035, z + .004, 'weiss', ohne='hlr')
        fluegel(b, x0, x1, ya, yk - .035, z - .03, 1, 3, fb=.045, sb=.022, glas='vitrage' if gard == 'store' else 'glas', seiten=.26 if gard == 'seiten' else 0)
        fluegel(b, x0, x1, yk + .035, yb, z - .03, 1, 1, fb=.045)


def satz_c():
    K = anfang('amsterdam_hanse')
    stoffe(K, KLOSTER, KBREIT)
    K.foto('putzw', 'plastered_wall', 2.4, tint='wand', hell=.80 * 1.22, schmutz=.45, var=.05, streifen=.35, relief=.6, kante=.004, dichte=.42)      # Putzgiebel in der Farbe des Hauses; Putz braucht wenig Punkte
    K.foto('kalk', 'plastered_wall', 2.4, hell=.74, farbe=(1., .965, .89), schmutz=.7, var=.08, streifen=.5, relief=.5, kante=0, dichte=.45)            # gekalkte Rückwand der Blendnischen
    matt(K, KLOSTER, .5, .3)
    K.foto('glasur', KLOSTER, KBREIT, hell=.030, farbe=(.80, 1., .92), schmutz=.2, var=.25, streifen=.15, relief=1., kante=.003, rau_fest=.28, dichte=.9)      # schwarzgrün glasierte Ziegel
    matt(K, None)
    K.farbton('teer', (.23, .225, .21), rau=.85, schmutz=.6, var=.2, dichte=.5)                                                                             # grauer Sockelputz
    G, EG = 3.1, 3.8
    h = BB / 2

    # ---------- Fenster ----------
    W, H, SITZ = 1.24, 1.86, .52
    LS = bogen('segment', -W / 2, W / 2, 0, H, .13, n=6)

    def og_backstein(b, gard=None):      # im Backstein: flacher Bogen, darüber Rollschicht
        b.zug([(0, 0), (0, -TL)], LS, 'leib')
        b.zug([(0, -TL), (-.06, -TL), (-.06, -TL - .06)], LS, 'weiss')
        b.scheibe([(x * (W - .1) / W, .05 + y * (H + .13 - .1) / (H + .13)) for x, y in LS], -TL - .058, 'weiss')      # füllt den Zwickel unter dem Bogen
        kreuzstock(b, W, H, H * .66, gard)
        bogenband(b, LS, .24, 'strek')
        bank(b, W, 'ton', ueber=.03, aus=.045, d=.05)
    for name, gew, gard in (('og_luebeck', 5, None), ('og_luebeck_gard', 3, 'seiten')):
        og_backstein(K.teil(name, 'og', loch=LS, sitz=SITZ, gewicht=gew, familie='luebeck'), gard)
    LG = bogen('gerade', -W / 2, W / 2, 0, H)

    def og_putzhaus(b, gard=None):       # im Putz: glatte Einfassung mit kleiner Verdachung
        b.zug([(0, 0), (0, -TL)], LG, 'weiss')
        b.zug([(0, -TL), (-.06, -TL), (-.06, -TL - .06)], LG, 'weiss')
        kreuzstock(b, W, H, H * .66, gard)
        for s in (-1, 1):
            x0, x1 = sorted((s * W / 2, s * (W / 2 + .13)))
            b.quader(x0, 0, 0, x1, H + .13, .025, 'weiss', ohne='hu')
        b.quader(-W / 2, H, 0, W / 2, H + .13, .025, 'weiss', ohne='hulr')
        b.profil([(0, H + .13), (.03, H + .13), (.06, H + .17), (.11, H + .20), (.11, H + .23), (0, H + .25)], -W / 2 - .19, W / 2 + .19, 'weiss', enden=True)
        b.profil([(0, -.08), (.06, -.08), (.08, -.05), (.08, -.015), (0, .004)], -W / 2 - .17, W / 2 + .17, 'weiss', enden=True)
    for name, gew, gard in (('og_putz', 5, None), ('og_putz_gard', 3, 'store')):
        og_putzhaus(K.teil(name, 'og', loch=LG, sitz=SITZ, gewicht=gew, familie='putzhaus'), gard)

    # Brügger Travee: das ganze Feld liegt 12 cm zurück und läuft durch alle Geschosse; ganz oben schließt ein Bogen die Nische. rahmen=1: die Seite dehnt das Teil auf Feld und Geschoss
    WT_, FB, TT = 1.26, 1.86, .12

    def travee(b, oben=False, gard=False):
        GN = G
        L = nische(0, WT_, .03, 2.34, 'rund', n=10) if oben else bogen('gerade', -WT_ / 2, WT_ / 2, .03, GN - .03)
        b.meta['loch'] = L
        if oben:
            b.zug([(0, 0), (0, -TT)], L[1:] + L[:1], 'leib', zu=False)
            bogenband(b, L, .20, 'strek')
        else:
            for x, r in ((-WT_ / 2, 1), (WT_ / 2, -1)):
                nach(b, [(x, .03, 0), (x, GN - .03, 0), (x, GN - .03, -TT), (x, .03, -TT)], (r, 0, 0), 'leib')
        x0, x1, y0, y1 = -WT_ / 2 + .07, WT_ / 2 - .07, .62, 2.36
        ob = L if oben else None
        # Rückwand der Nische rund um das Steinfenster
        aussen = L if oben else [(-WT_ / 2, .03), (WT_ / 2, .03), (WT_ / 2, GN - .03), (-WT_ / 2, GN - .03)]
        durchbrochen(b, aussen, [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], -TT, 'ziegel')
        b.zug([(0, -TT), (0, -TT - .03)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'stein')
        steinkreuz(b, x0, x1, y0, y1, -TT - .03, gard=gard)
        b.profil([(-TT, y0 - .09), (-.02, y0 - .09), (-.01, y0 - .07), (-.01, y0 - .03), (-TT, y0 + .01)], -WT_ / 2, WT_ / 2, 'stein')      # Sohlbank
        b.profil([(-TT, .0), (.02, .0), (.03, .03), (.03, .075), (-TT, .11)], -WT_ / 2 - .05, WT_ / 2 + .05, 'stein', enden=True)       # schmales Gesims an der Geschosslinie
        if not oben:
            Q(b, -.01, GN - .02, .01, GN, -.02, 'leib')      # hinter der Wand versteckt: macht den Kasten so hoch wie das Geschoss
        else:
            Q(b, -.01, GN - .02, .01, GN, -.02, 'leib')
    for name, rolle, gew, kw in (('og_travee', 'og', 5, {}), ('og_travee_gard', 'og', 3, {'gard': True}), ('dg_travee', 'dg', 5, {'oben': True}), ('dg_travee_gard', 'dg', 2, {'oben': True, 'gard': True})):
        travee(K.teil(name, rolle, rahmen=1, breite=FB, gewicht=gew, familie='travee'), **kw)

    # Kreuzfenster in einer flachen Bogennische je Geschoss
    WK_, HK_, SK = 1.20, 1.96, .22
    LK_ = bogen('segment', -WK_ / 2, WK_ / 2, 0, HK_, SK, n=6)

    def kreuznische(b, zu=False, gard=False):
        b.zug([(0, 0), (0, -.10)], LK_, 'leib')
        bogenband(b, LK_, .20, 'strek')
        x0, x1, y1 = -WK_ / 2 + .001, WK_ / 2 - .001, HK_ - .12
        steinkreuz(b, x0, x1, .0, y1, -.055, zu=zu, gard=gard)
        durchbrochen(b, [(x0, y1), (x1, y1)] + LK_[2:], [], -.075, 'ziegel')          # gemauertes Bogenfeld über dem Kreuz
        b.profil([(0, -.09), (.05, -.09), (.06, -.07), (.06, -.02), (0, .004)], -WK_ / 2 - .06, WK_ / 2 + .06, 'stein', enden=True)
    for name, gew, kw in (('og_kreuz', 5, {}), ('og_kreuz_gard', 2.5, {'gard': True}), ('og_kreuz_zu', 1.2, {'zu': True})):
        kreuznische(K.teil(name, 'og', loch=LK_, sitz=.50, gewicht=gew, familie='kreuz'), **kw)

    # ---------- Erdgeschoss: Rundbogenportal mit gestuftem Gewände, dazu die Türen und Läden der anderen Sätze ----------
    WP, KP = 1.50, 1.98
    LP = bogen('rund', -WP / 2, WP / 2, 0, KP, n=12)
    b = K.teil('eg_portal', 'eg', art='tuer', loch=LP, sitz=.05, gewicht=3, boden=1)
    b.zug([(0, 0), (0, -.10)], LP[1:] + LP[:1], 'leib', zu=False)
    b.zug([(0, -.10), (-.10, -.10), (-.10, -.20)], LP[1:] + LP[:1], 'glasur', zu=False)
    b.zug([(-.10, -.20), (-.19, -.20), (-.19, -.28)], LP[1:] + LP[:1], 'leib', zu=False)
    bogenband(b, LP, .14, 'glasur', .010)
    ein = WP / 2 - .19
    LT = bogen('rund', -ein, ein, 0, KP, n=12)
    b.scheibe(LT, -.27, 'dunkel')
    Q(b, -ein, 0, ein, KP, -.25, 'lack')
    b.quader(-ein, KP - .05, -.27, ein, KP + .05, -.19, 'weiss', ohne='hlr')
    b.quader(-.02, 0, -.25, .02, KP - .05, -.225, 'lack', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .07, s * (ein - .07)))
        for y0, y1 in ((.14, .72), (.84, 1.30), (1.42, KP - .16)):
            b.quader(x0, y0, -.25, x1, y1, -.232, 'lack', ohne='h')
        b.dreh([(.0, 0), (.025, .0), (.035, .02), (.02, .045), (.0, .05)], s * .05, -.225, 6, 'messing', y0=1.36)
    b.scheibe([(x * .97, KP + .05 + (y - KP) * .90) for x, y in LT[2:]], -.255, 'glas')               # Oberlicht mit Strahlen
    for i in range(1, 6):
        t = math.pi * i / 6
        c, s_ = math.cos(t), math.sin(t)
        Pf = lambda r, q: (r * c + q * s_, KP + .05 + r * s_ - q * c, -.248)
        b.viereck(Pf(.03, .010), Pf(ein * .90, .010), Pf(ein * .90, -.010), Pf(.03, -.010), 'weiss')
    b.quader(-WP / 2 - .06, -.05, -.28, WP / 2 + .06, 0, .28, 'hart', ohne='hu')
    for f in (tuer_zwei, tuer_bogen, tuer_kloen, tor):
        f(K)
    laeden(K, NL + DE)

    # ---------- Bänder ----------
    baender(K)
    b = K.teil('band_glasur', 'band', breite=2.0, waende=['rot'])       # drei Schichten schwarz glasierter Ziegel
    b.profil([(0, -.13), (.012, -.13), (.012, .13), (0, .13)], 0, 2.0, 'glasur')
    b = K.teil('band_putz', 'band', breite=2.0, waende=['putz'])        # Stuckgesims
    b.profil([(0, -.10), (.03, -.10), (.03, -.04), (.07, .0), (.10, .03), (.10, .06), (0, .09)], 0, 2.0, 'putzw')
    b = K.teil('sockel_grau', 'sockel', breite=2.0, boden=1)            # hoher grauer Putzsockel der hellen Häuser
    b.profil([(0, 0), (.025, 0), (.025, .62), (0, .65)], 0, 2.0, 'teer')

    # ---------- Giebel der Hanse ----------
    # Vier hohe Staffeln je Seite, dazwischen gekalkte Blendnischen in Reihen übereinander, die unteren mit kleinen Fenstern
    n, sw = 4, h / 4.5
    c = sw / 2
    re, ys, _ = staffeln(h, c, n, TANC, .30, AHC + .84)
    REIHEN = ((.30, 1.02, 2), (1.72, .98, 0), (3.08, .66, -1), (4.10, .56, -1))         # Unterkante, Höhe bis zum Kämpfer, bis zu welcher Achse neben der Mitte Fenster sitzen
    spalte = lambda i: (0 if i == 0 else c + (i - .5) * sw)
    hoehe = lambda i: AHC + .84 if i == 0 else ys[n - i]
    def reihen(i):
        return [(ya, hh) for ya, hh, _f in REIHEN if ya + hh + .34 <= hoehe(i)]
    mitte = [nische(0, sw - .24, ya, ya + hh, stich=.12) for ya, hh in reihen(0)]
    neben = [nische(spalte(i), sw - .24, ya, ya + hh, stich=.12) for i in range(1, n + 1) for ya, hh in reihen(i)]
    kleinfenster = lambda b, cx, ya, hh, w=sw - .24: fluegel(b, cx - w / 2 + .05, cx + w / 2 - .05, ya + .10, ya + hh - .06, ZF - .07, 2, 3, fb=.035, sb=.018)
    for e, zg, wand in (('', 'ziegel', 'rot'), ('_a', 'ziegela', 'schlamm')):
        b = halbgiebel(K, 'g_hanse' + e, h, TANC, re, vorn=zg, mitte=mitte, nischen=neben)
        platten(b, h, c, sw, ys, AHC + .84, 'ton', d=.055)
        for i in range(1, n + 1):
            for (ya, hh), (_y, _h, bis) in zip(reihen(i), REIHEN):
                if i <= bis:
                    kleinfenster(b, spalte(i), ya, hh)
        for y in (1.56, 2.94):           # Deutsches Band aus vorstehenden Schichten zwischen den Reihen
            b.quader(0, y, ZF, breite_bei(re, y + .04)[1], y + .075, ZF + .035, 'glasur' if not e else zg, ohne='hlr')
        b = K.teil('krone_hanse' + e, 'krone', breite=BB, gleich=1, gewicht=3, waende=[wand])
        paar(b, 'g_hanse' + e, h)
        for ya, hh in reihen(0)[:2]:
            kleinfenster(b, h, ya, hh)

    # Lübecker Hochgiebel: drei breite Staffeln, in jeder eine hohe spitzbogige Blende mit zwei Lichtern, Lisenen und schwarz glasierte Kanten
    n, c = 3, .52
    top = AHC + 1.0
    re, ys, sw = staffeln(h, c, n, TANC, .46, top)
    ws, blenden, lis = sw - .34, [], []
    for i in range(n):                   # von außen nach innen
        cx = h - (i + .5) * sw
        yu = .34
        while yu + 1.05 < ys[i] - .30:
            hoch_ = min(1.62, ys[i] - .34 - yu - ws * .72)
            blenden.append((cx, yu, yu + hoch_))
            yu += hoch_ + ws * .72 + .34
    b = halbgiebel(K, 'g_luebeck', h, TANC, re, mitte=[nische(0, c * 2 - .34, y0, yk, 'spitz', .52, 8) for y0, yk in ((.34, 1.75), (2.66, 3.95), (4.84, 5.02))],
                   nischen=[nische(cx, ws, y0, yk, 'spitz', ws * .72, 8) for cx, y0, yk in blenden], tiefe=.12)
    platten(b, h, c, sw, ys, top, 'glasur', d=.075, ueber=.05)
    for i in range(n):                   # Lisenen zwischen den Staffeln, die oberste Schicht glasiert
        x = h - (i + 1) * sw
        yo = ys[i]
        b.quader(x - .075, .0, ZF, x + .075, yo - .02, ZF + .05, 'glasur', ohne='hu')
    for cx, y0, yk in blenden:           # Teilung der Blenden: Mittelstab und zwei kleine Fenster
        b.quader(cx - .035, y0, ZF - .12, cx + .035, yk + ws * .30, ZF - .026, 'leib', ohne='hu')     # 4 mm vor der Hauswand, sonst flimmert es
        if y0 < 2.4:
            for s in (-1, 1):
                Q(b, cx + s * ws * .27 - ws * .15, y0 + .16, cx + s * ws * .27 + ws * .15, y0 + .86, ZF - .108, 'bleiglas')
    b = K.teil('krone_luebeck', 'krone', breite=BB, gleich=1, gewicht=3, waende=['rot'])
    paar(b, 'g_luebeck', h)
    for y0, yk in ((.34, 1.75), (2.66, 3.95)):
        fluegel(b, h - .30, h + .30, y0 + .12, yk - .12, ZF - .09, 2, 4, fb=.035, sb=.018)

    # Schweifgiebel aus Putz: breite geschwungene Schultern, zwei Gesimse, oben ein Segmentbogen
    st = bezier((h, .55), (h - .06, 1.45), (h - 1.10, 1.25), (h - 1.32, 2.22), 6) + bezier((h - 1.46, 2.22), (h - 1.50, 3.05), (1.30, 3.05), (1.16, 4.12), 6)
    kopf_ = [(1.04, 4.12), (1.04, 4.62)] + [(1.04 * math.cos(t), 4.62 + .74 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)[1:]]
    kopf_[-1] = (0, 4.62 + .74)
    re = [(h, 0)] + st + kopf_
    b = halbgiebel(K, 'g_schweif', h, TANC, re, vorn='putzw', flanke=None)
    b.zug([(.05, ZR), (.05, ZF + .05), (.02, ZF + .08), (-.07, ZF + .08), (-.10, ZF)], re, 'putzw', zu=False)       # Randwulst
    spirale(b, h - .27, .80, .21, ZF, .10, 'putzw', um=1.4, n=12, breit=.065, ab=R(60))
    for y, x1 in ((2.22, h - 1.30), (4.12, 1.18)):
        b.profil([(ZF, y - .20), (ZF + .04, y - .20), (ZF + .04, y - .10), (ZF + .10, y - .05), (ZF + .16, y), (ZF + .16, y + .05), (ZF, y + .08)], 0, x1 + .06, 'putzw', enden=True)
    b = K.teil('krone_schweif', 'krone', breite=BB, gleich=1, gewicht=4, waende=['putz'])
    paar(b, 'g_schweif', h)
    for cx, y0, w, hh, ny in ((h - 1.05, .46, .84, 1.22, 3), (h + 1.05, .46, .84, 1.22, 3), (h, 2.62, .84, 1.12, 3)):
        giebelfenster(b, cx, y0, w, hh, 2, ny)
    walze(b, h, 4.86, .25, ZF, ZF + .05, 'weiss', 14)
    kreis(b, h, 4.86, .18, ZF + .055, 'glas', 12)

    def stube(b, m, gy):                 # Walm mit Fenstergaube
        giebelfenster(b, m, 1.14, .84, gy - .28 - 1.14, 2, 3, z=.36)
    walmgiebel(K, 'krone_walm', BB, TANC, 2, stube)

    # ---------- Giebel Flanderns ----------
    # Viele kleine Stufen; in der Mitte ein Kreuzfenster unter einem Bogen, darüber eine schmale Nische
    c, n, top = .36, 9, AHC + .80
    re, ys, sw = staffeln(h, c, n, TANC, .26, top)
    A1, A2 = nische(0, 1.42, .30, 2.18, 'rund', n=12), nische(0, .56, 3.52, 4.16, 'rund', n=8)
    for e, zg, wand in (('', 'ziegel', 'rot'), ('_a', 'ziegela', 'schlamm')):
        b = halbgiebel(K, 'g_bruegge' + e, h, TANC, re, vorn=zg, mitte=[A1, A2], nischen=[nische(1.62, .62, .52, 1.26, 'rund', n=8)], grund=zg, tiefe=.12)
        platten(b, h, c, sw, ys, top, 'stein', d=.045, ueber=.025)
        b.profil([(ZF, .10), (ZF + .03, .10), (ZF + .05, .14), (ZF + .05, .18), (ZF, .21)], 0, h - .02, 'stein')
        fluegel(b, 1.62 - .24, 1.62 + .24, .62, 1.36, ZF - .095, 2, 2, fb=.035, sb=.018)
        anker(b, 1.02, 2.62)
        b = K.teil('krone_bruegge' + e, 'krone', breite=BB, gleich=1, gewicht=5, waende=[wand])
        paar(b, 'g_bruegge' + e, h)
        steinkreuz(b, h - .52, h + .52, .44, 2.16, ZF - .055, kb=.08)
        kreis(b, h, 2.50, .17, ZF - .112, 'stein', 12)
        kreis(b, h, 2.50, .11, ZF - .106, 'bleiglas', 12)
        Q(b, h - .12, 3.62, h + .12, 4.14, ZF - .11, 'dunkel')
        b.quader(h - .05, top + .045, ZR + .08, h + .05, top + .42, ZF - .06, 'stein', ohne='u')     # Fiale
        kuppel(b, h, top + .50, .09, ZF - .15, .09, 'stein', 8)
    # Burgundischer Giebel: drei hohe schlanke Nischen nebeneinander, in jeder ein Fenster über dem anderen
    re, ys, sw = staffeln(h, c, 8, TANC, .30, top)
    N0, N1 = nische(0, 1.02, .26, 3.66, 'rund', n=10), nische(1.36, .92, .26, 2.06, 'rund', n=10)
    b = halbgiebel(K, 'g_bruegge_b', h, TANC, re, mitte=[N0], nischen=[N1, nische(2.52, .46, .40, .86, 'rund', n=8)], grund='ziegel', tiefe=.12)
    platten(b, h, c, sw, ys, top, 'stein', d=.045, ueber=.025)
    for L in (N1,):
        steinkreuz(b, 1.36 - .40, 1.36 + .40, .40, 1.98, ZF - .055, kb=.07)
    b = K.teil('krone_bruegge_b', 'krone', breite=BB, gleich=1, gewicht=4, waende=['rot'])
    paar(b, 'g_bruegge_b', h)
    steinkreuz(b, h - .44, h + .44, .40, 1.98, ZF - .055, kb=.075)
    steinkreuz(b, h - .44, h + .44, 2.32, 3.68, ZF - .055, kb=.075)
    for y0 in (2.02,):
        b.quader(h - .51, y0, ZF - .12, h + .51, y0 + .22, ZF - .085, 'stein', ohne='hlr')             # Maßwerkbrüstung zwischen den Fenstern
        for i in range(3):
            kreis(b, h + (i - 1) * .30, y0 + .11, .08, ZF - .080, 'ziegel', 8)
    b.quader(h - .05, top + .045, ZR + .08, h + .05, top + .42, ZF - .06, 'stein', ohne='u')

    # ---------- Dach und Anbauten ----------
    gaube(K, 'dach_gaube', 1.0, 1.12, NEIGC, giebel=42, nx=2, ny=3)
    kamin(K)
    eisenanker(K)
    lampe(K)
    blumen(K)
    ausleger(K)

    if ROH:
        roh(K, BILD or os.path.join(AUS, 'roh.png'))
        return
    kachel(K, 'rot', KLOSTER, KBREIT, hell=HELL)
    kachel(K, 'schlamm', KLOSTER, KBREIT, hell=.72, kontrast=.22, bunt=0., relief='rot')
    kachel(K, 'putz', 'plastered_wall', 2.4, hell=.80, kontrast=.8)
    kachel(K, 'dach', 'hohlpfanne', 2.35, hell=DACHHELL, bunt=.35, orm=True, eben=.5)

    # ---------- Regeln ----------
    HELLE = ['#ece6d8', '#f2ede0', '#e9dfc6', '#dfdbd0', '#e2dbcb', '#e4d8b6', '#d6cfbf', '#efe7d2']
    hanse = {
        'feld': [1.75, 2.15], 'geschoss': G, 'erdgeschoss': EG, 'rand': .5,
        'wand': {'name': 'rot', 'kachel': 'rot', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .6, 'gewicht': 2.4, 'farben': ['#b77a65', '#aa6d5b', '#bd8069', '#965f51', '#b27463', '#8c5c4d', '#a97460']},
        'waende': [{'name': 'schlamm', 'kachel': 'schlamm', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .4, 'gewicht': 1, 'farben': HELLE},   # geschlämmter Backstein: die Ziegel bleiben unter der Farbe sichtbar
                   {'name': 'putz', 'kachel': 'putz', 'mauer': 'rot', 'abplatzen': .1, 'feucht': .35, 'algen': .2, 'flecken': .35, 'gewicht': 1.5, 'farben': HELLE + ['#e6d2a8', '#c9cfc4', '#dcc3ae', '#c7ccd0'], 'familien': ['putzhaus']}],
        'farben': {'wand': ['#b77a65'], 'akzent': ['#1d3a2a', '#3a2418', '#5a1c18', '#22344a', '#23322e', '#3f4a2a']},
        'dach': {'form': 'sattel', 'neigung': NEIGC, 'ueberstand': .12, 'zurStrasse': 1, 'kachel': 'dach', 'farben': ROTDACH + ['#c98a72', '#8d8984'], 'rand': '#4c463f', 'kamine': .6, 'gauben': {'anteil': .55, 'abstand': 3.2, 'hoch': .28}},
        'haus': {'breite': [5.6, 9.4], 'traufsprung': 1.8},
        'balkon': 0, 'edel': 0, 'band': .55, 'baender': 'alle', 'dg': 0, 'krone': 1, 'symmetrie': .75,
        'tueren': {'abstand': 11, 'mitte': .7, 'wand': 2.6}, 'hof': {'fenster': .7}, 'glas': {'spiegel': .34},
    }
    K.regeln = hanse
    backe(K)
    T = lambda n, **k: (n, k)
    LAEDEN = lambda woerter, g=.22: [*[T('eg_laden_' + w, gewicht=g) for w in WAREN], T('eg_laden_tuer', gewicht=g * 2.6), *['anbau_wort_' + kurz(w) for w in woerter]]
    REST = [T('sims', nur='giebel'), 'sims_t', 'dach_gaube', 'dach_kamin', 'anbau_lampe', T('anbau_schild', anteil=.05), T('anbau_schild_b', anteil=.05)]
    unten = lambda namen, sitz: [T(n, rolle='eg', art='fenster', familie=None, familien=[f], gewicht=g, sitz=sitz) for f, l in namen.items() for n, g in l]
    BACK, PUTZ = ['og_luebeck', 'og_luebeck_gard'], ['og_putz', 'og_putz_gard']
    spielart(K, 'amsterdam_hanse', BACK + PUTZ + unten({'luebeck': (('og_luebeck', 3), ('og_luebeck_gard', 2)), 'putzhaus': (('og_putz', 3), ('og_putz_gard', 2))}, .82)
             + [T('eg_portal', gewicht=4), T('eg_tuer_b', gewicht=1.2), T('eg_tuer_c', gewicht=1.4), T('eg_tor', gewicht=.5, breit=None), *LAEDEN(DE),
                T('krone_hanse', gewicht=5, waende=['rot']), T('krone_luebeck', gewicht=4, waende=['rot']), T('krone_hanse_a', gewicht=5, waende=['schlamm']), T('krone_schweif', gewicht=5, waende=['putz']), T('krone_walm', gewicht=1.6, waende=['putz', 'schlamm']),
                'band_glasur', 'band_putz', T('sockel', waende=['rot']), T('sockel_grau', waende=['schlamm', 'putz']), T('anbau_anker', hoehe=.34)] + REST, hanse, ['rot', 'schlamm', 'putz', 'dach'])
    flandern = json.loads(json.dumps(hanse))
    flandern.update(feld=[1.6, 1.95], geschoss=3.1, erdgeschoss=3.6, haus={'breite': [5.0, 8.4], 'traufsprung': 1.6}, band=.25, dg=1, symmetrie=.6, tueren={'abstand': 9, 'mitte': .4, 'wand': 2.6},
                    wand={'name': 'rot', 'kachel': 'rot', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .6, 'gewicht': 3,
                          'farben': ['#b98468', '#cfae7e', '#a9705a', '#d6b98c', '#b87a5e', '#c9a678', '#9c6653', '#c29a74', '#d2b284', '#ae7862']},     # gelber und roter Backstein, gemessen an Fotos (Farbton 12 bis 37)
                    waende=[{'name': 'schlamm', 'kachel': 'schlamm', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .4, 'gewicht': 1.5, 'farben': ['#f0ead9', '#ece2cc', '#f4efe4', '#e6dcc4', '#dcd5c6', '#eadbb8'], 'familien': ['kreuz']}],
                    farben={'wand': ['#b98468'], 'akzent': ['#1d3a2a', '#5a1c18', '#23322e', '#4a1a18', '#274a3a', '#3a2418']})
    flandern['dach'].update(zurStrasse=.62, kamine=.9)
    spielart(K, 'amsterdam_bruegge', [T('og_travee', ab=3), T('og_travee_gard', ab=3), 'og_kreuz', 'og_kreuz_gard', 'og_kreuz_zu', 'dg_travee', 'dg_travee_gard',
                                      *[T(n, rolle='eg', art='fenster', familie=None, gewicht=g, sitz=.74) for n, g in (('og_kreuz', 4), ('og_kreuz_gard', 2), ('og_kreuz_zu', 1))],
                                      T('eg_tuer_c', gewicht=3), T('eg_tuer_b', gewicht=1.5), T('eg_tuer_n', gewicht=1), *LAEDEN(NL),
                                      T('krone_bruegge', gewicht=5, waende=['rot']), T('krone_bruegge_b', gewicht=4, waende=['rot']), T('krone_bruegge_a', gewicht=5, waende=['schlamm']),
                                      'band', T('sockel', waende=['rot']), T('sockel_grau', waende=['schlamm']), T('anbau_anker', hoehe=.34)] + REST + [T(n, familien=['kreuz'], anteil=.04) for n in ('anbau_blumen', 'anbau_blumen_b')], flandern, ['rot', 'schlamm', 'dach'])
    fertig(K, ['amsterdam_hanse', 'amsterdam_bruegge'])


# =====================================================================================================================
# Satz b: Backstein-Zeilen von 1900 bis 1935 (amsterdam_neu) und die Häuser des Nordens (amsterdam_nord)
# =====================================================================================================================
def satz_b():
    K = anfang('amsterdam_neu')
    stoffe(K, 'zeile', 1.9, dichte=1.5)
    matt(K, 'zeile', 1.)
    K.foto('ziegelw', 'zeile', 1.9, tint='wand', hell=HELL * 1.30, schmutz=0, var=.05, streifen=0, relief=1., kante=0, dichte=1.5)      # schmale Wandstreifen neben dem Erker: sauber wie die Wand daneben
    matt(K, None)
    K.foto('klinker', ZIEGEL, ZBREIT, hell=.075, farbe=(1., .88, .95), schmutz=.5, var=.1, streifen=.3, moos=.3, relief=1., kante=.004, dichte=.6)   # dunkler Klinker des Sockels
    K.farbton('teer', (.022, .022, .025), rau=.8, schmutz=.6, var=.25, dichte=.5)                                                               # geteerter Sockel der dänischen Häuser
    K.glas('scheibe2', vorhang=0., farbe=(.20, .245, .27))       # Glas eines offen stehenden Flügels: man sieht hindurch auf Wand und Himmel
    G, EG = 3.0, 3.05

    # ---------- Backstein-Zeile: breites dreiteiliges Fenster, weißer Rahmen fast bündig, Flügel in der Akzentfarbe, Oberlichter mit kleinen Scheiben ----------
    W, H, SITZ = 1.90, 1.46, .34
    L = bogen('gerade', -W / 2, W / 2, 0, H)

    def dreiteil(b, leiter=True, gard=False, auf=False):
        """In der Mitte eine feste Scheibe, außen schmale Drehflügel, darüber ein Band von Oberlichtern. leiter: Flügel farbig mit liegenden Sprossen (Amsterdamer Schule), sonst alles weiß (Hamburg, Bremen)"""
        fl = 'lack' if leiter else 'weiss'
        blockrahmen(b, L)
        xa, xb, ya, yb = -W / 2 + KB, W / 2 - KB, KB, H - KB
        yo, z = yb - .34, -TL - .035
        xs = [xa, xa + (xb - xa) * .26, xb - (xb - xa) * .26, xb]
        b.quader(xa, yo - .03, -TL - .055, xb, yo + .03, -TL, 'weiss', ohne='hlr')          # Kämpfer
        for x in xs[1:3]:
            b.quader(x - .03, ya, -TL - .055, x + .03, yo - .03, -TL - .005, 'weiss', ohne='hou')
            Q(b, x - .03, yo + .03, x + .03, yb, z + .005, 'weiss')
        for i in range(3):
            x0, x1 = xs[i] + (.03 if i else 0), xs[i + 1] - (.03 if i < 2 else 0)
            fluegel(b, x0, x1, yo + .03, yb, z, ((4 if i == 1 else 2) if leiter else (2 if i == 1 else 1)), 1, glas='bleiglas' if leiter else 'glas', fb=.035, rahmen=fl)
            if i == 1:
                fluegel(b, x0, x1, ya, yo - .03, z, 1 if leiter else 2, 1, fb=.04 if leiter else .05, seiten=.24 if gard else 0)
            elif auf and i == 2:
                offen(b, x0, x1, ya, yo - .03, z, 62, nx=1, ny=3 if leiter else 1, rahmen=fl)
            else:
                fluegel(b, x0, x1, ya, yo - .03, z, 1, 3 if leiter else 1, rahmen=fl, glas='vitrage' if gard and not leiter else 'glas')
        bank(b, W)
        strek(b, W, H, h=.20)
    for name, gew, kw in (('og_neu', 5, {}), ('og_neu_gard', 3, {'gard': True}), ('og_neu_auf', 1.2, {'auf': True})):
        dreiteil(K.teil(name, 'og', loch=L, sitz=SITZ, gewicht=gew, familie='leiter'), **kw)
    for name, gew, kw in (('og_neu_w', 5, {}), ('og_neu_w_gard', 3, {'gard': True})):
        dreiteil(K.teil(name, 'og', loch=L, sitz=SITZ, gewicht=gew, familie='weiss'), leiter=False, **kw)

    # Balkon mit gemauerter Brüstung: Tür und Fenster in einem Rahmen
    HB = 2.06
    LBk = bogen('gerade', -W / 2, W / 2, 0, HB)
    b = K.teil('og_neu_balkon', 'og', loch=LBk, sitz=.06, gewicht=1, balkon=1)
    blockrahmen(b, LBk)
    xa, xb, ya, yb = -W / 2 + KB, W / 2 - KB, KB, HB - KB
    yo, z, xt = yb - .34, -TL - .035, -W / 2 + KB + .80
    b.quader(xa, yo - .03, -TL - .055, xb, yo + .03, -TL, 'weiss', ohne='hlr')
    b.quader(xt, ya, -TL - .055, xt + .06, yo - .03, -TL - .005, 'weiss', ohne='hou')
    Q(b, xt - .02, yo + .03, xt + .08, yb, z + .005, 'weiss')                            # Pfosten zwischen den Oberlichtern
    fluegel(b, xa, xt, yo + .03, yb, z, 2, 1, glas='bleiglas', fb=.035, rahmen='lack')
    fluegel(b, xt + .06, xb, yo + .03, yb, z, 3, 1, glas='bleiglas', fb=.035, rahmen='lack')
    fluegel(b, xa, xt, ya, yo - .03, z, 1, 4, fb=.07, rahmen='lack')                     # Tür
    Q(b, xa + .07, ya + .07, xt - .07, ya + .50, z - .004, 'lack')
    Q(b, xt + .06, ya, xb, .82, z, 'lack')                                               # Holzbrüstung unter dem Fenster
    b.quader(xt + .06, .82, -TL - .055, xb, .88, -TL, 'weiss', ohne='hlr')
    fluegel(b, xt + .06, xb, .88, yo - .03, z, 2, 1, fb=.045, seiten=.2)
    strek(b, W, HB, h=.20)
    BX, BT, BH = 1.15, .95, .90
    b.quader(-BX, -.10, 0, BX, .0, BT, 'stein', ohne='h')
    b.quader(-BX, 0, BT - .12, BX, BH, BT, 'ziegel', ohne='u')
    for s in (-1, 1):
        x0, x1 = sorted((s * BX, s * (BX - .12)))
        b.quader(x0, 0, 0, x1, BH, BT - .12, 'ziegel', ohne='uhv')
        b.quader(x0 - .025, BH, 0, x1 + .025, BH + .06, BT - .12, 'stein', ohne='uhv')
    b.quader(-BX - .025, BH, BT - .145, BX + .025, BH + .06, BT + .025, 'stein', ohne='u')

    # Erker: gemauerter Kasten mit Fensterband, füllt Feld und Geschoss
    BE, EH, ET = 2.6, 3.0, .60
    X0, X1, FY0, FY1 = -BE / 2 + .14, BE / 2 - .14, .86, 2.40
    b = K.teil('erker_neu', 'erker', art='og', breite=BE)
    Q(b, -BE / 2, 0, X0, EH, 0, 'ziegelw')
    Q(b, X1, 0, BE / 2, EH, 0, 'ziegelw')
    b.quader(X0, 0, 0, X1, .80, ET, 'ziegel', ohne='hou')
    b.quader(X0 - .03, .80, 0, X1 + .03, FY0, ET + .03, 'stein', ohne='h')
    b.quader(X0 - .02, FY1, 0, X1 + .02, FY1 + .12, ET + .02, 'stein', ohne='h')
    b.quader(X0, FY1 + .12, 0, X1, EH, ET, 'ziegel', ohne='hou')
    for x in (X0, X1 - .09):
        b.quader(x, FY0, ET - .09, x + .09, FY1, ET, 'weiss', ohne='ou')
    fy = FY1 - .36
    Q(b, X0 + .09, fy - .03, X1 - .09, fy + .03, ET - .02, 'weiss')
    xs = [X0 + .09, X0 + .09 + .52, X1 - .09 - .52, X1 - .09]
    for i in range(3):
        fluegel(b, xs[i], xs[i + 1], fy + .03, FY1, ET - .03, 3 if i == 1 else 2, 1, glas='bleiglas', fb=.035, rahmen='lack')
        fluegel(b, xs[i], xs[i + 1], FY0, fy - .03, ET - .03, 1, 1 if i == 1 else 3, fb=.045, rahmen='weiss' if i == 1 else 'lack', seiten=.22 if i == 1 else 0)
    for s in (-1, 1):                    # Seitenfenster
        pv = len(b.v)
        fluegel(b, 0, ET - .09, fy + .03, FY1, -.03, 2, 1, glas='bleiglas', fb=.035, rahmen='lack')
        fluegel(b, 0, ET - .09, FY0, fy - .03, -.03, 1, 3, fb=.045, rahmen='lack')
        Q(b, 0, fy - .03, ET - .09, fy + .03, -.02, 'weiss')
        seit(b, pv, (lambda x, y, zz: (X1 + zz, y, ET - .09 - x)) if s > 0 else (lambda x, y, zz: (X0 - zz, y, x)))
    b = K.teil('erkerdach_neu', 'erkerdach', breite=BE)
    b.quader(X0 - .09, 0, 0, X1 + .09, .10, ET + .09, 'stein', ohne='ho')
    b.viereck((X0 - .09, .10, ET + .09), (X1 + .09, .10, ET + .09), (X1 + .09, .10, 0), (X0 - .09, .10, 0), 'zink')
    b = K.teil('erkerfuss_neu', 'erkerfuss', breite=BE)
    for i in range(3):                   # gestufte Auskragung aus Ziegel
        b.quader(X0 + i * .10, -.13 * (i + 1), 0, X1 - i * .10, -.13 * i, ET * (1 - i / 3.), 'ziegel', ohne='ho')

    # Haustür unter einem Betonvordach; das Türblatt mit hohem schmalem Leiterfenster
    def blatt_neu(b, x0, x1, hoch, z):
        Q(b, x0, 0, x1, hoch, z, 'lack')
        cx = (x0 + x1) / 2
        b.quader(x0 + .10, .16, z, x1 - .10, .76, z + .014, 'lack', ohne='h')
        fluegel(b, cx - .17, cx + .17, .98, hoch - .15, z + .02, 1, 4, fb=.03, sb=.02, rahmen='lack')
        Q(b, cx - .10, .83, cx + .10, .88, z + .004, 'messing')
        b.dreh([(.0, 0), (.022, .0), (.03, .02), (.018, .04), (.0, .045)], x1 - .07, z, 6, 'messing', y0=1.02)

    def fuss(b, xi, xa):                 # Klinkersockel zwischen Türöffnung und Vordachkante: die Seite lässt ihn auf der Breite des ganzen Teils weg
        for s in (-1, 1):
            x0, x1 = sorted((s * xi, s * xa))
            b.profil([(0, -.10), (.039, -.10), (.039, .40), (.0, .44)], x0, x1, 'klinker', enden=True)     # 4 mm vor sockel_neu (.035): in einer Ebene flimmern beide

    def neutuer(name, WT, gewicht, zwei):
        HT = 2.04
        LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
        b = K.teil(name, 'eg', art='tuer', loch=LT, sitz=.10, gewicht=gewicht, boden=1)
        b.zug([(0, 0), (0, -.06)], LT[1:] + LT[:1], 'leib', zu=False)
        b.zug([(0, -.06), (-.06, -.06), (-.06, -.14)], LT[1:] + LT[:1], 'weiss', zu=False)
        if zwei:                         # zwei Türen nebeneinander: unten die eine Wohnung, die Treppe hinauf die andere
            b.quader(-.05, 0, -.14, .05, HT - .06, -.06, 'weiss', ohne='hou')
            blatt_neu(b, -WT / 2 + .06, -.05, HT - .06, -.13)
            blatt_neu(b, .05, WT / 2 - .06, HT - .06, -.13)
        else:
            blatt_neu(b, -WT / 2 + .06, WT / 2 - .06, HT - .06, -.13)
        strek(b, WT, HT, h=.16)
        b.quader(-WT / 2 - .28, HT + .16, 0, WT / 2 + .28, HT + .23, .55, 'stein', ohne='h')
        b.quader(-WT / 2 - .05, -.10, -.15, WT / 2 + .05, 0, .34, 'hart', ohne='hu')
        fuss(b, WT / 2, WT / 2 + .28)
    neutuer('eg_neu_tuer', 1.02, 3, False)
    neutuer('eg_neu_tuer2', 2.0, 2.2, True)

    # Bogentür der Amsterdamer Schule: gemauerter Rundbogen, Brettertür mit kleinem rundem Fenster
    WR, HR = 1.04, 1.62
    LR = bogen('rund', -WR / 2, WR / 2, 0, HR, n=12)
    b = K.teil('eg_neu_tuer_b', 'eg', art='tuer', loch=LR, sitz=.10, gewicht=2.4, boden=1)
    b.zug([(0, 0), (0, -.10)], LR[1:] + LR[:1], 'leib', zu=False)
    b.zug([(0, -.10), (-.06, -.10), (-.06, -.16)], LR[1:] + LR[:1], 'weiss', zu=False)
    bogenband(b, LR, .20, 'strek', .012)
    b.scheibe([(x * (WR - .12) / WR, y if y < .01 else y - .06 * (y - HR) / (WR / 2) if y > HR else y) for x, y in LR], -.15, 'bretter')
    walze(b, 0, 1.56, .19, -.15, -.125, 'lack', 12)
    kreis(b, 0, 1.56, .145, -.12, 'bleiglas', 12)
    b.quader(-WR / 2 + .06, .0, -.15, WR / 2 - .06, .20, -.135, 'lack', ohne='h')
    for y in (.45, 1.15):
        Q(b, -WR / 2 + .06, y - .025, .22, y + .025, -.144, 'eisen')
    b.quader(WR / 2 - .17, .98, -.15, WR / 2 - .13, 1.12, -.11, 'messing', ohne='h')
    Q(b, -.12, .84, .12, .90, -.143, 'messing')
    b.quader(-WR / 2 - .05, -.10, -.17, WR / 2 + .05, 0, .34, 'hart', ohne='hu')
    fuss(b, WR / 2, WR / 2 + .20)

    b = K.teil('sims_neu', 'sims', breite=1.6, traufe=1)        # Kastenrinne: weißer Holzkasten unter der Traufe
    b.profil([(0, -.42), (.03, -.42), (.03, -.34), (.26, -.32), (.30, -.28), (.30, -.165), (.28, -.165), (.28, -.20), (.18, -.20), (0, .02)], 0, 1.6, 'weissg')
    b = K.teil('sockel_neu', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.035, 0), (.035, .50), (.0, .54)], 0, 2.0, 'klinker')
    b = K.teil('band_neu', 'band', breite=2.0)        # Betonband
    b.profil([(0, -.06), (.02, -.06), (.02, .06), (0, .06)], 0, 2.0, 'stein')
    gaube(K, 'dach_gaube_neu', 2.1, 1.22, 45, teile=3, nx=1, ny=1)
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=1)
    b.quader(-.42, -.9, -.24, .42, 1.25, .24, 'kaminz', ohne='uo')
    b.quader(-.46, 1.25, -.28, .46, 1.33, .28, 'stein')
    for x in (-.24, 0, .24):
        b.dreh([(.075, 1.33), (.09, 1.37), (.07, 1.60), (.085, 1.63), (.055, 1.64), (.055, 1.58)], x, 0, 6, 'ton')
        nach(b, [(x + .055 * math.cos(math.pi * i / 3), 1.585, .055 * math.sin(math.pi * i / 3)) for i in range(6)], (0, 1, 0), 'dunkel')
    b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.25)      # Fallrohr aus Zink
    b.quader(-.04, .0, .03, .04, 3.0, .11, 'zink', ohne='ou')
    for y in (.9, 2.1):
        b.quader(-.055, y, 0, .055, y + .03, .115, 'schelle', ohne='h')
    b = K.teil('anbau_lampe', 'anbau', hoehe=2.6, anteil=.06)
    laterne(b)
    blumen(K)

    # ---------- Der Norden: bündige weiße Sprossenfenster in flacher Einfassung, nach außen aufgehend ----------
    WN, HN, SN = 1.10, 1.46, .48
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)

    def nordfenster(b, gard=None, auf=False):
        kb = .06
        b.zug([(0, 0), (0, -.03)], LN, 'weiss')
        b.zug([(0, -.03), (-kb, -.03), (-kb, -.08)], LN, 'weiss')
        xa, xb, ya, yb, z = -WN / 2 + kb, WN / 2 - kb, kb, HN - kb, -.045
        yk = ya + (yb - ya) * .70
        b.quader(-.03, ya, -.075, .03, yb, -.025, 'weiss', ohne='hou')
        for x0, x1 in ((xa, -.03), (.03, xb)):
            b.quader(x0, yk - .03, -.075, x1, yk + .03, -.025, 'weiss', ohne='hlr')
            fluegel(b, x0, x1, yk + .03, yb, z, 1, 1, fb=.035)
            if auf and x0 > 0:
                offen(b, x0, x1, ya, yk - .03, z, 55, nx=1, ny=3, fb=.04, sb=.02)
            else:
                fluegel(b, x0, x1, ya, yk - .03, z, 1, 3, fb=.04, sb=.02, glas='vitrage' if gard == 'store' else 'glas', seiten=.3 if gard == 'seiten' else 0)
        for x0, x1 in ((-WN / 2 - .09, -WN / 2), (WN / 2, WN / 2 + .09)):       # Einfassung
            b.quader(x0, 0, 0, x1, HN + .07, .014, 'weiss', ohne='hu')
        b.quader(-WN / 2, HN, 0, WN / 2, HN + .07, .014, 'weiss', ohne='hulr')
        b.profil([(0, -.06), (.05, -.06), (.06, -.045), (.06, -.012), (0, .004)], -WN / 2 - .11, WN / 2 + .11, 'weiss', enden=True)
    for name, gew, kw in (('og_nord', 5, {}), ('og_nord_gard', 2.5, {'gard': 'seiten'}), ('og_nord_store', 1.5, {'gard': 'store'}), ('og_nord_auf', 1., {'auf': True})):
        nordfenster(K.teil(name, 'og', loch=LN, sitz=SN, gewicht=gew, familie='nord'), **kw)

    # Zweiflüglige Füllungstür mit Oberlicht, weiße Einfassung mit Gesims, zwei Granitstufen
    WD, HD, HO = 1.06, 2.10, 1.80
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_nord_tuer', 'eg', art='tuer', loch=LD, sitz=.16, gewicht=3, boden=1)
    b.zug([(0, 0), (0, -.12)], LD[1:] + LD[:1], 'weiss', zu=False)
    Q(b, -WD / 2, 0, WD / 2, HO, -.12, 'lack')
    b.quader(-.018, 0, -.12, .018, HO, -.10, 'lack', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .07, s * (WD / 2 - .07)))
        b.quader(x0, .16, -.12, x1, .70, -.106, 'lack', ohne='h')
        b.quader(x0, .86, -.12, x1, HO - .12, -.106, 'lack', ohne='h')
    b.dreh([(.0, 0), (.022, .0), (.03, .02), (.018, .04), (.0, .045)], .06, -.10, 6, 'messing', y0=.98)
    b.quader(-WD / 2, HO, -.12, WD / 2, HO + .05, -.06, 'weiss', ohne='hlr')
    fluegel(b, -WD / 2, WD / 2, HO + .05, HD, -.10, 4, 1, fb=.035)
    for s in (-1, 1):
        x0, x1 = sorted((s * WD / 2, s * (WD / 2 + .14)))
        b.quader(x0, -.0, 0, x1, HD, .03, 'weiss', ohne='hu')
    b.profil([(0, HD), (.035, HD), (.035, HD + .04), (.07, HD + .06), (.11, HD + .09), (.11, HD + .12), (0, HD + .12)], -WD / 2 - .17, WD / 2 + .17, 'weiss', enden=True)
    b.quader(-WD / 2 - .15, -.08, -.14, WD / 2 + .15, 0, .30, 'hart', ohne='hu')
    b.quader(-WD / 2 - .16, -.16, 0, WD / 2 + .16, -.08, .58, 'hart', ohne='hu')

    # Einflüglige Brettertür mit drei kleinen Scheiben, schlichtes weißes Brett ringsum
    WB_, HB_ = .98, 2.0
    LB_ = bogen('gerade', -WB_ / 2, WB_ / 2, 0, HB_)
    b = K.teil('eg_nord_tuer_b', 'eg', art='tuer', loch=LB_, sitz=.14, gewicht=2.2, boden=1)
    b.zug([(0, 0), (0, -.10)], LB_[1:] + LB_[:1], 'weiss', zu=False)
    Q(b, -WB_ / 2, 0, WB_ / 2, HB_, -.10, 'bretter')
    b.quader(-WB_ / 2 + .02, 0, -.10, WB_ / 2 - .02, .20, -.085, 'lack', ohne='h')
    fluegel(b, -.33, .33, 1.38, 1.74, -.08, 3, 1, fb=.04, sb=.03, rahmen='lack')
    b.quader(-.33, .86, -.10, .33, .94, -.085, 'lack', ohne='h')
    b.dreh([(.0, 0), (.022, .0), (.03, .02), (.018, .04), (.0, .045)], WB_ / 2 - .09, -.10, 6, 'messing', y0=1.05)
    Q(b, -.13, 1.12, .13, 1.18, -.096, 'messing')
    for s in (-1, 1):
        x0, x1 = sorted((s * WB_ / 2, s * (WB_ / 2 + .11)))
        b.quader(x0, -.0, 0, x1, HB_ + .11, .022, 'weiss', ohne='hu')
    b.quader(-WB_ / 2, HB_, 0, WB_ / 2, HB_ + .11, .022, 'weiss', ohne='hulr')
    b.quader(-WB_ / 2 - .11, -.14, -.12, WB_ / 2 + .11, 0, .36, 'hart', ohne='hu')

    # Zweiflüglige Rautentür im flachen Bogen
    WQ, HQ = 1.12, 1.94
    LQ = bogen('segment', -WQ / 2, WQ / 2, 0, HQ, .16, n=8)
    b = K.teil('eg_nord_tuer_c', 'eg', art='tuer', loch=LQ, sitz=.12, gewicht=2, boden=1)
    b.zug([(0, 0), (0, -.13)], LQ[1:] + LQ[:1], 'weiss', zu=False)
    bogenband(b, LQ, .11, 'weiss', .02)
    for s in (-1, 1):
        x0, x1 = sorted((s * WQ / 2, s * (WQ / 2 + .11)))
        b.quader(x0, 0, 0, x1, HQ, .02, 'weiss', ohne='hou')
        b.quader(x0 - .012, HQ - .06, 0, x1 + .012, HQ + .05, .036, 'weiss', ohne='h')     # Kämpfer: deckt den Stoß von Pfosten und Bogen
    b.scheibe(LQ, -.13, 'lack')
    b.quader(-.02, 0, -.13, .02, HQ + .15, -.108, 'lack', ohne='hou')
    for s in (-1, 1):
        cx = s * (WQ / 4 + .01)
        b.quader(cx - .20, .12, -.13, cx + .20, .58, -.116, 'lack', ohne='h')
        for y0, y1 in ((.68, 1.24), (1.32, 1.84)):
            ym = (y0 + y1) / 2
            nach(b, [(cx, y0, -.112), (cx + .19, ym, -.112), (cx, y1, -.112), (cx - .19, ym, -.112)], (0, 0, 1), 'lack')
            for (xa_, ya_), (xb_, yb_) in (((cx, y0), (cx + .19, ym)), ((cx + .19, ym), (cx, y1)), ((cx, y1), (cx - .19, ym)), ((cx - .19, ym), (cx, y0))):
                nach(b, [(xa_, ya_, -.13), (xb_, yb_, -.13), (xb_, yb_, -.112), (xa_, ya_, -.112)], (yb_ - ya_, xa_ - xb_, 0), 'lack')
    b.dreh([(.0, 0), (.022, .0), (.03, .02), (.018, .04), (.0, .045)], .055, -.108, 6, 'messing', y0=1.0)
    b.quader(-WQ / 2 - .11, -.12, -.15, WQ / 2 + .11, 0, .34, 'hart', ohne='hu')

    # Dänischer Laden: ein großes Schaufenster in der Putzwand, daneben die verglaste Ladentür
    WS, HS = 1.28, 1.95
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    innen(K, .79, .5)
    xa, xb, yk = -WS / 2 + .07, WS / 2 - .07, HS - .42
    b = vorlage(K, 'schaufenster', loch=LS)
    b.zug([(0, 0), (0, -.05)], LS, 'weiss')
    b.zug([(0, -.05), (-.07, -.05), (-.07, -.12)], LS, 'lack')
    b.quader(xa, yk - .03, -.12, xb, yk + .03, -.05, 'lack', ohne='hlr')
    Q(b, xa - .03, .79, xb + .03, yk, -.105, 'innen')
    fluegel(b, xa, xb, yk + .03, HS - .07, -.09, 4, 1, fb=.025, sb=.03, rahmen='lack')
    b.profil([(0, -.07), (.09, -.07), (.10, -.05), (.10, -.015), (0, .004)], -WS / 2 - .06, WS / 2 + .06, 'hart', enden=True)
    for x0, x1 in ((-WS / 2 - .07, -WS / 2), (WS / 2, WS / 2 + .07)):
        b.quader(x0, 0, 0, x1, HS + .07, .014, 'weiss', ohne='hu')
    b.quader(-WS / 2, HS, 0, WS / 2, HS + .07, .014, 'weiss', ohne='hulr')

    def nordladen(b, wort=None):
        ware, *malen = LADEN[wort] if wort else ('dosen',)
        leihe(b, 'schaufenster')
        Q(b, xa - .03, .04, xb + .03, .79, -.105, auslage(K, ware, .07))
        if wort:                         # Schildbrett über dem Fenster
            b.quader(-.72, HS + .15, 0, .72, HS + .43, .045, 'lack', ohne='hv')
            Q(b, -.72, HS + .15, .72, HS + .43, .045, schildstoff(K, wort, HS + .16, 1.3, .26, *malen))
    nordladen(K.teil('eg_nord_schau', 'eg', art='laden', loch=LS, sitz=.5, gewicht=1.2))
    for w in DK:
        nordladen(K.teil('eg_nord_schau_' + kurz(w), 'eg', art='laden', loch=LS, sitz=.5, gewicht=.7), w)
    k = K._neu('stoffn', None, .8)       # Markisentuch der Lokale: Weinrot, Grün oder Creme wären je Haus zu viel; ein dunkles Grün mit heller Kante passt zu allen Hausfarben
    kante = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .20)), .5)), .24, .27, 0, 1)
    c, r, nrm = K._altern(k, k.mix(kante, (.045, .115, .075), (.62, .58, .47)), .85, .4, .1, .2, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)
    b = K.teil('anbau_markise_nord', 'anbau', platz='mitte', dehnen=1, breite=1.6, an=['eg_nord_schau_' + kurz(w) for w in DK if LADEN[w][0] in ('gast', 'blumen', 'kaese', 'brot', 'wein')], anteil=.45, geschosse='eg', vorn=1)
    MY, MZ = .5 + HS + .12, 1.05
    beide(b, [(-.78, MY - .46, MZ), (.78, MY - .46, MZ), (.78, MY, .05), (-.78, MY, .05)], 'stoffn')
    beide(b, [(-.78, MY - .64, MZ), (.78, MY - .64, MZ), (.78, MY - .46, MZ), (-.78, MY - .46, MZ)], 'stoffn')
    for x in (-.74, .74):
        stange(b, (x, MY - .47, MZ), (x, MY - .80, .05), .02, 'eisen')
    b.quader(-.78, MY - .03, 0, .78, MY + .05, .08, 'lack', ohne='h')

    WL_, HL_ = 1.06, 2.32
    LL_ = bogen('gerade', -WL_ / 2, WL_ / 2, 0, HL_)
    b = K.teil('eg_nord_ladentuer', 'eg', art='laden', loch=LL_, sitz=.12, gewicht=1.3, boden=1)
    b.zug([(0, 0), (0, -.10)], LL_[1:] + LL_[:1], 'weiss', zu=False)
    b.zug([(0, -.10), (-.06, -.10), (-.06, -.17)], LL_[1:] + LL_[:1], 'lack', zu=False)
    b.quader(-WL_ / 2 + .06, 1.94, -.17, WL_ / 2 - .06, 2.0, -.10, 'lack', ohne='hlr')
    Q(b, -WL_ / 2 + .06, 2.0, WL_ / 2 - .06, HL_ - .06, -.15, 'schau')
    fluegel(b, -WL_ / 2 + .06, WL_ / 2 - .06, 0, 1.94, -.14, 2, 1, glas='schau', fb=.10, sb=.035, rahmen='lack')
    Q(b, -WL_ / 2 + .16, .10, WL_ / 2 - .16, .52, -.144, 'lack')
    stange(b, (WL_ / 2 - .12, .92, -.11), (WL_ / 2 - .12, 1.22, -.11), .022, 'messing')
    for x0, x1 in ((-WL_ / 2 - .07, -WL_ / 2), (WL_ / 2, WL_ / 2 + .07)):
        b.quader(x0, 0, 0, x1, HL_ + .07, .014, 'weiss', ohne='hu')
    b.quader(-WL_ / 2, HL_, 0, WL_ / 2, HL_ + .07, .014, 'weiss', ohne='hulr')
    b.quader(-WL_ / 2 - .07, -.12, -.18, WL_ / 2 + .07, 0, .30, 'hart', ohne='hu')

    # Tordurchfahrt zum Hof: Korbbogen, Brettflügel in der Akzentfarbe
    WG, HG = 1.9, 2.08
    LG = bogen('segment', -WG / 2, WG / 2, 0, HG, .15, n=6)
    b = K.teil('eg_nord_tor', 'eg', art='tor', loch=LG, sitz=.02, gewicht=.35, boden=1, breit=1)
    b.zug([(0, 0), (0, -.14)], LG[1:] + LG[:1], 'weiss', zu=False)
    bogenband(b, LG, .08, 'weiss', .012)
    for s in (-1, 1):
        x0, x1 = sorted((s * WG / 2, s * (WG / 2 + .08)))
        Q(b, x0, 0, x1, HG, .012, 'weiss')
    b.scheibe(LG, -.14, 'bretter')
    b.quader(-.015, 0, -.14, .015, HG + .14, -.118, 'bretter', ohne='hou')
    for s in (-1, 1):
        for y in (.4, 1.75):
            x0, x1 = sorted((s * WG / 2, s * .3))
            Q(b, x0, y - .028, x1, y + .028, -.134, 'eisen')
    b.quader(-WG / 2 - .08, -.02, -.16, WG / 2 + .08, 0, .16, 'hart', ohne='hu')

    b = K.teil('sims_nord', 'sims', breite=1.6, traufe=1)       # kräftiges weißes Kranzgesims unter der Traufe, davor die Zinkrinne, in die das Fallrohr mündet
    b.profil([(0, -.60), (.03, -.60), (.03, -.52), (.07, -.48), (.07, -.42), (.13, -.36), (.20, -.33), (.24, -.31), (.24, -.27), (0, .0)], 0, 1.6, 'weissg')
    for i in range(4):                   # Zahnschnitt
        b.quader(.10 + i * .4, -.42, .07, .30 + i * .4, -.36, .12, 'weissg', ohne='hol')
    b.profil([(.275, -.29), (.285, -.355), (.32, -.39), (.36, -.39), (.395, -.355), (.405, -.29), (.39, -.29), (.38, -.345), (.355, -.375), (.325, -.375), (.30, -.345), (.29, -.29)], 0, 1.6, 'zink')
    b = K.teil('band_nord', 'band', breite=1.6)                  # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.11), (.025, -.11), (.025, -.03), (.06, .0), (.085, .03), (.085, .055), (0, .085)], 0, 1.6, 'weissg')
    b = K.teil('sockel_nord', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.02, 0), (.02, .42), (0, .42)], 0, 2.0, 'teer')
    gaube(K, 'dach_gaube_nord', 1.0, 1.12, 48, giebel=40, nx=2, ny=3)
    gaube(K, 'dach_gaube_nord_g', 1.0, 1.12, 48, giebel=40, nx=2, ny=3, holz='dunkelgruen')
    b = K.teil('dach_kamin_nord', 'dach', art='kamin', gewicht=1)            # weiß geschlämmter Schornstein mit Kragen
    b.quader(-.28, -.9, -.22, .28, 1.25, .22, 'weissg', ohne='uo')
    b.quader(-.32, 1.25, -.26, .32, 1.40, .26, 'weissg')
    b.quader(-.18, 1.40, -.12, .18, 1.42, .12, 'dunkel', ohne='u')

    # ---------- Kachelbare Flächen ----------
    if ROH:
        roh(K, BILD or os.path.join(AUS, 'roh.png'))
        return
    kachel(K, 'neu', 'zeile', 1.9, hell=HELL)
    kachel(K, 'gelb', 'daenisch', 2.4, hell=HELL)
    kachel(K, 'rot', KLOSTER, KBREIT, hell=HELL)
    kachel(K, 'putz', 'plastered_wall', 2.4, hell=.80, kontrast=.8)
    kachel(K, 'dach', 'hohlpfanne', 2.35, hell=DACHHELL, bunt=.35, orm=True, eben=.5)

    # ---------- Regeln ----------
    neu = {
        'feld': [2.2, 3.3], 'geschoss': G, 'erdgeschoss': EG, 'rand': .45,
        'wand': {'name': 'ziegel', 'kachel': 'neu', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .55},
        'farben': {'wand': ['#ad8070', '#a07062', '#b48876', '#977066', '#a87d6c', '#8c6a62', '#b8947e', '#9c7266', '#84665f', '#c6b194'],
                   'akzent': ['#17301f', '#1b3a26', '#f2ead6', '#17301f', '#1c2b3f', '#4f1714', '#e8dcc0', '#23322e', '#2a4a3a']},
        'dach': {'form': 'sattel', 'formen': [['sattel', 4], ['walm', 1]], 'neigung': 45, 'ueberstand': .22, 'kachel': 'dach', 'farben': ROTDACH + GRAUDACH, 'rand': '#4c463f', 'kamine': .7, 'gauben': {'anteil': .6, 'abstand': 3.4, 'hoch': .3}},
        'haus': {'breite': [5.5, 8.5], 'traufsprung': .35},
        'balkon': .4, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': .6, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .5,
        'erker': {'anteil': .32, 'von': 1, 'bis': 2, 'spalte': 'seite'},
        'tueren': {'abstand': 7, 'mitte': .3, 'wand': 2.4}, 'hof': {'fenster': .75}, 'glas': {'spiegel': .34},
    }
    NYHAVN = ['#dd7240', '#f3cc5e', '#a9aec4', '#a8452f', '#f2e4bf', '#e6e2d8', '#e8b04a', '#9ab4c2', '#c96a4a', '#e8bfa8', '#6e6e70', '#f3da90', '#93a78c', '#dc8248']   # Nyhavn nach Fotos: Orange, Gelb, Lavendel, Ziegelrot, Creme, Hellgrau, Ocker, Hellblau, Rosa, Dunkelgrau, Grün
    nord = {
        'feld': [1.45, 1.75], 'geschoss': G, 'erdgeschoss': EG, 'rand': .4,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'rot', 'abplatzen': 0, 'feucht': .4, 'algen': .2, 'flecken': .5, 'laufspuren': .5, 'gewicht': 4.5},
        'waende': [{'name': 'gelb', 'kachel': 'gelb', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .5, 'gewicht': .7, 'farben': ['#e0c49a', '#d8b98c', '#e6d0aa', '#cfb084']},
                   {'name': 'rot', 'kachel': 'rot', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .55, 'gewicht': 1, 'farben': ['#b27662', '#a56a58', '#9a6454', '#ad7160']}],
        'farben': {'wand': NYHAVN, 'akzent': ['#1d3a2a', '#22344a', '#5a1c18', '#23322e', '#2f5a5a', '#3a2418', '#274a7a', '#6b6a3a']},
        'dach': {'form': 'sattel', 'neigung': 48, 'ueberstand': .27, 'kachel': 'dach', 'farben': ['#d98650', '#cc7845', '#c46d4e', '#cb7a4c', '#6c6a68', '#d27a58'], 'rand': '#d8d2c4', 'kamine': .8, 'gauben': {'anteil': .75, 'abstand': 2.6, 'hoch': .28}},
        'haus': {'breite': [6.5, 12], 'traufsprung': 1.2},
        'balkon': 0, 'edel': 0, 'band': .8, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .6,
        'tueren': {'abstand': 10, 'mitte': .4, 'wand': 2.4}, 'hof': {'fenster': .7}, 'glas': {'spiegel': .34},
    }
    K.regeln = neu
    backe(K)
    T = lambda n, **k: (n, k)
    spielart(K, 'amsterdam_neu', ['og_neu', 'og_neu_gard', 'og_neu_auf', 'og_neu_w', 'og_neu_w_gard', 'og_neu_balkon', 'erker_neu', 'erkerdach_neu', 'erkerfuss_neu',
                                  *[T(n, rolle='eg', art='fenster', gewicht=g, familie=None, familien=[f], **k) for k in ({'sitz': 1.08, 'bis': 1}, {'sitz': .80, 'ab': 2}) for f, l in (('leiter', (('og_neu', 3), ('og_neu_gard', 3))), ('weiss', (('og_neu_w', 3), ('og_neu_w_gard', 3)))) for n, g in l], 'eg_neu_tuer_b', 'eg_neu_tuer', 'eg_neu_tuer2',
                                  'sims_neu', 'sockel_neu', 'band_neu', 'dach_gaube_neu', 'dach_kamin', 'anbau_rohr', 'anbau_lampe', 'anbau_blumen', 'anbau_blumen_b'], neu, ['neu', 'dach'])
    NORDF = ['og_nord', 'og_nord_gard', 'og_nord_store', 'og_nord_auf']
    RUND = ['band_nord', 'sims_nord', 'sockel_nord', 'dach_gaube_nord', T('dach_gaube_nord_g', gewicht=.7), 'dach_kamin_nord', 'anbau_rohr', 'anbau_lampe', 'anbau_blumen', 'anbau_blumen_b']
    spielart(K, 'amsterdam_nord', NORDF + [*[T(n, rolle='eg', art='fenster', gewicht=g, familie=None, **k) for k in ({'sitz': 1.18, 'bis': 1}, {'sitz': .92, 'ab': 2}) for n, g in (('og_nord', 4), ('og_nord_store', 2.5), ('og_nord_gard', 2))],
                                   'eg_nord_tuer', 'eg_nord_tuer_b', 'eg_nord_tuer_c', 'eg_nord_tor'] + RUND, nord, ['putz', 'gelb', 'rot', 'dach'])
    einkauf = json.loads(json.dumps(nord))
    einkauf['tueren'] = {'abstand': 12, 'mitte': .1, 'wand': 2.4}
    einkauf['erdgeschoss'] = 3.4
    spielart(K, 'amsterdam_nord_laden', NORDF + [T('eg_nord_schau', neutral=1, gewicht=.6), *['eg_nord_schau_' + kurz(w) for w in DK], 'eg_nord_ladentuer', T('og_nord', rolle='eg', art='fenster', sitz=.92, gewicht=.5, familie=None), 'eg_nord_tuer', 'eg_nord_tuer_b', 'eg_nord_tuer_c',
                                         'anbau_markise_nord'] + RUND, einkauf, ['putz', 'gelb', 'rot', 'dach'])
    fertig(K, ['amsterdam_nord', 'amsterdam_nord_laden', 'amsterdam_neu'])


if not (REGELN or ROH):
    schriftbogen()
for name, satz in (('a', satz_a), ('b', satz_b), ('c', satz_c)):
    if name in SATZ:
        satz()
