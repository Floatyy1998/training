# Hunde der 3D-Welt: baut je Rasse Modell (GLB in drei Stufen, Locken, Halsband), Farben, Fellrichtung und Bewegungsplan im gemeinsamen Tierformat (src/welt/tiere/tiere.ts).
# Form: hund_form.py, Netz: hund_netz.py, Fell: hund_fell.py. Bilder kommen als PNG heraus, hund_pack.mjs macht WebP daraus.
# Aufruf: blender -b --factory-startup -P hund.py -- <Zielordner> <Rasse,...> [Bildgröße]
import os, sys, json, math, time, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils.kdtree import KDTree
from hund_form import Hund, V, norm
from hund_netz import koerper, neu, szene, von_b, knochen, gewichte, glaetten, ohr, ohr_pfad, auge, kralle
from hund_fell import Ort, farbe, laenge, rausch, stufe, AUGE, VARIANTEN, hexf
import hund_plan

KOERPER, AUGEN, KRALLE, OHR_A, OHR_I = range(5)


def verkleinern(o, ziel, fein=None):
    """Netz vereinfachen. fein hält Kopf und Pfoten genauer"""
    tri = sum(len(p.vertices) - 2 for p in o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, ziel / tri); m.use_collapse_triangulate = True
    if fein is not None: g = o.vertex_groups.new(name='fein'); [g.add([i], float(w), 'REPLACE') for i, w in enumerate(fein)]; m.vertex_group = 'fein'; m.invert_vertex_group = True; m.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); k = bpy.data.objects.new(o.name + '-k', me); bpy.context.scene.collection.objects.link(k); return k


def felder(o):
    """Ecken und Dreiecke eines Netzes im System der Welt"""
    me = o.data; me.calc_loop_triangles(); P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); L = np.empty_like(T); me.loop_triangles.foreach_get('loops', L); return von_b(P.reshape(-1, 3)), T.reshape(-1, 3), L.reshape(-1, 3)


def gradient(h, P, e=.0012):
    G = np.stack([h.feld(P + V(*(e if i == k else 0 for i in range(3)))) - h.feld(P - V(*(e if i == k else 0 for i in range(3)))) for k in range(3)], 1); return G / (np.linalg.norm(G, axis=1)[:, None] + 1e-9)


