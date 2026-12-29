# Gemeinsames Werkzeug für die großen Tiere (Giraffe, Elefant): Körper als eine durchgehende Form aus weich verschmolzenen Zügen.
# Achsen wie in Blender: x links, y hinten (das Tier schaut nach -y), z oben, Meter. In den Bauplänen heißt vorn f = -y.
# Eine Form ist eine Funktion Abstand(x, y, z), innen negativ. Daraus entstehen Netz, Normalen und alle Texturen.
import numpy as np
F32 = np.float32

def args():
    import sys
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []

# ---------- Kurven ----------
def spline(P, n):
    """Weiche Kurve durch alle Stützstellen (Zeilen), gleichmäßig nach Länge der ersten zwei bzw. drei Spalten"""
    P = np.asarray(P, float); m = len(P)
    if m == 2: t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[1] * t
    s = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1), 1e-4))]); d = np.zeros_like(P)
    h = np.diff(s); g = np.diff(P, axis=0) / h[:, None]
    # monotone Steigungen: kein Überschwingen der Dicken
    for i in range(1, m - 1):
        a, b = g[i - 1], g[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        hm = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
        cr = (a * h[i] + b * h[i - 1]) / (h[i] + h[i - 1]); d[i] = np.where(np.arange(P.shape[1]) < 2, cr, hm)
    d[0], d[-1] = g[0], g[-1]
    x = np.linspace(0, s[-1], n); i = np.clip(np.searchsorted(s, x, 'right') - 1, 0, m - 2); H = h[i][:, None]; u = ((x - s[i]) / h[i])[:, None]
    return (2 * u**3 - 3 * u**2 + 1) * P[i] + (u**3 - 2 * u**2 + u) * H * d[i] + (-2 * u**3 + 3 * u**2) * P[i + 1] + (u**3 - u**2) * H * d[i + 1]

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def stufe(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- Bausteine ----------
class Zug:
    """Zug entlang einer Kurve in der Seitenansicht. Stützen: (f, z, halbe Breite, nach oben, nach unten[, x-Versatz]).
    Lage zur Kurve wird einmal als Karte über (f, z) gerechnet und dann nur noch abgelesen: schnell und ohne Stufen"""
    FEIN = .008
    def __init__(s, pts, k=.05, n=220, e=2., cap=1., paar=False, minus=False, glatt=2):
        P = np.asarray(pts, float)
        if P.shape[1] == 5: P = np.concatenate([P, np.zeros((len(P), 1))], 1)
        s.C = C = spline(P, n).astype(F32); s.k, s.e, s.cap, s.paar, s.minus = k, e, cap, paar, minus
        m = np.max(C[:, 2:5], 1) + 2 * k + .03; c = C
        s.lo = np.array([(-(np.abs(c[:, 5]) + m)).min() if not paar else (c[:, 5] - m).min(), (c[:, 0] - m).min(), (c[:, 1] - m).min()]); s.hi = np.array([(np.abs(c[:, 5]) + m).max(), (c[:, 0] + m).max(), (c[:, 1] + m).max()])
        g = s.FEIN; s.n = nf, nz = [int(np.ceil((s.hi[i] - s.lo[i]) / g)) + 3 for i in (1, 2)]; F, Z = np.meshgrid((np.arange(nf) - 1) * g + s.lo[1], (np.arange(nz) - 1) * g + s.lo[2], indexing='ij'); F, Z = F.astype(F32), Z.astype(F32)
        best = np.full(F.shape, 1e9, F32); T = np.zeros(F.shape, F32)
        for i in range(n - 1):
            ax, az = C[i, 0], C[i, 1]; dx, dz = C[i + 1, 0] - ax, C[i + 1, 1] - az; L = max(dx * dx + dz * dz, 1e-12); t = np.clip(((F - ax) * dx + (Z - az) * dz) / L, 0, 1); d = (F - ax - t * dx)**2 + (Z - az - t * dz)**2; q = d < best; best[q] = d[q]; T[q] = (i + t)[q]
        D = np.gradient(C[:, :2], axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); A = np.concatenate([C, D], 1); ds = np.linalg.norm(np.gradient(C[:, :2], axis=0), axis=1); kr = np.gradient(np.unwrap(np.arctan2(D[:, 1], D[:, 0]))) / np.maximum(ds, 1e-9); A = np.concatenate([A, ds[:, None], kr[:, None]], 1)
        def bei(T): i = np.minimum(T.astype(int), n - 2); u = (T - i)[..., None]; return A[i] * (1 - u) + A[i + 1] * u
        for _ in range(6):   # Lage auf der glatten Kurve nachziehen, sonst entstehen Rippen
            q = bei(T); df, dz = F - q[..., 0], Z - q[..., 1]; w = df * q[..., 6] + dz * q[..., 7]; v = -df * q[..., 7] + dz * q[..., 6]; T = np.clip(T + np.clip(w / (np.maximum(q[..., 8], 1e-6) * np.maximum(1 - q[..., 9] * v, .35)), -3, 3), 0, n - 1)
        q = bei(T)
        df, dz = F - q[..., 0], Z - q[..., 1]; v = -df * q[..., 7] + dz * q[..., 6]; w = df * q[..., 6] + dz * q[..., 7]; w = np.where((T > .001) & (T < n - 1.001), 0, w)
        M = np.stack([v, w, q[..., 2], q[..., 3], q[..., 4], q[..., 5], T / (n - 1)], -1)
        for _ in range(glatt):   # Knicke an der Innenseite von Biegungen mildern
            for ax in (0, 1):
                N = M.copy(); sl = [slice(None)] * 3; a0, a1, a2 = sl[:], sl[:], sl[:]; a0[ax], a1[ax], a2[ax] = slice(0, -2), slice(1, -1), slice(2, None); N[tuple(a1)] = (M[tuple(a0)] + 2 * M[tuple(a1)] + M[tuple(a2)]) * .25; M = N
        s.M = M.astype(F32).reshape(-1, 7)
    def lokal(s, X, F, Z):
        g, (nf, nz) = s.FEIN, s.n; a = np.clip((F - s.lo[1]) / g + 1, 0, nf - 1.001); b = np.clip((Z - s.lo[2]) / g + 1, 0, nz - 1.001); i, j = a.astype(np.int32), b.astype(np.int32); a = (a - i)[..., None].astype(F32); b = (b - j)[..., None].astype(F32); o = i * nz + j; M = s.M
        q = (M[o] * (1 - b) + M[o + 1] * b) * (1 - a) + (M[o + nz] * (1 - b) + M[o + nz + 1] * b) * a
        return q[..., 6], (np.abs(X) if s.paar else X) - q[..., 5], q[..., 0], q[..., 1], q
    def abstand(s, X, F, Z):
        T, u, v, w, c = s.lokal(X, F, Z); a = c[..., 2]; b = np.where(v >= 0, c[..., 3], c[..., 4]); cp = np.minimum(a, np.minimum(c[..., 3], c[..., 4])) * s.cap
        q = np.sqrt(u * u + v * v + w * w) + 1e-6; e = s.e
        r = (np.sqrt((u / a)**2 + (v / b)**2 + (w / cp)**2) if e == 2 else (np.abs(u / a)**e + np.abs(v / b)**e + np.abs(w / cp)**e)**(1 / e)) + 1e-6
        return np.where(r < .05, -np.minimum(a, b), (r - 1) * q / r).astype(F32)

class Ei:
    """Gedrehtes Ellipsoid (Muskel, Höcker). ort = (x, f, z), r = (quer, längs, hoch), kipp = Drehung in der Seitenansicht (Grad, Nase hoch positiv), dreh = um die Hochachse (nach außen positiv)"""
    def __init__(s, ort, r, kipp=0, dreh=0, roll=0, k=.05, paar=True, minus=False):
        s.o, s.r, s.k, s.paar, s.minus = np.array(ort, float), np.array(r, F32), k, paar, minus
        a, b, c = np.radians([kipp, dreh, roll]); Rk = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]); Rd = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]]); Rr = np.array([[np.cos(c), 0, np.sin(c)], [0, 1, 0], [-np.sin(c), 0, np.cos(c)]])
        s.M = (Rr @ Rk @ Rd).astype(F32); m = max(r) + 2 * k + .02; s.lo = s.o - m; s.hi = s.o + m
        if paar: s.hi[0] = abs(ort[0]) + m; s.lo[0] = min(ort[0] - m, 0)
    def abstand(s, X, F, Z):
        x, f, z = (np.abs(X) if s.paar else X) - s.o[0], F - s.o[1], Z - s.o[2]; M = s.M
        p = [M[i, 0] * x + M[i, 1] * f + M[i, 2] * z for i in range(3)]; r = s.r
        a = np.sqrt(sum((p[i] / r[i])**2 for i in range(3))) + 1e-6; b = np.sqrt(sum((p[i] / r[i]**2)**2 for i in range(3))) + 1e-6
        return (a * (a - 1) / b).astype(F32)

