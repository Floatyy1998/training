# Pflanzen der 3D-Welt: Wuchs. Aus wenigen Kennzahlen je Art entsteht ein Baum aus Stamm, Ästen und Zweigkarten,
# in drei Stufen (nah, mittel, Fernbild). Achsen wie in Blender (z nach oben), Meter.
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

def tube(g, pts, rad, sides, tile, wfun, v0=0., star=0., keep=1):
    """Rohr entlang pts. wfun(k) gibt die vier Windwerte des Rings k. star > 0 macht Rippen (Kaktus). keep = jeder wievielte Ring"""
    idx = list(range(0, len(pts), keep));
    if idx[-1] != len(pts) - 1: idx.append(len(pts) - 1)
    if len(idx) < 2: return
    ucount = max(1, round(math.tau * (sum(rad) / len(rad)) / tile)) if tile else 1; x = None; rings = []; v = v0
    for j, k in enumerate(idx):
        p = pts[k]; d = (pts[idx[min(j + 1, len(idx) - 1)]] - pts[idx[max(j - 1, 0)]]).normalized(); x = perp(d, x if x is not None else Vector((1, .3, 0)).normalized()); y = d.cross(x)
        if j: v += (pts[k] - pts[idx[j - 1]]).length
        ring = []
        for i in range(sides + 1):
            a = i / sides * math.tau; r = rad[k] * (1 + star * (1 if i % 2 == 0 else -1)); nr = x * math.cos(a) + y * math.sin(a)
            ring.append(g.add(p + nr * r, nr, (i / sides * ucount, v / tile if tile else 0), wfun(k)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides): g.f.append((a[i], a[i + 1], b[i + 1])); g.f.append((a[i], b[i + 1], b[i]))

class Tree:
    def __init__(s, P, seed):
        s.P = P; r = s.rng = random.Random(seed); s.H = r.uniform(*P['H']); s.R = s.H * r.uniform(*P['R']); s.z0 = s.H * P['clear']; s.ph = [r.uniform(0, math.tau) for _ in range(4)]; s.br = []; s.cd = []
        T = P['trunk']; top = s.H * T.get('top', 1.); n = T.get('segs', 10); lean = T.get('lean', .03); d = Vector((r.uniform(-1, 1) * lean, r.uniform(-1, 1) * lean, 1)).normalized(); p = Vector((0, 0, -.4)); pts = [p.copy()]; seg = (top + .4) / n
        for i in range(n): d = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)) * T.get('wob', .04) + Vector((0, 0, T.get('stiff', .1)))).normalized(); p = p + d * seg; pts.append(p.copy())
        r0 = s.H * r.uniform(*T['r']) if isinstance(T['r'], tuple) else s.H * T['r']; fl = T.get('flare', 1.45); tp = T.get('taper', .4)
        rad = [r0 * (1 - (1 - tp) * (i / n) ** T.get('texp', 1.)) * (1 + (fl - 1) * math.exp(-max(0, pts[i].z) / (.035 * s.H))) for i in range(n + 1)]
        s.trunk = dict(pts=pts, rad=rad, level=0, len=top + .4, sw=[0.] * (n + 1)); s.br.append(s.trunk); s.cz = s.z0 + (s.H - s.z0) * P.get('centre', .45)
        s.kids(s.trunk, 0)
        s.info = ' '.join(f'O{l}:{sum(1 for b in s.br if b["level"] == l)}' for l in range(len(P['lv']) + 1)) + f' Karten:{len(s.cd)}'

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
        lump = 1 + L * (.6 * math.sin(2 * az + s.ph[0] + 3 * u) + .45 * math.sin(3 * az + s.ph[1] - 5 * u) + .3 * math.sin(5 * az + s.ph[2] + 9 * u)) / 1.35
        if u < 0: lim = s.R * s.prof(0) * max(0., 1 + u / max(.02, s.P.get('hang', .12))) * lump
        else: lim = s.R * s.prof(u) * lump
        return math.hypot(dx, dy) / max(.01, lim)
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
            if level >= 1 and i >= lv.get('free', 1) and s.env(p) > 1.: break
            pts.append(p)
        if len(pts) < 2: pts.append(pts[0] + d * seg * .5)
        m = len(pts) - 1; tp = lv.get('taper', .35); kw = lv.get('sway', .3)
        b = dict(pts=pts, rad=[max(.004, r0 * (1 - (1 - tp) * i / m)) for i in range(m + 1)], level=level, len=seg * m, sw=[min(1., sw0 + kw * (i / m) ** 1.5) for i in range(m + 1)]); s.br.append(b); s.kids(b, level); return b

    def kids(s, b, level):
        P = s.P; r = s.rng
        if level >= len(P['lv']): s.twigs(b); return
        lv = P['lv'][level]; t0, t1 = lv.get('t', (.25, 1.)); spots = []
        if level == 0:
            zt = b['pts'][-1].z; za = s.z0 + (zt - s.z0) * t0; zb = s.z0 + (zt - s.z0) * t1; tz = lambda z: (z + .4) / (zt + .4)
            if 'whorl' in lv:
                k, gap = lv['whorl']; z = za; off = r.uniform(0, math.tau)
                while z < zb:
                    off += math.tau / k / 2 + r.uniform(-.3, .3)
                    for i in range(k): spots.append((tz(z + r.uniform(-.06, .06)), off + i * math.tau / k + r.uniform(-.25, .25)))
                    z += gap * r.uniform(.8, 1.2)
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
            s.branch(p, d, L, max(.005, min(s.rad(b, t) * lv.get('rr', .5), .9 * s.rad(b, t)) * r.uniform(.85, 1.1)), level + 1, s.swat(b, t), lv)
        if lv.get('top') and level == 0:  # Wipfel: der Stamm läuft als dünner Trieb weiter
            p, T, _, _ = s.at(b, 1.); s.twigs(dict(pts=[p - T * .6, p + T * .25], rad=[.02, .01], level=1, len=.85, sw=[.5, .7]), top=True)

    def twigs(s, b, top=False):
        """Karten an einem Endast: seitliche Zweige, die ihre Fläche möglichst nach außen zeigen, und an der Spitze Karten, die wie Schindeln auf der Krone liegen"""
        tw = s.P['twig']; r = s.rng; L = b['len']; t0 = tw.get('t0', .2); n = max(1, round(L * (1 - t0) * tw['per'])); side = r.choice((-1, 1)); fl = tw.get('flat', .7)
        def rnd(d): v = d.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))); return v.normalized() if v.length > 1e-3 else perp(d, UP)
        def put(p, d, n0, t, k=1., ids='ids', cross=False):
            nr = n0 * fl + rnd(d) * (1 - fl); nr = nr - d * nr.dot(d); nr = nr.normalized() if nr.length > 1e-3 else n0; k *= 1 - tw.get('kron', 0.) * (1 - s.prof(max(0., min(1., (p.z - s.z0) / max(.01, s.H - s.z0))))); c = dict(p=p, d=d, n=nr, id=r.choice(tw.get(ids, tw['ids'])), k=r.uniform(*tw['size']) * k, sw=s.swat(b, t), e=s.env(p)); s.cd.append(c)
            if cross: s.cd.append(dict(c, n=d.cross(nr).normalized()))  # steile Triebe als Kreuz, sonst sieht man sie von der Seite nur als Strich
        for i in range(n):
            t = t0 + (1 - t0) * (i + r.uniform(.2, .8)) / n; p, T, _, _ = s.at(b, t); U = perp(T, UP); V = T.cross(U); side = -side; sp = math.radians(tw.get('spread', 50)) * r.uniform(.6, 1.25); phi = side * math.pi / 2 + r.gauss(0, math.radians(tw.get('scatter', 40)))
            d = T * math.cos(sp) + (U * math.cos(phi) + V * math.sin(phi)) * math.sin(sp); d = (d + UP * (tw.get('lift', 0.) - tw.get('droop', 0.) * r.uniform(.5, 1.5))).normalized(); put(p, d, perp(d, s.out(p)), t)
        p, T, _, _ = s.at(b, 1.)
        if tw.get('tip', True): d = (T + UP * (tw.get('lift', 0.) - tw.get('tipdroop', tw.get('droop', 0.) * .5))).normalized(); put(p, d, perp(d, s.out(p) + rnd(d) * .6) if tw.get('tipflat') is None else perp(d, UP), 1., tw.get('tipsize', 1.), 'tipids', abs(d.z) > tw.get('cross', .6))
        for i in range(tw.get('shell', 0)):  # Schindeln: liegen in der Kronenfläche, Fuß am Astende, hängen leicht
            o = s.out(p); q = rnd(o) - UP * tw.get('shelldroop', .5); d = q - o * q.dot(o); d = (d.normalized() + o * r.uniform(-.25, .15)).normalized(); put(p - d * .25, d, perp(d, o), 1., tw.get('shellsize', 1.), 'shellids')

    # ------------------------------------------------------------ Netze
    def shade(s, p, e=None):
        """Verschattung im Inneren der Krone: außen hell, innen und unten dunkler"""
        if p.z < s.z0: return 1 - .28 * max(0., p.z / max(.1, s.z0)) ** 2
        e = s.env(p) if e is None else e; u = (p.z - s.z0) / max(.01, s.H - s.z0); return max(.22, min(1., (.3 + .7 * min(1., e) ** 1.6) * (.72 + .28 * min(1., max(0., u) * 1.6))))
    def out(s, p):
        ax, ay = s.axis(s.cz); v = Vector((p.x - ax, p.y - ay, (p.z - s.cz) * .85)); v = v.normalized() if v.length > 1e-3 else UP.copy(); return (v + UP * .28).normalized()

    def wood(s, lod, tile):
        g = Geo(); W = s.P.get('wood', {}); mx = W.get('near', 2) if lod == 0 else W.get('mid', 1); mn = W.get('min', .012) if lod == 0 else W.get('minmid', .035); r = random.Random(7)
        for b in s.br:
            if b['level'] > mx or b['rad'][0] < mn: continue
            r0 = b['rad'][0]; sides = (10 if r0 > .22 else 8 if r0 > .12 else 6 if r0 > .05 else 5 if r0 > .025 else 4 if r0 > .014 else 3)
            if lod: sides = max(3, sides // 2 + (1 if b['level'] == 0 else 0))
            def wf(k, b=b): p = b['pts'][k]; return (min(1., max(0., p.z / s.H) ** 2), b['sw'][k], 0., s.shade(p))
            tube(g, b['pts'], b['rad'], sides, tile, wf, v0=r.uniform(0, tile * 3), keep=2 if lod and len(b['pts']) > 3 else 1)
        return g

    def leaves(s, lod, cards, bend=.12, mix=.62):
        """cards: Name → dict(w, h, pivot, uv=(u0, v0, u1, v1)). Stufe 0: gebogene Karten. Stufe 1: nur die äußere Hülle der Krone (das Innere sieht man von fern nicht), größer, flach und nach außen gedreht: so deckt jede Karte von der Seite möglichst viel"""
        g = Geo(); tw = s.P['twig']; grow = 1 if lod == 0 else tw.get('grow', 1.8); face = tw.get('face', .55) if lod else 0; rows = (0., .55, 1.) if lod == 0 and tw.get('rows', 2) == 3 else (0., 1.); pick = None
        if lod: n = max(min(len(s.cd), tw.get('least', 240)), round(len(s.cd) / tw.get('thin', 5) * tw.get('keep', 1.5))); rr = random.Random(3); pick = set(sorted(range(len(s.cd)), key=lambda i: -(min(1.4, s.cd[i]['e']) + .22 * rr.random()))[:n])
        for i, c in enumerate(s.cd):
            if pick is not None and i not in pick: continue
            cd = cards[c['id']]; w, h = cd['w'] * c['k'] * grow, cd['h'] * c['k'] * grow; u0, v0, u1, v1 = cd['uv']; d, n = c['d'], c['n']; x = d.cross(n).normalized(); o = s.out(c['p'])
            if n.dot(o) < 0: n = -n; x = -x
            if face:  # Karte zur Seite hin aufstellen; zeigt der Zweig selbst nach außen, hängt sie schräg herab wie ein Fichtenast
                oh = Vector((o.x, o.y, 0)); nf = (o + (oh.normalized() if oh.length > 1e-3 else o) * .7).normalized(); n = (n * (1 - face) + nf * face).normalized(); d = d - n * d.dot(n)
                if d.length < .3: d = -UP - n * (-UP).dot(n)
                d = d.normalized(); x = d.cross(n).normalized()
            ao = s.shade(c['p'], c['e']); base = c['p'] - d * (h * .04); ix = []
            for t in rows:
                for sx in (0., 1.):
                    p = base + d * (t * h) + x * ((sx - cd['pivot']) * w) - n * (bend * t * t * h); nn = (n * (1 - mix) + s.out(p) * mix).normalized()
                    ix.append(g.add(p, nn, (u0 + (u1 - u0) * sx, v0 + (v1 - v0) * t), (min(1., max(0., p.z / s.H) ** 2), min(1., c['sw'] + .12 * t), t, ao)))
            for q in range(len(rows) - 1): a = ix[q * 2]; g.f.append((a, a + 1, a + 3)); g.f.append((a, a + 3, a + 2))
        return g

    def bounds(s):
        pts = [p for b in s.br for p in b['pts']] + [c['p'] + c['d'] * 1.2 for c in s.cd]; ax, ay = s.axis(s.cz)
        return max(math.hypot(p.x - ax, p.y - ay) for p in pts), max(p.z for p in pts)