def strich(h, P, N, G, ohrweg=None):
    """Wohin das Fell liegt: am Rumpf nach hinten unten, am Hals und an den Läufen nach unten, am Kopf von der Nase weg, an der Rute zur Spitze"""
    n = len(P); g = lambda *k: sum(G.get(x, 0) for x in k) + np.zeros(n); D = np.zeros((n, 3)); zv = (P[:, 2] - h.hz) / (h.vz - h.hz); seite = np.sign(P[:, 0]) * np.clip(np.abs(P[:, 0]) / h.r['breit'], 0, 1); a = lambda v, w: D.__iadd__(np.asarray(v, dtype=float) * w[:, None])
    r = g('Becken', 'Ruecken', 'Brust', 'SchulterL', 'SchulterR'); a(np.stack([seite * .15, -.25 - .55 * stufe(.75, 1.1, zv), -1 + 1.1 * stufe(.95, 1.15, zv)], 1), r); s = g('OberarmL', 'OberarmR', 'OberschenkelL', 'OberschenkelR'); a([0, -1, -.55], s)
    l = g(*[k + x for k in ('Unterarm', 'Mittelhand', 'Unterschenkel', 'Mittelfuss') for x in 'LR']); a([0, -1, -.18], l); a([0, -.45, 1], g('ZehenVL', 'ZehenVR', 'ZehenHL', 'ZehenHR')); h0, _, h2 = h.hals; a(norm(h0 - h2) + V(0, -.35, 0), g('Hals1', 'Hals2'))
    q = P - h.ko; f = (q @ h.kv) / h.r['kopf']['L']; a(-h.kv[None] * 1.0 - h.ku[None] * (.25 + .9 * stufe(.5, .2, f))[:, None], g('Kopf'))
    R = np.array(h.rute); w = g(*['Schwanz%d' % i for i in range(1, 6)]); m = w > .02
    if m.any(): d = ((P[m][:, None] - R[None]) ** 2).sum(2).argmin(1); t = np.gradient(R, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; D[m] += t[d] * w[m][:, None] * 1.2
    if ohrweg is not None: D = np.where(ohrweg[1][:, None], ohrweg[0], D)
    D -= N * (D * N).sum(1)[:, None]; return D / (np.linalg.norm(D, axis=1)[:, None] + 1e-6)


def abwickeln(o, W, namen, P, T):
    """Nähte nach Körperteilen (Seite, Läufe innen und außen, Kopf, Rute), dann abwickeln und dicht packen. Der Kopf bekommt mehr Platz für das Gesicht"""
    me = o.data; ix = {n: i for i, n in enumerate(namen)}; g = lambda *k: sum(W[:, ix[x]] for x in k); lauf = {x + s: g(*[k + s for k in (('Unterarm', 'Mittelhand', 'ZehenV') if x == 'v' else ('Unterschenkel', 'Mittelfuss', 'ZehenH'))]) for x in 'vh' for s in 'LR'}; kopf = g('Kopf'); rute = g(*['Schwanz%d' % i for i in range(1, 6)])
    M = P[T].mean(1); fl = lambda a: a[T].mean(1) > .5; N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; k = np.where(M[:, 0] > 0, 0, 1); hk = fl(kopf); k = np.where(hk, 2 + (M[:, 0] <= 0), k); k = np.where(fl(rute), 4 + (M[:, 0] <= h.rute[0][0]), k)
    for i, (n, a) in enumerate(lauf.items()):
        m = fl(a); s = 1 if n[1] == 'L' else -1; J = [h.J[x] * V(s, 1, 1) for x in (('ellbogen', 'hand', 'vballen') if n[0] == 'v' else ('knie', 'sprung', 'hballen'))]; mx = np.interp(M[:, 1], [j[1] for j in J][::-1], [j[0] for j in J][::-1]); k = np.where(m, 6 + i * 2 + ((M[:, 0] - mx) * s <= 0), k)
    # einzelne Ausreißer an den Grenzen glätten
    nb = {}
    for i, p in enumerate(me.polygons):
        for e in p.edge_keys: nb.setdefault(e, []).append(i)
    nach = [[] for _ in me.polygons]
    for v in nb.values():
        if len(v) == 2: nach[v[0]].append(v[1]); nach[v[1]].append(v[0])
    for _ in range(6):
        neu_k = k.copy()
        for i, v in enumerate(nach):
            c = np.bincount(k[v], minlength=1) if v else None
            if c is not None and c.max() >= 2 and c.argmax() != k[i]: neu_k[i] = c.argmax()
        k = neu_k
    for e in me.edges: v = nb.get(tuple(sorted(e.vertices)), []); e.use_seam = bool(len(v) == 2 and k[v[0]] != k[v[1]])
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    uv = me.uv_layers.active.data; U = np.empty(len(uv) * 2); uv.foreach_get('uv', U); U = U.reshape(-1, 2); lp = np.array([p.loop_start for p in me.polygons]); m = np.zeros(len(uv), bool)
    for i in np.flatnonzero((k == 2) | (k == 3)): m[lp[i]:lp[i] + 3] = True
    U[m] *= 1.55; uv.foreach_set('uv', U.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=.005, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); uv = me.uv_layers.active.data; U2 = np.empty(len(uv) * 2); uv.foreach_get('uv', U2); U = U2.reshape(-1, 2) * .9; uv.foreach_set('uv', U.ravel()); o.select_set(False)
    A = P[T]; L = lp[:, None] + np.arange(3); B = U[L]; d1, d2 = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]; f2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); koerp = ~((k == 2) | (k == 3)); f3 = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); return math.sqrt(f2[koerp].sum() / f3[koerp].sum()), k


class Teile:
    """Sammelt Ecken eines fertigen Netzes: Lage, Normale, Texturort, Gewichte, Fell"""
    def __init__(s, nb): s.P, s.N, s.U, s.W, s.A, s.F, s.n, s.nb = [], [], [], [], [], [], 0, nb
    def dazu(s, P, N, U, W, F, art): s.P.append(P); s.N.append(N); s.U.append(U); s.W.append(W); s.A.append(np.full(len(P), art)); s.F.append(np.asarray(F) + s.n); s.n += len(P)
    def fertig(s): s.P, s.N, s.U, s.W, s.A, s.F = (np.concatenate(x) for x in (s.P, s.N, s.U, s.W, s.A, s.F)); return s


