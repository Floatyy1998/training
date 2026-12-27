# Pflanzen der 3D-Welt: besondere Formen, die nicht wie ein Baum mit Ästen wachsen (Palme, Kaktus, Bambushorst, Büschel am Boden),
# dazu gezeichnete Karten (Grasbüschel, Blumen, Schilf) und gemalte Rinden (Birke, Bambus, Kaktus).
import math, random
import numpy as np
from mathutils import Vector, Matrix
import flora_lib as F, flora_wuchs as G

UP = G.UP

# ---------------------------------------------------------------- Karten (flach in der Ebene x/y, Fuß im Ursprung)
def _karte(meshes, name, ppm, maxpx=1024, pad=.012):
    objs, cms, nms = [], [], []; vs = []
    for m, kind in meshes:
        if not m.v: continue
        objs.append(m.object(kind, [])); cms.append([F.mat_plain(kind)]); nms.append([F.mat_normal(kind + '_n')]); vs += m.v
    v = np.array(vs); fr = (v[:, 0].min() - pad, v[:, 0].max() + pad, min(0, v[:, 1].min()) - .002, v[:, 1].max() + pad)
    return F.card(objs, cms, nms, fr, ppm, name, maxpx)

def faecher(sp, name, lib):
    """Grasbüschel: Halme fächern vom Fuß auf. sp: n Halme, len (von, bis), breit, weit (Öffnung in Grad), col, col2 (Spitze), ähren (Anteil mit Rispe), ährencol"""
    r = random.Random(sp.get('seed', 3)); M = F.Mesh(); tj = sp.get('jit', (.02, .15, .18))
    for i in range(sp.get('n', 26)):
        a = math.radians(r.gauss(0, sp.get('weit', 22))); ln = r.uniform(*sp['len']); R = Matrix.Translation((r.uniform(-.03, .03), 0, r.uniform(-.01, .01))) @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Rotation(math.radians(r.gauss(0, 14)), 4, 'Y')
        F.blade(R, M, ln, sp.get('breit', .012) * r.uniform(.7, 1.3), F.hsv(r, sp['col'], *tj), F.hsv(r, sp.get('col2', sp['col']), *tj), r.uniform(.05, .3), 5)
        if r.random() < sp.get('aehren', 0): F.blade(R @ Matrix.Translation((0, ln * .9, 0)), M, ln * .22, .02, F.hsv(r, sp['aehrencol'], .01, .1, .1), F.hsv(r, sp['aehrencol'], .01, .1, .1), .1, 3)
    return _karte([(M, 'farbe')], name, sp.get('ppm', 420), sp.get('maxpx', 512))

def blumen(sp, name, lib):
    """Blumen: Stängel mit Blüte obenauf und ein paar Blättern am Fuß. sp: n, hoch (von, bis), col (Blüte), core (Mitte), blatt (Farbe), r (Blütenradius)"""
    r = random.Random(sp.get('seed', 4)); M = F.Mesh(); W = F.Mesh(); tj = (.02, .12, .14)
    for i in range(sp.get('n', 7)):
        x = r.uniform(-.14, .14); h = r.uniform(*sp['hoch']); lean = r.uniform(-.12, .12); top = (x + lean * h, h, 0)
        W.tube([(x, 0, 0), (x + lean * h * .4, h * .5, 0), top], [.004, .003, .0025], 4, (.25, .42, .16))
        for k in range(r.randint(1, 3)): F.blossom(Matrix.Translation((top[0] + r.uniform(-.03, .03) * k, top[1] - k * .04, .01 + k * .004)) @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z'), M, r, sp.get('r', .028) * r.uniform(.8, 1.2), sp['col'], sp.get('core', (.9, .7, .1)))
        for k in range(3): F.blade(Matrix.Translation((x, h * r.uniform(.05, .45), 0)) @ Matrix.Rotation(r.choice((-1, 1)) * math.radians(r.uniform(35, 75)), 4, 'Z'), M, r.uniform(.07, .14), .022, F.hsv(r, sp.get('blatt', (.2, .42, .12)), *tj), F.hsv(r, sp.get('blatt', (.24, .48, .14)), *tj), .2, 3)
    for i in range(10): F.blade(Matrix.Translation((r.uniform(-.15, .15), 0, 0)) @ Matrix.Rotation(math.radians(r.gauss(0, 30)), 4, 'Z'), M, r.uniform(.12, .26), .012, F.hsv(r, (.22, .44, .12), *tj), F.hsv(r, (.3, .52, .16), *tj), .2, 4)
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 520), sp.get('maxpx', 512))

