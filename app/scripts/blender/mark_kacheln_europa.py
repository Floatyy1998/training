# Eigene Feinzeichnungen für gotische und barocke Wahrzeichen (Region europa): rechnet aus Abstandsfeldern ein Höhenbild und daraus Farbe, Relief und Rauheit.
# Eigene Arbeit (CC0), nur die Steinkörnung kommt aus einem CC0-Foto (als graues Rohbild übergeben). Ohne Blender: <Python von Blender> -I mark_kacheln_europa.py <Ausgabeordner> <Korn.raw 2048x2048 8 Bit grau> [Namen]
# eu_fenster : ein Maßwerkfenster mit vier Bahnen. u 0..1 = Breite; v 0..0,5 = Schaft (stapelbar), v 0,5..1 = Kopf (0 bis 0,9 Breiten über dem Bogenansatz, Scheitel bei 0,866)
# eu_blende  : Blendmaßwerk. v 0..0,25 = Schaft (streckbar, 4 Bahnen je u), v 0,25..0,65 = Kopf mit Giebeln (2 Einheiten, Höhe 1,6 Einheiten), v 0,65..1: links (u 0..0,5) Giebelfeld, rechts Vierpassfries
# eu_schar   : Blechdach mit Stehfalzen, 4 Scharen je Breite
# eu_quader  : glatte Werksteinmauer, 12 Lagen je 0,4 m, enge Fugen, einzelne Steine deutlich dunkler oder heller (alte und ausgewechselte)
# eu_barock  : Bogen barocker Bauteile (Breite 10 m). u 0..0,25 v 0..0,5 Bogenfenster | u 0,25..0,5 Rechteckfenster mit Giebelverdachung | u 0,5..0,625 Pilaster mit Blattkapitell | u 0,625..0,75 gequaderte Lisene |
#              u 0,75..1 Bogentür || v 0,5..0,625 Rankenfries (4 je Breite) | v 0,625..0,75 Zahnschnitt mit Eierstab (16 je Breite) || v 0,75..1: Kartusche | Fruchtgehänge | Ovalfenster | Muschel
import sys, os, json, struct, zlib
import numpy as np

N = 2048


def png(pfad, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]  # Zeile 0 = unten (v = 0)
    roh = np.concatenate([np.zeros((a.shape[0], 1), np.uint8), a.reshape(a.shape[0], -1)], 1).tobytes()
    st = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', a.shape[1], a.shape[0], 8, 2, 0, 0, 0)) + st(b'IDAT', zlib.compress(roh, 4)) + st(b'IEND', b''))


glatt = lambda x, a=0., b=1.: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hyp = np.hypot


def weich(a, r, rund_x=True):
    """Kastenfilter dreimal, waagrecht umlaufend"""
    r = int(max(1, r))
    for _ in range(3):
        for ax in (0, 1):
            b = np.concatenate([np.take(a, range(-r, 0), ax), a, np.take(a, range(0, r + 1), ax)], ax) if ax == 1 or rund_x else a
            c = np.cumsum(b, ax, dtype=np.float64)
            a = ((np.take(c, range(2 * r, b.shape[ax] - 1), ax) - np.take(c, range(0, b.shape[ax] - 2 * r - 1), ax)) / (2 * r)).astype(np.float32)
    return a


def stab(d, w, h):
    """Rundstab mit Fase: Höhe h in der Mitte, w halbe Breite"""
    t = np.clip(1 - np.abs(d) / w, 0, 1)
    return h * (.55 * np.minimum(1, t * 3) + .45 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)))


def spitzbogen(x, y, c, w, zs=0.):
    """Abstand zur Linie eines gleichseitigen Spitzbogens über [c - w, c + w] samt senkrechten Schenkeln nach unten; negativ = innen"""
    r, dx, dy = 2 * w, np.abs(x - c), y - zs
    return np.where(dy > 0, hyp(dx + w, np.maximum(dy, 0)) - r, dx - w)


def pass_(x, y, cx, cy, r, n, dreh=0., rl=None, ab=None):
    """n-Pass in einem Kreis: negativ in der Öffnung"""
    rl = rl or r * (.50 if n == 4 else .52 if n == 3 else .40)
    ab = ab or r - rl
    d = hyp(x - cx, y - cy) - ab * .75
    for k in range(n):
        w = dreh + 2 * np.pi * k / n
        d = np.minimum(d, hyp(x - cx - ab * np.cos(w), y - cy - ab * np.sin(w)) - rl)
    return d