def normalen(P, F):
    F = np.asarray(F); T = F if F.shape[1] == 3 else np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, T[:, i], n)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12), T


def bauen(id, ziel, gr):
    global h
    t0 = time.time(); szene(); h = Hund(id); K = h.r['kopf']; B = knochen(h); namen = list(B); ix = {n: i for i, n in enumerate(namen)}; print('BAU', id, len(namen), 'Knochen', flush=True)
    hi = koerper(h, .0034 * (h.H / .6) ** .5); Ph, Th, _ = felder(hi); Fh = np.array([list(p.vertices) for p in hi.data.polygons if len(p.vertices) == 4]); Wh = glaetten(gewichte(h, Ph, namen), Fh, 14); kd = KDTree(len(Ph)); [kd.insert(p, i) for i, p in enumerate(Ph)]; kd.balance()
    nah_w = lambda P: np.array([(lambda r: sum(Wh[i] / (d + 1e-4) for _, i, d in r) / sum(1 / (d + 1e-4) for _, i, d in r))(kd.find_n(p, 3)) for p in P])
    fein = np.clip(Wh[:, ix['Kopf']] * 1.0 + Wh[:, [ix[n] for n in namen if n.startswith('Zehen')]].sum(1) * .55, 0, 1); print('  Netz', len(Ph), round(time.time() - t0), 's', flush=True)
    o1 = verkleinern(hi, 10200, fein); P1, T1, L1 = felder(o1); W1 = nah_w(P1); dichte, _ = abwickeln(o1, W1, namen, P1, T1); o2 = verkleinern(o1, 3000); o3 = verkleinern(o2, 1130); of = verkleinern(o1, 4600); print('  UV', round(dichte, 3), 'je m', round(time.time() - t0), 's', flush=True)

    # Platz für Ohren, Augen und Krallen im oberen Streifen der Textur
    oh, ob = h.r['ohrmass']; oq = min(1, .088 / (oh * dichte * 1.25)); ow, oH = ob * dichte * 1.25 * oq, oh * dichte * 1.25 * oq; orte = [(.905 + 0 * i, 0) for i in range(4)]; ohr_uv = lambda uv, i: np.stack([.006 + i * (ow + .008) + uv[:, 0] * ow, .908 + uv[:, 1] * oH], 1); ax = .012 + 4 * (ow + .008); auge_uv = lambda uv, i: np.stack([ax + i * .06 + uv[:, 0] * .052, .910 + uv[:, 1] * .052], 1); kx = ax + .13
    def stuf(o, nu, ring, seg, krallen):
        P, T, L = felder(o); me = o.data; U = np.empty(len(me.uv_layers.active.data) * 2); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2); W = nah_w(P); N, _ = normalen(P, T)
        # Ecken an den Nähten der Textur verdoppeln
        key, inv = np.unique(np.concatenate([T.reshape(-1, 1), np.round(U[L.ravel()] * 65536).astype(int)], 1), axis=0, return_inverse=True); vi = key[:, 0]; t = Teile(len(namen)); t.dazu(P[vi], N[vi], key[:, 1:] / 65536, W[vi], inv.reshape(-1, 3), KOERPER)
        for s, sx in enumerate((1, -1)):
            A, F, uv, SE, T2 = ohr(h, sx, nu); n, F = normalen(A, F); w = np.zeros((len(A), len(namen))); nm = 'Ohr' + 'LR'[s]; fest = stufe(.0, .22, T2); spitze = stufe(.30, .75, T2) * (0 if h.r['ohr'].startswith('steh') else 1); w[:, ix['Kopf']] = 1 - fest; w[:, ix[nm]] = fest * (1 - spitze); w[:, ix[nm + '1']] = fest * spitze; u = np.where(SE[:, None] == 0, ohr_uv(uv, s), ohr_uv(uv, 2 + s)); t.dazu(A, n, u, w, F, OHR_A)
            t.A[-1] = np.where(SE == 0, OHR_A, OHR_I)
            A, F, uv = auge(h, s, ring, seg); n, F = normalen(A, F); w = np.zeros((len(A), len(namen))); w[:, ix['Kopf']] = 1; m = A.mean(0); n = np.where(((n * (A - m)).sum(1) < 0)[:, None], -n, n); F = F if np.cross(A[F[0][1]] - A[F[0][0]], A[F[0][2]] - A[F[0][0]]) @ h.lid[s][1] > 0 else F[:, ::-1]; t.dazu(A, n, auge_uv(uv, s), w, F, AUGEN)
        if krallen:
            for k, c, r, l in h.krallen:
                A, F = kralle(c, r, l); n, F = normalen(A, F); w = np.zeros((len(A), len(namen))); w[:, ix[('ZehenV' if k[5] == 'V' else 'ZehenH') + k[-1]]] = 1; F = F if ((n * (A - A.mean(0))).sum() > 0) else F[:, ::-1]; n = n if ((n * (A - A.mean(0))).sum() > 0) else -n; t.dazu(A, n, np.stack([kx + .004 + 0 * A[:, 0], .915 + (A[:, 2] - A[:, 2].min()) / l * .01], 1), w, F, KRALLE)
        return t.fertig()
    st = {'nah': stuf(o1, 7, 4, 14, True), 'mittel': stuf(o2, 5, 3, 10, True), 'fern': stuf(o3, 3, 2, 6, False), 'fell': stuf(of, 5, 2, 6, False)}
    F0 = st['fell']; m = (F0.A[F0.F[:, 0]] == KOERPER) | (F0.A[F0.F[:, 0]] == OHR_A) | (F0.A[F0.F[:, 0]] == OHR_I); F0.F = F0.F[m]

    hb = hund_plan.halsband(h, lambda P: h.feld(P), lambda P: nah_w(P), namen, id)
    def fellwerte(t):
        G = {n: t.W[:, i] for n, i in ix.items()}; o = Ort(h, t.P, t.N, G); l = laenge(id, o); ohren = (t.A == OHR_A) | (t.A == OHR_I); weg = np.zeros((len(t.P), 3))
        for sx in (1, -1): p = ohr_pfad(h, sx)[0]; m = ohren & (t.P[:, 0] * sx > 0); weg[m] = norm(p[-1] - p[0])
        S = strich(h, t.P, t.N, G, (weg, ohren)); l = np.where(t.A == OHR_I, l * .45, l); l = np.where((t.A == AUGEN) | (t.A == KRALLE), 0, l)
        # kurz um Augen, Nase, Maul, an den Ballen und unter dem Halsband
        for p, _ in h.lid: l = l * (.35 + .65 * stufe(h.augenr * 1.4, h.augenr * 3.0, np.linalg.norm(t.P - p, axis=1))) * stufe(h.augenr * .95, h.augenr * 1.25, np.linalg.norm(t.P - p, axis=1))
        q = (t.P - h.nase) @ np.array([V(1, 0, 0), h.ku, h.kv]).T / h.naser; q = np.sqrt((q * q).sum(1)); l = l * stufe(1.02, 1.22, q) * (.45 + .55 * stufe(1.2, 2.4, q)); l = l * np.where(t.P[:, 1] < .010 * h.b, 0, 1); d = (t.P - hb['mitte']) @ hb['achse']; d = np.where(d > 0, d * .55, -d); r = np.linalg.norm(t.P - hb['mitte'], axis=1) < hb['radius'] * 2.2; return np.where(r, l * (.16 + .84 * stufe(hb['hoehe'] * .45, hb['hoehe'] * .5 + .034 * h.H / .6, d)), l), S, o
    lmax = 0
    for t in st.values(): t.l, t.S, t.o = fellwerte(t); lmax = max(lmax, t.l.max())
    lmax = round(float(lmax), 4); print('  Fell bis', lmax, round(time.time() - t0), 's', flush=True)

    # ---------- Bilder ----------
    t = st['nah']; bi = np.full((gr, gr), -1, int); ba = np.zeros((gr, gr, 3), np.float32); UV = t.U.copy(); px = np.stack([UV[:, 0], 1 - UV[:, 1]], 1) * gr - .5
    for i, f in enumerate(t.F):
        a, b, c = px[f]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) ; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1; x0, y0 = max(0, x0), max(0, y0); d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, min(gr, x1)), np.arange(y0, min(gr, y1))); u = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d; e = .5 / max(1, abs(d) ** .5); m = (u >= -e) & (v >= -e) & (u + v <= 1 + e); m &= (bi[Y, X] < 0) | ((u >= 0) & (v >= 0) & (u + v <= 1)); bi[Y[m], X[m]] = i; ba[Y[m], X[m]] = np.stack([1 - u - v, u, v], -1)[m]
    j, i = np.nonzero(bi >= 0); f = t.F[bi[j, i]]; w = ba[j, i].astype(float); mix = lambda A: (A[f] * w[..., None]).sum(1); P, N = mix(t.P), mix(t.N); N /= np.linalg.norm(N, axis=1)[:, None]; W = np.zeros((len(f), len(namen)), np.float32)
    for k in range(3): W += (t.W[f[:, k]] * w[:, k:k + 1]).astype(np.float32)
    A = t.A[f[:, 0]]; G = {n: W[:, k] for n, k in ix.items()}; koe = A == KOERPER; l = mix(t.l[:, None])[:, 0]
    # Tangenten aus dem Texturort: rechts und oben im Bild
    e1, e2 = t.P[f[:, 1]] - t.P[f[:, 0]], t.P[f[:, 2]] - t.P[f[:, 0]]; d1, d2 = t.U[f[:, 1]] - t.U[f[:, 0]], t.U[f[:, 2]] - t.U[f[:, 0]]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); Tg = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]; Bg = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]
    ortho = lambda v: (lambda q: q / (np.linalg.norm(q, axis=1)[:, None] + 1e-12))(v - N * (v * N).sum(1)[:, None]); Tn, Bn = ortho(Tg), ortho(Bg)
    # wahre Oberfläche aus dem Abstandsfeld: Normalen und Schatten in Falten
    NH = N.copy(); ao = np.ones(len(P)); s = np.flatnonzero(koe)
    for a in range(0, len(s), 200000):
        q = s[a:a + 200000]; Q = P[q]; n = gradient(h, Q); Q = Q - n * h.feld(Q)[:, None]; NH[q] = n
        for r, g in ((.006, .30), (.016, .30), (.04, .28)): r *= h.H / .6; ao[q] -= g * np.clip(1 - h.feld(Q + n * r) / r, 0, 1)
    # Haarstrich: Rauschen entlang der Fellrichtung verwischt, das ergibt feine Strähnen
    ohren = (A == OHR_A) | (A == OHR_I); weg = np.zeros((len(P), 3))
    for sx in (1, -1): p = ohr_pfad(h, sx)[0]; m = ohren & (P[:, 0] * sx > 0); weg[m] = norm(p[-1] - p[0])
    S = strich(h, P, N, G, (weg, ohren)); du = np.stack([(S * Tn).sum(1), -(S * Bn).sum(1)], 1); du /= np.linalg.norm(du, axis=1)[:, None] + 1e-9; R = np.random.default_rng(5); rau = R.random((gr, gr)); rau = (rau + np.roll(rau, 1, 0) * .5 + np.roll(rau, 1, 1) * .5) / 2; fluss = np.zeros((gr, gr, 2)); fluss[j, i] = du; lic = np.zeros(len(P)); n = 0; weite = max(4, int(9 * gr / 1024))
    for ri in (1, -1):
        X, Y = i.astype(float), j.astype(float)
        for q in range(weite): xi, yi = np.clip(np.round(X), 0, gr - 1).astype(int), np.clip(np.round(Y), 0, gr - 1).astype(int); lic += rau[yi, xi]; n += 1; d = fluss[yi, xi]; X += d[:, 0] * ri; Y += d[:, 1] * ri
    lic = lic / n; lic = np.clip((lic - lic.mean()) / (lic.std() + 1e-9), -2.5, 2.5); LI = np.zeros((gr, gr)); LI[j, i] = lic; gx = (np.roll(LI, -1, 1) - np.roll(LI, 1, 1))[j, i]; gy = (np.roll(LI, -1, 0) - np.roll(LI, 1, 0))[j, i]
    o = Ort(h, P, N, G); fell = np.clip(l / .006, 0, 1); nq = (P - h.nase) @ np.array([V(1, 0, 0), h.ku, h.kv]).T / h.naser; nr = np.sqrt((nq * nq).sum(1)); nase = koe * stufe(1.30, 1.06, nr); ballen = koe * stufe(.0125 * h.b, .007 * h.b, P[:, 1]) * o.zehen; lid = np.zeros(len(P))
    for p, bl in h.lid: q = P - p; v = q @ bl; hq = q @ h.ku; qq = np.sqrt(np.maximum((q * q).sum(1) - v * v - hq * hq, 0)); lid = np.maximum(lid, koe * stufe(1.24, 1.04, np.sqrt((qq / 1.12) ** 2 + (hq / .80) ** 2) / h.augenr) * (np.linalg.norm(q, axis=1) < h.augenr * 2.2))
    a0, a1 = h.maul; ft = np.clip((o.kf - o.stopp) / (1 - o.stopp), 0, 1); mund = koe * (G['Kopf'] > .5) * stufe(.0042 * h.b, .0012 * h.b, np.abs((P - h.ko) @ h.ku - (a0 + (a1 - a0) * ft))) * stufe(o.stopp - .16, o.stopp - .06, o.kf) * stufe(1.02, .98, o.kf)
    n = NH - .10 * (fell * .9 + .1 * koe)[:, None] * (Tn * gx[:, None] - Bn * gy[:, None]); n /= np.linalg.norm(n, axis=1)[:, None]; n = np.where((A == AUGEN)[:, None], N, n); nt = np.stack([(n * Tn).sum(1), (n * Bn).sum(1), np.maximum((n * N).sum(1), .15)], 1); nt /= np.linalg.norm(nt, axis=1)[:, None]
    def rand(M):
        """Farben über den Rand der Inseln hinausziehen, damit an den Nähten nichts durchscheint"""
        B, m = M.copy(), bi >= 0
        for _ in range(8):
            su, z = np.zeros_like(B), np.zeros((gr, gr))
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): r = np.roll(m, (dy, dx), (0, 1)); su += np.roll(B, (dy, dx), (0, 1)) * r[..., None]; z += r
            q = ~m & (z > 0); B[q] = su[q] / z[q][:, None]; m = m | q
        B[~m] = M[bi >= 0].mean(0); return B
    def png(name, C): M = np.zeros((gr, gr, 3)); M[j, i] = C; M = (np.clip(rand(M), 0, 1) * 255 + .5).astype(np.uint8); schreib_png(os.path.join(ziel, name + '.png'), M)
    png(f'hund_{id}-normal', nt * .5 + .5); rauh = np.full(len(P), .88); rauh = np.where(A == AUGEN, .06, rauh); rauh = np.where(A == KRALLE, .42, rauh); rauh = rauh + (.34 - rauh) * nase; rauh = rauh + (.55 - rauh) * np.maximum(ballen, lid * .8); png(f'hund_{id}-orm', np.stack([np.clip(ao, .25, 1), rauh, 0 * rauh], 1))
    av = AUGE[id]
    for v, _ in VARIANTEN[id]:
        c = farbe(id, v, o); hell = c.mean(1, keepdims=True); c = c * (1 + (.085 + .07 * (1 - hell)) * lic[:, None] * fell[:, None]) * (1 + .055 * rausch(P / h.H * .6, 14, 9) + .035 * rausch(P / h.H * .6, 45, 4))[:, None]
        inn = np.tile(np.array([.66, .50, .44]), (len(P), 1)) * .62 + c * .38; c = np.where((A == OHR_I)[:, None], inn * (.80 + .20 * mix(t.U[:, 1:])[:, :1]), c); leder = np.array([.075, .062, .060]); m = np.clip(np.maximum(np.maximum(nase, lid * .92), mund * .85), 0, 1)[:, None]; c = c * (1 - m) + leder * m * (1 + .25 * rausch(P, 700, 2))[:, None]; m = ballen[:, None]; c = c * (1 - m) + np.array([.13, .11, .11]) * m
        c = np.where((A == KRALLE)[:, None], np.array([.16, .13, .12]), c); q = A == AUGEN
        if q.any():
            U = mix(t.U)[q]; s = (U[:, 0] > ax + .056).astype(int); u = np.stack([(U[:, 0] - ax - s * .06) / .052, (U[:, 1] - .910) / .052], 1) * 2 - 1; r = np.hypot(u[:, 0], u[:, 1]); w2 = np.arctan2(u[:, 1], u[:, 0]); iris = hexf(av)[None] * (.72 + .5 * stufe(.62, .34, r) + .10 * np.sin(w2 * 23) + .08 * np.sin(w2 * 41 + 2))[:, None]; e = iris * stufe(.71, .60, r)[:, None] + np.array([.05, .035, .03]) * (1 - stufe(.71, .60, r))[:, None]; pu = stufe(.36, .30, r)[:, None]; e = e * (1 - pu) + .012 * pu; li = np.maximum(stufe(.40, .52, u[:, 1] + .30 * u[:, 0] ** 2), stufe(-.62, -.74, u[:, 1] - .20 * u[:, 0] ** 2))[:, None]; c[q] = e * (1 - li) + np.array([.085, .062, .052]) * li
        png(f'hund_{id}-{v}', c)
    print('  Bilder', round(time.time() - t0), 's', flush=True)

    # ---------- Locken: Haarsträhnen an Rute, Hosen, Brust, Bauch, Läufen und Ohren ----------
    lo = hund_plan.locken(h, id, st['nah'], np.random.default_rng(11)); schreib_locken(os.path.join(ziel, 'hund-locken.png'))
    # ---------- Ausgabe ----------
    netze = []
    for n, t in st.items(): netze.append(dict(name=n, P=t.P, N=t.N, U=t.U, W=t.W, F=t.F, C=np.concatenate([np.clip(t.l / lmax, 0, 1)[:, None], t.S * .92 * .5 + .5], 1)))
    if lo: netze.append(dict(name='locken', P=lo['P'], N=lo['N'], U=lo['U'], U1=lo['U1'], W=lo['W'], F=lo['F'], C=None))
    netze.append(dict(name='zub_halsband', P=hb['P'], N=hb['N'], U=np.zeros((len(hb['P']), 2)), W=hb['W'], F=hb['F'], C=hb['C'])); schreib_glb(os.path.join(ziel, f'hund_{id}.glb'), netze, B); hund_plan.schreib(os.path.join(ziel, f'hund_{id}.json'), h, id, B, st, lmax, hb, dichte, VARIANTEN[id], bool(lo)); print('  FERTIG', id, {n['name']: len(n['F']) for n in netze}, round(time.time() - t0), 's', flush=True)