class Rohr:
    """Zug frei im Raum. Stützen: (x, f, z, Dicke a, Dicke b), b ist die Dicke in Richtung nb"""
    def __init__(s, pts, k=.03, n=28, paar=True, nb=(0, 0, 1), minus=False, cap=1.):
        P = np.asarray(pts, float); Q = P[:, [1, 2, 0, 3, 4]]; C = spline(Q, n); s.C = np.concatenate([C[:, 2:3], C[:, 0:2], C[:, 3:5]], 1).astype(F32); s.k, s.paar, s.minus, s.nb, s.cap = k, paar, minus, np.array(nb, F32), cap
        m = np.max(s.C[:, 3:], 1)[:, None] + 2 * k + .02; s.lo = (s.C[:, :3] - m).min(0); s.hi = (s.C[:, :3] + m).max(0)
    def ort(s, X, F, Z):
        C = s.C; best = np.full(F.shape, 1e9, F32); T = np.zeros(F.shape, F32)
        for i in range(len(C) - 1):
            a, d = C[i, :3], C[i + 1, :3] - C[i, :3]; L = max(float(d @ d), 1e-10); t = np.clip(((X - a[0]) * d[0] + (F - a[1]) * d[1] + (Z - a[2]) * d[2]) / L, 0, 1)
            q = (X - a[0] - t * d[0])**2 + (F - a[1] - t * d[1])**2 + (Z - a[2] - t * d[2])**2; m = q < best; best = np.where(m, q, best); T = np.where(m, i + t, T)
        return T
    def lokal(s, X, F, Z):
        X = np.abs(X) if s.paar else X; T = s.ort(X, F, Z); i = np.minimum(T.astype(np.int32), len(s.C) - 2); u = (T - i)[..., None]; c = s.C[i] * (1 - u) + s.C[i + 1] * u
        D = s.C[i + 1, :3] - s.C[i, :3]; D /= np.maximum(np.linalg.norm(D, axis=-1, keepdims=True), 1e-9); nb = s.nb - (D @ s.nb)[..., None] * D; nb /= np.maximum(np.linalg.norm(nb, axis=-1, keepdims=True), 1e-6); na = np.cross(D, nb)
        q = np.stack([X - c[..., 0], F - c[..., 1], Z - c[..., 2]], -1); return T / (len(s.C) - 1), (q * na).sum(-1), (q * nb).sum(-1), (q * D).sum(-1), c
    def abstand(s, X, F, Z):
        X, F, Z = np.broadcast_arrays(X, F, Z); T, u, v, w, c = s.lokal(X, F, Z); a, b = c[..., 3], c[..., 4]; cp = np.minimum(a, b) * s.cap; q = np.sqrt(u * u + v * v + w * w) + 1e-6; r = np.sqrt((u / a)**2 + (v / b)**2 + (w / cp)**2) + 1e-6
        return np.where(r < .05, -np.minimum(a, b), (r - 1) * q / r).astype(F32)