def fertig(name, aus, h, stein, dunkel, korn, tiefe, breite, farbe=None, rau=None, was=''):
    """h: Höhe 0..1, tiefe: Höhe 1 in Kachelbreiten; stein: 0..1 Anteil Stein; dunkel: Farbe der Füllung (H x W x 3) oder None"""
    k = korn * .5 + np.roll(korn, 700, 1) * .5
    hk = h * tiefe + (k - .5) * .0016 * stein
    gx, gy = (np.roll(hk, -1, 1) - np.roll(hk, 1, 1)) * N / 2, (np.roll(hk, -1, 0) - np.roll(hk, 1, 0)) * N / 2
    s = np.maximum(1, hyp(gx, gy) / 1.7)
    gx, gy = gx / s, gy / s
    l = np.sqrt(gx * gx + gy * gy + 1)
    normal = np.stack([-gx / l, -gy / l, 1 / l], 2) * .5 + .5
    ao = np.ones_like(h)
    for r, st in ((6, 1.), (18, .9), (48, .8)):  # Schatten in den Tiefen: wie weit liegt der Punkt unter seiner Umgebung
        ao -= st * np.clip(weich(h, r) - h, 0, 1) * .55
    ao = np.clip(ao, .22, 1)
    rand = np.clip(h - weich(h, 5), 0, 1)
    f = np.array((.40, .37, .32) if farbe is None else farbe, np.float32)
    c = (f if f.ndim == 3 else f[None, None]) * (.55 + .9 * k)[..., None] * (ao * (1 + .5 * rand))[..., None]
    if dunkel is not None:
        c = c * stein[..., None] + dunkel * (1 - stein[..., None]) * (.35 + .65 * ao[..., None])
    o = os.path.join(aus, name)
    os.makedirs(o, exist_ok=True)
    srgb = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
    png(os.path.join(o, 'color.png'), srgb)
    png(os.path.join(o, 'normal.png'), normal)
    r = np.repeat((rau if rau is not None else np.where(stein > .5, .86, .3))[..., None] * np.ones((1, 1, 1)), 3, 2)
    png(os.path.join(o, 'rough.png'), r)
    json.dump({'id': name, 'quelle': 'eigene Arbeit, gerechnet mit scripts/blender/mark_kacheln_europa.py' + was, 'lizenz': 'CC0 1.0', 'breite_m': breite}, open(os.path.join(o, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(name, 'mittlere Farbe', np.round(c.reshape(-1, 3).mean(0), 3), 'Stein', round(float(stein.mean()), 2))


def gitterpunkte():
    a = (np.arange(N, dtype=np.float32) + .5) / N
    return np.meshgrid(a, a)  # u, v (v nach oben)


def fenster(aus, korn):
    u, v = gitterpunkte()
    kopf = v > .5
    x, y = u, np.where(kopf, (v - .5) * 1.8, 0.)
    H, B1, B2, B3 = np.zeros_like(u), .030, .021, .015
    leg = lambda *a: [np.maximum(H, q, out=H) for q in a]
    dx = np.minimum(np.abs(u - .5), np.minimum(u, 1 - u))  # Hauptpfosten in der Mitte und am Rand
    dn = np.minimum(np.abs(u - .25), np.abs(u - .75))
    leg(np.where(kopf & (y > .02), 0, stab(dx, B1, 1.)), np.where(kopf & (y > .02), 0, stab(dn, B2, .72)))
    k = kopf.astype(np.float32)
    leg(k * stab(np.minimum(np.abs(spitzbogen(x, y, .5, .5)), 9), B1 * 1.25, 1.))
    for c in (.25, .75):
        leg(k * stab(spitzbogen(x, y, c, .25), B1 * .9, 1.) * (np.abs(x - c) < .27))
        leg(k * stab(hyp(x - c, y - .2795) - .125, B2, .8))
        d = pass_(x, y, c, .2795, .118, 4, np.pi / 4)
        leg(k * np.where(hyp(x - c, y - .2795) < .122, glatt(d, 0, .02) * .5, 0))
        for e in (c - .125, c + .125):  # kleine Bahn mit Nasen
            s = spitzbogen(x, y, e, .125)
            leg(k * stab(s, B2, .72) * (np.abs(x - e) < .14))
            d = np.minimum(np.minimum(hyp(x - e, y - .135) - .045, hyp(np.abs(x - e) - .052, y - .055) - .052), np.where(y < .05, np.abs(x - e) - .105, 9))
            leg(k * np.where(s < 0, glatt(d, 0, .02) * .5, 0))
    leg(k * stab(hyp(x - .5, y - .559) - .25, B1, 1.))  # großer Kreis mit Sechspass und innerem Ring
    d = pass_(x, y, .5, .559, .236, 6, np.pi / 6, rl=.082, ab=.150)
    d = np.minimum(d, hyp(x - .5, y - .559) - .070)
    leg(k * np.where(hyp(x - .5, y - .559) < .245, glatt(d, 0, .022) * .6, 0))
    leg(k * stab(np.where(hyp(x - .5, y - .559) < .13, hyp(x - .5, y - .559) - .075, 9), B3, .62))
    aussen = k * (spitzbogen(x, y, .5, .5) > 0)
    H = np.maximum(H, aussen * .9)
    stein = glatt(H, .06, .2)
    # Glas: Bleifelder mit leicht verschiedenen Scheiben, waagrechte Windeisen
    z = np.where(kopf, 2.2 + y * 1.1, v * 2.2)  # in Fensterbreiten
    ei = np.abs((z * 5.5 + .5) % 1 - .5) / 5.5
    fx, fz = np.floor(u * 16), np.floor(z * 16)
    zu = np.sin(fx * 127.1 + fz * 311.7) * 43758.5453
    zu -= np.floor(zu)
    zv = np.sin(fx * 269.5 + fz * 183.3) * 43758.5453
    zv -= np.floor(zv)
    blei = np.minimum(np.abs((u * 16 + .5) % 1 - .5), np.abs((z * 16 + .5) % 1 - .5)) / 16
    g = np.array((.030, .038, .050), np.float32)[None, None] * (.45 + 1.1 * zu)[..., None] * (1 + .35 * (zv - .5)[..., None] * np.array((1.2, 0, -1.2), np.float32))
    g = g * (glatt(blei, .0008, .0026) * .8 + .2)[..., None]
    eis = (glatt(-ei, -.0062, -.0040) * (1 - stein))
    g = g * (1 - eis[..., None]) + np.array((.055, .052, .048), np.float32) * eis[..., None]
    H = np.maximum(H, eis * .12)
    fertig('eu_fenster', aus, H, stein, g.astype(np.float32), korn, .055, 4.5)


def blende(aus, korn):
    u, v = gitterpunkte()
    H = np.zeros_like(u)
    leg = lambda *a: [np.maximum(H, q, out=H) for q in a]
    # Schaft und Unterteil des Kopfs: Rundstäbe, dazwischen vertiefte Felder mit Innenleiste
    ks, kk, kg = v < .25, (v >= .25) & (v < .65), v >= .65
    dg = np.abs((u * 2 + .5) % 1 - .5) / 2   # Hauptstab je Einheit
    dm = np.abs((u * 4 + .5) % 1 - .5) / 4   # Mittelstab
    x, y = (u * 2) % 1, (v - .25) * 4.      # Einheit: x 0..1, y 0..1,6
    unten = ks | (kk & (y < .55))
    leg(np.where(ks | kk, stab(dg, .036, 1.), 0), np.where(unten, stab(dm, .022, .7), 0))
    innen = np.where(unten, dm, 9)
    leg(np.where(unten, .30 * glatt(-innen, -.040, -.032), 0))
    # Kopf: zwei Bahnen mit Nasen, Kreis mit Vierpass, Bogen, Giebel mit Krabben und Kreuzblume
    y1, k = y - .42, (kk & (y > .40)).astype(np.float32)
    drin = spitzbogen(x, y1, .5, .43)
    for e in (.25, .75):
        s = spitzbogen(x, y1, e, .20)
        leg(k * stab(s, .035, .72) * (np.abs(x - e) < .24) * (drin < .02))
        d = np.minimum(np.minimum(hyp(x - e, y1 - .215) - .072, hyp(np.abs(x - e) - .083, y1 - .085) - .083), np.where(y1 < .08, np.abs(x - e) - .168, 9))
        leg(k * np.where(s < 0, glatt(d, 0, .035) * .52, 0))
    rk = hyp(x - .5, y1 - .47)
    leg(k * stab(rk - .185, .034, .8))
    leg(k * np.where(rk < .18, glatt(pass_(x, y1, .5, .47, .165, 4, np.pi / 4), 0, .03) * .55, 0))
    leg(k * stab(drin, .045, 1.) * (y1 > -.02))
    giebel = (1.12 - y1) * .43 / 1.02 - np.abs(x - .5)   # > 0 innerhalb des Giebeldreiecks
    kb = ((y1 * 7.0) % 1)
    krabbe = np.where((y1 > .15) & (y1 < 1.05), stab(hyp((giebel + .055) * 1.0, (kb - .5) / 7.0 * .9) - .0, .050, .85), 0)
    leg(k * stab(giebel, .050, 1.) * (y1 > .05), k * krabbe)
    leg(k * np.where((giebel > .04) & (drin > .04), .22, 0) * (y1 > .1))
    leg(k * stab(np.abs(x - .5), .028, .9) * ((y1 > 1.0) & (y1 < 1.18)))
    leg(k * (stab(hyp((x - .5), (y1 - 1.085) * 1.1) - .055, .045, .95)))
    # seitlich neben dem Giebel: schmale senkrechte Stäbe
    seit = np.abs((x * 8 + .5) % 1 - .5) / 8
    leg(k * np.where(giebel < -.07, stab(seit, .020, .45), 0))
    leg(np.where(kk & (y > 1.54), .9, 0) * glatt(y, 1.535, 1.555))
    # Giebelfeld (links): Dreieck mit Sechspasskreis, unten zwei Dreipässe
    x, y = np.clip(u * 2, 0, 1), (v - .65) / .35 * 1.75
    li = kg & (u < .5)
    k = li.astype(np.float32)
    inn = (1.75 - y) / 3.5 - np.abs(x - .5)
    rk = hyp(x - .5, y - .56)
    leg(k * stab(inn, .05, 1.) * 1., k * np.where(inn < 0, .8, 0), k * stab(y - .02, .04, 1.))
    leg(k * stab(rk - .27, .038, .95), k * np.where(rk < .265, glatt(pass_(x, y, .5, .56, .245, 6, 0, rl=.088, ab=.155), 0, .025) * .6, 0))
    leg(k * stab(np.where(rk < .16, rk - .07, 9), .02, .7))
    for cx, cy, r in ((.17, .17, .13), (.83, .17, .13), (.5, 1.07, .155)):
        q = hyp(x - cx, y - cy)
        leg(k * stab(q - r, .03, .8), k * np.where(q < r, glatt(pass_(x, y, cx, cy, r * .9, 3, np.pi / 2), 0, .02) * .5, 0))
    q = hyp(x - .5, y - 1.38)
    leg(k * stab(q - .07, .025, .7))
    # Vierpassfries (rechts): zwei Reihen je drei Kreise im Quadrat
    x, y = (u - .5) * 6 % 1, (v - .65) / .35 * 2.1 % 1
    re = kg & (u >= .5)
    k = re.astype(np.float32)
    q = hyp(x - .5, y - .5)
    leg(k * stab(np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)), .07, .95), k * stab(q - .40, .055, .9))
    leg(k * np.where(q < .39, glatt(pass_(x, y, .5, .5, .36, 4, 0), 0, .05) * .6, 0))
    fertig('eu_blende', aus, H, np.ones_like(u), None, .5 + (korn - .5) * glatt(v, .22, .32) * glatt(1 - v, .0, .02), .034, 2.4)  # der Schaft wird weit gestreckt: dort keine Körnung


def schar(aus, korn):
    u, v = gitterpunkte()
    d = np.abs((u * 4 + .5) % 1 - .5) / 4
    H = stab(d, .0085, 1.)
    fach = np.floor(u * 4)
    for k, ab in enumerate((.12, .61, .37, .86)):  # Querfalze versetzt
        q = np.abs((v - ab + .5) % 1 - .5)
        H = np.maximum(H, np.where(fach == k, stab(q, .005, .28), 0))
    welle = weich(korn, 60) - .5
    H = np.clip(H + welle * .10, 0, 1.2)
    zu = np.sin(fach * 12.98 + np.floor((v - np.choose(fach.astype(int), (.12, .61, .37, .86))) % 1 * 1) * 78.2) * 43758.5
    zu -= np.floor(zu)
    fertig('eu_schar', aus, H, np.ones_like(u), None, korn * .35 + .33 + (zu - .5) * .10, .012, 2.4, farbe=(.40, .41, .42), rau=np.full_like(u, .55))


def alt(aus, korn):
    """Quaderwerk mit eingestreuten schwarzen Blöcken der alten Ruine (Dresdner Frauenkirche)"""
    quader(aus, korn, 'eu_alt', 24, 9.6, 12, .15)


def neu(aus, korn):
    """Dasselbe helle neue Mauerwerk fast ohne alte Steine (Kuppel und Laterne)"""
    quader(aus, korn, 'eu_neu', 24, 9.6, 12, .008)


def elbe(aus, korn):
    """Elbsandstein, ruhiger als eu_quader: die Steine unterscheiden sich nur halb so stark, das Dunkle kommt aus der Verwitterung im Atlas"""
    quader(aus, korn, 'eu_elbe', spanne=.5)


def elbfleck(aus, korn):
    """Elbsandstein als Flickwerk, 9,6 m breit: schwarzbraune alte Blöcke in Gruppen, graubraune mittlere, helle erneuerte dazwischen. Anteile nach dem Foto der Hofkirche"""
    quader(aus, korn, 'eu_elbfleck', lagen=22, breite=9.6, n=12, fleck=True)


def prager(aus, korn):
    """Schwarz verwitterter Sandstein mit einzelnen hellen Blöcken (Altstädter Brückenturm)"""
    quader(aus, korn, 'eu_prager', lagen=20, breite=9.6, n=11, russ=True)


def hell(aus, korn):
    """Ruhiges helles Quaderwerk (Budapest): feine Fugen, die Steine kaum verschieden im Ton"""
    quader(aus, korn, 'eu_hell', 12, 4.8, 6, spanne=.38)


def quader(aus, korn, name='eu_quader', lagen=12, breite=4.8, n=7, schwarz=0., spanne=1., fleck=False, russ=False):
    u, v = gitterpunkte()
    r = np.random.default_rng(7)
    f = 4.8 / breite
    hoehen = np.cumsum(np.concatenate([[0], r.choice([.8, 1., 1., 1.2], lagen)]))
    hoehen = hoehen / hoehen[-1]
    H, F = np.zeros_like(u), np.ones_like(u)
    for i in range(lagen):
        m = (v >= hoehen[i]) & (v < hoehen[i + 1])
        b = r.uniform(.55, 1.25, n)
        k = np.concatenate([[0], np.cumsum(b)])
        k = k / k[-1]
        ab = r.uniform(0, 1)
        x = (u[m] - ab) % 1
        j = np.clip(np.searchsorted(k, x, 'right') - 1, 0, n - 1)
        d = np.minimum(np.minimum(x - k[j], k[j + 1] - x), np.minimum(v[m] - hoehen[i], hoehen[i + 1] - v[m]))
        ton = np.where(r.uniform(0, 1, n) < .16, r.uniform(1.15, 1.36, n), np.where(r.uniform(0, 1, n) < .28, r.uniform(.66, .84, n), r.uniform(.90, 1.10, n)))
        ton = 1 + (ton - 1) * spanne
        if schwarz:  # helles, gleichmäßiges neues Mauerwerk, darin einzelne fast schwarze Steine
            ton = np.where(r.uniform(0, 1, n) < schwarz, r.uniform(.10, .22, n), 1 + (ton - 1) * .35)
        if russ:  # fast schwarzes altes Mauerwerk, darin einzelne helle Steine
            ton = np.where(r.uniform(0, 1, n) < .13, r.uniform(1.9, 3.3, n), np.where(r.uniform(0, 1, n) < .25, r.uniform(1.05, 1.5, n), r.uniform(.45, .85, n)))
        if fleck:
            c, y = (k[:-1] + k[1:]) / 2 + ab, (hoehen[i] + hoehen[i + 1]) / 2
            w = sum(a * np.sin(2 * np.pi * (p * c + q * y) + s) for a, p, q, s in ((.50, 1, 1, .4), (.45, 2, -1, 2.1), (.40, 1, -3, 4.), (.35, 3, 2, 1.2), (.30, 4, -3, 5.1)))
            w = w * .62 + r.normal(0, .62, n)                                   # Gruppen und Zufall etwa gleich stark
            ton = np.interp(w, (-1.7, -1.15, -.75, 0., .7, 1.3), (.30, .42, .70, .96, 1.16, 1.42))
        H[m] = .75 * glatt(d, .0006 * f, .0030 * f) + r.uniform(-.10, .10, n)[j] + (x - (k[j] + k[j + 1]) / 2) * r.uniform(-1, 1, n)[j] * .8
        F[m] = ton[j] * (.62 + .38 * glatt(d, .0004 * f, .0022 * f))
    H = np.clip(H + (weich(korn, 8) - .5) * .12, 0, 1.2)
    fertig(name, aus, H, np.full_like(u, .5), None, korn * .45 + .275, .0042, breite, farbe=np.stack([F * .40, F * .37, F * .32], 2), rau=np.full_like(u, .85))


def glatter(aus, korn):
    """Glatt geschlagener Sandstein für Gesimse, Sockel, Säulen und Gewände: genau geschnittene Stücke mit haarfeinen Fugen, feines Korn, weiche Flecken; ausdrücklich kein Felsrelief"""
    u, v = gitterpunkte()
    r = np.random.default_rng(23)
    eben = np.zeros_like(u)
    for w, st in ((1, .55), (3, .45), (40, .40), (110, .45)):  # richtungsloses Korn statt des Felsfotos
        q = weich(r.standard_normal(u.shape).astype(np.float32), w) if w > 1 else r.standard_normal(u.shape).astype(np.float32)
        eben += st * q / q.std()
    eben = np.clip(.5 + eben * .055, 0, 1)
    F, H = np.ones_like(u), np.full_like(u, .8)
    for k, fugen in enumerate(((0., .22, .47, .71), (.11, .36, .60, .86))):  # zwei Lagen von 2,4 m: in jeder laufen die Fugen durch, damit sie an Profilen nicht springen
        m = (v >= k / 2) & (v < (k + 1) / 2)
        x, f = u[m], np.array(fugen)
        d = np.abs((x[:, None] - f[None] + .5) % 1 - .5)
        n = np.searchsorted(f, x, 'right') % 4
        fuge = np.minimum(d.min(1), np.minimum(v[m] - k / 2, (k + 1) / 2 - v[m]))
        g = glatt(fuge, .0006, .0016)
        F[m] = r.uniform(.93, 1.07, 4)[n] * (.66 + .34 * g)
        H[m] = .2 + .6 * g
    fertig('eu_glatt', aus, H, np.zeros_like(u), None, eben, .0009, 4.8, farbe=np.stack([F * .40, F * .37, F * .32], 2).astype(np.float32), rau=np.full_like(u, .84))


def barock(aus, korn):
    H, art = np.zeros((N, N), np.float32), np.zeros((N, N), np.uint8)  # art: 0 Stein, 1 Glas, 2 helles Holz, 3 dunkles Holz
    glas = np.zeros((N, N), np.float32)

    def feld(u0, u1, v0, v1, hx, hy):
        s = (slice(round(v0 * N), round(v1 * N)), slice(round(u0 * N), round(u1 * N)))
        y, x = np.mgrid[0:s[0].stop - s[0].start, 0:s[1].stop - s[1].start].astype(np.float32)
        return s, (x + .5) / x.shape[1] * hx, (y + .5) / y.shape[0] * hy
    kasten = lambda x, y, x0, x1, y0, y1: np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1))  # negativ = innen
    platte = lambda d, h, f=.012: h * glatt(-d, 0, f)
    def bogen(x, y, w, zs, y0, c=.5):  # Rundbogenöffnung, negativ = innen
        return np.where(y > zs, hyp(x - c, y - zs) - w, np.maximum(np.abs(x - c) - w, y0 - y))

    def rahmen(d, h0=.42):  # Gewände: zwei Stufen und Wulst um eine Öffnung d
        return np.maximum.reduce([platte(d - .105, h0), np.where(d < .105, stab(d - .085, .022, .22) + h0, 0), np.where(d < .06, h0 + .10 * glatt(-(d - .055), 0, .012), 0)])

    def sprossen(s, x, y, d, xs, ys, tuer=False):  # Fenster in der Öffnung: Rahmen, Pfosten, Sprossen
        innen = d < 0
        r = np.minimum.reduce([np.abs(d + .018) - .010] + [np.abs(x - a) - b for a, b in xs] + [np.abs(y - a) - b for a, b in ys])
        holz = innen & (r < .008)
        H[s] = np.where(innen, np.where(holz, .16 + .06 * glatt(-r, -.008, .010), .06), H[s])
        art[s] = np.where(holz, 2, np.where(innen, 1, art[s]))
        zx, zy = np.zeros_like(x), np.zeros_like(y)
        for a, _ in xs:
            zx += x > a
        for a, _ in ys:
            zy += y > a
        z = np.sin(zx * 127.1 + zy * 311.7 + s[1].start) * 43758.5
        glas[s] = np.where(innen, .55 + .9 * (z - np.floor(z)) * .6 + .25 * glatt(y % .7, 0, .7), glas[s])

    # Bogenfenster
    s, x, y = feld(0, .25, 0, .5, 1, 2)
    d = bogen(x, y, .30, 1.42, .16)
    h = rahmen(d) * (y > .155)
    h = np.maximum(h, platte(kasten(x, y, .10, .90, .085, .155), .62), )
    h = np.maximum(h, platte(kasten(x, y, .16, .84, .02, .085), .30))
    for sx in (.155, .845):  # Kämpfer
        h = np.maximum(h, platte(kasten(x, y, sx - .055, sx + .055, 1.385, 1.44), .62))
    k = np.abs(x - .5) - .045 - (y - 1.70) * .16
    h = np.maximum(h, np.where((y > 1.69) & (y < 1.93), platte(k, .85, .02), 0))
    h = np.maximum(h, platte(kasten(x, y, .40, .60, 1.90, 1.945), .7))
    for sg in (-1, 1):  # Zwickelranken
        q = hyp(x - .5 - sg * .36, y - 1.80)
        h = np.maximum(h, stab(q - .055, .022, .32) + stab(q, .028, .32))
        h = np.maximum(h, stab(hyp((x - .5 - sg * .245) * .8, y - 1.86) - .02, .028, .3))
    H[s] = h
    sprossen(s, x, y, d, [(.5, .016), (.35, .006), (.65, .006)], [(1.40, .018), (.565, .006), (.98, .006)])
    # Rechteckfenster mit Verdachung
    s, x, y = feld(.25, .5, 0, .5, 1, 2)
    d = kasten(x, y, .22, .78, .16, 1.34)
    h = rahmen(d) * (y > .155)
    h = np.maximum(h, platte(kasten(x, y, .10, .90, .085, .155), .62))
    for sx in (.16, .84):
        h = np.maximum(h, platte(kasten(x, y, sx - .05, sx + .05, 1.40, 1.60), .5))
        h = np.maximum(h, stab(hyp(x - sx, y - 1.55) - .02, .03, .7))
    h = np.maximum(h, platte(kasten(x, y, .24, .76, 1.47, 1.58), .28))
    h = np.maximum(h, platte(kasten(x, y, .06, .94, 1.60, 1.655), .85))
    g = (1.93 - y) * 1.52 - np.abs(x - .5)
    h = np.maximum(h, np.where(y > 1.65, np.where(np.abs(g - .03) < .045, .85 - 4 * np.abs(g - .03), np.where(g > .05, .30, 0)), 0))
    h = np.maximum(h, np.where((y > 1.65) & (g > .06), stab(hyp((x - .5) * .6, y - 1.735) - .02, .035, .6), 0))
    H[s] = h
    sprossen(s, x, y, d, [(.5, .016), (.36, .006), (.64, .006)], [(.98, .018), (.565, .006), (1.16, .005)])
    # Pilaster mit Blattkapitell
    s, x, y = feld(.5, .625, 0, .5, 1, 4)
    h = np.where(y < .22, .75, 0) * np.ones_like(x)
    h = np.maximum(h, stab(y - .28, .07, .25) * (np.abs(x - .5) < .47) + np.where(np.abs(y - .28) < .07, .5, 0) * (np.abs(x - .5) < .47))
    h = np.maximum(h, np.where(np.abs(y - .40) < .045, .5 + stab(y - .40, .045, .15), 0) * (np.abs(x - .5) < .43))
    sch = (np.abs(x - .5) < .38) & (y > .4) & (y < 3.25)
    h = np.maximum(h, np.where(sch, .50, 0))
    p = kasten(x, y, .24, .76, .62, 3.05)
    h = np.where(sch & (p < 0), .50 - .20 * glatt(-p, 0, .03) + stab(p + .07, .035, .16), h)
    h = np.maximum(h, np.where(np.abs(y - 3.20) < .05, .5 + stab(y - 3.20, .05, .3), 0) * (np.abs(x - .5) < .42))
    kap = (y > 3.24) & (y < 3.84)
    q = np.abs(x - .5) - .36 - .12 * glatt(y, 3.35, 3.82) ** 2
    h = np.maximum(h, np.where(kap & (q < 0), .42, 0))
    for zz, r, ab in ((3.24, 4, .13), (3.44, 3, .13)):  # zwei Blattkränze
        for k in range(r):
            c = .5 + (k - (r - 1) / 2) * .235
            bl = np.maximum(np.abs(x - c) / .115, np.abs(y - zz - ab) / .16)
            h = np.maximum(h, np.where(bl < 1, .55 + .38 * np.sqrt(np.clip(1 - bl * bl, 0, 1)) - .20 * glatt(-np.abs(x - c), -.02, 0) - .10 * (np.abs((np.abs(x - c) * 1.2 + (y - zz)) * 14 % 1 - .5) < .18), 0))
    for sg in (-1, 1):  # Schnecken
        r_, w = hyp(x - .5 - sg * .37, y - 3.71), np.arctan2(y - 3.71, (x - .5 - sg * .37) * sg)
        h = np.maximum(h, np.where(r_ < .125, .62 + .28 * np.cos((r_ / .042 - w / (2 * np.pi)) * 2 * np.pi), 0))
    h = np.maximum(h, stab(hyp(x - .5, y - 3.80) - .03, .055, .95))
    h = np.maximum(h, np.where((y > 3.84) & (np.abs(x - .5) < .49), .95, 0))
    H[s] = h
    # gequaderte Lisene
    s, x, y = feld(.625, .75, 0, .5, 1, 4)
    fu = np.abs((y * 2.5 + .5) % 1 - .5) / 2.5
    h = np.where(np.abs(x - .5) < .46, .62 - .30 * glatt(-fu, -.045, -.010), 0)
    h = np.maximum(h, np.where((y < .2) | (y > 3.78), .85, 0))
    h = np.maximum(h, np.where((y > 3.60) & (y < 3.72), .75, 0))
    H[s] = h
    # Bogentür
    s, x, y = feld(.75, 1, 0, .5, 1, 2)
    d = bogen(x, y, .32, 1.36, -.5)
    h = rahmen(d)
    k = np.abs(x - .5) - .05 - (y - 1.66) * .16
    h = np.maximum(h, np.where((y > 1.65) & (y < 1.88), platte(k, .85, .02), 0))
    for sx in (.135, .865):
        h = np.maximum(h, platte(kasten(x, y, sx - .055, sx + .055, 1.32, 1.375), .62))
        h = np.maximum(h, platte(kasten(x, y, sx - .055, sx + .055, 0, .14), .6))
    H[s] = h
    sprossen(s, x, y, d, [(.5, .012), (.34, .006), (.66, .006)], [(1.34, .022)])
    bl = (d < 0) & (y < 1.32)
    xx = np.minimum(np.abs(x - .34), np.abs(x - .66))
    fu = np.minimum.reduce([np.where(np.abs(y - c) < g, np.minimum(.115 - xx, g - np.abs(y - c)), -1) for c, g in ((.30, .20), (.68, .12), (1.06, .20))])
    f3 = np.maximum.reduce([np.where(np.abs(y - c) < g, np.minimum(.115 - xx, g - np.abs(y - c)), -1) for c, g in ((.30, .20), (.68, .12), (1.06, .20))])
    H[s] = np.where(bl, .16 - np.where(f3 > 0, .07 * glatt(f3, 0, .015) - .06 * glatt(f3, .04, .055), 0) - .10 * (np.abs(x - .5) < .006), H[s])
    art[s] = np.where(bl, 3, art[s])
    # Rankenfries
    s, x, y = feld(0, 1, .5, .625, 8, 1)
    k = np.floor(x) % 2
    x1, y1 = x % 1, np.where(k > 0, 1 - y, y)
    h = np.where((y < .07) | (y > .93), .8, .16)
    r_, w = hyp(x1 - .5, y1 - .48), np.arctan2(y1 - .48, x1 - .5)
    h = np.maximum(h, np.where(r_ < .33, .18 + stab((r_ / .13 - w / (2 * np.pi) + .5) % 1 - .5, .27, .55), 0))
    h = np.maximum(h, np.where((r_ > .30) & (r_ < .46), .18 + .42 * glatt(np.sin(w * 7 + r_ * 16), -.1, .7) * glatt(.46 - r_, 0, .05), 0) * ((y > .08) & (y < .92)))
    h = np.maximum(h, stab(hyp(x1 - .5, y1 - .48) - .03, .06, .85))
    h = np.maximum(h, np.where((y > .08) & (y < .92), .18 + stab(np.abs(hyp(np.minimum(x1, 1 - x1), y1 - .85) - .22), .05, .45), 0))
    H[s] = h
    # Zahnschnitt mit Eierstab
    s, x, y = feld(0, 1, .625, .75, 16, 2)
    x1 = np.abs(x % 1 - .5)
    h = np.where(y < .12, .25, np.where(y < .85, np.where(x1 < .30, .62, .12), np.where(y < 1.0, .70, np.where(y < 1.55, .45, np.where(y < 1.62, .7, .98)))))
    e = hyp(x1 / .30, (y - 1.27) / .30)
    h = np.where((y > 1.0) & (y < 1.55), np.where(e < 1, .55 + .4 * np.sqrt(np.clip(1 - e * e, 0, 1)), .42 + stab(e - 1.25, .2, .3)), h)
    H[s] = h
    # Kartusche mit Krone
    s, x, y = feld(0, .25, .75, 1, 1, 1)
    w, r_ = np.arctan2(y - .42, x - .5), hyp((x - .5) / .85, y - .42)
    h = np.where(r_ < .235, .55 + .28 * np.sqrt(np.clip(1 - (r_ / .235) ** 2, 0, 1)), 0)
    h = np.maximum(h, stab(r_ - .255, .04, .9))
    h = np.maximum(h, np.where((r_ > .27) & (r_ < .37 + .035 * np.cos(w * 9)), .30 + .35 * glatt(np.cos(w * 18 + r_ * 30), -.4, .8), 0))
    for sg in (-1, 1):
        for cx, cy, rr in ((.30, .16, .085), (.33, .66, .075), (.38, .42, .055)):
            q, ww = hyp(x - .5 - sg * cx, y - cy), np.arctan2(y - cy, (x - .5 - sg * cx) * sg)
            h = np.maximum(h, np.where(q < rr, .35 + .5 * glatt(np.cos((q / rr * 1.7 - ww / (2 * np.pi)) * 2 * np.pi), -.5, .7), 0))
    kr = (y > .76) & (y < .80) & (np.abs(x - .5) < .17)
    h = np.maximum(h, np.where(kr, .85, 0))
    for c in (-.13, 0, .13):
        h = np.maximum(h, np.where((y >= .80) & (y < .94), stab(np.abs(hyp((x - .5 - c), (y - .80) * .7) - .055), .025, .75), 0))
        h = np.maximum(h, stab(hyp(x - .5 - c, y - .905), .035, .95))
    H[s] = h
    # Fruchtgehänge zwischen zwei Schleifen
    s, x, y = feld(.25, .5, .75, 1, 1, 1)
    yb = .30 + 1.75 * (x - .5) ** 2
    dick = .115 * np.clip(1 - np.abs(x - .5) / .47, .0, 1) ** .6 + .02
    q = np.abs(y - yb) / dick
    kn = np.sin(x * 55 + 3 * np.sin(y * 40)) * np.sin(y * 52 + 2 * np.sin(x * 47))
    h = np.where((q < 1) & (np.abs(x - .5) < .46), .30 + .40 * np.sqrt(np.clip(1 - q * q, 0, 1)) + .22 * kn, 0)
    for sg in (-1, 1):
        for a, b in ((.0, .06), (.05, .045), (-.05, .045)):
            h = np.maximum(h, stab(hyp(x - .5 - sg * (.42 - a * .8), (y - .74 - abs(a) * .8)) - .02, b * .8, .8))
        ba = np.abs(x - .5 - sg * (.44 + .02 * np.sin(y * 22))) - .030
        h = np.maximum(h, np.where((y > .12) & (y < .70), platte(ba, .40, .02), 0))
    H[s] = np.maximum(h, 0)
    # Ovalfenster
    s, x, y = feld(.5, .75, .75, 1, 1, 1)
    d = (hyp((x - .5) / .30, (y - .5) / .36) - 1) * .33
    h = rahmen(d * .9)
    for cy, sg in ((.93, 1), (.07, -1)):
        h = np.maximum(h, np.where(np.abs(y - cy) < .065, platte(np.abs(x - .5) - .06 - sg * (y - cy) * .3, .85, .02), 0))
    for sg in (-1, 1):
        q = hyp(x - .5 - sg * .41, y - .5)
        h = np.maximum(h, stab(q - .035, .03, .6))
    H[s] = h
    sprossen(s, x, y, d, [(.5, .010), (.35, .006), (.65, .006)], [(.5, .010), (.32, .006), (.68, .006)])
    # Muschel
    s, x, y = feld(.75, 1, .75, 1, 1, 1)
    w, r_ = np.arctan2(y - .12, x - .5), hyp(x - .5, y - .12)
    rand = .74 + .025 * np.abs(np.cos(w * 11))
    h = np.where((r_ < rand) & (w > .12) & (w < np.pi - .12), .25 + .55 * np.abs(np.cos(w * 11)) ** .8 * glatt(r_, .05, .5) + .15 * glatt(r_, .6, .74), 0)
    h = np.maximum(h, stab(hyp(x - .5, y - .13) - .06, .06, .9))
    H[s] = h
    stein = (art == 0).astype(np.float32)
    f = np.zeros((N, N, 3), np.float32)
    f[art == 1] = np.array((.040, .050, .060), np.float32)
    f *= glas[..., None]
    f[art == 2] = np.array((.36, .35, .31), np.float32)
    f[art == 3] = np.array((.085, .055, .034), np.float32)
    f *= (.75 + .5 * korn)[..., None]
    fertig('eu_barock', aus, H, stein, f, .3 + .4 * korn, .021, 10., rau=np.where(art == 1, .12, np.where(art == 0, .86, .5)).astype(np.float32))