def schilf(sp, name, lib):
    """Schilf: hohe Halme mit langen Blättern und brauner Rispe"""
    r = random.Random(sp.get('seed', 6)); M = F.Mesh(); W = F.Mesh(); tj = (.02, .12, .14)
    for i in range(sp.get('n', 6)):
        x = r.uniform(-.25, .25); h = r.uniform(*sp['hoch']); lean = r.uniform(-.06, .06); pts = [(x + lean * h * (t ** 1.6), h * t, 0) for t in (0, .25, .5, .75, 1)]
        W.tube(pts, [.006, .0055, .005, .004, .003], 4, sp.get('halm', (.42, .5, .22)))
        for k in range(r.randint(5, 8)):
            t = r.uniform(.15, .85); p = (x + lean * h * (t ** 1.6), h * t, 0); F.blade(Matrix.Translation(p) @ Matrix.Rotation(r.choice((-1, 1)) * math.radians(r.uniform(18, 42)), 4, 'Z'), M, r.uniform(.3, .5), .024, F.hsv(r, sp['col'], *tj), F.hsv(r, sp.get('col2', sp['col']), *tj), .35, 5)
        if r.random() < sp.get('rispen', .7):
            for k in range(7): F.blade(Matrix.Translation(pts[-1]) @ Matrix.Rotation(math.radians(r.gauss(lean * 60, 16)), 4, 'Z'), M, r.uniform(.16, .3), .03, F.hsv(r, sp.get('rispe', (.38, .26, .16)), .01, .1, .12), F.hsv(r, sp.get('rispe2', (.55, .44, .3)), .01, .1, .12), .2, 3)
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 230), sp.get('maxpx', 640))

# ---------------------------------------------------------------- Pflanzen
def _strip(g, cd, pts, x, n, w, wfun, vspan=(0., 1.)):
    """Band entlang pts (Karte der Länge nach gebogen). x: Querrichtung, n: Flächenrichtung je Punkt"""
    u0, v0, u1, v1 = cd['uv']; m = len(pts) - 1; ix = []
    for j, p in enumerate(pts):
        t = j / m; tv = vspan[0] + (vspan[1] - vspan[0]) * t
        for sx in (0., 1.): ix.append(g.add(p + x * ((sx - cd['pivot']) * w), n[j], (u0 + (u1 - u0) * sx, v0 + (v1 - v0) * tv), wfun(p, t)))
    for j in range(m): a = ix[j * 2]; g.f.append((a, a + 1, a + 3)); g.f.append((a, a + 3, a + 2))

def _wedel(g, cd, pts, x, n, w, wfun, hang):
    """Wie _strip, aber an der Mittelrippe geknickt: hang > 0 lässt die Fiedern beidseits hängen (Kokos), hang < 0 stellt sie auf (Dattel)"""
    u0, v0, u1, v1 = cd['uv']; m = len(pts) - 1; pv = cd['pivot']; ix = []; k = 1 / math.sqrt(1 + hang * hang)
    for j, p in enumerate(pts):
        t = j / m; nj = n[j]
        for sx, e, sg in ((0., 1, -1), (pv, 0, -1), (pv, 0, 1), (1., 1, 1)):
            off = abs(sx - pv) * w; q = p + x * (sg * off * k) - nj * (off * k * hang * e); nn = (nj + x * (sg * hang * .8)).normalized(); nn = (nn * .6 + UP * .4).normalized()
            ix.append(g.add(q, nn, (u0 + (u1 - u0) * sx, v0 + (v1 - v0) * t), wfun(q, t)))
    for j in range(m):
        for h in (0, 2): a = ix[j * 4 + h]; g.f.append((a, a + 1, a + 5)); g.f.append((a, a + 5, a + 4))

