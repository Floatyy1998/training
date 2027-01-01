# Werkzeug für Tiermodelle: Ein Körper wird aus weich verschmolzenen Rohren und Eiern als Abstandsfeld beschrieben, wie Ton, den man anträgt.
# Daraus entstehen feines Netz, Stufen (nah, mittel, fern), Knochengewichte, UV, Farb-, Normal- und ORM-Bilder, Haarkarten und das GLB im Format von src/welt/tiere/tiere.ts.
# Nur in Blender 4.5 benutzen (numpy und openvdb sind dabei). Achsen: +x links, +y oben, +z vorn, Meter. Beispiel: tiere_lama.py
import bpy, json, math, os, struct, sys, time
import numpy as np
import openvdb as vdb

F32 = np.float32
_t0 = time.time()
def sag(*a): print('TIER %6.1fs' % (time.time() - _t0), *a, flush=True)
def vek(*a): return np.array(a, F32)
def norm(v, axis=-1): return v / np.maximum(np.linalg.norm(v, axis=axis, keepdims=True), 1e-9)
def glatt(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- Rauschen ----------
def _hash(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 1274126177 + s * 982451653) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff).astype(F32) / 65535
def rauschen(p, freq, seed=0):
    """weiches Zufallsfeld 0..1 im Raum"""
    q = p * freq; i = np.floor(q).astype(np.int64); f = (q - i).astype(F32); f = f * f * (3 - 2 * f); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out
def fbm(p, freq, seed=0, okt=4, rau=.5):
    a, s, o = 1., 0., 0
    for k in range(okt): o = o + a * rauschen(p, freq * 2 ** k, seed + k * 17); s += a; a *= rau
    return o / s

class Strichfeld:
    """Zufallsmuster, das den Haaren folgt. Je Würfel von zelle m gilt eine feste Richtung mit eigenem Bezugspunkt, dazwischen wird übergeblendet.
    Ein gemeinsamer Bezugspunkt für das ganze Tier ginge schief: wo sich der Strich dreht (Kehle, Auge, Schnauze), staucht sich das Muster dort zu Flecken und Ringen."""
    def __init__(s, p, d, zelle=.04):
        s.z = zelle; s.fest = None; k, w = s.ecken_(p); u, wo = np.unique(k.ravel(), return_inverse=True); wo = wo.reshape(k.shape); D = np.zeros((len(u), 3), np.float64); W = np.zeros(len(u), np.float64)
        for j in range(8):
            W += np.bincount(wo[:, j], w[:, j], len(u))
            for a in range(3): D[:, a] += np.bincount(wo[:, j], w[:, j] * d[:, a], len(u))
        s.u, s.D = u, (D / np.maximum(W, 1e-9)[:, None]).astype(F32) # kürzer als 1, wo sich Richtungen widersprechen: dort wird weniger gestreckt
    def ecken_(s, p):
        q = p / s.z; i = np.floor(q).astype(np.int64); f = (q - i).astype(F32); f = f * f * (3 - 2 * f); k = np.empty((len(p), 8), np.int64); w = np.empty((len(p), 8), F32)
        for j in range(8): e = np.array([j & 1, j >> 1 & 1, j >> 2 & 1]); g = i + e + 4096; k[:, j] = (g[:, 0] << 28) | (g[:, 1] << 14) | g[:, 2]; w[:, j] = np.prod(np.where(e, f, 1 - f), 1)
        return k, w
    def fbm(s, p, freq, seed, okt, strecke):
        k, w = s.ecken_(p); ix = np.clip(np.searchsorted(s.u, k), 0, len(s.u) - 1); w = np.where((s.u[ix] == k) & (w > .04), w, 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); out = np.zeros(len(p), F32)
        for j in range(8):
            m = np.nonzero(w[:, j] > 0)[0]
            if not len(m): continue
            g = k[m, j]; c = (np.stack([g >> 28, g >> 14 & 16383, g & 16383], 1) - 4096).astype(F32) * s.z; d = s.D[ix[m, j]]; b = np.linalg.norm(d, axis=1, keepdims=True); d = d / np.maximum(b, 1e-6); v = p[m] - c; out[m] += w[m, j] * (fbm(c + v - d * (v * d).sum(1, keepdims=True) * strecke * b, freq, seed, okt) - .5)
        return .5 + out / np.maximum(np.sqrt((w * w).sum(1)), 1e-6) # Überblenden dämpft das Muster, das wird ausgeglichen

# ---------- Abstandsfeld ----------
class Rohr:
    """Rohr entlang von Stützpunkten. punkte: Liste von dict(p=(x,y,z), r=Radius, f=Stauchung quer, b={Knochen: Anteil}, l=Felllänge)"""
    def __init__(s, punkte, k=.03, quer=(1, 0, 0), fein=3, strich=1., minus=False, art='haut', hang=.45):
        P = np.array([q['p'] for q in punkte], F32); R = np.array([q['r'] for q in punkte], F32); S = np.array([q.get('f', 1.) for q in punkte], F32); L = np.array([q.get('l', 0.) for q in punkte], F32)
        n = len(P); t = np.linspace(0, n - 1, (n - 1) * fein + 1) if n > 2 else np.linspace(0, n - 1, 2)
        def cr(A):
            A = A.reshape(n, -1); i = np.clip(np.floor(t).astype(int), 0, n - 2); f = (t - i)[:, None]; g = lambda k: A[np.clip(k, 0, n - 1)]
            p0 = np.where((i - 1 < 0)[:, None], 2 * g(i) - g(i + 1), g(i - 1)); p3 = np.where((i + 2 > n - 1)[:, None], 2 * g(i + 1) - g(i), g(i + 2)); p1, p2 = g(i), g(i + 1)
            return (.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)).astype(F32)
        s.P = cr(P); s.R = np.maximum(cr(R)[:, 0], .0015); s.S = cr(S)[:, 0]; s.L = np.maximum(cr(L)[:, 0], 0); s.t = t
        s.B = [q.get('b') for q in punkte]; s.k = k; s.q = norm(vek(*quer)); s.minus = minus; s.art = art; s.strich = strich; s.hang = hang; s.n = n
        s.lo = (s.P - s.R[:, None] * np.maximum(1, s.S)[:, None]).min(0); s.hi = (s.P + s.R[:, None] * np.maximum(1, s.S)[:, None]).max(0)
    def dist(s, p, mehr=False):
        best = np.full(len(p), 1e9, F32); ti = np.zeros(len(p), F32) if mehr else None
        for i in range(len(s.P) - 1):
            a, b = s.P[i], s.P[i + 1]; ab = b - a; l2 = float(ab @ ab) + 1e-12; ap = p - a; u = np.clip((ap @ ab) / l2, 0, 1); q = ap - u[:, None] * ab; r = s.R[i] + (s.R[i + 1] - s.R[i]) * u; f = s.S[i] + (s.S[i + 1] - s.S[i]) * u
            qq = q @ s.q; l = np.sqrt(np.einsum('ij,ij->i', q, q)); ls = np.sqrt(np.maximum(l * l + (1 / (f * f) - 1) * qq * qq, 0)); d = (ls - r) * np.where(ls > 1e-6, np.maximum(l, 1e-6) / np.maximum(ls, 1e-6), f)
            if mehr: m = d < best; ti = np.where(m, s.t[i] + (s.t[i + 1] - s.t[i]) * u, ti)
            best = np.minimum(best, d)
        return (best, ti) if mehr else best
    def eigen(s, ti):
        x = np.interp(ti, s.t, s.L).astype(F32); i = np.clip(np.searchsorted(s.t, ti) - 1, 0, len(s.P) - 2); return x, norm(s.P[i + 1] - s.P[i]) * s.strich
class Ei:
    """Ellipsoid. r: halbe Achsen, nick/gier/roll: Drehung in Grad"""
    def __init__(s, p, r, b=None, k=.03, nick=0, gier=0, roll=0, l=0., minus=False, art='haut', strich=(0, -1, 0), hang=.45):
        s.c = vek(*p); s.r = vek(*r); s.k = k; s.minus = minus; s.art = art; s.l = l; s.B = [b]; s.richt = norm(vek(*strich)); s.hang = hang; s.n = 1
        cx, sx = math.cos(math.radians(nick)), math.sin(math.radians(nick)); cy, sy = math.cos(math.radians(gier)), math.sin(math.radians(gier)); cz, sz = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        s.M = (np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])).astype(F32)
        e = np.sqrt((s.M ** 2) @ (s.r ** 2)); s.lo = s.c - e; s.hi = s.c + e
    def dist(s, p, mehr=False):
        q = (p - s.c) @ s.M; k0 = np.linalg.norm(q / s.r, axis=1); k1 = np.linalg.norm(q / (s.r * s.r), axis=1); d = np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -float(s.r.min())).astype(F32)
        return (d, np.zeros(len(p), F32)) if mehr else d
    def eigen(s, ti): return np.full(len(ti), s.l, F32), np.repeat(s.richt[None], len(ti), 0)

def spiegel(t):
    """dasselbe Teil auf der rechten Seite; Knochen …L werden …R"""
    import copy; m = copy.copy(t); f = vek(-1, 1, 1)
    if isinstance(t, Rohr): m.P = t.P * f; m.q = t.q * f
    else: m.c = t.c * f; m.M = (np.diag([-1, 1, 1]) @ t.M @ np.diag([-1, 1, 1])).astype(F32); m.richt = t.richt * f
    m.lo = np.array([-t.hi[0], t.lo[1], t.lo[2]], F32); m.hi = np.array([-t.lo[0], t.hi[1], t.hi[2]], F32); tausch = lambda n: n[:-1] + 'R' if n.endswith('L') else n[:-2] + 'R' + n[-1] if len(n) > 2 and n[-2] == 'L' and n[-1].isdigit() else n
    m.B = [None if b is None else {tausch(k): w for k, w in b.items()} for b in t.B]; return m

class Koerper:
    def __init__(s, beule=None): s.teile = []; s.beule = beule   # beule(p, l) -> zusätzliche Dicke in m, l = Felllänge
    def dazu(s, t, paar=False):
        s.teile.append(t)
        if paar: s.teile.append(spiegel(t))
        return t
    def feld(s, p, nah=.09):
        """Abstand zur Oberfläche. nah: nur Teile, deren Kasten näher als dieser Wert ist; weiter weg gilt 0,2 (None: alle Teile)"""
        d = np.full(len(p), 1e9 if nah is None else max(.2, nah), F32); lo, hi = (p.min(0), p.max(0))
        for t in s.teile:
            if nah is not None and (np.any(t.lo - nah > hi) or np.any(t.hi + nah < lo)): continue
            if nah is not None: m = np.all((p > t.lo - nah) & (p < t.hi + nah), 1); idx = np.nonzero(m)[0]
            else: idx = slice(None)
            if nah is not None and not len(idx): continue
            e = t.dist(p[idx]); a = d[idx]; k = max(t.k, 1e-4)
            if t.minus: h = np.maximum(k - np.abs(a + e), 0) / k; d[idx] = np.maximum(a, -e) + h * h * k * .25
            else: h = np.maximum(k - np.abs(a - e), 0) / k; d[idx] = np.minimum(a, e) - h * h * k * .25
        return np.maximum(d, -p[:, 1])   # Füße unten flach
    def eigen(s, p, weich=.014, knochen=None, kweich=.028):
        """je Punkt: Felllänge, Strichrichtung, Anteil jeder Art, Knochengewichte (n x Knochen)"""
        n = len(p); wl = np.zeros(n, F32); al = np.zeros(n, F32); L = np.zeros(n, F32); D = np.zeros((n, 3), F32); arten = {}; K = np.zeros((n, len(knochen)), F32) if knochen else None; E = []
        for t in s.teile: # nur Punkte in der Nähe des Teils rechnen
            m = np.nonzero(np.all((p > t.lo - .13) & (p < t.hi + .13), 1))[0]; d = np.full(n, 1., F32); ti = np.zeros(n, F32)
            if len(m): d[m], ti[m] = t.dist(p[m], True)
            E.append((d, ti))
        dmin = np.min([e[0] for e, t in zip(E, s.teile) if not t.minus], 0); dk = np.min([e[0] for e, t in zip(E, s.teile) if not t.minus and t.B[0] is not None], 0)
        for (d, ti), t in zip(E, s.teile):
            if t.minus:
                if t.art != 'haut': arten[t.art] = np.maximum(arten.get(t.art, 0), glatt(.004, -.001, d))
                continue
            w = np.exp(-np.clip((d - dmin) / weich, 0, 40)); l, r = t.eigen(ti); r = norm(r * (1 - t.hang) + vek(0, -1, 0) * t.hang); L += w * l; D += w[:, None] * r; wl += w; w = np.exp(-np.clip((d - dmin) / .0035, 0, 40)); al += w; arten[t.art] = arten.get(t.art, 0) + w   # Arten schärfer getrennt als Fell
            if K is not None and t.B[0] is not None:
                w = np.exp(-np.clip((d - dk) / kweich, 0, 40)); i = np.clip(np.floor(ti).astype(int), 0, max(0, t.n - 2)); f = np.clip(ti - i, 0, 1)
                for j in range(t.n):
                    a = (np.where(i == j, 1 - f, 0) + np.where(i + 1 == j, f, 0)) if t.n > 1 else np.ones(n, F32)
                    for b, g in (t.B[j] or {}).items(): K[:, knochen.index(b)] += w * a * g
        for a in arten: arten[a] = arten[a] / al if a not in ('loch',) and not any(t.minus and t.art == a for t in s.teile) else arten[a]
        if K is not None: K /= np.maximum(K.sum(1, keepdims=True), 1e-9)
        return L / wl, norm(D), arten, K
    def voll(s, p, l=None): # l: Felllänge, wenn sie schon bekannt ist (spart viel Zeit)
        d = s.feld(p)
        if s.beule is None: return d
        if l is None: l = s.eigen(p)[0]
        return d - s.beule(p, l)
    def gradient(s, p, h=.0015, f=None):
        f = f or s.feld; k = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], F32); return norm(sum(k[i] * f(p + k[i] * h)[:, None] for i in range(4)))

