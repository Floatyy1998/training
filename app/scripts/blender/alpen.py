# Bausatz Alpen: Bauernhäuser und Chalets bis drei Geschosse (Holz über Putz oder Bruchstein, Balkone mit Balkontüren und Geranien, flache weite Satteldächer mit Pfettenköpfen,
# Schneefang oder Schwersteinen) und das Tiroler Stadthaus (heller Putz, gemalte Fensterrahmen, Eckquader, Erker). Werkzeug und viele Stoffe kommen aus mitteleuropa.py.
# Aufruf: blender -b --factory-startup -P alpen.py -- <Texturensammlung> <Ausgabeordner>; RAMPE_PROBE, RAMPE_NUR, RAMPE_REGELN, RAMPE_SCHNELL wie dort beschrieben
import bpy, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mitteleuropa as M
from mitteleuropa import RE, nah, stange, balken_schraeg, geranien, verbund, auslage, schild, tafel, brettwand, bank, laden, tuergriff, leuchte, standrohr, schuessel, stufe, ringsum, hausnummern, tuerlaibung, platte, kranz, kachel, spielart, fertigen, pruefen, neuer_bausatz, stoffe, REIHE, PROBE, REGELN, RUSS
from rampe import argumente, bogen

K = None
R = math.radians
NEIG, UE, OG = 22, 1.1, 1.2                # Dachneigung, Überstand an der Traufe und am Giebel: Pfetten, Sparren, Rinne und Schneefang sind dafür gebaut
NST, UST = 30, .75                         # dasselbe am Stadthaus
DICK = .14                                 # Dachstärke: das Haussystem zeichnet Stirnbrett, Untersicht und Rinne; die Untersicht beginnt genau auf der Wandkrone
TAN = math.tan(R(NEIG))
M.NEIG, M.TAN, M.SIN, M.COS = NEIG, TAN, math.sin(R(NEIG)), math.cos(R(NEIG))
GG, GE = 2.8, 3.2                          # Geschoss und Erdgeschoss: Fenster enden unter 2,18 m, Türen und Läden unter 2,5 m
WORTE = [['SPORT', 'BÄCKEREI', 'CAFÉ', 'GASTHOF', 'SKIVERLEIH', 'METZGEREI', 'APOTHEKE', 'BAR'], ['HOTEL', 'WEINSTUBE', 'SOUVENIRS', 'RESTAURANT', '5', '14', '21', '9'], ['3', '7', '11', '16', '23', '2', '28', '34']]
LAND = ['holz', 'block', 'putz', 'stein']  # Fensterfamilien der Bauernhäuser
STADTF = ['stadt', 'stadt2', 'stadt3', 'handel_s', 'handel_p']   # Stadthäuser: gemalte Rahmen, Läden, schlichte Fasche; handel_*: Geschäftshäuser mit Läden über die ganze Front


# ==================== Materialien ====================
def quer(name, tex, breite, hell=None, farbe=None, schmutz=.5, var=.1, streifen=.2, kante=.006, relief=1., dichte=1., zahn=0., achse='x'):
    """Holz mit liegender Faser (Balken, Bretter, Handläufe): das Foto wird so aufgelegt, dass seine Fasern an der Wand entlang laufen (achse 'x')
    oder aus der Wand heraus (achse 'z', Kragbalken). zahn: Breite der Zähne eines geschnitzten Zahnfrieses"""
    k = K._neu(name, None, dichte)
    ort = k.vek(k.math('DIVIDE', k.plus(k.y, k.z), breite), k.math('DIVIDE', k.x, breite), 0.) if achse == 'x' else k.vek(k.math('DIVIDE', k.plus(k.x, k.y), breite), k.math('DIVIDE', k.z, breite), 0.)

    def bild(karte, daten=False):
        t = k.n('ShaderNodeTexImage')
        t.image = bpy.data.images.load(K._tex(tex, karte), check_existing=True)
        if daten:
            t.image.colorspace_settings.name = 'Non-Color'
        k.setze(t.inputs[0], ort)
        return t.outputs[0]
    c = bild('color')
    if hell:
        c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
    if farbe:
        c = k.farbmal(c, farbe)
    r = k.grau(bild('rough', True)) if K._tex(tex, 'rough') else .85
    kerbe = None
    if zahn:
        kerbe = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, zahn * 2)), .5)), .22, .27, 1, 0)   # 1 in der Kerbe
        c = k.farbmal(c, k.vek(*[k.spanne(kerbe, 0, 1, 1., .32)] * 3))
    c, r, nrm = K._altern(k, c, r, schmutz, var, streifen, 0, RUSS, kante, 0, None)
    if kerbe is not None:
        nrm = k.relief(k.math('SUBTRACT', 1., kerbe), 1., .02, nrm)
    if K._tex(tex, 'disp') and relief:
        nrm = k.relief(k.grau(bild('disp', True)), relief, .012, nrm)
    k.fertig(c, r, nrm)


def bruestung(name, tex, breite, teilung=.145, mitte=.46, farbe=None, muster='raute'):
    """Balkonbrüstung aus stehenden Brettern mit Ausschnitten an den Fugen: Rauten und Löcher (Tirol) oder lange Schlitze mit Loch darüber (Berner Oberland, Savoyen).
    Gezählt wird entlang x + z: so passt das Muster auch auf die Stirnseiten"""
    k = K._neu(name, None, .9)
    s = k.plus(k.x, k.z)
    c = k.bild(K._tex(tex, 'color'), breite)
    if farbe:
        c = k.farbmal(c, farbe)
    r = k.grau(k.bild(K._tex(tex, 'rough'), breite, True))
    dj = k.mal(k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', s, teilung)), .5))), teilung)   # Abstand zur nächsten Fuge in Metern
    dy = k.math('ABSOLUTE', k.math('SUBTRACT', k.y, mitte))
    if muster == 'raute':
        raute = k.spanne(k.plus(k.math('DIVIDE', dj, .034), k.math('DIVIDE', dy, .10)), .92, 1.0, 1, 0)
        punkt = k.spanne(k.math('SQRT', k.plus(k.math('POWER', dj, 2.), k.math('POWER', k.math('SUBTRACT', dy, .21), 2.))), .019, .023, 1, 0)
    elif muster == 'latte':
        raute, punkt = k.mal(k.spanne(dj, .017, .020, 1, 0), k.mal(k.spanne(k.y, .075, .08), k.spanne(k.y, .90, .895))), k.mal(dj, 0.)
    else:
        yo = k.math('SUBTRACT', k.y, mitte - .06)
        raute = k.mal(k.spanne(dj, .011, .014, 1, 0), k.spanne(k.math('ABSOLUTE', yo), .19, .205, 1, 0))
        punkt = k.spanne(k.math('SQRT', k.plus(k.math('POWER', dj, 2.), k.math('POWER', k.math('SUBTRACT', yo, .30), 2.))), .028, .032, 1, 0)
    fuge = k.spanne(dj, .002, .005, 1, 0)
    loch = k.math('MAXIMUM', raute, punkt)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D')
    k.setze(w.inputs['W'], k.math('FLOOR', k.math('DIVIDE', s, teilung)))
    c = k.farbmal(c, k.vek(*[k.spanne(w.outputs['Value'], 0, 1, .80, 1.14)] * 3))
    c = k.mix(loch, k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, 1., .3)] * 3)), (.012, .010, .008))
    c, r, nrm = K._altern(k, c, r, .5, .1, .35, 0, RUSS, .004, 0, None)
    nrm = k.relief(k.math('SUBTRACT', 1., k.math('MAXIMUM', loch, k.mal(fuge, .5))), 1., .012, nrm)
    nrm = k.relief(k.grau(k.bild(K._tex(tex, 'disp'), breite, True)), .8, .01, nrm)
    k.fertig(c, r, nrm)


HX, HZT, HY1 = .80, .42, .72                     # halbe Breite, Tiefe und Höhe des Holzstoßes


def scheitplan(saat=5):
    """Stirnseite eines Holzstoßes, von Hand geschichtet: jedes Scheit fällt an der tiefsten Stelle auf die schon liegenden. Meist Viertel und Sechstel dicker Stämme, dazu Hälften und dünne Rundlinge,
    jedes anders groß und anders gedreht. Je Scheit (Vieleck für das vorstehende Stück, Mitte des Stamms, Halbmesser, Spaltflächen als Richtungen, Vorstand).
    Bild und vorstehende Scheite entstehen beide hieraus und passen darum genau aufeinander"""
    rnd = random.Random(saat); u = rnd.uniform; aus, unten, g, dx, luft = [], .06, .0022, .003, .003
    xa, xe = -HX + .011, HX - .011; n = int((xe - xa) / dx) + 1; sky = [unten + .006] * n; D = math.radians

    def vieleck(c, R, hp, r, m=1):
        A = math.acos(g / R) - .02
        if not hp:
            k = (8 if m == 1 else 30); return [(c[0] + r * math.cos(i * 2 * math.pi / k), c[1] + r * math.sin(i * 2 * math.pi / k)) for i in range(k)]
        if len(hp) == 1:
            k = 5 * m; return [(c[0] + r * math.cos(hp[0] - A + 2 * A * i / k), c[1] + r * math.sin(hp[0] - A + 2 * A * i / k)) for i in range(k + 1)]
        a0, a1 = hp[1] - A, hp[0] + A; k = 3 * m
        return [(c[0] + g * (math.cos(hp[0]) + math.cos(hp[1])), c[1] + g * (math.sin(hp[0]) + math.sin(hp[1])))] + [(c[0] + r * math.cos(a0 + (a1 - a0) * i / k), c[1] + r * math.sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]

    def spalten(P):
        """Je Spalte des Rasters die Unter- und Oberkante des Vielecks"""
        x0, x1 = min(p[0] for p in P), max(p[0] for p in P); out = []
        for i in range(max(0, math.floor((x0 - xa) / dx)), min(n - 1, math.ceil((x1 - xa) / dx)) + 1):                          # auch die Spalte knapp neben dem Rand: sonst bliebe dort ein Streifen unbemerkt
            x = min(max(xa + i * dx, x0 + 1e-7), x1 - 1e-7); ys = [ay + (by - ay) * (x - ax) / (bx - ax) for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]) if (ax - x) * (bx - x) <= 0 and ax != bx]
            if ys:
                out.append((i, min(ys), max(ys)))
        return out

    def stueck():
        art = rnd.choices((0, 1, 2, 3), (.52, .14, .16, .18))[0]; w = u(0, 2 * math.pi)
        if art == 0:                                                                                 # Viertel
            return u(.082, .125), [w, w + math.pi / 2]
        if art == 1:                                                                                 # Sechstel eines dicken Stamms
            return u(.105, .135), [w, w + 2 * math.pi / 3]
        if art == 2:                                                                                 # Hälfte
            return u(.056, .082), [w]
        return u(.028, .056), []                                                                     # dünner Rundling

    for _ in range(400):
        tief = min(sky)
        if tief > HY1 - .055:
            break
        best = None
        for v in range(160):                                                                          # viele Scheite an vielen Stellen probiert: es bleibt das, unter dem am wenigsten Luft bleibt und das am tiefsten liegt
            R, hp = stueck(); P = vieleck((0, 0), R, hp, R + luft, 3); lo = min(P, key=lambda p: p[1])
            i = rnd.choice([k for k in range(n) if sky[k] <= tief + (.004 if v < 80 else .05)])
            sx = xa + i * dx - lo[0] + u(-.02, .02); sx = min(max(sx, xa - min(p[0] for p in P)), xe - max(p[0] for p in P))
            S = spalten([(x + sx, y) for x, y in P])
            if not S:
                continue
            sy = max(sky[k] - a for k, a, b in S); oben = max(b for k, a, b in S) + sy
            if oben > HY1 - .010:
                continue
            fl = sum(b - a for k, a, b in S); wert = sum(a + sy - sky[k] for k, a, b in S) / fl + 4. * (sum((a + b) / 2 * (b - a) for k, a, b in S) / fl + sy - tief)
            if best is None or wert < best[0]:
                best = (wert, R, hp, sx, sy, S)
        if best is None:                                                                             # bis unter das Brett passt nichts mehr
            for k in range(n):
                if sky[k] <= tief + .004:
                    sky[k] = HY1
            continue
        wert, R, hp, sx, sy, S = best; c = (sx, sy)
        for k, a, b in S:
            sky[k] = max(sky[k], b + sy)
        q = vieleck(c, R, hp, R - .003)
        frei = all(-HX + .01 < x < HX - .01 and unten + .008 < y < HY1 - .012 for x, y in q)
        aus.append((q, c, R, [(math.cos(a), math.sin(a)) for a in hp], u(.014, .055) if frei and rnd.random() < .34 else 0))
    return aus