def palme(S, seed, cards, tile):
    """Palme: schlanker Stamm, oben ein Schopf aus Wedeln, die jungen steil, die alten hängend. S: H, stamm (Radius in m), bogen (Krümmung des Stamms), wedel (Anzahl), karte, lang (Faktor auf die Karte), fall (wie stark die Wedel überhängen), kugel (wie weit der Schopf nach unten reicht, in Grad)"""
    r = random.Random(seed); H = r.uniform(*S['H']); cd = cards[S['karte']]; k = r.uniform(*S.get('lang', (.9, 1.1))); fl = cd['h'] * k; fw = cd['w'] * k; top = H - fl * .55; R0 = S['stamm'] * r.uniform(.9, 1.1); res = {}
    az = r.uniform(0, math.tau); bow = S.get('bogen', 0.) * r.uniform(.5, 1.3); lean = Vector((math.cos(az), math.sin(az), 0)); n = 12; pts = []; rad = []
    for i in range(n + 1): t = i / n; pts.append(Vector((0, 0, -.3 + (top + .3) * t)) + lean * (bow * top * (t ** 1.8))); rad.append(R0 * (1 + .5 * math.exp(-t * 14)) * (1 - .22 * t) * (1 + S.get('wulst', 0.) * math.exp(-((t - 1) * 9) ** 2)))
    head = pts[-1]; hd = (pts[-1] - pts[-2]).normalized()
    for lod in (0, 1):
        w = G.Geo(); G.tube(w, pts, rad, 10 if lod == 0 else 5, tile, lambda i: (min(1., (max(0., pts[i].z) / H) ** 2), 0., 0., 1 - .25 * (i / n) ** 6), keep=1 if lod == 0 else 3); g = G.Geo(); rr = random.Random(seed + 5); N = S['wedel']; step = 1 if lod == 0 else 2; segs = 6 if lod == 0 else 3
        for i in range(N):
            a = i * 2.39996 + rr.uniform(-.2, .2); age = (i + .5) / N; el = math.radians(78 - (78 + S.get('kugel', 30)) * age ** 1.15 + rr.uniform(-6, 6)); fall = math.radians(S.get('fall', 70) * (.55 + .7 * age) * rr.uniform(.8, 1.2)); kk = rr.uniform(.82, 1.08) * (1.25 if lod and i % step == 0 else 1)
            if i % step: continue
            side = Vector((math.cos(a), math.sin(a), 0)); d = (side * math.cos(el) + UP * math.sin(el)).normalized(); x = d.cross(UP).normalized() if abs(d.z) < .99 else Vector((1, 0, 0)); p = head + hd * rr.uniform(-.15, .1); fp = [p.copy()]; fn = []; dd = d.copy()
            for j in range(segs): c = fall / segs * (.4 + 1.2 * j / segs); nn = x.cross(dd).normalized(); nn = nn if nn.z > 0 else -nn; fn.append(nn); dd = (dd * math.cos(c) - nn * math.sin(c)).normalized(); p = p + dd * (fl * kk / segs); fp.append(p.copy())
            nn = x.cross(dd).normalized(); fn.append(nn if nn.z > 0 else -nn); sh = .55 + .45 * (1 - age)
            _wedel(g, cd, fp, x, fn, fw * kk, lambda p, t, sh=sh: (min(1., (max(0., p.z) / H) ** 2), .25 + .5 * t, t, sh * (.7 + .3 * t)), S.get('haenge', 0.))
        res['nah' if lod == 0 else 'mittel'] = (w, g)
    allp = [Vector(p) for p in res['nah'][1].p]; res['r'] = max(math.hypot(p.x, p.y) for p in allp); res['h'] = max(p.z for p in allp); return res

