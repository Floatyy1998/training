# Kleine Pflanzen an Häusern: Blumenampel, Buchskugel, Blumenkasten, Kübel. Karten (Zweige in wahrer Größe) und die Netze, die sie mit Korb, Kasten oder Topf zusammensetzen.
# Alles liegt in einem einzigen Laubbild (haus_ast), auch Ton, Kokosmatte und Kastenholz: so genügt im Browser je Art ein Aufruf. Verschattung 1 heißt Gefäß (kein Licht durchs Blatt), Laub bleibt darunter.
import math, random
import numpy as np
from mathutils import Vector, Matrix
import flora_lib as F, flora_wuchs as G, flora_form as X, flora_arten as A

UP = Vector((0, 0, 1)); TJ = (.018, .12, .16)

# ---------------------------------------------------------------- Karten
def _scheibe(M, mesh, r, rnd, farbe, mitte=None, zone=None, lappen=6, tief=.12, n=24, wölb=.18, kerbe=0.):
    """Rundes Blatt oder Trichterblüte: Fächer mit gelapptem Rand. mitte: Farbe im Schlund oder am Stiel, zone: dunkler Ring (Pelargonie), kerbe: Einschnitt am Stiel"""
    b = len(mesh.v); ph = rnd.uniform(0, 6.3); mesh.v.append(tuple(M @ Vector((0, 0, 0)))); mesh.uv.append((0, 0)); mesh.col.append(mitte or farbe); ringe = (.3, .55, .8, 1.)
    for q in ringe:
        c = farbe if not (zone and .5 < q < .6) else zone; c = tuple(a + (d - a) * (.45 if q < .35 else 0) for a, d in zip(c, mitte or farbe))
        for i in range(n):
            a = i / n * math.tau; k = 1 - tief * q * (.5 - .5 * math.cos(a * lappen + ph)) - kerbe * q * math.exp(-((abs(a - math.pi)) / .24) ** 2); mesh.v.append(tuple(M @ Vector((math.sin(a) * r * q * k, math.cos(a) * r * q * k, r * wölb * q * q * (1 + .4 * math.sin(a * lappen + ph)))))); mesh.uv.append((0, 0)); mesh.col.append(tuple(x * rnd.uniform(.94, 1.05) for x in c))
    for i in range(n): mesh.f.append((b, b + 1 + (i + 1) % n, b + 1 + i))
    for j in range(len(ringe) - 1):
        for i in range(n): p, q = b + 1 + j * n + i, b + 1 + j * n + (i + 1) % n; mesh.f.append((p, q, q + n)); mesh.f.append((p, q + n, p + n))
def _kipp(p, rnd, grad, dreh=None): return Matrix.Translation(p) @ Matrix.Rotation(dreh if dreh is not None else rnd.uniform(0, 6.3), 4, 'Z') @ Matrix.Rotation(math.radians(rnd.gauss(0, grad)), 4, 'X') @ Matrix.Rotation(math.radians(rnd.gauss(0, grad)), 4, 'Y')
def _efeu(M, mesh, r, c, rnd):
    """Efeublatt mit fünf Zipfeln und hellen Adern"""
    pk = [(0, 1.05), (.17, .52), (.62, .5), (.36, .1), (.42, -.28), (.1, -.2), (0, -.1)]; ring = pk + [(-x, y) for x, y in pk[-2:0:-1]]; b = len(mesh.v); hell = tuple(min(1, x * 1.5 + .04) for x in c)
    mesh.v.append(tuple(M @ Vector((0, .1 * r, .05 * r)))); mesh.uv.append((0, 0)); mesh.col.append(hell)
    for x, y in ring: mesh.v.append(tuple(M @ Vector((x * r, y * r, -.12 * r * abs(x))))); mesh.uv.append((0, 0)); mesh.col.append(tuple(q * rnd.uniform(.9, 1.08) for q in c))
    n = len(ring); mesh.f += [(b, b + 1 + (i + 1) % n, b + 1 + i) for i in range(n)]