def schreib_png(pfad, M):
    hh, ww, k = M.shape; roh = np.concatenate([np.zeros((hh, 1), np.uint8), M.reshape(hh, ww * k)], 1).tobytes(); st = lambda a, b: struct.pack('>I', len(b)) + a + b + struct.pack('>I', zlib.crc32(a + b)); open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', ww, hh, 8, 2 if k == 3 else 6, 0, 0, 0)) + st(b'IDAT', zlib.compress(roh, 6)) + st(b'IEND', b''))


def schreib_locken(pfad):
    """Vier Büschel nebeneinander: Rot Helligkeit der Strähne, Alpha wo Haar ist. Oben im Bild ist die Wurzel"""
    if os.path.exists(pfad): return
    H, Wd = 512, 1024; A = np.zeros((H, Wd)); L = np.zeros((H, Wd)); R = np.random.default_rng(3); b = Wd // 4
    for q in range(4):
        for _ in range(46):
            x0 = R.normal(.5, .13); x1 = x0 + R.normal(0, .12) + (x0 - .5) * .5; kr = R.normal(0, .06); ln = R.uniform(.62, .99); br = R.uniform(2.2, 4.2); he = R.uniform(.45, 1)
            for y in range(int(H * ln)): t = y / (H * ln); x = (x0 + (x1 - x0) * t + kr * math.sin(t * 3.1)) * b; ww = br * (1 - t ** 2.2) + .5; a, e = int(max(0, x - ww)), int(min(b - 1, x + ww)); A[y, q * b + a:q * b + e + 1] = 1; L[y, q * b + a:q * b + e + 1] = he * (.75 + .25 * t)
    # Farbe unter die durchsichtigen Stellen ziehen
    M = np.where(A > 0, L, 0); G = A.copy()
    for _ in range(10): s = sum(np.roll(M * G, d, a) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))); z = sum(np.roll(G, d, a) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))); q = (G == 0) & (z > 0); M[q] = s[q] / z[q]; G[q] = 1
    M[G == 0] = .7; schreib_png(pfad, (np.stack([M, M, M, A], -1) * 255).astype(np.uint8))