def kaktus(S, seed, cards, tile):
    """Säulenkaktus mit Rippen und ein paar Armen, die erst waagrecht, dann nach oben wachsen"""
    r = random.Random(seed); H = r.uniform(*S['H']); R = S.get('dick', .2) * r.uniform(.9, 1.15); res = {}; cols = [( [Vector((0, 0, -.2 + (H + .2) * i / 9)) + Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)) * .015 * i for i in range(10)], R)]
    for i in range(r.randint(*S.get('arme', (1, 3)))):
        a = r.uniform(0, math.tau); z = H * r.uniform(.32, .6); side = Vector((math.cos(a), math.sin(a), 0)); out = R + r.uniform(.25, .5); up = H * r.uniform(.2, .45); ar = R * r.uniform(.55, .72); p = Vector((0, 0, z)) + side * (R * .6); pts = [p.copy()]
        for j in range(1, 5): t = j / 4; pts.append(Vector((0, 0, z + out * .35 * (1 - math.cos(t * math.pi / 2)))) + side * (R * .6 + out * math.sin(t * math.pi / 2)))
        for j in range(1, 5): pts.append(pts[4] + UP * (up * j / 4) + side * r.uniform(-.02, .02))
        cols.append((pts, ar))
    for lod in (0, 1):
        w = G.Geo()
        for pts, rr in cols:
            m = len(pts) - 1; rad = [rr * (1 - .45 * max(0., i / m - .82) / .18 * (max(0., i / m - .82) / .18)) * (.86 + .14 * min(1., i / m * 6)) for i in range(m + 1)]
            G.tube(w, pts, rad, 22 if lod == 0 else 10, math.tau * rr / 11, lambda i, pts=pts: (.0, 0., 0., .78 + .22 * min(1., pts[i].z / H * 1.5)), star=.09 if lod == 0 else .06)
            cap = pts[-1] + (pts[-1] - pts[-2]).normalized() * rad[-1] * .5; b = len(w.p) - (22 if lod == 0 else 10) - 1; c = w.add(cap, (0, 0, 1), (0, 0), (0, 0, 0, 1))
            for i in range(22 if lod == 0 else 10): w.f.append((b + i, b + i + 1, c))
        res['nah' if lod == 0 else 'mittel'] = (w, G.Geo())
    res['mittel'] = None if S.get('ohne_mittel') else res['mittel']; allp = [Vector(p) for p in res['nah'][0].p]; res['r'] = max(math.hypot(p.x, p.y) for p in allp); res['h'] = max(p.z for p in allp); return res

