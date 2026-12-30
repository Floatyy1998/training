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
        if r.random() < sp.get('aehren', 0):  # Halm mit feiner Rispe: der Halm ist überall gleich breit und trägt die Rispe bis oben, sonst schweben die Ähren in der Luft
            h = ln * r.uniform(.96, 1.14); c = F.hsv(r, sp['aehrencol'], .01, .1, .1); b = len(M.v); m = 5; bg = r.uniform(-.1, .1)
            for j in range(m + 1):
                for sx in (-1, 1): M.v.append(tuple(R @ Vector((bg * h * (j / m) ** 2 + sx * .0024, h * j / m, 0)))); M.uv.append((0, 0)); M.col.append(c)
            for j in range(m): q = b + j * 2; M.f.append((q, q + 1, q + 3)); M.f.append((q, q + 3, q + 2))
            for k in range(11):
                u = k / 10; t = .8 + .2 * u; F.blade(R @ Matrix.Translation((bg * h * t * t, h * t, 0)) @ Matrix.Rotation((-1) ** k * math.radians(r.uniform(7, 24) * (1.15 - u)), 4, 'Z'), M, r.uniform(.022, .042) * (1.2 - .5 * u), .0052, c, F.hsv(r, sp['aehrencol'], .01, .1, .12), .1, 2)
    return _karte([(M, 'farbe')], name, sp.get('ppm', 420), sp.get('maxpx', 512))

def blumen(sp, name, lib):
    """Blumen: Stängel mit Blüte obenauf und ein paar Blättern am Fuß. sp: n, hoch (von, bis), col (Blüte), core (Mitte), blatt (Farbe), r (Blütenradius)"""
    r = random.Random(sp.get('seed', 4)); M = F.Mesh(); W = F.Mesh(); tj = (.02, .12, .14)
    for i in range(sp.get('n', 7)):
        x = r.uniform(-.14, .14); h = r.uniform(*sp['hoch']); lean = r.uniform(-.12, .12); top = (x + lean * h, h, 0)
        W.tube([(x, 0, 0), (x + lean * h * .4, h * .5, 0), top], [.0055, .0046, .0042], 4, (.1, .14, .036))
        for k in range(r.randint(*sp.get('je', (1, 3)))): F.blossom(Matrix.Translation((top[0] + r.uniform(-.03, .03) * k, top[1] - k * .04, .01 + k * .004)) @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z'), M, r, sp.get('r', .028) * r.uniform(.8, 1.2), sp['col'], sp.get('core', (.9, .7, .1)))
        for k in range(3): F.blade(Matrix.Translation((x, h * r.uniform(.05, sp.get('laub', .45)), 0)) @ Matrix.Rotation(r.choice((-1, 1)) * math.radians(r.uniform(35, 75)), 4, 'Z'), M, r.uniform(.07, .14), .022, F.hsv(r, sp.get('blatt', (.085, .125, .028)), *tj), F.hsv(r, sp.get('blatt', (.11, .155, .036)), *tj), .2, 3)
    for i in range(10): F.blade(Matrix.Translation((r.uniform(-.15, .15), 0, 0)) @ Matrix.Rotation(math.radians(r.gauss(0, 30)), 4, 'Z'), M, r.uniform(.12, .26), .012, F.hsv(r, (.095, .13, .03), *tj), F.hsv(r, (.135, .175, .045), *tj), .2, 4)
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 520), sp.get('maxpx', 512))

