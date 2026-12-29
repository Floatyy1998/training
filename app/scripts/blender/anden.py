# Bausatz Anden. Ein Backlauf (ein Bildsatz, eine GLB), daraus fünf Spielarten (je eine JSON):
#   anden        Stadt im Hochland (Cusco, Quito, Altstadt von Bogotá): gekalkte Lehmmauern auf Inkastein, blaue Türen und geschnitzte
#                Holzbalkone unter eigenem Ziegeldach, kleine tiefe Fenster, flach geneigte Ziegeldächer mit Tonstieren
#   anden_dorf   Dorf in der Höhe: nackte Lehmziegel auf Feldsteinfuß, Brettertüren, kleine Luken, Wellblech mit Steinen beschwert; Hütten aus Feldstein unter Ichugras
#   anden_tal    Dorf im Tal (Pisac, Ollantaytambo, Chinchero): Lehmziegel, Lehmputz und Kalk, unten oft Feldstein oder Inkastein, alte Tonziegel, Blech oder Stroh, Tonstiere auf dem First
#   anden_inka   dieselbe Stadt, aber jedes Haus auf einem ganzen Erdgeschoss aus Inkastein: nur für die Gassen Hatun Rumiyoc und Loreto in Cusco
#   anden_mauer  Terrassen- und Inkamauern für schmale Grundrisse: nur Stein mit einzelnen trapezförmigen Nischen, oben offen
# Welche Spielart wo: anden ist die Vorgabe der Region. anden_dorf außerhalb der Städte (Zufahrt nach Machu Picchu, Dörfer) und für Häuser
# bis etwa 6 m am Stadtrand. anden_mauer für schmale Grundrisse (kleinste Seite unter etwa 2.5 m) und alles, was die Karte als Mauer führt.
# Aufruf: blender -b --factory-startup -P anden.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen), RAMPE_NUR=name,name: nur diese Teile. RAMPE_CPU=1: auf dem Prozessor backen.
# Die Hilfen (Laub, Ziegeldächer, eigene Kachelnamen, Spielarten) kommen aus lateinamerika.py im selben Ordner
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, von_srgb, nach_srgb
from lateinamerika import ablage, blass, einmal, stufe, Flaeche, fels, DRECK, ECKEN, INTER, PROBE, SCHRIFT, T, abschluss, busch, geranie, geranienstoff, gesims, kachel, kette, klumpen, laub, nagelholz, namen, pultdach, raum, rechteck, rohr, schilder, schraege, schriftbogen, sparren, stab3, stange, warenstoffe, regal, brote, laib

R = math.radians
a = argumente()
ERDE = (.21, .15, .10)     # auf 3400 m ist der Schmutz heller Lehmstaub, kein Ruß
LEHM = (.250, .182, .130)  # Farbe der Lehmziegel (linear)
ICHU = (.235, .185, .122)  # Ichugras auf dem Dach: graubraun verwittert
STEIN = (1.08, 1., .915)   # Andesit: Grau mit einem Hauch Braun. Gemessen an drei Aufnahmen aus der Hatun Rumiyoc: Farbton 27 bis 48, Sättigung 3 bis 13 %. Die frühere Messung an der Calle Cabracancha (Sättigung 25 bis 39 %) war kräftiger als alle drei
BRUCH = (1.48, 1., .75)    # Feldstein in Lehm, gemessen in Chinchero (Farbton 25, Sättigung 36 %)


# ---------- Gerechnete Kacheln ----------
def lehmziegel(K, ordner, breite=2.4, n=1024):
    """Kachel mit Lehmziegeln im Verband (Läufer 40 x 20 cm samt Fuge) wie an den Mauern von Raqchi und Chinchero: waagerechte Lagen, breite ausgewaschene
    Fugen im selben Lehm, runde abgestoßene Kanten, Stroh. In der Sammlung gibt es keinen solchen Scan: der Lehm ist ein Foto (clay_block_wall), der Verband gerechnet"""
    F = Flaeche(n, n, breite / n, 7); rz, rausch, weich = F.rz, F.rausch, F.weich
    nx, ny = round(breite / .40), round(breite / .20 / 2) * 2
    # Lagen: fast gleich hoch und waagerecht, jede eine Spur anders
    hoch = rz.uniform(.92, 1.08, ny); kante = np.concatenate([[0], np.cumsum(hoch) / hoch.sum() * ny])
    Y = F.Y / breite * ny + .030 * rausch(.3, 1.6) + .016 * rausch(3, 9)
    j = np.clip(np.searchsorted(kante, Y % ny, side='right') - 1, 0, ny - 1); v = (Y % ny - kante[j]) / (kante[j + 1] - kante[j])
    X = F.X / breite * nx + .016 * rausch(1, 6) + .5 * (j % 2) + (rz.random(ny) * .16 - .08)[j]
    i0 = np.floor(X); u = X - i0; i = i0.astype(int) % nx
    # Länge der Ziegel schwankt: die Stoßfuge rückt je Ziegel ein Stück
    ruck = (rz.random((ny, nx)) * .16 - .08).astype(np.float32)
    links, rechts = ruck[j, i], 1 + ruck[j, (i + 1) % nx]
    vorher, nachher = u < links, u >= rechts
    du = np.where(vorher, links - u, np.where(nachher, u - rechts, np.minimum(u - links, rechts - u)))
    i = np.where(vorher, i - 1, np.where(nachher, i + 1, i)) % nx
    zahl = lambda a_=0., b_=1.: rz.uniform(a_, b_, (ny, nx)).astype(np.float32)[j, i]                 # eine Zufallszahl je Ziegel
    du, dv = du * breite / nx, np.minimum(v, 1 - v) * breite / ny
    fein = rausch(18, 130)
    # Abstand zum Rand des Ziegels, Ecken mit 4,5 cm gerundet, die Kante ausgebrochen
    r_ = .045
    d = np.where((du < r_) & (dv < r_), r_ - np.hypot(np.maximum(r_ - du, 0), np.maximum(r_ - dv, 0)), np.minimum(du, dv)) + .0035 * rausch(5, 22) + .0016 * fein
    aus_ = stufe(rausch(1.2, 6) + .5 * rausch(6, 20), .9, 2.0) * zahl(.3, 1)                         # Stellen, an denen der Regen den Ziegel ausgewaschen hat
    m = stufe(d - .012 * aus_, .008, .034)                                                        # 1 im Ziegel, 0 in der etwa 3 cm breiten Fuge
    foto, tief = fels(K, 'clay_block_wall', n)
    glatt = stufe(rausch(.4, 1.6), .5, 1.6) * .65                                                 # hier ist die Fuge mit Lehm verschmiert und der Verband kaum zu sehen
    h = m * (.016 + zahl(-.004, .005)) * (1 - .6 * glatt) - aus_ * m * .007 + tief * .012 + fein * .0008 + .0016 * rausch(4, 18)
    h = weich(h, .0036) + .0009 * fein + .0007 * rausch(12, 60)
    schatten = np.clip(1 - np.maximum(weich(h, .022) - h, 0) * 42, .50, 1)
    warm = zahl(-.035, .035); ton = zahl(.86, 1.14)[:, :, None] * np.stack([1 + warm, np.ones((n, n)), 1 - 1.4 * warm], 2)
    farbe = foto ** .7 * (m[:, :, None] * ton + (1 - m[:, :, None]) * 1.02)
    halm = stufe(rausch(40, 190, .25, 1.6), 2.0, 2.9)[:, :, None]                                      # Strohhalme im Lehm
    farbe = farbe * (1 - .4 * halm) + np.array((1.7, 1.7, 1.55)) * .4 * halm
    stein = stufe(rausch(14, 60), 3.0, 3.4)[:, :, None]                                            # Kiesel im Lehm
    farbe = farbe * (1 - .5 * stein) + np.array((.75, .8, .85)) * .5 * stein
    farbe = farbe * (1 + .06 * rausch(.4, 3) + .05 * fein)[:, :, None] * schatten[:, :, None]
    farbe = farbe / farbe.reshape(-1, 3).mean(0) * np.array(LEHM)
    return ablage(ordner, farbe, h, breite / n, .90 + .03 * fein, schatten, 'https://polyhaven.com/a/clay_block_wall')


def strohbund(ordner, breite=2.0, n=1024):
    """Ichugras in Lagen: neun Reihen Büschel übereinander, jede Reihe endet unten in ungleich langen Halmen und wirft einen Schatten auf die nächste.
    Ganz gerechnet, ohne Aufnahme"""
    F = Flaeche(n, n, breite / n, 23); rz, rausch, weich = F.rz, F.rausch, F.weich
    lagen = 9; lage = breite / lagen
    farbe, h = np.zeros((n, n, 3), np.float32), np.full((n, n), -1., np.float32)
    grund = np.array([(.155, .130, .100), (.22, .185, .135), (.30, .235, .150), (.42, .33, .20), (.50, .41, .26)], np.float32)   # grau verwittertes bis frisches Ichu
    x1 = (np.arange(n) + .5) / n * breite; f1 = np.fft.rfftfreq(n, breite / n)
    def linie(lo, hi):   # Rauschen nur quer
        a_ = np.fft.irfft(np.fft.rfft(rz.standard_normal(n)) * ((f1 >= lo) & (f1 <= hi)) / np.maximum(f1, .3), n); return (a_ / a_.std()).astype(np.float32)
    for k in range(lagen):
        # Büschel: 7 bis 14 cm breit, in der Mitte dicker und länger als am Rand
        b = rz.uniform(.6, 1.4, round(breite / .105)); b = b / b.sum() * breite; k0 = np.concatenate([[0], np.cumsum(b)]); vers = rz.random() * breite
        q = np.clip(np.searchsorted(k0, (x1 + vers) % breite, side='right') - 1, 0, len(b) - 1); mitte = ((x1 + vers) % breite - k0[q]) / b[q] * 2 - 1
        bauch = np.sqrt(np.maximum(1 - (.93 * mitte) ** 2, 0)); lang = rz.uniform(-.042, .042, len(b))[q]
        kante = k * lage - .030 * bauch + lang + .026 * linie(.4, 3) + .016 * linie(8, 40) + .022 * np.maximum(linie(40, 230), -.8)   # Halme verschieden lang
        dy = (F.Y - kante[None, :] + breite * .5) % breite - breite * .5                                  # Höhe über dem Halmende
        # Halme: schmale Bahnen, leicht schräg und geschwungen, je Büschel eine andere Neigung
        neig = (rz.uniform(-.16, .16, len(b))[q] + .15 * mitte)[None, :]
        x_ = (F.X + neig * dy + .004 * rausch(1, 6)) / breite
        l1, l2, l3 = linie(60, 250), linie(20, 90), linie(150, 255)
        hol = lambda l: np.interp((x_ % 1) * n, np.arange(n + 1), np.append(l, l[0])).astype(np.float32)
        s1, s2, s3 = hol(l1), hol(l2), hol(l3)
        hh = .022 * np.exp(-np.maximum(dy, 0) / (lage * .55)) * (.45 + .55 * bauch)[None, :] + .0030 * s1 + .0055 * s2 + .0012 * s3   # zum Ende hin steht das Büschel ab
        w = (dy > 0) & (dy < lage * 1.9) & (hh > h)
        ton = np.clip((hol(l1 * .6 + l3 * .8 + rz.uniform(-.7, .7, len(b))[q]) + 2.2) / 4.4, 0, .999) * 4; i0 = ton.astype(int); fr = (ton - i0)[:, :, None]
        c = grund[i0] * (1 - fr) + grund[i0 + 1] * fr
        c = c * (.88 + .12 * stufe(dy, 0, .02) + .13 * np.clip(s1, -1.5, 1.5) + .08 * np.clip(s3, -1.5, 1.5))[:, :, None]
        c = c * (1 - .26 * stufe(dy, lage * .45, lage * 1.3))[:, :, None]                              # oben im Schatten der Reihe darüber
        farbe[w], h[w] = c[w], hh[w]
    h = np.maximum(h, -.01)
    schatten = np.clip(1 - np.maximum(weich(h, .014) - h, 0) * 34, .36, 1)
    moos = stufe(rausch(.5, 3) + .5 * rausch(3, 14), 1.0, 2.6)[:, :, None]                           # graue und dunkle Stellen, wo es nass bleibt
    farbe = farbe * (1 - .55 * moos) + farbe.mean(2, keepdims=True) * np.array((.92, .88, .74)) * .62 * .55 * moos
    farbe = farbe * (1 + .07 * rausch(.4, 2))[:, :, None] * schatten[:, :, None]
    farbe = farbe / farbe.reshape(-1, 3).mean(0) * np.array(ICHU)
    return ablage(ordner, farbe, h, breite / n, np.full((n, n), .93, np.float32), schatten, 'gerechnet für diesen Bausatz')


# ---------- Inkamauer und Feldstein ----------
def zellen(X, Y, px, P, breite, hoehe, form=None, y0=0.):
    """Zu welchem Stein gehört jeder Bildpunkt und wie weit ist es bis zur Fuge? P: Mitten (x, y); hoehe None: oben und unten geht es nicht weiter. Ohne form gewinnt die
    nächste Mitte (Höhen zählen mehr als Breiten: so werden Lagen daraus und keine Waben), jede Kante liegt genau an der des Nachbarn. form: halbe Breite und Höhe je
    Stein, dann entstehen rundliche Steine verschiedener Größe mit Lücken dazwischen. Gibt Nummer, Mitte und Abstand zum Rand zurück"""
    g = X.shape; voll = lambda w, t=np.float32: np.full(g, w, t); k2 = 2.1 ** 2
    d1, wer, mx, my, rand = voll(1e9), voll(0, np.int32), voll(0), voll(0), voll(1e9)
    def fenster(x, y, r):   # nur der Ausschnitt rund um den Stein wird gerechnet
        a_, b_ = max(0, int((x - r) / px)), min(g[1], int((x + r) / px) + 1); c_, d_ = max(0, int((y - y0 - r) / px)), min(g[0], int((y - y0 + r) / px) + 1)
        return (slice(c_, d_), slice(a_, b_)) if a_ < b_ and c_ < d_ else None
    alle = [(i, x + u * breite, y + v * (hoehe or 0)) for i, (x, y) in enumerate(P) for u in (-1, 0, 1) for v in ((-1, 0, 1) if hoehe else (0,))]
    if form is None:
        alle = [(i, x, y, s) for i, x, y in alle for s in [fenster(x, y, 1.1)] if s]
        for i, x, y, s in alle:
            q = (X[s] - x) ** 2 + k2 * (Y[s] - y) ** 2; w = q < d1[s]; d1[s] = np.where(w, q, d1[s]); wer[s] = np.where(w, i, wer[s]); mx[s] = np.where(w, x, mx[s]); my[s] = np.where(w, y, my[s])
        for i, x, y, s in alle:
            q = (X[s] - x) ** 2 + k2 * (Y[s] - y) ** 2; l = 2 * np.sqrt((x - mx[s]) ** 2 + k2 * k2 * (y - my[s]) ** 2); rand[s] = np.minimum(rand[s], np.where(l > 1e-3, (q - d1[s]) / np.maximum(l, 1e-3), 1e9))
        return wer, mx, my, rand
    d2, g1, g2 = voll(1e9), voll(1), voll(1)
    for i, x, y in alle:
        a_, b_ = form[i]; s = fenster(x, y, 2.2 * max(a_, b_))
        if s:
            dx, dy = np.abs(X[s] - x) / a_, np.abs(Y[s] - y) / b_; r = (dx ** 2.7 + dy ** 2.7) ** (1 / 2.7); st = np.hypot((dx / np.maximum(r, .05)) ** 1.7 / a_, (dy / np.maximum(r, .05)) ** 1.7 / b_)
            w = r < d1[s]; z = ~w & (r < d2[s])
            d2[s], g2[s] = np.where(w, d1[s], np.where(z, r, d2[s])), np.where(w, g1[s], np.where(z, st, g2[s]))
            d1[s], g1[s], wer[s], mx[s], my[s] = np.where(w, r, d1[s]), np.where(w, st, g1[s]), np.where(w, i, wer[s]), np.where(w, x, mx[s]), np.where(w, y, my[s])
    return wer, mx, my, np.minimum((d2 - d1) / (g1 + g2), (1.10 - d1) / g1)