def netz(K, h=.004, rand=.03):
    """feines Netz aus dem Abstandsfeld, links gerechnet und gespiegelt"""
    lo = np.min([t.lo for t in K.teile if not t.minus], 0) - rand; hi = np.max([t.hi for t in K.teile if not t.minus], 0) + rand; lo[1] = min(lo[1], -h * 4); lo[0] = -h * 3; nx, ny, nz = [int(math.ceil((hi[i] - lo[i]) / h)) + 1 for i in range(3)]; A = np.full((nx, ny, nz), .2, F32); B = 48
    x = lo[0] + np.arange(nx) * h; y = lo[1] + np.arange(ny) * h; z = lo[2] + np.arange(nz) * h
    for i in range(0, nx, B):
        for j in range(0, ny, B):
            for k in range(0, nz, B):
                X, Y, Z = np.meshgrid(x[i:i + B], y[j:j + B], z[k:k + B], indexing='ij'); p = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(F32); a = p.min(0) - .06; b = p.max(0) + .06
                if not any(np.all(t.hi > a) and np.all(t.lo < b) for t in K.teile if not t.minus): continue
                d = K.feld(p, .06)
                if K.beule is not None:
                    m = np.abs(d) < .03
                    if m.any(): d[m] -= K.beule(p[m], K.eigen(p[m])[0])
                A[i:i + B, j:j + B, k:k + B] = d.reshape(X.shape)
    A = np.concatenate([A[4:][::-1], A[3:]], 0); x0 = -(nx - 4) * h
    g = vdb.FloatGrid(.2); g.copyFromArray(A); pts, tris, quads = g.convertToPolygons(0., 0.); pts = pts * h + vek(x0, lo[1], lo[2]); sag('Gitter', A.shape, 'Ecken', len(pts)); return pts.astype(F32), tris, quads

def dreiecke(quads, tris): q = np.asarray(quads, int).reshape(-1, 4); return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]], np.asarray(tris, int).reshape(-1, 3)])
def objekt(name, pts, flaechen):
    m = bpy.data.meshes.new(name)
    if isinstance(flaechen, np.ndarray): # schneller Weg für reine Dreiecke
        n, k = len(flaechen), flaechen.shape[1]; m.vertices.add(len(pts)); m.vertices.foreach_set('co', np.asarray(pts, F32).ravel()); m.loops.add(n * k); m.loops.foreach_set('vertex_index', flaechen.astype(np.int32).ravel()); m.polygons.add(n); m.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32)); m.update(calc_edges=True); m.validate(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
    m.from_pydata(pts.tolist() if len(pts) < 3e6 else pts, [], [list(map(int, f)) for f in flaechen]); m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def anwenden(o, mod):
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=mod.name)
def ausduennen(o, ziel, gewicht=None, faktor=1., gleich=True):
    """auf etwa ziel Dreiecke verringern. gewicht: 0..1 je Ecke, wo mehr übrig bleiben soll"""
    m = o.modifiers.new('duenn', 'DECIMATE'); o.data.calc_loop_triangles(); m.ratio = min(1, ziel / max(1, len(o.data.loop_triangles))); m.use_collapse_triangulate = True; m.use_symmetry = gleich; m.symmetry_axis = 'X'
    if gewicht is not None:
        g = o.vertex_groups.new(name='wichtig'); lv = np.round(np.clip(gewicht, 0, .92) * 20).astype(int)   # Gewicht 1 würde die Ecken ganz sperren
        for v in range(21):
            ix = np.nonzero(lv == v)[0]
            if len(ix): g.add(ix.tolist(), v / 20, 'REPLACE')
        m.vertex_group = 'wichtig'; m.invert_vertex_group = True; m.vertex_group_factor = faktor
    anwenden(o, m); o.data.calc_loop_triangles(); return o