def farnwedel(sp, name, lib):
    """Farnwedel, doppelt gefiedert wie beim Wurmfarn: Mittelrippe, beidseits Fiedern (im unteren Drittel am längsten), an jeder Fieder zwei Reihen kleiner Blättchen. sp: L, n Paare, len (längste Fieder), col, col2 (Spitze), blatt (Faktor auf die Blättchen, für Baumfarne), t0 (ab hier Fiedern), rippe (Faktor auf die Dicke der Mittelrippe: ist sie zu fein, schwebt der Wedel ohne Stiel am Stamm)"""
    r = random.Random(sp.get('seed', 5)); M = F.Mesh(); W = F.Mesh(); L = sp['L']; n = sp.get('n', 27); tj = sp.get('jit', (.012, .1, .14)); t0 = sp.get('t0', .15); bl = sp.get('blatt', 1.); rp = sp.get('rippe', 1.)
    ort = lambda t: Vector((.05 * L * math.sin(t * 2.4) * t, t * L, 0)); W.tube([tuple(ort(i / 12)) for i in range(13)], [(.0052 * (1.1 - i / 12) + .0007) * rp for i in range(13)], 4, sp.get('stemcol', (.16, .15, .04)))
    for i in range(n):
        t = t0 + (1 - t0) * ((i + .5) / n) ** .92; u = (t - t0) / (1 - t0); ln = sp['len'] * (.55 + 1.7 * u if u < .26 else (1 - ((u - .26) / .74) ** 1.35) + .03); p = ort(t)
        for sx in (-1, 1):
            a = sx * math.radians(80 - 32 * u + r.gauss(0, 3)); d = Vector((math.sin(a), math.cos(a), 0)); l = ln * r.uniform(.9, 1.06); W.tube([tuple(p), tuple(p + d * l * .6), tuple(p + d * l * .95)], [.0014, .001, .0004], 3, sp.get('stemcol', (.16, .15, .04))); m = max(3, int(l / (.0088 * bl))); c0 = F.hsv(r, sp['col'], *tj); c1 = F.hsv(r, sp['col2'], *tj)
            for k in range(m):
                s = (k + .6) / m; q = p + d * (l * s)
                for sy in (-1, 1): F.blade(Matrix.Translation(q + Vector((0, 0, r.uniform(-.002, .002)))) @ Matrix.Rotation(-(a + sy * math.radians(62)), 4, 'Z') @ Matrix.Rotation(math.radians(r.uniform(-16, 16)), 4, 'Y'), M, (.0185 * (1 - s ** 2.2) + .0035) * bl * min(1., l / (.07 * bl) + .25), .0088 * bl, c0, c1, .1, 3)
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 420), sp.get('maxpx', 640))

def schilf(sp, name, lib):
    """Schilf: viele dünne gerade Halme dicht beieinander, schmale Blätter, oben eine schlanke federige braune Rispe, die sich in den Wind neigt"""
    r = random.Random(sp.get('seed', 6)); M = F.Mesh(); W = F.Mesh(); tj = (.02, .12, .14); n = sp.get('n', 12); B = sp.get('weite', .3)
    for i in range(n):
        x = -B + 2 * B * (i + r.uniform(.1, .9)) / n; h = r.uniform(*sp['hoch']); lean = r.gauss(0, .022); z = r.uniform(-.03, .03); ort = lambda t: (x + lean * h * (t ** 1.6), h * t, z)
        W.tube([ort(t) for t in (0, .25, .5, .75, .97)], [.0052, .005, .0044, .0036, .0022], 4, F.hsv(r, sp.get('halm', (.3, .34, .12)), *tj))
        for k in range(r.randint(5, 8)):
            t = r.uniform(.14, .82); F.blade(Matrix.Translation(ort(t)) @ Matrix.Rotation(r.choice((-1, 1)) * math.radians(r.uniform(9, 30)), 4, 'Z'), M, r.uniform(.3, .55), .015, F.hsv(r, sp['col'], *tj), F.hsv(r, sp.get('col2', sp['col']), *tj), .35, 5)
        if r.random() < sp.get('rispen', .6):
            for k in range(44):
                u = k / 43; t = 1 - .24 / h * (1 - u); F.blade(Matrix.Translation(ort(t)) @ Matrix.Rotation((-1 if r.random() < .72 else 1) * math.radians(7 + 17 * (1 - u) + r.gauss(0, 6)), 4, 'Z'), M, (.035 + .055 * math.sin(math.pi * (.25 + .6 * (1 - u)))) * r.uniform(.8, 1.2), .0055, F.hsv(r, sp.get('rispe', (.2, .13, .085)), .01, .1, .14), F.hsv(r, sp.get('rispe2', (.34, .25, .17)), .01, .1, .14), .3, 3)
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 230), sp.get('maxpx', 640))

def rundblatt(sp, name, lib):
    """Großes rundes Blatt auf langem Stiel (Pestwurz): Kerbe am Stiel, helle Adern strahlen aus, der Rand ist fein gezähnt und leicht gewellt. sp: R Radius, stiel Länge, col, col2 (Adern)"""
    r = random.Random(sp.get('seed', 5)); M = F.Mesh(); W = F.Mesh(); R = sp['R']; L = sp['stiel']; n = 72; ringe = (.12, .4, .7, .9, 1.); W.tube([(0, 0, -.006), (.01, L * .5, -.006), (0, L, -.004)], [.0075, .0065, .005], 5, sp.get('stemcol', (.2, .2, .07)))
    M.v.append((0, L, 0)); M.uv.append((0, 0)); M.col.append(sp['col2'])
    for q in ringe:
        for i in range(n):
            a = i / n * math.tau; k = 1 - .62 * math.exp(-((abs(a - math.pi)) / .3) ** 2); rr = R * q * (1 - (1 - k) * q) * (1 + (.035 if i % 2 else -.015) * (q > .95)); ad = i % 8 == 0 and q < .92; c = F.hsv(r, sp['col2'] if ad else sp['col'], .012, .08, .1); M.v.append((math.sin(a) * rr * 1.04, L + math.cos(a) * rr, .022 * R / .25 * q * q * math.sin(a * 9 + 1.3) + (.006 if ad else 0))); M.uv.append((0, 0)); M.col.append(c)
    for i in range(n): M.f.append((0, 1 + (i + 1) % n, 1 + i))
    for j in range(len(ringe) - 1):
        for i in range(n): a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n; M.f.append((a, b, b + n)); M.f.append((a, b + n, a + n))
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 300), sp.get('maxpx', 512))

