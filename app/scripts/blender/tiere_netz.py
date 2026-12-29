# Haut der Tiere nach dem Bau säubern: nur numpy, läuft auch ohne Blender.
# saeubern(M, ...) arbeitet auf einem Netz, wie es tiere_lib.stufen und augen liefern:
# dict mit p, n, uv, tri, j, w, c (je Ecke) und wahlweise fest (ab dieser Dreiecksnummer liegen die Augen, sie bleiben unberührt).
import numpy as np

def _kanten(T, G, lebt):
    """Kanten nach Orten: (kleiner Ort, großer Ort) -> Liste (Dreieck, Kante im Dreieck)"""
    E = {}
    for t, d in enumerate(T):
        if not lebt[t]: continue
        for e in range(3):
            a, b = G[d[e]], G[d[(e + 1) % 3]]
            E.setdefault((a, b) if a < b else (b, a), []).append((t, e))
    return E

def saeubern(M, name='', augen=(), sag=print, nadel=.00025, lang=.004, loch=(40, .09)):
    """Vier Fehler der Haut beheben, die man im Bild als helle Punkte, Flicken oder Löcher sieht:
    1. Dreiecke ohne Fläche und doppelte Dreiecke fallen weg.
    2. Nadeln (Höhe unter nadel bei einer Kante über lang): die dritte Ecke liegt fast auf der langen Kante.
       Die Nadel fällt weg und das Nachbardreieck an der langen Kante wird an dieser Ecke geteilt. Die Haut bleibt dicht.
    3. Lappen: Dreiecke mit einer offenen Kante, die an einer Kante mit mehr als zwei Flächen hängen, und Zipfel mit zwei offenen Kanten. Sie liegen doppelt über der Haut oder stehen ab.
    4. Löcher: offene Ränder bis loch[0] Punkte und loch[1] m Halbmesser werden geschlossen.
    augen: Liste (Mitte, Halbmesser). In diesem Umkreis bleiben offene Ränder, wie sie sind: dort schließen Lid und Augapfel an.
    Rückgabe: Zahlen zu jedem Schritt"""
    fest = int(M.get('fest', len(M['tri']))); T = [list(map(int, t)) for t in M['tri'][:fest]]; rest = np.asarray(M['tri'][fest:]).reshape(-1, 3)
    nv = len(M['p']); je_ecke = [k for k, v in M.items() if k != 'tri' and isinstance(v, np.ndarray) and len(v) == nv]; neu = {k: [] for k in je_ecke}
    P = [np.asarray(x, np.float64) for x in M['p']]
    orte = {}; G = []
    for x in P: G.append(orte.setdefault(tuple(np.round(x * 2e5).astype(np.int64).tolist()), len(orte)))
    amauge = lambda x: any(np.linalg.norm(x - np.asarray(c, np.float64)) < r for c, r in augen)
    zahl = dict(leer=0, doppelt=0, nadeln=0, nadeln_bleiben=0, lappen=0, loecher=0, flicken=0, offen=0)

    def ecke(von, zu, t, wie):
        """neue Ecke zwischen von und zu (Anteil t), Lage und Gewichte von wie: so bewegt sie sich genau wie die Ecke, an der sie liegt"""
        for k in je_ecke:
            a = M[k][von] if von < nv else neu[k][von - nv]; b = M[k][zu] if zu < nv else neu[k][zu - nv]; c = M[k][wie] if wie < nv else neu[k][wie - nv]
            if k in ('p', 'j', 'w'): v = np.array(c)
            else:
                v = np.asarray(a, np.float64) * (1 - t) + np.asarray(b, np.float64) * t
                if k == 'n': v = v / max(np.linalg.norm(v), 1e-9)
                v = v.astype(np.asarray(a).dtype)
            neu[k].append(v)
        P.append(P[wie]); G.append(G[wie]); return len(P) - 1

    # 1. leere und doppelte Dreiecke
    lebt = [True] * len(T); gesehen = set()
    for t, d in enumerate(T):
        g = (G[d[0]], G[d[1]], G[d[2]])
        if len(set(g)) < 3: lebt[t] = False; zahl['leer'] += 1; continue
        s = tuple(sorted(g))
        if s in gesehen: lebt[t] = False; zahl['doppelt'] += 1
        gesehen.add(s)

    # 2. Nadeln
    for _ in range(5):
        E = _kanten(T, G, lebt); beruehrt = set(); n0 = zahl['nadeln']; zahl['nadeln_bleiben'] = 0
        for t in range(len(T)):
            if not lebt[t] or t in beruehrt: continue
            d = T[t]; L = [np.linalg.norm(P[d[(e + 1) % 3]] - P[d[e]]) for e in range(3)]; e = int(np.argmax(L)); a, b, c = d[e], d[(e + 1) % 3], d[(e + 2) % 3]
            h = np.linalg.norm(np.cross(P[b] - P[a], P[c] - P[a])) / max(L[e], 1e-12)
            if not (h < nadel and L[e] > lang): continue
            ga, gb = G[a], G[b]; andere = [x for x in E[(ga, gb) if ga < gb else (gb, ga)] if x[0] != t and lebt[x[0]]]
            if len(andere) != 1 or andere[0][0] in beruehrt: zahl['nadeln_bleiben'] += 1; continue
            t2, e2 = andere[0]; d2 = T[t2]; a2, b2, q = d2[e2], d2[(e2 + 1) % 3], d2[(e2 + 2) % 3]
            if G[q] == G[c] or G[a2] != gb or G[b2] != ga: zahl['nadeln_bleiben'] += 1; continue
            k = P[b2] - P[a2]; s = float(np.clip(np.dot(P[c] - P[a2], k) / max(np.dot(k, k), 1e-18), 0, 1))
            if s < .02 or s > .98: zahl['nadeln_bleiben'] += 1; continue
            v = c if (a2 == b and b2 == a) else ecke(a2, b2, s, c)
            lebt[t] = False; T[t2] = [a2, v, q]; T.append([v, b2, q]); lebt.append(True); beruehrt.update((t, t2, len(T) - 1)); zahl['nadeln'] += 1
            for nb in (E.get((min(G[a], G[c]), max(G[a], G[c])), []) + E.get((min(G[b], G[c]), max(G[b], G[c])), [])): beruehrt.add(nb[0])
        if zahl['nadeln'] == n0: break

    for runde in range(4):
        vorher = (zahl['lappen'], zahl['flicken']); zahl['offen'] = 0
        # 3. Lappen
        for _ in range(12):
            E = _kanten(T, G, lebt); weg = []
            for t, d in enumerate(T):
                if not lebt[t]: continue
                z = [len(E[(min(G[d[e]], G[d[(e + 1) % 3]]), max(G[d[e]], G[d[(e + 1) % 3]]))]) for e in range(3)]
                if (1 in z and max(z) > 2 or z.count(1) > 1) and not any(amauge(P[i]) for i in d): weg.append(t)
            if not weg: break
            for t in weg: lebt[t] = False
            zahl['lappen'] += len(weg)
        # breitere Lappen: von einer offenen Kante aus über gewöhnliche Kanten gehen. Bleibt das Stück klein und endet es an Kanten mit mehr als zwei Flächen, liegt es als zweite Lage über der Haut
        E = _kanten(T, G, lebt); kz = lambda d, e: (min(G[d[e]], G[d[(e + 1) % 3]]), max(G[d[e]], G[d[(e + 1) % 3]])); besucht = set(); grenze = 30
        for t0, d0 in enumerate(T):
            if not lebt[t0] or t0 in besucht or not any(len(E[kz(d0, e)]) == 1 for e in range(3)): continue
            stueck = {t0}; reihe = [t0]; mehr = False; gross = False
            while reihe and not gross:
                t = reihe.pop(); d = T[t]
                for e in range(3):
                    l = E[kz(d, e)]
                    if len(l) > 2: mehr = True
                    elif len(l) == 2:
                        o = l[0][0] if l[1][0] == t else l[1][0]
                        if o not in stueck: stueck.add(o); reihe.append(o); gross = len(stueck) > grenze
            besucht |= stueck
            if gross or not mehr or any(amauge(P[i]) for t in stueck for i in T[t]): continue
            for t in stueck: lebt[t] = False
            zahl['lappen'] += len(stueck)

        # 4. Löcher: offene Kanten laufen im Dreieck von a nach b, der Flicken braucht die Gegenrichtung
        E = _kanten(T, G, lebt); nach = {}; schlecht = set()
        for (ga, gb), l in E.items():
            if len(l) != 1: continue
            t, e = l[0]; a, b = T[t][e], T[t][(e + 1) % 3]
            if amauge(P[a]) and amauge(P[b]): continue
            if G[a] in nach: schlecht.add(G[a])
            nach[G[a]] = (a, b)
        fertig = set()
        for start in list(nach):
            if start in fertig: continue
            ring = []; g = start; gut = True
            while True:
                if g not in nach or g in schlecht or len(ring) > loch[0]: gut = False; break
                fertig.add(g); a, b = nach[g]; ring.append(a); g = G[b]
                if g == start: break
            if not gut or len(ring) < 3: zahl['offen'] += 1; continue
            m = np.mean([P[i] for i in ring], 0)
            if max(np.linalg.norm(P[i] - m) for i in ring) > loch[1]: zahl['offen'] += 1; continue
            if len(ring) <= 4:
                for i in range(1, len(ring) - 1): T.append([ring[0], ring[i + 1], ring[i]]); lebt.append(True); zahl['flicken'] += 1
            else:
                nah_ = min(ring, key=lambda i: np.linalg.norm(P[i] - m)); z = ecke(ring[0], ring[len(ring) // 2], .5, nah_); neu['p'][z - nv] = m.astype(np.asarray(M['p']).dtype); P[z] = m; G[z] = len(orte) + z
                for i in range(len(ring)): T.append([z, ring[(i + 1) % len(ring)], ring[i]]); lebt.append(True); zahl['flicken'] += 1
            zahl['loecher'] += 1
        if vorher == (zahl['lappen'], zahl['flicken']): break

    for k in je_ecke:
        if neu[k]: M[k] = np.concatenate([M[k], np.stack(neu[k]).astype(M[k].dtype)])
    haut = np.array([d for t, d in enumerate(T) if lebt[t]], dtype=np.asarray(M['tri']).dtype).reshape(-1, 3)
    M['tri'] = np.concatenate([haut, rest.astype(haut.dtype)]) if len(rest) else haut
    if 'fest' in M: M['fest'] = len(haut)
    sag('Haut gesäubert', name, zahl, 'Dreiecke', fest, '->', len(haut), 'neue Ecken', len(P) - nv)
    return zahl