def balkon(sp, name, lib):
    """Dichtes Stück Beet- oder Ampelpflanze von vorn, Fuß unten. sp: B, H Breite und Höhe, blatt ('pelargonie' rund mit Zone, 'oval', 'efeu'), bl Blattgröße, nb Zahl, col, bluete ('dolde', 'trichter', 'klein'), nd Zahl, br Größe, bcol, bcore, unten: ab dieser Höhe Blüten, spitz: 1 = Ranke, die zur Spitze schmal wird"""
    r = random.Random(sp.get('seed', 3)); M = F.Mesh(); W = F.Mesh(); B, H = sp['B'], sp['H']; sz = sp.get('spitz', 0); halb = lambda t: B / 2 * ((1 - t * .72) * min(1., .5 + t * 5) if sz else min(1., .55 + t * 1.6) * (1 - max(0., t - .62) ** 1.6 * 2.4)); sc = (.13, .17, .05)
    orte = []
    def streu(n, a, b, tz, weg=1.):
        """Plätze mit Abstand: von zwölf Würfen zählt der, der am weitesten von den anderen weg liegt"""
        neu = []
        for _ in range(n):
            best = None
            for _ in range(12):
                t = r.uniform(a, b); q = (r.uniform(-1, 1) * halb(t) * weg, t * H); d = min([math.hypot(q[0] - o[0], q[1] - o[1]) for o in neu] or [9]); best = (d, q) if best is None or d > best[0] else best
            neu.append(best[1])
        return [Vector((x, y, r.uniform(*tz))) for x, y in neu]
    for i in range(sp.get('stiele', 7)):
        x = r.uniform(-1, 1); t1 = r.uniform(.6, .97); W.tube([(x * B * (.1 if not sz else .06), 0, 0), (x * halb(.4) * .8, t1 * H * .5, .004), (x * halb(t1) * .8, t1 * H, .008)], [.0026, .002, .0012], 4, sc)
    for schicht, anteil in ((0, .5), (1, .5)):  # hinten dunkler, vorn heller
        for p in streu(int(sp['nb'] * anteil), .02, .97 if sz or not sp.get('nd') else .84, (-.02, 0) if not schicht else (.008, .03)):
            c = F.hsv(r, sp['col'] if schicht else tuple(x * .62 for x in sp['col']), *TJ); ln = sp['bl'] * r.uniform(.7, 1.12)
            if sp['blatt'] == 'pelargonie': _scheibe(_kipp(p, r, 26), M, ln / 2, r, c, tuple(x * 1.25 for x in c), tuple(x * .62 for x in c), 7, .16, kerbe=.55)
            elif sp['blatt'] == 'efeu': _efeu(_kipp(p, r, 20, r.gauss(math.pi if sz else 0, .6)), M, ln / 1.35, c, r)
            else: F.blade(_kipp(p, r, 24, r.gauss(0, 1.1)), M, ln, ln * sp.get('ratio', .55), tuple(x * .85 for x in c), c, .2, 4)
    bl = sp.get('bluete'); br = sp.get('br', .03)
    for p in streu(sp.get('nd', 0), sp.get('unten', .3), .94, (.036, .05), .92):
        if bl == 'dolde':  # Ball aus vielen kleinen Blüten, ein paar Knospen am Rand
            W.tube([(p.x * .6, p.y * .35, .01), (p.x * .85, p.y * .75, .03), tuple(p)], [.0019, .0017, .0014], 4, sc); n = sp.get('je', 22); t0 = r.uniform(.88, 1.1)
            for i in range(n): a = i * 2.39996; q = math.sqrt((i + .5) / n); u = p + Vector((math.cos(a) * q * br * t0, math.sin(a) * q * br * .86 * t0, math.sqrt(max(0., 1 - q * q)) * br * .7)); F.blossom(Matrix.Translation(u) @ Matrix.Rotation(math.radians(q * 48), 4, Vector((-math.sin(a), math.cos(a), 0))) @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z'), M, r, sp.get('einzel', .0125) * r.uniform(.85, 1.1), F.hsv(r, tuple(x * (1.06 - .3 * q) for x in sp['bcol']), .008, .06, .1), sp['bcore'])
        elif bl == 'trichter': _scheibe(_kipp(p, r, 24), M, br * r.uniform(.8, 1.08), r, F.hsv(r, sp['bcol'], .008, .07, .08), sp['bcore'], None, 5, .13, 30, .22)
        else: F.blossom(_kipp(p, r, 26), M, r, br * r.uniform(.8, 1.15), F.hsv(r, sp['bcol'], .01, .08, .08), sp['bcore'])
    return X._karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 760), sp.get('maxpx', 512), .004)