def wedel(sp, name, lib):
    """Palmwedel von oben: gebogene Rippe, beidseits lange schmale Fiedern, am Fuß kurz, im unteren Drittel am längsten, zur Spitze kürzer und steiler. sp: L, n Paare, stiel (Anteil ohne Fiedern), len, breit, ang (am Fuß, an der Spitze), biege (Grad, um die sich eine Fieder zur Spitze hin krümmt), col, col2 (Spitze), welk (Anteil trockener Spitzen)"""
    r = random.Random(sp.get('seed', 5)); M = F.Mesh(); W = F.Mesh(); L = sp['L']; t0 = sp.get('stiel', .16); tj = sp.get('jit', (.01, .1, .16)); n = sp['n']; bow = sp.get('schwung', .05) * L; a0, a1 = sp.get('ang', (68, 24)); sr = sp.get('stemr', .03)
    ort = lambda t: Vector((bow * math.sin(t * 2.6) * t, t * L * .93, 0)); W.tube([tuple(ort(i / 14)) for i in range(15)], [sr * (1.15 - i / 14) for i in range(15)], 5, sp.get('stemcol', (.42, .5, .2)))
    def fieder(p, ang, ln, wd, c, c2, bend):
        m = 5; q = p.copy(); b = len(M.v); tilt = r.uniform(-.25, .25)
        for j in range(m + 1):
            t = j / m; a = ang + bend * t * t; d = Vector((math.sin(a), math.cos(a), 0)); x = Vector((d.y, -d.x, 0)); w = wd / 2 * min(1., .45 + t * 4) * (1 - t ** 2.6) + .0004; k = tuple(c[i] + (c2[i] - c[i]) * t for i in range(3))
            for s, h, l in ((-1, 0, .84), (0, .25, 1.), (1, 0, 1.1)): M.v.append(tuple(q + x * (s * w) + Vector((0, 0, h * w + s * w * tilt)))); M.uv.append((0, 0)); M.col.append(tuple(v * l for v in k))
            q = q + d * (ln / m)
        for j in range(m):
            for s in (0, 1): a = b + j * 3 + s; M.f.append((a, a + 1, a + 4)); M.f.append((a, a + 4, a + 3))
    for i in range(n):
        t = (i + .5) / n; h = min(1., .5 + t * 2.4) * (1 - max(0., t - .45) ** 1.5 * 1.75)
        for sx in (-1, 1):
            u = min(.999, t + r.uniform(-.4, .4) / n); p = ort(t0 + (1 - t0) * u) + Vector((0, 0, r.uniform(-.012, .012))); welk = r.random() < sp.get('welk', .12)
            fieder(p, sx * math.radians(a0 + (a1 - a0) * u + r.gauss(0, sp.get('wirr', 4))), sp['len'] * h * r.uniform(.86, 1.08), sp['breit'] * r.uniform(.8, 1.15), F.hsv(r, sp['col'], *tj), (.5, .42, .2) if welk else F.hsv(r, sp['col2'], *tj), sx * math.radians(sp.get('biege', 16) * r.uniform(.4, 1.6)))
    return _karte([(M, 'farbe'), (W, 'holz')], name, sp.get('ppm', 200), sp.get('maxpx', 1024))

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