def bueschel(S, seed, cards, tile):
    """Kleines am Boden: Karten stehen als Rosette. S: karten (Namen), n (von, bis), neig (Grad zur Senkrechten, von, bis), blick ('oben': Fläche nach oben wie beim Farn, 'seite': stehend wie Gras), bogen (Überhang), size, kreis (Radius, in dem die Füße stehen), reihen"""
    r = random.Random(seed); g = G.Geo(); n = r.randint(*S['n']); rows = S.get('reihen', 3); hmax = 0; rmax = 0; names = S['varkarten'][(seed % 100) % len(S['varkarten'])] if S.get('varkarten') else S['karten']
    for i in range(n):
        cd = cards[r.choice(names)]; k = r.uniform(*S.get('size', (.8, 1.2))); a = i * 2.39996 + r.uniform(-.5, .5); el = math.radians(r.uniform(*S.get('neig', (5, 25)))); side = Vector((math.cos(a), math.sin(a), 0)); d = (UP * math.cos(el) + side * math.sin(el)).normalized()
        if S.get('blick', 'seite') == 'oben': x = side.cross(UP)
        else: bb = r.uniform(0, math.pi); x = Vector((math.cos(bb), math.sin(bb), 0))
        x = (x - d * x.dot(d)).normalized(); p = side * (S.get('kreis', .05) * r.uniform(.2, 1)) - UP * .02; pts = [p.copy()]; ns = []; dd = d.copy(); bow = math.radians(S.get('bogen', 30) * r.uniform(.6, 1.3)); L = cd['h'] * k; H0 = max(.2, L)
        for j in range(rows + 1):
            nn = x.cross(dd).normalized(); ns.append(nn if nn.dot(UP * .6 + side) > 0 else -nn)
            if j == rows: break
            q = UP - dd * dd.dot(UP); q = q.normalized() if q.length > .05 else -side; c = bow / rows * (.5 + j / rows); dd = (dd * math.cos(c) - q * math.sin(c)).normalized(); p = p + dd * (L / rows); pts.append(p.copy())
        _strip(g, cd, pts, x, [(q * (1 - S.get('mix', .6)) + UP * S.get('mix', .6)).normalized() for q in ns], cd['w'] * k, lambda p, t: (min(1., max(0., p.z / H0) ** 2), 0., t * S.get('flattern', .6), .62 + .38 * t))
        hmax = max(hmax, max(q.z for q in pts)); rmax = max(rmax, max(math.hypot(q.x, q.y) for q in pts) + cd['w'] * k * .3)
    return dict(nah=(G.Geo(), g), mittel=None, r=rmax, h=hmax)