def gefaess(sp, name, lib):
    """Gemalte Oberfläche eines Gefäßes, quer spiegelbar. art: ton (Terrakotta mit Kalkschleier und Moos am Fuß), kokos (Fasermatte im Drahtkorb), holz (Kasten, matt gestrichen)"""
    w, h = sp['px']; yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1); fein = np.random.default_rng(sp.get('seed', 2)).normal(size=(h, w)); fein = (fein + np.roll(fein, 1, 1) + np.roll(fein, 1, 0)) / 3; a = X._rausch(h, w, 5, 5, 3)[..., None]; hgt = np.zeros((h, w), np.float32); base = np.array(sp['col'], np.float32)[None, None]
    if sp['art'] == 'ton':
        kalk = np.clip(X._rausch(h, w, 3, 3, 8) * 1.7 - .9 + (yy > .74) * .12, 0, 1)[..., None] * .5; moos = np.clip(.26 - yy + .2 * (a[..., 0] - .5), 0, 1)[..., None] * 1.7; c = base * (.84 + .28 * a) * (1 + .05 * fein[..., None]); c = c * (1 - kalk) + np.array([.74, .63, .54]) * kalk; c = c * (1 - moos) + np.array([.34, .31, .2]) * moos; rand = np.clip(1 - abs(yy - .74) / .025, 0, 1)[..., None]; c = c * (1 - .5 * rand); hgt = -rand[..., 0] * 1.4 + fein * .1
    elif sp['art'] == 'kokos':
        r = np.random.default_rng(4); c = np.repeat(np.repeat(base * .62, h, 0), w, 1).astype(np.float32)
        for _ in range(int(w * h / 26)):
            x, y, l, t = r.uniform(0, w), r.uniform(0, h), r.uniform(10, 30), r.uniform(-.7, .7); s = np.arange(int(l)); ix = (x + s * math.cos(t)).astype(int) % w; iy = np.clip((y + s * math.sin(t) + 2 * np.sin(s / 7 + x)).astype(int), 0, h - 1); c[iy, ix] = base[0, 0] * r.uniform(.6, 1.35); hgt[iy, ix] += .3
        for u in (.0, .333, .667, 1.): d = np.clip(1 - abs(xx - u) * w / 2.6, 0, 1)[..., None]; c = c * (1 - d) + np.array([.06, .07, .06]) * d; hgt += d[..., 0]  # Draht
        for v in (.06, .5, .95): d = np.clip(1 - abs(yy - v) * h / 2.6, 0, 1)[..., None]; c = c * (1 - d) + np.array([.06, .07, .06]) * d; hgt += d[..., 0]
    elif sp['art'] == 'glas':  # dunkel glasiert wie die Töpfe vor japanischen Häusern: die Glasur läuft oben heller ab
        lauf = np.clip((yy - .55 + .25 * (a[..., 0] - .5)) * 4, 0, 1)[..., None]; c = base * (.8 + .35 * a); c = c * (1 - .45 * lauf) + np.array([.3, .36, .35]) * .45 * lauf; rand = np.clip(1 - abs(yy - .9) / .03, 0, 1)[..., None]; c = c * (1 - .5 * rand); hgt = -rand[..., 0]
    else:
        c = base * (.92 + .13 * a) * (1 + .03 * fein[..., None]); kante = np.clip(1 - abs(yy - .86) / .02, 0, 1)[..., None]; fuss = np.clip(.16 - yy, 0, 1)[..., None]; c = c * (1 - .42 * kante) * (1 - 1.4 * fuss); hgt = -kante[..., 0] * 1.2 + fein * .05
    col = np.concatenate((np.clip(c, 0, 1), np.ones((h, w, 1), np.float32)), -1).astype(np.float32); return dict(name=name, col=col, nor=X._relief(hgt, .8), w=sp['m'][0], h=sp['m'][1], pivot=.5, r=[-sp['m'][0] / 2, sp['m'][0] / 2, 0, sp['m'][1]])

# ---------------------------------------------------------------- Netze
def _karte(g, cd, p, d, n, k, biege=0., reihen=1, licht=lambda z: .8, mitte=Vector((0, 0, 0)), flatter=1., mix=.35, H=.6, dreh=0.):
    """Zweigkarte ab p in Richtung d, Schauseite n. biege: Grad, um die sie sich zum Boden neigt. Die Lichtrichtung zeigt von der Mitte der Pflanze weg"""
    d = d.normalized(); x = d.cross(n); x = x.normalized() if x.length > .01 else Vector((1, 0, 0)); d = (Matrix.Rotation(dreh, 3, x.cross(d)) @ d).normalized() if dreh else d; x = d.cross(n).normalized() if d.cross(n).length > .01 else x; pts = [p.copy()]; L = cd['h'] * k; dd = d.copy(); c = math.radians(biege) / max(1, reihen)
    for _ in range(reihen):
        ab = -UP - dd * dd.dot(-UP)
        if ab.length > .05 and biege: dd = (dd * math.cos(c) + ab.normalized() * math.sin(c)).normalized()
        pts.append(pts[-1] + dd * (L / reihen))
    ns = [((q - mitte).normalized() * (1 - mix) + UP * mix + n * .25).normalized() for q in pts]
    X._strip(g, cd, pts, x, ns, cd['w'] * k, lambda q, t: (0., min(1., t * .5 * flatter), min(1., t * flatter), min(.94, licht(q))))