def palme(S, seed, bilder, tile, reiser):
    """Palme: schlanker Stamm, oben ein Schopf aus Wedeln, die jungen steil, die alten hängend. S: H, stamm (Radius in m), bogen (Krümmung des Stamms), wedel (Anzahl), karte, lang (Faktor auf die Karte), fall (wie stark die Wedel überhängen), kugel (wie weit der Schopf nach unten reicht, in Grad)"""
    r = random.Random(seed); H = r.uniform(*S['H']); cd = bilder['laub'][S['karte']]; k = r.uniform(*S.get('lang', (.9, 1.1))); fl = cd['h'] * k; fw = cd['w'] * k; top = H - fl * .55; R0 = S['stamm'] * r.uniform(.9, 1.1); res = {}
    az = r.uniform(0, math.tau); bow = S.get('bogen', 0.) * r.uniform(.5, 1.3); lean = Vector((math.cos(az), math.sin(az), 0)); n = 12; pts = []; rad = []
    for i in range(n + 1): t = i / n; pts.append(Vector((0, 0, -.3 + (top + .3) * t)) + lean * (bow * top * (t ** 1.8))); rad.append(R0 * (1 + .5 * math.exp(-t * 14)) * (1 - .22 * t) * (1 + S.get('wulst', 0.) * math.exp(-((t - 1) * 9) ** 2)))
    head = pts[-1]; hd = (pts[-1] - pts[-2]).normalized()
    for lod in (0, 1):
        cd = bilder['ast' if lod else 'laub'][S['karte']]; w = G.Geo(); G.tube(w, pts, rad, 14 if lod == 0 else 7, tile, lambda i: (min(1., (max(0., pts[i].z) / H) ** 2), 0., 0., 1 - .25 * (i / n) ** 6), keep=1 if lod == 0 else 2); g = G.Geo(); rr = random.Random(seed + 5); N = S['wedel']; segs = 9 if lod == 0 else 5; h0, h1 = S.get('haenge', (0., 0.))
        for i in range(S.get('nuesse', 0)):  # Früchte in Trauben unter dem Schopf
            a = i * 2.39996; q = head + Vector((math.cos(a), math.sin(a), 0)) * (R0 * .8 + .13 + .1 * (i % 3)) - UP * (.12 + .13 * (i % 4)); ax = [q + UP * z for z in (.13, .08, -.02, -.1, -.14)]; G.tube(w, ax if lod == 0 else ax[::2], [.02, .085, .115, .08, .015] if lod == 0 else [.03, .12, .03], 7 if lod == 0 else 4, tile, lambda i, z=min(1., (max(0., q.z) / H) ** 2): (z, 0., 0., .8))
        for i in range(N):
            a = i * 2.39996 + rr.uniform(-.2, .2); age = (i + .5) / N; el = math.radians(78 - (78 + S.get('kugel', 30)) * age ** 1.15 + rr.uniform(-6, 6)); fall = math.radians(S.get('fall', 70) * (.55 + .7 * age) * rr.uniform(.8, 1.2)); fall = min(fall, max(.1, el + math.radians(rr.uniform(74, 85)))); kk = rr.uniform(.82, 1.08); dreh = rr.uniform(-1, 1) * S.get('dreh', .3); quer = math.radians(rr.uniform(-1, 1) * S.get('quer', 14))
            side = Vector((math.cos(a), math.sin(a), 0)); d = (side * math.cos(el) + UP * math.sin(el)).normalized(); x = d.cross(UP).normalized() if abs(d.z) < .99 else Vector((1, 0, 0)); x = (Matrix.Rotation(dreh, 3, d) @ x).normalized(); p = head + hd * rr.uniform(-.15, .1); fp = [p.copy()]; fn = []; dd = d.copy()
            for j in range(segs): c = fall / segs * (.4 + 1.2 * j / segs); nn = x.cross(dd).normalized(); nn = nn if nn.z > 0 else -nn; fn.append(nn); dd = (dd * math.cos(c) - nn * math.sin(c)).normalized(); R3 = Matrix.Rotation(quer / segs, 3, nn); dd = (R3 @ dd).normalized(); x = (R3 @ x).normalized(); p = p + dd * (fl * kk / segs); fp.append(p.copy())
            nn = x.cross(dd).normalized(); fn.append(nn if nn.z > 0 else -nn); sh = .55 + .45 * (1 - age)
            for hk, wk in ((1., 1.),) + (tuple(S['lagen']) if lod == 0 and S.get('lagen') else ()): _wedel(g, cd, fp, x, fn, fw * kk * wk, lambda p, t, sh=sh: (min(1., (max(0., p.z) / H) ** 2), .25 + .5 * t, t, sh * (.7 + .3 * t)), (h0 + (h1 - h0) * age) * hk)
        res['nah' if lod == 0 else 'mittel'] = (w, g)
    allp = [Vector(p) for p in res['nah'][1].p]; res['r'] = max(math.hypot(p.x, p.y) for p in allp); res['h'] = max(p.z for p in allp); return res