def scheitbild(plan, ppm=420):
    """Bild dazu: Kernholz und heller Splint, Jahresringe um die Stammmitte, Trockenrisse, Rinde am runden Rand, dunkle Tiefe dazwischen. Linear, Zeile 0 unten"""
    import numpy as np
    w, h = round(2 * HX * ppm), round((HY1 - .06) * ppm); X, Y = np.meshgrid(-HX + (np.arange(w) + .5) / ppm, .06 + (np.arange(h) + .5) / ppm)
    z = np.random.default_rng(3); rnd = random.Random(9)

    def wolke(f, g=3):                                                                              # weiches Rauschen von 0 bis 1
        s = np.zeros((h, w))
        for o in range(g):
            n = max(2, round(2 * HX * f * 2 ** o)); m = max(2, round(.66 * f * 2 ** o)); r = z.random((m + 2, n + 2)); u, v = np.linspace(0, n, w), np.linspace(0, m, h); i, j = u.astype(int), v.astype(int); a, b = u - i, (v - j)[:, None]
            a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); s += .5 ** (o + 1) * ((r[j][:, i] * (1 - a) + r[j][:, i + 1] * a) * (1 - b) + (r[j + 1][:, i] * (1 - a) + r[j + 1][:, i + 1] * a) * b)
        return s / (1 - .5 ** g)
    fein, grob, faser = wolke(60), wolke(7), wolke(160, 2)
    bild = (np.array([.020, .014, .009]) * (.5 + grob)[:, :, None])                                 # Tiefe des Stoßes: fast schwarz, etwas Holz schimmert durch
    for q, c, R, hp, vor in plan:
        i0, i1 = max(0, int((c[0] - R + HX) * ppm) - 1), min(w, int((c[0] + R + HX) * ppm) + 2); j0, j1 = max(0, int((c[1] - R - .06) * ppm) - 1), min(h, int((c[1] + R - .06) * ppm) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        sl = (slice(j0, j1), slice(i0, i1)); px, py = X[sl] - c[0], Y[sl] - c[1]; r = np.hypot(px, py); rund = R - r - .004 * (grob[sl] - .5) * 2; d = rund
        for nx, ny in hp:
            d = np.minimum(d, px * nx + py * ny - .0022)
        M = d > 0
        if not M.any():
            continue
        r2 = r * (1 + .12 * (grob[sl] - .5)) + .003 * (fein[sl] - .5); a = np.arctan2(py, px)
        alt = rnd.random() ** 1.5; hell = rnd.uniform(.80, 1.18); warm = rnd.uniform(-.025, .03)
        splint = np.array([.56 + warm, .40, .215 - warm]) * (1 - alt) + np.array([.31, .275, .235]) * alt                    # frisch gespalten bis vergraut
        kern = np.array([.36 + warm, .185, .085]) * (1 - .6 * alt) + np.array([.24, .20, .17]) * .6 * alt                     # rotbrauner Kern der Lärche
        k = np.clip((R * rnd.uniform(.50, .66) - r2) / .008, 0, 1)[:, :, None]; o = (splint * (1 - k) + kern * k) * hell
        ring = .5 + .5 * np.cos(r2 * 2 * math.pi / rnd.uniform(.009, .013)); o = o * (1 - (.26 - .08 * alt) * ring ** 2)[:, :, None]
        riss = np.zeros(r.shape)
        for _ in range(rnd.randint(1, 4)):                                                       # Trockenrisse laufen von der Mitte nach außen
            w0 = rnd.uniform(-math.pi, math.pi); br = rnd.uniform(.0016, .0030); von, bis = sorted((rnd.uniform(0, .4) * R, rnd.uniform(.5, 1.0) * R)); dw = np.abs(np.angle(np.exp(1j * (a - w0 - .25 * (fein[sl] - .5))))) * r
            riss = np.maximum(riss, np.clip(1.5 - dw / br, 0, 1) * (r > von) * (r < bis))
        o = o * (1 - .75 * riss)[:, :, None] * (.80 + .40 * faser[sl])[:, :, None] * (.84 + .32 * grob[sl])[:, :, None]
        rinde = np.clip((.0075 + .003 * (fein[sl] - .5) - rund) / .002, 0, 1)[:, :, None]
        o = o * (1 - rinde) + np.array([.075, .050, .034]) * (.55 + .9 * fein[sl])[:, :, None] * rinde
        kante = np.clip(d / .0022, 0, 1)[:, :, None]; tief = (.74 + .26 * np.clip(d / .009, 0, 1) ** .6)[:, :, None]
        o = o * tief * kante + bild[sl] * (1 - kante); bild[sl] = np.where(M[:, :, None], o, bild[sl])
    return bild


def scheite(name):
    """Stirnseite des Holzstoßes mit dem Bild aus scheitbild(), nach der Lage im Teil gelegt: vorstehende Scheite zeigen genau ihr Stück davon"""
    k = K._neu(name, None, 2.4); pf = os.path.join(os.path.dirname(M.WAREN['brot']), 'scheite.png')
    if not (M.PROBE or M.REGELN):
        import struct, zlib
        import numpy as np
        b = scheitbild(scheitplan()); h, w = b.shape[:2]; b = np.clip(b[::-1], 0, 1); b = (np.where(b < .0031308, b * 12.92, 1.055 * b ** (1 / 2.4) - .055) * 255).astype(np.uint8)
        stueck = lambda n, x: struct.pack('>I', len(x)) + n + x + struct.pack('>I', zlib.crc32(n + x))
        with open(pf, 'wb') as d:
            d.write(b'\x89PNG\r\n\x1a\n' + stueck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + stueck(b'IDAT', zlib.compress(b''.join(b'\0' + z.tobytes() for z in b))) + stueck(b'IEND', b''))
    if not os.path.exists(pf):
        return k.fertig((.27, .19, .12), .85, None)
    t = k.n('ShaderNodeTexImage', extension='EXTEND'); t.image = bpy.data.images.load(pf, check_existing=True)
    k.setze(t.inputs[0], k.vek(k.spanne(k.x, -HX, HX, 0., 1.), k.spanne(k.y, .06, HY1, 0., 1.), 0.))
    k.fertig(t.outputs[0], .85, k.relief(k.grau(t.outputs[0]), .7, .008))


def stapelseite(name):
    """Seite eines Holzstoßes: Scheite der Länge nach übereinander, Rinde und Spaltholz im Wechsel"""
    k = K._neu(name, None, .7)
    lage = k.math('DIVIDE', k.plus(k.y, k.mal(k.rauschen(3., 1, versatz=8.), .03)), .095)
    f = k.math('SUBTRACT', k.mal(k.math('FRACT', lage), 2.), 1.)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D')
    k.setze(w.inputs['W'], k.math('FLOOR', lage))
    c = k.mix(k.spanne(w.outputs['Value'], .45, .55), (.13, .085, .055), (.36, .24, .13))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(40, 3, sz=.08), .2, .8, .65, 1.2)] * 3))
    rund = k.math('SUBTRACT', 1., k.math('POWER', k.math('ABSOLUTE', f), 2.5))
    c = k.farbmal(c, k.vek(*[k.spanne(rund, 0, .5, .12, 1.)] * 3))
    k.fertig(c, .88, k.relief(rund, 1., .035))


def rautentuer(name):
    """Tiroler Haustür: Bretter in ineinandergestellten Rauten, ringsum ein Rahmen"""
    k = K._neu(name, None, .8)
    c = k.farbmal(k.bild(K._tex('Wood051', 'color'), .8), (1.35, .98, .66))
    d = k.plus(k.math('DIVIDE', k.math('ABSOLUTE', k.x), .40), k.math('DIVIDE', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, 1.02)), .84))
    e = k.mal(d, 5.)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); k.setze(w.inputs['W'], k.math('FLOOR', e))
    innen = k.mal(k.spanne(k.math('ABSOLUTE', k.x), .395, .40, 1, 0), k.mal(k.spanne(k.y, .13, .135), k.spanne(k.y, 1.91, 1.905)))
    c = k.farbmal(c, k.vek(*[k.spanne(w.outputs['Value'], 0, 1, .74, 1.16)] * 3))
    fuge = k.math('MAXIMUM', k.mal(innen, k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', e), .5)), .455, .485)), k.math('MAXIMUM', k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('ABSOLUTE', k.x), .40)), .003, .008, 1, 0), k.mal(innen, k.spanne(k.math('ABSOLUTE', k.x), .003, .007, 1, 0))))
    c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, 1., .30)] * 3))
    c, r, nrm = K._altern(k, c, .55, .5, .08, .2, 0, RUSS, .004, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), 1., .008, nrm))


def emblem(name, cy=2.24, cz=.52, r=.17):
    """Wirtshausschild: runde grüne Tafel mit goldenem Rand und goldenem Edelweiß; liest y und z, also auf beiden Seiten gleich"""
    k = K._neu(name, None, 1.3)
    y, z = k.math('SUBTRACT', k.y, cy), k.math('SUBTRACT', k.z, cz)
    d = k.math('DIVIDE', k.math('SQRT', k.plus(k.mal(y, y), k.mal(z, z))), r)
    w = k.math('ARCTAN2', y, z)
    blatt = k.plus(.24, k.mal(k.math('POWER', k.math('ABSOLUTE', k.math('COSINE', k.mal(w, 4.))), .8), .38))
    stern = k.spanne(k.math('SUBTRACT', d, blatt), -.01, .015, 1, 0)
    c = k.mix(stern, (.022, .070, .038), (.80, .74, .58))
    c = k.mix(k.spanne(d, .17, .19, 1, 0), c, (.72, .50, .12))
    c = k.mix(k.spanne(d, .84, .86), c, (.70, .50, .16))
    k.fertig(c, .42, None)


# ==================== Formen ====================
def brettladen(b, x0, x1, y0, y1, z0, steigt=True, d=.03):
    """Fensterladen aus Brettern in der Akzentfarbe mit weißem Schrägband (rot-weiß in Tirol, grün-weiß in Bayern und der Steiermark)"""
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'brettl', ohne='hv')
    e = .001                               # die Schauseite sitzt ein Haar im Rand: teilt sie Punkte mit ihm, ohne Kanten zu teilen, backt Blender verbogene Schatten hinein
    xa, xb, z, h, s = x0 + e, x1 - e, z0 + d, y1 - y0, .19
    ya, yb = (y0 + h * .30, y0 + h * .52) if steigt else (y0 + h * .52, y0 + h * .30)
    b.viereck((xa, y0 + e, z), (xb, y0 + e, z), (xb, yb, z), (xa, ya, z), 'brettl')
    b.viereck((xa, ya, z), (xb, yb, z), (xb, yb + s, z), (xa, ya + s, z), 'rahmen')
    b.viereck((xa, ya + s, z), (xb, yb + s, z), (xb, y1 - e, z), (xa, y1 - e, z), 'brettl')


def futter(b, L, mat='rahmen', tief=.09, breit=.09, vor=.024):
    """Futterbretter um ein Fenster in der Holzwand: stehen vor der Wand und laufen in die Öffnung"""
    b.zug([(breit, 0), (breit, vor), (0, vor), (0, -tief)], L, mat)


def holzbank(b, x0, x1, y=0., z=0.):
    b.profil([(z, y - .10), (z + .075, y - .10), (z + .09, y - .075), (z + .09, y - .012), (z, y + .012)], x0, x1, 'balken', enden=True)


def strichrand(b, aussen, innen, z, mat='malrand'):
    """Gemalter Strich als Rand NEBEN der Fläche, auf derselben Höhe: läge er darunter, würde er beim Backen im Spalt verschattet und schwarz"""
    (x0, y0, x1, y1), (a0, c0, a1, c1) = aussen, innen
    for q in ((x0, y0, x1, c0), (x0, c1, x1, y1), (x0, c0, a0, c1), (a1, c0, x1, c1)):
        if q[2] - q[0] > .001 and q[3] - q[1] > .001:
            RE(b, *q, z, mat)


def faschen(b, L, w=.11, tief=.17, strich=True):
    """Gemalter Fensterrahmen auf dem Putz: Band in hellem Ocker, dunkler Strich darum, gekalkte Laibung"""
    b.zug([(w, .008), (0, .008)], L, 'malerei')
    if strich:
        b.zug([(w + .022, .008), (w, .008)], L, 'malrand')
    b.zug([(0, .008), (0, -tief)], L, 'kalk')


def vieleck(b, pkt, z, mat):
    b.flaeche([(x, y, z) for x, y in pkt], mat)


def malgiebel(b, hw, y, h, unten=False):
    """Gemalter geschweifter Giebel über (oder gespiegelt als Kartusche unter) einem Fenster: Lüftlmalerei in Ocker mit dunklem Umriss"""
    form = [(1., 0), (1.04, .16), (.92, .34), (.74, .36), (.62, .52), (.46, .54), (.36, .70), (.22, .92), (0, 1.)]
    v = -1 if unten else 1
    z = .013
    innen = [(px * hw, y + v * py * h) for px, py in form]
    U, d = [(0., 0.)] + [(px * hw, py * h) for px, py in form], .017                                          # Strich: überall gleich breit nach außen versetzt, auch in den Kehlen
    N = [(e[1] - a[1], a[0] - e[0]) for a, e in zip(U, U[1:])]
    N = [(nx / math.hypot(nx, ny), ny / math.hypot(nx, ny)) for nx, ny in N]
    N = [(-N[0][0], N[0][1]), *N, (-N[-1][0], N[-1][1])]                                                       # an der Mittelachse stößt das Spiegelbild an
    aussen = []
    for (px, py), (ax, ay), (cx, cy) in zip(U, N, N[1:]):
        g = min(d / max(1 + ax * cx + ay * cy, .2), 1.6 * d)
        aussen.append((px + (ax + cx) * g, y + v * (py + (ay + cy) * g)))
    for s in (-1, 1):
        q = [(0, y)] + [(s * px, py) for px, py in innen]
        vieleck(b, q if s * v > 0 else q[::-1], z, 'malerei')
        rand_i, rand_a = [(0, y), *innen], aussen                                     # Strich als Rand daneben, nicht darunter (siehe strichrand)
        for i in range(len(rand_i) - 1):
            q = [(s * px, py) for px, py in (rand_i[i], rand_a[i], rand_a[i + 1], rand_i[i + 1])]
            vieleck(b, q if s * v > 0 else q[::-1], z, 'malrand')
    ring = lambda r: [(r * math.cos(R(45 * i)), y + v * h * .45 + r * math.sin(R(45 * i))) for i in range(8)]
    a, c = ring(.055), ring(.038)                                                                             # Kugel in der Mitte
    for i in range(8):
        j = (i + 1) % 8
        vieleck(b, [c[i], a[i], a[j], c[j]], z + .005, 'malrand')
    vieleck(b, c, z + .005, 'kalk')


