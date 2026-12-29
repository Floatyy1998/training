# Hunde: Halsband, lange Haarsträhnen und der Bewegungsplan (JSON) je Rasse
import json, math
import numpy as np
from hund_form import V, norm
from hund_fell import Ort, stufe


def halsband(h, feld, gew, namen, id):
    """Band um den Hals mit Ring oben und Marke unten. Alpha 1 in der Farbe heißt: Farbe wird vom Nutzer gewählt"""
    h0, h1, h2 = h.hals; g = h.H / .6; t = .50 if id != 'dackel' else .55; c = h0 + (h2 - h0) * t; ax = norm(norm(h2 - h0) + V(0, .02, .10)); e1 = V(1, 0, 0); e2 = np.cross(ax, e1); e2 = e2 if e2[1] > 0 else -e2; n = 30; hb = (.021 if h.H > .4 else .013); d = .0028 * g ** .5
    w = np.linspace(0, 2 * math.pi, n, endpoint=False); R = np.stack([np.cos(w), np.sin(w)], 1) @ np.array([e1, e2]); r = np.zeros(n); s = np.linspace(.01, .30, 400)
    for i in range(n): f = feld(c + R[i] * s[:, None]); r[i] = s[np.argmax(f > 0)]
    r = (r + np.roll(r, 1) + np.roll(r, -1)) / 3 + (.0085 if id in ('golden', 'schaefer', 'husky', 'misch') else .0035) * g ** .5; P, N, F, C, L = [], [], [], [], []
    def dazu(p, n_, f, col): o = sum(len(x) for x in P); P.append(np.asarray(p)); N.append(np.asarray(n_)); F.append(np.asarray(f) + o); C.append(np.tile(np.array(col, dtype=float), (len(p), 1)))
    prof = [(-.5, 0), (-.5, 1), (.5, 1), (.5, 0)]; pr = np.array([c + R[i] * (r[i] + b * d) + ax * a * hb for a, b in prof for i in range(n)])
    # außen, oben und unten je ein eigener Ring, damit die Kanten scharf bleiben
    for a, b, no in ((0, 1, -ax), (1, 2, None), (2, 3, ax)):
        p = np.concatenate([pr[a * n:(a + 1) * n], pr[b * n:(b + 1) * n]]); no2 = np.tile(R, (2, 1)) if no is None else np.tile(no, (2 * n, 1)); f = [q for i in range(n) for q in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]; k = np.cross(p[f[0][1]] - p[f[0][0]], p[f[0][2]] - p[f[0][0]]); f = [x if k @ no2[0] > 0 else x[::-1] for x in f]; dazu(p, no2, f, (.5, .5, .5, 1) if no is None else (.34, .34, .34, 1))
    metall = (.62, .62, .64, 0); io = int(np.argmax(R[:, 1])); iu = int(np.argmin(R[:, 1]))
    def reif(m, a, b, rr, dr, seg=14, sg=6):
        q = np.cross(a, b); p, no, f = [], [], []
        for i in range(seg):
            x = i / seg * 2 * math.pi; rd = a * math.cos(x) + b * math.sin(x)
            for j in range(sg): y = j / sg * 2 * math.pi; nn = rd * math.cos(y) + q * math.sin(y); p.append(m + rd * rr + nn * dr); no.append(nn); f += [(i * sg + j, ((i + 1) % seg) * sg + j, ((i + 1) % seg) * sg + (j + 1) % sg), (i * sg + j, ((i + 1) % seg) * sg + (j + 1) % sg, i * sg + (j + 1) % sg)]
        f = np.array(f); k = np.cross(np.array(p)[f[0][1]] - np.array(p)[f[0][0]], np.array(p)[f[0][2]] - np.array(p)[f[0][0]]); dazu(p, no, f if k @ no[0] > 0 else f[:, ::-1], metall)
    rr = .0095 * g ** .5; ring = c + R[io] * (r[io] + d + rr * .8); reif(ring, R[io], e1, rr, .0017 * g ** .5); marke = c + R[iu] * (r[iu] + d + rr * 1.15); seg = 16; no = norm(np.cross(e1, R[iu])); no = no if no[2] > 0 else -no; kr = [marke] + [marke + (e1 * math.cos(x) + R[iu] * math.sin(x)) * rr * 1.05 for x in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
    for s_ in (1, -1): f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]; p = np.array(kr) + no * s_ * .0008; k = np.cross(p[f[0][1]] - p[0], p[f[0][2]] - p[0]); dazu(p, np.tile(no * s_, (len(p), 1)), [x if k @ no * s_ > 0 else x[::-1] for x in f], (.74, .70, .58, 0))
    P = np.concatenate(P); return dict(mitte=c, achse=ax, radius=float(r.max()), hoehe=hb, P=P, N=np.concatenate(N), F=np.concatenate(F), C=np.concatenate(C), W=gew(c + (P - c) * .92), ring=ring + R[io] * rr)