def kaktus(S, seed, bilder, tile, reiser):
    """Säulenkaktus mit Rippen und ein paar Armen, die erst waagrecht, dann nach oben wachsen, oben rund"""
    r = random.Random(seed); H = r.uniform(*S['H']); R = S.get('dick', .2) * r.uniform(.9, 1.12); res = {}; cols = []; az = r.uniform(0, 6.3); wo = r.uniform(.02, .05); mitte = lambda z: Vector((math.cos(az), math.sin(az), 0)) * (wo * math.sin(z * 1.1 + az)); cols.append(([mitte(z) + UP * z for z in [-.2 + (H - R + .2) * i / 14 for i in range(15)]], R))
    for i in range(r.randint(*S.get('arme', (1, 3)))):
        a = az + i * 2.39996 + r.uniform(-.3, .3); z = H * r.uniform(.34, .56); side = Vector((math.cos(a), math.sin(a), 0)); ar = R * r.uniform(.62, .78); out = R + ar + r.uniform(.12, .32); up = H * r.uniform(.2, .42); q = out - R * .5; o = mitte(z) + side * (R * .5); pts = [o + side * (q * math.sin(j / 6 * math.pi / 2)) + UP * (z + q * .8 * (1 - math.cos(j / 6 * math.pi / 2))) for j in range(7)]
        for j in range(1, 5): pts.append(pts[6] + UP * (up * j / 4) + side * (.03 * math.sin(j * 1.3 + a)))
        cols.append((pts, ar))
    for lod in (0, 1):
        w = G.Geo()
        for ci, (pts, rr) in enumerate(cols):
            kup = [(.38, .925), (.68, .733), (.88, .475), (.98, .2)] if lod == 0 else [(.7, .714), (.97, .24)]; ps = list(pts) + [pts[-1] + UP * (rr * h) for h, _ in kup]; m = len(pts); rad = [rr * (.8 + .2 * min(1., i / m * 4)) * (1 if ci or i else 1.) for i in range(m)] + [rr * q for _, q in kup]; n = 24 if lod == 0 else 10
            G.tube(w, ps, rad, n, math.tau * rr / 12, lambda i, ps=ps: (.0, 0., 0., .72 + .28 * min(1., max(0., ps[i].z) / H * 1.8)), star=.075 if lod == 0 else .05, keep=1 if lod == 0 else 2)
            b = len(w.p) - n - 1; c = w.add(ps[-1] + UP * rr * .02, (0, 0, 1), (0, 0), (0, 0, 0, 1))
            for i in range(n): w.f.append((b + i, b + i + 1, c))
        res['nah' if lod == 0 else 'mittel'] = (w, G.Geo())
    allp = [Vector(p) for p in res['nah'][0].p]; res['r'] = max(math.hypot(p.x, p.y) for p in allp); res['h'] = max(p.z for p in allp); return res

def agave(S, seed, bilder, tile, reiser):
    """Agave: Rosette aus dicken spitzen Blättern mit flacher Rinne, innen steil, außen fast liegend. S: n Blätter (von, bis), lang (von, bis), breit"""
    r = random.Random(seed); n = r.randint(*S['n']); L0 = r.uniform(*S['lang']); bl = []; res = {}
    for i in range(n): age = ((i + .5) / n) ** .8; bl.append((i * 2.39996 + r.uniform(-.15, .15), math.radians(87 - 74 * age + r.uniform(-5, 5)), L0 * (.6 + .4 * min(1., age * 1.9)) * r.uniform(.9, 1.06), S['breit'] * r.uniform(.88, 1.1), r.uniform(-.3, .55) * age, age))
    for lod in (0, 1):
        w = G.Geo(); m = 9 if lod == 0 else 4
        for i, (a, el, ln, br, bend, age) in enumerate(bl):
            if lod and i % 3 == 1 and age < .75: continue
            side = Vector((math.cos(a), math.sin(a), 0)); x = Vector((-math.sin(a), math.cos(a), 0)); p = side * (.05 + .06 * age) + UP * (.14 * (1 - age)); ring = []
            for j in range(m + 1):
                t = j / m; e = el - bend * t * t; d = side * math.cos(e) + UP * math.sin(e); nn = UP * math.cos(e) - side * math.sin(e); hw = br / 2 * (.66 + .34 * min(1., t / .45)) * (1 - max(0., (t - .45) / .55) ** 1.7) + .0015; th = br * .2 * (1 - t) ** .6 + .003; ao = (.42 + .58 * min(1., t * 1.6)) * (.78 + .22 * (1 - age) + .1 * t); wi = (0., 0., 0., min(1., ao)); v = t * ln / (br * 2)
                ring.append([w.add(*q) for q in ((p - x * hw + nn * hw * .36, (nn * .8 + x * .6).normalized(), (0, v), wi), (p, nn, (.5, v), wi), (p + x * hw + nn * hw * .36, (nn * .8 - x * .6).normalized(), (1, v), wi), (p + x * hw + nn * hw * .36, (x * .75 - nn * .66).normalized(), (1, v), wi), (p - nn * th, -nn, (.5, v), wi), (p - x * hw + nn * hw * .36, (-x * .75 - nn * .66).normalized(), (0, v), wi))]); p = p + d * (ln / m)
            for q, s in zip(ring, ring[1:]):
                for k in (0, 1, 3, 4): w.f.append((q[k], q[k + 1], s[k + 1])); w.f.append((q[k], s[k + 1], s[k]))
        res['nah' if lod == 0 else 'mittel'] = (w, G.Geo())
    return res

