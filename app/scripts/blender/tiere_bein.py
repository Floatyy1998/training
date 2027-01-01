"""Zusatz zu tiere_lib für Tiere mit dünnen Beinen (Lama, Alpaka, Schaf, Ziege, Rind, Pferd, Dromedar). Einbinden: import tiere_bein, vor dem Aufruf von stufen().
Zwei Schritte der Bibliothek drücken an einem Bein von 4 cm Dicke den ganzen Querschnitt zusammen, das Bein wird dort zum Faden:
kanten() dreht Kanten nur nach dem Winkel und legt sie dabei quer durchs Bein. Hier wird nur gedreht, wenn die neue Kante näher an der Haut liegt.
falten() zieht Ecken auf die Mitte ihrer Nachbarn, die am Bein fast auf der Achse liegt. Hier wandern die Ecken nur entlang der Haut.
Dazu bleibt die Haut überall geschlossen: Werden die groben Stufen in Teilen vereinfacht (Schwanz, Beine), behalten alle Teile an der Schnittkante dieselben Ecken, Ecken am selben Ort
bewegen sich gleich, und einzelne fehlende Dreiecke werden gefüllt. Prüfen mit scripts/welt/tier-haut.ts"""
import bpy, numpy as np, tiere_lib as B
from tiere_lib import F32, feld_xyz, setz_xyz, norm, sag
def rand(o):
    """Ecken an offenen Kanten"""
    vi = np.empty(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', vi); t = vi.reshape(-1, 3); e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); return np.unique(u[n == 1])
def falten(o, K, runden=14, grenze=.3, merken=False, weit=.008):
    fest = np.zeros(len(o.data.vertices), bool); fest[rand(o) if o.name.startswith('teil') else []] = True
    me = o.data; vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); tri = vi.reshape(-1, 3); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); n = len(me.vertices); c = np.bincount(e.ravel(), minlength=n).astype(F32)[:, None]; start = None; best = (10 ** 9, None)
    for r in range(runden + 1):
        p = feld_xyz(o); fn = norm(np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])); s_ = (fn * K.gradient(p[tri].mean(1))).sum(1); s_ = s_ if s_.mean() > 0 else -s_; m = np.nonzero(s_ < grenze)[0]; mi = p[tri[m]].mean(1); m = m[K.feld(mi - K.gradient(mi) * .010) < -.0045] if len(m) else m; start = len(m) if start is None else start
        if len(m) < best[0]: best = (len(m), p.copy())
        if not len(m) or r == runden: break
        v = np.unique(tri[m]); v = v[~fest[v]]; S = np.zeros((n, 3), F32); np.add.at(S, e[:, 0], p[e[:, 1]]); np.add.at(S, e[:, 1], p[e[:, 0]]); g = norm(K.gradient(p[v])); d = ((S / np.maximum(c, 1))[v] - p[v]) * .65
        d -= g * (d * g).sum(1, keepdims=True); d *= np.minimum(1, weit / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)); x = p[v] + d
        for _ in range(2): x = x - K.gradient(x) * np.clip(K.voll(x), -.01, .01)[:, None]
        x[:, 1] = np.maximum(x[:, 1], 0); p[v] = x; setz_xyz(o, p)
    if merken and best[0] < len(m): setz_xyz(o, best[1]); sag('Falten: beste Runde', best[0], 'statt', len(m)); return best[0]
    sag('Falten', start, '->', len(m), 'Stellen', np.round(p[tri[m]].mean(1)[:6], 2).tolist()); return len(m)
KOERPER = [None]
_anlegen = B.anlegen
def anlegen(o, K, *a, **k): KOERPER[0] = K; return _anlegen(o, K, *a, **k)   # kanten() bekommt den Körper nicht übergeben, deshalb hier gemerkt
def kanten(o, wahl=None, runden=6):
    import bmesh; from bmesh.utils import edge_rotate; K = KOERPER[0]; b = bmesh.new(); b.from_mesh(o.data); gedreht = 0
    flaeche = lambda u, v, w: np.cross(v - u, w - u)
    def richtung(u, v, w): n = flaeche(u, v, w); return (norm(n) * norm(K.gradient(((u + v + w) / 3).astype(F32)))).sum(1), np.linalg.norm(n, axis=1)
    for r in range(runden):
        b.verts.ensure_lookup_table(); b.verts.index_update(); b.edges.index_update(); b.faces.index_update(); ka = [k for k in b.edges if len(k.link_loops) == 2 and all(len(f.verts) == 3 for f in k.link_faces) and k.link_loops[0].vert is not k.link_loops[1].vert]
        P = np.array([v.co for v in b.verts], F32); A = np.array([[l.vert.index for l in (k.link_loops[0], k.link_loops[0].link_loop_next, k.link_loops[0].link_loop_prev, k.link_loops[1].link_loop_prev)] for k in ka]); p, q, c, d = (P[A[:, i]] for i in range(4))   # Kante p-q, gegenüber c und d
        m = wahl((p + q) / 2) if wahl else np.ones(len(ka), bool); ix = np.nonzero(m)[0]
        if not len(ix): break
        p, q, c, d = p[ix], q[ix], c[ix], d[ix]; alt = np.abs(K.feld((p + q) / 2)); neu = np.abs(K.feld((c + d) / 2)); a1, f1 = richtung(p, q, c); a2, f2 = richtung(q, p, d); n1, g1 = richtung(c, d, q); n2, g2 = richtung(d, c, p); vz = 1 if np.median(np.concatenate([a1, a2])) > 0 else -1
        av, nv = np.minimum(a1 * vz, a2 * vz), np.minimum(n1 * vz, n2 * vz); ok = (np.minimum(g1, g2) > .10 * (f1 + f2)) & (nv > .35); gut = np.where(ok & (neu < alt - .0004) & (nv > av - .15), alt - neu, 0) + np.where(ok & (av < .30) & (neu < alt + .0010), nv - av, 0); belegt = set(); n = 0
        for i in np.argsort(-gut):
            if gut[i] <= 0: break
            k = ka[ix[i]]; f_ = {f.index for f in k.link_faces}
            if f_ & belegt or b.edges.get((b.verts[A[ix[i], 2]], b.verts[A[ix[i], 3]])) is not None: continue
            if edge_rotate(k, True) is not None: belegt |= f_; n += 1
            b.verts.ensure_lookup_table()
        gedreht += n
        if not n: break
    sag('Kanten zur Haut gedreht', gedreht); b.to_mesh(o.data); b.free(); o.data.update()