def findling(b, x, y, z, r, rnd, mat='findling'):
    """Schwerstein: flacher runder Brocken aus zwei unruhigen Ringen"""
    n = 7
    ring = lambda q, h: [(x + r * q * rnd.uniform(.82, 1.12) * math.cos(2 * math.pi * i / n), y + r * h * rnd.uniform(.9, 1.1), z - r * q * .8 * rnd.uniform(.82, 1.12) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    u, m = ring(1., -.25), ring(.92, .38)
    o = (x, y + r * .72, z)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(u[i], u[j], m[j], m[i], mat)
        b.flaeche([m[i], m[j], o], mat)


def dreht(b, ab, winkel, cx, cz):
    """Dreht alles ab Punkt `ab` um eine senkrechte Achse bei (cx, cz)"""
    c, s = math.cos(winkel), math.sin(winkel)
    b.v[ab:] = [(cx + (x - cx) * c + (z - cz) * s, y, cz - (x - cx) * s + (z - cz) * c) for x, y, z in b.v[ab:]]


def hoelzer(brot=(-1., .50, .205, 1.94), gast=(-.65, .50, .65, 1.94)):
    """Hölzer, Steine und gemalte Flächen der Alpenhäuser; auch alpen_fr.py benutzt sie. brot, gast: Fensterflächen, hinter denen die Auslage steht"""
    quer('balken', 'rough_wood', .5, hell=.19, farbe=(.76, .50, .32), schmutz=.6, var=.12, kante=.007, dichte=.75)                         # liegende Balken, Handlauf, Pfette
    quer('fries', 'rough_wood', .5, hell=.17, farbe=(.76, .50, .32), schmutz=.7, var=.1, kante=.004, zahn=.05)                                # geschnitzter Zahnfries
    quer('kragbalken', 'rough_wood', .5, hell=.19, farbe=(.76, .50, .32), schmutz=.6, var=.12, kante=.007, achse='z', dichte=.7)             # Balken, die aus der Wand ragen
    quer('bodenbrett', 'weathered_planks', 2.0, farbe=(1.35, 1.14, .95), schmutz=.5, dichte=.45)
    K.foto('pfosten', 'rough_wood', .5, hell=.20, farbe=(.80, .53, .34), schmutz=.6, var=.12, streifen=.2, relief=1., kante=.006, dichte=.75)   # stehende Balken, Türstock
    K.foto('windbrett', 'rough_wood', .5, hell=.24, farbe=(.86, .58, .37), schmutz=.5, var=.12, streifen=.2, relief=.8, kante=.004, dichte=.55)       # Windbrett am Giebel
    brettwand('bundbrett', 'weathered_planks', 1.6, .24, (.90, .66, .46), dichte=.5)                                          # sonnenverbrannte Bretter des Holzgiebels
    K.foto('rueck', 'weathered_planks', 2.0, farbe=(1.35, 1.05, .80), schmutz=.5, var=.1, streifen=.3, relief=1., kante=.004, dichte=.4)
    bruestung('bruestung', 'weathered_planks', 2.0, farbe=(1.45, 1.10, .82))
    bruestung('bruestung2', 'weathered_planks', 2.0, teilung=.18, farbe=(1.75, 1.32, .95), muster='schlitz')
    brettwand('torholz', 'weathered_planks', 1.6, .16, (1.35, 1.05, .80), dichte=.65)
    rautentuer('raute')
    quer('holz', 'Wood051', 1.0, farbe=(1.22, .98, .72), schmutz=.5, var=.1, streifen=.2, relief=.35, kante=.004, dichte=.65)                  # hier dreht quer die liegende Faser des Fotos in die Senkrechte
    K.foto('schindel', 'WoodSiding011', 1.1, hell=.22, farbe=(1.05, .96, .86), schmutz=.5, var=.12, streifen=.2, relief=1.2, kante=.004, rau_fest=.86, dichte=.6)
    with ringsum(2.5):
        K.foto('sockelstein', 'castle_wall_slates', 2.5, schmutz=.6, var=.06, streifen=.2, moos=.4, relief=1.4, kante=.006, dichte=1.)
    K.foto('kalk', 'plastered_wall', 2.0, hell=.72, farbe=(1., .985, .95), schmutz=.5, var=.06, streifen=.3, relief=.35, kante=.004, dichte=.6)      # weiß gekalkte Laibungen und Kamine
    K.foto('putzw', 'plastered_wall', 2.0, tint='wand', hell=.92, schmutz=.35, var=.05, streifen=.25, relief=.35, kante=.004, dichte=.55)
    with ringsum(2.0):
        K.foto('malerei', 'plastered_wall', 2.0, hell=.52, farbe=(1.04, .84, .56), schmutz=.2, var=.09, streifen=.2, relief=.3, kante=0, dichte=.7)      # gemalte Rahmen in hellem Ocker
    K.foto('malrand', 'plastered_wall', 2.0, hell=.20, farbe=(1.15, .72, .46), schmutz=.1, var=.10, streifen=.1, relief=.2, kante=0, dichte=1.5)      # brauner Strich darum: nur zwei Finger breit, braucht viele Bildpunkte
    K.foto('schiefer', 'roof_slates_02', 3.2, hell=.15, farbe=(.93, .98, 1.05), schmutz=.4, var=.1, streifen=.1, relief=1.4, kante=.004, dichte=.6)
    K.foto('findling', 'Rock043L', .9, hell=.30, farbe=(1., .98, .94), schmutz=.6, var=.2, streifen=.1, moos=.35, relief=.8, kante=.004, dichte=.5)
    K.farbton('licht', (.95, .80, .52), rau=.25, schmutz=.2, var=.06, dichte=.8)
    K.farbton('russ', (.012, .011, .010), rau=.95, schmutz=0, var=.1, dichte=.4)
    K.farbton('pvc', (.70, .70, .68), rau=.45, schmutz=.5, var=.05, dichte=.6)
    scheite('scheite'); stapelseite('stapelseite'); emblem('emblem', cy=2.05)
    auslage('sport', 'sport', (-1., .50, .22, 1.94)); auslage('brot', 'brot', brot); auslage('gast', 'gast', gast)


def werkstatt():
    global K
    a = argumente()
    K = neuer_bausatz('alpen', a, WORTE)
    stoffe(); hoelzer()
    auslage('schau_l', 'dosen', (-1., .50, 0., 1.94)); auslage('schau_r', 'dosen', (1., .50, 0., 1.94))                 # namenloser Bogen: dieselben Regale, einmal gespiegelt
    GOLD = (.80, .62, .26)
    schild('sch_a', 0, -.98, 2.035, 1.96, .235, (.070, .038, .020), GOLD, rand=.010)             # SPORT, geschnitztes Brett
    schild('sch_b', 1, -.98, 2.10, 1.96, .245, (.60, .47, .27), (.095, .045, .022))              # BÄCKEREI, auf den Putz gemalt
    schild('sch_g', 3, -.80, 2.195, 1.60, .20, (.62, .50, .30), (.085, .035, .018))
    bauteile()
    pruefen(a)
    kacheln()
    REIHE[:] = list(K.teile)
    fertigen()
    schreiben()


def dy(z, neig=TAN):
    """Höhe der Dachuntersicht über dem Wandkopf im Abstand z vor der Wand"""
    return -z * neig


BT, BL, BY = 1.05, 2.4, .94                # Balkon: Tiefe bis zur Brüstung, Länge eines Stücks, Oberkante der Bretter


def balkonstueck(b, mat):
    """Ein Stück Balkon ohne Blumen: Streichbalken an der Wand, Kragbalken, Bretterboden, Randbalken, Brüstung (reicht außen über den Randbalken hinab, darum kein Lichtspalt), Handlauf"""
    for x in (.53, 1.73):
        b.quader(x, -.25, .05, x + .14, -.05, BT + .07, 'kragbalken', ohne='ho')
    b.quader(0, -.25, 0, BL, -.05, .05, 'balken', ohne='hlr')
    with nah(b):
        b.quader(0, -.05, 0, BL, 0, BT - .13, 'bodenbrett', ohne='hvlr')
        b.quader(0, -.05, BT - .13, BL, .06, BT - .03, 'balken', ohne='lr')
        b.viereck((BL, .06, BT - .03), (0, .06, BT - .03), (0, BY, BT - .03), (BL, BY, BT - .03), 'rueck')
        b.quader(.02, .06, BT - .11, .11, BY, BT - .03, 'pfosten', ohne='hou')
    b.viereck((0, -.13, BT), (BL, -.13, BT), (BL, BY, BT), (0, BY, BT), mat)
    b.viereck((0, -.13, BT - .03), (BL, -.13, BT - .03), (BL, -.13, BT), (0, -.13, BT), 'rueck')
    b.quader(0, BY, BT - .10, BL, BY + .055, BT + .04, 'balken', ohne='lr')
    b.quader(0, .02, BT, BL, .075, BT + .02, 'balken', ohne='lrh')


def balkonende(name, s, mat):
    """Stirnseite eines Balkons mit Brüstung und Handlauf, sitzt am Ende eines Laufs; s = 1: linkes Ende, das Stück liegt rechts davon"""
    b = K.teil(name, 'ende', nah=1)
    X = lambda x: s * x
    q = [(X(0), -.13, 0), (X(0), -.13, BT), (X(0), BY, BT), (X(0), BY, 0)]
    b.flaeche(q if s > 0 else q[::-1], mat)
    q = [(X(.03), .0, 0), (X(.03), .0, BT - .03), (X(.03), BY, BT - .03), (X(.03), BY, 0)]
    b.flaeche(q[::-1] if s > 0 else q, 'rueck')
    x0, x1 = sorted((X(-.04), X(.10)))
    b.quader(x0, BY, 0, x1, BY + .055, BT - .10, 'kragbalken', ohne='hv')
    x0, x1 = sorted((X(-.04), X(0)))
    b.quader(x0, BY, BT - .10, x1, BY + .055, BT + .04, 'kragbalken', ohne='l' if s < 0 else 'r')
    x0, x1 = sorted((X(-.02), X(0)))
    b.quader(x0, .02, 0, x1, .075, BT + .02, 'kragbalken', ohne='h' + ('l' if s < 0 else 'r'))
    x0, x1 = sorted((X(-.012), X(.12)))                                                                              # Kragbalken steht 12 mm vor dem Seitenbrett: in einer Ebene flimmern beide
    b.quader(x0, -.25, 0, x1, -.05, BT - .007, 'kragbalken', ohne='ho')


def holzstoss(familien, anteil=.13):
    b = K.teil('anbau_holz', 'anbau', platz='mitte', hoehe=0, anteil=anteil, geschosse='eg', familien=familien)   # Holzstoß an der Hauswand: vorn die Hirnenden, an den Seiten Rinde, Bretter liegen auf
    RE(b, -HX, .06, HX, HY1, HZT - .02, 'scheite')
    b.viereck((HX, .06, HZT - .02), (HX, .06, .03), (HX, HY1, .03), (HX, HY1, HZT - .02), 'stapelseite'); b.viereck((-HX, .06, .03), (-HX, .06, HZT - .02), (-HX, HY1, HZT - .02), (-HX, HY1, .03), 'stapelseite')
    for x in (-HX - .05, HX + .05):
        for z in (.09, HZT - .08):
            b.quader(x - .035, 0, z - .035, x + .035, HY1 + .012, z + .035, 'pfosten', ohne='u')                                   # Stecken halten den Stoß
    for z in (.10, HZT - .12):
        b.quader(-HX, .0, z - .04, HX, .06, z + .04, 'balken', ohne='u')                                                           # Unterleger
    for q, m, R, hp, vor in scheitplan():                                                                                               # jedes dritte Scheit steht vor
        if vor:
            mx, my = sum(e[0] for e in q) / len(q), sum(e[1] for e in q) / len(q); P = [(mx + (x - mx) * .98, my + (y - my) * .98) for x, y in q]; z0, z1 = HZT - .02, HZT - .02 + vor
            if sum(e[0] * g[1] - g[0] * e[1] for e, g in zip(P, P[1:] + P[:1])) < 0:
                P.reverse()
            b.flaeche([(x, y, z1) for x, y in P], 'scheite')
            for (ax, ay), (cx, cy) in zip(P, P[1:] + P[:1]):
                b.viereck((ax, ay, z0), (cx, cy, z0), (cx, cy, z1), (ax, ay, z1), 'pfosten')
    for z0, z1, y in ((.02, .24, HY1 + .022), (.22, .50, HY1 - .004)):                                                          # zwei Bretter liegen direkt auf dem Holz: kein Spalt, durch den die Wand scheint
        b.quader(-HX - .12, y, z0, HX + .12, y + .024, z1, 'bodenbrett')


def bauteile():
    W, H, T = .92, 1.14, .15
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    # ---------- Musterteile und Musterblatt: werden mitgebacken, aber nicht aufgestellt ----------
    for i, (bl, saat) in enumerate(((('bl_rot',), 7), (('bl_rosa', 'bl_weiss', 'bl_rosa'), 23), (('bl_rot', 'bl_rot', 'bl_weiss'), 41))):
        geranien(K.teil('muster_ger%d' % (i + 1), 'dach'), -W / 2 + .01, W / 2 - .01, -.005, .10, saat, bl)
    m = K.teil('muster', 'dach')
    CREME, GOLD, DU = (.76, .71, .58), (.80, .62, .26), (.095, .045, .022)
    for i, (n, zeile, grund, schrift, rand) in enumerate((('s_baeck', 1, (.17, .070, .028), GOLD, .010), ('s_cafe', 2, (.030, .060, .038), GOLD, .010), ('s_ski', 4, (.035, .060, .13), CREME, .010), ('s_bar', 7, (.12, .022, .020), CREME, .010),
                                                      ('s_apo', 6, (.72, .66, .52), (.42, .030, .022), 0), ('s_metz', 5, (.62, .44, .30), DU, 0), ('s_rest', 11, (.60, .50, .33), DU, 0), ('s_hot', 8, (.60, .47, .27), DU, 0), ('s_wein', 9, (.55, .42, .26), (.22, .022, .030), 0), ('s_souv', 10, (.045, .075, .050), CREME, .010), ('s_barb', 7, (.60, .47, .29), DU, 0), ('s_sport', 0, (.62, .47, .30), (.30, .035, .028), 0))):
        y = 4. + i * .35
        schild(n, zeile, -.98, y, 1.96, .245, grund, schrift, rand=rand)
        RE(m, -.98, y, .98, y + .245, 0, n)
    hausnummern(WORTE, [*range(12, 24)], ['eg_tuer_n', 'eg_tuer_st'])
    for n, art, x, y0 in (('dosen', 'dosen', -6., .50), ('wurst', 'wurst', -3.4, .50), ('brot_m', 'brot', -.9, .50), ('gast_m', 'gast', 1.6, .50), ('sport_m', 'sport', 4.1, .50)):
        auslage(n, art, (x, y0, x + 2., 1.94), glas=(1.22, 1.44)); RE(m, x, y0, x + 2., 1.94, 0, n)

    # ---------- Obergeschoss, Familie Holz: stehende Schalung aus Lärche, weiße Fensterstöcke, Läden mit Schrägband ----------
    for name, gew, links, rechts in (('og_holz_a', 3.4, 1, 1), ('og_holz_zu', .7, 0, 0), ('og_holz_halb', .5, 0, 1)):
        b = K.teil(name, 'og', loch=L, sitz=.90, gewicht=gew, familie='holz', **({'bis': 3} if name == 'og_holz_a' else {}))
        futter(b, L)
        holzbank(b, -W / 2 - .13, W / 2 + .13)
        if links or rechts:
            b.fenster(L, .09, 'rahmen', 'glas', nx=2, ny=2, rb=.05, sb=.028)
        for s, auf in ((-1, links), (1, rechts)):
            x0, x1 = sorted((s * (W / 2 + .105), s * (W / 2 + .105 + .46)) if auf else (s * .003, s * (W / 2 - .004)))
            brettladen(b, x0, x1, .01, H - .01, .012 if auf else -.06, s < 0)
    verbund('og_holz_bl', ['og_holz_a', 'muster_ger1'], gewicht=2.0)
    verbund('og_holz_bl2', ['og_holz_a', 'muster_ger3'], gewicht=1.0)

    # ---------- Familie Block: liegende Balken (Berner Oberland, Wallis, Savoyen), gekuppelte kleine Fenster, Zahnfries unter dem Fensterbrett ----------
    WK, HK, PK = .62, 1.0, .13
    WC = 2 * WK + PK
    LK = bogen('gerade', -WC / 2, WC / 2, 0, HK)
    b = K.teil('og_block_a', 'og', loch=LK, sitz=.95, gewicht=2.2, familie='block', bis=3)
    futter(b, LK)
    for s in (-1, 1):
        xa, xb = sorted((s * PK / 2, s * WC / 2))
        b.fenster([(xa, 0), (xb, 0), (xb, HK), (xa, HK)], .09, 'rahmen', 'glas', nx=1, ny=2, rb=.05, sb=.028)
    b.quader(-PK / 2, 0, -.09, PK / 2, HK, .024, 'rahmen', ohne='hou')
    holzbank(b, -WC / 2 - .15, WC / 2 + .15)
    b.profil([(0, -.26), (.03, -.26), (.03, -.13), (0, -.13)], -WC / 2 - .15, WC / 2 + .15, 'fries', enden=True)
    WJ = .84
    LJ = bogen('gerade', -WJ / 2, WJ / 2, 0, HK)
    b = K.teil('og_block_b', 'og', loch=LJ, sitz=.95, gewicht=1.4, familie='block')
    futter(b, LJ)
    b.fenster(LJ, .09, 'rahmen', 'glas', nx=2, ny=2, rb=.05, sb=.028)
    holzbank(b, -WJ / 2 - .13, WJ / 2 + .13)
    b.profil([(0, -.26), (.03, -.26), (.03, -.13), (0, -.13)], -WJ / 2 - .13, WJ / 2 + .13, 'fries', enden=True)
    for s in (-1, 1):
        x0, x1 = sorted((s * (WJ / 2 + .105), s * (WJ / 2 + .105 + .43)))
        laden(b, x0, x1, .01, HK - .01, .012)
    verbund('og_block_bl', ['og_block_b', 'muster_ger1'], gewicht=1.1)

    # ---------- Familie Putz: verputztes Bauernhaus, gemaltes Band, grüne Lamellenläden ----------
    for name, gew, zu in (('og_putz_a', 3., False), ('og_putz_zu', .7, True)):
        b = K.teil(name, 'og', loch=L, sitz=.88, gewicht=gew, familie='putz', **({} if zu else {'bis': 3}))
        faschen(b, L)
        bank(b, W, T, ueber=.10)
        if not zu:
            b.fenster(L, T, 'rahmen', 'glas', nx=2, ny=2, rb=.06, sb=.026)
        for s in (-1, 1):
            x0, x1 = sorted((s * .003, s * (W / 2 - .004)) if zu else (s * (W / 2 + .015), s * (W / 2 + .48)))
            laden(b, x0, x1, .01, H - .01, -.075 if zu else .03)
    verbund('og_putz_bl', ['og_putz_a', 'muster_ger3'], gewicht=1.4)
    verbund('og_putz_bl2', ['og_putz_a', 'muster_ger2'], gewicht=.8)

    # ---------- Familie Stein: Häuser der hohen Täler: kleines Fenster, Holzsturz, ein Brettladen ----------
    WN, HN = .74, .98
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)
    for name, gew, zu in (('og_stein_a', 1.8, False), ('og_stein_zu', .6, True)):
        b = K.teil(name, 'og', loch=LN, sitz=.98, gewicht=gew, familie='stein', bis=3)
        b.zug([(.06, 0), (.06, .008), (0, .008), (0, -.26)], LN, 'kalk')
        b.quader(-WN / 2 - .2, HN + .005, -.02, WN / 2 + .2, HN + .17, .03, 'balken', ohne='h')                      # Sturz aus Lärche
        bank(b, WN, .2, aus=.06, ueber=.08, dick=.064, mat='stein')
        if zu:
            b.quader(-WN / 2 + .004, .01, -.10, WN / 2 - .004, HN - .01, -.07, 'torholz', ohne='hlrou')
            for y in (.18, HN - .28):
                b.quader(-WN / 2 + .03, y, -.07, WN / 2 - .03, y + .09, -.05, 'balken', ohne='hlr')
        else:
            b.fenster(LN, .22, 'rahmen', 'glas', nx=2, ny=2, rb=.05)
            b.quader(WN / 2 + .03, .0, .012, WN / 2 + .03 + WN, HN, .04, 'torholz', ohne='h')                          # ein einziger breiter Laden, aufgeschlagen
            for y in (.18, HN - .28):
                b.quader(WN / 2 + .06, y, .04, WN / 2 + WN, y + .09, .06, 'balken', ohne='hlr')
    verbund('og_stein_bl', ['og_stein_a', ('muster_ger2', (0, 0, .0))], gewicht=.6)

    # ---------- niedrige Fenster für gedrückte Geschosse ----------
    WQ, HQ = .80, .66
    LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HQ)
    b = K.teil('og_klein_h', 'og', loch=LQ, sitz=.84, gewicht=.4, familie='holz')
    futter(b, LQ, breit=.07); holzbank(b, -WQ / 2 - .1, WQ / 2 + .1)
    b.fenster(LQ, .09, 'rahmen', 'glas', nx=2, ny=1, rb=.05)
    verbund('og_klein_b', ['og_klein_h'], flach=False, familie='block')
    verbund('og_klein_t', ['og_klein_h'], flach=False, familie='balkon', edel=1, gewicht=.02)
    b = K.teil('og_klein_p', 'og', loch=LQ, sitz=.84, gewicht=.4, familie='putz')
    b.zug([(.08, .008), (0, .008), (0, -T)], LQ, 'kalk'); bank(b, WQ, T, ueber=.07)
    b.fenster(LQ, T, 'rahmen', 'glas', nx=2, ny=1, rb=.05)
    verbund('og_klein_st', ['og_klein_p'], flach=False, familie='stadt', gewicht=.25, vorn=-1)
    verbund('og_klein_s', ['og_klein_p'], flach=False, familie='stein')

    verbund('dg_giebel', ['og_klein_p'], rolle='dg', flach=False, familie=None, gewicht=1)                                     # Giebelfenster des Stadthauses: schlicht, ohne gemalten Aufsatz

    # ---------- Familie Balkon: das Geschoss hinter einem Balkon (Regel über »reihe«): Balkontür mit Fenster daneben, Tür allein, Fenster über dem Geländer ----------
    HB, WB, WF, YF = 2.0, .88, .86, .86
    x0, xt, xf = -(WB + WF + .10) / 2, -(WB + WF + .10) / 2 + WB, (WB + WF + .10) / 2
    LB = [(x0, 0), (xt, 0), (xt, YF), (xf, YF), (xf, HB), (x0, HB)]

    def balkontuer(b, xa, xb):
        """Holztür: unten Füllung, oben Glas mit Sprosse, ein Riegel in Hüfthöhe"""
        b.quader(xa, 0, -.10, xb, .70, -.06, 'holz', ohne='hlru')
        b.quader(xa + .10, .12, -.06, xb - .10, .58, -.045, 'holz', ohne='h')
        b.fenster([(xa, .70), (xb, .70), (xb, HB), (xa, HB)], .09, 'rahmen', 'glas', nx=1, ny=2, rb=.07, sb=.028)
        tuergriff(b, xb - .035, 1.02, -.09, .12)
    b = K.teil('og_bt_a', 'og', loch=LB, sitz=.07, gewicht=3, familie='balkon', edel=1, balkon=1, bank=0, ohneAnbau=1)
    b.zug([(.09, 0), (.09, .024), (0, .024), (0, -.10)], LB, 'rahmen')
    balkontuer(b, x0, xt)
    b.quader(xt, YF, -.10, xt + .10, HB, .024, 'rahmen', ohne='hou')
    b.fenster([(xt + .10, YF), (xf, YF), (xf, HB), (xt + .10, HB)], .09, 'rahmen', 'glas', nx=2, ny=2, rb=.05, sb=.028)
    LT = bogen('gerade', -WB / 2, WB / 2, 0, HB)
    b = K.teil('og_bt_b', 'og', loch=LT, sitz=.07, gewicht=1.5, familie='balkon', edel=1, balkon=1, bank=0, ohneAnbau=1)
    b.zug([(.09, 0), (.09, .024), (0, .024), (0, -.10)], LT, 'rahmen')
    balkontuer(b, -WB / 2, WB / 2)
    for s in (-1, 1):
        xa, xb = sorted((s * (WB / 2 + .105), s * (WB / 2 + .105 + .44)))
        brettladen(b, xa, xb, .02, HB - .01, .012, s < 0)
    verbund('og_bt_c', ['og_holz_a'], flach=False, familie='balkon', edel=1, gewicht=.5, bis=None, sitz=.94)

    # ---------- Familie Stadel: Heustadel aus vergrauten Balken: Heutor, kleine Luke mit Holzgitter ----------
    WY, HY = 1.1, 1.3
    LY = bogen('gerade', -WY / 2, WY / 2, 0, HY)
    b = K.teil('og_stadel_a', 'og', loch=LY, sitz=.5, gewicht=.5, familie='stadel', bis=2)
    b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.05)], LY, 'pfosten')
    b.scheibe(LY, -.05, 'torholz')
    for y in (.16, HY - .28):
        b.quader(-WY / 2 + .02, y, -.05, WY / 2 - .02, y + .11, -.02, 'balken', ohne='hlr')
    tuergriff(b, WY / 2 - .14, .66, -.05)
    WZ, HZ = .56, .56
    LZ = bogen('gerade', -WZ / 2, WZ / 2, 0, HZ)
    b = K.teil('og_stadel_b', 'og', loch=LZ, sitz=.98, gewicht=.8, familie='stadel')
    b.zug([(.08, 0), (.08, .028), (0, .028), (0, -.16)], LZ, 'pfosten')
    b.scheibe(LZ, -.16, 'dunkel')
    for x in (-.14, 0, .14):
        b.quader(x - .026, 0, -.07, x + .026, HZ, -.03, 'pfosten', ohne='hou')
    b.quader(-WZ / 2, HZ / 2 - .026, -.06, WZ / 2, HZ / 2 + .026, -.035, 'pfosten', ohne='hlr')

    # ---------- Familie Stadt: Tiroler Stadthaus: gemalter Rahmen mit geschweiftem Giebel und Kartusche, daneben schlichtere Achsen mit Läden ----------
    WS, HS = 1.10, 1.58                                                                                                     # Innsbruck, Bad Tölz: hohe Fenster in engen Achsen, gut ein Viertel der Wand ist Öffnung
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    b = K.teil('og_stadt_a', 'og', loch=LS, sitz=.50, gewicht=2.2, familie='stadt', ab=3)
    malgiebel(b, WS / 2 + .17, HS + .12, .20); malgiebel(b, WS / 2 + .07, -.10, .24, unten=True)
    faschen(b, LS, w=.12)
    bank(b, WS, T, ueber=.13, aus=.07)
    b.fenster(LS, T, 'rahmen', 'glas', nx=2, ny=3, rb=.06, sb=.026)
    b = K.teil('og_stadt_l', 'og', loch=LS, sitz=.62, gewicht=.8, familie='stadt2', ab=3)
    faschen(b, LS, w=.10)
    bank(b, WS, T, ueber=.10)
    b.fenster(LS, T, 'rahmen', 'glas', nx=2, ny=3, rb=.06, sb=.026)
    for s in (-1, 1):
        x0, x1 = sorted((s * (WS / 2 + .015), s * (WS / 2 + .475)))
        laden(b, x0, x1, .01, HS - .01)
    b = K.teil('og_stadt_zu', 'og', loch=LS, sitz=.62, gewicht=.2, familie='stadt2')
    faschen(b, LS, w=.10)
    bank(b, WS, T, ueber=.10)
    for s in (-1, 1):
        x0, x1 = sorted((s * .003, s * (WS / 2 - .004)))
        laden(b, x0, x1, .01, HS - .01, -.075)
    verbund('og_stadt_bl', ['og_stadt_l', 'muster_ger1'], gewicht=.35, ab=None)
    verbund('og_klein_st2', ['og_klein_p'], flach=False, familie='stadt2', gewicht=.25, vorn=-1)
    # Familie stadt3: schlichtes Stadthaus ohne Läden, wie die meisten in Innsbruck: gekalkte Fasche, darüber ein kleines Gesims
    b = K.teil('og_stadt_p', 'og', loch=LS, sitz=.60, gewicht=2.0, familie='stadt3', ab=3)
    b.zug([(.13, .008), (0, .008), (0, -.17)], LS, 'kalk')
    b.profil([(0, HS + .13), (.05, HS + .13), (.07, HS + .16), (.07, HS + .19), (0, HS + .21)], -WS / 2 - .16, WS / 2 + .16, 'kalk', enden=True)
    bank(b, WS, T, ueber=.12, aus=.07)
    b.fenster(LS, T, 'rahmen', 'glas', nx=2, ny=3, rb=.06, sb=.026)
    verbund('og_klein_st3', ['og_klein_p'], flach=False, familie='stadt3', gewicht=.25, vorn=-1, ab=3)
    # Geschäftshäuser: oben dieselben Fenster wie stadt und stadt3, unten Bogenläden über die ganze Front (siehe Läden). Nur sie bekommen Läden
    verbund('og_hs_a', ['og_stadt_a'], flach=False, familie='handel_s', gewicht=2.0)
    verbund('og_hp_a', ['og_stadt_p'], flach=False, familie='handel_p', gewicht=1.8)
    verbund('og_klein_hs', ['og_klein_p'], flach=False, familie='handel_s', gewicht=.2, vorn=-1, ab=3)
    verbund('og_klein_hp', ['og_klein_p'], flach=False, familie='handel_p', gewicht=.2, vorn=-1, ab=3)

    # Erker über mehrere Geschosse: drei Seiten, vorn ein Doppelfenster, gemaltes Feld darunter
    EB, EF, ET, EH = 1.12, .66, .74, GG
    b = K.teil('erker_og', 'erker', art='og', breite=2 * EB)
    schr = math.hypot(EB - EF, ET); win = math.atan2(ET, EB - EF)

    def wandfeld(b, w, z, h, fw, fh, fy, nx):
        """Wandstück der Breite w mit einem Fenster, Schauseite bei z"""
        LF = [(-fw / 2, fy), (fw / 2, fy), (fw / 2, fy + fh), (-fw / 2, fy + fh)]
        for xa, xb, ya, yb in ((-w / 2, -fw / 2, 0, h), (fw / 2, w / 2, 0, h), (-fw / 2, fw / 2, 0, fy), (-fw / 2, fw / 2, fy + fh, h)):
            RE(b, xa, ya, xb, yb, z, 'putzw')
        b.zug([(.09, z + .008), (0, z + .008), (0, z - .10)], LF, 'malerei')
        b.fenster(LF, -(z - .10), 'rahmen', 'glas', nx=nx, ny=3, rb=.055, sb=.026)
        b.profil([(z, fy - .06), (z + .06, fy - .06), (z + .06, fy - .01), (z, fy + .004)], -fw / 2 - .09, fw / 2 + .09, 'stein', enden=True)
        RE(b, -fw / 2 + .04, .16, fw / 2 - .04, fy - .14, z + .007, 'malerei'); RE(b, -fw / 2 + .08, .20, fw / 2 - .08, fy - .18, z + .009, 'kalk')
    wandfeld(b, 2 * EF, ET, EH, .98, 1.40, .78, 2)
    for s in (-1, 1):
        ab = len(b.v)
        wandfeld(b, schr, 0., EH, .46, 1.40, .78, 1)
        dreht(b, ab, s * win, 0, 0)
        cx, cz = s * (EB + EF) / 2, ET / 2
        b.v[ab:] = [(x + cx, y, z + cz) for x, y, z in b.v[ab:]]
    KR = [(-EB, 0), (-EF, ET), (EF, ET), (EB, 0)]
    gross = lambda g: [(-EB - g * .9, 0), (-EF - g * .55, ET + g), (EF + g * .55, ET + g), (EB + g * .9, 0)]

    def ring(b, p, q, ya, yb, mat):
        """Flächen zwischen zwei offenen Grundrisszügen p (Höhe ya) und q (Höhe yb)"""
        for i in range(3):
            b.viereck((p[i][0], ya, p[i][1]), (p[i + 1][0], ya, p[i + 1][1]), (q[i + 1][0], yb, q[i + 1][1]), (q[i][0], yb, q[i][1]), mat)
    ring(b, gross(.05), gross(.05), .0, .09, 'kalk'); ring(b, gross(.05), KR, .09, .115, 'kalk')
    b = K.teil('erkerdach', 'erkerdach', breite=2 * EB)
    ring(b, gross(.02), gross(.14), -.10, -.02, 'kalk'); ring(b, gross(.14), gross(.14), -.02, .035, 'zink')
    G = gross(.14)
    oben = [(-EF * .55, 0), (EF * .55, 0)]
    b.viereck((G[1][0], .035, G[1][1]), (G[2][0], .035, G[2][1]), (oben[1][0], .40, .02), (oben[0][0], .40, .02), 'zink')
    b.flaeche([(G[2][0], .035, G[2][1]), (G[3][0], .035, 0), (oben[1][0], .40, .02)], 'zink'); b.flaeche([(G[0][0], .035, 0), (G[1][0], .035, G[1][1]), (oben[0][0], .40, .02)], 'zink')
    for s, i in ((-1, 1), (1, 2)):
        stange(b, (G[i][0], .045, G[i][1]), (s * EF * .55, .41, .025), .04, 'zink')
    b = K.teil('erkerfuss', 'erkerfuss', breite=2 * EB)
    klein = lambda f: [(x * (.35 + .65 * f), z * f) for x, z in KR]
    for fa, fb, ya, yb, mat in ((.10, .52, -.86, -.46, 'putzw'), (.52, .56, -.46, -.40, 'malerei'), (.56, .86, -.40, -.16, 'putzw'), (.86, 1.0, -.16, -.10, 'malerei'), (1., 1., -.10, 0, 'putzw')):
        ring(b, klein(fa), klein(fb), ya, yb, mat)
    q = klein(.10); b.flaeche([(x, -.86, z) for x, z in reversed(q)], 'putzw')

    # gemalte Eckquader und Gurtband des Stadthauses
    b = K.teil('ecke_quader', 'ecke', breite=.62, familien=['stadt', 'handel_s'])
    nq = 7
    for i in range(nq):
        y0, y1, w = i * GG / nq, (i + 1) * GG / nq, .31 if i % 2 == 0 else .20
        for xa, xb in ((-.31, -.31 + 2 * w * (.62 / .62)),):
            strichrand(b, (-.31, y0, -.31 + w * 1.9, y1), (-.31, y0 + .012, -.31 + w * 1.9 - .014, y1 - .012), .008); RE(b, -.31, y0 + .012, -.31 + w * 1.9 - .014, y1 - .012, .008, 'malerei')
    b = K.teil('band_stadt', 'band', breite=2.0, familien=STADTF)
    b.profil([(0, -.09), (.025, -.09), (.045, -.06), (.045, .0), (.07, .03), (.07, .055), (0, .08)], 0, 2.0, 'malerei')

    # ---------- Erdgeschoss: Fenster ----------
    verbund('eg_fenster', ['og_putz_a'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, bis=None, gewicht=4, familien=[*LAND, 'stadt2'])
    verbund('eg_fenster_bl', ['og_putz_a', 'muster_ger1'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, bis=None, gewicht=2, familien=LAND)
    verbund('eg_fenster_zu', ['og_putz_zu'], rolle='eg', flach=False, art='fenster', sitz=.98, familie=None, gewicht=.7, familien=[*LAND, 'stadt2'])
    verbund('eg_fenster_k', ['og_klein_p'], rolle='eg', flach=False, art='fenster', sitz=.90, familie=None, gewicht=.5)
    verbund('eg_fenster_st', ['og_stadt_a'], rolle='eg', flach=False, art='fenster', sitz=.80, familie=None, ab=None, gewicht=4, familien=['stadt'])
    verbund('eg_fenster_p', ['og_stadt_p'], rolle='eg', flach=False, art='fenster', sitz=.80, familie=None, ab=None, gewicht=4, familien=['stadt3'])
    verbund('eg_fenster_hs', ['og_stadt_a'], rolle='eg', flach=False, art='fenster', sitz=.80, familie=None, ab=None, gewicht=.3, familien=['handel_s'])   # Geschäftshaus, dem die Karte keinen Laden gibt (laden = 0), und selten ein Fenster zwischen den Läden
    verbund('eg_fenster_hp', ['og_stadt_p'], rolle='eg', flach=False, art='fenster', sitz=.80, familie=None, ab=None, gewicht=.3, familien=['handel_p'])
    verbund('eg_fenster_v', ['og_stadel_b'], rolle='eg', flach=False, art='fenster', sitz=1.05, familie=None, gewicht=3, familien=['stadel'])   # Stallfenster

    # ---------- Haustüren ----------
    WD, HD = .98, 2.04
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    # a) Bauernhaus: Rautentür im Balkenstock, darüber ein Schindeldach auf zwei geschnitzten Streben
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=2, boden=1, bis=3, familien=LAND)
    b.zug([(.12, 0), (.12, .045), (0, .045), (0, -.20)], LD[1:] + LD[:1], 'pfosten', zu=False)
    b.viereck((-WD / 2, .003, .045), (WD / 2, .003, .045), (WD / 2, .003, -.2), (-WD / 2, .003, -.2), 'stein')
    b.scheibe(LD, -.17, 'raute')
    tuergriff(b, .40, 1.02, -.17)
    stufe(b, WD + .24, .36, .14)
    VX, VZ, V0, V1, VD = .86, .80, 2.36, 2.17, .05
    with nah(b):
        b.viereck((-VX, V1, VZ), (VX, V1, VZ), (VX, V0, 0), (-VX, V0, 0), 'schindel')
        b.viereck((VX, V1 - VD, VZ), (-VX, V1 - VD, VZ), (-VX, V0 - VD, 0), (VX, V0 - VD, 0), 'rueck')
        for s in (-1, 1):
            q = [(s * VX, V1 - VD, VZ), (s * VX, V0 - VD, 0), (s * VX, V0, 0), (s * VX, V1, VZ)]
            b.flaeche(q if s > 0 else q[::-1], 'balken')
            x = s * (VX - .12)
            b.quader(x - .045, 1.50, 0, x + .045, V0 - VD - .02, .09, 'pfosten', ohne='h')
            balken_schraeg(b, (x, 1.62, .07), (x, V1 - VD + .02, VZ - .16), .08, 'pfosten')
        b.quader(-VX, V1 - VD - .085, VZ - .19, VX, V1 - VD + .015, VZ - .09, 'balken')
    RE(b, -VX, V1 - VD, VX, V1, VZ, 'balken')
    # b) Steinhaus: Rundbogentür in Granitgewände, Bretter mit Langbändern
    WP, HP = 1.06, 1.60
    LP = bogen('rund', -WP / 2, WP / 2, 0, HP, n=10)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LP, sitz=.12, gewicht=1.2, boden=1, familien=['stein', 'block', 'putz', *STADTF])
    b.zug([(.20, 0), (.20, .045), (.03, .045), (0, .015), (0, -.26)], LP[1:] + LP[:1], 'stein', zu=False)
    b.viereck((-WP / 2, .003, .045), (WP / 2, .003, .045), (WP / 2, .003, -.26), (-WP / 2, .003, -.26), 'stein')
    b.scheibe(LP, -.24, 'torholz')
    b.quader(-.03, 0, -.24, .03, HP + WP / 2 - .02, -.205, 'balken', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .05, s * (WP / 2 - .03)))
        for y in (.24, 1.34):
            b.quader(x0, y, -.24, x1, y + .05, -.228, 'eisen', ohne='h')
    tuergriff(b, .12, 1.02, -.24)
    stufe(b, WP + .40, .36, .12)
    leuchte(b, .95, 1.70)
    # c) neueres Haus: Holztür mit Glasausschnitt, Hausnummer, Leuchte, kein Vordach
    b = K.teil('eg_tuer_n', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=1.2, boden=1, familien=['holz', 'putz', 'stadt2', 'stadt3', 'handel_p'])
    tuerlaibung(b, WD, HD, .20, 'kalk', .10, .010)
    b.scheibe(LD, -.18, 'holz')
    b.quader(-.33, .20, -.18, .33, .84, -.165, 'holz', ohne='h')
    b.quader(-.30, .98, -.18, .30, 1.86, -.165, 'holz', ohne='h'); RE(b, -.25, 1.03, .25, 1.81, -.160, 'glas')
    b.quader(-.012, 1.03, -.164, .012, 1.81, -.15, 'holz', ohne='hou'); b.quader(-.25, 1.41, -.164, .25, 1.434, -.15, 'holz', ohne='hlr')
    tuergriff(b, .40, 1.0, -.18)
    stufe(b, WD + .20, .34, .14)
    leuchte(b, -.76, 1.74)
    # d) Stadthaus: breites Portal mit gemaltem Rahmen und Giebel, zwei Flügel, Oberlicht
    WA, HA, YK = 1.30, 2.06, 1.72
    LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)
    b = K.teil('eg_tuer_st', 'eg', art='tuer', loch=LA, sitz=.10, gewicht=2.4, boden=1, familien=STADTF)
    malgiebel(b, WA / 2 + .19, HA + .13, .20)
    b.zug([(.14, 0), (.14, .037), (.02, .037), (0, .02), (0, -.24)], LA[1:] + LA[:1], 'stein', zu=False)          # 7 mm vor dem Sockel
    b.viereck((-WA / 2, .003, .037), (WA / 2, .003, .037), (WA / 2, .003, -.24), (-WA / 2, .003, -.24), 'stein')
    for s in (-1, 1):
        x0, x1 = sorted((0, s * WA / 2))
        RE(b, x0, 0, x1, YK, -.22, 'holz')
        x0, x1 = sorted((s * .10, s * (WA / 2 - .08)))
        for ya, yb in ((.14, .62), (.76, 1.60)):
            b.quader(x0, ya, -.22, x1, yb, -.20, 'holz', ohne='h'); b.quader(x0 + .06, ya + .06, -.20, x1 - .06, yb - .06, -.19, 'holz', ohne='h')
    b.quader(-WA / 2, YK - .04, -.22, WA / 2, YK + .05, -.17, 'holz', ohne='hlr'); b.quader(-.03, 0, -.22, .03, YK - .04, -.18, 'holz', ohne='hou')
    b.scheibe(bogen('gerade', -WA / 2, WA / 2, YK, HA), -.21, 'glas')
    for x in (-.33, 0, .33):
        b.quader(x - .013, YK + .05, -.21, x + .013, HA, -.195, 'holz', ohne='hou')
    tuergriff(b, .10, .98, -.18)
    stufe(b, WA + .28, .36, .10)
    # k) niedrige Brettertür: gedrückte Erdgeschosse, Stadel
    WQ2, HQ2 = .92, 1.76
    LQ2 = bogen('gerade', -WQ2 / 2, WQ2 / 2, 0, HQ2)
    b = K.teil('eg_tuer_k', 'eg', art='tuer', loch=LQ2, sitz=.04, gewicht=.10, boden=1, bis=2)
    b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.14)], LQ2[1:] + LQ2[:1], 'pfosten', zu=False)
    b.viereck((-WQ2 / 2, .003, .03), (WQ2 / 2, .003, .03), (WQ2 / 2, .003, -.14), (-WQ2 / 2, .003, -.14), 'stein')
    b.scheibe(LQ2, -.12, 'torholz')
    for y in (.22, 1.36):
        b.quader(-WQ2 / 2 + .04, y, -.12, WQ2 / 2 - .04, y + .10, -.095, 'balken', ohne='h')
    tuergriff(b, WQ2 / 2 - .10, .92, -.12)

    # ---------- Tennentor ----------
    WG, HG = 2.16, 1.92
    LG = bogen('segment', -WG / 2, WG / 2, 0, HG, .15, n=6)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.04, gewicht=.45, boden=1, breit=1, bis=3, familien=['holz', 'block', 'stein', 'stadel'])
    b.zug([(.13, 0), (.13, .04), (0, .04), (0, -.20)], LG[1:] + LG[:1], 'pfosten', zu=False)
    b.viereck((-WG / 2, .003, .04), (WG / 2, .003, .04), (WG / 2, .003, -.2), (-WG / 2, .003, -.2), 'stein')
    b.scheibe(LG, -.17, 'torholz')
    b.quader(-.02, 0, -.17, .02, HG + .14, -.15, 'balken', ohne='hou')
    for s in (-1, 1):
        xa, xb = sorted((s * .06, s * (WG / 2 - .04)))
        for y in (.30, 1.52):
            b.quader(xa, y, -.17, xb, y + .13, -.14, 'balken', ohne='h')
        b.quader(s * .10 - .02, .95, -.17, s * .10 + .02, 1.10, -.11, 'eisen', ohne='h')

    # ---------- Läden ----------
    # a) Dorf: Holzfront im Balkenrahmen mit geschnitztem Schild unter einem schmalen Schindeldach
    LL = bogen('gerade', -1.0, 1.0, 0, 1.96)
    b = K.teil('eg_laden_a', 'eg', art='laden', loch=LL, sitz=.10, gewicht=.30, boden=1, breit=1, vorn=1, familien=LAND)
    b.zug([(.10, 0), (.10, .045), (0, .045), (0, -.20)], LL[1:] + LL[:1], 'pfosten', zu=False)
    b.viereck((-1.0, .003, 0), (1.0, .003, 0), (1.0, .003, -.2), (-1.0, .003, -.2), 'stein'); b.quader(-1.12, -.10, 0, 1.12, .003, .09, 'stein', ohne='hu')
    b.quader(-1.0, 0, -.18, .24, .46, -.10, 'torholz', ohne='hlu'); b.quader(-1.0, .46, -.18, .24, .50, -.07, 'balken', ohne='hl')
    RE(b, -1.0, .50, .22, 1.94, -.16, 'sport'); RE(b, .22, .50, 1.0, 1.94, -.16, 'glas')
    for xa, xb, y0 in ((-1.0, -.95, .50), (-.42, -.37, .50), (.18, .27, .50), (.93, 1.0, 0)):
        b.quader(xa, y0, -.16, xb, 1.96, -.11, 'balken', ohne='hou')
    b.quader(.27, 0, -.16, .93, .62, -.12, 'holz', ohne='hu'); b.quader(.35, .12, -.12, .85, .52, -.105, 'holz', ohne='h')
    b.quader(.27, 1.86, -.16, .93, 1.96, -.12, 'balken', ohne='hlro'); b.quader(-.95, 1.90, -.16, .18, 1.96, -.106, 'balken', ohne='hlro')
    tuergriff(b, .33, 1.0, -.12, .18)
    b.quader(-1.06, 2.01, .0, 1.06, 2.295, .05, 'balken', ohne='h'); RE(b, -.98, 2.035, .98, 2.27, .052, 'sch_a')
    with nah(b):
        b.viereck((-1.14, 2.34, .27), (1.14, 2.34, .27), (1.14, 2.40, 0), (-1.14, 2.40, 0), 'schindel')
        b.viereck((1.14, 2.31, .27), (-1.14, 2.31, .27), (-1.14, 2.37, 0), (1.14, 2.37, 0), 'rueck')
        for s in (-1, 1):
            q = [(s * 1.14, 2.31, .27), (s * 1.14, 2.37, 0), (s * 1.14, 2.40, 0), (s * 1.14, 2.34, .27)]
            b.flaeche(q if s > 0 else q[::-1], 'balken')
            balken_schraeg(b, (s * 1.08, 2.10, .03), (s * 1.08, 2.33, .22), .05, 'pfosten')
    RE(b, -1.14, 2.31, 1.14, 2.34, .27, 'balken')
    # b) Stadt: Schaufenster im flachen Bogen mit Granitgewände, Name auf den Putz gemalt. Die Front füllt ihr Feld (rahmen=1): das Haus dehnt sie auf Feldbreite und Geschosshöhe,
    #    nebeneinander ergeben die Bögen eine Ladenzeile wie in Bad Tölz. Ein Geschäft ist ein Bogen mit Namen und Tür und bis zu zwei namenlose daneben (neutral=1). Nur Geschäftshäuser (handel_*) haben sie
    BS, HSL = 2.28, 3.4                                                                                                     # Feldbreite und Feldhöhe
    LC = bogen('segment', -1.0, 1.0, 0, 1.72, .20, n=8)

    def bogenfront(b):
        """Granitgewände, Schwelle, Sockel zwischen Gewände und Feldrand"""
        b.zug([(.12, 0), (.12, .035), (.02, .035), (0, .02), (0, -.22)], LC[1:] + LC[:1], 'stein', zu=False)
        b.viereck((-1.0, .04, 0), (1.0, .04, 0), (1.0, .04, -.22), (-1.0, .04, -.22), 'stein'); b.quader(-BS / 2 + .001, 0, 0, BS / 2 - .001, .04, .08, 'stein', ohne='hu')
        for s in (-1, 1):
            x0, x1 = sorted((s * 1.121, s * (BS / 2 - .001)))
            b.profil([(.034, .04), (.034, .46), (.014, .49), (0, .49)], x0, x1, 'stein', enden=True)
            x = s * BS / 2; b.flaeche([(x, HSL, -.001), (x - s * .004, HSL, -.001), (x, HSL - .004, -.001)], 'dunkel')              # das Feld reicht bis zur Decke: ohne diese Punkte würde die Seite es kleiner rechnen

    def bogenglas(b, kx, links, rechts):
        """Scheibe im Bogen, bei kx geteilt"""
        for li, mat in ((True, links), (False, rechts)):
            U, V = [(x, max(y, .02)) for x, y in LC], []
            for p, q in zip(U, U[1:] + U[:1]):
                d = lambda e: (kx - e[0]) if li else (e[0] - kx)
                if d(p) >= 0:
                    V.append(p)
                if (d(p) > 0) != (d(q) > 0) and abs(q[0] - p[0]) > 1e-6:
                    V.append((kx, p[1] + (q[1] - p[1]) * (kx - p[0]) / (q[0] - p[0])))
            b.scheibe(V, -.20, mat)

    b = K.teil('eg_laden_b', 'eg', art='laden', loch=LC, rahmen=1, breite=BS, gewicht=.42, boden=1, vorn=1, familien=['handel_s', 'handel_p'])
    bogenfront(b)
    KX = .205                                                                                                               # links Auslage, rechts die Türscheibe mit Vorhang
    bogenglas(b, KX, 'brot', 'glas')
    b.quader(-1.0, 0, -.20, .22, .48, -.12, 'lack', ohne='hlu'); b.quader(-.90, .08, -.12, .12, .40, -.105, 'lack', ohne='h'); b.quader(-1.0, .48, -.20, .22, .52, -.09, 'lack', ohne='hl')
    for xa, xb, y0 in ((-1.0, -.94, .52), (-.40, -.35, .52), (.16, .25, .48), (.92, 1.0, 0)):
        b.quader(xa, y0, -.20, xb, 1.61 if xb < .9 else 1.74, -.14, 'lack', ohne='hou')
    b.quader(-1.0, 1.60, -.20, 1.0, 1.67, -.135, 'lack', ohne='hlr'); b.quader(.25, 0, -.20, .92, .58, -.155, 'lack', ohne='hu')
    b.quader(-.03, 1.67, -.20, .03, 1.90, -.14, 'lack', ohne='hou')
    tuergriff(b, .31, 1.0, -.155, .18)
    strichrand(b, (-1.02, 2.07, 1.02, 2.375), (-1.0, 2.085, 1.0, 2.36), .010); strichrand(b, (-1.0, 2.085, 1.0, 2.36), (-.98, 2.10, .98, 2.345), .010, 'malerei'); RE(b, -.98, 2.10, .98, 2.345, .010, 'sch_b')
    # b0) derselbe Bogen ohne Namen und ohne Tür: zwei Auslagen; daneben steht immer ein Laden mit Namen
    b = K.teil('eg_schau_st', 'eg', art='laden', loch=LC, rahmen=1, breite=BS, gewicht=2.2, boden=1, vorn=1, neutral=1, familien=['handel_s', 'handel_p'])
    bogenfront(b)
    bogenglas(b, 0., 'schau_l', 'schau_r')
    b.quader(-1.0, 0, -.20, 1.0, .48, -.12, 'lack', ohne='hlru'); b.quader(-1.0, .48, -.20, 1.0, .52, -.09, 'lack', ohne='hlr')
    for x0, x1 in ((-.90, -.08), (.08, .90)):
        b.quader(x0, .08, -.12, x1, .40, -.105, 'lack', ohne='h')
    for x0, x1 in ((-1.0, -.94), (-.03, .03), (.94, 1.0)):
        b.quader(x0, .52, -.20, x1, 1.61, -.14, 'lack', ohne='hou')
    b.quader(-1.0, 1.60, -.20, 1.0, 1.67, -.135, 'lack', ohne='hlr'); b.quader(-.03, 1.67, -.20, .03, 1.90, -.14, 'lack', ohne='hou')
    A, B = 'eg_laden_a', 'eg_laden_b'
    verbund('eg_laden_a2', [(A, (0, 0, 0), {'sch_a': 's_baeck', 'sport': 'brot_m'})], gewicht=.24)
    verbund('eg_laden_a3', [(A, (0, 0, 0), {'sch_a': 's_cafe', 'sport': 'gast_m'})], gewicht=.20)
    verbund('eg_laden_a4', [(A, (0, 0, 0), {'sch_a': 's_ski'})], gewicht=.14)
    verbund('eg_laden_a5', [(A, (0, 0, 0), {'sch_a': 's_bar', 'sport': 'gast_m'})], gewicht=.12)
    verbund('eg_laden_a6', [(A, (0, 0, 0), {'sch_a': 's_souv', 'sport': 'dosen'})], gewicht=.10)
    verbund('eg_laden_b2', [(B, (0, 0, 0), {'sch_b': 's_apo', 'brot': 'dosen'})], gewicht=.34)
    verbund('eg_laden_b3', [(B, (0, 0, 0), {'sch_b': 's_metz', 'brot': 'wurst'})], gewicht=.30)
    verbund('eg_laden_b4', [(B, (0, 0, 0), {'sch_b': 's_wein', 'brot': 'gast_m'})], gewicht=.26)
    verbund('eg_laden_b5', [(B, (0, 0, 0), {'sch_b': 's_rest', 'brot': 'gast_m'})], gewicht=.16)
    verbund('eg_laden_b6', [(B, (0, 0, 0), {'sch_b': 's_cafe', 'brot': 'gast_m'})], gewicht=.22)
    verbund('eg_laden_b7', [(B, (0, 0, 0), {'sch_b': 's_sport', 'brot': 'sport_m'})], gewicht=.26)
    verbund('eg_laden_b8', [(B, (0, 0, 0), {'sch_b': 's_barb', 'brot': 'gast_m'})], gewicht=.20)
    # c) Gasthof: Bogentür in Granit, gemalter Name, zwei Laternen, rundes Wirtshausschild am Eisenarm
    LH = bogen('segment', -.62, .62, 0, 1.84, .17, n=6)
    b = K.teil('eg_gasthof', 'eg', art='laden', loch=LH, sitz=.10, gewicht=.22, boden=1, vorn=1, ab=2, einmal=1)   # ein Gasthof je Front: im Wohnhaus gibt es keinen anderen Laden, gegen den die Seite ihn tauschen könnte
    b.zug([(.14, 0), (.14, .045), (.03, .045), (0, .015), (0, -.24)], LH[1:] + LH[:1], 'stein', zu=False)
    b.viereck((-.62, .003, .045), (.62, .003, .045), (.62, .003, -.24), (-.62, .003, -.24), 'stein')
    b.scheibe(LH, -.22, 'torholz')
    b.quader(-.03, 0, -.22, .03, 2.0, -.185, 'balken', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .14, s * .48))
        b.quader(x0 - .03, 1.02, -.22, x1 + .03, 1.66, -.20, 'balken', ohne='h'); RE(b, x0, 1.05, x1, 1.63, -.195, 'gast')
        b.quader((x0 + x1) / 2 - .012, 1.05, -.199, (x0 + x1) / 2 + .012, 1.63, -.188, 'pfosten', ohne='hou'); b.quader(x0, 1.32, -.199, x1, 1.344, -.188, 'balken', ohne='hlr')
        leuchte(b, s * .96, 1.60, g=1.15)
    tuergriff(b, .10, .90, -.22)
    stufe(b, 1.56, .42, .10)
    strichrand(b, (-.88, 2.155, .88, 2.435), (-.86, 2.17, .86, 2.42), .010); strichrand(b, (-.86, 2.17, .86, 2.42), (-.80, 2.195, .80, 2.395), .010, 'malerei'); RE(b, -.80, 2.195, .80, 2.395, .010, 'sch_g')
    with nah(b):
        x, cy, cz, r = 1.06, 2.05, .52, .17
        b.quader(x - .02, 2.04, 0, x + .02, 2.40, .018, 'eisen', ohne='h')
        stange(b, (x, 2.36, .01), (x, 2.36, .76), .024, 'eisen'); stange(b, (x, 2.08, .01), (x, 2.33, .26), .018, 'eisen')
        stange(b, (x, 2.36, cz), (x, cy + r, cz), .012, 'eisen', n=3)
        P = [(cy + r * math.sin(R(30 * i)), cz + r * math.cos(R(30 * i))) for i in range(12)]
        b.flaeche([(x + .012, y, z) for y, z in reversed(P)], 'emblem'); b.flaeche([(x - .012, y, z) for y, z in P], 'emblem')
        for (ya, za), (yb, zb) in zip(P, P[1:] + P[:1]):
            b.viereck((x - .012, ya, za), (x + .012, ya, za), (x + .012, yb, zb), (x - .012, yb, zb), 'eisen')
    verbund('eg_gasthof_h', [('eg_gasthof', (0, 0, 0), {'sch_g': 's_hot'})], gewicht=.10)

    # ---------- Balkone: ein Lauf je Haus, vor den Nachbarn mit Stirnbrüstung abgeschlossen ----------
    # Je Wandart nur EIN Lauf im ersten Obergeschoss: zwei würden ineinander stehen. tiefe: so weit läuft er um die freie Ecke (ohne die Blumen davor)
    for name, mat, enden, wo in (('lauf_a', 'bruestung', ['balkon_l', 'balkon_r'], ['putz']), ('lauf_b', 'bruestung2', ['balkon_l2', 'balkon_r2'], ['blockstein', 'stein'])):
        b = K.teil(name, 'lauf', breite=BL, ebene=[1], reihe='balkon', anteil=.62, bis=3, ende=enden, waende=wo, tiefe=BT + .02, gruppe='balkon1', korb=[0, -.2, BL, BY, BT], kernton='#4f3a2b')
        balkonstueck(b, mat)
        balkonende(enden[0], 1, mat); balkonende(enden[1], -1, mat)
    BLUM = lambda n, g1, g2: [n, (g1, (.62, BY + .03, BT - .055)), (g2, (1.80, BY + .03, BT - .055))]
    verbund('lauf_a_bl', BLUM('lauf_a', 'muster_ger1', 'muster_ger3'), anteil=.74, waende=['holz'])
    verbund('lauf_b_bl', BLUM('lauf_b', 'muster_ger1', 'muster_ger2'), anteil=.72, waende=['block'])
    verbund('lauf_a_ob', ['lauf_a'], flach=False, gruppe='balkon2', ebene=[2], vorn=1, anteil=.45, waende=['putz', 'holz'])
    verbund('lauf_b_ob', ['lauf_b'], flach=False, gruppe='balkon2', ebene=[2], vorn=1, anteil=.45, waende=['block', 'blockstein', 'stein'])

    # ---------- Bänder ----------
    b = K.teil('band', 'band', breite=1.8, familien=['holz', 'block'])                                                  # geschnitzter Fries zwischen Mauer und Holzgeschoss
    b.profil([(0, -.17), (.075, -.17), (.075, -.02), (.10, -.02), (.10, .05), (0, .07)], 0, 1.8, 'fries')
    b = K.teil('sockel', 'sockel', breite=2.5, boden=1, familien=['holz', 'block', 'putz'], waende=['putz', 'holz', 'block'])   # Bruchstein steht ohne Sockel auf dem Boden
    b.profil([(.034, 0), (.034, .50), (.014, .54), (0, .54)], 0, 2.5, 'sockelstein')
    b = K.teil('sockel_st', 'sockel', breite=2.0, boden=1, familien=STADTF)
    b.profil([(.034, 0), (.034, .46), (.014, .49), (0, .49)], 0, 2.0, 'stein')

    # Traufe: Fußpfette und Sparren unter dem Überstand; auf dem Dachrand der Schneefang
    b = K.teil('sims_schnee', 'sims', breite=2.4, traufe=1, familien=[*LAND, 'stadel'])
    b.quader(0, -.27, 0, 2.4, -.04, .13, 'balken', ohne='hlr')
    for x in (.4, 1.2, 2.0):
        balken_schraeg(b, (x, dy(0) - .055, 0), (x, dy(UE - .07) - .055, UE - .07), .12, 'pfosten')
    auf = DICK / math.cos(R(NEIG))                                                                                            # Ziegel über der Untersicht
    with nah(b):
        z = .62
        stange(b, (0, dy(z) + auf + .075, z), (2.4, dy(z) + auf + .075, z), .13, 'balken', n=6)                                   # Schneefang: durchlaufendes Rundholz in Eisenhaken
        for x in (.4, 1.6):
            stange(b, (x, dy(z - .06) + auf + .01, z - .06), (x, dy(z + .10) + auf + .01, z + .10), .032, 'eisen', n=3); stange(b, (x, dy(z + .10) + auf, z + .10), (x, dy(z + .10) + auf + .22, z + .10), .032, 'eisen', n=3)
    for name, ts, ue in (('sims_stadt', math.tan(R(NST)), UST), ('sims_stadt_f', TAN, UE)):                                   # Stadthaus: weiße Kehle, Sparrenköpfe unter der Schalung; _f fürs flache Dach im Dorf
        b = K.teil(name, 'sims', breite=2.4, traufe=1, familien=STADTF)
        b.profil([(0, -.62), (.035, -.62), (.05, -.58), (.07, -.42), (.15, -.27), (.28, -.20), (.28, dy(.28, ts))], 0, 2.4, 'kalk')
        for x in (.3, .9, 1.5, 2.1):
            balken_schraeg(b, (x, dy(.2, ts) - .055, .2), (x, dy(ue - .07, ts) - .055, ue - .07), .10, 'pfosten')
    b = K.teil('sims_flach', 'sims', breite=2.4, nur='flach')
    b.profil([(0, -.26), (.03, -.26), (.05, -.22), (.05, -.16), (.13, -.09), (.13, .05), (0, .06)], 0, 2.4, 'kalk')

    # Giebel: Pfettenköpfe mit Streben unter dem weiten Überstand und zwei Fenster im Dreieck. Wird gleichmäßig auf die Hausbreite gebracht, liegt also immer in der Dachschräge
    GB, KS = 12., 2 / 3
    b = K.teil('krone_pfetten', 'krone', breite=GB * KS, gleich=1, nur='giebel', rundum=1, familien=LAND)
    hy = lambda x: min(x, GB - x) * TAN
    for x in (.35, 3.15, 6., GB - 3.15, GB - .35):
        top = min(hy(x - .11), hy(x + .11)) + .012                                                                            # stößt an die Untersicht
        b.quader(x - .11, top - .26, 0, x + .11, top, OG - .22, 'kragbalken', ohne='ho')
        b.quader(x - .13, top - .32, OG - .22, x + .13, top - .02, OG - .19, 'pfosten', ohne='h')                               # Brett vor dem Hirnholz
        balken_schraeg(b, (x, top - 1.02, .05), (x, top - .27, OG - .46), .14, 'pfosten', enden=False)
        b.quader(x - .074, top - 1.22, 0, x + .074, top - .26, .10, 'pfosten', ohne='ho')                                          # Wandholz der Strebe
    for s in (-1, 1):                                                                                                       # geschnitztes Zierbrett unter der Dachschräge, von der äußeren Pfette bis zum First
        A, C, z0, z1 = (GB / 2, hy(GB / 2)), (GB / 2 + s * (GB / 2 - .35), hy(.35)), OG - .115, OG - .085
        P = lambda q, u, z: (q[0], q[1] + u, z)
        for q in ([P(A, -.19, z1), P(C, -.19, z1), P(C, .02, z1), P(A, .02, z1)], [P(C, -.19, z1), P(C, -.19, z0), P(C, .02, z0), P(C, .02, z1)], [P(A, -.19, z0), P(C, -.19, z0), P(C, -.19, z1), P(A, -.19, z1)]):
            b.flaeche(q if s > 0 else q[::-1], 'fries')
    b.quader(GB / 2 - .08, hy(GB / 2) - .56, OG, GB / 2 + .08, hy(GB / 2) + .10, OG + .035, 'pfosten', ohne='h')                 # Giebelpfahl vor dem Stirnbrett
    b.flaeche([(GB / 2 - .08, hy(GB / 2) - .56, OG + .035), (GB / 2, hy(GB / 2) - .68, OG + .035), (GB / 2 + .08, hy(GB / 2) - .56, OG + .035)], 'pfosten')

    # Bundwerkgiebel (Oberbayern, Tirol): Bretterwand im Dreieck über den verputzten Geschossen, davor Schwelle, Ständer, Riegel und Andreaskreuze, zwei kleine Fenster
    b = K.teil('muster_bund', 'dach')
    ZB, ZV = .13, .21
    b.flaeche([(.12, .0, ZB), (GB - .12, .0, ZB), (GB - .12, hy(.12), ZB), (GB / 2, hy(GB / 2) + .01, ZB), (.12, hy(.12), ZB)], 'bundbrett')
    b.quader(.10, -.17, 0, GB - .10, .03, ZV + .03, 'balken')                                                                # Schwelle
    def holz(p, q, w, z1=ZV):
        """Holz in der Wandebene von p nach q, Breite w: Vorderseite und beide Flanken"""
        l = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = -(q[1] - p[1]) / l * w / 2, (q[0] - p[0]) / l * w / 2
        A, B_, C, D = (p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny), (q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny)
        V = lambda e, z: (e[0], e[1], z)
        b.viereck(V(A, z1), V(B_, z1), V(C, z1), V(D, z1), 'pfosten')
        b.viereck(V(A, ZB), V(B_, ZB), V(B_, z1), V(A, z1), 'pfosten')
        b.viereck(V(C, ZB), V(D, ZB), V(D, z1), V(C, z1), 'pfosten')
    RY = 1.12
    for x in (2.15, 4.10, 6.0, GB - 4.10, GB - 2.15):
        b.quader(x - .08, .03, ZB, x + .08, hy(x) - .03, ZV, 'pfosten', ohne='hou')
    x0 = RY / TAN + .22
    b.quader(x0, RY - .07, ZB, GB - x0, RY + .07, ZV + .015, 'balken', ohne='hlr')                                             # Riegel
    for s in (-1, 1):
        X = lambda x: GB / 2 + s * (GB / 2 - x)
        for i, (p, q) in enumerate((((2.27, .08), (3.98, 1.02)), ((3.98, .08), (2.62, .84)), ((4.22, 1.22), (5.05, 1.90)), ((4.95, 1.22), (5.88, 2.10)), ((1.05, .08), (2.03, .62)))):
            a, c = (X(p[0]), p[1]), (X(q[0]), q[1])
            holz(*((a, c) if a[0] < c[0] else (c, a)), .11, ZV - .015 - .004 * (i % 2))          # gekreuzte Streben liegen nicht in einer Ebene
        xm = X(5.05); L_ = [(xm - .27, .32), (xm + .27, .32), (xm + .27, .92), (xm - .27, .92)]                                # Fensterchen
        b.scheibe(L_, ZB + .012, 'glas')
        for k in ((-.35, .24, .35, .32), (-.35, .92, .35, 1.0), (-.35, .32, -.27, .92), (.27, .32, .35, .92)):
            b.quader(xm + k[0], k[1], ZB, xm + k[2], k[3], ZB + .055, 'windbrett', ohne='h')
        b.quader(xm - .016, .32, ZB, xm + .016, .92, ZB + .035, 'windbrett', ohne='hou'); b.quader(xm - .27, .62, ZB, xm + .27, .65, ZB + .03, 'windbrett', ohne='hlr')
    for t in K.teile:                                                                                                       # erst hier verkleinern: gebaut ist alles im Maß eines 12 m breiten Giebels
        if t.name in ('krone_pfetten', 'muster_bund'):
            t.v = [(p[0] * KS, p[1] * KS, p[2]) for p in t.v]
    verbund('krone_bund', ['krone_pfetten', 'muster_bund'], familien=['putz'], waende=['putz'], gewicht=2.4)

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg', kernton='#d6d0c2')                                                  # gekalkter Kamin mit Steinplatte auf vier Klötzen
    b.quader(-.26, -.5, -.26, .26, 1.10, .26, 'kalk', ohne='uo')
    b.quader(-.30, 1.10, -.30, .30, 1.18, .30, 'stein', ohne='o')
    b.viereck((-.30, 1.18, .30), (.30, 1.18, .30), (.30, 1.18, -.30), (-.30, 1.18, -.30), 'russ')
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.quader(sx * .22 - .07, 1.18, sz * .22 - .07, sx * .22 + .07, 1.36, sz * .22 + .07, 'stein', ohne='uo')
    b.quader(-.40, 1.36, -.40, .40, 1.42, .40, 'schiefer')
    b.quader(-.29, .02, -.29, .29, .16, .29, 'zink', ohne='u')
    b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.5, nur='schraeg', kernton='#8d877d')                                                 # gemauerter Kamin mit kleinem Blechdach
    b.quader(-.24, -.5, -.24, .24, 1.0, .24, 'sockelstein', ohne='uo')
    b.quader(-.28, 1.0, -.28, .28, 1.07, .28, 'stein')
    for s in (-1, 1):
        b.quader(s * .23 - .025, 1.07, -.23, s * .23 + .025, 1.24, .23, 'zink', ohne='uo')
        q = [(-.34, 1.20, s * .32), (.34, 1.20, s * .32), (.34, 1.42, 0), (-.34, 1.42, 0)]
        b.flaeche(q if s > 0 else q[::-1], 'zink')
        q = [(x, y - .012, z) for x, y, z in q]
        b.flaeche(q[::-1] if s > 0 else q, 'russ')
        b.viereck((-.34, 1.19, s * .32), (.34, 1.19, s * .32), (.34, 1.21, s * .32), (-.34, 1.21, s * .32), 'zink') if s > 0 else b.viereck((.34, 1.19, s * .32), (-.34, 1.19, s * .32), (-.34, 1.21, s * .32), (.34, 1.21, s * .32), 'zink')
    b.quader(-.27, .02, -.27, .27, .14, .27, 'zink', ohne='u')
    b = K.teil('dach_fenster', 'dach', art='liegend', gewicht=.8, neigung=NEIG, nur='schraeg')
    platte(b, -.33, -.52, .33, .52, .045, 'glas')
    for u0, v0, u1, v1 in ((-.39, -.59, .39, -.52), (-.39, .52, .39, .59), (-.39, -.52, -.33, .52), (.33, -.52, .39, .52)):
        platte(b, u0, v0, u1, v1, .07, 'zink')
    kranz(b, -.39, -.59, .39, .59, -.03, .07, 'zink')
    b = K.teil('dach_schuessel', 'dach', art='schuessel', gewicht=.7, nur='schraeg')                                             # Satellitenschüssel am Mast, von vorn zu sehen, nicht an der Wand
    schuessel(b, (0, .92, .10))
    stange(b, (0, -.4, 0), (0, 1.0, 0), .045, 'alu', n=6)
    b.quader(-.03, .84, -.02, .03, .92, .08, 'alu')

    rnd = random.Random(12)                                                                                                 # Schwersteindach: Reihen von Steinen hinter Stangen; gleichmäßig über das Dach verteilt
    for n, saat in (('dach_steine', 12), ('dach_steine_b', 31)):
        rnd = random.Random(saat)
        b = K.teil(n, 'dach', art='gaube', gewicht=1, nur='schraeg', breite=2.1, kern=0, waende=['stadel', 'block', 'blockstein', 'stein'])
        for z in (1.35, .0, -1.35):
            v = rnd.uniform(-.12, .12)
            stange(b, (-1.05 + v, dy(z + .17) + .045, z + .17), (1.05 + v, dy(z + .17) + .045, z + .17), .085, 'balken', n=5)
            for i in range(3):
                findling(b, v - .72 + i * .72 + rnd.uniform(-.16, .16), dy(z) + .035, z, rnd.uniform(.12, .18), rnd)

    # ---------- Anbauten ----------
    holzstoss(['holz', 'block', 'stein', 'stadel'])
    b = K.teil('anbau_bank', 'anbau', platz='mitte', hoehe=0, anteil=.10, geschosse='eg', familien=LAND)                          # Hausbank mit Lehne, zwei Wangen
    b.quader(-.78, .42, .05, .78, .465, .46, 'bodenbrett'); b.quader(-.78, .60, .03, .78, .82, .065, 'bodenbrett')
    for s in (-1, 1):
        b.quader(s * .60 - .03, 0, .06, s * .60 + .03, .42, .42, 'pfosten', ohne='o'); b.quader(s * .60 - .03, .465, .065, s * .60 + .03, .80, .10, 'pfosten', ohne='uh')
    b.quader(-.57, .14, .20, .57, .22, .24, 'balken', ohne='lr')
    b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.40, traufe=1)
    standrohr(b, 3.0, schellen=(1.0, 2.1))


