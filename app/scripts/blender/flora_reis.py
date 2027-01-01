# Pflanzen der 3D-Welt: Reiser. Ein Reis ist ein Aststück von rund einem Meter mit sechs bis zwölf Zweigkarten, alle Blätter in wahrer Größe.
# Der Baum merkt sich nur, wo welches Reis sitzt (rund 1200 Plätze). Daraus entstehen beide Stufen: nah wird jedes Reis zu seinen Zweigkarten entfaltet,
# mittel ist jedes Reis eine einzige Karte mit dem Bild genau dieses Reises. So stimmen Umriss, Farbe und Dichte beider Stufen überein.
import math, random
import numpy as np
from mathutils import Matrix, Vector
import flora_lib as F, flora_wuchs as G

def rahmen(p, d, n, k=1.):
    """Matrix aus Ort, Längsrichtung und Oberseite: x quer, y längs, z oben"""
    d = d.normalized(); n = (n - d * n.dot(d)).normalized(); x = d.cross(n); return Matrix(((x.x * k, d.x * k, n.x * k, p.x), (x.y * k, d.y * k, n.y * k, p.y), (x.z * k, d.z * k, n.z * k, p.z), (0, 0, 0, 1)))

def reis(sp, seed):
    """Bauplan eines Reises, Fuß im Ursprung, Spitze nach +y, Oberseite +z. sp: L Länge, zweige Namen der Zweigkarten, seiten Zahl der Seitenstiele, winkel, ratio und fade ihrer Länge, abstand der Zweige am Stiel in Metern,
    zw Winkel der Zweige zum Stiel, size Größenfaktor, streu wie stark die Zweige aus der Fläche kippen (Grad), haeng wie weit das Reis durchhängt, fall Zweige hängen herab (0 bis 1), rund 1 = Zweige rundum statt flach"""
    r = random.Random(seed); teile = []; holz = F.Mesh(); L = sp['L']; wc = sp.get('stemcol', (.16, .11, .07)); Z = Vector((0, 0, 1))
    def put(p, d, k=1.):
        s = math.radians(sp.get('streu', 14)); d = (d - Z * sp.get('fall', 0) * r.uniform(.6, 1.4) + Vector((r.gauss(0, s), r.gauss(0, s), r.gauss(0, s))) * .6).normalized(); up = Z if not sp.get('rund') else Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, 1)))
        n = up + Vector((r.gauss(0, s), r.gauss(0, s), r.gauss(0, s))); n = n - d * n.dot(d)
        if n.length < .1: n = Vector((0, 1, 0)) - d * d.y
        teile.append(dict(z=r.choice(sp['zweige']), p=p.copy(), d=d, n=n.normalized(), k=k * r.uniform(*sp.get('size', (.85, 1.12)))))
    def stiel(p0, a, length, r0, depth):
        n = max(3, int(length / .1)); pts = [p0.copy()]; bend = r.uniform(-1, 1) * sp.get('bogen', .22) / n
        for i in range(n): a += bend + r.uniform(-.05, .05); t = (i + 1) / n; pts.append(pts[-1] + Vector((math.sin(a), math.cos(a), -sp.get('haeng', .1) * t * 2 + r.uniform(-.03, .03))).normalized() * (length / n))
        holz.tube([tuple(p) for p in pts], [max(.0022, r0 * (1 - .72 * i / n)) for i in range(n + 1)], 5, wc)
        def at(t): f = min(.9999, t) * n; i = int(f); return pts[i].lerp(pts[i + 1], f - i), (pts[i + 1] - pts[i]).normalized()
        t = sp.get('ab', .3) if depth == 0 else .35; sg = r.choice((-1, 1)); st = sp.get('abstand', .28) / length
        t += st * r.uniform(.1, .6)
        while t < .93:
            p, d = at(t); sg = -sg; w = sg * math.radians(sp.get('zw', 46) + r.uniform(-9, 9))
            if sp.get('rund'): q = d.orthogonal().normalized(); q = Matrix.Rotation(r.uniform(0, math.tau), 3, d) @ q; put(p, d * math.cos(w) + q * abs(math.sin(w)), 1 - .15 * t)
            else: put(p, Vector((d.x * math.cos(w) + d.y * math.sin(w), d.y * math.cos(w) - d.x * math.sin(w), d.z)), 1 - .15 * t)
            t += st * r.uniform(.8, 1.2)
        p, d = at(1); put(p - d * .03, d)
        if depth == 0:
            m = sp.get('seiten', 4); off = r.choice((0, 1))
            for i in range(m):
                t = sp.get('t0', .16) + .66 * (i + r.uniform(.25, .75)) / m; p, d = at(t); s2 = 1 if (i + off) % 2 else -1; stiel(p, math.atan2(d.x, d.y) + s2 * math.radians(sp.get('winkel', 48) + r.uniform(-7, 7)), length * sp.get('ratio', .55) * (1 - sp.get('fade', .5) * t) * r.uniform(.85, 1.12), r0 * .6, 1)
    stiel(Vector((0, 0, 0)), 0., L, sp.get('stemr', .008), 0); return dict(teile=teile, holz=holz)