class Eigen:
    """Eigene Abstandsfunktion mit Kasten"""
    def __init__(s, fn, lo, hi, k=.02, minus=False): s.fn, s.lo, s.hi, s.k, s.minus = fn, np.array(lo, float), np.array(hi, float), k, minus
    def abstand(s, X, F, Z): X, F, Z = np.broadcast_arrays(X, F, Z); return s.fn(X, F, Z).astype(F32)

class Form:
    def __init__(s, teile, nach=None): s.teile, s.nach = teile, nach
    def __call__(s, P, block=400000):
        """P: (N,3) in Blender-Achsen"""
        P = np.asarray(P, F32); out = np.empty(len(P), F32)
        for a in range(0, len(P), block):
            q = P[a:a + block]; X, F, Z = q[:, 0], -q[:, 1], q[:, 2]; d = np.full(len(q), 1.0, F32)
            for t in s.teile:
                m = np.nonzero((X >= t.lo[0] if not getattr(t, 'paar', False) else np.abs(X) >= t.lo[0]) & (np.abs(X) <= t.hi[0]) & (F >= t.lo[1]) & (F <= t.hi[1]) & (Z >= t.lo[2]) & (Z <= t.hi[2]))[0]
                if not len(m): continue
                e = t.abstand(X[m], F[m], Z[m]); d[m] = smax(d[m], -e, t.k) if t.minus else smin(d[m], e, t.k)
            out[a:a + block] = s.nach(X, F, Z, d) if s.nach else d
        return out
    def normale(s, P, h=.0015):
        P = np.asarray(P, F32); G = np.stack([s(P + np.eye(3, dtype=F32)[i] * h) - s(P - np.eye(3, dtype=F32)[i] * h) for i in range(3)], 1); return G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9), np.linalg.norm(G, axis=1) / (2 * h)
    def auf(s, P, runden=4, h=.0015, weit=.02):
        """Punkte auf die Oberfläche ziehen"""
        P = np.array(P, F32)
        for _ in range(runden):
            d = s(P); n, g = s.normale(P, h); P -= n * np.clip(d / np.maximum(g, .3), -weit, weit)[:, None]
        return P

