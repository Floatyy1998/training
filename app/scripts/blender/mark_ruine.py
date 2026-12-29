# Verwitterte Mauern und Ruinen: Aus Grundriss, Steinlagen und Ausbrüchen wird ein Dichtefeld gerechnet und daraus eine geschlossene Haut gezogen (Surface Nets).
# So entstehen gebrochene Oberkanten, ausgewaschene Fugen und fehlende Blöcke, ohne dass Kästen gestapelt werden. Rechnet nur mit numpy, Blender braucht erst objekt().
# Beispiele: mastaba() in typ_mastaba.py, taltempel() in mark_gizeh.py
import math

import numpy as np

F32 = np.float32


def wurf(a, b, c=0, saat=0):
    """Zufallszahl 0 bis 1 aus ganzen Zahlen, auch für Felder"""
    h = (np.asarray(a, np.int64) * 374761393 + np.asarray(b, np.int64) * 668265263 + np.asarray(c, np.int64) * 1103515245 + int(saat) * 2246822519) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 15)) * 2654435761) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff).astype(F32) / F32(65535.)


def rausch(x, y, z, saat=0):
    """Glattes Rauschen, etwa -1 bis 1"""
    x, y, z = np.broadcast_arrays(np.asarray(x, F32), np.asarray(y, F32), np.asarray(z, F32))
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    tx, ty, tz = (t * t * (3 - 2 * t) for t in (fx, fy, fz))
    ix, iy, iz = (t.astype(np.int64) for t in (ix, iy, iz))
    r = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + (tx if a else 1 - tx) * (ty if b else 1 - ty) * (tz if c else 1 - tz) * wurf(ix + a, iy + b, iz + c, saat)
    return r * 2 - 1


def fbm(x, y, z, saat=0, n=3):
    r, k, s = 0., 1., 0.
    for i in range(n):
        r = r + k * rausch(np.asarray(x) * 2 ** i, np.asarray(y) * 2 ** i, np.asarray(z) * 2 ** i, saat + 17 * i)
        s += k
        k *= .5
    return r / s


def abstand(X, Y, ring):
    """Abstand zum Rand eines Vielecks, innen positiv"""
    X, Y = np.asarray(X, F32), np.asarray(Y, F32)
    d, innen = np.full(X.shape, 1e9, F32), np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        ex, ey = bx - ax, by - ay
        l2 = ex * ex + ey * ey
        if l2 < 1e-9:
            continue
        t = np.clip(((X - ax) * ex + (Y - ay) * ey) / l2, 0, 1)
        d = np.minimum(d, np.hypot(X - ax - t * ex, Y - ay - t * ey))
        if ay != by:
            innen ^= ((ay > Y) != (by > Y)) & (X < ex * (Y - ay) / ey + ax)
    return np.where(innen, d, -d)