def faecher(sp, seed):
    """Dichter flacher Fächer: die Zweige gehen von einer Mitte aus, ihre Spitzen liegen auf einem rundlichen Umriss. Der Rand besteht so aus einzelnen Blättern, ohne lange Zacken und Lücken, und die Mitte ist dicht und etwas dunkler.
    L Länge, breit Breite als Anteil der Länge, zahl Zweige am Rand, mitte Zweige in der Mitte, zweigl Länge der Zweige, offen halber Winkel des Fächers (Grad), woelb wie weit die Ränder hängen, streu Kippen der Zweige. einzel: nur ein einziger Zweig (kleines Reis für den Kronenrand)"""
    r = random.Random(seed); teile = []; holz = F.Mesh(); L = sp['L']; Z = Vector((0, 0, 1))
    if sp.get('einzel'): return dict(teile=[dict(z=sp['zweige'][0], p=Vector((0, 0, 0)), d=Vector((0, 1, 0)), n=Z, k=1., ao=1.)], holz=holz)
    wc = sp.get('stemcol', (.16, .11, .07)); B = sp.get('breit', .92) * L / 2; zl = sp.get('zweigl', .58); wo = sp.get('woelb', .12); s_ = math.radians(sp.get('streu', 14)); m = sp.get('zahl', 10); off = math.radians(sp.get('offen', 145)); M = Vector((r.uniform(-.04, .04), L - B * 1.02, 0)); ph = [r.uniform(0, 6.3) for _ in range(2)]
    holz.tube([(0, 0, 0), tuple(M * .5 + Vector((r.uniform(-.03, .03), 0, 0))), tuple(M)], [sp.get('stemr', .008), .0065, .005], 5, wc)
    def put(q, d, k, ao, z=None):
        n = Z + Vector((q.x / B * wo * 1.6, (q.y - M.y) / B * wo * 1.6, 0)) + Vector((r.gauss(0, s_), r.gauss(0, s_), 0)); n = (n - d * n.dot(d)).normalized(); teile.append(dict(z=z or r.choice(sp['zweige']), p=q, d=d, n=n, k=k, ao=ao))
    for i in range(m):
        f = -off + 2 * off * (i + .5 + r.uniform(-.16, .16)) / m; rad = B * (1 + .05 * math.sin(2 * f + ph[0]) + .04 * math.sin(3 * f + ph[1])) * r.uniform(.97, 1.04); e = Vector((math.sin(f), math.cos(f), 0)); spitze = M + e * rad - Z * wo * L * .5 * (.6 + .4 * r.random()); w = f * .93 + r.gauss(0, .12); d = Vector((math.sin(w), math.cos(w), -wo * .9 + r.gauss(0, .06))).normalized(); k = r.uniform(*sp.get('size', (.94, 1.08))); q = spitze - d * zl * k; q.z += r.uniform(-.02, .02); put(q, d, k, r.uniform(.9, 1.))
        a = M * r.uniform(.72, 1.) if abs(f) > 1.2 else M + e * .04
        if (q - a).length > .03: holz.tube([tuple(a), tuple(a.lerp(q, .5) + Vector((0, .02, 0))), tuple(q)], [.0036, .003, .0022], 4, wc)
    for i in range(sp.get('mitte', 2)): f = r.uniform(-1.2, 1.2) + (i - .5) * 1.4; d = Vector((math.sin(f), math.cos(f), r.uniform(-.1, .15))).normalized(); put(M - d * zl * r.uniform(.35, .5) + Z * r.uniform(-.05, .04), d, r.uniform(.9, 1.05), r.uniform(.68, .8))
    return dict(teile=teile, holz=holz)