# ---------- Netz ----------
def gitter(form, lo, hi, v):
    """Netz aus der Form: grob abtasten, nahe der Oberfläche fein. Nur eine Körperhälfte (x >= 0), dann gespiegelt"""
    import openvdb as vdb
    lo, hi = np.array(lo, float), np.array(hi, float); g = 4; nx = int(np.ceil(hi[0] / v / g)) * g; ny = int(np.ceil((hi[1] - lo[1]) / v / g)) * g; nz = int(np.ceil((hi[2] - lo[2]) / v / g)) * g
    ax = lambda n, o, st=1: (np.arange(0, n, st) * v + o).astype(F32)
    cx, cy, cz = [((np.arange(0, n // g) * g + (g - 1) / 2) * v + o).astype(F32) for n, o in ((nx, .5 * v), (ny, lo[1]), (nz, lo[2]))]
    G = np.stack(np.meshgrid(cx, cy, cz, indexing='ij'), -1).reshape(-1, 3); c = form(G).reshape(len(cx), len(cy), len(cz)); A = np.repeat(np.repeat(np.repeat(np.clip(c, -3 * v, 3 * v), g, 0), g, 1), g, 2)
    near = np.argwhere(np.abs(c) < g * v * 1.6 + .02); X, Y, Z = ax(nx, .5 * v), ax(ny, lo[1]), ax(nz, lo[2]); o = np.stack(np.meshgrid(*[np.arange(g)] * 3, indexing='ij'), -1).reshape(-1, 3)
    for a in range(0, len(near), 40000):
        I = (near[a:a + 40000, None] * g + o[None]).reshape(-1, 3); A[I[:, 0], I[:, 1], I[:, 2]] = np.clip(form(np.stack([X[I[:, 0]], Y[I[:, 1]], Z[I[:, 2]]], 1)), -3 * v, 3 * v)
    A = np.concatenate([A[::-1], A], 0); fg = vdb.FloatGrid(3 * v); fg.copyFromArray(A); P, Q = fg.convertToQuads(0.0)
    P = P * v + np.array([-(nx - .5) * v, lo[1], lo[2]]); return P.astype(F32), Q.astype(np.int32)

def netz(name, P, Q):
    import bpy
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist() if len(P) < 1 else [tuple(p) for p in P.tolist()], [], [tuple(q) for q in Q.tolist()]); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def aktiv(ob):
    import bpy
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob

# ---------- Zufallsmuster ----------
def _hash(i, j, k, s=0):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / F32(0xffffff)
def rauschen(P, s=0):
    """glattes Rauschen -1..1"""
    i = np.floor(P).astype(np.int64); u = (P - i).astype(F32); u = u * u * u * (u * (u * 6 - 15) + 10); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _hash(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, s) * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
    return (r * 2 - 1).astype(F32)
def fbm(P, okt=4, s=0, q=.5):
    r, a, t = 0, 1., 0
    for o in range(okt): r = r + a * rauschen(P * (2.03**o) + 17.3 * o, s + o); t += a; a *= q
    return r / t * 1.6
def zellen(P, s=0, streu=.9):
    """Zellmuster: Abstand zum nächsten Punkt, Abstand zur Grenze, Kennung"""
    i = np.floor(P).astype(np.int64); u = (P - i).astype(F32); f1 = np.full(len(P), 9., F32); f2 = f1.copy(); idn = np.zeros(len(P), F32); v1 = np.zeros((len(P), 3), F32); v2 = v1.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                j = [i[:, 0] + a, i[:, 1] + b, i[:, 2] + c]; q = np.stack([a + .5 + (_hash(*j, s) - .5) * streu, b + .5 + (_hash(*j, s + 7) - .5) * streu, c + .5 + (_hash(*j, s + 13) - .5) * streu], 1) - u; d = (q * q).sum(1)
                m = d < f1; m2 = ~m & (d < f2); f2 = np.where(m, f1, np.where(m2, d, f2)); v2 = np.where(m[:, None], v1, np.where(m2[:, None], q, v2)); f1 = np.where(m, d, f1); v1 = np.where(m[:, None], q, v1); idn = np.where(m, _hash(*j, s + 29), idn)
    n = v2 - v1; L = np.maximum(np.linalg.norm(n, axis=1), 1e-5); return np.sqrt(f1), ((v1 + v2) * .5 * n).sum(1) / L, idn