def zugabstand(X, Y, zug):
    """Abstand zu einem offenen Linienzug"""
    X, Y = np.asarray(X, F32), np.asarray(Y, F32)
    d = np.full(X.shape, 1e9, F32)
    for (ax, ay), (bx, by) in zip(zug, zug[1:]):
        ex, ey = bx - ax, by - ay
        t = np.clip(((X - ax) * ex + (Y - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(X - ax - t * ex, Y - ay - t * ey))
    return d


def rundmin(a, b, r):
    """Kleinerer von zwei Werten, die Kante dazwischen mit Halbmesser r gerundet"""
    h = np.maximum(r - np.abs(a - b), 0.)
    return np.minimum(a, b) - h * h / (4 * r)


def fugen(lo, hi, breit, k, saat):
    """Unregelmäßige Fugen einer Lage zwischen lo und hi"""
    i = np.arange(int(math.floor(lo / breit)) - 2, int(math.ceil(hi / breit)) + 3)
    return (i + .62 * (wurf(i, k, 1, saat) - .5) + wurf(k, 5, 2, saat)) * breit


def mauerwerk(kasten, h, flaeche, hoch, lagen, block, saat, luecken=.1, tiefe=.3, fuge=.15, zahn=.2, rund=.3, boeschung=0., verfall=None):
    """Dichtefeld einer Ruine (innen positiv). kasten: (x0, y0, z0, x1, y1, z1); h: Weite des Gitters in m.
    flaeche(X, Y): Abstand zum Rand des Mauerwerks, innen positiv. hoch(X, Y): so hoch reicht es dort noch; gemessen wird je Block, deshalb bricht die Oberkante in ganzen Steinen ab.
    lagen: Höhen der Lagerfugen; block: mittlere Länge der Blöcke (x, y). luecken: Anteil ausgebrochener Blöcke; tiefe: so weit springen Blöcke vor und zurück;
    fuge: Tiefe der ausgewaschenen Fugen; zahn: Stärke der Verwitterung; boeschung: Neigung der Wände (m je m Höhe). verfall(X, Y): 0 bis 1, wo es stärker zerfallen ist."""
    x0, y0, z0, x1, y1, z1 = kasten
    x, y, z = (np.arange(a, b + h, h, dtype=F32) for a, b in ((x0, x1), (y0, y1), (z0, z1)))
    X, Y = np.meshgrid(x, y, indexing='ij')
    S = flaeche(X, Y)
    gx, gy = np.gradient(S, h)
    l = np.maximum(np.hypot(gx, gy), 1e-6)
    gx, gy = np.abs(gx / l), np.abs(gy / l)  # Blickrichtung der nächsten Wand: davon hängt ab, welche Stoßfugen man auf ihr sieht
    V = np.clip(verfall(X, Y), 0, 1) if verfall else np.zeros_like(S)
    n, oben, lebt, rec, nut = len(lagen) - 1, np.full(S.shape, lagen[0], F32), S > -.5, [], []
    for k in range(n):
        a, b = lagen[k], lagen[k + 1]
        fx, fy = fugen(x0, x1, block[0], k, saat), fugen(y0, y1, block[1], k, saat + 3)
        ix, iy = np.searchsorted(fx, x), np.searchsorted(fy, y)
        mx, my = (fx[ix - 1] + fx[ix]) / 2, (fy[iy - 1] + fy[iy]) / 2
        dx, dy = np.minimum(x - fx[ix - 1], fx[ix] - x), np.minimum(y - fy[iy - 1], fy[iy] - y)
        IX, IY = np.meshgrid(ix, iy, indexing='ij')
        MX, MY = np.meshgrid(mx, my, indexing='ij')
        w1, w2 = wurf(IX, IY, k, saat + 7), wurf(IX, IY, k, saat + 11)
        lebt = lebt & (hoch(MX, MY) > a + (b - a) * .4)
        oben = np.where(lebt, b - .16 * (b - a) * w2 - .1 * zahn, oben)
        f = k / max(1, n - 1)
        r = tiefe * (w1 * (.45 + .55 * f + .5 * V)) + np.where(w2 < luecken * (.35 + f + 2 * V), tiefe * 2.2 + .25, 0.)
        rec.append(r.astype(F32))
        nut.append((fuge * (gy * np.exp(-(dx[:, None] / (.55 * fuge)) ** 2) + gx * np.exp(-(dy[None, :] / (.55 * fuge)) ** 2))).astype(F32))
    D = np.empty((len(x), len(y), len(z)), F32)
    welche = np.clip(np.searchsorted(np.asarray(lagen), z, side='right') - 1, 0, n - 1)
    for i, zz in enumerate(z):
        k = welche[i]
        lager = min(zz - lagen[k], lagen[k + 1] - zz) if lagen[0] < zz < lagen[-1] else 9.
        seite = S - boeschung * max(0., zz) - rec[k] - nut[k] - fuge * math.exp(-(lager / (.5 * fuge)) ** 2)
        D[:, :, i] = rundmin(seite, oben - zz, rund)
    # Verwitterung nur nahe der Oberfläche rechnen: Bänder härterer und weicherer Schichten, Auswaschungen, kleine Löcher
    nah = np.abs(D) < 1.1
    I, J, K = np.nonzero(nah)
    px, py, pz = x[I], y[J], z[K]
    s = .5 + .5 * V[I, J]
    band = fbm(px / 9., py / 9., pz / .42 + .5 * rausch(px / 6., py / 6., pz / 3., saat + 60), saat + 40, 2)
    grob = fbm(px / 2.3, py / 2.3, pz / 1.5, saat + 50, 3)
    loch = np.maximum(0., rausch(px / .55, py / .55, pz / .38, saat + 70) - .35)
    D[I, J, K] -= (zahn * s * (np.maximum(0., band) * 1.25 + np.maximum(0., grob + .15) * 1.1 + loch * .9)).astype(F32)
    return D, (x0, y0, z0)


def ohne_zinken(D, n=2, hoch=0):
    """Nimmt schmale Reste weg, die dünner sind als 2n + 1 Felder (stehen gebliebene Zinken und Scheiben zwischen zwei Lücken); alles Dickere bleibt, wie es ist.
    hoch: dasselbe in der Höhe (dünne waagrechte Platten, die frei vorstehen: nach dem Vereinfachen sind das Blätter ohne Dicke)"""
    def zug(F, art):
        for a in (0, 1) + ((2,) if hoch else ()):
            G = F.copy()
            for d in range(1, (hoch if a == 2 else n) + 1):
                vor, nach = [slice(None)] * 3, [slice(None)] * 3
                vor[a], nach[a] = slice(d, None), slice(None, -d)
                art(G[tuple(nach)], F[tuple(vor)], out=G[tuple(nach)])
                art(G[tuple(vor)], F[tuple(nach)], out=G[tuple(vor)])
            F = G
        return F
    offen = zug(zug(D, np.minimum), np.maximum)
    return np.where((offen <= 0) & (D > 0), np.minimum(offen, -1e-3), D)


def schutt(D, ursprung, h, hoehe):
    """Füllt eine Höhe über der Fläche (Schutt, Sand, verfüllte Schächte) in ein Dichtefeld: hoehe(X, Y)"""
    x, y, z = (ursprung[a] + np.arange(D.shape[a], dtype=F32) * h for a in range(3))
    X, Y = np.meshgrid(x, y, indexing='ij')
    H = hoehe(X, Y)
    np.maximum(D, H[:, :, None] - z[None, None, :], out=D)
    return D


def haut(D, ursprung, h):
    """Geschlossene Oberfläche des Dichtefelds: Punkte (n x 3) und Vierecke (m x 4), Außenseite nach außen"""
    s = D > 0
    zahl = np.zeros(tuple(q - 1 for q in D.shape), np.int8)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                zahl += s[a:s.shape[0] - 1 + a, b:s.shape[1] - 1 + b, c:s.shape[2] - 1 + c]
    zelle = np.argwhere((zahl > 0) & (zahl < 8))
    nummer = np.full(zahl.shape, -1, np.int64)
    nummer[tuple(zelle.T)] = np.arange(len(zelle))
    summe, menge = np.zeros((len(zelle), 3)), np.zeros(len(zelle))
    for achse in range(3):
        p, q = [a for a in range(3) if a != achse]
        for a in (0, 1):
            for b in (0, 1):
                e0 = zelle.copy()
                e0[:, p] += a
                e0[:, q] += b
                e1 = e0.copy()
                e1[:, achse] += 1
                d0, d1 = D[tuple(e0.T)], D[tuple(e1.T)]
                m = (d0 > 0) != (d1 > 0)
                t = d0[m] / (d0[m] - d1[m])
                r = e0[m].astype(float)
                r[:, achse] += t
                summe[m] += r
                menge[m] += 1
    punkte = summe / menge[:, None] * h + np.asarray(ursprung)
    vierecke = []
    for achse in range(3):
        p, q = (achse + 1) % 3, (achse + 2) % 3
        a, b = [slice(None)] * 3, [slice(None)] * 3
        a[achse], b[achse] = slice(0, -1), slice(1, None)
        s0, s1 = s[tuple(a)], s[tuple(b)]
        for wechsel, dreh in ((s0 & ~s1, False), (~s0 & s1, True)):  # innen nach außen in Achsenrichtung, oder umgekehrt
            k = np.argwhere(wechsel)
            k = k[(k[:, p] > 0) & (k[:, q] > 0) & (k[:, p] < D.shape[p] - 1) & (k[:, q] < D.shape[q] - 1)]
            ecke = []
            for dp, dq in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
                e = k.copy()
                e[:, p] += dp
                e[:, q] += dq
                ecke.append(nummer[tuple(e.T)])
            v = np.stack(ecke, 1)
            vierecke.append(v[:, ::-1] if dreh else v)
    f = np.concatenate(vierecke)
    return punkte, f[(f >= 0).all(1)]


def ohne_boden(punkte, vierecke, unten):
    """Lässt alles weg, was ganz unter der Höhe unten liegt: das sieht man nie"""
    f = vierecke[(punkte[vierecke][:, :, 2] > unten).any(1)]
    da, neu = np.unique(f, return_inverse=True)
    return punkte[da], neu.reshape(-1, 4)


def objekt(punkte, vierecke, name='ruine'):
    """Blender-Objekt aus Punkten und Vierecken, z. B. als Urbild zum Backen (Mal.material) und zum Vereinfachen (Mal.dezimiere)"""
    import bpy
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(punkte))
    me.vertices.foreach_set('co', np.asarray(punkte, F32).ravel())
    me.loops.add(len(vierecke) * 4)
    me.loops.foreach_set('vertex_index', np.asarray(vierecke, np.int32).ravel())
    me.polygons.add(len(vierecke))
    me.polygons.foreach_set('loop_start', np.arange(0, len(vierecke) * 4, 4, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(vierecke), bool))
    me.update(calc_edges=True)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------- Stoffe und Beiwerk, gemeinsam für Ruinen aus Kalkstein ----------
KACHEL = 2.5  # Kachelbreite des Sands; davon hängt sein durchsichtiger Rand ab


def stoffe(M):
    """Kalkstein in Bänken, Schutt, auslaufender Sand und lose Blöcke. Farben nach Fotos vom Taltempel und von den Pyramiden (Farbton 33 bis 36, Sättigung um 33 %)"""
    schicht = lambda k, c: k.mix(k.mal(k.spanne(k.rauschen(.8, 3, sx=.06, sz=.06, sy=1., versatz=7.7), .46, .68, 0, 1, weich=True), .4), c, (.25, .175, .105))
    M.foto('fels', 'cliff_side', 4.5, einfarbig=True, streu=True, rau=1.15, hell=.42, farbe=(1.40, 1., .62), var=.13, schmutz=.32, dreck=(.18, .13, .08), streifen=.2, kante=0, mehr=schicht)
    M.foto('schutt', 'rocky_trail', 2.4, einfarbig=True, streu=True, rau=1.15, hell=.46, farbe=(1.30, 1., .60), var=.12, schmutz=.22, dreck=(.32, .235, .145), streifen=0, kante=0)
    M.foto('sand', 'rocky_trail', KACHEL, einfarbig=True, streu=True, rau=1.15, saum=(.08, .75), lose=2, hell=.52, farbe=(1.22, 1., .59), var=.08, schmutz=.2, dreck=(.32, .235, .145), streifen=0, kante=0, dichte=.5)
    M.foto('lose', 'cliff_side', 3., einfarbig=True, streu=True, rau=1.15, lose=1, hell=.40, farbe=(1.42, 1., .61), var=.16, schmutz=.35, dreck=(.30, .22, .135), streifen=0, kante=.02)


def findling(N, r, x, y, z, bx, by, bz, mat='lose'):
    """Ein Bruchstein: unregelmäßiger Quader mit abgeschlagenen Ecken (konvexe Hülle), verdreht und gekippt. x, y: Mitte, z: Unterkante, sie gehört ein Stück in den Boden"""
    import bmesh
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                e = np.array([sx, sy, sz]) * r.uniform(.78, 1., 3)
                if r.random() < .55:  # Ecke abgeschlagen: statt ihrer drei Punkte auf den Kanten
                    for a in range(3):
                        q = e.copy()
                        q[a] *= r.uniform(.25, .7)
                        p.append(q)
                else:
                    p.append(e)
    p = np.array(p) * np.array([bx, by, bz]) / 2
    w, k1, k2 = r.uniform(0, 6.3), r.normal(0, .13), r.normal(0, .13)
    p[:, 2] += p[:, 0] * k1 + p[:, 1] * k2
    c, s = math.cos(w), math.sin(w)
    p = np.stack([p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y, p[:, 2] - p[:, 2].min() + z], 1)
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in p]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.dissolve_limit(bm, angle_limit=.09, verts=bm.verts[:], edges=bm.edges[:])
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z > -.7:  # die Unterseite sieht man nie
            N.flaeche([tuple(v.co) for v in f.verts], mat)
    bm.free()