def elphi(aus, korn):
    """Glasfassade der Elbphilharmonie: 8 x 8 Felder (je 4,3 x 3,4 m, zwei Scheiben mit Fuge in der Mitte). Klares Oval über der Mittelfuge, Punktraster zum Rand hin heller,
    die Scheiben an der Fuge gewölbt: sie läuft als S, und in manchen Feldern gibt sie eine linsenförmige schwarze Öffnung frei"""
    u, v = gitterpunkte()
    r = np.random.default_rng(11)
    x, y = (u * 8) % 1, (v * 8) % 1
    i, j = np.minimum((u * 8).astype(int), 7), np.minimum((v * 8).astype(int), 7)
    art = r.choice(3, (8, 8), p=(.38, .30, .32))  # 0 fast gerade Fuge, 1 S-Fuge, 2 Öffnung
    ton, seite, gr = r.uniform(.80, 1.22, (8, 8)), r.choice((-1., 1.), (8, 8)), r.uniform(.8, 1.15, (8, 8))
    A, T, G = art[j, i], ton[j, i], gr[j, i]
    C = seite[j, i]
    h = np.maximum(0, np.cos(np.pi * np.clip((y - .5) / .72, -.5, .5))) ** 1.3
    s = np.sin(2 * np.pi * np.clip((y - .5) / .72, -.5, .5))
    m = .5 + np.where(A == 0, 0., np.where(A == 1, .030 * s, 0.)) * C                       # Lauf der Mittelfuge
    w = np.where(A == 2, .085 * h * G, 0.)
    li, re_ = m - w * np.where(C > 0, .25, .75), m + w * np.where(C > 0, .75, .25)          # Ränder der Öffnung
    n = 2.6                                                                                # Oval mit vollen Schultern
    oval = (np.abs((x - .5) / (.40 * G)) ** n + np.abs((y - .5) / .335) ** n) ** (1 / n)
    klar = (1 - glatt(oval, .84, 1.08)) * r.choice((1., 1., .8, .35), (8, 8))[j, i]                      # manche Ovale zeichnen sich kaum ab
    f = np.array((.165, .275, .395), np.float32) * (1 + .12 * (T[..., None] - 1))          # bedrucktes Glas
    innen = np.array((.080, .160, .262), np.float32) * T[..., None]
    f = f * (1 - klar[..., None]) + innen * klar[..., None]
    f = f * (1 - .12 * (np.exp(-((oval - .93) / .07) ** 2))[..., None])                     # dunkler Saum
    beule = np.exp(-((x - m) / .16) ** 2) * h * np.where(A == 0, .25, 1.)
    zug = np.exp(-((x - m - C * .10) / .055) ** 2) * h * np.where(A == 0, .15, 1.)         # Himmel im gewölbten Glas
    f = f + (zug * .34 * klar)[..., None] * np.array((.80, 1., 1.16), np.float32)
    H = .5 + .5 * beule
    loch = glatt(x - li, 0, .010) * glatt(re_ - x, 0, .010) * (w > .004)
    f = f * (1 - loch[..., None]) + np.array((.010, .012, .016), np.float32) * loch[..., None]
    H = np.where(loch > .5, .3, H)
    fuge = np.minimum(np.minimum(x, 1 - x) * 4.3, np.minimum(y, 1 - y) * 3.4)
    fuge = np.minimum(fuge, np.where(w > .004, 9., np.abs(x - m) * 4.3))
    k = 1 - glatt(fuge, .035, .080)
    f = f * (1 - k[..., None]) + np.array((.018, .022, .027), np.float32) * k[..., None]
    H = H - .12 * k
    fertig('eu_elphi', aus, H, np.zeros_like(u), None, np.full_like(korn, .5), .0032, 34.4, farbe=f, rau=np.full_like(u, .12, np.float32))