def schreib_glb(pfad, netze, B):
    """GLB von Hand: ein Skelett, je Netz ein Knoten mit Haut"""
    bin_, bv, ac = bytearray(), [], []
    def puffer(a, ziel, typ, ct, gross=False, norm_=False):
        while len(bin_) % 4: bin_.append(0)
        r = a.tobytes(); bv.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(r), **({'target': ziel} if ziel else {})}); bin_.extend(r); d = {'bufferView': len(bv) - 1, 'componentType': ct, 'count': len(a) if typ != 'SCALAR' else a.size, 'type': typ}
        if gross: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        if norm_: d['normalized'] = True
        ac.append(d); return len(ac) - 1
    namen = list(B); nodes = []
    for n in namen: p, e = B[n]; nodes.append({'name': n, 'translation': [float(x) for x in (p - (B[e][0] if e else 0))], 'children': [namen.index(k) for k in namen if B[k][1] == n]})
    for k in nodes:
        if not k['children']: del k['children']
    inv = np.tile(np.eye(4, dtype=np.float32), (len(namen), 1, 1))
    for i, n in enumerate(namen): inv[i, 3, :3] = -B[n][0]
    ib = puffer(inv, None, 'MAT4', 5126); meshes = []
    for m in netze:
        W = m['W']; q = np.argsort(-W, 1)[:, :4].copy(); w = np.take_along_axis(W, q, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); q[w8 == 0] = 0; U = m['U'].copy(); U[:, 1] = 1 - U[:, 1]
        at = {'POSITION': puffer(m['P'].astype(np.float32), 34962, 'VEC3', 5126, True), 'NORMAL': puffer(m['N'].astype(np.float32), 34962, 'VEC3', 5126), 'TEXCOORD_0': puffer((np.clip(U, 0, 1) * 65535 + .5).astype(np.uint16), 34962, 'VEC2', 5123, False, True), 'JOINTS_0': puffer(q.astype(np.uint8), 34962, 'VEC4', 5121), 'WEIGHTS_0': puffer(w8.astype(np.uint8), 34962, 'VEC4', 5121, False, True)}
        if m.get('U1') is not None: U = m['U1'].copy(); U[:, 1] = 1 - U[:, 1]; at['TEXCOORD_1'] = puffer((np.clip(U, 0, 1) * 65535 + .5).astype(np.uint16), 34962, 'VEC2', 5123, False, True)
        if m['C'] is not None: at['COLOR_0'] = puffer((np.clip(m['C'], 0, 1) * 255 + .5).astype(np.uint8), 34962, 'VEC4', 5121, False, True)
        meshes.append({'name': m['name'], 'primitives': [{'attributes': at, 'indices': puffer(m['F'].astype(np.uint16).ravel(), 34963, 'SCALAR', 5123), 'material': 0}]}); nodes.append({'name': m['name'], 'mesh': len(meshes) - 1, 'skin': 0})
    nk = len(namen); js = {'asset': {'version': '2.0', 'generator': 'scripts/blender/hund.py'}, 'scene': 0, 'scenes': [{'nodes': [0] + list(range(nk, len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': [{'name': 'tier'}], 'skins': [{'joints': list(range(nk)), 'inverseBindMatrices': ib, 'skeleton': 0}], 'buffers': [{'byteLength': len(bin_)}], 'bufferViews': bv, 'accessors': ac}
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = bytes(bin_) + b'\0' * (-len(bin_) % 4); open(pfad, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(arg[0], exist_ok=True)
    for id in arg[1].split(','): bauen(id, arg[0], int(arg[2]) if len(arg) > 2 else 1024)
    print('ALLES FERTIG')