def spalten(ring, fein, faecher=3):
    """Punkte rund um einen Umriss (gegen den Uhrzeigersinn) mit ihrer Richtung nach außen, an vorspringenden Ecken aufgefächert: [(x, y, nx, ny, Lauflänge)]"""
    r, lauf, n = [], 0., len(ring)
    nach = []
    for i in range(n):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % n]
        l = math.dist(ring[i], ring[(i + 1) % n])
        nach.append(((by - ay) / l, -(bx - ax) / l, l))
    for i in range(n):
        (ax, ay), (bx, by), (nx, ny, l) = ring[i], ring[(i + 1) % n], nach[i]
        m = max(1, int(round(l / fein)))
        for j in range(m + 1):
            r.append((ax + (bx - ax) * j / m, ay + (by - ay) * j / m, nx, ny, lauf + l * j / m))
        lauf += l
        mx, my, _ = nach[(i + 1) % n]
        if nx * my - ny * mx > .1:
            w0, w1 = math.atan2(ny, nx), math.atan2(my, mx)
            w1 += 2 * math.pi if w1 < w0 else 0
            for j in range(1, faecher):
                w = w0 + (w1 - w0) * j / faecher
                r.append((bx, by, math.cos(w), math.sin(w), lauf))
    return r


def sandsaum(M, N, ring, breit, hoch, saat, fein=2.5, plan=None, frei=None, innen=.7, reihen=(1., .72, .46, .24, .08)):
    """Angewehter Sand rund um einen Bau, läuft nach außen flach und durchsichtig aus. frei(x, y): 0 bis 1, dort liegt entsprechend weniger (z. B. auf dem Weg)"""
    plan = M.plan((0, 0, 1.)) if plan is None else plan
    ebene, zeilen = breit * .86, []
    for x, y, nx, ny, lauf in spalten(ring, fein):
        z = []
        for ab in [breit * q for q in reihen] + [-innen]:
            px, py = x + nx * ab, y + ny * ab
            wo = float(rausch(px / 7., py / 7., 0., saat)) * .6 + float(rausch(px / 2.1, py / 2.1, 5., saat)) * .3
            h = hoch * max(.12, .55 + wo) * max(0., 1 - max(0., ab) / ebene) ** 1.5 + .03
            tief = breit - max(ab, 0.)
            if frei:  # am Weg läuft der Sand durchsichtig aus. Früher tauchte er dort unter und schnitt den Boden in harten Kanten
                f = frei(px, py)
                h, tief = h * f + .02 * (1 - f), tief * f
            z.append(((px, py, h - .3 * max(0., ab - ebene) / (breit - ebene)), (lauf / KACHEL, tief / KACHEL)))
        zeilen.append(z)
    for a, b in zip(zeilen, zeilen[1:] + zeilen[:1]):
        for i in range(len(a) - 1):
            e = [a[i], b[i], b[i + 1], a[i + 1]]
            N.flaeche([p for p, _ in e], 'sand', uv=[u for _, u in e], plan=plan)