def steinbild(F, c, t, wer, mx, my, rand, zahl, rausch, feld, nasen=()):
    """Farbe, Höhe und Schatten aus den Zellen. c, t: Aufnahme von echtem Fels, je Stein ein anderer Ausschnitt; zahl(a, b): Zufall je Stein"""
    X, Y, weich = F.X, F.Y, F.weich
    if feld:
        fuge = stufe(rand, .004, .013); kissen = 1 - np.exp(-np.maximum(rand - .003, 0) / .024)
        h = kissen * zahl(.026, .046) + (t * .018 + .0030 * rausch(4, 16)) * fuge + .0010 * rausch(20, 110)
        h = weich(np.where(fuge > .5, h, .010 + .0025 * rausch(6, 40) + .004 * rausch(1.5, 6)), .0018)       # der Lehm steht bis nahe an die Steinflächen
    else:   # Ecken runden: der Rand wird zur Ecke hin breiter
        rand = np.minimum(rand, .55 * rand + .45 * weich(np.minimum(rand, .12), .0155)); fuge = stufe(rand, .0005, .0065); kissen = 1 - np.exp(-np.maximum(rand, 0) / .042)
        h = kissen * .046 + t * .016 + .0010 * rausch(20, 95) + .0022 * rausch(1.6, 8)
        h = h + ((X - mx) * zahl(-.03, .03) + (Y - my) * zahl(-.03, .03)) * kissen + zahl(-.004, .004)
        for i, x_, y_ in nasen:   # Nasen vom Versetzen: paarweise nahe der Unterkante
            h = h + .026 * np.exp(-(((X - x_) / .030) ** 2 + ((Y - y_) / .024) ** 2) ** 1.5) * (wer == i)
        h = h - (1 - fuge) * .010
    schatten = np.clip(1 - np.maximum(weich(h, .018 if feld else .022) - h, 0) * (26 if feld else 30), .30, 1) * ((.70 + .30 * fuge) if feld else (.42 + .58 * fuge))
    warm = zahl(0, 1) - (.35 if feld else .4); bunt = .55 if feld else .45                           # vom grauen Andesit bis zum rotbraunen Sandstein, aber kein Grün und kein Lila
    ton = zahl(*((.55, 1.40) if feld else (.80, 1.22)))[:, :, None] * np.stack([1 + .30 * bunt * warm, 1 + zahl(-.02, .02), 1 - .42 * bunt * warm + zahl(-.03, .03)], 2)
    c = c * .35 + c.mean(2, keepdims=True) * .65                                                  # die gelben Flechten der Aufnahme wären je Stein dieselben
    farbe = c ** .75 * ton * (1 + .06 * rausch(.6, 2.5) + .05 * rausch(10, 65))[:, :, None] * (.86 + .14 * kissen)[:, :, None]
    if feld:
        farbe = farbe * fuge[:, :, None] + (1 - fuge[:, :, None]) * np.array((1.42, 1.02, .70)) * (1 + .10 * rausch(10, 65) + .10 * rausch(1, 6))[:, :, None]
    farbe = farbe * schatten[:, :, None]
    return farbe / farbe.reshape(-1, 3).mean(0) * .2, h.astype(np.float32), schatten


def mauerwerk(K, ordner, breite, feld=False, n=1024, saat=11):
    """Kachel: Vielecksteine ohne Mörtel wie in der Calle Hatun Rumiyoc (Lagen aus großen Blöcken, jede Kante genau an der des Nachbarn, die Flächen zum Rand hin
    gerundet, an manchen unten zwei Nasen vom Versetzen). feld: flach liegende Feldsteine verschiedener Größe in Lehm wie in Chinchero. Der Fels ist ein Foto (Rock050)"""
    F = Flaeche(n, n, breite / n, saat); rz, ra = F.rz, F.rausch; foto, tief = fels(K, 'Rock050', n)
    hoehen = rz.choice([.10, .13, .16, .20, .24], round(breite / .160)) if feld else np.array([.60, .46, .66, .40, .58, .50]); hoehen = hoehen / hoehen.sum() * breite
    P, form, y = [], [], 0.
    for h in hoehen:   # Lagen, jede gegen die darunter versetzt
        z = int(round(breite / (h * (1.75 if feld else 1.28)))); b = rz.uniform(*((.35, 1.9) if feld else (.42, 1.55)), z); b = b / b.sum() * breite; x = np.cumsum(b) - b / 2 + rz.random() * breite
        w = .16 if feld else .08
        for j in range(z):
            P.append((x[j] % breite, (y + h / 2 + rz.uniform(-w, w) * h) % breite)); form.append((b[j] / 2, h / 2 * rz.uniform(.85, 1.25)))
        y += h
    if feld:
        X, Y = F.X + .010 * ra(1, 5) + .004 * ra(5, 18), F.Y + .008 * ra(1, 5) + .003 * ra(5, 18)
    else:
        X, Y = F.X + .011 * ra(.6, 2.2) + .0025 * ra(2.5, 10), F.Y + .009 * ra(.6, 2.2) + .0025 * ra(2.5, 10)
    P = np.array(P, np.float32); m = len(P)
    wer, mx, my, rand = zellen(X, Y, F.px, P, breite, breite, form if feld else None)
    if feld:
        rand = rand + .003 * ra(4, 20)
    nasen = [] if feld else [(i, P[i, 0] + s_ * .10 + u * breite, P[i, 1] - .10 + v * breite) for i in rz.choice(m, max(2, m // 6), replace=False) for s_ in (-1, 1) for u in (-1, 0, 1) for v in (-1, 0, 1)]
    iy, ix = np.mgrid[0:n, 0:n]; sx, sy = rz.integers(0, n, (2, m)); ort = (iy + sy[wer]) % n, (ix + sx[wer]) % n
    farbe, h, ao = steinbild(F, foto[ort], tief[ort], wer, mx, my, rand, lambda a_, b_: rz.uniform(a_, b_, m).astype(np.float32)[wer], ra, feld, nasen)
    return ablage(ordner, farbe, h, breite / n, .86 - .10 * (ao - ao.mean()), ao, 'https://ambientcg.com/a/Rock050')


bandhoehe = lambda stueck, lagen_o, n1=448: round((UNTEN + sum(lagen_o)) * n1 / stueck) * stueck / n1
STUECKE, UNTEN = 6, .80   # so viele Sockelstücke je Art; so hoch ist das Stück, das am Hang unter dem Sockel weitergeht


def sockelband(K, ordner, stueck, lagen_u, lagen_o, feld=False, n1=448, saat=31):
    """Sechs verschiedene Sockelstücke nebeneinander in einem Bild, jedes `stueck` Meter breit; die unteren 80 cm sind die Fortsetzung am Hang, darüber der Sockel. An jeder
    Schnittkante ist das Bild auf gut 5 cm genau dasselbe (dieselben Fugen, Farben, Risse), erst weiter innen gehen die Stücke auseinander: so passt jedes Stück an jedes,
    und der gerade Schnitt durch die Steine ist nicht zu sehen. Unten und bei 80 cm liegt eine durchgehende Lagerfuge, damit auch die Reihen aufeinander passen"""
    px = stueck / n1; ny = round((UNTEN + sum(lagen_o)) / px); hoehe = ny * px; breite = stueck * STUECKE; nu = round(UNTEN / px)
    F, E = Flaeche(n1 * STUECKE, ny, px, saat), Flaeche(n1, ny, px, saat + 1); rz = F.rz
    foto, tief = fels(K, 'Rock050', 1024)
    eigen = stufe(np.abs((F.X + stueck / 2) % stueck - stueck / 2), .05, .22)                       # 0 an der Schnittkante, 1 im Inneren des Stücks
    rausch = lambda lo, hi: np.tile(E.rausch(lo, hi), (1, STUECKE)) * (1 - eigen) + F.rausch(lo, hi) * eigen
    w1 = (.010, .004, .008, .003) if feld else (.011, .0025, .009, .0025)
    X, Y = F.X + w1[0] * rausch(.8, 4) + w1[1] * rausch(4, 14), F.Y + w1[2] * rausch(.8, 4) + w1[3] * rausch(4, 14)
    P, form, klasse, zonen = [], [], [], []
    for y0, y1, lagen in ((0., nu * px, lagen_u), (nu * px, hoehe, lagen_o)):
        lagen = np.array(lagen); lagen = lagen / lagen.sum() * (y1 - y0); y = y0; erster = len(P)
        for j, h in enumerate(lagen):   # an der Schnittkante in jedem Stück dieselben zwei Steine, dazwischen gewürfelt
            fuge = (-1) ** j * rz.uniform(.05, .17); kl0 = max(klasse, default=-1) + 1
            wa, wb = h * rz.uniform(1.0, 2.1, 2) if feld else rz.uniform(.32, .44, 2)
            ya, yb = rz.uniform(-.10, .10, 2) * h * (1 if feld else .35)
            for k in range(STUECKE):
                x0 = k * stueck + fuge; rest = stueck - wa - wb; z = max(1, int(round(rest / (h * rz.uniform(1.2, 2.3))))) if feld else int(rz.integers(1, 3)) if rest > .5 else 1
                b = rz.uniform(.5, 1.7, z); b = b / b.sum() * rest; x = x0 + wb + np.cumsum(b) - b / 2
                for w, xm, ym, kl in [(wb, x0 + wb / 2, yb, kl0), *[(b[i], x[i], rz.uniform(-.12, .12) * h * (1 if feld else .5), -1) for i in range(z)], (wa, x0 + stueck - wa / 2, ya, kl0 + 1)]:
                    P.append((xm % breite, y + h / 2 + ym)); form.append((w / 2, h / 2 * (1.05 if kl >= 0 else rz.uniform(.85, 1.22)))); klasse.append(kl)
            y += h
        zonen.append((erster, len(P), y0, y1))
    P = np.array(P, np.float32); m = len(P); klasse = np.array(klasse); kz = klasse.max() + 1
    teile = []
    for a_, b_, y0, y1 in zonen:
        s = slice(round(y0 / px), round(y1 / px)); w_, x_, y_, r_ = zellen(X[s], Y[s], px, P[a_:b_], breite, None, form[a_:b_] if feld else None, y0)
        teile.append((w_ + a_, x_, y_, np.minimum(r_, np.minimum(F.Y[s] - y0, y1 - F.Y[s]))))        # Lagerfuge
    wer, mx, my, rand = (np.concatenate(q) for q in zip(*teile))
    if feld:
        rand = rand + .003 * rausch(4, 20)
    def zahl(a_, b_):   # nahe der Schnittkante der Zufall der Klasse, innen der des einzelnen Steins
        q, g = rz.uniform(a_, b_, m).astype(np.float32), rz.uniform(a_, b_, kz).astype(np.float32); return np.where(klasse >= 0, g[np.maximum(klasse, 0)], q)[wer] * (1 - eigen) + q[wer] * eigen
    iy, ix = np.mgrid[0:ny, 0:F.nx]; g1, g2 = rz.integers(0, 1024, (2, kz)); e1, e2 = rz.integers(0, 1024, (2, m)); kl = np.maximum(klasse[wer], 0)
    f3 = np.where(klasse[wer] >= 0, eigen, 1).astype(np.float32); aussen, innen = ((iy + g2[kl]) % 1024, ((ix + n1 // 2) % n1 + g1[kl]) % 1024), ((iy + e2[wer]) % 1024, (ix + e1[wer]) % 1024)
    c, t = foto[aussen] * (1 - f3)[:, :, None] + foto[innen] * f3[:, :, None], tief[aussen] * (1 - f3) + tief[innen] * f3
    farbe, h, ao = steinbild(F, c, t, wer, mx, my, rand, zahl, rausch, feld)
    return ablage(ordner, farbe, h, px, .86 - .10 * (ao - ao.mean()), ao, 'https://ambientcg.com/a/Rock050')


# ---------- Eigene Materialien ----------
def schnitz(K, name, raster=.23, tint='akzent'):
    """Geschnitzte Brüstung: Felder mit erhabener Raute und Knopf, gestrichen wie das übrige Holz"""
    k = K._neu(name, tint, 1.)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(.74 / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    fx = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.z), raster)), .5))
    fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, raster)), .5))
    raute = k.plus(fx, fy)                                                                      # 0 in der Feldmitte, 1 in der Ecke
    h = k.plus(k.spanne(raute, .44, .36, 0, 1), k.mal(k.spanne(raute, .17, .11, 0, 1), .8))      # Raute, darauf ein Knopf
    nut = k.spanne(k.math('MAXIMUM', fx, fy), .45, .48, 0, 1)                                    # Nut zwischen den Feldern
    h = k.math('SUBTRACT', h, nut)
    c = k.farbmal(c, k.vek(*[k.spanne(h, -1, 1.8, .42, 1.12)] * 3))
    c, r, nrm = K._altern(k, c, .65, .6, .08, .2, 0, DRECK, .003, .5, (.30, .22, .15))
    k.fertig(c, r, k.relief(h, 1., .014, nrm))


def manta(K, name):
    """Gewebte Decken: schmale Streifen in Rot, Pink, Orange und Violett, dazwischen dunkle Fäden"""
    k = K._neu(name, None, .7)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.y, .045)), 0., 0.))
    c = k.mix(.52, k.farbmal(w.outputs['Color'], (.66, .34, .46)), (.36, .025, .05))
    faden = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .18)), .5)), .44, .47, 0, 1)
    c = k.mix(faden, c, (.02, .02, .03))
    c, r, nrm = K._altern(k, c, .9, .4, .12, .15, 0, ERDE, 0, 0, None)
    k.fertig(c, r, nrm)