def feige(S, seed, bilder, tile, reiser):
    """Feigenkaktus: flache ovale Scheiben, aus deren oberem Rand die nächsten wachsen. S: fuss Scheiben am Boden, gross Länge einer Scheibe, tiefe Zahl der Stockwerke"""
    r = random.Random(seed); pads = []; res = {}
    def setz(p, d, f, l, tief):
        pads.append((p, d, f, l))
        if tief <= 0: return
        s = d.cross(f).normalized(); ph = [q for q in (-62, -30, 2, 34, 64)]; r.shuffle(ph)
        for q in ph[:r.choice((1, 2, 2, 3) if tief > 1 else (0, 1, 1, 2))]:
            q = math.radians(q + r.uniform(-9, 9)); rim = p + d * (l * (.5 + .47 * math.cos(q))) + s * (l * .37 * math.sin(q)); nd = (d * math.cos(q * .75) + s * math.sin(q * .75) + f * r.uniform(-.3, .3) + UP * .22).normalized()
            if nd.z < .05: nd = (nd + UP * (.2 - nd.z)).normalized()
            nf = (Matrix.Rotation(r.uniform(-1., 1.), 3, nd) @ f); nf = (nf - nd * nf.dot(nd)).normalized(); setz(rim - nd * l * .03, nd, nf, l * r.uniform(.78, .98), tief - 1)
    for i in range(r.randint(*S['fuss'])):
        a = i * 2.39996 + r.uniform(-.3, .3); o = r.uniform(.05, S.get('kreis', .4)); side = Vector((math.cos(a), math.sin(a), 0)); d = (UP + side * r.uniform(.1, .75)).normalized(); f = Vector((math.cos(a + r.uniform(-1.2, 1.2)), math.sin(a + r.uniform(-1.2, 1.2)), 0)); f = (f - d * f.dot(d)).normalized(); setz(side * o - UP * .03, d, f, r.uniform(*S['gross']), S['tiefe'])
    H = max((p + d * l).z for p, d, f, l in pads)
    for lod in (0, 1):
        w = G.Geo(); n = 13 if lod == 0 else 7; ringe = ((.62, .85, .5), (.9, .46, 1.1), (1., 0., 3.)) if lod == 0 else ((1., 0., 1.4),)
        for p, d, f, l in pads:
            s = d.cross(f).normalized(); th = l * .052
            for sg in (1, -1):
                ao = lambda q: (0., 0., 0., .5 + .5 * min(1., max(0., q.z) / H * 1.5)); c0 = p + d * (l * .52); u0 = r.random(); alt = None; q = c0 + f * (sg * th); c = w.add(q, f * sg, (u0, .5 * l / tile), ao(q))
                for ro, h, kr in ringe:
                    ring = []
                    for i in range(n + 1):
                        a = i / n * math.tau; sx = math.sin(a) * l * .37 * (1 + .14 * math.cos(a)) * ro; y = math.cos(a) * l * .5 * ro; q = c0 + s * sx + d * y + f * (sg * th * h); nn = (f * sg + (s * math.sin(a) + d * math.cos(a)) * (kr * .5)).normalized(); ring.append(w.add(q, nn, (u0 + sx / tile, (.5 * l + y) / tile), ao(q)))
                    for i in range(n):
                        if alt is None: w.f.append((c, ring[i], ring[i + 1]) if sg < 0 else (c, ring[i + 1], ring[i]))
                        else: t = [(alt[i], ring[i], ring[i + 1]), (alt[i], ring[i + 1], alt[i + 1])]; w.f += t if sg < 0 else [(a_, c_, b_) for a_, b_, c_ in t]
                    alt = ring
        res['nah' if lod == 0 else 'mittel'] = (w, G.Geo())
    print('  Feigenkaktus aus', len(pads), 'Scheiben', flush=True); return res