def ballen(sp, seed):
    """Laubballen, wie man ihn von außen an der Krone sieht: x quer, y nach oben, z nach außen. Der Ast kommt unten in der Mitte an (Ursprung) und läuft hinter dem Laub nach oben, zu jedem Zweig geht ein Seitenstiel. Die Zweige stehen in Reihen wie Schindeln: oben aufgerichtet, unten hängend, jeder mit der Oberseite schräg zum Himmel.
    breit und hoch Maße (m), reihen Zahl der Reihen, raster Abstand in der Reihe (m), zweigl Länge der Zweige, streu Kippen der Zweige (Grad), tief Wölbung nach außen (m), haeng Hängen (0 bis 1)"""
    r = random.Random(seed); teile = []; holz = F.Mesh(); W, Ho = sp['breit'], sp['hoch']; nr = sp.get('reihen', 4); s_ = math.radians(sp.get('streu', 20)); T = sp.get('tief', .22); hg = sp.get('haeng', .3); wc = sp.get('stemcol', (.16, .11, .07)); auf = .36 * Ho; kr = r.uniform(-.1, .1)
    achse = lambda y: Vector((kr * math.sin(max(0., y) / Ho * 3.), y, -.07 + .05 * max(0., y) / Ho)); pts = [achse(Ho * .66 * i / 7) for i in range(8)]; holz.tube([tuple(p) for p in pts], [.0085 * (1 - .72 * i / 7) for i in range(8)], 5, wc)
    for j in range(nr):
        v = (j + .5) / nr * 2 - 1; half = W / 2 * math.sqrt(1 - (v * .8) ** 2); m = max(2, round(half * 2 / sp.get('raster', .38))); ver = r.uniform(-.3, .3)
        for i in range(m):
            u = ((i + .5 + ver) / m * 2 - 1) * .8 + r.uniform(-.07, .07); zu = 1 - .27 / max(.5, W / 2); x = u * half * zu; y = auf + v * Ho / 2 * (zu - .02) + .1 + r.uniform(-.06, .06); z = T * (1 - u * u * .8 - v * v * .7) - .12 + r.uniform(-.06, .06)
            d = Vector((u * .62 + r.gauss(0, .26), .06 - hg + .42 * v + r.gauss(0, .14), .62 + r.gauss(0, .12))).normalized(); n = Vector((u * .3, .62, .85)) + Vector((r.gauss(0, s_), r.gauss(0, s_), r.gauss(0, s_))); n = (n - d * n.dot(d)).normalized(); k = r.uniform(*sp.get('size', (.88, 1.1)))
            teile.append(dict(z=r.choice(sp['zweige']), p=Vector((x, y, z)), d=d, n=n, k=k, ao=(.8 + .1 * v) * r.uniform(.86, 1.12))); b = Vector((x, y, -.05)); a = achse(min(Ho * .64, max(.03, y - abs(x) * r.uniform(.55, .9)))); holz.tube([tuple(a), tuple(a.lerp(b, .5) + Vector((x * .06, abs(x) * .06, 0))), tuple(b)], [.0042, .0033, .0022], 4, wc)
    return dict(teile=teile, holz=holz)

def strang(sp, seed):
    """Hängende Strähnen (Birke, Eukalyptus, Bambus): mehrere lange dünne Triebe aus einer Stelle, jeder aus zwei oder drei Zweigen hintereinander. y zeigt nach unten, so hängt der Baum das Reis auf. L Länge, strang Zahl der Triebe, zweigl Länge der Zweige"""
    r = random.Random(seed); teile = []; holz = F.Mesh(); L = sp['L']; zl = sp['zweigl']; n = sp['strang']; wc = sp.get('stemcol', (.16, .11, .07))
    for i in range(n):
        x1 = ((i + r.uniform(.3, .7)) / n - .5) * L * .6; z1 = r.uniform(-.16, .16) * L; ln = L * r.uniform(.68, 1.); weg = lambda t: Vector((x1 * t ** .55, ln * t, z1 * t ** .55)); holz.tube([tuple(weg(t)) for t in (0, .1, .3, .6, .95)], [.0042, .0036, .003, .0022, .0014], 4, wc); m = max(2, round(ln / (zl * .62)))
        for j in range(m): t = max(0., (ln - zl * .96) / ln) * (j + r.uniform(-.12, .12)) / (m - 1) + .02; t = max(.02, t); d = (weg(min(1., t + .3)) - weg(t)).normalized(); d = (d + Vector((r.gauss(0, .13), 0, r.gauss(0, .13)))).normalized(); q = Vector((r.gauss(0, .7), r.gauss(0, .2), 1)); teile.append(dict(z=r.choice(sp['zweige']), p=weg(t), d=d, n=(q - d * q.dot(d)).normalized(), k=r.uniform(.85, 1.08), ao=r.uniform(.8, 1.)))
    return dict(teile=teile, holz=holz)