def stier(b, x, y, mat, nach=1, g=.62):
    """Tonstier (torito de Pucará), 25 cm lang: runder Leib, kurzer Nacken, gesenkter Kopf, Hörner, eingerollter Schwanz. nach: Blickrichtung entlang x"""
    p = lambda dx, dy, dz=0.: (x + dx * nach * g, y + dy * g, dz * g)
    klumpen(b, p(0, .21), .20 * g, mat, n=10, m=4, saat=3, s=(1.05, .70, .66), wild=.02)     # Leib
    klumpen(b, p(.19, .29), .115 * g, mat, n=8, m=3, saat=4, s=(1.05, 1.0, .85), wild=.02)   # Nacken
    klumpen(b, p(.31, .27), .078 * g, mat, n=8, m=3, saat=5, s=(1.25, .85, .85), wild=.02)   # Kopf
    for dx in (-.13, .12):
        for dz in (-.07, .07):
            q = p(dx, 0, dz)
            b.dreh([(.034 * g, 0), (.030 * g, .08 * g), (.052 * g, .16 * g)], q[0], q[2], 6, mat, y0=y)
    for dz in (-1, 1):
        kette(b, [p(.27, .35, dz * .04), p(.31, .41, dz * .10), p(.30, .48, dz * .09)], .026 * g, mat)
    kette(b, [p(-.20, .25), p(-.26, .30), p(-.22, .37)], .03 * g, mat)


def quaderstein(b, x0, x1, y0, y1, zv, zh, mat, saat, fase=.03, wild=.02):
    """Ein einzelner Stein mit abgerundeten Kanten: vorn bei zv, hinten offen bei zh, die Ecken ein wenig verschoben"""
    rz = random.Random(saat); w = lambda: (rz.random() - .5) * 2 * wild
    a_ = [(x0 + w() * .4, y0), (x1 + w() * .4, y0), (x1 + w() * .4, y1 + w()), (x0 + w() * .4, y1 + w())]; mx, my = sum(q[0] for q in a_) / 4, sum(q[1] for q in a_) / 4
    innen = [(x + math.copysign(min(fase, abs(x - mx) * .6), mx - x), y + math.copysign(min(fase, abs(y - my) * .6), my - y), zv + w() * .5) for x, y in a_]
    b.flaeche(innen, mat)
    for i in range(4):
        q, r = a_[i], a_[(i + 1) % 4]
        b.viereck((*q, zv - fase), (*r, zv - fase), innen[(i + 1) % 4], innen[i], mat)
        if i:   # rechts, oben, links bis hinten
            b.viereck((*r, zv - fase), (*q, zv - fase), (*q, zh), (*r, zh), mat)


def ausgefranst(n, mitte, wild, saat, glatt=False):
    """n + 1 Höhen einer ungeraden Kante; Anfang und Ende sind gleich, damit die Stücke aneinander passen"""
    rz = random.Random(saat); l = [(rz.random() - .5) * 2 for _ in range(n)]; l[0] = 0
    if glatt:   # Mittel mit den Nachbarn: Buchten statt Haifischzähne
        l = [(l[i - 1] + 1.6 * l[i] + l[(i + 1) % n]) / 2.3 for i in range(n)]; l = [q - l[0] for q in l]
    return [mitte + q * wild for q in l] + [mitte]


def buchten(n, mitte, wild, saat):
    """n + 1 Höhen einer Putzkante: ein bis drei lange Wellen und wenig Zittern, Anfang gleich Ende. Gleich große Zacken sahen aus wie Zuckerguss, der über die Steine läuft"""
    rz = random.Random(saat); w = [(f, rz.random() * 2 * math.pi, s * (.6 + .8 * rz.random())) for f, s in ((1, .9), (2, .6), (3, .4))]
    l = [sum(s * math.sin(2 * math.pi * f * i / n + p) for f, p, s in w) + .35 * (rz.random() - .5) for i in range(n)]; l = [q - l[0] for q in l]; g = max(abs(q) for q in l)
    return [mitte + wild * q / g for q in l] + [mitte]


def kaktus(b, x, y, z, r, dreh, mat='kaktus', n=8):
    """Ein Glied vom Feigenkaktus: dicke ovale Scheibe, unten schmal; dreh: Blickrichtung um die Hochachse"""
    c, s = math.cos(dreh), math.sin(dreh); P = lambda u, v, d: (x + u * c + d * s, y + v, z - u * s + d * c)
    rand = [(r * .80 * math.sin(2 * math.pi * i / n) * (.72 if i in (3, 5) else 1), r * (1 - math.cos(2 * math.pi * i / n)) * 1.08) for i in range(n)]   # vom Ansatz unten rechts herum
    rand = [(u if i else 0, v) for i, (u, v) in enumerate(rand)]; d = r * .16
    b.flaeche([P(u * .82, r * 1.08 + (v - r * 1.08) * .86, d) for u, v in rand], mat); b.flaeche([P(u * .82, r * 1.08 + (v - r * 1.08) * .86, -d) for u, v in reversed(rand)], mat)
    for i in range(n):
        (ua, va), (ub, vb) = rand[i], rand[(i + 1) % n]; q = lambda u, v, d_: P(u * .82, r * 1.08 + (v - r * 1.08) * .86, d_)
        b.viereck(P(ua, va, 0), P(ub, vb, 0), q(ub, vb, d), q(ua, va, d), mat); b.viereck(P(ub, vb, 0), P(ua, va, 0), q(ua, va, -d), q(ub, vb, -d), mat)


def stirnziegel(b, x, y, zh, zv, fall, mat, r=.082, n=4):
    """Ein Mönchziegel, der über die Traufe schaut: halbe Röhre mit dunkler Öffnung. y: Höhe seiner Achse bei zv; nach hinten steigt er mit der Dachneigung"""
    bo = [(r * math.cos(math.pi * q / n), r * .85 * math.sin(math.pi * q / n)) for q in range(n + 1)]; yh = y + (zv - zh) * fall
    for (xa, ya), (xb, yb) in zip(bo, bo[1:]):
        b.viereck((x + xa, y + ya, zv), (x + xa, yh + ya, zh), (x + xb, yh + yb, zh), (x + xb, y + yb, zv), mat)
    b.flaeche([(x + u, y + v, zv) for u, v in bo], mat); b.flaeche([(x + u * .76, y + v * .76, zv + .008) for u, v in bo], 'russ')


GUETE = (80, 80)   # Bildgüte der Kacheln (Farbe, Relief): fünf Wandarten je Spielart, sonst wird der Satz zu schwer


