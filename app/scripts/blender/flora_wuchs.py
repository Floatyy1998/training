# Pflanzen der 3D-Welt: Wuchs. Aus wenigen Kennzahlen je Art entsteht ein Baum aus Stamm und Ästen (als Netz, zwei Stufen)
# und den Plätzen seiner Reiser (flora_reis.py macht daraus Laub). Achsen wie in Blender (z nach oben), Meter.
import math, random
import numpy as np
from mathutils import Vector

UP = Vector((0, 0, 1))

class Geo:
    """Punkte mit Richtung, Bildkoordinate und vier Werten für den Wind (Stamm, Ast, Blatt, Verschattung), dazu Dreiecke"""
    def __init__(s): s.p = []; s.n = []; s.uv = []; s.w = []; s.f = []
    def add(s, p, n, uv, w): s.p.append((p[0], p[1], p[2])); s.n.append((n[0], n[1], n[2])); s.uv.append(uv); s.w.append(w); return len(s.p) - 1
    def tris(s): return len(s.f)
    def join(s, o):
        """Hängt ein zweites Netz an"""
        b = len(s.p); s.p += o.p; s.n += o.n; s.uv += o.uv; s.w += o.w; s.f += [(a + b, c + b, d + b) for a, c, d in o.f]; return s
    def moved(s, M):
        """Kopie, mit der Matrix M verschoben und gedreht"""
        g = Geo(); R = M.to_3x3(); g.p = [tuple(M @ Vector(p)) for p in s.p]; g.n = [tuple(R @ Vector(n)) for n in s.n]; g.uv = list(s.uv); g.w = list(s.w); g.f = list(s.f); return g
    def patch(s, rect, ku=2., kv=.5, pad=.1):
        """Legt alle Bildkoordinaten gespiegelt in ein Feld des Atlas (für Rinde als kleines Muster im Laubbild)"""
        u0, v0, u1, v1 = rect; tri = lambda x: abs((x % 2.) - 1.); s.uv = [(u0 + (u1 - u0) * (pad + (1 - 2 * pad) * tri(u * ku)), v0 + (v1 - v0) * (pad + (1 - 2 * pad) * tri(v * kv))) for u, v in s.uv]; return s
    def arrays(s): return np.array(s.p, np.float32).reshape(-1, 3), np.array(s.n, np.float32).reshape(-1, 3), np.array(s.uv, np.float32).reshape(-1, 2), np.array(s.w, np.float32).reshape(-1, 4), np.array(s.f, np.uint32).reshape(-1, 3)

def perp(d, ref=UP):
    u = ref - d * d.dot(ref)
    if u.length < 1e-4: u = Vector((1, 0, 0)) - d * d.x
    return u.normalized()