def gruppe(S, seed, cards, tile):
    """Horst aus mehreren schlanken Stämmen (Bambus): jeder wächst als eigener kleiner Baum und neigt sich leicht nach außen"""
    r = random.Random(seed); n = r.randint(*S['gruppe']['n']); res = {'nah': (G.Geo(), G.Geo()), 'mittel': (G.Geo(), G.Geo())}; R = 0; H = 0; info = []
    for i in range(n):
        tr = G.Tree(S, seed * 31 + i); a = i * 2.39996 + r.uniform(-.4, .4); d = S['gruppe'].get('kreis', 1.) * math.sqrt((i + .5) / n); tilt = math.radians(S['gruppe'].get('neig', 6) * (i + .5) / n * r.uniform(.5, 1.4))
        M = Matrix.Translation((math.cos(a) * d, math.sin(a) * d, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z')
        for lod, key in ((0, 'nah'), (1, 'mittel')): res[key][0].join(tr.wood(lod, tile).moved(M)); res[key][1].join(tr.leaves(lod, cards, S.get('bend', .1), S.get('mix', .6)).moved(M))
        b = tr.bounds(); R = max(R, d + b[0] + b[1] * math.sin(tilt)); H = max(H, b[1]); info.append(tr.info)
    print('  Horst aus', n, 'Halmen;', info[0], flush=True); res['r'] = R; res['h'] = H; return res

BAU = dict(faecher=faecher, blumen=blumen, schilf=schilf, palme=palme, kaktus=kaktus, bueschel=bueschel, gruppe=gruppe)

# ---------------------------------------------------------------- Gemalte Rinden: geben (Farbe, Richtung) als Bilder zurück, Höhe x Breite x 4 bzw. 3, kachelbar
def _rausch(h, w, fy, fx, seed):
    """Kachelbares weiches Rauschen aus ein paar Wellen"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1); a = np.zeros((h, w), np.float32)
    for i in range(10): ky = int(r.integers(1, fy + 1)) * (1 if r.random() < .5 else -1); kx = int(r.integers(0, fx + 1)); a += np.sin(math.tau * (ky * y + kx * x) + r.uniform(0, math.tau)) / (1 + .25 * (abs(ky) + kx))
    return (a - a.min()) / (a.max() - a.min())
def _relief(hgt, k):
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * k; dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * k; n = np.stack((-dx, -dy, np.ones_like(dx)), -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return (n * .5 + .5).astype(np.float32)
def _bild(rgb): return np.concatenate((np.clip(rgb, 0, 1), np.ones(rgb.shape[:2] + (1,), np.float32)), -1).astype(np.float32)

def birke(spec):
    """Birkenrinde: weiß mit feinen waagrechten Strichen und schwarzen Narben"""
    h = w = 512; r = np.random.default_rng(5); base = .8 + .12 * _rausch(h, w, 6, 2, 1)[..., None] * np.array([1, .98, .93]); hgt = np.zeros((h, w), np.float32); yy, xx = np.mgrid[0:h, 0:w]
    for i in range(260):  # Korkwarzen: kurze dunkle Striche
        y, x, l = int(r.integers(0, h)), int(r.integers(0, w)), int(r.integers(6, 46)); xs = (np.arange(x, x + l)) % w; base[y, xs] *= r.uniform(.55, .8); base[(y + 1) % h, xs] *= .9; hgt[y, xs] -= .4
    for i in range(16):  # schwarze Narben, wo Äste saßen oder die Rinde aufgerissen ist
        cy, cx, a, b = r.integers(0, h), r.integers(0, w), r.uniform(14, 52), r.uniform(5, 16); dy = np.minimum(abs(yy - cy), h - abs(yy - cy)); dx = np.minimum(abs(xx - cx), w - abs(xx - cx)); m = np.clip(1.25 - ((dx / a) ** 2 + (dy / b) ** 2 + .35 * _rausch(h, w, 9, 9, 40 + i)), 0, 1)[..., None]; base = base * (1 - m) + np.array([.07, .065, .06]) * m; hgt -= m[..., 0] * 1.2
    return _bild(base), _relief(hgt, 1.4)

def bambus(spec):
    """Bambushalm: grün mit hellen Ringen an den Knoten (eine Kachel ist ein Halmstück mit zwei Knoten)"""
    h = w = 256; yy = np.mgrid[0:h, 0:w][0] / h; n = _rausch(h, w, 3, 2, 2)[..., None]; base = np.array([.33, .47, .16]) * (.85 + .3 * n) ; hgt = np.zeros((h, w), np.float32)
    for c in (.25, .75): d = abs(yy - c); ring = np.clip(1 - d / .012, 0, 1)[..., None]; halo = np.clip(1 - d / .06, 0, 1)[..., None]; base = base * (1 - .5 * halo) + np.array([.62, .64, .44]) * .5 * halo; base = base * (1 - ring) + np.array([.2, .2, .1]) * ring; hgt += ring[..., 0] * 1.5
    return _bild(base), _relief(hgt, 1.2)

def kaktushaut(spec):
    """Haut des Säulenkaktus: mattes Graugrün, heller auf den Rippen, mit Reihen kleiner Dornenpolster"""
    h = w = 256; yy, xx = np.mgrid[0:h, 0:w]; n = _rausch(h, w, 4, 3, 3)[..., None]; rib = (.5 + .5 * np.cos(xx / w * math.tau))[..., None]; base = np.array([.3, .42, .22]) * (.78 + .22 * n) * (.72 + .36 * rib); hgt = rib[..., 0] * .6
    for cx in (0,):
        for cy in range(8, h, 24): d = np.hypot(np.minimum(abs(xx - cx), w - abs(xx - cx)), abs(yy - cy)); m = np.clip(1 - d / 3.2, 0, 1)[..., None]; base = base * (1 - m) + np.array([.8, .76, .6]) * m; hgt += m[..., 0]
    return _bild(base), _relief(hgt, 1.)

MALEN = dict(birke=birke, bambus=bambus, kaktus=kaktushaut)