def bueschel(S, seed, bilder, tile, reiser):
    """Kleines am Boden: Karten stehen als Rosette. S: karten (Namen), n (von, bis), neig (Grad zur Senkrechten, von, bis), blick ('oben': Fläche nach oben wie beim Farn, 'seite': stehend wie Gras), bogen (Überhang), size, kreis (Radius, in dem die Füße stehen), reihen"""
    r = random.Random(seed); cards = bilder['ast']; g = G.Geo(); n = r.randint(*S['n']); rows = S.get('reihen', 3); hmax = 0; rmax = 0; names = S['varkarten'][(seed % 100) % len(S['varkarten'])] if S.get('varkarten') else S['karten']
    for i in range(n):
        cd = cards[r.choice(names)]; k = r.uniform(*S.get('size', (.8, 1.2))); a = i * 2.39996 + r.uniform(-.5, .5); el = math.radians(r.uniform(*S.get('neig', (5, 25)))); side = Vector((math.cos(a), math.sin(a), 0)); d = (UP * math.cos(el) + side * math.sin(el)).normalized()
        if S.get('blick', 'seite') == 'oben': x = side.cross(UP)
        else: bb = r.uniform(0, math.pi); x = Vector((math.cos(bb), math.sin(bb), 0))
        x = (x - d * x.dot(d)).normalized(); p = side * (S.get('kreis', .05) * r.uniform(.2, 1)) - UP * .02; pts = [p.copy()]; ns = []; dd = d.copy(); bow = math.radians(S.get('bogen', 30) * r.uniform(.6, 1.3)); L = cd['h'] * k; H0 = max(.2, L)
        for j in range(rows + 1):
            nn = x.cross(dd).normalized(); ns.append(nn if nn.dot(UP * .6 + side) > 0 else -nn)
            if j == rows: break
            q = UP - dd * dd.dot(UP); q = q.normalized() if q.length > .05 else -side; c = bow / rows * (.5 + j / rows); dd = (dd * math.cos(c) - q * math.sin(c)).normalized(); p = p + dd * (L / rows); pts.append(p.copy())
        _strip(g, cd, pts, x, [(q * (1 - S.get('mix', .6)) + UP * S.get('mix', .6)).normalized() for q in ns], cd['w'] * k, lambda p, t: (min(1., max(0., p.z / H0) ** 2), 0., t * S.get('flattern', .6), S.get('fuss', .62) + (1 - S.get('fuss', .62)) * t))
        hmax = max(hmax, max(q.z for q in pts)); rmax = max(rmax, max(math.hypot(q.x, q.y) for q in pts) + cd['w'] * k * .3)
    return dict(nah=(G.Geo(), G.Geo()), mittel=(G.Geo(), g), r=rmax, h=hmax)