WURZEL = lambda z: .3 * math.exp(-max(0., z) / .34)
def tube(g, pts, rad, sides, tile, wfun, v0=0., star=0., keep=1, wurzel=False):
    """Rohr entlang pts. wfun(k) gibt die vier Windwerte des Rings k. star > 0 macht Rippen (Kaktus). keep = jeder wievielte Ring. wurzel: am Boden wölben sich fünf Wurzelanläufe vor. Dieselbe Rechnung macht timber() in src/welt/flora.ts"""
    idx = list(range(0, len(pts), keep));
    if idx[-1] != len(pts) - 1: idx.append(len(pts) - 1)
    if len(idx) < 2: return
    ucount = max(1, round(math.tau * (sum(rad) / len(rad)) / tile)) if tile else 1; x = None; rings = []; v = v0
    for j, k in enumerate(idx):
        p = pts[k]; d = (pts[idx[min(j + 1, len(idx) - 1)]] - pts[idx[max(j - 1, 0)]]).normalized(); x = perp(d, x if x is not None else Vector((1, .3, 0)).normalized()); y = d.cross(x); wa = WURZEL(p.z) if wurzel else 0.
        if j: v += (pts[k] - pts[idx[j - 1]]).length
        ring = []
        for i in range(sides + 1):
            a = i / sides * math.tau; r = rad[k] * (1 + star * (1 if i % 2 == 0 else -1) + wa * math.cos(5 * a + .7)); nr = x * math.cos(a) + y * math.sin(a); nn = nr if not wa else (nr + (y * math.cos(a) - x * math.sin(a)) * (5 * wa * math.sin(5 * a + .7))).normalized()
            ring.append(g.add(p + nr * r, nn, (i / sides * ucount, v / tile if tile else 0), wfun(k)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides): g.f.append((a[i], a[i + 1], b[i + 1])); g.f.append((a[i], b[i + 1], b[i]))

def seiten(r0, lod, stamm):
    n = 20 if r0 > .2 and stamm else 12 if r0 > .2 else 9 if r0 > .1 else 6 if r0 > .05 else 4 if r0 > .024 else 3
    return n if not lod else max(3, n // 2 + (2 if stamm else 0))

def weit(r0, lod, stamm, n): return 1 if stamm or n < 3 else 3 if r0 < .016 else 2 if n > 3 and (lod or r0 < .11) else 1

class Tree:
    def __init__(s, P, seed):
        s.P = P; r = s.rng = random.Random(seed); s.H = r.uniform(*P['H']); s.R = s.H * r.uniform(*P['R']); s.z0 = s.H * P['clear']; s.ph = [r.uniform(0, math.tau) for _ in range(4)]; s.br = []; s.cd = []
        T = P['trunk']; top = s.H * T.get('top', 1.); n = T.get('segs', 10); lean = T.get('lean', .03); d = Vector((r.uniform(-1, 1) * lean + T.get('neig', 0), r.uniform(-1, 1) * lean, 1)).normalized(); p = Vector((0, 0, -.4)); pts = [p.copy()]; seg = (top + .4) / n
        for i in range(n): d = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)) * T.get('wob', .04) + Vector((0, 0, T.get('stiff', .1)))).normalized(); p = p + d * seg; pts.append(p.copy())
        fuss = [Vector((pts[0].x + (pts[1].x - pts[0].x) * (z + .4) / seg, pts[0].y + (pts[1].y - pts[0].y) * (z + .4) / seg, z)) for z in (0., .18, .42) if z + .4 < seg * .9]; pts[1:1] = fuss; n = len(pts) - 1
        r0 = s.H * r.uniform(*T['r']) if isinstance(T['r'], tuple) else s.H * T['r']; fl = T.get('flare', 1.45); tp = T.get('taper', .4)
        rad = [r0 * (1 - (1 - tp) * ((pts[i].z + .4) / (top + .4)) ** T.get('texp', 1.)) * (1 + (fl - 1) * math.exp(-max(0, pts[i].z) / (.035 * s.H))) for i in range(n + 1)]
        s.trunk = dict(pts=pts, rad=rad, level=0, len=top + .4, sw=[0.] * (n + 1)); s.br.append(s.trunk); s.cz = s.z0 + (s.H - s.z0) * P.get('centre', .45)
        s.kids(s.trunk, 0)
        if 'tot' in P:  # abgestorbene Äste am Schaft: dünn, kahl, leicht hängend
            K = P['tot']
            for i in range(K['n']): z = s.z0 * (K.get('ab', .3) + (1 - K.get('ab', .3)) * r.random()); a = r.uniform(0, math.tau); t = (z + .4) / (s.trunk['pts'][-1].z + .4); q, _, _, _ = s.at(s.trunk, t); s.branch(q, (Vector((math.cos(a), math.sin(a), r.uniform(-.25, .15)))).normalized(), r.uniform(*K.get('len', (.6, 1.8))), r.uniform(.009, .016), 1, .1, dict(kahl=1, segs=4, curve=(-18, 12), jit=9, taper=.25, free=9))['an'] = (s.trunk, t)
        if 'krone' in P: s.astwerk(P['krone'])
        s.info = ' '.join(f'O{l}:{sum(1 for b in s.br if b["level"] == l)}' for l in range(len(P['lv']) + 1)) + f' Reiser:{len(s.cd)}'

    def axis(s, z):
        pts = s.trunk['pts']
        if z >= pts[-1].z: return pts[-1].x, pts[-1].y
        for a, b in zip(pts, pts[1:]):
            if z <= b.z: t = (z - a.z) / max(1e-6, b.z - a.z); return a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t
        return pts[-1].x, pts[-1].y

    def env(s, p):
        """Wie weit p im Kronenraum liegt: 0 an der Stammachse, 1 am Rand, mehr als 1 außerhalb"""
        u = (p.z - s.z0) / max(.01, s.H - s.z0)
        if u > 1.: return 9.
        ax, ay = s.axis(p.z); dx, dy = p.x - ax, p.y - ay; az = math.atan2(dy, dx); L = s.P.get('lump', .15)
        lump = 1 + L * (.6 * math.sin(2 * az + s.ph[0] + 3 * u) + .45 * math.sin(3 * az + s.ph[1] - 5 * u) + .3 * math.sin(5 * az + s.ph[2] + 9 * u)) / 1.35 + s.P.get('schief', 0) * math.cos(az)
        if u < 0: lim = s.R * s.prof(0) * max(0., 1 + u / max(.02, s.P.get('hang', .12))) * lump
        else: lim = s.R * s.prof(u) * lump
        return math.hypot(dx, dy) / max(.01, lim)
    def schmal(s, z):
        """twig.kron: wo die Krone schmal ist (Spitze einer Zypresse), sind auch die Reiser kleiner"""
        k = s.P['twig'].get('kron', 0.); return 1 - k * (1 - s.prof(max(0., min(1., (z - s.z0) / max(.01, s.H - s.z0))))) if k else 1.
    def prof(s, u): pr = s.P['prof']; return float(np.interp(u, [q[0] for q in pr], [q[1] for q in pr]))

    def reach(s, p, d):
        t = .3
        while t < s.H * 2 and s.env(p + d * t) <= 1.: t += .3
        return t

    def at(s, b, t):
        pts = b['pts']; f = max(0., min(1., t)) * (len(pts) - 1); i = min(len(pts) - 2, int(f)); return pts[i].lerp(pts[i + 1], f - i), (pts[i + 1] - pts[i]).normalized(), i, f - i
    def rad(s, b, t): f = max(0., min(1., t)) * (len(b['rad']) - 1); i = min(len(b['rad']) - 2, int(f)); return b['rad'][i] + (b['rad'][i + 1] - b['rad'][i]) * (f - i)
    def swat(s, b, t): f = max(0., min(1., t)) * (len(b['sw']) - 1); i = min(len(b['sw']) - 2, int(f)); return b['sw'][i] + (b['sw'][i + 1] - b['sw'][i]) * (f - i)

    def branch(s, p0, d0, L, r0, level, sw0, lv):
        r = s.rng; n = lv.get('segs', 5); cv = lv.get('curve', 0); cv = cv if isinstance(cv, tuple) else (cv, cv); jit = math.radians(lv.get('jit', 8)); d = d0.copy(); pts = [p0.copy()]; seg = L / n
        for i in range(n):
            c = math.radians(cv[0] + (cv[1] - cv[0]) * i / max(1, n - 1)) / n; w = perp(d, UP)
            d = (d * math.cos(c) + w * math.sin(c) + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * jit).normalized(); p = pts[-1] + d * seg
            if level >= 1 and i >= lv.get('free', 1) and s.env(p) > lv.get('bis', 1.): break
            pts.append(p)
        if len(pts) < 2: pts.append(pts[0] + d * seg * .5)
        m = len(pts) - 1; tp = lv.get('taper', .35); kw = lv.get('sway', .3)
        b = dict(pts=pts, rad=[max(.004, r0 * (1 - (1 - tp) * i / m)) for i in range(m + 1)], level=level, len=seg * m, sw=[min(1., sw0 + kw * (i / m) ** 1.5) for i in range(m + 1)]); s.br.append(b)
        if lv.get('kahl'): return b
        s.kids(b, level)
        if 1 <= level < len(s.P['lv']) and 'krone' not in s.P: s.twigs(b, t0=s.P['twig'].get('ab', .5))  # auch die Enden der dicken Äste sind belaubt
        return b

    def kids(s, b, level):
        P = s.P; r = s.rng
        if level >= len(P['lv']):
            if 'krone' not in P: s.twigs(b)
            return
        lv = P['lv'][level]; t0, t1 = lv.get('t', (.25, 1.)); spots = []
        if level == 0:
            zt = b['pts'][-1].z; za = s.z0 + (zt - s.z0) * t0; zb = s.z0 + (zt - s.z0) * t1; tz = lambda z: (z + .4) / (zt + .4)
            if 'whorl' in lv:
                k, gap = lv['whorl']; z = za; off = r.uniform(0, math.tau)
                gap = gap if gap > 0 else -gap * (s.H - s.z0); tk = lv.get('takt', .2)  # negativ: Anteil der Kronenhöhe, damit die Quirle zu den Lagen des Laubs passen
                while z < zb:
                    off += math.tau / k / 2 + r.uniform(-.3, .3)
                    for i in range(k): spots.append((tz(z + r.uniform(-.06, .06)), off + i * math.tau / k + r.uniform(-.25, .25)))
                    z += gap * r.uniform(1 - tk, 1 + tk)
            else:
                n = lv['n']; off = r.uniform(0, math.tau)
                for i in range(n): spots.append((tz(za + (zb - za) * ((i + r.uniform(.15, .85)) / n) ** lv.get('pack', 1.)), off + i * math.radians(lv.get('rot', 137.5)) + r.uniform(-.35, .35)))
        else:
            n = max(lv.get('min', 1), round(lv['den'] * b['len'] * (t1 - t0))); off = r.uniform(0, math.tau)
            for i in range(n):
                t = t0 + (t1 - t0) * (i + r.uniform(.2, .8)) / n
                if 'plane' in lv: phi = (math.pi / 2 if i % 2 else -math.pi / 2) + r.gauss(0, math.radians(55) * (1 - lv['plane'])) + math.radians(lv.get('tilt', 0))
                else: phi = off + i * math.radians(lv.get('rot', 137.5)) + r.uniform(-.4, .4)
                spots.append((t, phi))
        for t, phi in spots:
            p, T, _, _ = s.at(b, t); a0, a1 = lv['ang']; tt = (t - t0) / max(1e-4, t1 - t0) if level else ((p.z - s.z0) / max(.01, b['pts'][-1].z - s.z0)); th = math.radians(a0 + (a1 - a0) * max(0., min(1., tt)) + r.gauss(0, lv.get('var', 8)))
            U = perp(T, UP) if level else perp(T, Vector((1, 0, 0))); V = T.cross(U); d = (T * math.cos(th) + (U * math.cos(phi) + V * math.sin(phi)) * math.sin(th)).normalized()
            if level == 0: L = s.reach(p, d) * lv.get('len', 1.) * r.uniform(.85, 1.08)
            else: L = b['len'] * lv['len'] * (1 - lv.get('fade', .45) * tt) * r.uniform(.8, 1.15)
            if L < lv.get('least', .25): continue
            s.branch(p, d, L, max(.005, min(s.rad(b, t) * lv.get('rr', .5), .9 * s.rad(b, t)) * r.uniform(.85, 1.1)), level + 1, s.swat(b, t), lv)['an'] = (b, t)
        if lv.get('top') and level == 0:  # Wipfel: der Stamm läuft als dünner Trieb weiter
            p, T, _, _ = s.at(b, 1.); s.twigs(dict(pts=[p - T * .6, p + T * .25], rad=[.02, .01], level=1, len=.85, sw=[.5, .7]), top=True)

    def twigs(s, b, top=False, t0=None):
        """Reiser an einem Endast: seitliche, die ihre Fläche nach oben und außen zeigen, und an der Spitze welche, die wie Schindeln auf der Krone liegen. twig: per Reiser je Meter, spread Winkel zum Ast, scatter Streuung um den Ast, flat wie genau die Fläche ausgerichtet ist, hoch wie weit die Oberseite zum Himmel zeigt (0 nach außen, 1 nach oben), droop Hängen, lift Aufrichten"""
        tw = s.P['twig']; r = s.rng; L = b['len']
        if tw.get('kamm'): return s.kaemme(b, top)
        t0 = tw.get('t0', .2) if t0 is None else t0; n = max(1, round(L * (1 - t0) * tw['per'])); side = r.choice((-1, 1)); fl = tw.get('flat', .7)
        def rnd(d): v = d.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))); return v.normalized() if v.length > 1e-3 else perp(d, UP)
        ho = tw.get('hoch', .5)
        def oben(p, d): return perp(d, (s.out(p) * (1 - ho) + UP * ho).normalized())
        def put(p, d, n0, t, k=1., ids='ids', cross=False):
            nr = n0 * fl + rnd(d) * (1 - fl); nr = nr - d * nr.dot(d); nr = nr.normalized() if nr.length > 1e-3 else n0; k *= 1 - tw.get('kron', 0.) * (1 - s.prof(max(0., min(1., (p.z - s.z0) / max(.01, s.H - s.z0))))); c = dict(p=p, d=d, n=nr, id=r.choice(tw.get(ids, tw['ids'])), k=r.uniform(*tw['size']) * k, sw=s.swat(b, t), e=s.env(p)); s.cd.append(c)
            if cross: s.cd.append(dict(c, n=d.cross(nr).normalized()))  # steile Triebe als Kreuz, sonst sieht man sie von der Seite nur als Strich
        for i in range(n):
            t = t0 + (1 - t0) * (i + r.uniform(.2, .8)) / n; p, T, _, _ = s.at(b, t); U = perp(T, UP); V = T.cross(U); side = -side; sp = math.radians(tw.get('spread', 50)) * r.uniform(.6, 1.25); phi = side * math.pi / 2 + r.gauss(0, math.radians(tw.get('scatter', 40)))
            d = T * math.cos(sp) + (U * math.cos(phi) + V * math.sin(phi)) * math.sin(sp); d = (d + UP * (tw.get('lift', 0.) - tw.get('droop', 0.) * r.uniform(.5, 1.5))).normalized(); put(p, d, oben(p, d), t)
        p, T, _, _ = s.at(b, 1.)
        if tw.get('tip', True): d = (T + UP * (tw.get('lift', 0.) - tw.get('tipdroop', tw.get('droop', 0.) * .5))).normalized(); put(p, d, oben(p, d), 1., tw.get('tipsize', 1.), 'tipids', abs(d.z) > tw.get('cross', .6))
        for i in range(tw.get('shell', 0)):  # Schindeln: liegen in der Kronenfläche, Fuß am Astende, hängen leicht
            o = s.out(p); q = rnd(o) - UP * tw.get('shelldroop', .5); d = q - o * q.dot(o); d = (d.normalized() + o * r.uniform(-.25, .15)).normalized(); put(p - d * tw.get('shellback', .35), d, oben(p, d), 1., tw.get('shellsize', 1.), 'shellids')

    def kaemme(s, b, top=False):
        """Nadelbaum: Aststücke (kamm in flora_reis.py) von der Spitze des Asts nach innen gereiht. kamm: Liste (Name, Länge) von lang nach kurz, nackt innerer Anteil ohne Nadeln, schritt Überlappung, droop zusätzliches Hängen, roll Verdrehen (Grad)"""
        tw = s.P['twig']; r = s.rng; L = b['len']; end = 1.; frei = max(tw.get('nackt', .2) * L, .12)
        if top:  # Wipfeltrieb: aufrecht und kurz (in voller Länge gabelt sich das Aststück und die Spitze sieht aus wie ein V), dazu ein Kranz kurzer Triebe
            p, T, _, _ = s.at(b, 1.); n, l = tw['kamm'][-1]
            for i in range(tw.get('wipfel', 6)): a = i * 2.39996; u = Vector((math.cos(a), math.sin(a), 0)); d = (UP * (1.9 - .25 * i if i else 9) + u).normalized(); s.cd.append(dict(p=p - UP * (.17 * i), d=d, n=perp(d, u), id=n, k=.36 + .07 * i if i else .42, sw=.6, e=1.))
            return
        pos = L
        while pos > frei:
            q = [x for x in tw['kamm'] if x[1] * .82 <= pos - frei * .5]; ids, l = q[0] if q else tw['kamm'][-1]; nam = [x[0] for x in tw['kamm'] if x[1] == l]; k = r.uniform(*tw['size']) * (1. if q else max(.42, min(1., (L + .12) / l))); f = max(0., pos - l * k * .9); p, T, _, _ = s.at(b, f / L); e, _, _, _ = s.at(b, min(1., pos / L)); d = (e - p).normalized() if (e - p).length > .1 else T
            d = (d - UP * tw.get('droop', 0.) * r.uniform(.6, 1.4) * (1 - .5 * pos / L)).normalized(); n = perp(d, UP); w = math.radians(r.gauss(0, tw.get('roll', 9))); n = n * math.cos(w) + d.cross(n) * math.sin(w); s.cd.append(dict(p=p, d=d, n=n, id=r.choice(nam), k=k, sw=s.swat(b, pos / L), e=s.env(e))); pos -= l * k * tw.get('schritt', .62)

    # ------------------------------------------------------------ Krone aus Plätzen
    def huelle(s, Q):
        """Wie env, aber für viele Punkte auf einmal und mit Wolken: rundlichen Laubballen auf der Kronenfläche, zwischen denen dunkle Falten liegen. wolken: Zahl, halbe Breite in Grad, Höhe als Anteil des Radius; mehrere Angaben als Liste legen große und kleine Ballen übereinander"""
        pz = np.array([p.z for p in s.trunk['pts']]); z = Q[:, 2]; u = (z - s.z0) / max(.01, s.H - s.z0); dx = Q[:, 0] - np.interp(z, pz, [p.x for p in s.trunk['pts']]); dy = Q[:, 1] - np.interp(z, pz, [p.y for p in s.trunk['pts']]); az = np.arctan2(dy, dx); L = s.P.get('lump', .15); pr = s.P['prof']
        lump = 1 + L * (.6 * np.sin(2 * az + s.ph[0] + 3 * u) + .45 * np.sin(3 * az + s.ph[1] - 5 * u) + .3 * np.sin(5 * az + s.ph[2] + 9 * u)) / 1.35 + s.P.get('schief', 0) * np.cos(az); W = s.P.get('wolken')  # schief: zur Seite +x hin voller. Am Waldrand dreht der Browser diese Seite nach draußen
        if W:
            W = W if isinstance(W, list) else [W]
            if not hasattr(s, 'wo'):
                rr = np.random.default_rng(int(s.ph[3] * 1e5)); s.wo = []
                for N, _, _ in W: i = np.arange(N); h = 1 - 2 * (i + .5) / N; a = i * 2.39996 + s.ph[3]; w = np.stack((np.cos(a) * np.sqrt(1 - h * h), np.sin(a) * np.sqrt(1 - h * h), h), 1) + rr.normal(0, .63 / math.sqrt(N), (N, 3)); s.wo.append((w / np.linalg.norm(w, axis=1, keepdims=True), rr.uniform(.7, 1.25, N)))
            D = np.stack((dx / s.R, dy / s.R, (z - s.cz) / (s.H - s.z0) * 2), 1); D /= np.maximum(1e-6, np.linalg.norm(D, axis=1, keepdims=True)); f = 1 + sum(ho * (np.clip(1 - (np.arccos(np.clip(D @ w.T, -1, 1)) / (math.radians(br) * k)) ** 2, 0, 1).max(1) - .7) for (_, br, ho), (w, k) in zip(W, s.wo)); lump = lump * f; u = np.where(u > 0, u / (1 + .5 * (f - 1)), u)
        lim = s.R * np.interp(u, [q[0] for q in pr], [q[1] for q in pr]) * lump; lim = np.where(u < 0, lim * np.maximum(0, 1 + u / max(.02, s.P.get('hang', .12))), lim)
        return np.where(u > 1, 9., np.hypot(dx, dy) / np.maximum(.01, lim))

    def astwerk(s, K):
        """Laubkrone vom Umriss her: erst die Plätze der Reiser gleichmäßig in die Hülle legen, dann wächst das Astwerk von den Hauptästen dorthin (jeder Platz hängt sich an den Ast, der am nächsten liegt und den kürzesten Weg zum Stamm hat).
        n: Reiser, tief: Dicke der Laubschicht als Anteil des Radius, innen: Anteil der Plätze tiefer in der Krone, weg: wie sehr kurze Wege zum Stamm zählen, knick: wie ungern ein Ast scharf abbiegt, spitz: Halbmesser an der Reisspitze (m)"""
        r = np.random.default_rng(int(s.ph[0] * 1e6)); tw = s.P['twig']; tip = K.get('tip', .55); n = K['n']; ax, ay = s.axis(s.cz); hg = s.P.get('hang', .12) * (s.H - s.z0); m = 60000
        a = r.uniform(0, math.tau, m); q = np.sqrt(r.uniform(0, 1, m)) * s.R * 1.35; Q = np.stack((ax + q * np.cos(a), ay + q * np.sin(a), r.uniform(max(min(.8, s.H * .16), s.z0 - hg), s.H, m)), 1); C = np.array([ax, ay, s.cz])
        def aus(X): v = (X - C) * (1, 1, .85); v /= np.maximum(1e-4, np.linalg.norm(v, axis=1, keepdims=True)); v[:, 2] += .28; return v / np.linalg.norm(v, axis=1, keepdims=True)
        e = s.huelle(Q + aus(Q) * tip); ok = e <= 1
        if K.get('etagen'):  # flache Lagen übereinander wie beim Meermandelbaum: (Zahl der Lagen, Anteil Laub, Versatz, Neigung). Neigung: So viel fällt eine Lage je Meter nach außen ab, negativ steigt sie an wie bei der Araukarie. Versatz: So viele Lagen weit stehen die Äste ringsum höher oder tiefer, sonst laufen gerade Lücken quer durch die Krone
            zahl, dicke, *ver = K['etagen']; aw = np.arctan2(Q[:, 1] - ay, Q[:, 0] - ax); nei = ver[1] if len(ver) > 1 else .12; wo = (ver[0] if ver else 0.) * (.6 * np.sin(2 * aw + s.ph[0]) + .5 * np.sin(3 * aw + s.ph[1]) + .3 * np.sin(5 * aw + s.ph[2])); f = wo + ((Q[:, 2] + nei * np.hypot(Q[:, 0] - ax, Q[:, 1] - ay)) - s.z0) / max(.1, s.H - s.z0) * zahl; ok &= (f % 1. < dicke) | (f > zahl - .4)
        if K.get('schale'): ok &= np.hypot(Q[:, 0] - ax, Q[:, 1] - ay) > K['schale'] * s.R * np.clip(1.5 - (Q[:, 2] - s.z0) / max(.1, s.H - s.z0), .4, 1.)  # Laub nur an den Enden der Äste, innen und unten kahl (Araukarie)
        Q = Q[ok]; e = e[ok]; rand = e > 1 - K.get('tief', .3); ni = int(n * K.get('innen', .12)); mid = (e > .3) & ~rand
        def streuen(X, soll, basis=None):
            lo, hi = .15, 6.
            for _ in range(9):
                d = (lo + hi) / 2; keep = np.zeros((soll + 1, 3)); c = 0
                for x in X:
                    if c and ((keep[:c] - x) ** 2).sum(1).min() < d * d: continue
                    keep[c] = x; c += 1
                    if c > soll: break
                if c > soll: lo = d
                else: hi = d; best = keep[:c].copy()
            return best, hi
        P1, dm = streuen(Q[rand][:14000], n - ni); P2, _ = streuen(Q[mid][:4000], ni) if ni else (np.zeros((0, 3)), 0); P = np.concatenate((P1, P2)); P[:, 2] -= K.get('senk', 0.); N = len(P); s.abstand = dm; ke = s.P.get('kern')
        if ke: s.kp, _ = streuen(Q[(e > ke.get('von', .4)) & (e < ke.get('bis', .74))][:8000], ke['n'])
        # Knoten: erst die Hauptäste und der obere Stamm, dann alles, was wächst
        pos, dr, pl, par, sw, sp = [], [], [], [], [], []
        def knoten(p, d, l, pa, w, reis=False): pos.append(np.array(p)); dr.append(np.array(d)); pl.append(l); par.append(pa); sw.append(w); sp.append(reis); return len(pos) - 1
        wurzel = {}; weg0 = {}
        for b in s.br:
            z0_ = b['pts'][0].z; weg0[id(b)] = 0 if not b['level'] else .3 * z0_ if b['level'] == 1 else weg0[id(b['an'][0])] + b['an'][0]['len'] * b['an'][1]
            st = max(2, int(b['len'] / .45)); t0 = K.get('ab', .22) if b['level'] else (s.z0 + (s.H - s.z0) * .15 + .4) / (s.trunk['pts'][-1].z + .4)
            for i in range(st + 1): t = t0 + (1 - t0) * i / st; p, T, _, _ = s.at(b, t); wurzel[knoten(p, T, (weg0[id(b)] + b['len'] * t) if b['level'] else .3 * p.z + K.get('stamm', 1.2), -1, s.swat(b, t))] = (b, t)
        frei = np.arange(N); kost = np.full(N, 1e9); wer = np.zeros(N, int); wegf, kn = K.get('weg', .3), K.get('knick', .5)
        def pruef(i):
            v = P[frei] - pos[i]; D = np.linalg.norm(v, axis=1); c = D * (1 + kn * (1 - (v @ dr[i]) / np.maximum(1e-4, D))) + wegf * pl[i]; b = c < kost[frei]; kost[frei[b]] = c[b]; wer[frei[b]] = i
        for i in range(len(pos)): pruef(i)
        while len(frei):
            k = int(np.argmin(kost[frei])); j = frei[k]; frei = np.delete(frei, k); i = int(wer[j]); a_, b_ = pos[i], P[j]; D = float(np.linalg.norm(b_ - a_)); c_ = a_ + dr[i] * D * .4; z = max(1, int(math.ceil(D / .8)))
            for q in range(1, z + 1):
                t = q / z; p = a_ * (1 - t) ** 2 + c_ * 2 * t * (1 - t) + b_ * t * t + (r.normal(0, .07, 3) if q < z else 0); v = p - pos[i]; l = float(np.linalg.norm(v)); i = knoten(p, v / max(1e-5, l), pl[i] + l, i, min(1., sw[i] + K.get('sway', .085) * l), q == z)
                if len(frei): pruef(i)
        M = len(pos); X = np.array(pos); kids = [[] for _ in range(M)]; w0 = len(wurzel)
        for i in range(M):
            if par[i] >= 0: kids[par[i]].append(i)
        rt = K.get('spitz', .0065); ex = K.get('rohr', 2.1); last = np.zeros(M)
        for i in range(M - 1, -1, -1): last[i] = sum(last[c] for c in kids[i]) + (rt ** ex if (sp[i] or not kids[i]) and i >= w0 else 0)
        R = last ** (1 / ex); haupt = [max(c, key=lambda c: last[c]) if c else -1 for c in kids]
        for _ in range(5):  # Knicke glätten
            Y = X.copy()
            for i in range(w0, M):
                if haupt[i] >= 0: Y[i] = X[i] * .5 + (X[par[i]] + X[haupt[i]]) * .25
            X = Y
        # Hauptäste und Gabeln werden so dick, wie ihre Last es braucht: von außen nach innen zusammengezählt, darum überall gleichmäßig dünner. Der Stamm behält unten sein Maß und läuft oben ebenso aus
        for i in range(w0 - 1, -1, -1): b, t = wurzel[i]; b.setdefault('last', []).append((t, last[i] + rt ** ex * .25))
        for b in reversed(s.br):
            L_ = b.pop('last', []); m = len(b['pts']) - 1; f = [max(rt, sum(l * min(1., max(0., (t - k / m) * m + 1)) for t, l in L_) ** (1 / ex)) for k in range(m + 1)]
            if b['level']: b['rad'] = f; pb, t = b['an']; b['rad'][0] = min(f[0], .72 * s.rad(pb, t)); pb.setdefault('last', []).append((t, sum(l for _, l in L_)))
            else: b['rad'] = [min(x, y * 1.12 + .3 * max(0., .5 - k / m) * x) for k, (x, y) in enumerate(zip(b['rad'], f))]
        # Äste als Linienzüge: die dickste Fortsetzung bleibt im selben Zug
        for i in range(M):
            if i >= w0 and haupt[par[i]] == i and par[i] >= w0: continue
            if i < w0: continue
            zug = [i]
            while haupt[zug[-1]] >= 0: zug.append(haupt[zug[-1]])
            pa = par[i]; pts = [Vector(X[pa])] + [Vector(X[k]) for k in zug]; rad = [float(R[k]) for k in zug]; b, t = wurzel.get(pa, (None, 0)); ro = s.rad(b, t) if b else R[pa]; r0 = min(rad[0] * 1.12, .92 * ro); s.br.append(dict(pts=pts, rad=[max(rt, r0)] + rad, ro=ro, level=3, len=sum((x - y).length for x, y in zip(pts, pts[1:])), sw=[sw[pa]] + [sw[k] for k in zug]))
        for b in s.br:  # dicke Äste laufen spitz aus statt stumpf zu enden
            if b['level'] < 3: d = (b['pts'][-1] - b['pts'][-2]).normalized(); l = b['rad'][-1] * 9; b['pts'].append(b['pts'][-1] + d * l); b['rad'].append(rt * .8); b['sw'].append(b['sw'][-1])
        for b in s.br:  # am Ansatz ein Kragen, damit kein Ast wie eingesteckt aussieht: dicke Äste bekommen dafür eigene Ringe an der Oberfläche des Stamms
            if not b['level']: continue
            ro = b.get('ro') or s.rad(*b['an']); r0 = b['rad'][0]; l1 = (b['pts'][1] - b['pts'][0]).length
            if r0 < .028: b['rad'][0] *= 1.35; continue
            neu = [(x, f) for x, f in ((ro * .8, 1.62), (ro + r0 * .45, 1.26), (ro + r0 * 1.7, 1.07)) if x < l1 * .9]; P_ = [b['pts'][0].lerp(b['pts'][1], x / l1) for x, _ in neu]; R_ = [(r0 + (b['rad'][1] - r0) * x / l1) * f for x, f in neu]; S_ = [b['sw'][0] + (b['sw'][1] - b['sw'][0]) * x / l1 for x, _ in neu]
            b['pts'][1:1] = P_; b['rad'][1:1] = R_; b['sw'][1:1] = S_; b['rad'][0] = min(ro * .95, r0 * 1.7)
        # Reiser: an der Spitze in Wuchsrichtung, unterwegs seitlich nach außen
        rr = s.rng; ho = tw.get('hoch', .5); fl = tw.get('flat', .7)
        for i in range(w0, M):
            if not sp[i]: continue
            p = Vector(X[i]); o = s.out(p)
            if rr.random() < tw.get('haengend', 0):  # Strähnen: hängen am Zweigende herab, vom Stamm weg geneigt
                d = (-UP + Vector((o.x, o.y, 0)) * .3 + Vector((rr.gauss(0, .16), rr.gauss(0, .16), 0))).normalized(); q = perp(d, (o + Vector((rr.gauss(0, .5), rr.gauss(0, .5), 0))).normalized()); s.cd.append(dict(p=p + UP * .1, d=d, n=q, id=rr.choice(tw['hids']), k=rr.uniform(*tw['size']), sw=min(1., sw[i] + .06), e=s.env(p))); continue
            if tw.get('schindel'): sc = tw.get('scatter', .28); n = (o + UP * tw.get('hoch', .15) + perp(o, UP).cross(o) * rr.gauss(0, sc * 2.2) + Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))) * sc).normalized(); d = perp(n, (UP + Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))) * .25).normalized()); s.cd.append(dict(p=p, d=d, n=n, id=rr.choice(tw['ids']), k=rr.uniform(*tw['size']) * s.schmal(p.z), sw=sw[i], e=s.env(p))); continue
            dp = Vector(dr[i]); rn = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))) * tw.get('scatter', .28); end = haupt[i] < 0
            d = dp * (.7 if end else .35) + o * tw.get('aus', .55) + rn - UP * tw.get('droop', .2) * rr.uniform(.5, 1.5); d = d.normalized(); n0 = perp(d, (o * (1 - ho) + UP * ho).normalized()); q = d.cross(Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))); q = q.normalized() if q.length > 1e-3 else n0; nr = (n0 * fl + q * (1 - fl)); nr = (nr - d * nr.dot(d)).normalized()
            s.cd.append(dict(p=p, d=d, n=nr, id=rr.choice(tw['ids']), k=rr.uniform(*tw['size']), sw=sw[i], e=s.env(p)))

    # ------------------------------------------------------------ Licht und Netze
    def fertig(s, reiser, zahl=None):
        """Verschattung rechnen und auf die gewünschte Zahl von Reisern ausdünnen: zuerst gehen die, die im Dunkeln sitzen und die niemand sieht"""
        import flora_reis as Q
        ho = [p for b in s.br for p in b['pts']]; Q.licht(s.cd, reiser, s.H, (), s.P.get('dicht', 1.))
        if zahl and len(s.cd) > zahl: rr = random.Random(5); s.cd.sort(key=lambda c: -(c['ao'] + .1 * rr.random())); del s.cd[zahl:]
        if s.P.get('kern'):  # Füllkarten, die man von irgendwo frei sieht, wären schwarze Klumpen am Rand: nur die wirklich verdeckten bleiben
            s.fuellung(s.P['kern']); Q.licht(s.cd, reiser, s.H, (), s.P.get('dicht', 1.)); a = sorted(c['offen'] for c in s.cd if c.get('innen')); m = s.P['kern'].get('offen', .76); s.cd = [c for c in s.cd if not c.get('innen') or c['offen'] < m]; print('  Füllkarten offen', [round(x, 2) for x in a[::max(1, len(a) // 10)]], 'bleiben', sum(x < m for x in a), 'von', len(a), flush=True)
        if s.P.get('klein'): s.rand(s.P['klein'], reiser); Q.licht(s.cd, reiser, s.H, (), s.P.get('dicht', 1.))
        ao = Q.licht(s.cd, reiser, s.H, ho, s.P.get('dicht', 1.)); i = 0; a = np.array([c['ao'] for c in s.cd]); hi = float(np.quantile(a, .93)); lo = float(a.min()) * .7; print('  Licht', np.quantile(a, (0, .1, .3, .5, .7, .9, 1)).round(2).tolist(), flush=True)
        for c in s.cd: c['ao'] = .06 + .94 * min(1., max(0., (c['ao'] - lo) / (hi - lo))) ** 1.25  # außen ganz hell, innen fast dunkel
        for b in s.br: b['ao'] = [float(x) for x in ao[i:i + len(b['pts'])]]; i += len(b['pts'])
        return s
    def fuellung(s, K):
        """Große dunkle Laubkarten im Inneren: sie schließen die Krone, damit man nicht zwischen den Ballen hindurch den Himmel sieht. n Zahl, von und bis Lage zwischen Achse und Umriss, size, ids"""
        r = random.Random(3)
        for x in s.kp:
            p = Vector(x); o = s.out(p); q = (o + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * .32).normalized(); d = perp(q, (UP + Vector((r.gauss(0, .3), r.gauss(0, .3), 0))).normalized())
            s.cd.append(dict(p=p - d * .8, d=d, n=q, id=r.choice(K['ids']), k=r.uniform(*K.get('size', (.85, 1.15))) * s.schmal(p.z), sw=.15, e=.5, ao=.1, innen=True))
    def rand(s, K, reiser):
        """Kleine Reiser an den Rändern der äußeren großen: sie stehen aus der Fläche heraus und machen den Umriss der Krone fein. n Zahl, ids, size, kipp Winkel aus der Fläche (Grad)"""
        import flora_reis as Q
        r = random.Random(9); gr = sorted((c for c in s.cd if not c.get('innen') and reiser[c['id']].get('hoch')), key=lambda c: -c['ao']); gr = gr[:max(1, int(len(gr) * K.get('anteil', .85)))]; neu = []
        for i in range(K['n']):
            c = gr[i % len(gr)]; R = reiser[c['id']]; M = Q.rahmen(c['p'], c['d'], c['n'], c['k']); L = R['L']
            if R.get('hoch'):  # Laubballen: ringsum am Rand und aus der Fläche heraus
                N = c['n'].normalized(); D = c['d'].normalized(); X = D.cross(N); f = r.uniform(0, math.tau); e = X * math.cos(f) + D * math.sin(f); q = r.uniform(.3, .85); d = (N * r.uniform(.1, .75) + e * .65 - UP * r.uniform(0, .45)).normalized(); n = perp(d, (UP + d.cross(UP) * r.gauss(0, .9)).normalized())
                neu.append(dict(p=M @ Vector((math.cos(f) * R['breit'] / 2 * q, R['hoch'] * .36 + math.sin(f) * R['hoch'] / 2 * q, .04)), d=d, n=n, id=r.choice(K['ids']), k=r.uniform(*K.get('size', (.8, 1.15))), sw=min(1., c['sw'] + .05), e=c['e'] + .05, ao=c['ao'])); continue
            t = r.uniform(.42, .98); sg = 1 if (i // len(gr) + i) % 2 else -1; x = sg * L * .42 * R.get('breit', .84) * math.sin(math.pi * min(.97, t) ** .8) ** .6 * r.uniform(.45, .95); a = sg * math.radians(60 - 45 * t) + r.gauss(0, .25); k = math.radians(r.gauss(K.get('hoch', 12), K.get('kipp', 32)))
            R3 = M.to_3x3(); X, D, N = (R3 @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))); X.normalize(); D.normalize(); N.normalize(); e = X * math.sin(a) + D * math.cos(a); d = (e * math.cos(k) + N * math.sin(k)).normalized(); n = N * math.cos(k) - e * math.sin(k); q = d.cross(n); w = r.gauss(0, .45); n = (n * math.cos(w) + q * math.sin(w)).normalized()
            neu.append(dict(p=M @ Vector((x, t * L * .92 - .12, 0)), d=d, n=n, id=r.choice(K['ids']), k=r.uniform(*K.get('size', (.8, 1.15))), sw=min(1., c['sw'] + .05), e=c['e'] + .05, ao=c['ao']))
        s.cd += neu
    def out(s, p):
        ax, ay = s.axis(s.cz); v = Vector((p.x - ax, p.y - ay, (p.z - s.cz) * .85)); v = v.normalized() if v.length > 1e-3 else UP.copy(); return (v + UP * .28).normalized()

    def zug(s, b):
        """Linienzug eines Asts. wood.ende: Nadeläste brauchen nur innen eigenes Holz, weiter außen zeigen die Zweigbilder ihren Trieb selbst"""
        e = s.P.get('wood', {}).get('ende', 1.); n = len(b['pts']); ao = b.get('ao') or [1.] * n
        if e >= 1 or not b['level'] or not s.P.get('twig', {}).get('kamm') or n < 3: return b['pts'], b['rad'], b['sw'], ao
        l = [0.]
        for k in range(1, n): l.append(l[-1] + (b['pts'][k] - b['pts'][k - 1]).length)
        z = l[-1] * e; k = next(i for i in range(1, n) if l[i] >= z); f = (z - l[k - 1]) / max(1e-6, l[k] - l[k - 1]); mi = lambda a: list(a[:k]) + [a[k - 1] + (a[k] - a[k - 1]) * f]; ra = mi(b['rad']); ra[-1] *= .5
        return mi(b['pts']), ra, mi(b['sw']), mi(ao)
    def wood(s, lod, tile):
        g = Geo(); W = s.P.get('wood', {}); mx = W.get('near', 3) if lod == 0 else W.get('mid', 2); mn = W.get('min', .008) if lod == 0 else W.get('minmid', .03); r = random.Random(7)
        for b in s.br:
            if b['level'] > mx or b['rad'][min(1, b['level'])] < mn: continue
            r0 = b['rad'][min(1, b['level'])]
            P_, R_, S_, A_ = s.zug(b)
            def wf(k, P_=P_, S_=S_, A_=A_): p = P_[k]; return (min(1., max(0., p.z / s.H) ** 2), S_[k], 0., .12 + .88 * A_[k])
            tube(g, P_, R_, seiten(r0, lod, b['level'] == 0), tile, wf, v0=r.uniform(0, tile * 3), keep=weit(r0, lod, b['level'] == 0, len(P_)), wurzel=b['level'] == 0 and s.P.get('wurzel', 1) > 0)
        return g
    def knochen(s, lod=0):
        """Astwerk als Linienzüge für die Datei: Ort, Halbmesser, Schwingen, Licht und Zeichen (1 neuer Zug, 2 Stamm). Der Browser macht daraus die Rohre beider Stufen"""
        W = s.P.get('wood', {}); mx, mn = W.get('near', 3), W.get('min', .008); return [(p, r, w, .12 + .88 * a, (0 if k else 1) + (0 if b['level'] else 2)) for b in s.br if b['level'] <= mx and b['rad'][min(1, b['level'])] >= mn for k, (p, r, w, a) in enumerate(zip(*s.zug(b)))]

    def bounds(s):
        pts = [p for b in s.br for p in b['pts']] + [c['p'] + c['d'] * 1. for c in s.cd]; ax, ay = s.axis(s.cz)
        return max(math.hypot(p.x - ax, p.y - ay) for p in pts), max(p.z for p in pts)