def anden(aus, vorschau):
    if not os.path.exists(SCHRIFT) or not PROBE:
        schriftbogen(SCHRIFT)
    K = Bausatz('anden', a[0], aus)
    K.schrift = bpy.data.images.load(SCHRIFT); K.quellen['Inter'] = INTER
    TEX = lambda n_: os.path.join(os.path.dirname(os.path.abspath(aus)), 'tex', n_)
    ZIEGEL, INKA = einmal(TEX('lehmziegel'), lambda o: lehmziegel(K, o)), einmal(TEX('inkamauer'), lambda o: mauerwerk(K, o, 3.2))
    FELD, STROH = einmal(TEX('feldstein'), lambda o: mauerwerk(K, o, 2.4, feld=True)), einmal(TEX('ichugras'), strohbund)
    BI, BF, LI, LF_ = 1.3, 1.6, [.40, .33, .31], [.21, .13, .18, .12, .16]                 # Breite eines Sockelstücks aus Inkastein und aus Feldstein, Höhen der Lagen
    SI, HI = einmal(TEX('sockel_inka'), lambda o: sockelband(K, o, BI, [.42, .38], LI)), bandhoehe(BI, LI)
    SF, HF_ = einmal(TEX('sockel_feld'), lambda o: sockelband(K, o, BF, [.20, .13, .17, .12, .18], LF_, feld=True)), bandhoehe(BF, LF_)
    PFANNEN = einmal(TEX('pfannen'), lambda o: blass(K, o, 'clay_roof_tiles_02', .25, (2.05, 2.2, 2.0)))
    # ---------- Materialien ----------
    K.foto('kalk', 'Plaster003', 1.2, tint='wand', hell=.92, schmutz=.65, var=.08, streifen=.5, relief=.5, kante=.012, dreck=ERDE, dichte=.7)      # Kalkanstrich über Lehm
    K.foto('ziegel', ZIEGEL, 2.4, schmutz=.5, var=.16, streifen=.3, relief=1.3, kante=.01, dreck=ERDE, dichte=.6)   # Lehmziegel
    K.foto('inka', INKA, 3.2, hell=.20, farbe=STEIN, schmutz=.45, var=.10, streifen=.3, moos=.05, relief=2.6, kante=.012, dreck=ERDE)   # fugenlos gefügte Vielecksteine
    K.foto('nische', INKA, 3.2, hell=.22, farbe=STEIN, schmutz=.12, var=.08, streifen=0, relief=1.6, kante=.012, dreck=(.12, .11, .10))   # Innenseite der Nischen: ohne den braunen Staub, der sich dort als Fleck sammelte
    K.foto('bruch', FELD, 2.4, hell=.145, farbe=BRUCH, schmutz=.4, var=.10, streifen=.2, moos=.05, relief=3., kante=.012, dreck=ERDE, dichte=.8)   # Feldstein in Lehm
    def stueckstoff(name, tex, hoehe, k, stueck, **kw):
        """Stoff für Sockelstück k: sein Ausschnitt aus dem Band. Ohne Flecken und Laufspuren, die am Rand des Stücks nicht weitergingen"""
        K.foto(name, tex, stueck * STUECKE, hoehe=hoehe, schmutz=.35, var=0, streifen=0, moos=0, kante=0, dreck=ERDE, dichte=1.2, **kw)
        for q in K.mats[name]['mat'].node_tree.nodes:
            if q.type == 'MAPPING' and q.outputs[0].links and q.outputs[0].links[0].to_node.type == 'TEX_IMAGE':
                q.inputs['Location'].default_value = (k / STUECKE, 0, UNTEN / hoehe)
    for k in range(STUECKE):
        stueckstoff('si%d' % k, SI, HI, k, BI, hell=.20, farbe=STEIN, relief=2.4); stueckstoff('sf%d' % k, SF, HF_, k, BF, hell=.145, farbe=BRUCH, relief=2.8)
    K.foto('andesit', 'Rock050', 1.1, hell=.19, farbe=STEIN, schmutz=.45, var=.16, streifen=.2, moos=.05, relief=2., kante=.02, dreck=ERDE, dichte=.9)      # einzelne Steine: Ecken, Mauerkronen
    K.foto('kalk_r', 'Plaster003', 1.2, tint='wand', hell=.86, schmutz=.55, var=0, streifen=0, relief=.5, kante=.006, dreck=ERDE, dichte=.8)                # Putzrand über dem Sockel: dünn und nur schwach geneigt, sonst fängt die Schräge das Himmelslicht und liegt wie Schnee auf den Steinen
    for nm in ('ichu', 'ichu_o'):
        K.foto(nm, STROH, 2.0, schmutz=.35, var=0, streifen=0, relief=2., kante=0, dreck=(.10, .08, .06), dichte=.8)
    for q in K.mats['ichu_o']['mat'].node_tree.nodes:   # Oberseite: Blender legt das Bild dort quer, die Halme sollen aber zur Traufe hinunter zeigen
        if q.type == 'MAPPING' and q.outputs[0].links and q.outputs[0].links[0].to_node.type == 'TEX_IMAGE':
            q.inputs['Rotation'].default_value = (0, 0, -math.pi / 2)
    K.foto('erde', 'clay_plaster', 1.2, hell=.17, farbe=(1.42, 1., .70), schmutz=.4, var=.14, streifen=.3, relief=1.6, kante=0, dreck=ERDE, dichte=.6)      # Lehm auf der Mauerkrone
    ZINKB = einmal(TEX('zinkblech'), lambda o: blass(K, o, 'worn_corrugated_iron', .85, (1., 1., 1.02)))
    K.foto('zink', ZINKB, 1.8, hell=.36, schmutz=.3, var=.14, streifen=.3, relief=1.8, kante=0, dichte=.8)
    K.foto('holz', 'Wood051', .8, farbe=(.82, .74, .66), schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.7)
    K.foto('rund', 'rough_wood', 1.0, hell=.20, farbe=(1.12, 1., .84), schmutz=.5, var=.16, streifen=.2, relief=1., kante=.004, dichte=.6)       # graue, rissige Eukalyptusstangen
    K.foto('pfanne', PFANNEN, 4.2, farbe=(.82, .80, .78), schmutz=.4, var=.12, streifen=.15, relief=1.6, kante=0, dreck=ERDE, dichte=.55)
    K.foto('rostblech', 'rusty_corrugated_iron', 2.0, schmutz=.4, var=.12, streifen=.3, relief=1.5, kante=0, dichte=.5)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.6, abrieb=.7)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.15, schmutz=.6, abrieb=.8, dichte=.8)
    K.lack('alt', 'PaintedWood009C', 1.1, hell=.55, bretter=.17, schmutz=.8, abrieb=1., abriebfarbe=(.34, .28, .22), dichte=.8)                  # Dorf: die Farbe ist fast abgewittert
    schnitz(K, 'schnitz'); nagelholz(K, 'nagel'); manta(K, 'manta')
    K.glas('glas', vorhang=.75, farbe=(.018, .024, .030)); K.glas('glas_l', vorhang=.15, dichte=.4)
    K.eisen('eisen')
    K.farbton('ton', (.42, .17, .08), rau=.8, schmutz=.6, var=.15, dichte=.6)
    K.farbton('tonglanz', (.30, .13, .05), rau=.35, schmutz=.5, var=.2, dichte=.7)         # glasierte Dachfiguren
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('innen', (.06, .05, .04), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('gummi', (.02, .02, .022), rau=.8, schmutz=.6, var=.2, dichte=.4)
    K.farbton('fels', (.20, .19, .17), rau=.9, schmutz=.5, var=.25, dichte=.5)
    K.farbton('dose', (.50, .48, .44), rau=.5, schmutz=.7, var=.2, dichte=.5)              # Blechdosen als Blumentöpfe
    K.farbton('russ', (.045, .04, .035), rau=.95, schmutz=.3, var=.3, dichte=.4)
    K.farbton('moertel', (.36, .31, .25), rau=.95, schmutz=.5, var=.2, dichte=.5)          # Lehmmörtel unter den Dachfiguren
    K.farbton('tuch_r', (.46, .03, .03), rau=.6, schmutz=.2, var=.25, dichte=.8)           # roter Beutel an der Stange: hier gibt es Chicha
    K.farbton('stube', (.34, .29, .22), rau=.9, schmutz=.5, var=.2, dichte=.4)             # gekalkte Stube im Halbdunkel
    K.farbton('stroh', (.62, .47, .24), rau=.85, schmutz=.3, var=.2, dichte=.8)
    warenstoffe(K)
    laub(K, 'laub'); geranienstoff(K); K.farbton('kaktus', (.115, .165, .062), rau=.75, schmutz=.35, var=.28, dichte=.9)

    TIEF = .34                                  # Lehmmauern sind dick: so tief liegen Fenster und Türen
    LAIB = [(0, 0), (0, -TIEF)]
    offen = lambda L: L[1:] + L[:1]             # Umriss ohne die Schwelle (für Türen)

    def sturz(b, w, y, mat='holz', ueber=.24, h=.15, vor=.025):
        """Holzbalken als Sturz, bündig in der Mauer"""
        b.quader(-w / 2 - ueber, y, 0, w / 2 + ueber, y + h, vor, mat, ohne='h')

    def bruestung(b, bx, bz, n, hoch=.95, sockel=.46):
        """Balkon auf Balkenköpfen: unten geschnitzte Felder, darüber gedrechselte Stäbe und Handlauf"""
        nb = 3 if bx < 1.0 else 4
        for i in range(nb):
            x = -bx + .13 + i * (2 * bx - .26) / (nb - 1)
            b.quader(x - .055, -.24, 0, x + .055, -.09, bz + .05, 'holz', ohne='ho')
        b.quader(-bx, -.09, 0, bx, -.03, bz, 'lack', ohne='h')
        b.quader(-bx, -.03, bz - .045, bx, sockel, bz, 'schnitz', ohne='uo')
        b.quader(-bx, -.03, 0, -bx + .045, sockel, bz - .045, 'schnitz', ohne='uohv'); b.quader(bx - .045, -.03, 0, bx, sockel, bz - .045, 'schnitz', ohne='uohv')
        b.quader(-bx - .015, sockel, bz - .07, bx + .015, sockel + .045, bz + .015, 'lack', ohne='h')
        for i in range(n):
            stab3(b, -bx + .07 + i * (2 * bx - .14) / (n - 1), bz - .03, hoch - sockel - .10, 'lack', y0=sockel + .045, n=5)
        for s in (-1, 1):
            stab3(b, s * (bx - .03), bz * .45, hoch - sockel - .10, 'lack', y0=sockel + .045, n=5)
            b.quader(s * bx - .07 if s > 0 else -bx, hoch - .07, 0, s * bx if s > 0 else -bx + .07, hoch, bz - .07, 'lack', ohne='hv')
        b.quader(-bx, hoch - .07, bz - .07, bx, hoch, bz, 'lack')

    def winkel(b, xa, xb, y, z, g=.2):
        """Zwei kleine Kopfbänder zwischen zwei Pfosten: aus der Ferne liest sich das als Bogenreihe"""
        b.flaeche([(xa, y, z), (xa, y - g, z), (xa + g, y, z)], 'lack'); b.flaeche([(xb, y, z), (xb - g, y, z), (xb, y - g, z)], 'lack')

    # ---------- Stadt, Obergeschoss ----------
    W, H = .85, 1.2
    L = rechteck(W, H)

    def rahmen(b, w, h, mat='lack', br=.075, vor=.022):
        """Gestrichenes Brett um die Öffnung, flach auf dem Putz"""
        b.zug([(br, 0), (br, vor), (0, vor), (0, 0)], rechteck(w, h), mat)

    b = K.teil('og_a', 'og', loch=L, sitz=1.0, gewicht=3, familie='stadt')            # kleines tiefes Fenster mit blauem Rahmen
    b.zug(LAIB, L, 'kalk'); rahmen(b, W, H)
    b.fenster(L, TIEF - .05, 'lack', 'glas', nx=2, ny=3)
    b.quader(-W / 2 - .12, -.07, 0, W / 2 + .12, -.003, .07, 'holz', ohne='h')   # 3 mm unter dem Rahmen, sonst flimmert es

    b = K.teil('og_zu', 'og', loch=L, sitz=1.0, gewicht=1.8, familie='stadt')         # Bretterläden geschlossen
    b.zug(LAIB, L, 'kalk'); rahmen(b, W, H)
    b.scheibe(L, -.10, 'bretter')
    b.quader(-.014, 0, -.10, .014, H, -.085, 'lack', ohne='hou')
    b.quader(-W / 2 - .12, -.07, 0, W / 2 + .12, -.003, .07, 'holz', ohne='h')   # 3 mm unter dem Rahmen, sonst flimmert es

    b = K.teil('og_reja', 'og', loch=L, sitz=1.0, gewicht=2, familie='stadt')         # Fenster hinter gedrechselten Holzstäben
    b.zug(LAIB, L, 'kalk')
    b.fenster(L, TIEF - .05, 'lack', 'glas', nx=2, ny=3)
    b.quader(-W / 2 - .14, -.09, 0, W / 2 + .14, 0, .16, 'lack', ohne='h'); b.quader(-W / 2 - .14, H, 0, W / 2 + .14, H + .09, .16, 'lack', ohne='h')
    for i in range(6):
        stab3(b, -W / 2 - .07 + i * (W + .14) / 5, .10, H, 'lack', n=5, r=.03)

    WD, HD = 1.0, 2.1
    LD = rechteck(WD, HD)

    def balkontuer(b, zu=False):
        b.zug(LAIB, LD, 'kalk'); rahmen(b, WD, HD)
        if zu:
            b.scheibe(LD, -.10, 'bretter'); b.quader(-.014, 0, -.10, .014, HD, -.085, 'lack', ohne='hou')
        else:
            b.fenster(LD, TIEF - .05, 'lack', 'glas', nx=2, ny=4)

    b = K.teil('og_tuer', 'og', loch=LD, sitz=.08, gewicht=2.6, familie='stadt')      # Fenstertür mit kleinem geschnitztem Balkon
    balkontuer(b); bruestung(b, .86, .50, 8)
    b = K.teil('og_tuer_zu', 'og', loch=LD, sitz=.08, gewicht=1.4, familie='stadt')
    balkontuer(b, zu=True); bruestung(b, .86, .50, 8)
    for x, sd in ((-.55, 11), (.5, 12)):                                               # Geranien in Blechdosen
        b.quader(x - .13, -.03, .14, x + .13, .27, .38, 'holz', ohne='uh')               # auf einer Kiste, sonst verschwinden sie hinter der Brüstung
        b.dreh([(.08, 0), (.09, .20), (.0, .20)], x, .26, 6, 'dose', y0=.27); geranie(b, (x, .47, .26), .18, sd)

    # der Kastenbalkon von Cusco: geschnitzte Brüstung, Pfostenreihe, eigenes Ziegeldach
    BX, BZ = 1.10, .80
    b = K.teil('og_balkon', 'og', loch=LD, sitz=.08, gewicht=1, balkon=1)
    balkontuer(b); bruestung(b, BX, BZ, 11, hoch=.98, sockel=.56)
    PF = [-BX + .04, -BX * .5, 0, BX * .5, BX - .04]
    for x in PF:
        b.stab((x, .98, BZ - .04), (x, 2.02, BZ - .04), .075, 'lack')
    for xa, xb in zip(PF, PF[1:]):
        winkel(b, xa + .037, xb - .037, 2.02, BZ - .04)
    b.quader(-BX - .02, 2.02, BZ - .10, BX + .02, 2.14, BZ + .02, 'lack', ohne='h')
    for s in (-1, 1):
        b.quader(s * BX - .10 if s > 0 else -BX - .02, 2.02, 0, s * BX + .02 if s > 0 else -BX + .10, 2.14, BZ - .10, 'lack', ohne='hv')
    pultdach(b, -BX - .13, BX + .13, 2.46, BZ + .26, .36, 'pfanne', 'holz')

    # langer Laubengang vor dem Obergeschoss, dahinter schlichte Fenstertüren
    LW, GZ = 2.4, .85
    b = K.teil('lauf_balkon', 'lauf', breite=LW, ebene=[1], anteil=.3, vorn=1, reihe='gang', ende=['ende_balkon', 'ende_balkon'])
    for x in (.6, 1.8):
        b.quader(x - .055, -.24, 0, x + .055, -.09, GZ + .05, 'holz', ohne='ho')
    b.quader(0, -.09, 0, LW, -.03, GZ, 'lack', ohne='h')
    for i in range(9):
        stab3(b, .13 + i * (LW - .26) / 8, GZ - .05, .84, 'lack', y0=-.03, n=5)
    b.quader(0, .81, GZ - .09, LW, .88, GZ - .01, 'lack', ohne='lr')
    b.stab((LW / 2, -.03, GZ - .05), (LW / 2, 2.06, GZ - .05), .08, 'lack')
    winkel(b, LW / 2 - .26, LW / 2 - .04, 2.06, GZ - .05, g=.22); winkel(b, LW / 2 + .04, LW / 2 + .26, 2.06, GZ - .05, g=.22)
    b.quader(0, 2.06, GZ - .11, LW, 2.18, GZ + .01, 'lack', ohne='hlr')
    DY, DF, DZ = 2.56, .40, GZ + .27
    b.viereck((0, DY - DF, DZ), (LW, DY - DF, DZ), (LW, DY, 0), (0, DY, 0), 'pfanne')
    b.viereck((0, DY - .07, 0), (LW, DY - .07, 0), (LW, DY - .07 - DF, DZ), (0, DY - .07 - DF, DZ), 'holz')
    b.viereck((0, DY - .07 - DF, DZ), (LW, DY - .07 - DF, DZ), (LW, DY - DF, DZ), (0, DY - DF, DZ), 'holz')
    b = K.teil('ende_balkon', 'ende', nah=1)                                                 # Abschluss an beiden Enden des Laufs, mittig auf dem Rand: Boden, Geländer, Pfosten, Ortgang
    b.quader(-.035, -.11, 0, .035, -.02, GZ + .01, 'lack', ohne='h')
    for z in (.16, .34, .52, .68):
        stab3(b, 0, z, .84, 'lack', y0=-.03, n=5)
    b.quader(-.048, .805, 0, .048, .885, GZ, 'lack', ohne='h'); b.stab((0, -.03, GZ - .05), (0, 2.06, GZ - .05), .09, 'lack')
    b.quader(-.05, 2.055, 0, .05, 2.185, GZ + .02, 'lack', ohne='h')
    for s in (-1, 1):
        b.flaeche([(s * .03, DY - DF - .10, DZ + .01), (s * .03, DY - DF + .01, DZ + .01), (s * .03, DY + .01, 0), (s * .03, DY - .10, 0)][::-s], 'holz')
    b.viereck((-.03, DY - DF - .10, DZ + .01), (.03, DY - DF - .10, DZ + .01), (.03, DY - DF + .01, DZ + .01), (-.03, DY - DF + .01, DZ + .01), 'holz')
    b.viereck((-.03, DY - DF + .01, DZ + .01), (.03, DY - DF + .01, DZ + .01), (.03, DY + .01, 0), (-.03, DY + .01, 0), 'holz')
    b.viereck((-.03, DY - .10, 0), (.03, DY - .10, 0), (.03, DY - DF - .10, DZ + .01), (-.03, DY - DF - .10, DZ + .01), 'holz')
    for nm, gw, zu in (('og_gang_a', .0006, False), ('og_gang_b', .0004, True)):
        b = K.teil(nm, 'og', loch=LD, sitz=.08, gewicht=gw, familie='gang')
        balkontuer(b, zu)

    # ---------- Stadt, Erdgeschoss ----------
    def pfosten(b, w, h, breit=.21, vor=.125):
        """Steinpfosten aus Inkablöcken links und rechts der Öffnung, wie an fast jedem alten Tor in Cusco. Der Mauersockel stößt dagegen (er endet 13 cm neben dem Loch)"""
        for s in (-1, 1):
            xa, xb = (w / 2, w / 2 + breit) if s > 0 else (-w / 2 - breit, -w / 2)
            b.quader(xa, -.06, 0, xb, h, vor, 'inka', ohne='hu')

    def steinfuss(b, w, weit=.135, y=-.08, mat='bruch', prof=((.08, 0), (.05, .55), (0, .60))):
        """Der Mauersockel endet 13 cm neben dem Loch der Tür: diese zwei Stücke führen ihn bis an die Leibung"""
        for xa, xb in ((-w / 2 - weit, -w / 2), (w / 2, w / 2 + weit)):
            gesims(b, [(0, y)] + [(q, y + h) for q, h in prof], xa, xb, mat)

    WT, HT = 1.15, 2.25
    LT = rechteck(WT, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.06, gewicht=3, boden=1)      # blaue Brettertür unter einem Holzsturz
    b.zug(LAIB, offen(LT), 'kalk', zu=False); pfosten(b, WT, HT); sturz(b, WT, HT, vor=.15, ueber=.30, h=.17)
    b.scheibe(LT, -TIEF, 'bretter')
    b.quader(-.014, 0, -TIEF, .014, HT, -TIEF + .015, 'lack', ohne='hou')
    b.quader(-.07, 1.05, -TIEF, -.03, 1.20, -TIEF + .03, 'eisen', ohne='h')
    b.quader(-WT / 2 - .02, -.06, -TIEF, WT / 2 + .02, 0, .30, 'inka', ohne='hu')

    WP, HP = 1.8, 2.3
    LP = rechteck(WP, HP)
    b = K.teil('eg_portal', 'eg', art='tuer', loch=LP, sitz=.06, gewicht=1.2, boden=1, breit=1)   # Steinportal mit Nageltor: Pfosten und Sturz aus großen Blöcken
    b.zug([(0, 0), (0, -.40)], offen(LP), 'inka', zu=False)   # vor der Wand zeigen Pfosten und Sturz ihre eigenen Innenseiten
    for s in (-1, 1):
        xa, xb = (WP / 2, WP / 2 + .34) if s > 0 else (-WP / 2 - .34, -WP / 2)
        b.quader(xa, 0, 0, xb, HP, .07, 'inka', ohne='h')
    b.quader(-WP / 2 - .36, HP, 0, WP / 2 + .36, HP + .34, .09, 'inka', ohne='h')
    b.scheibe(LP, -.40, 'nagel')
    b.quader(-.016, 0, -.40, .016, HP, -.38, 'lack', ohne='hou')
    b.dreh([(.0, 0), (.05, .0), (.06, .03), (.03, .07), (.0, .08)], .28, -.40, 6, 'eisen', y0=1.2)
    b.quader(-WP / 2 - .36, -.06, -.42, WP / 2 + .36, 0, .36, 'inka', ohne='hu')

    LZ = [(-.74, 0), (.74, 0), (.58, 2.25), (-.58, 2.25)]                                # Inkatür: die Pfosten neigen sich nach innen
    b = K.teil('eg_trapez', 'eg', art='tuer', loch=LZ, sitz=.06, gewicht=.9, boden=1)
    b.zug([(.36, 0), (.36, .06), (0, .06), (0, -.45)], offen(LZ), 'inka', zu=False)
    b.quader(-.98, 2.247, 0, .98, 2.60, .08, 'inka', ohne='h')
    b.scheibe(LZ, -.45, 'bretter')
    b.quader(-.014, 0, -.45, .014, 2.25, -.435, 'lack', ohne='hou')
    b.quader(-1.0, -.06, -.47, 1.0, 0, .34, 'inka', ohne='hu')

    WF, HF = .8, 1.0
    LF = rechteck(WF, HF)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF, sitz=1.3, gewicht=3)          # kleines Fenster hoch in der Wand, Holzstäbe davor
    b.zug(LAIB, LF, 'kalk'); sturz(b, WF, HF, h=.12, ueber=.18)
    b.fenster(LF, TIEF - .05, 'lack', 'glas', nx=2, ny=2)
    for i in range(5):
        b.stab((-WF / 2 + (i + .5) * WF / 5, 0, -.06), (-WF / 2 + (i + .5) * WF / 5, HF, -.06), .04, 'lack')
    b.quader(-WF / 2 - .10, -.07, 0, WF / 2 + .10, 0, .06, 'holz', ohne='h')

    WL, HL = 1.5, 2.2
    LL = rechteck(WL, HL)

    def stadtladen(name, gewicht, rueck):
        """Laden in der dicken Mauer: beide Flügel nach innen aufgeschlagen, dahinter Regale. Das Schild ist ein eigenes Stück (anbau_schild_…)"""
        b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.06, gewicht=gewicht, boden=1, breit=1)
        b.zug(LAIB, offen(LL), 'kalk', zu=False); pfosten(b, WL, HL); sturz(b, WL, HL, vor=.15, ueber=.30, h=.17)
        raum(b, WL, HL, -TIEF, -1.0, rueck)
        for sg in (-1, 1):
            P = [(sg * (WL / 2 - .02), 0, -TIEF), (sg * (WL / 2 - .22), 0, -.98), (sg * (WL / 2 - .22), HL, -.98), (sg * (WL / 2 - .02), HL, -TIEF)]
            b.flaeche(P if sg < 0 else P[::-1], 'bretter')
        b.quader(-WL / 2 - .02, -.06, -TIEF, WL / 2 + .02, 0, .30, 'inka', ohne='hu')
        return b

    b = stadtladen('eg_laden', 1.5, 'innen')                                             # Webdecken hängen im Eingang
    stange(b, (-WL / 2, HL - .12, -.16), (WL / 2, HL - .12, -.16), .03, 'holz')
    for xa, xb, y0 in ((-.70, -.28, .95), (-.22, .14, 1.25), (.42, .72, .80)):
        b.viereck((xa, y0, -.15), (xb, y0, -.15), (xb, HL - .12, -.15), (xa, HL - .12, -.15), 'manta')
    b.quader(-.2, 0, -.80, .55, .62, -.45, 'manta', ohne='hu')                           # ein Stapel Decken auf dem Tisch
    KRUG = [(.13, 0), (.25, .22), (.26, .36), (.15, .54), (.12, .58), (.16, .62), (.0, .60)]
    b = stadtladen('eg_laden_b', 1.3, 'manta')                               # Kunsthandwerk: Tonkrüge auf Stufen, Hüte am Türflügel
    b.quader(-.70, 0, -.90, .10, .42, -.50, 'holz', ohne='hu')
    for x, z_, y, s_ in ((-.48, -.70, .42, .75), (-.12, -.68, .42, .62), (.38, -.62, 0, 1.)):
        b.dreh([(r_ * s_, h_ * s_) for r_, h_ in KRUG], x, z_, 9, 'ton', y0=y)
    for x, y in ((.40, 1.20), (.38, 1.62), (-.42, 1.55)):
        b.dreh([(.0, .13), (.07, .115), (.085, .0), (.19, .02), (.19, .0), (.0, .0)], x, -.70, 9, 'stroh', y0=y)
    def sack(b, x, z_, r_, inhalt='w_creme'):
        """Offener Sack mit umgekrempeltem Rand: Mais, Bohnen, Quinoa"""
        b.dreh([(r_ * .85, 0), (r_ * 1.05, .16), (r_ * .92, .40), (r_ * 1.02, .44), (r_ * .98, .475), (r_ * .88, .45)], x, z_, 8, 'stroh', y0=0); b.dreh([(r_ * .90, .45), (r_ * .5, .50), (.0, .52)], x, z_, 8, inhalt, y0=0)
    b = stadtladen('eg_laden_c', 1.3, 'nische')                                          # Krämer: Regal, Theke, Obstkisten, Säcke
    regal(b, -.54, .54, (.98, 1.32, 1.66), -1.0, 'kraemer', 71)
    schraege(b, -.70, .06, .46, -.20, .74, -.66, 'obst', 'holz')
    sack(b, .28, -.42, .17, 'w_creme'); sack(b, .54, -.62, .15, 'w_braun')
    b = stadtladen('eg_laden_d', 1.1, 'stube')                                           # Bäcker: große runde Brote (chuta) auf dem Tresen, Wecken im Wandregal
    b.quader(-.72, 0, -.72, .20, .78, -.34, 'bretter', ohne='hu'); brote(b, -.70, .18, .78, -.42, .78, -.66, 2, 3, lang=False, saat=3)
    for y in (1.12, 1.46):
        b.quader(-.54, y - .035, -1.0, .54, y, -.76, 'holz', ohne='hlr'); brote(b, -.52, .52, y, -.86, y, -.90, 1, 5, saat=int(y * 50))
    b.dreh([(.15, 0), (.21, .24), (.23, .30), (.20, .31), (.18, .26), (.0, .25)], .44, -.50, 8, 'stroh', y0=0)
    for x, z_, q in ((.36, -.50, 1), (.50, -.44, 2), (.48, -.58, 3)):                    # Korb voller Wecken
        laib(b, x, .24, z_, .20, saat=q)
    b = stadtladen('eg_laden_e', 1.2, 'stube')                                           # Picantería: gekalkte Stube, Tische mit Webdecken, Krug, Hüte an der Wand
    def tisch(b, x0, x1, z0, z1):
        b.quader(x0, .70, z0, x1, .74, z1, 'manta', ohne='u'); b.quader(x0, .46, z0, x1, .70, z1, 'manta', ohne='uo')
        for x in (x0 + .05, x1 - .05):
            b.quader(x - .025, 0, z1 - .08, x + .025, .46, z1 - .03, 'holz', ohne='uoh')
    tisch(b, -.50, .10, -.95, -.55)
    b.dreh([(.06, 0), (.10, .10), (.08, .20), (.05, .24), (.06, .27), (.0, .27)], -.22, -.75, 8, 'ton', y0=.74)
    for x, z_ in ((.32, -.62), (-.34, -.46)):                                            # Hocker
        b.dreh([(.15, 0), (.13, .40), (.16, .40), (.16, .45), (.0, .45)], x, z_, 7, 'holz', y0=0)
    b.quader(-.42, 1.30, -1.0, .12, 1.86, -.98, 'manta', ohne='h')                       # Wandteppich
    b.dreh([(.0, .13), (.07, .115), (.085, .0), (.19, .02), (.19, .0), (.0, .0)], .36, -.90, 9, 'stroh', y0=1.50)
    b.dreh([(.0, .34), (.012, .34), (.012, .16), (.05, .14), (.14, .0), (.0, .03)], -.1, -.60, 9, 'ton', y0=HL - .36)

    b = K.teil('eg_zu', 'eg', art='laden', loch=LL, sitz=.06, gewicht=1.2, boden=1, breit=1)      # Lager: zweiflügliges Brettertor, Riegel mit Schloss
    b.zug(LAIB, offen(LL), 'kalk', zu=False); pfosten(b, WL, HL); sturz(b, WL, HL, vor=.15, ueber=.30, h=.17)
    b.scheibe(LL, -TIEF, 'bretter')
    b.quader(-.016, 0, -TIEF, .016, HL, -TIEF + .015, 'lack', ohne='hou')
    b.quader(-.34, 1.05, -TIEF, .34, 1.11, -TIEF + .02, 'eisen', ohne='h'); b.quader(-.05, .93, -TIEF, .05, 1.05, -TIEF + .04, 'eisen', ohne='h')
    b.quader(-WL / 2 - .02, -.06, -TIEF, WL / 2 + .02, 0, .30, 'inka', ohne='hu')

    WR_, HR_ = 1.0, 1.30                                                                 # größeres Fenster zu ebener Erde hinter blauen Holzstäben auf einer Steinbank
    LR_ = rechteck(WR_, HR_)
    b = K.teil('eg_reja', 'eg', art='fenster', loch=LR_, sitz=1.17, gewicht=2.4)      # über dem Mauersockel, sonst hätte der eine Lücke
    b.zug(LAIB, LR_, 'kalk')
    b.fenster(LR_, TIEF - .05, 'lack', 'glas', nx=2, ny=3)
    b.quader(-WR_ / 2 - .16, -.12, 0, WR_ / 2 + .16, 0, .20, 'inka', ohne='h')
    for y in (.0, HR_ * .5 - .03, HR_ + .02):
        b.quader(-WR_ / 2 - .10, y, .09 if y < .1 or y > 1 else .11, WR_ / 2 + .10, y + .07, .18, 'lack', ohne='h' if y < .1 or y > 1 else '')
    for s in (-1, 1):
        b.quader(s * (WR_ / 2 + .065) - .035, .0, 0, s * (WR_ / 2 + .065) + .035, HR_ + .09, .09, 'lack', ohne='h')
    for i in range(6):
        stab3(b, -WR_ / 2 + i * WR_ / 5, .14, HR_ - .05, 'lack', y0=.07, r=.03)
    pultdach(b, -WR_ / 2 - .18, WR_ / 2 + .18, HR_ + .32, .30, .16, 'pfanne', 'holz')

    # ---------- Stadt, Bänder ----------
    # Traufe wie in San Blas: gewellte Reihe der Mönchziegel gegen den Himmel, dunkle Sparren vor gekalkter Untersicht (dach.unten), darunter ein weißes Gesims
    b = K.teil('sims', 'sims', breite=1.2, traufe=1)
    UE, FALL = .62, math.tan(R(22)); YO = lambda z: .08 * math.hypot(1, FALL) - z * FALL          # Überstand; Oberkante der Deckung über der Mauerkrone
    for x in (.2, .6, 1.0):
        sparren(b, x, .08, -.015, .12, .58, 'holz', oben=True)
    gesims(b, [(0, -.36), (.022, -.36), (.035, -.315), (.035, -.29), (.06, -.27), (.06, -.235), (.09, -.20), (.09, -.17), (0, -.17)], 0, 1.2, 'kalk_r', ein=.012)
    b.quader(0, -.18, 0, 1.2, .0, .022, 'kalk_r', ohne='hulr')     # ohne Enden: die lägen an der Hausecke genau in der Giebelwand
    b.viereck((0, YO(UE + .035) - .045, UE + .035), (1.2, YO(UE + .035) - .045, UE + .035), (1.2, YO(.30) - .045, .30), (0, YO(.30) - .045, .30), 'pfanne')   # Rinnenziegel: ohne sie sähe man zwischen den Mönchen ins Leere
    b.viereck((0, YO(UE + .035) - .085, UE + .035), (1.2, YO(UE + .035) - .085, UE + .035), (1.2, YO(UE + .035) - .045, UE + .035), (0, YO(UE + .035) - .045, UE + .035), 'pfanne')
    rz = random.Random(5)
    for i in range(6):
        zv = UE + .055 + .03 * rz.random(); stirnziegel(b, .1 + .2 * i + .012 * (rz.random() - .5), YO(zv) - .012, .34, zv, FALL, 'pfanne')
    # Sockel: sechs verschiedene Stücke je Art, die der Baukasten mischt (gruppe). Der Putz läuft ausgefranst über die obersten Steine. sockeltief: dasselbe Mauerwerk
    # unter dem Sockel, am Hang reihenweise nach unten wiederholt
    def sockel(name, stoff, B, k, zu, zo, mitte, wild, oben, rand_, waende, gruppe, dick=.007, n=13):
        b = K.teil('%s_%d' % (name, k + 1), 'sockel', breite=B, boden=1, waende=waende, gruppe=gruppe)
        l = buchten(n, mitte, wild, 40 + k * 7 + n); hs = mitte + wild + .02; z = lambda y: zu + (zo - zu) * y / hs; zk = zo + dick
        b.viereck((0, 0, zu), (B, 0, zu), (B, hs, zo), (0, hs, zo), stoff)
        for i in range(n):
            xa, xb, ya, yb = B * i / n, B * (i + 1) / n, l[i], l[i + 1]
            b.viereck((xa, ya, z(ya) - .01), (xb, yb, z(yb) - .01), (xb, yb, z(yb) + dick), (xa, ya, z(ya) + dick), rand_)     # Unterkante des Putzes: wirft einen feinen Schatten auf die Steine
            b.viereck((xa, ya, z(ya) + dick), (xb, yb, z(yb) + dick), (xb, hs + .01, zk), (xa, hs + .01, zk), rand_)
        b.viereck((0, hs + .01, zk), (B, hs + .01, zk), (B, oben, 0), (0, oben, 0), rand_)
        for x, r_ in ((.012, 1), (B - .012, -1)):   # 6 mm hinter der Vorderseite: sonst zeichnet sich am Stoß eine dunkle Linie ab
            b.flaeche([(x, 0, 0), (x, 0, zu - .006), (x, mitte, z(mitte) - .006), (x, hs, zk - .02), (x, oben - .03, 0)][::r_], stoff)
    for k in range(STUECKE):
        sockel('sockel_inka', 'si%d' % k, BI, k, .060, .024, .74, .15, 1.06, 'kalk_r', ['kalk'], 'inka')
        sockel('sockel_feld', 'sf%d' % k, BF, k, .055, .022, .48, .12, .74, 'kalk_r', ['kalk_f'], 'feld', n=15)
        sockel('sockel_lehm', 'sf%d' % ((k + 2) % STUECKE), BF, k, .085, .055, .56, .035, .64, 'erde', ['ziegel', 'adobe', 'huette'], 'lehm', dick=.010, n=10)
    for k in range(3):
        for name, stoff, B, z, w, g in (('sockeltief_inka', 'si%d', BI, .060, ['kalk'], 'inka'), ('sockeltief_feld', 'sf%d', BF, .055, ['kalk_f'], 'feld')):
            b = K.teil('%s_%d' % (name, k + 1), 'sockeltief', breite=B, boden=1, waende=w, gruppe=g)
            b.viereck((0, -UNTEN, z), (B, -UNTEN, z), (B, 0, z), (0, 0, z), stoff % k)
    # Über einem ganzen Erdgeschoss aus Inkastein endet der Putz nicht am Lineal: ein ausgefranster Rand läuft über die obersten Steine
    b = K.teil('lauf_putzrand', 'lauf', breite=2.6, ebene=[1], waende=['kalk_i'], ecke=0, gewicht=1)
    l = buchten(20, -.13, .11, 77)
    for i in range(20):
        xa, xb, ya, yb = 2.6 * i / 20, 2.6 * (i + 1) / 20, l[i], l[i + 1]
        b.viereck((xa, ya, 0), (xb, yb, 0), (xb, yb, .008), (xa, ya, .008), 'kalk_r'); b.viereck((xa, ya, .008), (xb, yb, .008), (xb, .05, .004), (xa, .05, .004), 'kalk_r')

    # ---------- Stadt, Dach und Anbauten ----------
    # zwei Tonstiere und ein Kreuz als Segen für das Haus, mitten auf dem First: als Gaube mit hoch=1 stellt der Baukasten das Teil genau dorthin.
    # Er setzt es von beiden Traufen aus dorthin, das zweite Mal um 180 Grad gedreht: jedes Stück bringt deshalb nur einen Stier mit, und Kreuz und Mörtel
    # sitzen ein wenig neben der Mitte, damit keine zwei Flächen genau aufeinanderliegen
    b = K.teil('dach_toro', 'dach', art='gaube', gewicht=1)
    stier(b, -.27, .08, 'tonglanz', nach=1)
    b.stab((.011, .05, .013), (.011, .56, .013), .026, 'eisen'); b.stab((-.115, .42, .012), (.125, .42, .012), .022, 'eisen')
    gesims(b, [(.17, -.12), (.12, .025), (.05, .088), (-.045, .070), (-.105, .0), (-.15, -.12)], -.50, .53, 'moertel')   # in Lehmmörtel gesetzt: passt auf Ziegel, Blech und Stroh
    b = K.teil('dach_flick', 'dach', art='liegend', neigung=0, gewicht=1, nur='schraeg')   # undichte Stelle: zwei Wellblechtafeln über den Ziegeln, mit Steinen beschwert
    for xa, xb, za, zb, y, k_ in ((-.62, .28, -1.0, .75, .075, .02), (.20, 1.02, -.72, 1.05, .098, -.02)):
        b.viereck((xa, y, zb), (xb, y + k_, zb), (xb, y + k_, za), (xa, y, za), 'zink')
        for q, r_ in (((xa, y, zb), (xb, y + k_, zb)), ((xb, y + k_, zb), (xb, y + k_, za)), ((xb, y + k_, za), (xa, y, za)), ((xa, y, za), (xa, y, zb))):
            b.viereck((q[0], q[1] - .05, q[2]), (r_[0], r_[1] - .05, r_[2]), r_, q, 'zink')
    for c_, r_, sd in (((-.25, .13, .42), .12, 41), ((.55, .15, -.35), .14, 42), ((.62, .15, .74), .10, 43)):
        klumpen(b, c_, r_, 'fels', n=6, m=2, saat=sd, s=(1.2, .7, 1), wild=.3)
    b = K.teil('dach_kamin', 'dach', gewicht=1, nur='schraeg')   # niedriger Lehmkamin mit zwei Ziegeln als Haube
    b.quader(-.26, -.5, -.26, .26, .52, .26, 'ziegel', ohne='uo'); b.quader(-.26, .52, -.26, .26, .66, .26, 'russ', ohne='u')
    for x in (-.22, .22):                                                                # zwei Ziegelreihen tragen die Haube, dazwischen zieht der Rauch ab
        b.quader(x - .05, .66, -.24, x + .05, .79, .24, 'ziegel', ohne='uo')
    b.viereck((-.32, .75, .32), (.32, .75, .32), (.32, .98, 0), (-.32, .98, 0), 'pfanne'); b.viereck((.32, .75, -.32), (-.32, .75, -.32), (-.32, .98, 0), (.32, .98, 0), 'pfanne')
    b.viereck((-.32, .97, 0), (.32, .97, 0), (.32, .74, .32), (-.32, .74, .32), 'russ'); b.viereck((.32, .97, 0), (-.32, .97, 0), (-.32, .74, -.32), (.32, .74, -.32), 'russ')

    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.9, anteil=.12, geschosse='eg')     # Laterne am geschmiedeten Arm
    b.quader(-.014, 0, 0, .014, .035, .55, 'eisen', ohne='h')
    b.quader(-.035, -.48, 0, .035, .09, .018, 'eisen', ohne='h')                        # Wandplatte, an der der Arm sitzt
    kette(b, [(0, -.42, 0), (0, -.36, .22), (0, -.10, .46), (0, .0, .52)], .026, 'eisen')
    b.dreh([(.0, -.46), (.06, -.44), (.11, -.14), (.12, -.12), (.03, -.04), (.0, -.04)], 0, .52, 6, 'glas_l')
    b.dreh([(.12, -.12), (.14, -.10), (.05, .0), (.0, .02)], 0, .52, 6, 'eisen')
    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.10, geschosse='eg')       # Geranien in Tontöpfen am Wandfuß
    for x, z_, r_, hh, lm, sd in ((-.22, .28, .17, .34, 'blume', 21), (.24, .24, .13, .26, 'laub', 22)):
        b.dreh([(r_ * .75, 0), (r_ * 1.15, hh * .6), (r_, hh), (.0, hh)], x, z_, 7, 'ton', y0=0)
        geranie(b, (x, hh, z_), r_ * 1.55, sd) if lm == 'blume' else busch(b, (x, hh + r_ * 1.5, z_), r_ * 1.8, lm, saat=sd, s=(1, 1.2, 1))

    # ---------- Dorf ----------
    LEHMHAUS = ['ziegel', 'adobe', 'huette', 'kalk', 'kalk_f', 'steinhaus']   # nicht vor einem Erdgeschoss aus Inkastein: dort stünden die Feldsteinfüße der Türen allein
    WV, HV = .7, .8
    LV = rechteck(WV, HV)
    LAIBD = [(0, 0), (0, -.28)]
    b = K.teil('og_d_a', 'og', loch=LV, sitz=.95, gewicht=3, familie='dorf')            # Luke mit rohem Holzrahmen unter einem Stangensturz
    b.zug(LAIBD, LV, 'ziegel'); sturz(b, WV, HV, 'rund', ueber=.22, h=.11, vor=.03)
    b.fenster(LV, .22, 'alt', 'glas', nx=2, ny=2)
    b = K.teil('og_d_zu', 'og', loch=LV, sitz=.95, gewicht=3, familie='dorf')           # Bretterladen zu
    b.zug(LAIBD, LV, 'ziegel'); sturz(b, WV, HV, 'rund', ueber=.22, h=.11, vor=.03)
    b.scheibe(LV, -.10, 'alt')
    b.quader(-WV / 2, HV * .68, -.10, WV / 2, HV * .68 + .07, -.08, 'alt', ohne='hlr')
    b = K.teil('eg_d_fenster', 'eg', art='fenster', loch=LV, sitz=1.25, gewicht=3)       # Luke mit drei Eisenstäben
    b.zug(LAIBD, LV, 'ziegel'); sturz(b, WV, HV, 'rund', ueber=.22, h=.11, vor=.03)
    b.fenster(LV, .22, 'alt', 'glas', nx=1, ny=2)
    for x in (-.2, 0, .2):
        stange(b, (x, 0, -.05), (x, HV, -.05), .02, 'eisen')

    WE, HE = .95, 1.9
    LE = rechteck(WE, HE)
    b = K.teil('eg_d_tuer', 'eg', art='tuer', loch=LE, sitz=.08, gewicht=3, boden=1, waende=LEHMHAUS)     # Brettertür, die Farbe halb abgewittert
    b.zug(LAIBD, offen(LE), 'ziegel', zu=False); sturz(b, WE, HE, 'rund', ueber=.26, h=.13, vor=.03)
    b.scheibe(LE, -.22, 'bretter')
    for y in (.35, 1.55):
        b.quader(-WE / 2 + .04, y, -.22, WE / 2 - .04, y + .10, -.20, 'bretter', ohne='h')
    b.quader(-WE / 2 - .02, -.08, -TIEF, WE / 2 + .02, 0, .34, 'fels', ohne='hu'); steinfuss(b, WE)
    b = K.teil('eg_d_blech', 'eg', art='tuer', loch=LE, sitz=.08, gewicht=1.6, boden=1, waende=LEHMHAUS)  # Tür aus einem Stück Wellblech im Holzrahmen
    b.zug(LAIBD, offen(LE), 'ziegel', zu=False); sturz(b, WE, HE, 'rund', ueber=.26, h=.13, vor=.03)
    b.scheibe(LE, -.20, 'rostblech')
    b.zug([(0, -.20), (-.06, -.20), (-.06, -.17), (0, -.17)], offen(LE), 'alt', zu=False)
    b.quader(-WE / 2 - .02, -.08, -TIEF, WE / 2 + .02, 0, .34, 'fels', ohne='hu'); steinfuss(b, WE)

    b = K.teil('eg_d_tuer_b', 'eg', art='tuer', loch=LE, sitz=.08, gewicht=2, boden=1, waende=LEHMHAUS)   # geteilte Tür: unten zu, der obere Flügel steht nach innen offen
    b.zug(LAIBD, offen(LE), 'ziegel', zu=False); sturz(b, WE, HE, 'rund', ueber=.26, h=.13, vor=.03)
    raum(b, WE, HE, -.28, -.75, 'innen')
    b.quader(-WE / 2, 0, -.26, WE / 2, 1.02, -.20, 'alt', ohne='hlru')
    for y in (.20, .74):
        b.quader(-WE / 2 + .04, y, -.20, WE / 2 - .04, y + .10, -.18, 'alt', ohne='h')
    b.viereck((-WE / 2 + .02, 1.04, -.28), (-WE / 2 + .16, 1.04, -.74), (-WE / 2 + .16, HE - .02, -.74), (-WE / 2 + .02, HE - .02, -.28), 'alt')
    b.viereck((.05, 1.2, -.62), (.40, 1.2, -.62), (.40, 1.72, -.62), (.05, 1.72, -.62), 'manta')   # im Halbdunkel hängt eine Decke
    b.quader(-WE / 2 - .02, -.08, -.28, WE / 2 + .02, 0, .34, 'fels', ohne='hu'); steinfuss(b, WE)

    WK, HK = 1.3, 1.9
    LK = rechteck(WK, HK)
    def dorfladen(name, gewicht, rueck):
        """Laden im Lehmhaus: Stangensturz, Lehmlaibung, dahinter die Stube. Der Name ist mit dem Pinsel auf ein Kalkfeld geschrieben (anbau_schild_…)"""
        b = K.teil(name, 'eg', art='laden', loch=LK, sitz=.08, gewicht=gewicht, boden=1, breit=1, waende=LEHMHAUS)
        b.zug(LAIBD, offen(LK), 'ziegel', zu=False); sturz(b, WK, HK, 'rund', ueber=.26, h=.14, vor=.03)
        raum(b, WK, HK, -.28, -.95, rueck)
        b.quader(-WK / 2 - .02, -.08, -.28, WK / 2 + .02, 0, .34, 'fels', ohne='hu'); steinfuss(b, WK)
        return b
    b = dorfladen('eg_d_laden', 1, 'nische')                                              # Krämer: Theke, Regal, Säcke, eine Kiste Obst vor der Tür
    b.quader(-WK / 2, 0, -.62, .16, .92, -.36, 'alt', ohne='hlu'); regal(b, -WK / 2 + .02, WK / 2 - .02, (1.08, 1.42), -.95, 'kraemer', 72)
    schraege(b, -WK / 2 - .10, -.02, .34, .48, .58, .10, 'obst', 'alt'); sack(b, .40, -.50, .17, 'w_gelb')
    b = dorfladen('eg_d_laden_b', .7, 'stube')                                            # Bäcker: Fladenbrote auf dem Tisch, Wecken im Wandbrett, Korb am Eingang
    b.quader(-WK / 2, 0, -.70, .14, .76, -.34, 'alt', ohne='hlu'); brote(b, -WK / 2 + .02, .12, .76, -.42, .76, -.64, 2, 3, lang=False, saat=5)
    b.quader(-WK / 2 + .04, 1.20, -.95, WK / 2 - .04, 1.235, -.73, 'rund', ohne='hlr'); brote(b, -WK / 2 + .06, WK / 2 - .06, 1.235, -.83, 1.235, -.86, 1, 6, saat=8)
    b.dreh([(.15, 0), (.21, .24), (.23, .30), (.20, .31), (.18, .26), (.0, .25)], .40, -.48, 8, 'stroh', y0=0)
    for x, z_, q in ((.32, -.48, 1), (.46, -.42, 2), (.44, -.56, 3)):
        laib(b, x, .24, z_, .20, saat=q)
    b = dorfladen('eg_d_laden_c', .7, 'stube')                                            # Chichería: Bank, Tisch mit Webdecke, großer Tonkrug (chomba)
    tisch(b, -.55, .02, -.90, -.52)
    b.dreh([(.05, 0), (.07, .12), (.05, .14), (.0, .14)], -.35, -.70, 7, 'dose', y0=.74); b.dreh([(.05, 0), (.07, .12), (.05, .14), (.0, .14)], -.12, -.64, 7, 'dose', y0=.74)
    b.dreh([(.12, 0), (.24, .20), (.28, .40), (.20, .60), (.11, .68), (.13, .74), (.0, .72)], .36, -.60, 10, 'ton', y0=0)
    b.quader(-.50, 1.18, -.95, .02, 1.66, -.93, 'manta', ohne='h')
    b = dorfladen('eg_d_laden_d', .6, 'manta')                                            # Weberin: Decken an der Wand, gefaltete Stapel auf dem Tisch, ein Korb mit Wolle
    tisch(b, -.60, .22, -.84, -.46)
    for x0, x1, h_ in ((-.56, -.24, .26), (-.18, .16, .16)):
        b.quader(x0, .74, -.80, x1, .74 + h_, -.50, 'manta', ohne='hu')
    b.dreh([(.15, 0), (.21, .24), (.23, .30), (.17, .33), (.0, .38)], .42, -.48, 9, 'stroh', y0=0)

    WG, HG = 1.9, 1.95
    LG = rechteck(WG, HG)
    b = K.teil('eg_d_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=1, boden=1, breit=1, waende=LEHMHAUS)   # Hoftor aus Brettern mit Querriegeln
    b.zug(LAIBD, offen(LG), 'ziegel', zu=False); sturz(b, WG, HG, 'rund', ueber=.3, h=.16, vor=.04)
    b.scheibe(LG, -.20, 'alt'); b.quader(-WG / 2, -.04, -.28, WG / 2, .015, .04, 'fels', ohne='hlru'); steinfuss(b, WG, y=-.04)
    b.quader(-.014, 0, -.20, .014, HG, -.185, 'dunkel', ohne='hou')
    for y in (.28, .95, 1.58):
        b.quader(-WG / 2 + .03, y, -.20, WG / 2 - .03, y + .11, -.17, 'alt', ohne='h')

    STEIL, TRAUFE, STROHDICK = math.tan(R(28)), .45, .30      # Dachneigung und Überstand in Dorf und Tal, Dicke des Grasdachs
    # Mauerkrone: ein Ringbalken aus rohem Stamm in einem Lehmwulst, dazwischen die Köpfe der Deckenbalken. Läuft auch unter dem Giebel richtig durch
    # (Sparrenköpfe gäbe es dort nicht, der Baukasten setzt das Gesims aber an alle vier Wände)
    b = K.teil('sims_d', 'sims', breite=2.4)
    gesims(b, [(0, -.24), (.035, -.21), (.05, -.12), (.035, -.03), (0, .0)], 0, 2.4, 'ziegel', ein=.012)
    stange(b, (0, -.10, .045), (2.4, -.10, .045), .13, 'rund', n=8)
    for x, l_ in ((.35, .15), (1.52, .12)):   # so hoch, dass kein Ladenschild daran stößt
        rohr(b, (x, -.165, .0), (x + .01, -.172, l_), .05, 'rund', n=7)
    # Traufe des Grasdachs: Ringbalken im Lehmwulst, darüber rohe Stangen und der dicke, unten ausgefranste Wulst aus Ichubüscheln
    b = K.teil('sims_stroh', 'sims', breite=2.0, traufe=1, waende=['huette', 'steinhaus'])
    gesims(b, [(0, -.24), (.035, -.21), (.05, -.12), (.035, -.03), (0, .0)], 0, 2.0, 'erde', ein=.012)
    stange(b, (0, -.10, .045), (2.0, -.10, .045), .13, 'rund', n=8)
    for x in (.50, 1.50):
        rohr(b, (x, -.05, .0), (x, -.05 - .43 * STEIL, .43), .042, 'rund', n=6)
    oben = lambda z: STROHDICK * math.hypot(1, STEIL) - z * STEIL; unten = lambda z: -z * STEIL; n = 44
    lang, vor, kopf = ausgefranst(n, 0, .028, 20), ausgefranst(n, 0, .030, 21, glatt=True), ausgefranst(n, 0, .018, 22, glatt=True); lang = [q + (.012 if i % 2 else -.012) for i, q in enumerate(lang)]
    for i in range(n):
        P = []
        for q in (i, i + 1):
            x, l_, v_, k_ = 2.0 * q / n, lang[q], vor[q], kopf[q]
            P.append([(x, oben(.12) + .004, .12), (x, oben(TRAUFE) + .045 + k_, TRAUFE - .02), (x, oben(TRAUFE) - .025, TRAUFE + .075 + v_), (x, oben(TRAUFE) - .13, TRAUFE + .125 + v_), (x, unten(TRAUFE) - .06 - l_, TRAUFE + .10 + v_ * 1.3), (x, unten(TRAUFE - .10) - .012, TRAUFE - .10)])
        for q in range(5):
            b.viereck(P[0][q + 1], P[1][q + 1], P[1][q], P[0][q], 'ichu_o' if q < 2 else 'ichu')

    b = K.teil('dach_steine', 'dach', art='liegend', neigung=0, gewicht=3, nur='schraeg', waende=['ziegel', 'adobe', 'kalk', 'kalk_f'])   # Steine und ein alter Reifen halten das Blech im Wind
    for c_, r_, sd in (((-.7, .08, .1), .2, 31), ((.1, .08, -.2), .24, 32), ((.75, .06, .25), .17, 33)):
        klumpen(b, c_, r_, 'fels', n=7, m=3, saat=sd, s=(1.2, .7, 1), wild=.3)
    b.dreh([(.20, .0), (.34, .0), (.36, .09), (.34, .18), (.20, .18), (.20, .0)], -1.5, .5, 10, 'gummi', y0=-.06)

    b = K.teil('anbau_holz', 'anbau', platz='grenze', hoehe=0, anteil=.14, geschosse='eg')         # Brennholz an der Wand gestapelt
    for i, (x, y) in enumerate(((-.36, .09), (-.12, .09), (.12, .09), (.36, .09), (-.24, .27), (0, .27), (.24, .27), (-.1, .45), (.14, .45))):
        rohr(b, (x, y, .04), (x, y, .52 + (i * 37 % 10) * .012), .10 + (i * 53 % 7) * .004, 'rund', n=5)
    b = K.teil('anbau_adobes', 'anbau', platz='grenze', hoehe=0, anteil=.08, geschosse='eg')       # frische Lehmziegel, zum Trocknen gestapelt
    b.quader(-.62, 0, .05, .62, .42, .62, 'ziegel', ohne='hu'); b.quader(-.42, .42, .10, .30, .56, .52, 'ziegel', ohne='hu')

    b = K.teil('anbau_chicha', 'anbau', platz='grenze', hoehe=1.75, anteil=.05, geschosse='eg', vorn=1, einmal=1, waende=LEHMHAUS)   # roter Beutel an der Stange über der Tür: hier wird Maisbier ausgeschenkt
    stange(b, (0, 0, -.02), (.05, .52, 1.05), .035, 'rund', n=5); stange(b, (0, -.02, .05), (0, .14, .05), .05, 'eisen')
    klumpen(b, (.055, .55, 1.12), .15, 'tuch_r', n=7, m=3, saat=9, s=(.85, 1.1, .85), wild=.45); klumpen(b, (.05, .38, 1.10), .09, 'tuch_r', n=6, m=2, saat=10, s=(.7, 1.3, .7), wild=.6)

    # ---------- Schilder ----------
    BLAUW, HOLZG, KALKR, KALKB = ((.03, .09, .26), (.82, .78, .66)), ((.16, .07, .035), (.80, .62, .30)), ((.74, .69, .56), (.34, .05, .03)), ((.74, .69, .56), (.04, .12, .36))
    GRUENW, ROTW = ((.03, .15, .10), (.80, .74, .56)), ((.34, .04, .03), (.82, .74, .58))
    schilder(K, ['eg_laden'], 1.40, HL + .21, .32, 0, [('tejidos', 'TEJIDOS', *ROTW), ('alpaca', 'ALPACA', *HOLZG), ('lanas', 'LANAS', *BLAUW), ('mantas', 'MANTAS', *KALKR)])
    schilder(K, ['eg_laden_b'], 1.40, HL + .21, .32, 0, [('artesania', 'ARTESANÍA', *HOLZG), ('ceramica', 'CERÁMICA', *GRUENW), ('sombreros', 'SOMBREROS', *KALKB), ('recuerdos', 'RECUERDOS', *ROTW)])
    schilder(K, ['eg_laden_c'], 1.40, HL + .21, .32, 0, [('bodega', 'BODEGA', *BLAUW), ('abarrotes', 'ABARROTES', *KALKR), ('frutas', 'FRUTAS', *GRUENW), ('viveres', 'VÍVERES', *HOLZG)])
    schilder(K, ['eg_laden_d'], 1.40, HL + .21, .32, 0, [('panaderia', 'PANADERÍA', *KALKR), ('pasteleria', 'PASTELERÍA', *HOLZG), ('horno', 'HORNO', *BLAUW)])
    schilder(K, ['eg_laden_e'], 1.40, HL + .21, .32, 0, [('picanteria', 'PICANTERÍA', *BLAUW), ('restaurante', 'RESTAURANTE', *ROTW), ('comedor', 'COMEDOR', *KALKB), ('cafe', 'CAFÉ', *HOLZG)])
    schilder(K, ['eg_d_laden'], 1.32, HK + .15, .32, 0, [('d_tienda', 'TIENDA', *KALKB), ('d_abarrotes', 'ABARROTES', *KALKR), ('d_bodega', 'BODEGA', *BLAUW), ('d_frutas', 'FRUTAS', *GRUENW)], dicke=.02)
    schilder(K, ['eg_d_laden_b'], 1.32, HK + .15, .32, 0, [('d_panaderia', 'PANADERÍA', *KALKR), ('d_casero', 'PAN CASERO', *KALKB), ('d_horno', 'HORNO', *HOLZG)], dicke=.02)
    schilder(K, ['eg_d_laden_c'], 1.32, HK + .15, .32, 0, [('d_chicheria', 'CHICHERÍA', *KALKB), ('d_picanteria', 'PICANTERÍA', *KALKR), ('d_comedor', 'COMEDOR', *BLAUW)], dicke=.02)
    schilder(K, ['eg_d_laden_d'], 1.32, HK + .15, .32, 0, [('d_tejidos', 'TEJIDOS', *KALKR), ('d_alpaca', 'ALPACA', *GRUENW), ('d_lanas', 'LANAS', *KALKB)], dicke=.02)

    # ---------- Mauer ----------
    LN = [(-.30, 0), (.30, 0), (.23, .78), (-.23, .78)]
    for nm, rolle in (('og_nische', 'og'), ('eg_nische', 'eg')):                         # trapezförmige Blendnische der Inkamauern
        b = K.teil(nm, rolle, loch=LN, sitz=1.05, gewicht=1, familie='mauer', **({'art': 'fenster'} if rolle == 'eg' else {}))
        b.zug([(0, 0), (0, -.24)], LN, 'nische'); b.scheibe(LN, -.24, 'nische')

    # Mauerkronen: oben ganze Steine, Deckplatten, ein Lehmrücken mit Feigenkaktus oder ein kleines Ziegeldach. Je Mauer eine davon, rundum
    b = K.teil('krone_inka', 'krone', breite=2.6, reihen=1, rundum=1, waende=['inka'], gewicht=1)
    x = 0.
    for i, (w, h) in enumerate(((.50, .25), (.36, .33), (.62, .22), (.44, .30), (.68, .26))):   # oberste Lage: verschieden hohe Blöcke, der Umriss folgt den Steinen
        quaderstein(b, x + .004, x + w - .004, -.05, h, .012, -.44, 'andesit', 50 + i, fase=.035, wild=.03); x += w
    b = K.teil('krone_platten', 'krone', breite=2.4, reihen=1, rundum=1, waende=['bruch'], gewicht=1.2)
    x = 0.
    for i, (w, h, v) in enumerate(((.46, .09, .07), (.62, .07, .04), (.38, .11, .08), (.54, .08, .05), (.40, .10, .07))):   # flache Decksteine, die etwas vorstehen
        quaderstein(b, x + .006, x + w - .006, -.03, h, v, -.46, 'andesit', 60 + i, fase=.022, wild=.018); x += w
    for i, (x, w) in enumerate(((.30, .40), (1.20, .34), (1.90, .30))):
        quaderstein(b, x, x + w, .075, .16, -.03, -.36, 'andesit', 70 + i, fase=.02, wild=.02)
    b = K.teil('krone_lehm', 'krone', breite=2.4, reihen=1, rundum=1, waende=['bruch'], gewicht=1)
    n = 8; h1, h2 = ausgefranst(n, .20, .05, 81), ausgefranst(n, .05, .02, 82)
    for i in range(n):
        q = [[(2.4 * k / n, y, z) for y, z in ((-.05, h2[k] - .012), (.05, h2[k] + .02), (h1[k] * .8, -.03), (h1[k], -.20), (h1[k] * .7, -.38), (-.05, -.46))] for k in (i, i + 1)]
        for k in range(5):
            b.viereck(q[0][k], q[1][k], q[1][k + 1], q[0][k + 1], 'erde')
    for i, (x, z, g_) in enumerate(((.42, -.16, 1.), (.62, -.24, .8), (1.62, -.18, .9), (1.80, -.10, .7))):   # Feigenkaktus: flache Scheiben, eine wächst aus der anderen
        kaktus(b, x, .13, z, .15 * g_, .5 * (-1) ** i); kaktus(b, x + .07 * g_ * (1 if i % 2 else -1), .13 + .27 * g_, z + .02, .11 * g_, .9 * (-1) ** i)
    b = K.teil('krone_ziegel', 'krone', breite=2.4, reihen=1, rundum=1, waende=['bruch'], gewicht=.8)
    b.viereck((0, .02, .15), (2.4, .02, .15), (2.4, .20, -.20), (0, .20, -.20), 'pfanne'); b.viereck((0, .20, -.20), (2.4, .20, -.20), (2.4, .06, -.48), (0, .06, -.48), 'pfanne')
    b.viereck((0, -.02, 0), (2.4, -.02, 0), (2.4, -.02, .15), (0, -.02, .15), 'erde'); b.viereck((0, -.02, .15), (2.4, -.02, .15), (2.4, .02, .15), (0, .02, .15), 'erde')
    for i in range(12):
        stirnziegel(b, .1 + .2 * i, .012 - .008 * (i * 37 % 3), -.10, .17 + .02 * (i * 53 % 3) / 2, .51, 'pfanne', r=.078)
    stange(b, (0, .215, -.20), (2.4, .215, -.20), .13, 'pfanne', n=6)
    b = K.teil('ecke_stein', 'ecke', waende=['steinhaus', 'bruch'])                         # große Steine an der Ecke, lange und kurze im Wechsel (macht der Baukasten)
    y = 0.
    for i, h in enumerate((.30, .22, .27, .20, .31, .24, .28, .21, .29, .28)):
        quaderstein(b, -.33, .33, y + .008, y + h - .008, .034, 0, 'andesit', 110 + i, fase=.022, wild=.010); y += h

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'anden', 'wand', 'Plaster003', 2.1, hell=.90, qual=GUETE, relief=.5)                               # Kalkanstrich, farblos gestellt
        kachel(K, 'anden', 'lehm', ZIEGEL, 2.4, qual=GUETE)                                               # Lehmziegel: nackt im Dorf, unter abgeplatztem Putz in der Stadt
        kachel(K, 'anden', 'adobe', 'clay_plaster', 1.4, hell=.80, qual=GUETE, relief=.6)                            # Lehmputz, bekommt seine Farbe vom Haus
        kachel(K, 'anden', 'inka', INKA, 3.2, hell=.20, farbe=STEIN, qual=GUETE)
        kachel(K, 'anden', 'bruch', FELD, 2.4, hell=.145, farbe=BRUCH, qual=GUETE)
        kachel(K, 'anden', 'blech', 'worn_corrugated_iron', 1.8, hell=.34, farbe=(1.05, 1., .93), orm=True, qual=GUETE, grau=.85)          # verwittertes Wellblech, farblos: verzinkt, rostig oder rot gestrichen kommt aus dach.farben
        kachel(K, 'anden', 'dach', PFANNEN, 4.2, orm=True, qual=GUETE)             # Mönch und Nonne, krumme Reihen, einzelne Ziegel von Orange bis fast schwarz

        kachel(K, 'anden', 'stroh', STROH, 2.0, qual=GUETE)     # Ichugras der Puna in Büscheln, grau verwittert

    # ---------- Regeln ----------
    WEISS = ['#ffffff', '#fdfcf9', '#f7f6f2', '#fbfaf6', '#f3f1ec', '#ffffff', '#f8f4e8', '#f4ecd8', '#fcfbf8', '#f9f8f4']   # Kalkweiß (gemessen: Sättigung 1 bis 8 %), selten Creme
    GELB = WEISS[:6] + ['#f4ead0', '#dcb474']   # nur über dem Feldsteinfuß, der jüngeren Bauart, auch einmal Ocker
    BLAU = ['#2078e0', '#2a82ea', '#1d6dcc', '#3a8aea', '#2078e0', '#2a78d4', '#4c6f6b', '#5c8580', '#4a6e69', '#8fb8ea', '#7eaade', '#5a3a26', '#4a3020']   # Cusco: Kobaltblau, frisch und ausgeblichen, dazwischen grün und braun
    STEINF = ['#ffffff', '#f2eeea', '#e8e3de', '#faf0ea']
    ERDF = ['#a58d78', '#a07860', '#9a6e58', '#b0947c', '#8f7664', '#a9826a', '#b59a80', '#cf9a4c', '#d8a85c']   # Lehmputz: grau- bis rotbraun, dazu der Ocker von Ollantaytambo
    DACHF = ['#ffffff', '#f4ece4', '#dcd2c8', '#c4b8ae', '#fff0e2', '#d2c6ba', '#ece2d8', '#b2a69c']
    ZIEGELF = ['#ffffff', '#fff0e6', '#ffe2d2', '#f0e8e2', '#ffd9c4', '#e8dfd8', '#f6dccc']
    ZINK, STROHF = ['#ffffff', '#e4e8ea', '#d8b8a0', '#c98a68', '#f0ece4', '#b8694a', '#ccd4d8', '#dcc4ae'], ['#ffffff', '#efe6d4', '#dcd2c0', '#fff2dc']
    KALK = {'kachel': 'wand', 'mauer': 'lehm', 'abplatzen': .05, 'feucht': .6, 'algen': .08, 'flecken': .32, 'laufspuren': .7}
    K.regeln = {
        'feld': [2.6, 3.4], 'geschoss': 3.3, 'erdgeschoss': 3.5, 'rand': .6,
        # dreimal derselbe Kalkputz, jedes Mal über einem anderen Fuß: Sockel aus Inkastein, ganzes Erdgeschoss aus Inkastein, unregelmäßiger Feldstein
        'wand': {**KALK, 'name': 'kalk', 'gewicht': 1.6},
        'waende': [{**KALK, 'name': 'kalk_i', 'gewicht': .4, 'eg': 'inka'}, {**KALK, 'name': 'kalk_f', 'gewicht': 1.2, 'farben': GELB},
                   {'name': 'inka', 'kachel': 'inka', 'abplatzen': 0, 'feucht': .2, 'algen': .15, 'flecken': .3, 'nur': 'eg', 'farben': STEINF},
                   {'name': 'adobe', 'kachel': 'adobe', 'mauer': 'lehm', 'abplatzen': .3, 'feucht': .6, 'algen': .05, 'flecken': .7, 'nur': 'eg', 'farben': ERDF}],
        'brandwand': {'art': 'adobe', 'farbe': '#a58a6a'},
        'farben': {'wand': WEISS, 'akzent': BLAU},
        'dach': {'form': 'walm', 'ortgang': .2, 'neigung': 22, 'ueberstand': .62, 'kachel': 'dach', 'farbe': '#ffffff',
                 'farben': DACHF, 'unten': '#e6e1d6', 'rand': '#8a4a30', 'rinne': 0, 'flechten': .45, 'kamine': .9, 'gauben': {'anteil': .35, 'abstand': 14, 'hoch': 1}},
        'glas': {'spiegel': .55}, 'haus': {'breite': [7, 13], 'traufsprung': 1.0},
        'balkon': .65, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .35,
        'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.8}, 'hof': {'fenster': .5},
    }
    regeln_inka = {**K.regeln, 'wand': {**KALK, 'name': 'kalk_i', 'gewicht': 1, 'eg': 'inka'}, 'waende': [w for w in K.regeln['waende'] if w['name'] in ('inka', 'adobe')]}
    regeln_dorf = {
        'feld': [2.8, 4.0], 'geschoss': 2.5, 'erdgeschoss': 2.8, 'rand': .5,
        'wand': {'name': 'ziegel', 'kachel': 'lehm', 'abplatzen': 0, 'feucht': .5, 'algen': .04, 'flecken': .2, 'laufspuren': .35, 'gewicht': 1.8, 'bis': 2, 'farben': ZIEGELF},
        'waende': [{'name': 'huette', 'kachel': 'lehm', 'abplatzen': 0, 'feucht': .5, 'algen': .04, 'flecken': .2, 'laufspuren': .35, 'gewicht': .7, 'bis': 1, 'farben': ZIEGELF},   # nur die einstöckigen Lehmhäuser tragen noch Ichugras
                   {'name': 'adobe', 'kachel': 'adobe', 'mauer': 'lehm', 'abplatzen': .2, 'feucht': .6, 'algen': .04, 'flecken': .4, 'laufspuren': .6, 'gewicht': 1, 'bis': 3, 'farben': ERDF[:7]},
                   {**KALK, 'name': 'kalk_f', 'abplatzen': .08, 'flecken': .45, 'gewicht': .6, 'farben': WEISS[:7]},
                   {'name': 'steinhaus', 'kachel': 'bruch', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .3, 'gewicht': .9, 'bis': 1, 'farben': STEINF}],
        'farben': {'wand': ERDF, 'akzent': ['#2078e0', '#447873', '#5a3a22', '#4a86a8', '#7a2f24', '#4a4036', '#1d6dcc']},
        'dach': {'form': 'sattel', 'ortgang': .3, 'neigung': 28, 'ueberstand': .45, 'rinne': 0, 'kachel': 'blech', 'farbe': '#ffffff', 'farben': ZINK, 'raster': 0, 'unten': '#5a4a3a', 'rand': '#6a5644',
                 'kacheln': [{'kachel': 'stroh', 'gewicht': 1e6, 'dicke': .30, 'waende': ['huette', 'steinhaus'], 'farben': STROHF}],   # Hütten immer unter Ichugras, alles andere unter Blech
                 'kamine': .8, 'gauben': {'anteil': .3, 'abstand': 14, 'hoch': 1}},
        'glas': {'spiegel': .55}, 'haus': {'breite': [6, 10], 'traufsprung': .8},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1,
        'tueren': {'abstand': 8, 'mitte': .3, 'wand': 2.4}, 'hof': {'fenster': .3},
    }
    regeln_tal = {
        'feld': [2.8, 3.9], 'geschoss': 2.7, 'erdgeschoss': 3.0, 'rand': .5,
        'wand': {**regeln_dorf['wand'], 'gewicht': 1.4, 'eg': 'bruch', 'egAnteil': .35},
        'waende': [{**regeln_dorf['waende'][0], 'gewicht': .35}, {**regeln_dorf['waende'][1], 'gewicht': 1.1, 'farben': ERDF, 'eg': 'bruch', 'egAnteil': .35}, {**regeln_dorf['waende'][2], 'name': 'kalk_f', 'gewicht': 1.0}, {**regeln_dorf['waende'][2], 'name': 'kalk_i', 'gewicht': .55, 'eg': 'inka'},
                   {'name': 'inka', 'kachel': 'inka', 'abplatzen': 0, 'feucht': .2, 'algen': .2, 'flecken': .3, 'nur': 'eg', 'farben': STEINF},
                   {'name': 'bruch', 'kachel': 'bruch', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .3, 'nur': 'eg', 'farben': STEINF}],
        'farben': {'wand': ERDF, 'akzent': ['#2078e0', '#1d6dcc', '#5a3a22', '#4a3020', '#3e6c69', '#3a8aea', '#6a2a1e']},
        'dach': {'form': 'sattel', 'ortgang': .3, 'neigung': 28, 'ueberstand': .45, 'rinne': 0, 'flechten': .45, 'rand': '#6a5644', 'kachel': 'dach', 'farbe': '#ffffff', 'farben': DACHF, 'kamine': .7, 'gauben': {'anteil': .35, 'abstand': 14, 'hoch': 1},
                 'kacheln': [{'kachel': 'blech', 'gewicht': .35, 'waende': ['ziegel', 'adobe'], 'farben': ZINK}, {'kachel': 'stroh', 'gewicht': 1e6, 'dicke': .30, 'waende': ['huette'], 'farben': STROHF}]},
        'glas': {'spiegel': .55}, 'haus': {'breite': [7, 12], 'traufsprung': .9},
        'balkon': .3, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .2,
        'tueren': {'abstand': 9, 'mitte': .3, 'wand': 2.6}, 'hof': {'fenster': .3},
    }
    regeln_mauer = {
        'feld': [3.6, 5.5], 'geschoss': 2.4, 'erdgeschoss': 2.4, 'rand': 1.2,
        'wand': {'name': 'inka', 'kachel': 'inka', 'abplatzen': 0, 'feucht': .3, 'algen': .3, 'flecken': .35, 'gewicht': 1},
        'waende': [{'name': 'bruch', 'kachel': 'bruch', 'abplatzen': 0, 'feucht': .3, 'algen': .35, 'flecken': .4, 'gewicht': 1.4}],
        'farben': {'wand': STEINF, 'akzent': ['#4a3020']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'bruch', 'farbe': '#d8d2c4', 'kamine': 0, 'attika': .05},
        'haus': {'breite': [14, 30], 'traufsprung': 0},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 1, 'symmetrie': 0,
        'tueren': {'abstand': 999, 'mitte': 0, 'wand': 99}, 'hof': {'fenster': .2},
    }
    LUKE = T('og_d_zu', rolle='eg', art='fenster', sitz=1.2, familie=None, gewicht=1.6)   # dieselbe Luke mit geschlossenem Laden zu ebener Erde
    WEBER, HANDWERK, GAST = namen('tejidos', 'alpaca', 'lanas', 'mantas'), namen('artesania', 'ceramica', 'sombreros', 'recuerdos'), namen('picanteria', 'restaurante', 'comedor', 'cafe')
    STADTN = [*WEBER, *HANDWERK, *namen('bodega', 'abarrotes', 'frutas', 'viveres'), *namen('panaderia', 'pasteleria', 'horno'), *GAST]
    DORFN = [*namen('d_tienda', 'd_abarrotes', 'd_bodega', 'd_frutas'), *namen('d_panaderia', 'd_casero', 'd_horno'), *namen('d_chicheria', 'd_picanteria', 'd_comedor')]
    for q, n_ in ((ZIEGEL, 'clay_block_wall (Lehm der gerechneten Lehmziegel)'), (INKA, 'Rock050 (Fels der gerechneten Inkamauer)'), (FELD, 'Rock050 (Fels der gerechneten Feldsteine)'), (STROH, 'Ichugras (gerechnet, ohne Aufnahme)'), (SI, 'Rock050 (Fels der Sockelstücke aus Inkastein)'), (SF, 'Rock050 (Fels der Sockelstücke aus Feldstein)'), (PFANNEN, 'clay_roof_tiles_02 (heller und blasser)')):
        K.quellen[q]['id'] = n_
    ECKEN['ecke_stein'] = .30
    STUECK = lambda name, **kw: [T('%s_%d' % (name, k + 1), **kw) for k in range(STUECKE)]
    TIEF_ = lambda name, waende, gruppe: [T('sockeltief_%s_%d' % (name, k + 1), waende=waende, gruppe=gruppe) for k in range(3)]
    STADT = [
        T('og_a'), T('og_zu'), T('og_reja'), T('og_tuer'), T('og_tuer_zu'), T('og_balkon'), T('lauf_balkon'), T('ende_balkon'), T('og_gang_a'), T('og_gang_b'),
        T('eg_tuer'), T('eg_portal'), T('eg_trapez', gewicht=1.2), T('eg_fenster'), T('eg_reja'), T('eg_laden'), T('eg_laden_b'), T('eg_laden_c'), T('eg_laden_d'), T('eg_laden_e'), T('eg_zu'), T('sims', ecke=.08), *STUECK('sockel_inka'), *STUECK('sockel_feld'), *TIEF_('inka', ['kalk'], 'inka'), *TIEF_('feld', ['kalk_f'], 'feld'), T('lauf_putzrand'), *STADTN,
        T('dach_toro'), T('dach_kamin'), T('dach_flick', gewicht=.9), T('anbau_laterne'), T('anbau_toepfe')]
    abschluss(K, vorschau, [['eg_tuer', 'eg_fenster', 'eg_portal', 'eg_laden', 'eg_trapez', 'eg_zu', 'eg_reja', 'eg_laden_b', 'eg_laden_c', 'eg_laden_d', 'eg_laden_e'], ['eg_d_tuer', 'eg_d_fenster', 'eg_d_tor', 'eg_d_blech', 'eg_d_tuer_b', 'eg_d_laden', 'eg_d_laden_b', 'eg_d_laden_c', 'eg_d_laden_d', 'dach_kamin', 'lauf_balkon', 'eg_nische'],
                            ['og_a', 'og_tuer', 'og_balkon', 'og_reja', 'og_zu', 'og_tuer_zu', 'og_d_a', 'og_d_zu', 'og_nische', 'og_gang_a']], (.90, .89, .86), (.042, .138, .62), 3.0, [
        ('anden', STADT, K.regeln, ['wand', 'lehm', 'adobe', 'inka', 'dach']),
        ('anden_inka', [q for q in STADT if not q[0].startswith('sockel')], regeln_inka, ['wand', 'lehm', 'adobe', 'inka', 'dach']),
        ('anden_dorf', [
            T('og_d_a'), T('og_d_zu'), T('eg_d_tuer'), T('eg_d_tuer_b'), T('eg_d_blech'), T('eg_d_fenster'), LUKE, T('eg_d_laden', gewicht=.5), T('eg_d_laden_b', gewicht=.3), T('eg_d_laden_c', gewicht=.35), T('eg_d_laden_d', gewicht=.4), *DORFN, *namen('d_tejidos', 'd_alpaca', 'd_lanas'), T('eg_d_tor'), T('sims_d', ecke=.11), T('sims_stroh', ecke=.11), *STUECK('sockel_lehm'), *STUECK('sockel_feld'), *TIEF_('feld', ['ziegel', 'adobe', 'huette'], 'lehm'), T('ecke_stein', waende=['steinhaus']),
            T('dach_steine'), T('dach_toro'), T('dach_kamin', gewicht=.5), T('anbau_chicha'), T('anbau_holz'), T('anbau_adobes'), T('anbau_toepfe', anteil=.05)], regeln_dorf, ['adobe', 'lehm', 'wand', 'bruch', 'blech', 'stroh']),
        ('anden_tal', [
            T('og_d_a'), T('og_d_zu'), T('og_balkon'), T('eg_d_tuer'), T('eg_d_tuer_b'), T('eg_trapez', gewicht=1.4), T('eg_d_fenster'), LUKE, T('eg_d_tor'), T('eg_d_laden', gewicht=.5), T('eg_d_laden_b', gewicht=.35), T('eg_d_laden_c', gewicht=.4), T('eg_laden', gewicht=.5), T('eg_laden_b', gewicht=.5), T('eg_laden_e', gewicht=.35), *DORFN, *WEBER, *HANDWERK, *GAST,
            T('sims_d', ecke=.11), T('sims_stroh', ecke=.11), *STUECK('sockel_lehm'), *STUECK('sockel_feld'), *TIEF_('feld', ['ziegel', 'adobe', 'huette'], 'lehm'), T('lauf_putzrand'), T('anbau_chicha'), T('dach_toro'), T('dach_kamin', gewicht=1.5), T('dach_flick'), T('anbau_holz', anteil=.08), T('anbau_adobes', anteil=.04), T('anbau_toepfe', anteil=.08)], regeln_tal, ['lehm', 'adobe', 'wand', 'inka', 'bruch', 'dach', 'blech', 'stroh']),
        ('anden_mauer', [T('og_nische'), T('eg_nische'), T('krone_inka'), T('krone_platten'), T('krone_lehm'), T('krone_ziegel'), T('ecke_stein', waende=['bruch'])], regeln_mauer, ['inka', 'bruch']),
    ], gemeinsam=True, schlank=82)


anden(a[1], a[2] if len(a) > 2 else None)