def kacheln():
    kachel('putz', 'plastered_wall', 2.0, hell=.82, relief=.45, kontrast=.7, ausgleich=.8, datei='mitteleuropa_putz')            # derselbe feine Putz wie in Mitteleuropa: ein Bild für beide
    kachel('stein', 'castle_wall_slates', 2.5, ausgleich=.6)
    kachel('holz', 'weathered_planks', 2.0, ausgleich=.4)                                                                    # stehende Schalung
    kachel('block', 'wood_plank_wall', 1.4, ausgleich=.5)                                                                    # liegende Balken
    kachel('dach', 'roof_slates_02', 3.0, orm=True)
    kachel('schindel', 'WoodSiding011', 2.2, hell=.62, farbe=(1., .97, .92), orm=True)                                          # vergraute Lärchenschindeln


def schreiben():
    HELL = ['#f4f0e6', '#efe8d8', '#f3eee0', '#ebe4d2', '#f1ead8', '#ebdfb2', '#e9dcaf', '#dcd8cc', '#e8d3bd']                 # Gelb wie in Innsbruck: blass, ein Viertel gesättigt
    STADT = ['#f1ebdc', '#ebdfb2', '#ecddac', '#e9d9c4', '#dfc4a4', '#e6c3a8', '#d9dcc8', '#cfd9dc', '#f3efe4', '#e2b99a', '#e4d8a6']
    HOLZ = ['#f0d9c0', '#e0c6aa', '#d3bfae', '#ffecd4', '#c9a98c', '#b89a82']
    PUTZW = {'abplatzen': 0, 'feucht': .22, 'algen': .10, 'flecken': .18, 'laufspuren': .12}
    HOLZW = {'abplatzen': 0, 'feucht': .15, 'algen': .06, 'flecken': .2, 'laufspuren': .1}
    regeln = {
        'feld': [2.45, 3.2], 'geschoss': GG, 'erdgeschoss': GE, 'rand': .5,
        'wand': {'name': 'putz', 'kachel': 'putz', 'gewicht': 1.3, 'farben': HELL, 'familien': ['putz', *STADTF], **PUTZW},
        'waende': [
            {'name': 'holz', 'kachel': 'holz', 'gewicht': 1.5, **HOLZW, 'farben': HOLZ, 'eg': 'putz', 'familien': ['holz'], 'bis': 3},
            {'name': 'block', 'kachel': 'block', 'gewicht': 1.0, **HOLZW, 'farben': HOLZ, 'eg': 'putz', 'familien': ['block'], 'bis': 3},
            {'name': 'blockstein', 'kachel': 'block', 'gewicht': .7, **HOLZW, 'farben': HOLZ, 'eg': 'stein', 'familien': ['block'], 'bis': 3},
            {'name': 'stadel', 'kachel': 'block', 'gewicht': .35, **HOLZW, 'algen': .15, 'farben': ['#b4ada6', '#a39d98', '#c4b8a8'], 'eg': 'stein', 'familien': ['stadel'], 'bis': 2},
            {'name': 'stein', 'kachel': 'stein', 'gewicht': .5, 'abplatzen': 0, 'feucht': .3, 'algen': .3, 'flecken': .2, 'farben': ['#e0dcd2', '#d3cdc2', '#dcdfe2', '#cfc8bb'], 'familien': ['stein'], 'bis': 3},
        ],
        'farben': {'wand': HELL, 'akzent': ['#2f5d3a', '#1f4a2e', '#7a1f1c', '#8a2b20', '#3f6b45', '#4e6577', '#2f4f6b']},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': UE, 'ortgang': OG, 'zurStrasse': 1, 'kachel': 'dach', 'farbe': '#8f8d8a', 'farben': ['#8f8d8a', '#9a8f82', '#7c7f86', '#a3927e'], 'kamine': 1.1,
                 'dicke': DICK, 'rand': '#5b4230', 'unten': '#7a5a3e', 'rinne': '#6f6a62', 'giebelfenster': 1,
                 'kacheln': [{'kachel': 'schindel', 'gewicht': 1.6, 'farben': ['#a8a49c', '#b5aa9a', '#968f86'], 'waende': ['stadel', 'block', 'blockstein', 'holz'], 'dicke': DICK}],
                 'gauben': {'anteil': .55, 'abstand': 2.5, 'hoch': .42}},
        'haus': {'breite': [9, 14], 'traufsprung': 1.0},
        'balkon': 0, 'edel': 0, 'band': .8, 'baender': 'eg', 'dg': 0, 'krone': 1, 'symmetrie': .55, 'tueren': {'abstand': 10, 'mitte': .4, 'wand': 2.6},
        'hof': {'fenster': .7}, 'brandwand': {'farbe': '#d8d4c8', 'art': 'putz'},
    }
    FL = ['putz', 'stein', 'holz', 'block', 'dach', 'schindel']
    ERKER = ['erker_og', 'erkerdach', 'erkerfuss']
    DEUTSCH = ['krone_bund', 'eg_laden_a2', 'eg_laden_a4', 'eg_laden_b', 'eg_laden_b2', 'eg_laden_b3', 'eg_laden_b4', 'eg_gasthof']
    WEST = ['eg_laden_b5', 'eg_laden_b6', 'eg_laden_b8', 'eg_laden_a5', 'eg_gasthof_h']                                                                       # Wörter, die auch in Italien und Slowenien gelten; Frankreich, Westschweiz und Aosta haben alpen_fr
    folge = ['lauf_a_bl', 'lauf_a', 'lauf_b_bl', 'lauf_b']
    ohne = ['og_hs_a', 'og_hp_a', 'og_klein_hs', 'og_klein_hp', 'eg_fenster_hs', 'eg_fenster_hp', 'eg_schau_st'] + ['eg_laden_b'] + ['eg_laden_b%d' % i for i in range(2, 9)]   # Geschäftshäuser mit Bogenläden gibt es nur in den Stadt-Spielarten: ihre Front ist für enge Felder gebaut
    spielart('alpen', regeln, FL, ohne=[*ERKER, *WEST, *ohne, 'sims_stadt'], reihenfolge=folge)
    west = {**regeln, 'wand': {**regeln['wand'], 'gewicht': .9}, 'waende': [{**w, 'gewicht': {'stein': 1.5, 'blockstein': 1.3, 'holz': .8}.get(w['name'], w['gewicht'])} for w in regeln['waende']]}
    spielart('alpen_west', west, FL, ohne=[*ERKER, *DEUTSCH, *ohne, 'sims_stadt'], reihenfolge=folge, anders={'eg_laden_a5': {'gewicht': .24}, 'eg_laden_b5': {'gewicht': .4}, 'eg_gasthof_h': {'gewicht': .22}})
    # Tiroler Stadthaus: geschlossene Häuserzeile, Traufe zur Straße, Erker
    stadt = {**regeln, 'feld': [2.06, 2.3], 'geschoss': 3.0, 'erdgeschoss': 3.4, 'wand': {**regeln['wand'], 'farben': STADT, 'familien': STADTF}, 'waende': [],
             'farben': {'wand': STADT, 'akzent': ['#2f5d3a', '#1f4a2e', '#3f6b45', '#4e6577', '#6b2a20', '#7d8a78']},
             'dach': {'form': 'sattel', 'neigung': NST, 'ueberstand': UST, 'ortgang': UST + .12, 'kachel': 'dach', 'farbe': '#8f8d8a', 'farben': ['#8b8782', '#94867a', '#76787e'], 'kamine': 1.6, 'dicke': .10, 'rand': '#e6e0d2', 'unten': '#d8d0c0', 'rinne': '#8a8f91'},
             'haus': {'breite': [8, 13], 'traufsprung': 1.6}, 'band': .75, 'krone': 0, 'erker': {'anteil': .5, 'von': 1, 'bis': 3, 'spalte': 'seite'}}
    nur = ['og_stadt_a', 'og_stadt_l', 'og_stadt_zu', 'og_stadt_bl', 'og_stadt_p', 'og_hs_a', 'og_hp_a', 'og_klein_st', 'og_klein_st2', 'og_klein_st3', 'og_klein_hs', 'og_klein_hp', 'eg_fenster_p', 'eg_fenster_hs', 'eg_fenster_hp', 'eg_schau_st', 'dg_giebel', *ERKER, 'ecke_quader', 'band_stadt', 'eg_fenster', 'eg_fenster_zu', 'eg_fenster_k', 'eg_fenster_st', 'eg_tuer_b', 'eg_tuer_n', 'eg_tuer_st', 'eg_tuer_k',
           'eg_laden_b', 'eg_laden_b2', 'eg_laden_b3', 'eg_laden_b4', 'eg_laden_b7', 'eg_gasthof', 'sockel_st', 'sims_stadt', 'sims_flach', 'dach_kamin', 'dach_fenster', 'dach_schuessel', 'anbau_fallrohr']
    nur += [t.name for t in K.teile if t.name.startswith('anbau_nr_')]
    alle = {n: {'ab': None} for n in ('og_stadt_a', 'og_stadt_l', 'og_stadt_p', 'og_hs_a', 'og_hp_a', 'og_klein_st3', 'og_klein_hs', 'og_klein_hp')}
    spielart('alpen_stadt', stadt, ['putz', 'dach'], nur=nur, anders=alle)
    spielart('alpen_stadt_west', stadt, ['putz', 'dach'], nur=[n for n in nur if not n.startswith(('eg_laden', 'eg_gasthof'))] + ['eg_laden_b5', 'eg_laden_b6', 'eg_laden_b7', 'eg_laden_b8', 'eg_gasthof_h'], anders={**alle, 'eg_gasthof_h': {'gewicht': .2}})

    # Markthaus in Oberbayern und Tirol (Bad Tölz, Mittenwald, Garmisch): Stadthaus in der Zeile, aber der breite Giebel steht zur Straße
    markt = {**stadt, 'dach': {**regeln['dach'], 'kacheln': [], 'gauben': {'anteil': 0, 'abstand': 3, 'hoch': .4}}, 'haus': {'breite': [8.5, 13], 'traufsprung': 2.4}, 'krone': 1,
             'erker': {'anteil': 0, 'von': 1, 'bis': 1, 'spalte': 'mitte'}}                                                  # kein Erker: unter dem Holzgiebel schnitte sein Dach in das Bundwerk, und die Fußpfette liefe in seine Seite
    spielart('alpen_markt', markt, ['putz', 'dach'], nur=[n for n in nur if n not in ('sims_stadt', 'dach_fenster')] + ['sims_stadt_f', 'krone_pfetten', 'krone_bund'],
             anders={**alle, 'krone_pfetten': {'familien': None, 'gewicht': 1.4}, 'krone_bund': {'familien': None, 'waende': None, 'gewicht': 1.}})


if __name__ == '__main__':
    werkstatt()