def _ring(g, cd, prof, n, v=(0., 1.), oben=None, licht=1.):
    """Gefäß als Drehkörper: prof = (Halbmesser, Höhe) von unten nach oben. oben: Deckel aus Erde bei dieser Stelle"""
    u0, v0, u1, v1 = cd['uv']; ev = .03 * (u1 - u0); u0 += ev; u1 -= ev; m = len(prof) - 1; b = len(g.p); z0, z1 = prof[0][1], prof[-1][1]
    for j, (R, z) in enumerate(prof):
        a, c = prof[max(0, j - 1)], prof[min(m, j + 1)]; dn = Vector((c[1] - a[1], -(c[0] - a[0]))).normalized()
        for i in range(n + 1): w = i / n * math.tau; s = abs(((i / 2) % 2) - 1); q = Vector((math.cos(w), math.sin(w), 0)); g.add(q * R + UP * z, (q * dn.x + UP * dn.y).normalized(), (u0 + (u1 - u0) * s, v0 + (v1 - v0) * (.02 + .96 * (v[0] + (v[1] - v[0]) * (z - z0) / max(.001, z1 - z0)))), (0, 0, 0, licht))
    for j in range(m):
        for i in range(n): a = b + j * (n + 1) + i; g.f.append((a, a + 1, a + n + 2)); g.f.append((a, a + n + 2, a + n + 1))
def _kern(g, cd, mitte, R, Rz, n, ringe, dunkel=.3):
    """Dunkler Laubkörper im Inneren, damit man nirgends hindurchsieht: Kugel, mit der dichten Mitte einer Zweigkarte bezogen"""
    u0, v0, u1, v1 = cd['uv']; mu, mv = (u0 + u1) / 2, v0 + (v1 - v0) * .42; du, dv = (u1 - u0) * .2, (v1 - v0) * .2; b = len(g.p); tri = lambda q: abs((q % 2.) - 1.) * 2 - 1
    for j in range(ringe + 1):
        e = -math.pi / 2 + math.pi * j / ringe
        for i in range(n + 1): a = i / n * math.tau; q = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); g.add(mitte + Vector((q.x * R, q.y * R, q.z * Rz)), q, (mu + du * tri(i), mv + dv * tri(j)), (0, 0, 0, dunkel * (.7 + .3 * q.z)))
    for j in range(ringe):
        for i in range(n):
            a = b + j * (n + 1) + i
            if j: g.f.append((a, a + 1, a + n + 2))
            if j < ringe - 1: g.f.append((a, a + n + 2, a + n + 1))
def _kugelkarten(g, cards, namen, r, mitte, R, Rz, n, k, licht, kipp=(12, 42), von=-.9, bis=1., flatter=.5, reihen=1):
    """Karten wie Schuppen auf einer Kugel, jede etwas abgehoben: aus der Nähe Zweige, im Umriss ein weicher Rand"""
    for i in range(n):
        z = von + (bis - von) * (i + .5) / n; a = i * 2.39996 + r.uniform(-.25, .25); c = math.sqrt(max(0., 1 - z * z)); q = Vector((math.cos(a) * c, math.sin(a) * c, z)); t = Vector((-math.sin(a), math.cos(a), 0)); hoch = q.cross(t) * (1 if q.cross(t).z >= 0 else -1); w = r.uniform(-.9, .9) if z < .8 else r.uniform(0, 6.3); d = (hoch * math.cos(w) + t * math.sin(w)).normalized(); f = math.radians(r.uniform(*kipp)); dd = (d * math.cos(f) + q * math.sin(f)).normalized(); nn = (q * math.cos(f) - d * math.sin(f)).normalized(); cd = cards[namen[i % len(namen)]]; kk = k * r.uniform(.88, 1.14)
        _karte(g, cd, mitte + Vector((q.x * R, q.y * R, q.z * Rz)) - d * (cd['h'] * kk * .42), dd, nn, kk, licht=licht, mitte=mitte, reihen=reihen, biege=10 * (reihen > 1), flatter=flatter)