_ausduennen, _splitter, _gewichte, _zusammen = B.ausduennen, B.ohne_splitter, B.gewichte, B.zusammen
def ausduennen(o, ziel, gewicht=None, faktor=1., gleich=True):
    """Teile (Name teil...) behalten ihre Schnittkante Ecke für Ecke, sonst klafft zwischen ihnen in Bewegung ein Spalt"""
    if not o.name.startswith('teil'): return _ausduennen(o, ziel, gewicht, faktor, gleich)
    o.vertex_groups.clear(); r = rand(o); vor = feld_xyz(o)[r]; g = o.vertex_groups.new(name='wichtig'); lv = np.round(np.clip(gewicht if gewicht is not None else np.zeros(len(o.data.vertices)), 0, .92) * 20).astype(int); lv[r] = 20
    for v in range(21):
        ix = np.nonzero(lv == v)[0]
        if len(ix): g.add(ix.tolist(), v / 20, 'REPLACE')
    m = o.modifiers.new('duenn', 'DECIMATE'); o.data.calc_loop_triangles(); m.ratio = min(1, ziel / max(1, len(o.data.loop_triangles))); m.use_collapse_triangulate = True; m.use_symmetry = gleich; m.symmetry_axis = 'X'; m.vertex_group = 'wichtig'; m.invert_vertex_group = True; m.vertex_group_factor = faktor
    B.anwenden(o, m); o.data.calc_loop_triangles(); nach = feld_xyz(o)[rand(o)]; weg = sum(np.abs(nach - x).max(1).min() > 1e-6 for x in vor) if len(nach) else len(vor); sag(o.name, 'Schnittkante', len(vor), 'Ecken, verschoben', int(weg), 'Dreiecke', len(o.data.polygons)); return o
def ohne_splitter(o, weite=.0007):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); n = len(b.verts); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.0003); n -= len(b.verts); b.to_mesh(o.data); b.free(); _splitter(o, weite)
    b = bmesh.new(); b.from_mesh(o.data); f = len(b.faces); bmesh.ops.holes_fill(b, edges=[k for k in b.edges if len(k.link_faces) == 1], sides=12); bmesh.ops.triangulate(b, faces=[x for x in b.faces if len(x.verts) > 3]); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); f = len(b.faces) - f; offen = sum(len(k.link_faces) != 2 for k in b.edges); sag('doppelte Ecken', n, 'gefüllt', f, 'noch offene oder mehrfache Kanten', offen); b.to_mesh(o.data); b.free(); o.data.update()
def gemeinsam(p, ix, w):
    """Ecken am selben Ort bekommen dieselben Knochenanteile"""
    _, g = np.unique(np.round(np.asarray(p, np.float64) * 2e4).astype(np.int64), axis=0, return_inverse=True); g = g.ravel(); n = g.max() + 1; V = np.zeros((n, int(ix.max()) + 1), F32)
    for k in range(4): np.add.at(V, (g, ix[:, k]), w[:, k])
    V /= np.maximum(V.sum(1, keepdims=True), 1e-9)
    if V.shape[1] < 4: V = np.pad(V, ((0, 0), (0, 4 - V.shape[1])))
    i4 = np.argsort(-V, 1, kind='stable')[:, :4]; w4 = np.take_along_axis(V, i4, 1); w4[w4 < .02] = 0; w4 /= np.maximum(w4.sum(1, keepdims=True), 1e-9); return i4[g].astype(np.uint8), w4[g].astype(F32)
def gewichte(K, p, *a, **k): ix, w = _gewichte(K, p, *a, **k); return gemeinsam(p, ix, w)
def zusammen(*n):
    z = _zusammen(*n)
    if len(n) > 1 and 'j' in z and 'w' in z: z['j'], z['w'] = gemeinsam(z['p'], z['j'], z['w'])
    return z
B.falten, B.kanten, B.anlegen, B.ausduennen, B.ohne_splitter, B.gewichte, B.zusammen = falten, kanten, anlegen, ausduennen, ohne_splitter, gewichte, zusammen