def locken(h, id, t, R):
    """Haarkarten dort, wo diese Rasse lange Haare trägt"""
    g = h.H / .6; ix = None; o = t.o; koe = t.A[t.F[:, 0]] == 0; hinten = lambda o: stufe(-.25, -.7, o.N[:, 2]); unten = lambda o: stufe(-.05, -.55, o.oben); brust = lambda o: stufe(.98, 1.10, o.z) * stufe(.15, .6, o.N[:, 2]) * np.clip(o.rumpf + o.hals, 0, 1); hose = lambda o: o.schenkel * hinten(o); vorn = lambda o: np.clip(o.unterarm + o.oberarm * .4, 0, 1) * hinten(o); bauch = lambda o: o.rumpf * unten(o) * stufe(-.05, .15, o.z)
    # (wo, Karten je Quadratmeter, Länge, Breite, wie stark sie hängen, wie weit sie abstehen)
    wo = {'golden': [(lambda o: o.rute * stufe(.35, -.2, o.oben), 11000, .105, .022, .55, .18), (lambda o: o.rute, 1500, .045, .016, .2, .25), (hose, 3000, .074, .020, .5, .22), (brust, 2000, .055, .020, .4, .22), (bauch, 1300, .052, .020, .5, .2), (vorn, 3400, .050, .014, .35, .25), (lambda o: o.hals * stufe(.5, 0, o.oben), 1100, .046, .020, .4, .2), (lambda o: o.ohr, 2600, .030, .011, .5, .12)],
          'schaefer': [(lambda o: o.rute * stufe(.6, -.2, -o.N[:, 2] * -1), 3000, .058, .016, .3, .22), (hose, 2400, .052, .017, .4, .22), (brust, 1500, .042, .017, .35, .22), (bauch, 700, .034, .016, .3, .2), (lambda o: o.hals, 1000, .042, .018, .25, .25)],
          'husky': [(lambda o: o.rute, 5000, .064, .017, .12, .42), (hose, 2300, .050, .017, .35, .25), (brust, 1500, .046, .018, .3, .25), (bauch, 700, .038, .017, .3, .2), (lambda o: o.hals, 1200, .048, .019, .2, .28)],
          'misch': [(lambda o: o.rute, 3400, .050, .015, .3, .35), (hose, 2200, .042, .015, .35, .28), (brust, 1500, .036, .015, .35, .28), (lambda o: np.clip(o.rumpf + o.hals, 0, 1) * .8, 900, .030, .014, .2, .3), (lambda o: o.fang * stufe(-.15, -.5, o.ku), 6000, .024, .009, .3, .4), (lambda o: o.lauf * hinten(o), 1600, .022, .010, .2, .35)]}.get(id, [])
    if not wo: return None
    P3 = t.P[t.F]; fl = np.linalg.norm(np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]), axis=1) * .5; aus = dict(P=[], N=[], U=[], U1=[], W=[], F=[]); n = 0
    for f, dichte, L, B, haeng, ab in wo:
        m = np.asarray(f(o)) * np.ones(len(t.P)); p = m[t.F].mean(1) * fl * dichte * ((t.A[t.F[:, 0]] == 0) | (t.A[t.F[:, 0]] == 3)); zahl = np.floor(p + R.random(len(p))).astype(int)
        for i in np.flatnonzero(zahl):
            for _ in range(zahl[i]):
                u, v = R.random(2); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); w = np.array([1 - u - v, u, v]); a = t.F[i]; mix = lambda A: (A[a] * w[:, None]).sum(0); q, no, s = mix(t.P), norm(mix(t.N)), norm(mix(t.S)); ll = L * R.uniform(.72, 1.12) * g ** .3 * (.45 + .55 * float((m[a] * w).sum())); s = norm(s + no * ab + R.normal(0, .13, 3)); quer = norm(np.cross(s, no) + no * R.normal(0, .45)); br = B * R.uniform(.8, 1.2) * .5; k = R.integers(4); gew = mix(t.W); uv = mix(t.U)
                for j, x in enumerate((0, .5, 1)): m_ = q - no * .003 + s * ll * x + V(0, -1, 0) * ll * haeng * x * x * .6 + no * ll * .05 * math.sin(3.1 * x); nn = norm(no + s * .25); aus['P'] += [m_ - quer * br * (1 - .25 * x), m_ + quer * br * (1 - .25 * x)]; aus['N'] += [nn, nn]; aus['U'] += [(k * .25 + .004, 1 - x), (k * .25 + .246, 1 - x)]; aus['U1'] += [uv, uv]; aus['W'] += [gew, gew]
                aus['F'] += [(n, n + 1, n + 3), (n, n + 3, n + 2), (n + 2, n + 3, n + 5), (n + 2, n + 5, n + 4)]; n += 6
    aus = {k: np.array(v) for k, v in aus.items()}; aus['P'][:, 1] = np.maximum(aus['P'][:, 1], .012); print('  Locken', len(aus['F']) // 4, flush=True); return aus


def rute_boden(h, basis, kipp):
    """Rute, die im Sitzen und Liegen am Boden ausläuft: Winkel je Knochen, angehoben ist positiv"""
    R = h.rute; aus, y, summe = [], basis, 0
    for i in range(5):
        a, b = R[i * 3], R[i * 3 + 3]; L = float(np.linalg.norm(b - a)); ruhe = math.degrees(math.asin((b[1] - a[1]) / L)); tief = max(-1, min(1, (h.r['rutedick'] + .008 - y) / L)); soll = max(-58, math.degrees(math.asin(tief))); y += L * math.sin(math.radians(soll)); w = soll - ruhe - kipp - summe; aus.append([round(w, 1), 0, 0]); summe += w
    return aus


def posen(h, n):
    """Sitzen und Liegen aus der Geometrie: Winkel so, dass Ferse, Ellbogen und Pfoten genau auf dem Boden liegen. Winkel gegenüber der Ruhelage, nach hinten positiv"""
    J, H = h.J, h.H; ph = lambda a, b: math.atan2(b[2] - a[2], a[1] - b[1]); ln = lambda a, b: math.hypot(a[1] - b[1], a[2] - b[2]); g = math.degrees; rad = J['bug'][2] - J['huefte'][2]; P = n.P[(n.A == 0) & (n.o.rumpf > .85)]; bauch_v = P[P[:, 2] > J['ellbogen'][2] - .05 * H][:, 1].min(); bauch_h = P[P[:, 2] < J['huefte'][2] + .25 * H][:, 1].min(); hz = [J[k] for k in ('huefte', 'knie', 'sprung', 'hballen')]; vz = [J[k] for k in ('bug', 'ellbogen', 'hand', 'vballen')]
    def hinten(tief, kipp, vor):
        """Ferse flach am Boden: Knie über zwei Kreise, Knie zeigt nach vorn"""
        hy = hz[0][1] - tief; fer = np.array([.022 * h.b + .008, vor]); a, b = ln(hz[0], hz[1]), ln(hz[1], hz[2]); d = np.array([hy, 0]) - fer; D = float(np.linalg.norm(d)); D2 = min(max(D, abs(a - b) * 1.03), (a + b) * .995); c = (D2 * D2 + b * b - a * a) / (2 * D2 * b); w = math.acos(max(-1, min(1, c))); dr = d / D; kn = fer + b * np.array([dr[0] * math.cos(w) - dr[1] * math.sin(w), dr[1] * math.cos(w) + dr[0] * math.sin(w)])
        f = [math.atan2(kn[1], hy - kn[0]), math.atan2(fer[1] - kn[1], kn[0] - fer[0]), math.radians(86)]; return [0] + [round(g(ph(hz[i], hz[i + 1]) - f[i]) - kipp, 1) for i in range(3)] + [round(-kipp, 1)]
    ts = hz[0][1] - (.33 if h.r['lang'] < 1.5 else .44) * H; ks = g(math.atan2(-ts, rad)); tv = min(bauch_v - .012, vz[1][1] - .035) ; tl = min(bauch_h - .014, hz[0][1] - .20 * H); kl = g(math.atan2(tv - tl, rad)); ey = vz[0][1] - tv; oa = ln(vz[0], vz[1]); f0 = -math.acos(max(-1, min(1, (ey - .038 * h.b) / oa))); ell = ey - oa * math.cos(f0); ua = ln(vz[1], vz[2]); f1 = math.pi / 2 - math.asin(max(-.5, min(.5, (ell - .030 * h.b) / ua)))
    h.rute_sitz = rute_boden(h, h.rute[0][1] - ts - math.sin(math.radians(-ks)) * (hz[0][2] - h.rute[0][2]), ks); h.rute_lieg = rute_boden(h, h.rute[0][1] - tl, kl)
    return dict(Sitzen=dict(tief=[0, round(ts, 3)], hinten=hinten(ts, ks, .02 * H), spreiz=[0, 9], hals=[0, 2, 5], dauer=1.0), Liegen=dict(tief=[round(tv, 3), round(tl, 3)], vorn=[0, round(g(ph(vz[0], vz[1]) - f0) - kl, 1), round(g(ph(vz[1], vz[2]) - f1) - kl, 1), round(g(ph(vz[2], vz[3]) - math.radians(92)) - kl, 1), round(-kl, 1)], hinten=hinten(tl, kl, -.02 * H), spreiz=[3, 13], hals=[-10, -6, 8], dauer=1.8))


def schreib(pfad, h, id, B, st, lmax, hb, dichte, varianten, lo):
    H = h.H; g = H / .6; w = math.sqrt(g); n = st['nah']; r = lambda x, k=3: round(float(x), k); kurz = id == 'dackel'; P = n.P + n.N * (n.l * .7)[:, None]; ohren = (n.A == 3) | (n.A == 4); kopf = max(P[~ohren & (n.o.kopf > .5), 1]); hoch = P[:, 1].max()
    zehe = lambda j, z: [r(h.J[j][0]), 0, r(h.J[j][2] + z * h.b)]; haenge = h.r['ohr'].startswith(('haenge', 'kipp')); rute = h.r['rute']; bk = (.80 if kurz else 1)
    ohrkette = lambda L, s: dict(knochen=['Ohr' + L, 'Ohr' + L + '1'], weich=.75, schwing=dict(winkel=[2, 0, 3 * s], takt=.35, welle=.6), zucken=dict(winkel=[0, 0, 10 * s], alle=9, dauer=.3)) if haenge else dict(knochen=['Ohr' + L], weich=.12, schwing=dict(winkel=[2, 3, 0], takt=.18), zucken=dict(winkel=[0, 26 * s, 6 * s], alle=5, dauer=.32), bei=dict(Galopp=[[-34, 0, 0]], Liegen=[[-6, 10 * s, 0]]))
    wedel = {'golden': (3, 17), 'schaefer': (2, 7), 'husky': (2, 8), 'jack': (3, 13), 'dackel': (3, 12), 'misch': (3, 12)}[id]
    po = posen(h, n); tief = rute in ('haenge', 'saebel_hoch'); ruhe = {'golden': [-16, -10, -2, 5, 8], 'schaefer': [0, 0, 0, 0, 0], 'dackel': [-6, -4, 0, 4, 6]}.get(id, [0] * 5); steht = lambda *w: [[x, 0, 0] for x in w]
    trab = {'golden': steht(0, 0, 2, 4, 6), 'schaefer': steht(22, 6, 6, 8, 8), 'dackel': steht(8, 0, 2, 4, 4)}.get(id, steht(*ruhe)); galopp = {'golden': steht(8, 0, 0, 2, 2), 'schaefer': steht(38, 10, 6, 4, 4), 'dackel': steht(10, 0, 0, 0, 0), 'jack': steht(-20, -6, -4, 0, 0)}.get(id, steht(-22, -14, -12, -8, -6))
    gang = dict(gaenge=dict(
        Schritt=dict(ab=0, v=r(1.25 * w), takt=r((1.35 if not kurz else 1.75) / w), stand=.62, versatz=[0, .23, .5, .73], hub=[r(.060 * g * bk), r(.050 * g * bk)], beuge=[34, 22], rumpf=dict(hub=r(.007 * g), nick=.8, roll=2.0, gier=2.2, ruecken=1.2, mal=2), hals=2.5),
        Trab=dict(ab=r(2.0 * w * bk), v=r(3.0 * w * bk), takt=r((2.15 if not kurz else 2.6) / w), stand=.42, versatz=[0, .5, .5, 0], hub=[r(.085 * g * bk), r(.070 * g * bk)], beuge=[52, 36], rumpf=dict(hub=r(.018 * g), nick=.8, roll=1.2, gier=1.6, ruecken=1, mal=2), hals=1.2),
        Galopp=dict(ab=r(4.7 * w * bk), v=r(8.0 * w * bk), takt=r((2.5 if not kurz else 3.0) / w), stand=.27, versatz=[0, .44, .11, .55], hub=[r(.13 * g * bk), r(.12 * g * bk)], beuge=[70, 52], rumpf=dict(hub=r(.045 * g), nick=6, roll=1.5, gier=1.5, ruecken=12, mal=1), hals=6)),
        vmax={'golden': 12, 'schaefer': 13, 'husky': 12.5, 'jack': 10.5, 'dackel': 7, 'misch': 12}[id], taktMax=r(3.3 / w), weite=1.0, standMin=.075,
        hals=dict(Schnuppern=dict(winkel=[40, 34, 18], maul=.025, tief=r(.06 * g)), senken=dict(winkel=[22, 16, -20]), umsehen=48),
        posen=po,
        ketten=[dict(knochen=['Schwanz%d' % i for i in range(1, 6)], weich=.45 if rute != 'hoch' else .15, ruhe=steht(*ruhe), schwing=dict(winkel=[wedel[0] * .3, wedel[1] * .55, 0], takt=1.7 if id != 'schaefer' else .9, welle=.55), bei=dict(Trab=trab, Galopp=galopp, **(dict(Sitzen=h.rute_sitz, Liegen=h.rute_lieg) if tief else {}))), ohrkette('L', 1), ohrkette('R', -1)],
        maul=[0, r((h.nase - h.ku * h.naser[1])[1]), r(h.nase[2])], spitze=dict(vorn=zehe('vballen', .058), hinten=zehe('hballen', .054)), musse=dict(Stehen=4, Umsehen=3, Schnuppern=2.2))
    kn = 'Hals2' if np.linalg.norm(hb['mitte'] - B['Hals2'][0]) < np.linalg.norm(hb['mitte'] - B['Hals1'][0]) else 'Hals1'; tri = lambda k: len(st[k].F)
    plan = dict(art='hund_' + id, name=h.r['name'], glb=f'hund_{id}.glb', masse=dict(breite=r(2 * (np.abs(P[:, 0]).max())), laenge=r(P[:, 2].max() - P[:, 2].min()), hoehe=r(hoch), schulter=r(H), kopf=r(kopf), hoeheGesenkt=r(H * 1.08)), stufen=[tri('nah'), tri('mittel'), tri('fern')],
                varianten=[dict(id=a, name=b, farbe=f'hund_{id}-{a}.webp') for a, b in varianten], texturen=dict(normal=f'hund_{id}-normal.webp', orm=f'hund_{id}-orm.webp', **(dict(locken='hund-locken.webp') if lo else {})), halb=True,
                fell=dict(laenge=lmax, dichte=r(1 / (52 * (.0021 if H > .4 else .0016) * dichte), 1), schichten=[12, 22] if lmax > .02 else [5, 8], schwer=.18, wolle={'golden': .35, 'schaefer': .30, 'husky': .40, 'misch': .55}.get(id, .10)), gang=gang, gaenge={k: dict(dauer=r(1 / v['takt']), v=v['v']) for k, v in gang['gaenge'].items()},
                anker=dict(halsband=dict(knochen=kn, versatz=[r(x, 4) for x in hb['ring'] - B[kn][0]])), zubehoer=dict(halsband='Halsband'), quellen=['Eigene Arbeit: Form, Fell und Farben berechnet mit scripts/blender/hund.py (Blender 4.5), ohne fremde Vorlagen'])
    json.dump(plan, open(pfad, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