def gurke(aus, korn):
    """Haut von 30 St Mary Axe: eine Kachel = 60 Grad x 12 Geschosse. Große Rauten (20 Grad, 4 Geschosse) mit weißen Gurten, feine Scheibenrauten mit Geschossfugen, ein dunkles Schraubenband je Kachel"""
    u, v = gitterpunkte()
    r = np.random.default_rng(5)
    a, b = (u + v) % 1, (u - v) % 1
    ia, ib = np.minimum((a * 12).astype(int), 11), np.minimum((b * 12).astype(int), 11)
    halb = ((v * 12) % 1 > .5).astype(int)                                                  # jede Raute ist an der Geschossfuge geteilt
    ton = r.uniform(.62, 1.45, (12, 12, 2))[ia, ib, halb] * (1 + .25 * r.uniform(-1, 1, (3, 3)))[np.minimum(ia // 4, 2), np.minimum(ib // 4, 2)]
    hell = (r.random((12, 12, 2)) < .13)[ia, ib, halb]
    band = a < 1 / 3
    f = np.array((.070, .135, .200), np.float32) * ton[..., None]
    f = np.where(hell[..., None], np.array((.21, .33, .40), np.float32) * (.8 + .3 * ton[..., None]), f)
    f = np.where(band[..., None], np.array((.020, .027, .038), np.float32) * (.75 + .4 * ton[..., None]), f)
    fein = np.minimum(np.abs((a * 12 + .5) % 1 - .5), np.abs((b * 12 + .5) % 1 - .5)) / 12
    gross = np.minimum(np.abs((a * 3 + .5) % 1 - .5), np.abs((b * 3 + .5) % 1 - .5)) / 3
    lage = np.abs((v * 12 + .5) % 1 - .5) / 12
    k = 1 - glatt(fein, .0014, .0028)
    f = f * (1 - .75 * k[..., None]) + np.array((.10, .115, .125), np.float32) * .75 * k[..., None]
    k = (1 - glatt(lage, .0016, .0034)) * .8
    f = f * (1 - k[..., None]) + np.array((.035, .045, .055), np.float32) * k[..., None]
    saum = (1 - glatt(gross, .010, .017)) * ~band * (.35 + .65 * (r.random((24,)) > .25)[np.minimum((v * 24).astype(int), 23)])   # helle Stützen hinter dem Glas neben den Gurten
    f = f * (1 - .62 * saum[..., None]) + np.array((.40, .54, .56), np.float32) * .62 * saum[..., None]
    g = 1 - glatt(gross, .0034, .0052)
    f = f * (1 - g[..., None]) + np.array((.60, .64, .65), np.float32) * g[..., None]
    fertig('eu_gurke', aus, .4 + .4 * g - .1 * k, np.zeros_like(u), None, np.full_like(korn, .5), .0030, 49.8, farbe=f.astype(np.float32), rau=np.where(g > .5, .5, .10))


def scherbe(aus, korn):
    """Glashaut des Shard: 32 Scheiben zu 1,5 m, 12 Geschosse zu 4 m. Weißglas mit hellem Himmel darin, Rollos in zufälliger Höhe, Geschossband, feine Pfosten"""
    u, v = gitterpunkte()
    r = np.random.default_rng(23)
    x, y = (u * 32) % 1, (v * 12) % 1
    i, j = np.minimum((u * 32).astype(int), 31), np.minimum((v * 12).astype(int), 11)
    ton = (r.uniform(.86, 1.14, (12, 32)) * r.uniform(.90, 1.10, (12, 1)))[j, i]
    f = np.array((.085, .215, .375), np.float32) * ton[..., None]
    grp = np.repeat(r.random((12, 8)), 4, 1)                                                # Rollos fallen raumweise
    tief = np.where(grp < .17, r.uniform(.25, 1., (12, 32)), np.where(r.random((12, 32)) < .10, r.uniform(.2, .9, (12, 32)), 0))[j, i]
    rollo = glatt(y - (1 - tief), -.01, .01) * (tief > 0)
    f = f * (1 - .38 * rollo[..., None]) + np.array((.34, .50, .64), np.float32) * .38 * rollo[..., None]
    b = glatt(y, .86, .875)                                                                 # Decke und Brüstung hinter dem Glas
    f = f * (1 - .55 * b[..., None]) + np.array((.24, .40, .56), np.float32) * .55 * b[..., None]
    pf, ge = np.minimum(x, 1 - x) * 1.5, np.minimum(y, 1 - y) * 4.
    k, g = 1 - glatt(pf, .028, .055), 1 - glatt(ge, .035, .07)
    f = f * (1 - .8 * k[..., None]) + np.array((.38, .50, .60), np.float32) * .8 * k[..., None]
    f = f * (1 - .7 * g[..., None]) + np.array((.08, .10, .12), np.float32) * .7 * g[..., None]
    fertig('eu_scherbe', aus, .4 + .4 * np.maximum(k, 0) - .1 * g, np.zeros_like(u), None, np.full_like(korn, .5), .0028, 48., farbe=f.astype(np.float32), rau=np.where(k > .5, .4, .10))


def scheiben(aus, korn):
    """Dachhaut der Elbphilharmonie: runde weiße Blechscheiben im Dreiecksraster auf hellgrauem Grund, 8 je Breite"""
    u, v = gitterpunkte()
    d = np.full_like(u, 9.)
    for a, b in ((0, 0), (.5, .5)):
        d = np.minimum(d, hyp((u * 8 + a) % 1 - .5, ((v * 8 + b) % 1 - .5)))
    s = 1 - glatt(d, .315, .335)
    f = (.30 + .42 * s + .03 * (korn - .5))[..., None] * np.array((.98, 1., 1.02), np.float32)
    fertig('eu_scheiben', aus, .2 + .6 * s, np.zeros_like(u), None, korn * .3 + .35, .004, 8., farbe=f)


def raute(aus, korn):
    """Schieferdach des Prager Veitsdoms: helle Rauten mit dunklem Doppelrand und kleinem Kreuz, feine Plattenreihen"""
    u, v = gitterpunkte()
    x, y = u * 3, v * 2
    a, b = x + y, x - y                                     # schräge Achsen: Raute 1/3 breit, 1/2 hoch
    p, q = np.abs((a + .5) % 1 - .5), np.abs((b + .5) % 1 - .5)
    r = np.minimum(p, q)                                    # 0 auf der Kante
    mx, my = (a % 1 + b % 1 - 1) / 2, (a % 1 - b % 1) / 2   # Lage in der Raute, 0 = Mitte
    kreuz = np.minimum(np.maximum(np.abs(mx) * 1.0, np.abs(my) * .33), np.maximum(np.abs(mx) * .33, np.abs(my) * 1.0))
    dunkel = np.clip((1 - glatt(np.abs(r - .085), .022, .034)) + (1 - glatt(kreuz, .020, .032)), 0, 1)
    wechsel = ((np.floor(a) + np.floor(b)) % 2) * .05
    reihe = np.minimum(np.abs((v * 22) % 1 - .5) * 2, 1)    # Plattenreihen
    fuge = 1 - glatt(1 - reihe, .02, .10)
    ton = (.40 + wechsel + .10 * (korn - .5)) * (1 - dunkel * .62) * (1 - fuge * .22)
    f = ton[..., None] * np.array((.96, 1.02, .97), np.float32)
    fertig('eu_raute', aus, .5 - fuge * .35 + dunkel * .08, np.zeros_like(u), None, korn * .3 + .35, .003, 4.4, farbe=f, rau=np.full_like(u, .8))


def zsolnay(aus, korn):
    """Glasierte Dachziegel der Budapester Matthiaskirche: Biberschwänze im Verband (32 je Breite, 24 Reihen), Rautenmuster aus Cremeweiß, Grün, Braun und Orange auf rotem Grund. Kachel 6 m"""
    u, v = gitterpunkte()
    r = np.random.default_rng(11)
    nx, ny = 32, 24
    j = np.minimum((v * ny).astype(int), ny - 1)
    x = (u * nx + (j % 2) * .5) % nx
    i = np.minimum(x.astype(int), nx - 1)
    fx, fy = x - i - .5, (v * ny) % 1                       # Lage im Ziegel, fy = 0 an der Unterkante
    mx, my = (i + .5 - (j % 2) * .5) / nx * 4, (j + .5) / ny * 2
    d1 = np.abs((mx + .5) % 1 - .5) * 2 + np.abs((my + .5) % 1 - .5) * 2    # 0 in der Mitte der Raute, 1 auf der Kante
    d = np.minimum(d1, 2 - d1)
    farben = np.array(((.80, .70, .56), (.20, .38, .27), (.27, .11, .06), (.74, .27, .11), (.62, .16, .09)), np.float32)
    k = np.select([d > .93, d > .78, d < .08, d < .22], [0, 2, 0, 1], np.where((np.floor(mx + .5) + np.floor(my + .5)) % 2 > 0, 3, 4))
    ton = r.uniform(.80, 1.16, (ny, nx))[j, i]
    unten = .5 * (1 - np.sqrt(np.clip(1 - (fx * 2) ** 2, 0, 1)))   # runde Unterkante
    fuge = np.maximum(1 - glatt(np.abs(fy - unten * .8), .03, .10), 1 - glatt(.5 - np.abs(fx), .02, .07))
    f = farben[k] ** 2.2 * (ton * (1 - .62 * fuge) * (.92 + .16 * korn))[..., None]
    fertig('eu_zsolnay', aus, .75 - .45 * fy - .3 * fuge, np.zeros_like(u), None, korn * .3 + .35, .012, 6., farbe=f.astype(np.float32), rau=np.full_like(u, .42))


def gitter(aus, korn):
    """Vergoldetes Rankengitter vor dem Fenster des Prager Südturms: dichte Spiralen und Blätter vor dunklem Grund"""
    u, v = gitterpunkte()
    h = np.zeros_like(u)
    n = 6
    for ox, oy, dr in ((0, 0, 1), (.5, .5, -1)):
        x, y = (u * n + ox) % 1 - .5, (v * n + oy) % 1 - .5
        sp = np.where(np.floor(u * n + ox) % 2 > 0, 1., -1.) * dr
        w, d = np.arctan2(y, x * sp), hyp(x, y)
        spirale = np.abs(((w / (2 * np.pi) + d * 3.1) % 1) - .5) / 3.1
        h = np.maximum(h, np.where(d < .47, stab(spirale, .060, 1.), 0))
        h = np.maximum(h, stab(d, .11, 1.))
        blatt = hyp(d - .40, (np.abs((w * 5 / (2 * np.pi)) % 1 - .5)) * .5)
        h = np.maximum(h, stab(blatt, .085, .9))
    for q in (u * 3, v * 3):
        h = np.maximum(h, stab(np.abs((q + .5) % 1 - .5) / 3, .010, .8))
    s = glatt(h, .05, .25)
    fertig('eu_gitter', aus, h, s, np.array((.012, .011, .010), np.float32), korn * .3 + .35, .010, 3.7, farbe=(.78, .52, .12), rau=np.where(s > .5, .38, .9))


def prag(aus, korn):
    """Bogen für den Veitsdom: links unten die Rose der Westfront, rechts unten das Zifferblatt, oben das Mosaik der Goldenen Pforte (nur Farbflecken: Goldgrund, Strahlenkranz, Reihen kleiner Gestalten)"""
    u, v = gitterpunkte()
    r_ = np.random.default_rng(5)
    H, st, f = np.zeros_like(u), np.ones_like(u), np.zeros(u.shape + (3,), np.float32) + np.array((.40, .33, .24), np.float32)
    # Rose
    x, y = (u - .25) * 4, (v - .25) * 4
    d, w = hyp(x, y), np.arctan2(y, x)
    k12 = np.abs(((w * 12 / (2 * np.pi) + .5) % 1) - .5) * 2 * np.pi / 12 * d    # Abstand zur nächsten von zwölf Speichen
    k6 = ((w * 12 / (2 * np.pi)) % 1 - .5) * 2 * np.pi / 12                        # Winkel zur Mitte des Felds
    h = np.maximum.reduce([stab(np.abs(d - .955), .045, 1.), stab(np.abs(d - .30), .035, .9), stab(np.abs(d - .13), .022, .8), np.where((d > .30) & (d < .62), stab(k12, .024, .85), 0)])
    kx, ky = d * np.cos(k6), d * np.sin(k6)
    kreis = hyp(kx - .765, ky)
    h = np.maximum(h, stab(np.abs(kreis - .150), .024, .9))
    for g in range(3):                                                             # Dreipass im äußeren Kreis
        a = 2 * np.pi * g / 3
        h = np.maximum(h, np.where(kreis < .15, stab(np.abs(hyp(kx - .765 - .062 * np.cos(a), ky - .062 * np.sin(a)) - .066), .012, .55), 0))
    bogen = np.abs(hyp(kx - .52, np.abs(ky) + .02) - .125)                         # Spitzen der Strahlen
    h = np.maximum(h, np.where((d > .46) & (d < .68), stab(bogen, .018, .8), 0))
    kl6 = np.abs(((w * 6 / (2 * np.pi) + .5) % 1) - .5) * 2 * np.pi / 6 * d
    h = np.maximum(h, np.where((d > .13) & (d < .30), stab(kl6, .018, .7), 0))
    rs = glatt(h, .04, .22)
    m = (u < .5) & (v < .5)
    H = np.where(m, np.where(d > 1, .5, h), H)
    st = np.where(m, np.where(d > 1, 1., rs), st)
    # Zifferblatt: grauer Grund, goldener Ring, zwölf Stundenzeichen, Zeiger
    x, y = (u - .75) * 4, (v - .25) * 4
    d, w = hyp(x, y), np.arctan2(x, y)
    fe = (w * 12 / (2 * np.pi) + .5) % 1 - .5
    q = fe * 2 * np.pi / 12 * d
    ziffer = (np.abs(d - .74) < .13) & ((np.abs(q) < .020) | (np.abs(np.abs(q) - .062) < .018))
    def zeiger(a, l, b):
        lx, ly = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
        return (np.abs(lx) < b * (1 - .6 * np.clip(ly / l, 0, 1))) & (ly > -.16) & (ly < l)
    gold = ziffer | (np.abs(d - .93) < .035) | (np.abs(d - .56) < .015) | zeiger(np.radians(305), .52, .055) | zeiger(np.radians(130), .80, .045) | (d < .09)
    gf = glatt(weich(gold.astype(np.float32), 2), .3, .7)
    m = (u >= .5) & (v < .5)
    f = np.where(m[..., None], gf[..., None] * np.array((.80, .56, .16), np.float32) + (1 - gf[..., None]) * np.array((.115, .115, .110), np.float32), f)
    H = np.where(m, .3 + gf * .4, H)
    # Mosaik
    x, y = u * 11.4, (v - .5) * 2 * 8.1                                            # Meter
    kl = (np.floor(x / .035) * 12.9898 + np.floor(y / .035) * 78.233)
    fl = np.sin(kl) * 43758.5
    fl -= np.floor(fl)
    fleck = weich(r_.standard_normal(u.shape).astype(np.float32), 40)
    fleck = np.clip(.5 + fleck / (4 * fleck.std()), 0, 1)
    b = np.array((.40, .275, .105), np.float32) * (.70 + .6 * fleck[..., None])
    farben = np.array([(.24, .09, .07), (.10, .14, .22), (.42, .36, .27), (.13, .17, .11), (.27, .17, .09), (.46, .40, .32), (.30, .20, .16)], np.float32)
    def malen(mk, c):
        nonlocal b
        b = b * (1 - mk[..., None]) + np.asarray(c, np.float32) * mk[..., None]
    for z0, h_, n, x0, x1 in ((4.75, .75, 17, .1, 3.65), (4.75, .75, 17, 7.75, 11.3), (4.15, .85, 15, .2, 3.6), (4.15, .85, 15, 7.8, 11.2), (2.95, .80, 9, 3.95, 7.45), (2.55, .9, 8, 4.0, 7.4), (2.45, .8, 16, .1, 3.6), (2.45, .8, 16, 7.8, 11.3), (1.75, .9, 13, .2, 3.6), (1.65, .95, 14, 7.8, 11.2), (.75, .8, 9, .3, 3.5), (.70, .9, 15, 7.8, 11.2)):
        for i in range(n):                                                         # dicht gedrängte Gestalten: Gewand und Kopf, halb verdeckt
            cx, cy, g = x0 + (x1 - x0) * (i + .5) / n + r_.normal(0, .05), z0 + h_ / 2 + r_.normal(0, .07), r_.uniform(.8, 1.2)
            neig = r_.normal(0, .18)
            malen((1 - glatt(hyp((x - cx - neig * (y - cy)) / (.115 * g), (y - cy + .08) / (h_ * .46)), .80, 1.08)) * .86, farben[r_.integers(7)] * r_.uniform(.8, 1.25))
            malen((1 - glatt(hyp(x - cx - neig * .3, y - cy - h_ * .38), .050, .075)) * .9, (.33, .22, .14))
            malen(np.where(np.abs(hyp(x - cx - neig * .3, y - cy - h_ * .38) - .095) < .016, .6, 0.), (.55, .40, .14))
    d = hyp((x - 5.7) / .95, (y - 5.6) / 1.45)                                      # Mandorla mit Strahlen
    w = np.arctan2(y - 5.6, x - 5.7)
    malen(np.where(d < 1.30, .75, 0.) * (1 - glatt(d, 1.05, 1.30)) * (.55 + .45 * np.sin(w * 22)), (.30, .10, .06))
    malen((1 - glatt(d, .80, .90)) * .9, (.11, .15, .25))
    malen((1 - glatt(np.abs(d - .84), .03, .07)), (.52, .38, .14))
    malen(1 - glatt(hyp((x - 5.7) / .34, (y - 5.35) / .86), .80, 1.08), (.27, .09, .07))
    malen((1 - glatt(hyp((x - 5.62) / .16, (y - 5.2) / .70), .7, 1.1)) * .8, (.16, .18, .26))
    malen(1 - glatt(hyp(x - 5.7, y - 6.28), .12, .16), (.36, .24, .15))
    malen(np.where(np.abs(hyp(x - 5.7, y - 6.28) - .22) < .03, .8, 0.), (.55, .40, .14))
    malen((1 - glatt(np.abs(y - .30), .30, .55)) * np.where((x > 7.8), 1., 0.) * .7, (.22, .08, .05))    # Höllenfeuer rechts, Gräber links
    malen((1 - glatt(np.abs(y - .30), .30, .50)) * np.where((x < 3.6), 1., 0.) * .5, (.30, .29, .25))
    for xx in (3.78, 7.62):
        malen(1 - glatt(np.abs(x - xx), .06, .09), (.16, .12, .09))
    b = b * (.78 + .44 * fl[..., None])
    m = v >= .5
    f = np.where(m[..., None], b, f)
    H = np.where(m, .4 + (fl - .5) * .12, H)
    fertig('eu_prag', aus, H, st, np.array((.030, .032, .036), np.float32), korn * .4 + .30, .012, 4.5, farbe=f)


def semper(aus, korn):
    """Nische über dem Eingang der Semperoper (halbrund, u = 0..1 einmal herum): v 0,45..1 die ausgemalte Halbkuppel, darunter Gesims, Fries mit Goldgrund und Marmorfelder. Nur Farbflecken nach der Anordnung des Originals, ohne Buchstaben"""
    u, v = gitterpunkte()
    r_ = np.random.default_rng(11)
    t, e = u * np.pi, np.clip((v - .45) / .55, 0, 1) * np.pi / 2
    X, Y, Z = -np.cos(t) * np.cos(e), np.sin(e), np.sin(t) * np.cos(e)
    b = np.zeros(u.shape + (3,), np.float32) + np.array((.055, .20, .19), np.float32)    # blaugrüner Grund
    H = np.full_like(u, .4)
    def malen(mk, c):
        nonlocal b
        b = b * (1 - mk[..., None]) + np.asarray(c, np.float32) * mk[..., None]
    def bogen(a0, e0):
        a, h = np.radians(a0), np.radians(e0)
        return np.arccos(np.clip(X * -np.cos(a) * np.cos(h) + Y * np.sin(h) + Z * np.sin(a) * np.cos(h), -1, 1))
    gold, creme, weiss, rot, haut = (.55, .33, .075), (.62, .50, .32), (.66, .60, .48), (.20, .030, .026), (.52, .29, .17)
    grad = np.degrees(t)
    # Zwickel mit Goldgrund oben zwischen den Rippen, unten rote Dreiecke
    zw = np.abs((grad / 60 + .5) % 1 - .5) * 60                                         # Abstand zur nächsten Achse 0, 60, 120, 180
    ed = np.degrees(e)
    malen(np.where((ed > 47) & (ed < 62) & (zw < (ed - 40) * .75), 1., 0.), gold)
    malen(np.where((ed < 17) & (np.abs((grad / 60) % 1 - .5) * 60 < (17 - ed) * 1.1), 1., 0.), (.30, .085, .035))
    # Sternenhimmel im Scheitel mit goldener Kante
    malen(glatt(ed, 61.5, 62.5), (.040, .21, .19))
    malen(1 - glatt(np.abs(ed - 62), .8, 1.5), creme)
    for i in range(90):
        malen(1 - glatt(bogen(r_.uniform(0, 180), r_.uniform(65, 88)), .008, .014), gold)
    # Rippen: helle Bänder schräg zwischen den Rundbildern
    for a0 in (30, 90, 150):
        for s in (-1, 1):
            q = np.abs((grad - a0) * np.cos(e) - s * (ed - 30) * .62)
            malen(np.where((ed < 61) & (bogen(a0, 28) > .40), 1 - glatt(q, 1.1, 1.8), 0.), creme)
    # kleine Gestalten auf dem blaugrünen Grund
    for a0, e0 in ((62, 52), (118, 52), (60, 16), (120, 16), (8, 50), (172, 50)):
        for dx, dy, r in ((0, 0, .075), (3.5, 5, .042), (-4, -3, .05), (3, -6, .05)):
            malen(1 - glatt(bogen(a0 + dx, e0 + dy), r * .7, r), np.array(haut) * r_.uniform(.7, 1.15))
        malen(1 - glatt(bogen(a0 + 1, e0 + 9), .025, .035), (.10, .05, .025))
    # Masken über den Rundbildern
    for a0 in (30, 90, 150):
        malen(1 - glatt(bogen(a0, 57), .065, .080), (.055, .035, .022))
        malen(1 - glatt(np.abs(bogen(a0, 57) - .105), .012, .022), (.12, .15, .06))
    # Rundbilder: Fruchtkranz, heller Ring, roter Grund, Figurengruppe
    for a0 in (30, 90, 150):
        d = bogen(a0, 28)
        w = np.arctan2(ed - 28, (grad - a0) * np.cos(e))
        malen((1 - glatt(np.abs(d - .445), .035, .05)) * (.55 + .45 * np.sin(w * 17 + np.sin(w * 5) * 2)), (.13, .17, .07))
        malen((1 - glatt(np.abs(d - .445), .03, .045)) * glatt(np.sin(w * 11), .75, .9), (.62, .52, .40))
        malen(1 - glatt(d, .385, .395), weiss)
        malen(1 - glatt(np.abs(d - .372), .006, .010), gold)
        malen(1 - glatt(d, .350, .358), rot)
        dx, dy = np.radians(grad - a0) * np.cos(e), np.radians(ed - 28)
        for x0, y0, bx, by, c in ((0, -.02, .062, .20, haut), (0, .20, .034, .036, haut), (-.15, -.06, .058, .15, (.46, .27, .17)), (-.13, .12, .030, .032, haut), (.15, -.05, .060, .16, (.44, .25, .15)), (.14, .14, .030, .032, haut),
                                  (.02, -.16, .12, .07, (.42, .46, .50)), (-.15, -.20, .09, .06, (.60, .55, .46)), (.16, -.21, .10, .055, (.33, .13, .05)), (.06, .08, .11, .020, haut), (-.07, .06, .09, .022, haut)):
            malen((1 - glatt(hyp((dx - x0) / bx, (dy - y0) / by), .78, 1.05)) * np.where(d < .35, .92, 0), np.array(c) * r_.uniform(.85, 1.1))
        H = np.maximum(H, .4 + .35 * (1 - glatt(np.abs(d - .372), .015, .03)))
    # untere Hälfte: von oben nach unten in Metern
    h = (.45 - v) / .45 * 8.4
    unten = v < .45
    g = np.zeros_like(b) + np.array((.40, .33, .25), np.float32)
    def band(h0, h1, c, m=None):
        k = np.where((h >= h0) & (h < h1), 1., 0.) * (1 if m is None else m)
        g[...] = g * (1 - k[..., None]) + np.asarray(c, np.float32) * k[..., None]
    band(0, .95, (.44, .37, .29))
    for y0 in (.12, .30, .52, .70, .88):
        band(y0, y0 + .05, (.20, .16, .12))
    band(.95, 1.75, (.45, .28, .085))
    band(1.75, 1.95, weiss)
    band(1.95, 2.20, (.045, .12, .085))
    band(2.20, 8.4, (.50, .42, .32))
    m = u * 7.8                                                                          # Bogenmeter
    fe = (m / 1.95 + .5) % 1 - .5
    for q0, q1, c in ((.47, .51, (.045, .12, .085)), (.38, .42, (.045, .12, .085))):
        band(2.35, 5.4, c, np.where((np.abs(fe) > q0) & (np.abs(fe) < q1), 1., 0.))
    band(2.45, 5.3, (.36, .085, .075), 1 - glatt(hyp(fe * 1.95 / .58, (h - 3.75) / 1.15), .93, 1.0))
    band(5.4, 5.6, (.045, .12, .085))
    band(5.6, 8.4, (.34, .28, .21))
    tm = np.abs(m - 3.9)                                                                 # Tür in der Mitte: weißer Rahmen, Rundgiebel, ovales Schild ohne Zeichen
    band(2.7, 8.4, weiss, np.where((tm < 1.15) & (h > 3.0), 1., 0.))
    band(2.0, 3.1, weiss, np.where(hyp(tm / 1.25, (h - 3.0) / .75) < 1, 1., 0.))
    band(3.3, 8.4, (.035, .028, .022), np.where(tm < .85, 1., 0.))
    band(1.2, 2.9, (.50, .36, .12), np.where(hyp(tm / .52, (h - 2.05) / .72) < 1, 1., 0.))
    band(1.2, 2.9, (.60, .54, .42), np.where(hyp(tm / .36, (h - 2.05) / .54) < 1, 1., 0.))
    fr = np.where(unten & (h > .98) & (h < 1.72), 1., 0.)                                # Fries: graue Figürchen und Ranken
    for i in range(46):
        x0 = r_.uniform(0, 7.8)
        k = (1 - glatt(hyp((m - x0) / r_.uniform(.10, .22), (h - r_.uniform(1.2, 1.55)) / r_.uniform(.12, .28)), .75, 1.05)) * fr * .9
        g[...] = g * (1 - k[..., None]) + np.array((.40, .38, .31), np.float32) * r_.uniform(.7, 1.1) * k[..., None]
    b = np.where(unten[..., None], g, b)
    H = np.where(unten, .45, H)
    fertig('eu_semper', aus, H, np.ones_like(u), None, korn * .3 + .35, .010, 7.8, farbe=b, rau=np.full_like(u, .8))


def perp(aus, korn):
    """Turmwand der englischen Spätgotik, Breite 10,4 m. v 0..0,8: ein Geschoss (8,3 m) mit Schildfries oben; u 0..0,75 das Feld aus sechs schmalen Bahnen (2 bis 5 mit dunklem Schlitzfenster), u 0,75..1 zwei Blendbahnen für die Ecken.
    v 0,8..1: Bogenfries mit dunklen Vierpässen (1,3 m je Bogen), endlos waagrecht"""
    u, v = gitterpunkte()
    X, Y, P = u * 10.4, v * 10.4, 1.3
    H = np.zeros_like(u) + .34
    leg = lambda *a: [np.maximum(H, q, out=H) for q in a]
    k = np.floor(X / P)
    x = X - (k + .5) * P                                                        # quer in der Bahn, -0,65..0,65
    unten = Y < 8.32
    # Geschoss: Bahnen zwischen Rundstäben, jeder dritte stärker
    feld = unten & (Y < 6.72) & (Y > .22)
    rk = np.abs(x) - P / 2
    stark = np.where(x > 0, (k + 1) % 3 == 0, k % 3 == 0) & (X < 7.8) | (np.abs(X - 7.8) < .3) | (X > 10.1) | (X < .3)
    H = np.where(feld, .16, H)
    leg(np.where(feld, stab(rk, np.where(stark, .24, .13), np.where(stark, 1., .72)), 0))
    yk = Y - 5.55                                                               # Kopf der Bahn: genaster Spitzbogen unter geradem Sturz
    s = spitzbogen(x, yk, 0., .50)
    leg(np.where(feld & (yk > -.1), np.where(s > 0, .52, 0), 0), np.where(feld & (yk > -.1), stab(s, .085, .74), 0))
    nase = np.minimum(np.minimum(hyp(x, yk - .52) - .17, hyp(np.abs(x) - .20, yk - .18) - .19), np.where(yk < .1, np.abs(x) - .40, 9))
    leg(np.where(feld & (yk > -.1) & (s < 0), glatt(nase, 0, .05) * .46, 0))
    schlitz = feld & (k >= 1) & (k <= 4) & (X < 7.8)
    mitte = feld & ~schlitz
    leg(np.where(mitte & (yk < .05), stab(np.abs(x), .055, .42), 0))            # Mittelstab der Blendbahnen
    for y0 in (1.95, 3.75):                                                     # kleine Spitzbögen in den Blendbahnen
        q = spitzbogen(np.abs(x) - .30, Y - y0, 0., .26)
        leg(np.where(mitte & (np.abs(Y - y0 - .1) < .45), stab(q, .05, .40), 0), np.where(mitte, stab(Y - y0 - .56, .07, .55), 0))
    d = np.minimum(.22 - np.abs(x), np.minimum(Y - .75, -spitzbogen(x, Y - 5.35, 0., .235)))
    d = np.where(Y < 5.35, np.minimum(.22 - np.abs(x), Y - .75), -spitzbogen(x, Y - 5.35, 0., .22))
    glas = schlitz & (d > 0)
    leg(np.where(schlitz, stab(d, .10, .55), 0))
    H = np.where(schlitz & (d > .05), 0., H)
    # Schildfries über dem Geschoss
    fr = unten & (Y >= 6.72)
    y = Y - 7.44
    H = np.where(fr, .22, H)
    leg(np.where(fr, stab(Y - 6.78, .10, 1.), 0), np.where(fr, stab(Y - 8.18, .13, 1.), 0), np.where(fr, stab(rk, .10, .7), 0))
    q = pass_(x, y, 0, 0, .50, 4, np.pi / 4)
    leg(np.where(fr & (np.abs(y) < .55), stab(q, .07, .75), 0))
    leg(np.where(fr & (np.maximum(np.abs(x) - .20, np.abs(y) - .26 + np.abs(x) * .4 * (y < 0)) < 0), .66, 0))
    # Bogenfries
    ob = ~unten
    y = Y - 8.32
    H = np.where(ob, .30, H)
    leg(np.where(ob, stab(y - .12, .12, .9), 0), np.where(ob, stab(y - 1.95, .13, 1.), 0), np.where(ob, stab(rk, .15, .85), 0))
    q = spitzbogen(x, y - 1.05, 0., .46)
    leg(np.where(ob, stab(q, .09, .8), 0))
    loch = ob & (q < -.08) & (y > .35) & (pass_(x, y, 0, 1.12, .40, 4, 0) < 0)
    H = np.where(loch, 0., np.where(ob & (q < -.05), np.maximum(H, .30), H))
    fuge = np.minimum(np.abs((Y / .42 + .5) % 1 - .5) * .42, 9)                 # Lagerfugen
    H = H - .035 * (1 - glatt(fuge, .008, .022)) * (H > .1)
    st = 1. - weich((glas & (d > .05)).astype(np.float32), 1) - weich(loch.astype(np.float32), 1)
    g = np.zeros(u.shape + (3,), np.float32) + np.array((.030, .031, .034), np.float32)
    fertig('eu_perp', aus, H, np.clip(st, 0, 1), g, korn, .030, 10.4)


def uhr(aus, korn):
    """Zifferblatt des Elizabeth Tower samt Goldrahmen (8,9 m im Quadrat): Opalglas mit blauem Eisenwerk, römische Ziffern, Minutenring, Zeiger auf 10.09 Uhr"""
    u, v = gitterpunkte()
    x, y = (u - .5) * 2, (v - .5) * 2
    d, w = hyp(x, y), np.arctan2(x, y)
    blau, gold, opal, grund = [np.array(c, np.float32) for c in ((.012, .026, .085), (.64, .42, .095), (.70, .75, .76), (.075, .054, .020))]
    f = np.zeros(u.shape + (3,), np.float32) + grund
    H = np.full_like(u, .35)
    px = 2. / N
    def malen(a, c, h=None):                                                    # a: Abstand in Halbbreiten, innen negativ
        nonlocal f, H
        m = np.clip(.5 - a / (1.6 * px), 0, 1)
        f = f * (1 - m[..., None]) + c * m[..., None]
        if h is not None:
            H = H * (1 - m) + h * m
    R = .765
    malen(d - R - .045, gold, .75)
    malen(d - R - .012, blau, .5)
    malen(d - R, opal * (.93 + .10 * korn[..., None]), .25)
    # Rosette der Mitte: goldene Bleilinien
    for r, n, dr in ((.10, 12, 0.), (.17, 12, .5), (.25, 24, 0.), (.33, 24, .5)):
        fe = ((w * n / (2 * np.pi) + dr + .5) % 1 - .5) * 2 * np.pi / n
        malen(np.where(d < .40, np.abs(hyp(d * np.cos(fe) - r, d * np.sin(fe)) - np.pi * r / n * 1.15) - .0022, 9), gold * .85, .3)
    malen(np.abs(d - .415) - .010, blau, .5)
    malen(np.abs(d - .385) - .0035, gold, .4)
    malen(np.abs(d - .640) - .008, blau, .5)
    malen(np.abs(d - .742) - .008, blau, .5)
    malen(np.abs(d - .690) - .0035, blau, .45)
    m60 = np.abs(((w * 60 / (2 * np.pi) + .5) % 1) - .5) * 2 * np.pi / 60 * d
    m12 = np.abs(((w * 12 / (2 * np.pi) + .5) % 1) - .5) * 2 * np.pi / 12 * d
    h12 = np.abs(((w * 12 / (2 * np.pi)) % 1) - .5) * 2 * np.pi / 12 * d
    malen(np.where((d > .640) & (d < .742), m60 - .0045, 9), blau, .5)
    malen(np.where((d > .640) & (d < .765), m12 - .012, 9), blau, .5)
    malen(np.where((d > .415) & (d < .640), h12 - .0045, 9), blau, .45)
    # Ziffern: Fuß innen
    glyph = {'I': (.20, [(0, 0, 0, 1)]), 'V': (.55, [(-.24, 1, 0, 0), (0, 0, .24, 1)]), 'X': (.60, [(-.25, 0, .25, 1), (-.25, 1, .25, 0)])}
    for i, z in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        g = 2 * np.pi * i / 12
        t, r = (x * np.cos(g) - y * np.sin(g)) / .155, (x * np.sin(g) + y * np.cos(g) - .455) / .155
        nah = (np.abs(t) < 1.2) & (r > -.3) & (r < 1.3)
        b = sum(glyph[c][0] for c in z)
        o = -b / 2
        for c in z:
            br, l = glyph[c]
            for x0, y0, x1, y1 in l:
                ax, ay, bx, by = o + br / 2 + x0, y0, o + br / 2 + x1, y1
                q = np.clip(((t - ax) * (bx - ax) + (r - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
                malen(np.where(nah, (hyp(t - ax - q * (bx - ax), r - ay - q * (by - ay)) - (.055 if x0 == x1 else .045)) * .155, 9), blau, .5)
            o += br
        malen(np.where(nah, np.maximum(np.abs(np.abs(r - .5) - .5) - .035, np.abs(t) - b / 2) * .155, 9), blau, .5)
    # Zeiger
    for g, l, br, hint in ((np.radians(10.15 * 30), .43, .040, .10), (np.radians(9 * 6), .70, .022, .16)):
        t, r = x * np.cos(g) - y * np.sin(g), x * np.sin(g) + y * np.cos(g)
        malen(np.maximum(np.abs(t) - br * np.where(r > 0, 1.15 - .75 * r / l, .9), np.maximum(r - l, -r - hint)), blau, .8)
        if l < .5:
            malen(hyp(t / 1., (r - .34) / 1.25) - .058, blau, .8)
    malen(d - .055, blau, .85)
    malen(d - .018, gold, .9)
    # Zwickel: Kreise mit Vierpass, Ranken; Rahmen
    ax, ay = np.abs(x), np.abs(y)
    aussen = d > R + .05
    ranke = np.abs(np.abs(pass_((ax * 9) % 1, (ay * 9) % 1, .5, .5, .42, 4, np.pi / 4)) - .06) / 9 - .0035   # feines Rankenwerk im Grund
    malen(np.where(aussen & (np.maximum(ax, ay) < .88), ranke, 9), gold * .55, .55)
    for cx, cy, r in ((.715, .715, .165), (.505, .815, .062), (.815, .505, .062), (.36, .842, .036), (.842, .36, .036), (.26, .862, .020), (.862, .26, .020)):
        malen(np.where(aussen, hyp(ax - cx, ay - cy) - r, 9), grund * .8, .4)
        q = hyp(ax - cx, ay - cy)
        malen(np.where(aussen, np.abs(q - r) - .008, 9), gold, .7)
        malen(np.where(aussen & (q < r), np.abs(pass_(ax, ay, cx, cy, r * .85, 4, np.pi / 4)) - .005, 9), gold, .65)
        malen(np.where(aussen, q - r * .34, 9), gold * .9, .75)
    q = np.maximum(ax, ay)
    malen(np.abs(q - .895) - .009, gold, .75)
    malen(np.where(q > .905, np.abs(q - .945) - .028, 9), gold * .16, .4)
    lauf = np.where(ax > ay, y, x)
    malen(np.where(q > .905, hyp((lauf * 22 + .5) % 1 - .5, (q - .945) * 22) / 22 - .016, 9), gold, .8)
    malen(.978 - q, gold, .85)
    fertig('eu_uhr', aus, H, np.ones_like(u), None, korn * .16 + .42, .012, 8.9, farbe=f, rau=np.where(d < R, .35, .5))


if __name__ == '__main__':
    aus, kf = sys.argv[1:3]
    korn = np.frombuffer(open(kf, 'rb').read(), np.uint8).reshape(N, N)[::-1].astype(np.float32) / 255
    korn = korn - weich(korn, 90)
    korn = np.clip(.5 + korn / (4 * korn.std()), 0, 1)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else ('fenster', 'blende', 'schar', 'quader', 'barock')):
        globals()[n](aus, korn)