def gruppe(S, seed, bilder, tile, reiser):
    """Horst aus mehreren schlanken Stämmen (Bambus): jeder wächst als eigener kleiner Baum und neigt sich leicht nach außen. Licht und Netze rechnet der ganze Horst zusammen"""
    r = random.Random(seed); n = r.randint(*S['gruppe']['n']); H = 0; alle = []
    for i in range(n):
        tr = G.Tree(S, seed * 31 + i); a = i * 2.39996 + r.uniform(-.4, .4); d = S['gruppe'].get('kreis', 1.) * math.sqrt((i + .5) / n); tilt = math.radians(S['gruppe'].get('neig', 6) * (i + .5) / n * r.uniform(.5, 1.4))
        M = Matrix.Translation((math.cos(a) * d, math.sin(a) * d, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z')
        M3 = M.to_3x3()
        for b in tr.br: b['pts'] = [M @ p for p in b['pts']]; H = max(H, b['pts'][-1].z)
        for c in tr.cd: c['p'] = M @ c['p']; c['d'] = M3 @ c['d']; c['n'] = M3 @ c['n']
        alle.append(tr)
    T = alle[0]; T.br = [b for t in alle for b in t.br]; T.cd = [c for t in alle for c in t.cd]; T.H = H; print('  Horst aus', n, 'Halmen;', T.info, flush=True); T.fertig(reiser); return dict(nah=(T.wood(0, tile), G.Geo()), mittel=(T.wood(1, tile), G.Geo()), plaetze=T.cd, holz=T.knochen())

BAU = dict(wedel=wedel, faecher=faecher, blumen=blumen, schilf=schilf, palme=palme, kaktus=kaktus, agave=agave, feige=feige, farnwedel=farnwedel, rundblatt=rundblatt, bueschel=bueschel, gruppe=gruppe)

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
    h = w = 256; yy = np.mgrid[0:h, 0:w][0] / h; n = _rausch(h, w, 3, 2, 2)[..., None]; base = np.array(spec.get('farbe', [.42, .47, .24])) * (.85 + .3 * n); hgt = np.zeros((h, w), np.float32)
    for c in (.25, .75): d = abs(yy - c); ring = np.clip(1 - d / .012, 0, 1)[..., None]; halo = np.clip(1 - d / .06, 0, 1)[..., None]; base = base * (1 - .5 * halo) + np.array([.62, .64, .44]) * .5 * halo; base = base * (1 - ring) + np.array([.2, .2, .1]) * ring; hgt += ring[..., 0] * 1.5
    return _bild(base), _relief(hgt, 1.2)

def kaktushaut(spec):
    """Haut des Säulenkaktus: mattes Graugrün, heller auf den Rippen, mit Reihen kleiner Dornenpolster"""
    h = w = 256; yy, xx = np.mgrid[0:h, 0:w]; n = _rausch(h, w, 4, 3, 3)[..., None]; rib = (.5 + .5 * np.cos(xx / w * math.tau))[..., None]; base = np.array([.47, .52, .34]) * (.78 + .22 * n) * (.72 + .36 * rib); hgt = rib[..., 0] * .6
    for cx in (0,):
        for cy in range(8, h, 24): d = np.hypot(np.minimum(abs(xx - cx), w - abs(xx - cx)), abs(yy - cy)); m = np.clip(1 - d / 3.2, 0, 1)[..., None]; base = base * (1 - m) + np.array([.8, .76, .6]) * m; hgt += m[..., 0]
    return _bild(base), _relief(hgt, 1.)

def agavenhaut(spec):
    """Haut der Agave: graugrün mit hellerer Mitte, blassen Abdrücken der Nachbarblätter und braunen Zähnen am Rand. Eine Kachel ist ein Blatt breit und zwei Blattbreiten lang"""
    h, w = 256, 128; yy, xx = np.mgrid[0:h, 0:w]; u = xx / (w - 1); n = _rausch(h, w, 5, 3, 7)[..., None]; rand = np.clip(1 - np.minimum(u, 1 - u) / .05, 0, 1); base = np.array([.47, .53, .41]) * (.86 + .22 * n) * (1.06 - .16 * abs(u - .5)[..., None] * 2); q = abs(((yy / h + .55 * abs(u - .5)) % .5) - .25)
    ab = np.clip(1 - q / .012, 0, 1)[..., None] * .12; base = base * (1 + ab); base = base * (1 - rand[..., None] * .5) + np.array([.5, .47, .3]) * rand[..., None] * .5; hgt = np.zeros((h, w), np.float32)
    for cy in range(10, h, 21):
        for cx in (1, w - 2): m = np.clip(1.3 - np.hypot((xx - cx) / 5, (yy - cy) / 3.4), 0, 1)[..., None]; base = base * (1 - m) + np.array([.3, .2, .12]) * m; hgt += m[..., 0]
    return _bild(base), _relief(hgt, .8)

def feigenhaut(spec):
    """Haut des Feigenkaktus: gelbgrün, versetzte Reihen heller Dornenpolster"""
    h = w = 256; yy, xx = np.mgrid[0:h, 0:w]; n = _rausch(h, w, 3, 3, 9)[..., None]; base = np.array([.45, .52, .29]) * (.84 + .28 * n); hgt = _rausch(h, w, 2, 2, 4) * .5; s = w // 4
    for j in range(8):
        for i in range(4):
            cx, cy = (i + .5 * (j % 2)) * s + 12, j * s / 2 + 9; dx = np.minimum(abs(xx - cx), w - abs(xx - cx)); dy = np.minimum(abs(yy - cy), h - abs(yy - cy)); d = np.hypot(dx, dy); m = np.clip(1.4 - d / 3.4, 0, 1)[..., None]; hof = np.clip(1 - d / 13, 0, 1)[..., None] * .22; base = base * (1 - hof); base = base * (1 - m) + np.array([.78, .72, .54]) * m; hgt += m[..., 0]
    return _bild(base), _relief(hgt, .9)

MALEN = dict(birke=birke, bambus=bambus, kaktus=kaktushaut, agave=agavenhaut, feige=feigenhaut)