def kamm(sp, seed):
    """Aststück eines Nadelbaums: y den Ast entlang, z nach oben. Beidseits der Achse sitzen Zweige, die nach vorn zeigen und je nach fall wie ein Vorhang herabhängen (Fichte) oder flach liegen (Tanne).
    L Länge, zahl der Zweige, winkel zur Achse (Grad), fall Hängen (0 flach bis 1,5 fast senkrecht), zweigl Länge der Zweige, fade wie viel kürzer sie zur Spitze hin werden, streu Kippen (Grad), oben Zahl der Zweige, die schräg auf dem Ast liegen und ihn von oben und von der Seite verdecken"""
    r = random.Random(seed); teile = []; holz = F.Mesh(); L = sp['L']; zl = sp.get('zweigl', .42); m = sp['zahl']; fall = sp.get('fall', .8); s_ = math.radians(sp.get('streu', 12)); wc = sp.get('stemcol', (.2, .13, .08)); kr = r.uniform(-.06, .06); auf = sp.get('auf', .06); La = L - zl * .72
    achse = lambda t: Vector((kr * math.sin(t * 3) * L, La * t, auf * L * (t * t - .35 * math.sin(t * math.pi)))); pts = [achse(i / 6) for i in range(7)]; r0 = sp.get('stemr', .009); holz.tube([tuple(p) for p in pts], [r0 * (1 - .7 * i / 6) for i in range(7)], 5, wc)
    for i in range(m):
        t = min(1., (i + r.uniform(.1, .9)) / m); sg = 1 if i % 2 else -1; w = math.radians(sp.get('winkel', 52) + r.gauss(0, 9)) * (1 - .35 * t); k = (1 - sp.get('fade', .35) * t) * r.uniform(*sp.get('size', (.85, 1.1))); f = fall * r.uniform(.55, 1.35) * (1 - .45 * t)
        d = Vector((sg * math.sin(w), math.cos(w), -f)).normalized(); n = Vector((sg * .55 * min(1., f + .15), .1, 1)) + Vector((r.gauss(0, s_), r.gauss(0, s_), r.gauss(0, s_))); n = (n - d * n.dot(d)).normalized(); teile.append(dict(z=r.choice(sp['zweige']), p=achse(t * .94), d=d, n=n, k=k, ao=(.72 + .28 * t) * r.uniform(.85, 1.1)))
    for i in range(sp.get('oben', 0)): t = .84 * (i + r.uniform(.2, .6)) / sp['oben']; d = (achse(min(1., t + .2)) - achse(t) + Vector((r.gauss(0, .035), 0, .05))).normalized(); q = Vector(((1 if i % 2 else -1) * r.uniform(.5, 1.1), 0, 1)); teile.append(dict(z=r.choice(sp['zweige']), p=achse(t) + Vector((0, 0, .012)), d=d, n=(q - d * q.dot(d)).normalized(), k=r.uniform(.8, 1.), ao=1.))
    d = (achse(1.) - achse(.85)).normalized(); teile.append(dict(z=r.choice(sp['zweige']), p=achse(.97), d=d, n=Vector((r.gauss(0, .2), 0, 1)).normalized(), k=r.uniform(.9, 1.05), ao=1.)); return dict(teile=teile, holz=holz)

def drehen(N, M):
    """Netze eines Reises gedreht: für die Aufnahme von der Seite"""
    f = lambda m: F.Mesh().join(m, M); return dict(laub=[(f(m), src) for m, src in N['laub']], drawn=f(N['drawn']), wood=f(N['wood']))
SEITE = Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))  # quer im Bild ist unten am Reis, längs bleibt längs

def netze(R, zweige):
    """Alle Zweige eines Reises als ein großes Netz mit echten Blättern, für die Aufnahme der mittleren Karte"""
    laub = {}; dr = F.Mesh(); wo = F.Mesh().join(R['holz'])
    for t in R['teile']:
        z = zweige[t['z']]; M = rahmen(t['p'], t['d'], t['n'], t['k'])
        if z['leaves'].v: laub.setdefault(id(z['src']), (F.Mesh(), z['src']))[0].join(z['leaves'], M, t['ao'])
        dr.join(z['drawn'], M, t['ao']); wo.join(z['wood'], M)
    return dict(laub=list(laub.values()), drawn=dr, wood=wo)