def feld_xyz(o): a = np.empty(len(o.data.vertices) * 3, F32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setz_xyz(o, p): o.data.vertices.foreach_set('co', p.astype(F32).ravel()); o.data.update()
def anlegen(o, K, l=2):
    """Ecken nach dem Ausdünnen wieder genau auf die Oberfläche ziehen"""
    p = feld_xyz(o); fl = K.eigen(p)[0] if K.beule else None
    for _ in range(l): g = K.gradient(p); p = p - g * np.clip(K.voll(p, fl), -.01, .01)[:, None]
    p[:, 1] = np.maximum(p[:, 1], 0); setz_xyz(o, p)

def kanten(o, wahl=None):
    """Kanten so drehen, dass benachbarte Dreiecke möglichst wenig gegeneinander knicken: an dünnen Beinen und Ohren bleiben sonst abstehende Zipfel. wahl(p): nur dort, denn grobe Röhren (Schwanz) werden davon flach. Nur vor dem Abwickeln oder wenn die Bildlage danach neu gesucht wird"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); ka = b.edges[:]; ja = wahl(np.array([(k.verts[0].co + k.verts[1].co) / 2 for k in ka], F32)) if wahl else np.ones(len(ka), bool); ka = [k for k, x in zip(ka, ja) if x]; fl = list({f for k in ka for f in k.link_faces}); w = lambda: sum(k.is_manifold and k.calc_face_angle(0) > 1.75 for k in b.edges); v = w(); bmesh.ops.beautify_fill(b, faces=fl, edges=[k for k in ka if k.is_manifold], method='ANGLE'); sag('Kanten gedreht, scharfe Knicke', v, '->', w()); b.to_mesh(o.data); b.free(); o.data.update()

def falten(o, K, runden=14, grenze=.3, merken=False):
    """umgeklappte und abstehende Dreiecke, die beim Ausdünnen entstehen: ihre Ecken auf die Mitte der Nachbarn und zurück auf die Haut. merken: am Ende gilt die beste Runde, nicht die letzte"""
    me = o.data; vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); tri = vi.reshape(-1, 3); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); n = len(me.vertices); c = np.bincount(e.ravel(), minlength=n).astype(F32)[:, None]; start = None; best = (10 ** 9, None)
    for r in range(runden + 1):
        p = feld_xyz(o); fn = norm(np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])); s_ = (fn * K.gradient(p[tri].mean(1))).sum(1); s_ = s_ if s_.mean() > 0 else -s_; m = np.nonzero(s_ < grenze)[0]; mi = p[tri[m]].mean(1); m = m[K.feld(mi - K.gradient(mi) * .010) < -.0045] if len(m) else m; start = len(m) if start is None else start
        if len(m) < best[0]: best = (len(m), p.copy())
        if not len(m) or r == runden: break
        v = np.unique(tri[m]); S = np.zeros((n, 3), F32); np.add.at(S, e[:, 0], p[e[:, 1]]); np.add.at(S, e[:, 1], p[e[:, 0]]); x = p[v] * .35 + (S / np.maximum(c, 1))[v] * .65
        for _ in range(2): x = x - K.gradient(x) * np.clip(K.voll(x), -.01, .01)[:, None]
        x[:, 1] = np.maximum(x[:, 1], 0); p[v] = x; setz_xyz(o, p)
    if merken and best[0] < len(m): setz_xyz(o, best[1]); sag('Falten: beste Runde', best[0], 'statt', len(m)); return best[0]
    sag('Falten', start, '->', len(m), 'Stellen', np.round(p[tri[m]].mean(1)[:6], 2).tolist()); return len(m)

def ohne_splitter(o, weite=.0007):
    """Dreiecke ohne Fläche und doppelte Kanten entfernen"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); n = len(b.faces); bmesh.ops.dissolve_degenerate(b, edges=b.edges[:], dist=weite); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3]); weg = [f for f in b.faces if f.calc_area() < 2e-7]; bmesh.ops.delete(b, geom=weg, context='FACES_ONLY'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); mehr = sum(len(k.link_faces) != 2 for k in b.edges); sag('Splitter', n - len(b.faces), 'offene oder mehrfache Kanten', mehr); b.to_mesh(o.data); b.free(); o.data.update()

def mittelschnitt(o, dist=.006, ziehen=0.):
    """Dreiecke, die über die Körpermitte reichen, dort teilen: links und rechts liegen im Bild an verschiedenen Stellen. ziehen: Ecken so nah an der Mitte genau darauf legen, dann ist die Naht gerade"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); n = len(b.faces); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=dist, plane_co=(0, 0, 0), plane_no=(1, 0, 0)); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3]); [setattr(v.co, 'x', 0.) for v in b.verts if abs(v.co.x) < ziehen]; sag('Mittelschnitt', n, '->', len(b.faces)); b.to_mesh(o.data); b.free(); o.data.update()

def trennen(o, stueck):
    """Nähte nach Körperteilen: stueck(Mitte, Normale) -> Nummer je Fläche. Kleine Splitter gehen an den Nachbarn. Rückgabe: Nummer je Fläche"""
    me = o.data; nf = len(me.polygons); c = np.empty(nf * 3, F32); me.polygons.foreach_get('center', c); fn = np.empty(nf * 3, F32); me.polygons.foreach_get('normal', fn); c, fn = c.reshape(-1, 3), fn.reshape(-1, 3); z = np.asarray(stueck(c, fn), int); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); t = vi.reshape(-1, 3); ed = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); fi = np.tile(np.arange(nf), 3); od = np.lexsort((ed[:, 1], ed[:, 0])); ed, fi = ed[od], fi[od]; gl = np.nonzero((ed[1:] == ed[:-1]).all(1))[0]; a, b = fi[gl], fi[gl + 1]; ke = ed[gl]; nb = [[] for _ in range(nf)]
    for x, y in zip(a.tolist(), b.tolist()): nb[x].append(y); nb[y].append(x)
    for _ in range(8): # gezackte Grenzen begradigen
        n = 0
        for f in range(nf):
            k = [z[g] for g in nb[f]]
            for q in set(k):
                if q != z[f] and k.count(q) >= 2: z[f] = q; n += 1; break
        if not n: break
    for _ in range(6): # abgetrennte kleine Splitter
        insel = -np.ones(nf, int); li = []
        for f in range(nf):
            if insel[f] >= 0: continue
            st = [f]; insel[f] = len(li); g = [f]
            while st:
                x = st.pop()
                for y in nb[x]:
                    if insel[y] < 0 and z[y] == z[x]: insel[y] = len(li); st.append(y); g.append(y)
            li.append(g)
        klein = [g for g in li if len(g) < 26]
        if not klein: break
        for g in klein:
            r = [z[y] for x in g for y in nb[x] if insel[y] != insel[g[0]]]
            if r: z[g] = max(set(r), key=r.count)
    grenze = z[a] != z[b]; naht = {tuple(x) for x in ke[grenze].tolist()}; ev = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ev); me.edges.foreach_set('use_seam', [tuple(x) in naht for x in np.sort(ev.reshape(-1, 2), 1).tolist()]); me.update(); sag('Teile', len(li), 'kleinstes', min(len(g) for g in li)); return z

def abwickeln(o, gross=None, rand=.002, winkel=72, strich=None, stueck=None):
    """UV für das ganze Tier, überall gleich fein. gross: Faktor je Fläche (z. B. Kopf 1.8). strich(p) -> Haarrichtung: Inseln so drehen, dass das Haar im Bild nach unten läuft. stueck(Mitte, Normale) -> Nummer: wenige große Teile mit wenig Verzerrung statt vieler kleiner"""
    for x in bpy.context.selected_objects: x.select_set(False)
    if stueck is not None: trennen(o, stueck)
    if not o.data.uv_layers: o.data.uv_layers.new(name='uv')
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); (bpy.ops.uv.smart_project(angle_limit=math.radians(winkel), island_margin=rand, area_weight=.3) if stueck is None else bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', fill_holes=True, no_flip=True, iterations=60, margin=rand)); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    if gross is not None: # Inseln einzeln vergrößern: Eine Insel gilt als groß, wenn die meisten ihrer Flächen es sind
        me = o.data; uv = np.empty(len(me.loops) * 2, F32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); nl = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', nl); ls = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_start', ls); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi)
        eltern = list(range(len(me.polygons)))
        def wurzel(a):
            while eltern[a] != a: eltern[a] = eltern[eltern[a]]; a = eltern[a]
            return a
        kante = {}
        for f in range(len(ls)):
            for q in range(nl[f]):
                a, b = ls[f] + q, ls[f] + (q + 1) % nl[f]; k = tuple(sorted(((vi[a], round(float(uv[a, 0]), 5), round(float(uv[a, 1]), 5)), (vi[b], round(float(uv[b, 0]), 5), round(float(uv[b, 1]), 5)))))
                if k in kante: eltern[wurzel(f)] = wurzel(kante[k])
                else: kante[k] = f
        w = np.array([wurzel(f) for f in range(len(ls))])
        if strich is not None: # Haarrichtung je Fläche in das Bild übertragen und über die Insel mitteln
            P = feld_xyz(o); a_, b_, c_ = ls, ls + 1, ls + 2; e1, e2 = P[vi[b_]] - P[vi[a_]], P[vi[c_]] - P[vi[a_]]; t1, t2 = uv[b_] - uv[a_], uv[c_] - uv[a_]; d = strich((P[vi[a_]] + P[vi[b_]] + P[vi[c_]]) / 3); g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); h1, h2 = (d * e1).sum(1), (d * e2).sum(1); de = np.maximum(g11 * g22 - g12 * g12, 1e-16); x1, x2 = (h1 * g22 - h2 * g12) / de, (h2 * g11 - h1 * g12) / de; q = t1 * x1[:, None] + t2 * x2[:, None]; q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9) * np.sqrt(de)[:, None]; gut = []
            for r in np.unique(w):
                fs = np.nonzero(w == r)[0]; s = q[fs].sum(0); gut.append((np.sqrt(de[fs]).sum(), np.linalg.norm(s))); an = -math.pi / 2 - math.atan2(s[1], s[0]); li = np.concatenate([np.arange(ls[f], ls[f] + nl[f]) for f in fs]); c = uv[li].mean(0); co, si = math.cos(an), math.sin(an); v = uv[li] - c; uv[li] = c + np.stack([v[:, 0] * co - v[:, 1] * si, v[:, 0] * si + v[:, 1] * co], 1)
            gut = np.array(gut); sag('Haarstrich im Bild: Inseln', len(gut), 'Übereinstimmung', round(float(gut[:, 1].sum() / gut[:, 0].sum()), 3))
        for r in np.unique(w):
            fs = np.nonzero(w == r)[0]; s = float(np.mean(gross[fs]))
            if stueck is not None: q_ = np.array([ls[f] for f in fs]); P_ = feld_xyz(o)[vi]; a3 = np.linalg.norm(np.cross(P_[q_ + 1] - P_[q_], P_[q_ + 2] - P_[q_]), axis=1).sum(); d1_, d2_ = uv[q_ + 1] - uv[q_], uv[q_ + 2] - uv[q_]; s *= math.sqrt(max(a3, 1e-10) / max(np.abs(d1_[:, 0] * d2_[:, 1] - d1_[:, 1] * d2_[:, 0]).sum(), 1e-12)) * .1   # genau nach der echten Fläche
            if stueck is not None: # entartete Inseln (im Bild fast nur ein Strich) würden sonst riesig und drücken alle anderen klein
                b_ = float(np.linalg.norm(np.ptp(uv[(q_[:, None] + np.arange(3)).ravel()], axis=0))) * s; w_ = float(np.linalg.norm(np.ptp(P_[(q_[:, None] + np.arange(3)).ravel()], axis=0))) * float(np.mean(gross[fs])) * .1
                if b_ > 3.2 * w_: sag('Insel entartet: Flächen', len(fs), 'Mitte', np.round(P_[q_].mean(0), 2).tolist(), 'wäre', round(b_ / max(w_, 1e-9), 1), 'mal zu lang'); s *= 3.2 * w_ / b_
            if stueck is not None or abs(s - 1) > .05: li = np.concatenate([np.arange(ls[f], ls[f] + nl[f]) for f in fs]); c = uv[li].mean(0); uv[li] = c + (uv[li] - c) * s
        me.uv_layers.active.data.foreach_set('uv', uv.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=strich is None, scale=True, margin_method='FRACTION', margin=rand, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    if stueck is not None:
        P, uv, tri, _ = ecken(o); T, _ = rastern(uv, tri, 512); d1, d2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]; f2 = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; f3 = np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1); q = np.sqrt(np.abs(f2) / np.maximum(f3, 1e-12))
        if (T >= 0).mean() < .35:
            P0 = feld_xyz(o); me = o.data; ls = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_start', ls); nl = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', nl); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); u_ = np.empty(len(me.loops) * 2, F32); me.uv_layers.active.data.foreach_get('uv', u_); u_ = u_.reshape(-1, 2); mi = np.array([P0[vi[a:a + b]].mean(0) for a, b in zip(ls, nl)]); num = np.asarray(stueck(mi, np.array([p.normal for p in me.polygons], F32)))
            for r in np.unique(num): li = np.concatenate([np.arange(ls[f], ls[f] + nl[f]) for f in np.nonzero(num == r)[0]]); sag('Stück', int(r), 'Flächen', int((num == r).sum()), 'Mitte', np.round(mi[num == r].mean(0), 2).tolist(), 'Bildmaß', np.round(np.ptp(u_[li], axis=0), 3).tolist())
            raise SystemExit(f'Bildaufteilung misslungen (gefüllt {float((T >= 0).mean()):.3f}), nichts gespeichert')
        sag('Bild gefüllt', round(float((T >= 0).mean()), 3), 'doppelt belegt', round(float(np.abs(f2).sum() / 2 / max(1e-9, (T >= 0).mean())), 3), 'umgeklappt', int(min((f2 > 0).sum(), (f2 < 0).sum())), 'mm je Bildpunkt bei 1024: fein/mittel/grob', *[round(float(1000 / 1024 / x), 2) for x in np.percentile(q, (95, 50, 5))])

def ecken(o):
    """Netz mit UV in Ecken zerlegen, die sich nur bei gleicher UV teilen: Lage, Normale, UV (glTF: v nach unten), Dreiecke, Ursprungsecke"""
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); lt = np.empty(nt * 3, int); me.loop_triangles.foreach_get('loops', lt); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); P = feld_xyz(o); uv = np.zeros((len(me.loops), 2), F32)
    if me.uv_layers.active: a = np.empty(len(me.loops) * 2, F32); me.uv_layers.active.data.foreach_get('uv', a); uv = a.reshape(-1, 2)
    key = np.stack([vi, np.round(uv[:, 0] * 65535).astype(int), np.round(uv[:, 1] * 65535).astype(int)], 1)[lt]; u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); l = lt[first]; return P[vi[l]], np.stack([uv[l, 0], 1 - uv[l, 1]], 1), inv.reshape(-1, 3), vi[l]
def normalen(p, tri, gruppe=None):
    n = np.zeros((len(p) if gruppe is None else gruppe.max() + 1, 3), np.float64); g = tri if gruppe is None else gruppe[tri]; fn = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    for i in range(3): np.add.at(n, g[:, i], fn)
    n = norm(n).astype(F32); return n if gruppe is None else n[gruppe]
def gewichte(K, p, knochen, tri=None, gruppe=None, glaetten=4, kweich=.028):
    _, _, _, W = K.eigen(p, knochen=knochen, kweich=kweich)
    if tri is not None and glaetten:
        g = gruppe if gruppe is not None else np.arange(len(p)); m = g.max() + 1; V = np.zeros((m, W.shape[1]), F32); V[g] = W; e = np.unique(np.sort(np.concatenate([g[tri[:, [0, 1]]], g[tri[:, [1, 2]]], g[tri[:, [2, 0]]]]), 1), axis=0); c = np.bincount(e.ravel(), minlength=m).astype(F32)[:, None]
        for _ in range(glaetten): S = np.zeros_like(V); np.add.at(S, e[:, 0], V[e[:, 1]]); np.add.at(S, e[:, 1], V[e[:, 0]]); V = V * .5 + S / np.maximum(c, 1) * .5
        W = V[g]
    ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); return ix.astype(np.uint8), w

# ---------- Bilder ----------
def rastern(uv, tri, groesse):
    """je Bildpunkt Dreieck und Gewichte der Ecken; -1 = leer"""
    n = groesse; T = np.full((n, n), -1, int); B = np.zeros((n, n, 3), F32); q = uv * n - .5
    for i, (a, b, c) in enumerate(tri):
        A, C, D = q[a], q[b], q[c]; x0, y0 = np.floor(np.minimum(np.minimum(A, C), D) - 1).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(A, C), D) + 1).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, n - 1), min(y1, n - 1)
        if x1 < x0 or y1 < y0: continue
        den = (C[1] - D[1]) * (A[0] - D[0]) + (D[0] - C[0]) * (A[1] - D[1])
        if abs(den) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); u = ((C[1] - D[1]) * (X - D[0]) + (D[0] - C[0]) * (Y - D[1])) / den; v = ((D[1] - A[1]) * (X - D[0]) + (A[0] - D[0]) * (Y - D[1])) / den; w = 1 - u - v; ein = (u > -.02) & (v > -.02) & (w > -.02); s = T[y0:y1 + 1, x0:x1 + 1]; m = ein & ((s < 0) | ((u >= 0) & (v >= 0) & (w >= 0))); s[m] = i; B[y0:y1 + 1, x0:x1 + 1][m] = np.stack([u, v, w], -1)[m]
    return T, B
def fuellen(bild, voll, schritte=24):
    """Farbe über den Rand der Inseln hinausziehen, damit in der Ferne keine Nähte entstehen"""
    b = bild.copy(); v = voll.copy()
    for _ in range(schritte):
        if v.all(): break
        s = np.zeros_like(b); c = np.zeros(v.shape, F32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): r = np.roll(v, (dy, dx), (0, 1)); s += np.where(r[..., None], np.roll(b, (dy, dx), (0, 1)), 0); c += r
        m = ~v & (c > 0); b[m] = s[m] / c[m][:, None]; v |= m
    b[~v] = bild[voll].mean(0); return b
def speichern(pfad, bild, qualitaet=88, halb=True):
    """bild: h x w x 3 oder 4, 0..1, erste Zeile oben. Schreibt WebP und die halbe Fassung"""
    def raus(p, a):
        h, w = a.shape[:2]; im = bpy.data.images.new('x', w, h, alpha=a.shape[2] == 4); px = np.ones((h, w, 4), F32); px[..., :a.shape[2]] = np.clip(a, 0, 1); im.pixels.foreach_set(px[::-1].ravel()); im.filepath_raw = p; im.file_format = 'WEBP'; im.save(quality=qualitaet); bpy.data.images.remove(im)
    raus(pfad, bild)
    if halb: h, w = bild.shape[:2]; raus(pfad.replace('.webp', '.h.webp'), bild[:h // 2 * 2, :w // 2 * 2].reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3)))
def stueckweise(f, p, *a, n=120000):
    r = [f(p[i:i + n], *[x[i:i + n] for x in a]) for i in range(0, len(p), n)]; return [np.concatenate(x) for x in zip(*r)] if isinstance(r[0], tuple) else np.concatenate(r)

def karte(K, P, N, uv, tri, groesse, relief=None, fest=None, band=0, lid=None, treu=None):
    """Lage und Oberfläche jedes Bildpunkts: dict mit voll, p, n (fein), l, d, arten, ao und Normalbild. relief(p, n, l, arten) -> feine Höhe in m. fest: ab diesem Dreieck liegen Augen und Wimpern, die nicht zur Haut gehören (Art 'auge'). band: so viele Dreiecke davon sind Lidrand, also Haut an fester Stelle. treu(p) -> kleinster Kosinus zwischen feiner und Netznormale: an schmalen Kanten springt der nächste Hautpunkt auf die andere Seite, ohne Grenze gibt das dunkle Risse im Bild"""
    T, B = rastern(uv, tri, groesse); voll = T >= 0; t = tri[T[voll]]; b = B[voll]; b = np.clip(b, 0, 1); b /= b.sum(1, keepdims=True); p = (P[t] * b[..., None]).sum(1); n = norm((N[t] * b[..., None]).sum(1)); sag('Karte', groesse, len(p), 'Punkte')
    q = p.copy(); l0 = stueckweise(lambda x: K.eigen(x)[0], q) if K.beule else np.zeros(len(q), F32)
    fm = T[voll] >= fest if fest is not None else np.zeros(len(p), bool)
    bm = fm & (T[voll] < fest + band) if band else np.zeros(len(p), bool); fb = fm.copy(); fm = fm & ~bm
    for _ in range(2): g = stueckweise(lambda x: K.gradient(x), q); g[fb] = 0; q = q - g * np.clip(stueckweise(lambda x, y: K.voll(x, y), q, l0), -.012, .012)[:, None]
    def eig(x): l, d, a, _ = K.eigen(x); return (l, d) + tuple(a.get(k, np.zeros(len(x), F32)) for k in namen)
    namen = sorted({t.art for t in K.teile}); r = stueckweise(eig, q); l, d, arten = r[0], r[1], dict(zip(namen, r[2:]))
    fein = stueckweise(lambda x, y: K.gradient(x, .0012, lambda z: K.voll(z, y)), q, l0)
    if relief is not None: # Höhe an drei versetzten Stellen gibt die Neigung der feinen Oberfläche
        tx = norm(np.cross(fein, np.where(np.abs(fein[:, 1:2]) < .9, vek(0, 1, 0), vek(1, 0, 0)))); ty = np.cross(fein, tx); e = .0012; h0 = relief(q, fein, l, arten); hx = relief(q + tx * e, fein, l, arten); hy = relief(q + ty * e, fein, l, arten); fein = norm(fein - tx * ((hx - h0) / e)[:, None] - ty * ((hy - h0) / e)[:, None])
    else: h0 = np.zeros(len(q), F32)
    if treu: co = (fein * n).sum(1); mind = treu(p); seit = norm(fein - n * co[:, None]); fein = np.where((co < mind)[:, None], n * mind[:, None] + seit * np.sqrt(np.maximum(1 - mind ** 2, 0))[:, None], fein).astype(F32); sag('Normalen begrenzt', int((co < mind).sum()))
    if fest is not None: fein[fb] = n[fb]; h0[fb] = 0; l[fm] = 0; arten = {k: np.where(fm, 0, v) for k, v in arten.items()}; arten['auge'] = np.where(fm, 1, arten.get('auge', 0)).astype(F32)
    ao = np.zeros(len(q), F32); sum_ = 0
    for i, h in enumerate((.012, .03, .07, .14, .26)): w = .62 ** i; dd = stueckweise(lambda x: K.feld(x, h + .06), q + fein * .3 * h + n * .7 * h); ao += w * np.clip((h - dd) / h, 0, 1); sum_ += w
    ao = 1 - np.clip(ao / sum_ * 1.15, 0, .92)
    if fest is not None: ao[fm] = 1
    # Tangenten wie im Browser: u-Richtung und v-Richtung des Bildes je Dreieck
    A, C, D = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]; ua, uc, ud = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]; e1, e2 = C - A, D - A; d1, d2 = uc - ua, ud - ua; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]; tu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det; tv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det
    ft = T[voll]; tu, tv = tu[ft], tv[ft]; tu = norm(tu - n * (tu * n).sum(1, keepdims=True)); tv = norm(tv - n * (tv * n).sum(1, keepdims=True)); nm = np.stack([(fein * tu).sum(1), -(fein * tv).sum(1), np.maximum((fein * n).sum(1), .05)], 1); nm = norm(nm) * .5 + .5
    sag('Karte fertig'); return dict(voll=voll, p=q, n=fein, ng=n, l=l, d=d, arten=arten, ao=ao, nm=nm, h=h0, groesse=groesse, lid=(lid[t] * b).sum(1) if lid is not None else None)
def bild(k, werte, rand=24, leer=None): b = np.zeros((k['groesse'], k['groesse'], werte.shape[1]), F32); b[k['voll']] = werte; return fuellen(b, k['voll'], rand)

# ---------- Haarkarten ----------
def straehnen(pfad, breite=512, hoehe=512, spalten=4, seed=5, wellig=.6, dichte=58, buendel=(.12, .57), lang0=.55, locke=1., fein=1.):
    """Bild mit einzelnen Haarsträhnen nebeneinander: Rot, Grün, Blau = Helligkeit, Alpha = Haar. Wurzel oben (v = 0), Spitze unten"""
    r = np.random.default_rng(seed); a = np.zeros((hoehe, breite), F32); h = np.zeros((hoehe, breite), F32); cw = breite / spalten; y = np.arange(hoehe); v = y / (hoehe - 1)
    je = lambda x, s: x[s % len(x)] if isinstance(x, list) else x   # Listen: ein Wert je Spalte
    for s in range(spalten):
        for i in range(je(dichte, s)):
            x0 = (s + .5 + (r.random() - .5) * .62) * cw; lang = lang0 + (.98 - lang0) * r.random(); bu_ = je(buendel, s); buend = bu_[0] + (bu_[1] - bu_[0]) * r.random(); w0 = cw * (.011 + .013 * r.random()) * je(fein, s); f = (1.5 + 2.5 * r.random()) * locke; ph = r.random() * 6.28; hell = .45 + .55 * r.random(); mitte = (s + .5) * cw; an_ = np.clip((v - .11 * r.random()) / .05, 0, 1)
            x = x0 + (mitte - x0) * buend * v ** 1.5 + np.sin(v * 6.28 * f + ph) * cw * .035 * wellig * v ** .6; w = w0 * np.clip(1 - (v / lang) ** 3, 0, 1) ** .7 * an_
            for dx in range(-10, 11):
                xi = np.round(x + dx).astype(int); ein = (xi >= int(s * cw) + 2) & (xi < int((s + 1) * cw) - 2) & (v < lang); d = np.abs(xi - x); al = np.clip(w - d + .5, 0, 1) * (an_ > 0); m = ein & (al > 0); yy, xx = y[m], xi[m]; sh = hell * (1 - .35 * (d[m] / np.maximum(w[m], .5)) ** 2) * (.72 + .28 * v[m]); neu = al[m] > a[yy, xx] * .7; h[yy[neu], xx[neu]] = sh[neu]; a[yy, xx] = np.maximum(a[yy, xx], al[m])
    b = np.repeat(np.where(a > 0, h, h[a > 0].mean())[..., None], 3, 2); speichern(pfad, np.concatenate([b, a[..., None]], 2), 90)
def locken(K, P, N, uv, W, tri, anzahl, dichte, breite=(.035, .06), lang=1.9, teile=3, seed=3, spalten=4, abstand=.6, steig=.55):
    """Strähnen auf der Haut verteilen. dichte(p, n, l) -> Wahrscheinlichkeit. lang: Vielfaches der Felllänge, Zahl oder lang(p, n, l). Ergebnis als Netz-Dict mit zweiter UV (Stelle in der Farbtextur)"""
    r = np.random.default_rng(seed); A = P[tri]; fl = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); cand = r.choice(len(tri), anzahl * 14, p=fl / fl.sum()); b = r.random((len(cand), 2)).astype(F32); b = np.where((b.sum(1) > 1)[:, None], 1 - b, b); b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); t = tri[cand]; p = (P[t] * b[..., None]).sum(1); n = norm((N[t] * b[..., None]).sum(1)); u = (uv[t] * b[..., None]).sum(1); l, d, _, _ = K.eigen(p); w = dichte(p, n, l); lang = lang(p, n, l) if callable(lang) else lang; keep = np.nonzero(r.random(len(p)) < w)[0][:anzahl]; ix, wt = W[0][t[:, 0]], W[1][t[:, 0]]
    V, NN, U0, U1, I, J, G, C = [], [], [], [], [], [], [], []
    for q in keep:
        nn = n[q]; ab = norm(d[q] - nn * float(d[q] @ nn) + 1e-6); s = norm(np.cross(nn, ab)); dreh = (r.random() - .5) * .9; s2 = s * math.cos(dreh) + ab * math.sin(dreh); br = breite[0] + (breite[1] - breite[0]) * r.random(); la = l[q] * (float(lang[q]) if hasattr(lang, '__len__') else lang) * (.75 + .5 * r.random()); base = len(V); sp = r.integers(spalten); flip = r.random() < .5; pos = p[q] + nn * l[q] * .14; richt = norm(ab * (1 - steig) + nn * steig)
        for i in range(teile + 1):
            v = i / teile
            for e in (-1, 1): V.append(pos + s2 * e * br * .5); NN.append(norm(nn * .8 + s2 * e * .25 + richt * .1)); U0.append(((sp + (.5 + .48 * e * (-1 if flip else 1))) / spalten, .01 + .98 * v)); U1.append(u[q]); J.append(ix[q]); G.append(wt[q])
            richt = norm(richt + ab * .35 + vek(0, -.42, 0) - nn * .22); pos = pos + richt * la / teile
        for i in range(teile): a = base + i * 2; I += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
    V = np.array(V, F32); sag('Locken', len(keep)); return dict(p=V, n=np.array(NN, F32), uv=np.array(U0, F32), uv2=np.array(U1, F32), tri=np.array(I, int), j=np.array(J, np.uint8), w=np.array(G, F32), c=np.tile(vek(0, .5, .5, .5), (len(V), 1)))

def haare(K, P, N, uv, W, tri, dichte, richt, lang, breite, anzahl, seed=7, fall=.35, teile=4, spalten=4, tief=.2, spalte=None, farbe=None, licht=None, auf=None):
    """einzelne gerichtete Haarkarten: Schopf, Ohrflaum. dichte(p, n, arten) -> Gewicht, richt(p, n, r) -> Richtung, lang(p, r) -> Länge in m"""
    r = np.random.default_rng(seed); A = P[tri]; fl = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); mitte = A.mean(1); l, d, ar, _ = K.eigen(mitte); g = np.maximum(dichte(mitte, norm(N[tri].mean(1)), ar), 0) * fl; sel = r.choice(len(tri), anzahl, p=g / g.sum()); b = r.random((anzahl, 2)).astype(F32); b = np.where((b.sum(1) > 1)[:, None], 1 - b, b); b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); t = tri[sel]; p = (P[t] * b[..., None]).sum(1); n = norm((N[t] * b[..., None]).sum(1)); u = (uv[t] * b[..., None]).sum(1); R = norm(richt(p, n, r)); L = lang(p, r)
    if farbe is not None: # Farbe von der nächsten Stelle nehmen, für die farbe(p, arten) wahr ist
        kand = np.nonzero(farbe(mitte, ar))[0]; kand = kand[np.random.default_rng(1).permutation(len(kand))[:4000]]; na = np.array([kand[np.argmin(((mitte[kand] - x) ** 2).sum(1))] for x in p]); u = uv[tri[na]].mean(1)
    ix, wt = W[0][t[:, 0]], W[1][t[:, 0]]
    V, NN, U0, U1, I, J, G = [], [], [], [], [], [], []
    for q in range(anzahl):
        a = R[q]; s = norm(np.cross(n[q], a) + 1e-6); dreh = (r.random() - .5) * 1.6; s = norm(s * math.cos(dreh) + np.cross(a, s) * math.sin(dreh)); br = breite * (.7 + .6 * r.random()); base = len(V); sp = r.integers(*(spalte or (0, spalten))); fx = -1 if r.random() < .5 else 1; pos = p[q] + n[q] * float(l[sel[q]]) * tief
        for i in range(teile + 1):
            for e in (-1, 1): V.append(pos + s * e * br * .5); NN.append(norm((n[q] * .7 if licht is None else vek(*licht)) + a * .3 + s * e * .2)); U0.append(((sp + .5 + .48 * e * fx) / spalten, .01 + .98 * i / teile)); U1.append(u[q]); J.append(ix[q]); G.append(wt[q])
            pos = pos + a * L[q] / teile; a = norm(a + vek(0, -fall, 0))
            if auf is not None: # nicht in die Haut hinein, sondern darauf legen
                d_ = float(K.feld(pos[None])[0])
                if d_ < auf: g_ = K.gradient(pos[None])[0]; pos = pos + g_ * (auf - d_); a = norm(a - g_ * min(0., float(a @ g_)))
        for i in range(teile): e = base + i * 2; I += [(e, e + 1, e + 2), (e + 1, e + 3, e + 2)]
    V = np.array(V, F32); return dict(p=V, n=np.array(NN, F32), uv=np.array(U0, F32), uv2=np.array(U1, F32), tri=np.array(I, int), j=np.array(J, np.uint8), w=np.array(G, F32), c=np.tile(vek(0, .5, .5, .5), (len(V), 1)))

# ---------- Zubehör ----------
def riemen(K, pfad, breite, farbe, knochen, dick=.004, band=1., zu=True, fein=4, abstand=.004, kante=.82, muster=None, flach=1., straff=0, gewebe=False, reihen=None):
    """Band, das auf der Oberfläche liegt. pfad: grobe Punkte, sie werden auf die Haut gezogen. abstand: Zahl oder Funktion der Felllänge.
    reihen=(Anzahl, farbe(Stelle, Reihe, Stellen) -> (Farbe, Farbe, '/' oder '\\')): gewebtes Muster aus Feldern mit scharfen, auch schrägen Farbgrenzen"""
    ab = (lambda x: np.asarray(abstand(K.eigen(x)[0]), F32)) if callable(abstand) else (lambda x: abstand)
    P = np.array(pfad, F32); n = len(P); m = n if zu else n - 1; t = np.linspace(0, m, m * fein, endpoint=not zu); g = lambda k: P[k % n] if zu else P[np.clip(k, 0, n - 1)]; i = np.floor(t).astype(int); f = (t - i)[:, None]; p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2); q = (.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)).astype(F32)
    for _ in range(6): gr = K.gradient(q); q = q - gr * np.clip(K.feld(q) - ab(q), -.03, .03)[:, None]
    for _ in range(straff): # wie ein gespanntes Band: kürzeste Linie, die nirgends in die Haut schneidet
        z_ = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
        if not zu: z_[0], z_[-1] = q[0], q[-1]
        q = q * .4 + z_ * .6; q = q + K.gradient(q) * np.maximum(ab(q) - K.feld(q), 0)[:, None]
    gr = K.gradient(q)
    for _ in range(4 if straff else 0): z_ = np.roll(gr, 1, 0) + np.roll(gr, -1, 0); gr = norm(gr * 2 + (z_ if zu else np.concatenate([gr[:1] * 2, z_[1:-1], gr[-1:] * 2])))
    tg = norm(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if zu else norm(np.gradient(q, axis=0)); s = norm(np.cross(tg, gr)); V, N, C, I = [], [], [], []; prof = [(-.5, 0, kante), (-.46, 1, kante), (0, 1.12, 1), (.46, 1, kante), (.5, 0, kante)]; L = len(q); kp = len(prof); weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); U = []
    for a in range((L if zu else L - 1) if reihen else 0):
        b = (a + 1) % L; wb = weg[a] + float(np.linalg.norm(q[b] - q[a]))
        for k in range(reihen[0]):
            c, c2, schr = reihen[1](a, k, L); E_ = [(z, w_, u) for z, w_ in ((a, weg[a]), (b, wb)) for u in (k / reihen[0] - .5, (k + 1) / reihen[0] - .5)]
            for ec, fb in (((0, 2, 1), c), ((1, 2, 3), c2)) if schr == '/' else (((0, 2, 3), c2), ((0, 3, 1), c)):
                I.append((len(V), len(V) + 1, len(V) + 2))
                for x in ec: z, w_, u = E_[x]; V.append(q[z] + s[z] * u * breite + gr[z] * dick * (1 if abs(u) < .49 else 0)); N.append(norm(gr[z] + s[z] * u * flach)); C.append((*fb, band)); U.append((w_ + .01, .05 + u * breite))
    for a in range(0 if reihen else L):
        for (u, h, c) in prof: V.append(q[a] + s[a] * u * breite + gr[a] * h * dick); N.append(norm(gr[a] * (1 if abs(u) < .49 else .3) + s[a] * u * flach)); x = muster(a / L, u) if muster else farbe; C.append((*[min(1, v * c) for v in x], band))
    for a in range(0 if reihen else L if zu else L - 1):
        b = (a + 1) % L
        for k in range(kp - 1): e, f1, g1, h1 = a * kp + k, a * kp + k + 1, b * kp + k, b * kp + k + 1; I += [(e, g1, f1), (f1, g1, h1)]
    V = np.array(V, F32); N = np.array(N, F32); I = np.array(I, int); fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); dreh = (fn * N[I[:, 0]]).sum(1) < 0; I[dreh] = I[dreh][:, ::-1]; ix, w = gewichte(K, V, knochen); return dict(p=V, n=N, uv=np.array(U, F32) if reihen else np.stack([np.repeat(weg, kp) + .01, np.tile([.05 + x[0] * breite for x in prof], L)], 1).astype(F32) if gewebe else np.zeros((len(V), 2), F32), tri=I, j=ix, w=w, c=np.array(C, F32))   # gewebe: UV in Metern, daraus zeichnet der Browser die Fäden
def zusammen(*n):
    off = 0; tri = []
    for x in n: tri.append(x['tri'] + off); off += len(x['p'])
    return {k: (np.concatenate(tri) if k == 'tri' else np.concatenate([x[k] for x in n])) for k in n[0]}

# ---------- GLB ----------
def glb(pfad, netze, knochen):
    """netze: {Name: dict(p, n, uv, tri, j, w, c, uv2?)}, knochen: Liste (Name, Eltern oder None, (x, y, z))"""
    buf = bytearray(); views, acc, meshes = [], [], []; nr = {k[0]: i for i, k in enumerate(knochen)}
    def dazu(a, typ, comp, normd=False, ziel=34962, mm=False):
        while len(buf) % 4: buf.append(0)
        b = a.tobytes(); v = dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=ziel) if ziel else dict(buffer=0, byteOffset=len(buf), byteLength=len(b)); buf.extend(b); views.append(v); d = dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=typ)
        if normd: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        acc.append(d); return len(acc) - 1
    nodes = [dict(name=n, translation=[float(x) for x in (np.array(p) - (np.array(knochen[nr[e]][2]) if e else 0))]) for n, e, p in knochen]
    for i, (n, e, p) in enumerate(knochen):
        if e: nodes[nr[e]].setdefault('children', []).append(i)
    ibm = np.tile(np.eye(4, dtype=F32), (len(knochen), 1, 1))
    for i, k in enumerate(knochen): ibm[i, 3, :3] = -np.array(k[2], F32)
    skin = dict(joints=list(range(len(knochen))), inverseBindMatrices=dazu(ibm.reshape(-1, 16), 'MAT4', 5126, ziel=None)); wurzeln = [i for i, k in enumerate(knochen) if not k[1]]
    for name, m in netze.items():
        q = np.round(m['w'] * 255).astype(int); q[:, 0] += 255 - q.sum(1); n4 = np.zeros((len(m['n']), 4), np.int8); n4[:, :3] = np.round(np.clip(m['n'], -1, 1) * 127)
        at = dict(POSITION=dazu(m['p'].astype(F32), 'VEC3', 5126, mm=True)); while_ = n4.tobytes(); views_n = len(buf)
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(while_), byteStride=4, target=34962)); buf.extend(while_); acc.append(dict(bufferView=len(views) - 1, componentType=5120, normalized=True, count=len(n4), type='VEC3')); at['NORMAL'] = len(acc) - 1
        at['TEXCOORD_0'] = dazu(np.round(np.clip(m['uv'], 0, 1) * 65535).astype(np.uint16), 'VEC2', 5123, True)
        if 'uv2' in m: at['TEXCOORD_1'] = dazu(np.round(np.clip(m['uv2'], 0, 1) * 65535).astype(np.uint16), 'VEC2', 5123, True)
        at['JOINTS_0'] = dazu(m['j'].astype(np.uint8), 'VEC4', 5121); at['WEIGHTS_0'] = dazu(q.astype(np.uint8), 'VEC4', 5121, True); at['COLOR_0'] = dazu(np.round(np.clip(m['c'], 0, 1) * 255).astype(np.uint8), 'VEC4', 5121, True)
        gross = len(m['p']) > 65535; ind = dazu(m['tri'].astype(np.uint32 if gross else np.uint16).reshape(-1, 1), 'SCALAR', 5125 if gross else 5123, ziel=34963); meshes.append(dict(name=name, primitives=[dict(attributes=at, indices=ind)])); nodes.append(dict(name=name, mesh=len(meshes) - 1, skin=0)); wurzeln.append(len(nodes) - 1)
    while len(buf) % 4: buf.append(0)
    j = dict(asset=dict(version='2.0', generator='tiere_lib'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=wurzeln)], nodes=nodes, meshes=meshes, skins=[skin], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    with open(pfad, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(s) + 8 + len(buf))); f.write(struct.pack('<II', len(s), 0x4E4F534A)); f.write(s); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    sag('GLB', pfad, round(os.path.getsize(pfad) / 1024), 'KB', {n: len(m['tri']) for n, m in netze.items()})

# ---------- Augen ----------
def freies_feld(uv, tri, mind=.03, n=512):
    """größtes leeres Quadrat in der Bildaufteilung: (u, v, Kante)"""
    T, _ = rastern(uv, tri, n); v = T >= 0
    for _ in range(3): v = v | np.roll(v, 1, 0) | np.roll(v, -1, 0) | np.roll(v, 1, 1) | np.roll(v, -1, 1)
    v[:3] = v[-3:] = True; v[:, :3] = v[:, -3:] = True; D = np.zeros(n + 1, int); best = (0, 0, 0)
    for y in range(n):
        alt = 0; neu = np.zeros(n + 1, int)
        for x in range(n):
            if not v[y, x]:
                neu[x + 1] = min(D[x + 1], neu[x], D[x]) + 1
                if neu[x + 1] > best[0]: best = (neu[x + 1], x, y)
        D = neu
    k, x, y = best; sag('freies Feld', k / n); return (x - k + 1) / n, (y - k + 1) / n, k / n
def lidschnitt(M, a, insfeld, runden=1, naht=4.):
    """Haut am Auge feiner teilen, entlang der Lidkante aufschneiden und als Lidrand nahtlos unter den Augapfel führen. Ändert M (Haut), gibt (Lage, Normale, UV, Dreiecke, Lidkante(t), Anteil 1 = Haut .. 0 = innen) des Randes zurück. Der Rand liegt im Bild im Loch der Haut, insfeld: UV -> Augenfeld"""
    c = np.array(a['p'], F32); r = a['r']; b = norm(np.array(a['blick'], F32)); q = norm(np.cross(vek(0, 1, 0), b)); h = np.cross(b, q); sp = 1 if c[0] > 0 else -1; K = a['haut']; hb, ob, un, kp = [math.radians(x) for x in a['spalt']]; ck, sk = math.cos(kp), math.sin(kp); det = ck * ck + .6 * sk * sk; zu = math.radians(naht); X = 1.18
    grad = lambda x, e_=.003: norm(sum(np.array(k, F32) * K(x + np.array(k, F32) * e_)[:, None] for k in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1))))
    def winkel(p):
        v = p - c; n = np.maximum(np.linalg.norm(v, axis=1), 1e-6); d = v / n[:, None]; be = np.arcsin(np.clip(d @ h, -1, 1)); al = np.arctan2(d @ q * sp, d @ b); return (al * ck + be * sk * .6) / det, (be * ck - al * sk) / det, n, d @ b
    def g(p): al, be, n, vorn = winkel(p); return np.where((vorn > .05) & (n < 2.2 * r), (al / (hb + zu)) ** 2 + (np.abs(be) / (np.where(be > 0, ob, un) + zu)) ** (2 / X) - 1, 9.)
    def richt(t, z): # Richtung auf dem Lidrand, z: Winkel nach außen
        co, si = np.cos(t), np.sin(t); al = (hb + z) * co; be = (np.where(si > 0, ob, un) + z) * np.abs(si) ** X * np.sign(si); al, be = al * ck - be * sk * .6, be * ck + al * sk; return norm(b * (np.cos(al) * np.cos(be))[:, None] + q * sp * (np.sin(al) * np.cos(be))[:, None] + h * np.sin(be)[:, None])
    name = ('p', 'n', 'uv', 'w', 'c'); F = {k: M[k].astype(F32) for k in name}; J = M['j']; tri = M['tri']; W = None
    def dazu(i, j, f): # neue Ecken auf den Kanten i-j
        nonlocal J
        o = len(F['p']); mi = lambda x: x[i] * (1 - f[:, None]) + x[j] * f[:, None]; 
        for k in name: F[k] = np.concatenate([F[k], mi(F[k]) if k != 'w' else np.where((f < .5)[:, None], F[k][i], F[k][j])])
        J = np.concatenate([J, np.where((f < .5)[:, None], J[i], J[j])]); return np.arange(o, o + len(i))
    for _ in range(runden): # rot-grüne Teilung in der Umgebung
        P = F['p']; nah = np.linalg.norm(P - c, axis=1) < 1.62 * r; ke = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1); u, inv = np.unique(ke, axis=0, return_inverse=True); inv = inv.reshape(3, -1).T; an = nah[u].all(1); neu = -np.ones(len(u), int); n_ = dazu(u[an, 0], u[an, 1], np.full(an.sum(), .5, F32)); neu[an] = n_
        x = F['p'][n_]
        for _k in range(3): x = x - grad(x) * np.clip(K(x), -.003, .003)[:, None]
        F['p'][n_] = x; F['n'][n_] = grad(x); out = []
        for t, (k0, k1, k2) in zip(tri.tolist(), neu[inv].tolist()):
            m = (k0 >= 0) + (k1 >= 0) + (k2 >= 0); A, B, C = t
            if m == 0: out.append(t)
            elif m == 3: out += [[A, k0, k2], [k0, B, k1], [k2, k1, C], [k0, k1, k2]]
            else:
                for _z in range(3): # so drehen, dass bei einer Teilung k0, bei zweien k0 und k1 besetzt sind
                    if (m == 1 and k0 >= 0) or (m == 2 and k2 < 0): break
                    A, B, C, k0, k1, k2 = B, C, A, k1, k2, k0
                out += [[A, k0, C], [k0, B, C]] if m == 1 else [[k0, B, k1], [A, k0, k1], [A, k1, C]]
        tri = np.array(out, int)
    P = F['p']; v = P - c; n = np.linalg.norm(v, axis=1); gv = g(P); m = (n < 1.05 * r) & (gv > -.5) & (v @ b > -.3 * r); P[m] = c + v[m] / n[m][:, None] * 1.05 * r; gv = g(P); gv = np.where(np.abs(gv) < .02, .02, gv)
    s_ = (gv[tri] < 0).sum(1); mix = tri[(s_ > 0) & (s_ < 3)]; bleibt = tri[s_ == 0]; ke = np.concatenate([mix[:, [0, 1]], mix[:, [1, 2]], mix[:, [2, 0]]]); ke = np.unique(np.sort(ke[(gv[ke[:, 0]] < 0) != (gv[ke[:, 1]] < 0)], 1), axis=0); i = np.where(gv[ke[:, 0]] > 0, ke[:, 0], ke[:, 1]); j = np.where(gv[ke[:, 0]] > 0, ke[:, 1], ke[:, 0]); lo, hi = np.zeros(len(i), F32), np.ones(len(i), F32)
    for _ in range(14): f = (lo + hi) / 2; w = g(P[i] * (1 - f[:, None]) + P[j] * f[:, None]) > 0; lo = np.where(w, f, lo); hi = np.where(w, hi, f)
    nr = dazu(i, j, (lo + hi) / 2); F['n'][nr] = grad(F['p'][nr]); x = F['p'][nr]; vx = x - c; nx = np.linalg.norm(vx, axis=1); F['p'][nr] = c + vx / nx[:, None] * np.maximum(nx, 1.045 * r)[:, None]; ort = {(int(a_), int(b_)): int(k) for a_, b_, k in zip(i, j, nr)}; neu = []; rand = []
    for t in mix.tolist():
        aus = [gv[x] > 0 for x in t]
        while not (aus[0] and not aus[2]): t = t[1:] + t[:1]; aus = aus[1:] + aus[:1]   # t[0] außen, t[2] innen
        A, B, C = t
        if aus[1]: x, y = ort[(B, C)], ort[(A, C)]; neu += [[A, B, x], [A, x, y]]; rand.append((x, y))
        else: x, y = ort[(A, B)], ort[(A, C)]; neu += [[A, x, y]]; rand.append((x, y))
    tri = np.concatenate([bleibt, np.array(neu, int)]); used = np.unique(tri); um = -np.ones(len(F['p']), int); um[used] = np.arange(len(used)); Pr = F['p'].copy(); Nr = F['n'].copy(); Ur = F['uv'].copy(); loch = Ur[nr].mean(0); sag('Lidloch im Bild', np.round(np.ptp(Ur[nr], axis=0) * 1024, 1), 'Punkte bei 1024')
    if np.ptp(Ur[nr], axis=0).max() > .12: raise SystemExit('Eine Naht läuft durch das Auge, nichts gespeichert')
    for k in name: M[k] = F[k][used]
    M['j'] = J[used]; M['tri'] = um[tri]; M['c'][:, 0] = np.where(np.linalg.norm(M['p'] - c, axis=1) < 1.5 * r, np.minimum(M['c'][:, 0], .012), M['c'][:, 0]); M['c'][um[nr], 0] = 0   # an der Schnittkante wie der Rand selbst, sonst klafft dort ein Spalt
    # Rand: fünf Reihen von der Haut über die Lidkante unter den Augapfel
    reihen = ((None, None, 1., 0.), (naht * .52, .985, .80, .13), (naht * .10, .60, .42, .30), (-2.2, .14, .12, .46), (-8., -.5, .0, .60)); V, NN, U, I, AN = [], [], [], [], []
    def spalte(k): # eine Stelle am Rand -> fünf Punkte
        p0 = Pr[k]; al, be, n, _ = winkel(p0[None]); si = np.sign(be) * np.minimum(1, (np.abs(be) / (np.where(be > 0, ob, un) + zu)) ** (1 / X)); t = np.arctan2(si, al / (hb + zu)); au = norm(q * sp * math.cos(t[0]) + h * math.sin(t[0])); o = len(V)
        for z, an, s, tief in reihen:
            if z is None: V.append(p0); NN.append(Nr[k])
            else: d = richt(t, np.array([math.radians(z)]))[0]; R = r * 1.002 + (n[0] - r * 1.002) * an; V.append(c + d * R); NN.append(norm(Nr[k] * max(0, an) * 1.1 + d * .45 - au * (.15 if an > .9 else .55 if an > .3 else .8)))
            U.append(insfeld(Ur[k] * (1 - tief) + loch * tief)); AN.append(s)
        return o, t[0] % (2 * math.pi)
    fertig = {}; kant = []
    for x, y in rand:
        ks = []
        for k in (x, y):
            key = tuple(np.round(Pr[k], 6).tolist()) + tuple(np.round(Ur[k], 5).tolist())
            if key not in fertig: fertig[key] = spalte(k); kant.append((fertig[key][1], len(V) - 5))
            ks.append(fertig[key][0])
        for z in range(len(reihen) - 1): e_, f_ = ks[0] + z, ks[1] + z; I += [(e_, e_ + 1, f_), (f_, e_ + 1, f_ + 1)]
    kant = sorted(kant); wt = np.array([k[0] for k in kant]); wp = np.array([V[k[1] + 2] for k in kant], F32); kante = lambda t: np.array([np.interp(t % (2 * math.pi), wt, wp[:, i_], period=2 * math.pi) for i_ in range(3)], F32); fn = norm(np.cross(np.array(V, F32)[np.array(I)[:, 1]] - np.array(V, F32)[np.array(I)[:, 0]], np.array(V, F32)[np.array(I)[:, 2]] - np.array(V, F32)[np.array(I)[:, 0]])); s_ = (fn * norm(np.array(NN, F32)[np.array(I)].sum(1))).sum(1)
    if s_.mean() < 0: I = [x[::-1] for x in I]
    return V, NN, U, I, kante, AN

def fest_(M, g, b):
    """Ecken mit Anteil g (0..1) ganz an einen Knochen hängen, damit Haut und Lid sich beim Kauen nicht trennen"""
    ix = np.nonzero(g > 0)[0]; j, w = M['j'].copy(), M['w'].copy()
    for i in ix:
        hat = np.nonzero((j[i] == b) & (w[i] > 0))[0]; k = int(hat[0]) if len(hat) else int(np.argmin(w[i])); w[i] *= 1 - g[i]
        if not len(hat): j[i, k] = b; w[i, k] = 0
        w[i, k] += g[i]; w[i] /= w[i].sum()
    M['j'], M['w'] = j, w
def augen(N, orte, namen, breit=(6, 16), wimpern=19, hoechstens=.085):
    """Augäpfel und Wimpern an alle Stufen anfügen. orte: Liste von dict(p, r, blick, knochen, lid=(oben, unten) in Grad), beide Augen teilen sich ein Bildfeld.
    Ab N[stufe]['fest'] liegen diese Dreiecke. Rückgabe: Feld (u, v, Kante) im Bild"""
    u0, v0, k = freies_feld(N['nah']['uv'], N['nah']['tri'])
    if k < hoechstens: # zu eng: das Übrige etwas zusammenschieben, damit oben ein Streifen für die Augen frei wird
        for M in N.values(): M['uv'] = np.stack([M['uv'][:, 0], hoechstens + .004 + M['uv'][:, 1] * (1 - hoechstens - .004)], 1).astype(F32)
        u0 = v0 = .002; k = hoechstens - .002
    k = min(k, hoechstens); m = k * .04
    for stufe, (ri, sg) in dict(nah=breit, mittel=(3, 9), fern=(1, 6)).items():
        if stufe not in N: continue
        M = N[stufe]; V, NN, U, I = [], [], [], []; J = []; LIDK = {}; LS = []; um = lambda x: ((x[0] - u0 - m) / (k - 2 * m), (x[1] - v0 - m) / (k - 2 * m))
        for a in orte: # zuerst die Lidränder: die Haut wird dabei aufgeschnitten
            if a.get('haut') and a.get('spalt') and stufe != 'fern': v_, n_, u_, i_, LIDK[id(a)], s_ = lidschnitt(M, a, um); LS += s_; w_ = np.linalg.norm(M['p'] - np.array(a['p'], F32), axis=1) / a['r']; fest_(M, np.clip((2.3 - w_) / .7, 0, 1), namen.index(a['knochen'])); o = len(V); V += v_; NN += n_; U += u_; I += [tuple(o + z for z in x) for x in i_]; J += [namen.index(a['knochen'])] * len(v_)
        M['fest'] = len(M['tri']); M['band'] = len(I)
        for a in orte:
            c = np.array(a['p'], F32); b = norm(np.array(a['blick'], F32)); q = norm(np.cross(vek(0, 1, 0), b)); h = np.cross(b, q); sp = 1 if c[0] > 0 else -1; base = len(V); W = math.radians(78)
            V.append(c + b * a['r']); NN.append(b); U.append((.5, .5))
            for i in range(1, ri + 1):
                w = W * i / ri
                for j in range(sg): t = 2 * math.pi * j / sg; d = b * math.cos(w) + (q * math.cos(t) + h * math.sin(t)) * math.sin(w); V.append(c + d * a['r']); NN.append(d); U.append((.5 + sp * math.cos(t) * .5 * i / ri, .5 - math.sin(t) * .5 * i / ri))
            for j in range(sg): I.append((base, base + 1 + j, base + 1 + (j + 1) % sg))
            for i in range(ri - 1):
                for j in range(sg): e, f = base + 1 + i * sg + j, base + 1 + i * sg + (j + 1) % sg; I += [(e, e + sg, f), (f, e + sg, f + sg)]
            sw = a.get('spalt')   # (halbe Breite, oben, unten, Kippung) in Grad: der Lidrand liegt als eigenes sauberes Band auf dem Augapfel, unabhängig vom Hautnetz
            if sw:
                hb, ob_, un_, kp_ = [math.radians(x) for x in sw]; ck, sk = math.cos(kp_), math.sin(kp_)
                def lid(t, zu): # t = 0 hinterer Winkel, 180 Grad vorderer; zu: Winkel nach außen
                    co, si = math.cos(t), math.sin(t); al = hb * co + zu * co; be = (ob_ if si > 0 else un_) * abs(si) ** 1.18 * (1 if si > 0 else -1) + zu * si; al, be = al * ck - be * sk * .6, be * ck + al * sk; return norm(b * math.cos(al) * math.cos(be) + q * sp * math.sin(al) * math.cos(be) + h * math.sin(be))
                # Hautpunkte in der Öffnung unter den Augapfel ziehen, dort auch kein Fell
                if stufe == 'fern' or not a.get('haut'):
                    vp = M['p'] - c; ab_ = np.linalg.norm(vp, axis=1); m_ = np.nonzero((ab_ < a['r'] * 1.95) & (vp @ b > 0))[0]; dv = vp[m_] / np.maximum(ab_[m_], 1e-6)[:, None]; be_ = np.arcsin(np.clip(dv @ h, -1, 1)); al_ = np.arctan2(dv @ q * sp, dv @ b); det = ck * ck + .6 * sk * sk; al0 = (al_ * ck + be_ * sk * .6) / det; be0 = (be_ * ck - al_ * sk) / det; g_ = math.radians(6 if stufe == 'nah' else 3); innen_ = (np.abs(al0) / (hb + g_)) ** 2 + (np.abs(be0) / (np.where(be0 > 0, ob_, un_) + g_)) ** (2 / 1.18) < 1; m_ = m_[innen_]; M['p'][m_] = c + dv[innen_] * a['r'] * .78; M['c'][m_, 0] = 0
                if stufe == 'nah':
                    wild = a.get('wimpern'); zw = np.random.default_rng(5).random((50, 3)) # (Länge, Unruhe)
                    for i in range(50): # nur oben, nach hinten länger; unten sind sie aus einem Meter nicht zu sehen
                        oben = True; zz = ((i * 7919) % 101) / 100; f_ = i / 49; t = math.radians(8 + 150 * f_ + (zz - .5) * 3) if oben else math.radians(-28 - 108 * f_); d = lid(t, math.radians(1)); fund = LIDK[id(a)](t) + d * .0002; la = (a['r'] * (.74 - .34 * f_) if oben else a['r'] * .22) * (.72 + .4 * zz)
                        if wild: f_ = (i / 49) ** 1.12; zz = float(zw[i, 0]); t = math.radians(13 + 138 * f_ + (zz - .5) * 9 * wild[1]); d = lid(t, math.radians(1)); fund = LIDK[id(a)](t) + d * .0002; la = a['r'] * (.74 - .42 * f_) * wild[0] * (1 - .62 * wild[1] * float(zw[i, 1]) ** 1.6)
                        au_ = norm(q * sp * math.cos(t) + h * math.sin(t)); aus = norm(d * 1.0 + au_ * (.30 if oben else .5) + b * .10 - h * (.22 if oben else .1) + q * sp * (.22 + (zz - .5) * .30)); s = norm(np.cross(aus, au_)); p0 = fund; p1 = p0 + aus * la * .5; p2 = p1 + norm(aus + h * (.42 if oben else -.3)) * la * .5; o = len(V)
                        for x, wd in ((p0, .00030 if wild else .00042), (p1, .00026 if wild else .00034), (p2, 0)):
                            for e in ((-1, 1) if wd else (0,)): V.append(x + s * e * wd); NN.append(norm(h * .6 + d)); U.append((.985, .5))
                        for t3 in ((0, 1, 2), (1, 3, 2), (2, 3, 4)): I += [tuple(o + z for z in t3), tuple(o + z for z in t3[::-1])]
            elif stufe == 'nah' and wimpern:
                ob = math.radians(a['lid'][0])
                for i in range(wimpern):
                    t = (i / (wimpern - 1) - .5) * 2; seit = t * math.radians(58); hoch = ob * (1 - .45 * t * t) + .05; d = norm(b * math.cos(seit) * math.cos(hoch) + q * math.sin(seit) + h * math.sin(hoch) * math.cos(seit)); la = a['r'] * (1.25 - .35 * abs(t)) * (.88 + .24 * ((i * 7) % 5) / 4); aus = norm(d * 1.0 + b * .35 - h * .30); s = norm(np.cross(aus, h)); p0 = c + d * a['r'] * 1.02; p1 = p0 + aus * la * .55; p2 = p1 + norm(aus * .95 + h * .22) * la * .5; o = len(V)
                    for x, wd in ((p0, .0009), (p1, .0007), (p2, 0)):
                        for e in ((-1, 1) if wd else (0,)): V.append(x + s * e * wd); NN.append(norm(h * .6 + d)); U.append((.985, .5))
                    for t3 in ((0, 1, 2), (1, 3, 2), (2, 3, 4)): I += [tuple(o + z for z in t3), tuple(o + z for z in t3[::-1])]
            J += [namen.index(a['knochen'])] * (len(V) - base)
        V = np.array(V, F32); U = np.array(U, F32); j = np.zeros((len(V), 4), np.uint8); j[:, 0] = J; w = np.zeros((len(V), 4), F32); w[:, 0] = 1; off = len(M['p']); cf = np.tile(vek(0, .5, .5, .5), (len(V), 1))
        for key, val in dict(p=V, n=np.array(NN, F32), uv=np.stack([u0 + m + U[:, 0] * (k - 2 * m), v0 + m + U[:, 1] * (k - 2 * m)], 1).astype(F32), j=j, w=w, c=cf).items(): M[key] = np.concatenate([M[key], val])
        M['lid'] = np.concatenate([np.ones(off, F32), np.array(LS + [1.] * (len(V) - len(LS)), F32)]); M['tri'] = np.concatenate([M['tri'], np.array(I, int) + off])
    return u0 + m, v0 + m, k - 2 * m
def augenbild(k, f, feld, iris=('#1c1009', '#4a2c16'), lid='#120d0b', weit=.60, quer=1.9, wimper=None, rand='#2b1f1a'):
    """Augapfel in das Farbfeld malen: dunkle Iris, querliegende Pupille, feuchter Rand und ein Schein vom Himmel"""
    h = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32); g = k['groesse']; yy, xx = np.nonzero(k['voll']); u = ((xx + .5) / g - feld[0]) / feld[2] * 2 - 1; v = 1 - ((yy + .5) / g - feld[1]) / feld[2] * 2; m = (np.abs(u) <= 1.04) & (np.abs(v) <= 1.04); u, v = u[m], v[m]; w = np.hypot(u, v); t = np.arctan2(v, u)
    str_ = .5 + .5 * np.sin(t * 37 + np.sin(t * 11) * 2); c = h(iris[0]) + (h(iris[1]) - h(iris[0])) * (glatt(.18, weit * .8, w) * (.65 + .35 * str_))[:, None]; mi = lambda c, a, b: c * (1 - a[:, None]) + b * a[:, None]
    c = mi(c, glatt(weit * .86, weit, w), h('#0a0605')); c = mi(c, glatt(.30, .24, np.hypot(u / quer * 1.25, v * 1.25)), h('#030202')); c = mi(c, glatt(weit * 1.02, weit * 1.25, w), h(lid)); c = mi(c, glatt(.20, .60, v) * glatt(.62, .40, w) * .22, h('#9fb4cc')); c = mi(c, glatt(.10, .05, np.hypot((u - .13) * 1.0, v - .24)) * .85, h('#f4f7fb') * .75); c = mi(c, (u > .94).astype(F32), h(wimper or lid)); ek = (u < -.72) & (v > .72); aussen = f[m] if rand is None else np.tile(h(rand) if isinstance(rand, str) else rand, (len(u), 1)); t_ = glatt(.034, .068, (u + 1) / 2)[:, None]; c = mi(c, ek.astype(F32), h('#070404') * (1 - t_) + aussen * t_); out = f.copy(); out[m] = c; return out

# ---------- Ablauf ----------
def ausschnitt(o, name, wahl):
    """Kopie des Netzes, in der nur die Flächen bleiben, für die wahl(Mitte n x 3) wahr ist"""
    import bmesh; q = o.copy(); q.data = o.data.copy(); q.name = name; bpy.context.collection.objects.link(q); mitte = np.array([p.center for p in q.data.polygons], F32); weg = ~wahl(mitte); b = bmesh.new(); b.from_mesh(q.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(weg)[0]], context='FACES'); b.to_mesh(q.data); b.free(); return q
SPROBE = np.array([(a / 6, b / 6, (6 - a - b) / 6) for a in range(7) for b in range(7 - a)], F32)   # Prüfpunkte im Dreieck
class Bildlage:
    """UV der feinen Haut für grobe Netze darüber: je Dreieck das passende Teilstück im Bild suchen und dessen UV glatt fortführen. So reißt das Haarmuster an den Nähten nicht auf"""
    def __init__(s, A):
        from mathutils.kdtree import KDTree
        P, uv, tri = A['p'], A['uv'], A['tri']; n = len(P); st = np.arange(n)
        while True:
            neu = st.copy(); np.minimum.at(neu, tri.ravel(), np.repeat(st[tri].min(1), 3))
            if (neu == st).all(): break
            st = neu
        e1, e2 = P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]; nn = np.cross(e1, e2); fl = np.linalg.norm(nn, axis=1); gut = fl > 1e-8; d1, d2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]; M = np.stack([e1, e2, nn / np.maximum(fl, 1e-12)[:, None]], 2)[gut].astype(np.float64); G = np.stack([d1, d2, np.zeros_like(d1)], 2)[gut] @ np.linalg.inv(M); W = np.zeros((n, 7)); t = tri[gut]
        for i in range(3): np.add.at(W, t[:, i], np.concatenate([G.reshape(-1, 6) * fl[gut][:, None], fl[gut][:, None]], 1))
        e = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0)
        for _ in range(6): S = W.copy(); np.add.at(S, e[:, 0], W[e[:, 1]]); np.add.at(S, e[:, 1], W[e[:, 0]]); W = S / S.max()
        s.G = (W[:, :6] / np.maximum(W[:, 6:], 1e-12)).reshape(-1, 2, 3); s.P, s.uv, s.N, s.st = P, uv, A['n'], st; s.alle = KDTree(n); [s.alle.insert(x, i) for i, x in enumerate(P.tolist())]; s.alle.balance(); s.je = {}
        for c in np.unique(st): ix = np.nonzero(st == c)[0]; b = KDTree(len(ix)); [b.insert(P[i].tolist(), int(i)) for i in ix]; b.balance(); s.je[int(c)] = b
        T, _ = rastern(uv, tri, 512); k_ = np.where(T >= 0, st[tri[:, 0]][np.maximum(T, 0)], -1)   # je Bildpunkt das Teilstück, um vier Punkte erweitert: so weit reicht der freie Streifen
        for _ in range(4):
            for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): k_ = np.where(k_ < 0, np.roll(k_, d, ax), k_)
        s.karte = k_
    def drin(s, U, c): x = np.clip((SPROBE @ U * 512).astype(int), 0, 511); return bool((s.karte[x[:, 1], x[:, 0]] == c).all())   # liegt das ganze Dreieck im eigenen Teilstück?
    def auf(s, P, tri, gr, weit=.03, rand=.010):
        """neue Ecken (Ursprungsecke), UV und Dreiecke"""
        ecke = {}; alt = []; uv = []; neu = []; heil = 0; fn = norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]))
        for t, m, f in zip(tri.tolist(), P[tri].mean(1), fn):
            wo = [P[i].tolist() for i in t]; kand = {int(s.st[x[1]]) for y in [m.tolist()] + wo for x in s.alle.find_n(y, 6) if float(s.N[x[1]] @ f) > .1} or {int(s.st[s.alle.find(m.tolist())[1]])}   # das Teilstück, in dem alle drei Ecken am besten liegen, gemessen in Bildpunkten
            def fehl(c): v = [s.je[c].find(y) for y in wo]; return sum(x[2] ** 2 * float((s.G[x[1]] ** 2).sum()) for x in v) + s.je[c].find(m.tolist())[2] ** 2 * 1e-3
            c = min(kand, key=fehl); q = []
            for i in t:
                key = (int(gr[i]), c)
                if key not in ecke: v = s.je[c].find(P[i].tolist())[1]; d = P[i] - s.P[v]; l = float(np.linalg.norm(d)); d = d * min(1, weit / max(l, 1e-9)); ecke[key] = len(alt); alt.append(i); du = s.G[v] @ d; uv.append(s.uv[v] + du * min(1, rand / max(float(np.hypot(*du)), 1e-9)))   # nicht weiter als der freie Streifen um das Teilstück
                q.append(ecke[key])
            if not s.drin(np.array([uv[x] for x in q]), c): # ragt über den Rand des Teilstücks: das Muster von einer Stelle aus gleichmäßig fortführen, notfalls enger
                best = (-1, None); X = np.array(wo); heil += 1
                for y in [m.tolist()] + wo:
                    v = s.je[c].find(y)[1]; G = s.G[v]; d = np.array(y) - s.P[v]; mitte_ = s.uv[v] + G @ (d * min(1, .01 / max(float(np.linalg.norm(d)), 1e-9)))
                    for f_ in (1, .8, .6, .45, .3, .2, .1, .03):
                        U = mitte_ + ((X - m) @ G.T) * f_
                        if s.drin(U, c):
                            if f_ > best[0]: best = (f_, U)
                            break
                if best[1] is not None: q = [len(alt) + e for e in range(3)]; alt += t; uv += list(best[1])
            neu.append(q)
        sag('Teilstücke: am Rand neu angelegt', heil, 'von', len(neu))
        return np.array(alt, int), np.clip(np.array(uv, F32), 0, 1), np.array(neu, int)

def stufen(K, knochen, laenge, ziele=(11000, 3600, 1300), h=.004, kopf=None, faktor=1.2, uvkopf=1.7, kweich=.028, fell=None, kahl=None, ohne=(), stueck=None, uvfein=None, grob=None, grobteile=None, gerade=False):
    """feines Netz, drei Stufen mit gemeinsamer UV. kopf(p) -> 0..1, wo Einzelheiten wichtig sind. Ergebnis: {nah, mittel, fern} fertig für glb().
    fell: (Dreiecke für lange Wolle, Dreiecke für kurzes Fell) der sparsamen Netze für die Fellschichten, kahl(p) -> 0..1, wo kein Fell liegen soll (Augen, Maul), dazwischen läuft die Länge aus. fell darf ein drittes Netz haben: (Wolle, kurz, Ohren, Höhe ab der die Ohren beginnen).
    Statt der Zahl für kurzes Fell geht eine Liste (Dreiecke, wahl(p), gewicht(p) oder None, erlaubter Abstand von der Haut in m): Beine bekommen so ein eigenes Budget und bleiben rundum bedeckt.
    Fünfter Eintrag: Liste (Dreiecke, wahl(p)), dann wird die Wolle in Teilen vereinfacht, damit kein Körperteil zu wenige Dreiecke bekommt. grob(p): eigene Gewichte für mittel und fern (Vorgabe kopf), damit dünne Teile wie ein Schwanz nicht verschwinden. grobteile: Liste ((Dreiecke mittel, fern), wahl(p), gewicht(p) oder None): mittel und fern werden dann in Teilen vereinfacht und bekommen ihre Bildlage neu, sodass kein Dreieck auf eine fremde Stelle zeigt. gerade: Naht genau in der Körpermitte, Knicke im feinen Netz werden ausgeglichen; als Funktion wahl(p) nur an diesen Stellen"""
    # ohne: Arten von Furchen (Mund, Nüstern), die nur gemalt werden und nicht ins Netz kommen, sonst reißen sie zackige Dreiecke auf
    if ohne: K0 = K; K = Koerper(K0.beule); K.teile = [t for t in K0.teile if not (t.minus and t.art in ohne)]
    from mathutils.kdtree import KDTree; namen = [k[0] for k in knochen]; pts, tris, quads = netz(K, h); o = objekt('fein', pts, dreiecke(quads, tris))
    if ohne and len(o.data.polygons) > 230000: ausduennen(o, 200000); anlegen(o, K); pts = feld_xyz(o); sag('Vorstufe', len(o.data.polygons))   # erst gleichmäßig, dann nach Wichtigkeit, sonst reißen dünne Teile
    g = kopf(pts) if kopf else None; ausduennen(o, ziele[0], g, faktor); anlegen(o, K); (kanten(o, gerade if callable(gerade) else None) if gerade else None); falten(o, K, merken=bool(gerade)); (mittelschnitt(o, .003, .003) if gerade else None); (ohne_splitter(o) if stueck else None); sag('nah', len(o.data.polygons)); mitte = np.array([p.center for p in o.data.polygons], F32); abwickeln(o, (1 + (uvkopf - 1) * kopf(mitte)) * (uvfein(mitte) if uvfein else 1) if kopf else None, rand=.006 if stueck else .002, strich=(lambda p: K.eigen(p)[1]) if fell and kopf else None, stueck=stueck); sag('UV'); out = {}
    kurzer = lambda l, p: np.maximum(l * (1 - np.clip(kahl(p), 0, 1)), .013 * laenge) if kahl else l   # .013: Haut mit feinem Fell, aber ohne Schichten
   
    lage = [None]
    def schmiegen(K, P, N, tri, gr): # grobe Dreiecke stehen in Mulden ab und versinken auf Kuppen: die Ecken so verschieben, dass sie im Mittel auf der Haut liegen, in Mulden eher darunter
        n = gr.max() + 1; P = P.copy(); B = np.array([(1, 1, 1), (2, 1, 0), (0, 2, 1), (1, 0, 2), (1, 2, 0), (0, 1, 2), (2, 0, 1)], F32) / 3
        for _ in range(5):
            d = np.stack([K.feld((P[tri] * b[:, None]).sum(1)) for b in B], 1); d = np.where(d > .0012, d * 1.3, np.where(d < -.004, d * .5, 0)); S = np.zeros(n, F32); C = np.zeros(n, F32)
            for i in range(3): np.add.at(S, gr[tri[:, i]], (d * B[:, i]).sum(1)); np.add.at(C, gr[tri[:, i]], B[:, i].sum())
            P -= N * np.clip(S / np.maximum(C, 1e-6), -.006, .006)[gr][:, None]
        return P
    def fellnetz(name, z, wahl, g, nah_=.0032):   # nah_: so weit darf ein grobes Dreieck höchstens von der Haut abstehen
        q = ausschnitt(o, name, wahl); ausduennen(q, z, g(feld_xyz(q)) if g else None, faktor); anlegen(q, K, 1); falten(q, K, 6, merken=bool(gerade)); (mittelschnitt(q, ziehen=.006 if gerade else 0.) if name == 'fell_w' and len(fell) > 4 else None); P, uv, tri, gr = ecken(q); N = K.gradient(P); P = schmiegen(K, P, N, tri, gr); ng = normalen(P, tri, gr); dreh = (N * ng).sum(1).mean() < 0; tri = tri[:, ::-1].copy() if dreh else tri; fl = norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])); gut = (fl * norm(N[tri].sum(1))).sum(1) > .35; mi_ = P[tri]; ab_ = np.max([K.feld(x) for x in (mi_.mean(1), mi_[:, [0, 1]].mean(1), mi_[:, [1, 2]].mean(1), mi_[:, [2, 0]].mean(1))], 0); gut &= (ab_ < nah_) | (name == 'fell_w'); fa = np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1) * 5e5; sag(name, 'verworfen', int((~gut).sum()), 'mm2 und Stelle', [(round(float(x), 1), np.round(y, 2).tolist()) for x, y in zip(fa[~gut][:9], P[tri[~gut]].mean(1)[:9])]); tri = tri[gut]; alt, uv, tri = lage[0].auf(P, tri, gr, **(dict(rand=.0045) if len(fell) > 4 else {})); P, N = P[alt], N[alt]; l, d, a, _ = K.eigen(P); baum = KDTree(len(out['nah']['p'])); [baum.insert(x, i_) for i_, x in enumerate(out['nah']['p'].tolist())]; baum.balance(); nb = np.array([baum.find(x)[1] for x in P.tolist()]); ix, w = out['nah']['j'][nb], out['nah']['w'][nb]; dd = d - N * (d * N).sum(1, keepdims=True); out[name] = dict(p=(P + N * .0006).astype(F32), n=N.astype(F32), uv=uv, tri=tri, j=ix, w=w, c=np.concatenate([(kurzer(l, P) / laenge * (glatt(.0085, .018, l) if name == 'fell_w' and len(fell) > 4 else 1))[:, None], dd * .5 + .5], 1)); sag(name, len(tri), 'Dreiecke'); bpy.data.objects.remove(q)
    def fertig(o, neu=False):
        P, uv, tri, gr = ecken(o); N = K.gradient(P); ng = normalen(P, tri, gr)
        if (N * ng).sum(1).mean() < 0: tri = tri[:, ::-1].copy(); ng = -ng
        if neu: alt, uv, tri = lage[0].auf(P, tri, gr, rand=.0045); P, N, ng, gr = P[alt], N[alt], ng[alt], gr[alt]
        N = np.where(((N * ng).sum(1) < .3)[:, None], ng, N); l, d, a, _ = K.eigen(P); ix, w = gewichte(K, P, namen, tri, gr, kweich=kweich); dd = d - N * (d * N).sum(1, keepdims=True); c = np.concatenate([(kurzer(l, P) / laenge)[:, None], dd * .5 + .5], 1); return dict(p=P, n=N.astype(F32), uv=uv, tri=tri, j=ix, w=w, c=c)
    einzeln = None
    for i, (name, z) in enumerate(zip(('nah', 'mittel', 'fern'), ziele)):
        if i == 1 and fell: lage[0] = Bildlage(out['nah']); ohr = (fell[3] if callable(fell[3]) else (lambda p: p[:, 1] > fell[3])) if len(fell) > 2 else (lambda p: np.zeros(len(p), bool)); frei = (lambda p: kahl(p) < .97) if kahl else (lambda p: np.ones(len(p), bool)); wollig = lambda p: (K.eigen(p)[0] >= .0100) & ~ohr(p); stuecke = []; [(fellnetz('fell_w', z_, lambda p: wollig(p) & w_(p), g4[0] if g4 else None), stuecke.append(out.pop('fell_w'))) for z_, w_, *g4 in (fell[4] if len(fell) > 4 else ())]; (out.update(fell_w=zusammen(*stuecke)) if stuecke else fellnetz('fell_w', fell[0], wollig, (lambda p: .75 * glatt(fell[3] * .80, fell[3] * .85, p[:, 1])) if len(fell) > 3 else None)); kurz_ = lambda p: (lambda l: (l < .0180) & (l > .0022) & frei(p) & ~ohr(p))(K.eigen(p)[0]); ks_ = []; [(fellnetz('fell_k', z_, lambda p: kurz_(p) & w_(p), g_, t_), ks_.append(out.pop('fell_k'))) for z_, w_, g_, t_ in fell[1]] if isinstance(fell[1], list) else fellnetz('fell_k', fell[1], kurz_, kopf); out.update(fell_k=zusammen(*ks_)) if ks_ else None
        if i == 1 and fell and len(fell) > 2: fellnetz('fell_o', fell[2], ohr, None); out['fell_k'] = zusammen(out['fell_k'], out.pop('fell_o'))
        if i and grobteile:
            einzeln = einzeln or [ausschnitt(o, f'teil{k}', t_[1]) for k, t_ in enumerate(grobteile)]
            for q, (zz, _, gw) in zip(einzeln, grobteile): ausduennen(q, zz[i - 1], gw(feld_xyz(q)) if gw else None, faktor * .7); falten(q, K, 6, merken=bool(gerade))
            out[name] = zusammen(*[fertig(q, True) for q in einzeln]); sag(name, len(out[name]['tri']), 'Dreiecke', len(out[name]['p']), 'Ecken', 'in', len(einzeln), 'Teilen'); continue
        if i: ausduennen(o, z, (grob or kopf)(feld_xyz(o)) if grob or kopf else None, faktor * .7); falten(o, K, 6)
        out[name] = fertig(o); sag(name, len(out[name]['tri']), 'Dreiecke', len(out[name]['p']), 'Ecken')
    return out
def leeren(): bpy.ops.wm.read_factory_settings(use_empty=True)