def hauspflanze(S, seed, bilder, tile, reiser):
    """S: form ('ampel', 'kugel', 'kasten', 'topf'), laub (Karten oben), haeng (Karten, die über den Rand fallen), gefaess (Karte). Vorn ist -y (im Browser +z). Der Kasten ist ein Stück von 50 cm, der Browser reiht sie auf"""
    cards = bilder['ast']; f = S['form']; gf = cards.get(S.get('gefaess')); out = {}
    for lod in (0, 1):
        r = random.Random(seed); g = G.Geo(); nah = lod == 0; laub = S['laub']; hg = S.get('haeng', [])
        if f == 'ampel':
            mi = Vector((0, 0, -.27)); licht = lambda q: .3 + .64 * max(0., min(1., (q.z + .52) / .42)); _ring(g, gf, [(.05, -.45), (.125, -.41), (.17, -.33), (.185, -.27)] if nah else [(.09, -.44), (.185, -.27)], 10 if nah else 6)
            _kern(g, cards[laub[0]], mi + UP * .02, .15, .12, 7 if nah else 5, 4 if nah else 3)
            _kugelkarten(g, cards, laub, r, mi + UP * .02, .165, .15, 21 if nah else 6, .92 if nah else 1.55, licht, von=-.15, flatter=.6)
            for i in range(15 if nah else 7):
                a = i * 2.39996 + r.uniform(-.2, .2); q = Vector((math.cos(a), math.sin(a), 0)); cd = cards[hg[i % len(hg)]]; k = r.uniform(.72, 1.05) * min(1., .34 / cd['h']); el = math.radians(r.uniform(-5, 40)); d = (q * math.cos(el) + UP * math.sin(el)).normalized(); _karte(g, cd, mi + q * r.uniform(.1, .165) + UP * .03, d, (UP * math.cos(el) - q * math.sin(el)).normalized(), k, 118 if nah else 80, 3 if nah else 1, licht, mi, .9, .15)
        elif f == 'kugel':
            mi = Vector((0, 0, S['r'] * .98)); R = S['r']; licht = lambda q: .26 + .68 * max(0., min(1., q.z / (2 * R))) ** .8; _kern(g, cards[laub[0]], mi, R * .92, R * .92, 9 if nah else 7, 5 if nah else 4, .42); _kugelkarten(g, cards, laub, r, mi, R * .93, R * .93, 92 if nah else 12, S.get('k', .72) * (1 if nah else 1.75), licht, (3, 17) if nah else (0, 9), von=-.78, flatter=.2)
        elif f == 'kasten':
            u0, v0, u1, v1 = gf['uv']; Bk, Tk, Hk = .5, .18, .16; nr = [((-Bk / 2, 0, 0), (Bk / 2, 0, 0))]; qu = lambda pts, n, us=(0., 1.), vs=(0., 1.), l=1.: (lambda b: g.f.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)]))([g.add(p, n, (u0 + (u1 - u0) * (.02 + .96 * u), v0 + (v1 - v0) * (.02 + .96 * v)), (0, 0, 0, l)) for p, (u, v) in zip(pts, ((us[0], vs[0]), (us[1], vs[0]), (us[1], vs[1]), (us[0], vs[1])))][0])
            h_ = Bk / 2; qu([(-h_, -Tk + .015, 0), (h_, -Tk + .015, 0), (h_, -Tk, Hk), (-h_, -Tk, Hk)], (0, -1, 0))
            if nah: qu([(h_, -Tk + .015, 0), (h_, 0, 0), (h_, 0, Hk), (h_, -Tk, Hk)], (1, 0, 0), (0, .36)); qu([(-h_, 0, 0), (-h_, -Tk + .015, 0), (-h_, -Tk, Hk), (-h_, 0, Hk)], (-1, 0, 0), (0, .36)); qu([(-h_, 0, 0), (h_, 0, 0), (h_, -Tk + .015, 0), (-h_, -Tk + .015, 0)], (0, 0, -1), (0, 1), (.2, .3))
            else: qu([(h_, -Tk, 0), (h_, 0, 0), (h_, 0, Hk), (h_, -Tk, Hk)], (1, 0, 0), (0, .36)); qu([(-h_, 0, 0), (-h_, -Tk, 0), (-h_, -Tk, Hk), (-h_, 0, Hk)], (-1, 0, 0), (0, .36))
            mi = Vector((0, -Tk * .4, Hk - .1)); hl = S.get('hoch', 1.); licht = lambda q: .32 + .62 * max(0., min(1., (q.z - Hk + .12) / .34)); n = S.get('n', 15) if nah else 3
            for i in range(n):  # drei Reihen: hinten steil, vorn über den Kasten geneigt
                re = i % 3; x = ((i // 3 + .5 + (re - 1) * .22) / math.ceil(n / 3) - .5) * Bk if nah else (i - 1) * Bk / 3; y = (-.05, -.095, -.14)[re] if nah else -.1; neig = math.radians((3, 13, 28)[re] + r.uniform(-6, 6)) if nah else math.radians((10, 22, 10)[i]); z = r.uniform(-.22, .22); d = Vector((z, -math.sin(neig), math.cos(neig))).normalized(); nn = Vector((r.uniform(-.35, .35), -math.cos(neig), math.sin(neig) + .15)).normalized(); cd = cards[laub[i % len(laub)]]; _karte(g, cd, Vector((x, y, Hk - .035)), d, nn, hl * r.uniform(.85, 1.1) * (1 if nah else 1.12), 14, 2 if nah else 1, licht, mi + Vector((x, 0, 0)), .6, .4)
            if nah: _strip_erde(g, cards[laub[0]], Bk, Tk, Hk)
            for i in range((S.get('nh', 6) if nah else 2) if hg else 0):
                m = S.get('nh', 6) if nah else 2; cd = cards[hg[i % len(hg)]]; x = ((i + .5) / m - .5) * Bk + r.uniform(-.02, .02); k = r.uniform(.6, 1.05) * S.get('lang', 1.) * (1 if nah else 1.15); el = math.radians(r.uniform(5, 30)); d = Vector((r.uniform(-.25, .25), -math.cos(el), math.sin(el))).normalized(); _karte(g, cd, Vector((x, -Tk + .04, Hk - .02)), d, Vector((0, -math.sin(el), math.cos(el))), k, 122 if nah else 84, 3 if nah else 1, licht, mi + Vector((x, 0, 0)), .9, .1)
        elif f == 'topf':
            hT, R = S['topf']; prof = [(R * .7, 0), (R * .93, hT * .72), (R * 1.02, hT * .74), (R * 1.05, hT)] if nah else [(R * .7, 0), (R * 1.03, hT)]; _ring(g, gf, prof, 14 if nah else 7); K = S['r']; mi = Vector((0, 0, hT + K * S.get('sitz', .9))); licht = lambda q: .28 + .66 * max(0., min(1., (q.z - hT) / (2 * K)))
            _kern(g, cards[laub[0]], mi, K * S.get('kern', .86), K * S.get('kern', .86) * S.get('zk', 1.), 9 if nah else 6, 5 if nah else 4, .45); _kugelkarten(g, cards, laub, r, mi, K * .84, K * .84 * S.get('zk', 1.), S.get('n', 54) if nah else 10, S.get('k', .9) * (1 if nah else 1.55), licht, S.get('kipp', (3, 17)) if nah else (0, 12), von=S.get('von', -.7), flatter=S.get('flatter', .25))
            b = len(g.p); u0, v0, u1, v1 = cards[laub[0]]['uv']  # Erde im Topf, dunkel
            if nah:
                for i in range(8): a = i / 8 * math.tau; g.add((math.cos(a) * R, math.sin(a) * R, hT * .93), (0, 0, 1), (u0 + (u1 - u0) * (.5 + .1 * math.cos(a)), v0 + (v1 - v0) * (.4 + .1 * math.sin(a))), (0, 0, 0, .12))
                g.f += [(b, b + i, b + i + 1) for i in range(1, 7)]
        elif f == 'wand':  # Kletterstrauch vor der Wand: ein knorriger Stamm, oben eine breite Krone, die sich nach vorn überneigt
            Bw, Hw = S['mass']; mi = Vector((0, .1, Hw * .6)); licht = lambda q: .5 + .44 * max(0., min(1., (-q.y) / .3 * .5 + q.z / Hw * .5)); u0, v0, u1, v1 = gf['uv']; b0 = len(g.p); st = [Vector((.05, -.08, 0)), Vector((-.04, -.1, Hw * .22)), Vector((.05, -.09, Hw * .45)), Vector((0, -.1, Hw * .7))]; n = 5 if nah else 3
            for j, p in enumerate(st):
                for i in range(n + 1): w = i / n * math.tau; q = Vector((math.cos(w), math.sin(w), 0)); g.add(p + q * (.04 - .008 * j), q, (u0 + (u1 - u0) * (.08 + .2 * (i % 2)), v0 + (v1 - v0) * (.1 + .25 * j)), (0, 0, 0, 1.))
            for j in range(3):
                for i in range(n): a = b0 + j * (n + 1) + i; g.f += [(a, a + 1, a + n + 2), (a, a + n + 2, a + n + 1)]
            N = S.get('n', 46) if nah else 9
            for i in range(N):
                t = (i + .5) / N; z = Hw * (.3 + .68 * t); halb = Bw / 2 * (.35 + 1.3 * t if t < .5 else 1. - .5 * (t - .5)); x = (((i * .618034) % 1.) * 2 - 1) * halb; tief = .1 + .2 * (1 - (x / halb) ** 2) * min(1., t * 2.2); el = math.radians(r.uniform(-20, 62)); q = Vector((x / Bw * 1.5 + r.uniform(-.35, .35), -math.cos(el), math.sin(el))).normalized(); w = r.uniform(-1.1, 1.1); d = Vector((math.sin(w), -.28, math.cos(w) if z > Hw * .55 else math.cos(w) * .4 - .5)).normalized(); cd = cards[laub[i % len(laub)]]; k = r.uniform(.85, 1.15) * (1 if nah else 2.1); _karte(g, cd, Vector((x, -tief * r.uniform(.6, 1.1), z)) - d * (cd['h'] * k * .45), d, Vector((q.x, min(-.35, q.y), max(.1, q.z))).normalized(), k, 26 if nah else 0, 2 if nah else 1, licht, mi, .8, .3)
        out[lod] = g; print(f'  Hauspflanze Stufe {lod}: {g.tris()} Dreiecke', flush=True)
    zz = [p[2] for p in out[0].p]; return dict(nah=(G.Geo(), out[0]), mittel=(G.Geo(), out[1]), r=max(math.hypot(p[0], p[1]) for p in out[0].p), hoch=max(zz) - min(zz))
def _strip_erde(g, cd, B, T, H):
    """Dunkles Laub und Erde als Boden im Kasten, zwei Dreiecke"""
    u0, v0, u1, v1 = cd['uv']; b = len(g.p)
    for x, y, u, v in ((-B / 2, -T, .3, .3), (B / 2, -T, .7, .3), (B / 2, 0, .7, .5), (-B / 2, 0, .3, .5)): g.add((x, y, H - .02), (0, 0, 1), (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v), (0, 0, 0, .15))
    g.f += [(b, b + 1, b + 2), (b, b + 2, b + 3)]

X.BAU.update(balkon=balkon, gefaess=gefaess, hauspflanze=hauspflanze)

# ---------------------------------------------------------------- Maße und Farben. Namen wie HAUSPFLANZEN in src/welt/hauspflanzen.ts
_k = dict(nurast=1, grob=1, ppm=800)
_ger = dict(_k, bau='balkon', B=.27, H=.31, blatt='pelargonie', bl=.062, nb=64, col=(.13, .23, .05), bluete='dolde', unten=.52, nd=5, br=.036)
_pet = dict(_k, bau='balkon', B=.24, H=.22, blatt='oval', bl=.042, nb=130, col=(.13, .24, .05), bluete='trichter', unten=.16, nd=17, br=.03)
_ran = dict(_k, bau='balkon', B=.17, H=.36, spitz=1, stiele=5, blatt='oval', bl=.03, nb=190, col=(.13, .24, .055), bluete='trichter', unten=.1, nd=17, br=.023)
A.KARTEN.update({
    'ger_rot': dict(_ger, bcol=(.52, .012, .012), bcore=(.4, .01, .01), seed=3), 'ger_rosa': dict(_ger, bcol=(.56, .16, .26), bcore=(.42, .06, .14), seed=5), 'ger_laub': dict(_ger, nd=0, H=.22, nb=60, seed=7),
    'pet_rot': dict(_pet, bcol=(.46, .02, .11), bcore=(.18, .004, .04), seed=11), 'pet_lila': dict(_pet, bcol=(.18, .045, .32), bcore=(.09, .015, .2), seed=12), 'pet_weiss': dict(_pet, bcol=(.56, .56, .52), bcore=(.46, .49, .24), seed=13),
    'ran_rot': dict(_ran, bcol=(.46, .022, .11), bcore=(.18, .005, .04), seed=21), 'ran_lila': dict(_ran, bcol=(.2, .055, .35), bcore=(.1, .02, .22), seed=22), 'ran_weiss': dict(_ran, bcol=(.56, .56, .52), bcore=(.46, .49, .24), seed=23),
    'ran_efeu': dict(_ran, B=.15, H=.42, blatt='efeu', bl=.044, nb=100, nd=0, stiele=4, col=(.075, .15, .035), seed=24),
    'buchsk': dict(_pet, B=.17, H=.17, bl=.019, ratio=.62, nb=460, nd=0, stiele=16, col=(.1, .17, .035), seed=31), 'lorbeer': dict(_pet, B=.3, H=.34, bl=.085, ratio=.36, nb=130, nd=0, stiele=8, col=(.1, .175, .04), seed=32),
    'boug': dict(_pet, B=.34, H=.36, bl=.045, nb=110, bluete='klein', unten=.12, nd=95, br=.021, bcol=(.5, .03, .22), bcore=(.6, .52, .3), seed=41),
    'g_glas': dict(_k, bau='gefaess', art='glas', px=(128, 96), m=(.25, .2), col=(.13, .19, .21)),
    'g_ton': dict(_k, bau='gefaess', art='ton', px=(160, 160), m=(.25, .25), col=(.6, .35, .23)), 'g_kokos': dict(_k, bau='gefaess', art='kokos', px=(160, 128), m=(.25, .2), col=(.55, .39, .24)), 'g_holz': dict(_k, bau='gefaess', art='holz', px=(192, 80), m=(.5, .2), col=(.2, .225, .19)),
})
def _haus(name, form, laub, haeng=(), gefaess=None, **w): return dict(dict(name=name, form=form, bau='hauspflanze', laub=list(laub), haeng=list(haeng), gefaess=gefaess, karten=list(dict.fromkeys([*laub, *haeng, *([gefaess] if gefaess else [])])), rinde='busch', var=1, weit=1, fern=False, wind=(0, .035, .012)), **w)
HAUS = {
    **{f'ampel_{f}': _haus(f'Blumenampel {f}', 'ampel', [f'pet_{f}'], [f'ran_{f}', f'ran_{f}', 'ran_efeu'], 'g_kokos', wind=(0, .045, .014)) for f in ('rot', 'lila', 'weiss')},
    'kugel': _haus('Buchskugel', 'kugel', ['buchsk'], r=.3, wind=(0, .01, .004)),
    'kasten_rot': _haus('Blumenkasten rot', 'kasten', ['ger_rot', 'ger_rot', 'ger_laub'], ['ger_rot', 'ger_laub', 'ger_rot'], 'g_holz', nh=5, lang=.72), 'kasten_rosa': _haus('Blumenkasten rosa', 'kasten', ['ger_rosa', 'ger_rosa', 'ger_laub'], ['ger_rosa', 'ran_efeu', 'ger_rosa'], 'g_holz', nh=5, lang=.72),
    'kasten_bunt': _haus('Blumenkasten bunt', 'kasten', ['ger_rot', 'pet_weiss', 'ger_rosa', 'pet_lila', 'ger_laub'], ['ran_lila', 'ran_weiss', 'ran_efeu'], 'g_holz', nh=6, lang=.8), 'kasten_gruen': _haus('Kasten mit hängendem Grün', 'kasten', ['ger_laub'], ['ran_efeu'], 'g_holz', nh=11, lang=1.35, hoch=.8),
    'topf_buchs': _haus('Buchs im Tontopf', 'topf', ['buchsk'], (), 'g_ton', topf=(.3, .17), r=.23, sitz=.86, n=62, k=.72, wind=(0, .01, .004)), 'topf_strauch': _haus('Lorbeer im Tontopf', 'topf', ['lorbeer'], (), 'g_ton', topf=(.36, .2), r=.3, sitz=1.08, zk=1.25, n=48, k=.78, kern=.74, von=-.55, kipp=(8, 34), flatter=.6, wind=(0, .03, .01)),
    'bougainvillea': _haus('Bougainvillea an der Wand', 'wand', ['boug'], (), 'g_kokos', mass=(1.7, 2.6), wind=(0, .02, .012)), 'topf_japan': _haus('Glasierter Topf', 'topf', ['lorbeer'], (), 'g_glas', topf=(.22, .15), r=.17, sitz=.95, zk=1.2, n=28, k=.48, kern=.66, von=-.5, kipp=(8, 40), flatter=.6, wind=(0, .02, .01)),
}
A.ARTEN.update(HAUS); A.PAKETE['haus'] = A.paket('Pflanzen an Häusern', list(HAUS), ast=(1024, 256), astk=1.)