# ---------------------------------------------------------------- Licht in der Krone
_D = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e, m in ((-.7, 5), (-.15, 8), (.35, 9), (.85, 7), (1.45, 2)) for a in (math.tau * (i + e) / m for i in range(m))]
_W = np.array([(.3 + .7 * d.z) if d.z > 0 else .18 for d in _D], np.float32)
def licht(places, reiser, H, extra=(), dicht=1.):
    """Wie viel Himmel jeder Platz sieht: Strahlen durch ein Gitter mit der Laubdichte. Setzt je Platz ao (0 bis 1) und aus (Richtung, aus der das meiste Licht kommt). extra: Punkte am Holz, dafür nur ao als Liste"""
    P = np.array([tuple(c['p'] + c['d'] * reiser[c['id']]['L'] * c['k'] * reiser[c['id']].get('mitte', .45)) for c in places], np.float32); A = np.array([reiser[c['id']]['flaeche'] * c['k'] ** 2 for c in places], np.float32); g = max(.25, H / 36)
    lo = P.min(0) - g * 2; n = np.ceil((P.max(0) + g * 2 - lo) / g).astype(int) + 1; V = np.zeros(n, np.float32); q = (P - lo) / g; b = np.floor(q - .5).astype(int); f = q - .5 - b
    for i in range(8): o = np.array([i & 1, i >> 1 & 1, i >> 2]); w = np.prod(np.where(o, f, 1 - f), 1); k = b + o; np.add.at(V, (k[:, 0], k[:, 1], k[:, 2]), A * w)
    V /= g ** 3; dirs = np.array([tuple(d) for d in _D], np.float32); X = np.array([tuple(p) for p in extra], np.float32).reshape(-1, 3)
    def frei(Q):
        T = np.zeros((len(Q), len(dirs)), np.float32); s = g * .7
        while s < min(H, 14.):
            pp = Q[:, None] + dirs[None] * s; ii = np.floor((pp - lo) / g).astype(int); ok = np.all((ii >= 0) & (ii < n), -1); ii = np.clip(ii, 0, n - 1); st = g * (1 if s < 4 * g else 2); T += np.where(ok, V[ii[..., 0], ii[..., 1], ii[..., 2]], 0) * st * .5 * dicht; s += st
        return np.exp(-T)
    tr = frei(P); ao = (tr * _W).sum(1) / _W.sum(); au = (tr[..., None] * _W[None, :, None] * dirs[None]).sum(1); au /= np.maximum(1e-4, np.linalg.norm(au, axis=1, keepdims=True))
    for c, a, u, t in zip(places, ao, au, np.sort(tr, 1)): c['ao'] = float(a); c['aus'] = Vector(u.tolist()); c['offen'] = float(t[-3])  # offen: so frei liegt die drittbeste Blickrichtung
    return (frei(X) * _W).sum(1) / _W.sum() if len(X) else []

# ---------------------------------------------------------------- Entfalten (dieselbe Rechnung macht src/welt/flora.ts im Browser)
def entfalten(places, reiser, karten, lod, mix=.8):
    """Netz der Blätter. lod 0: Zweigkarten, 1: je Reis eine Karte. karten: Name → Karte im passenden Bild"""
    g = G.Geo()
    def karte(cd, M, k, aus, ao, falte):
        x0, x1, y0, y1 = cd['r']; u0, v0, u1, v1 = cd['uv']; N = Vector((M[0][2], M[1][2], M[2][2])).normalized(); N = -N if N.dot(aus) < 0 else N; nn = (N * (1 - mix) + aus * mix).normalized(); um = u0 + (u1 - u0) * (0 - x0) / (x1 - x0); ix = []
        for y, v in ((y0, v0), (y1, v1)):
            for x, u in ((x0, u0), (0., um), (x1, u1)): p = M @ Vector((x, y, -falte * (abs(x) + max(0., y) * .35))); ix.append(g.add(p, nn, (u, v), (0, 0, 0, min(1., ao * (.8 if y < (y0 + y1) / 2 else 1.1)))))
        a = ix[0]; g.f += [(a, a + 1, a + 4), (a, a + 4, a + 3), (a + 1, a + 2, a + 5), (a + 1, a + 5, a + 4)]
    for c in places:
        M = rahmen(c['p'], c['d'], c['n'], c['k']); R = reiser[c['id']]
        if lod: karte(karten[c['id']], M, c['k'], c['aus'], c['ao'], .22); continue
        if R.get('stiel'): karte(karten[R['stiel']], M, c['k'], c['aus'], c['ao'] * .8, 0.)
        for t in R['teile']: karte(karten[t['z']], M @ rahmen(t['p'], t['d'], t['n'], t['k']), c['k'] * t['k'], c['aus'], min(1., c['ao'] * t['ao']), .16)
    return g
