# Alte Städte und Dörfer Ostasiens, vier eigenständige Bausätze:
#   ostasien_hutong    Peking, Xi'an: grauer Ziegel, rote Tore mit Klopfern und Spruchpaaren, Steintrommeln, bemalte Balken, Läden mit goldener Tafel
#   ostasien_jiangnan  Suzhou, Hangzhou, Huizhou: weiße Wände, schwarze Ziegel, abgetreppte Pferdekopfgiebel, Maßwerkfenster, Holzläden
#   ostasien_jiufen    Jiufen und Taiwans Bergorte: dunkle Holzfronten der Teehäuser, rote Laternen, Bruchstein, schwarze Teerpappdächer
#   ostasien_hanok     Seoul (Bukchon), Jeonju: Steinsockel, weißer Putz zwischen Holzrahmen, Papiergitter, geschwungene Giwa-Dächer mit weißen Ziegelstirnen
# Aufruf: OSTASIEN=hutong blender -b --factory-startup -P ostasien_alt.py -- <Texturensammlung> <Ausgabeordner> [Vorschau.png]
# Umgebung: OSTASIEN_ROH=1 nur Vorschau und Bilanz, RAMPE_SCHNELL=1 halbe Auflösung, OSTASIEN_BOGEN=1 nur den Schilderbogen, OSTASIEN_DACH=1 Dachkachel neu
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_hilfen as oh
from ostasien_hilfen import *
from rampe import argumente
from ostasien_auslagen import lin as L_

a = argumente()
WAS = os.environ.get('OSTASIEN', 'hutong')
PNG = a[2] if len(a) > 2 else None
HE, BW = 3.2, 3.0            # Entwurfsmaß eines Erdgeschossfeldes
GOLD = '#d9ad4c'


def satz(*x, **k):
    global K, druck
    K = oh.beginne(*x, **k)
    druck = oh.druck
    return K


def loch(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, h)


def grundstoffe():
    """Kleinteile, die jeder Satz braucht"""
    K.eisen('eisen')
    K.farbton('dunkel', (.045, .042, .038), rau=.9, schmutz=0, var=.3, dichte=.25)
    K.farbton('daemmer', (.13, .115, .095), rau=.9, schmutz=.3, var=.2, dichte=.3)      # Flur hinter offenen Türen
    K.farbton('metall', (.42, .42, .40), rau=.45, schmutz=.5, var=.1)
    K.farbton('klima', (.62, .61, .57), rau=.5, schmutz=.55, var=.05)
    K.farbton('luefter', (.07, .075, .08), rau=.5, schmutz=.2, var=.1)
    K.farbton('messing', (.42, .27, .07), rau=.32, schmutz=.35, var=.15)
    K.farbton('gold', (.62, .38, .07), rau=.35, schmutz=.25, var=.1)
    K.farbton('quaste', (.55, .30, .03), rau=.9, schmutz=.2, var=.15)
    K.farbton('ton', (.17, .085, .05), rau=.6, schmutz=.5, var=.2)
    K.farbton('topfblau', (.05, .09, .17), rau=.2, schmutz=.4, var=.2)
    blattwerk('blatt', (.045, .105, .028))
    blattwerk('blatt_h', (.085, .15, .04))
    K.farbton('blatt_d', (.012, .025, .010), rau=.8, schmutz=0, var=.2, dichte=.3)
    K.glas('glas', vorhang=.35)


def lampion(name='laterne_r', farbe=(.52, .022, .014), feld=None):
    """Rote Seide über Rippen: an den Rippen dunkler, in der Mitte von innen heller"""
    k = K._neu(name, None, 1.)
    w = k.math('ARCTAN2', k.x, k.z)
    rip = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.mal(k.plus(w, 9.), 12 / math.pi)), .5)), .30, .5, 1., .55)
    c = k.farbmal(farbe, k.vek(rip, rip, rip))
    c, r, nrm = K._altern(k, c, .55, .25, .05, .08, 0, (.10, .03, .02), 0, 0, None)
    k.fertig(c, r, k.relief(k.mal(rip, .003), 1., 1., nrm))
    return name


def pflanzen(an, anteil=.18, z=.46):
    b = K.teil('anbau_topf', 'anbau', platz='mitte', an=an, hoehe=0, anteil=anteil)
    b.dreh([(.095, 0), (.13, .20), (.142, .205), (.142, .235), (.12, .235), (.115, .20), (0, .20)], -.20, z, 8, 'ton')
    for i in range(11):
        langblatt(b, -.20 + .04 * math.sin(i * 2.4), .20, z + .04 * math.cos(i * 2.4), i * 2.4, (.44, .56, .36)[i % 3], .06, (.55, .30, .80)[i % 3], 'blatt', 'lang%d' % (i % 3))
    b.dreh([(.12, 0), (.165, .10), (.175, .25), (.16, .30), (.15, .28), (0, .28)], .20, z, 9, 'topfblau')
    strauch(b, .20, .52, z, .20, 38, 'blatt_h', 3, 1.1)
    return b


def kopfsaeule(b, s, r, y0, y1, z, mat, w=BW / 2):
    """Halbe Säule am Feldrand; das Nachbarfeld bringt die andere Hälfte, am Hausende schließt eine schmale Fläche"""
    x = s * w
    saeule(b, x, r, y0, y1, z, mat, 6, *((-100, 0) if s > 0 else (0, 100)), key='hs%d' % s)
    seite(b, x - s * .002, y0, y1, z - .02, z + r, mat, s, 'hsd%d' % s)


def ladenholz(b, art, xa, xb, y0, y1, z, mat, tuer='m', bruest=.55, tb=1.0, fuellung=None, key='lh', post=.075, scheibe_z=.05, dicke=.05):
    """Holzfront mit großen Scheiben: hinter allem ein Blick in die Stube; Pfosten, Riegel, geschlossene Brüstung unter den Fenstern, Flügeltür mit Griff"""
    zb = z - scheibe_z
    vorn(b, xa, y0, xb, y1, zb, stubenglas(art, 0., y0), 'stube_' + art)
    t0 = {'l': xa + post, 'm': -tb / 2, 'r': xb - post - tb}[tuer]
    t1 = t0 + tb
    for x in sorted({xa, t0 - post, t1, xb - post}):
        if xa - 1e-6 <= x <= xb - post + 1e-6:
            qk(b, x, y0, zb, x + post, y1, z + .02, mat, ohne='houlr')
            for xs, r, an in ((x, -1, (xa, t1)), (x + post, 1, (xb, t0))):          # Seiten am Eckpfosten fehlen, die am Türrahmen haben ihren eigenen (dunklen) Platz
                if abs(xs - an[0]) > 1e-4:
                    seite(b, xs, y0, y1, zb, z + .02, mat, r, 'postent' if abs(xs - an[1]) < 1e-4 else 'pfostenf')
    for f0, f1 in ((xa + post, t0 - post), (t1 + post, xb - post)):
        if f1 - f0 < .1:
            continue
        vorn(b, f0, y0, f1, y0 + bruest, z, fuellung or mat, key + 'br')
        qk(b, f0, y0 + bruest, zb, f1, y0 + bruest + .06, z + .045, mat, ohne='hlru')
        n = max(1, round((f1 - f0) / .62))
        for i in range(1, n):
            x = f0 + (f1 - f0) * i / n
            qk(b, x - .022, y0 + bruest + .06, zb, x + .022, y1, z, mat, ohne='hou')
    # zwei Türflügel mit Glas, Sockelfüllung und Griffen
    m = (t0 + t1) / 2
    for u, v in ((t0, m - .004), (m + .004, t1)):
        rahmen(b, u, y0, v, y1, zb, z - .005, .06, mat)
        vorn(b, u + .06, y0 + .06, v - .06, y0 + .5, z - .02, fuellung or mat, key + 'tf')
        qk(b, u + .06, y0 + .5, zb, v - .06, y0 + .55, z - .008, mat, ohne='hlru')
    for x in (m - .035, m + .035):
        b.stab((x, y0 + .85, z + .02), (x, y0 + 1.2, z + .02), .018, 'messing')


def tafelschild(b, feld, w, h, y, z, mat, kipp=0.):
    """Holztafel mit Goldschrift vor dem Balken"""
    qk(b, -w / 2, y, z - .05, w / 2, y + h, z, mat, ohne='hv')
    vorn(b, -w / 2, y, w / 2, y + h, z, druck(feld, 'x', -w / 2, w / 2, y, y + h, rau=.4, schmutz=.3, dichte=1.15, tex='weathered_planks', breite=1.6, streifen=.12))


def hausnummern(an, y, x, ziffern=(3, 8, 12, 17, 26, 35, 41), w=.24, h=.16):
    for n in ziffern:
        b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=an, hoehe=y, anteil=.5, einmal=1, vorn=1, beiLaden=0, wort=0)
        b.quader(x - w / 2, 0, 0, x + w / 2, h, .012, 'metall', ohne='hv')
        vorn(b, x - w / 2, 0, x + w / 2, h, .012, druck('nr_%d' % n, 'x', x - w / 2, x + w / 2, 0, h, rau=.3, schmutz=.35, dichte=1.8))


def balkenbild(pfad, w, h, ppm=300):
    """Bunt gefasster Balken (Xuanzi-Malerei): an den Enden grüne und blaue Felder mit Wirbelblumen, in der Mitte ein langes Feld, alles golden gesäumt, von der Sonne gebleicht"""
    W, H = int(w * ppm), int(h * ppm)
    yy, xx = np.mgrid[0:H, 0:W]
    X, Y = (xx + .5) / ppm, (yy + .5) / ppm
    blau, gruen, gold, weiss, dunkel = [np.array(c, np.float32) for c in ((.035, .105, .30), (.035, .20, .125), (.60, .40, .10), (.70, .70, .64), (.02, .035, .09))]
    xm, yc = np.minimum(X, w - X), np.abs(Y - h / 2)
    b = np.zeros((H, W, 3), np.float32) + gruen
    e1, e2, e3 = .16, .16 + h * .22, w * .30
    b[xm < e1] = blau
    spitze = e3 + (yc / (h / 2)) * h * .5
    mitte = (xm > spitze) & (yc < h * .34)
    b[mitte] = blau
    r0 = h * .40
    for cx in np.arange(e2 + r0 + .02, e3 - r0 * .2, r0 * 2.05):
        rr = np.hypot(xm - cx, Y - h / 2)
        for f, c in ((1, blau), (.72, gruen), (.45, blau), (.2, gold)):
            b[rr < r0 * f] = c
        for f in (1, .72, .45):
            b[np.abs(rr - r0 * f) < .006] = weiss
        w8 = np.abs(((np.arctan2(Y - h / 2, xm - cx) / (math.pi / 4)) % 1.) - .5)
        b[(rr > r0 * .72) & (rr < r0) & (w8 > .44)] = weiss
    # Mittelfeld: goldene Drachenranke als doppelte Welle mit Blättern
    if h > .2:
        t = (X - w / 2) / (w / 2 - e3)
        for ph in (0, math.pi):
            wl = h / 2 + h * .15 * np.sin(t * 9 + ph)
            b[mitte & (np.abs(Y - wl) < .009) & (np.abs(t) < .92)] = gold
        for q in range(-5, 6):
            cx, cy = w / 2 + q * (w / 2 - e3) * .17, h / 2 + h * .13 * (1 if q % 2 else -1)
            b[mitte & (np.hypot((X - cx) / 1.6, Y - cy) < h * .06)] = gold
    linie = (Y < .016) | (Y > h - .016) | (np.abs(xm - e1) < .010) | (np.abs(xm - e2) < .010) | (xm < .010)
    linie |= (np.abs(xm - spitze) < .012) & (yc < h * .34) | (np.abs(yc - h * .34) < .009) & (xm > spitze)
    b[(xm > e1) & (xm < e2)] = dunkel
    b[linie] = gold
    schreibe(pfad, nach_srgb(b))
    return pfad


# ====================================================================================================================== Hutong
def hutong():
    LAEDEN = [   # Kürzel, Wort, zweite Zeile, Stube, Grund, Schriftfarbe, Schrift, Bauart, Tür
        ('tee', '清心茶庄', None, 'tee', '#1b1815', GOLD, 'kai', 'bunt', 'm'), ('seide', '云裳绸庄', None, 'stoff', '#4a1713', '#e0b85a', 'kai', 'rot', 'l'),
        ('kraeuter', '百草药铺', None, 'apotheke', '#1b1815', GOLD, 'kai', 'bunt', 'r'), ('buch', '胡同书屋', None, 'buch', '#263a33', '#e6dcc0', 'kai', 'rot', 'm'),
        ('kuchen', '京味糕点', None, 'gebaeck', '#5c1712', '#e3bb5e', 'kai', 'bunt', 'l'), ('wein', '老酒坊', None, 'schnaps', '#1b1815', GOLD, 'kai', 'rot', 'm'),
        ('kunst', '民间工艺', None, 'kunst', '#27312c', '#e0c06c', 'kai', 'bunt', 'r'), ('keramik', '紫砂茶具', None, 'kunst', '#3b2118', '#e6cf9a', 'kai', 'rot', 'l'),
        ('nudel', '家常面馆', '手擀面 炸酱面', 'lokal', '#9c241d', '#f6e3b4', 'sc', 'stein', 'r'), ('jiaozi', '饺子馆', '现包现煮', 'lokal', '#e9dfc8', '#96221b', 'sc_s', 'stein', 'l'),
        ('kaffee', '胡同咖啡', 'COFFEE', 'cafe', '#25292b', '#e8e1d0', 'sc_m', 'stein', 'm'), ('obst', '四季果蔬', '新鲜水果', 'obst', '#2f6340', '#f4f2e6', 'sc', 'stein', 'r'),
        ('markt', '便民超市', '烟酒 饮料 日用', 'kiosk', '#a02a21', '#f7e6a4', 'sc', 'stein', 'l'), ('friseur', '理发店', '剪发 烫发', 'friseur', '#2d4468', '#f2f0ea', 'sc', 'stein', 'm'),
        ('eisen', '五金日杂', '水暖 电工 锁具', 'eisen', '#2a4f7c', '#f3e08a', 'sc', 'stein', 'l')]
    TW, TH = 2.05, .46

    def male(B):
        for k, w, nb, _, gr, fa, sch, bau, _ in LAEDEN:
            if bau == 'stein':
                B.schild('s_' + k, 2.5, .50, w, gr, fa, sch, gross=.66, neben=nb, nschrift='sc_m', lage='rechts')
            else:
                B.schild('s_' + k, TW, TH, w, gr, fa, sch, gross=.70, rand=fa, fett=.006)
        for k, w, gr, fa in (('tee', '茶', '#1b1815', GOLD), ('wein', '酒', '#8f1f1a', '#f0dcae'), ('buch', '书', '#263a33', '#e6dcc0'), ('kraeuter', '药', '#1b1815', GOLD), ('nudel', '面', '#9c241d', '#f6e3b4'), ('kuchen', '糕', '#5c1712', '#e3bb5e')):
            B.schild('h_' + k, .46, .46, w, gr, fa, 'kai', gross=.74, rand=fa)
        for i, (o, u) in enumerate((('忠厚传家久', '诗书继世长'), ('向阳门第春常在', '积善人家庆有余'), ('春到堂前添瑞气', '日照庭院起祥云'))):
            for j, t in enumerate((o, u)):
                B.feld('paar%d%d' % (i, j), .17, 1.32, '#8e1c17')
                B.text(t, .085, .66, 1.32 / len(t) * .92, '#17110d' if i else '#e2bb62', 'kai', .01, senkrecht=True, zeile=1.04)
        for i, t in enumerate(('四季平安', '万事如意', '吉祥如意')):
            B.feld('quer%d' % i, .92, .22, '#8e1c17')
            B.text(t, .46, .11, .185, '#17110d', 'kai', .01, breite=.8)
        B.feld('fu', .40, .40, '#a01f18')
        B.text('福', .20, .20, .25, '#17110d', 'kai', .012)
        B.feld('ping', .17, .17, '#7d1b16')
        B.text('平安', .085, .085, .07, GOLD, 'kai', .01)
        B.feld('ruyi', .17, .17, '#7d1b16')
        B.text('如意', .085, .085, .07, GOLD, 'kai', .01)
        for n in (3, 8, 12, 17, 26, 35, 41):
            B.feld('nr_%d' % n, .24, .16, '#a3211b')
            B.text('%d号' % n, .12, .08, .085, '#f4f1e8', 'sc_m')
        B.bild('balken', BW, .34, balkenbild(os.path.join(oh.LAGER, 'balken.png'), BW, .34))

    satz('ostasien_hutong', a[0], a[1], male, sorted({l[3] for l in LAEDEN}), ('kai', 'sc', 'sc_m', 'sc_s'), seite=13.)
    grundstoffe()
    ZIEGEL = (.285, .276, .260)      # grauer Pekinger Ziegel: warmes Hellgrau, gemessen an drei Fotos (Helligkeit 130 bis 204, Farbton 25 bis 30)
    ziegelstein('ziegel_grau', ZIEGEL, .25, .060, .007, (.33, .325, .31), .10, dichte=.8)
    ziegelstein('ziegel_flach', tuple(x * .95 for x in ZIEGEL), .30, .30, .006, (.30, .30, .285), .08)
    K.foto('granit', 'Granite002B', .45, schmutz=.7, var=.10, streifen=.25, relief=.6, kante=.012, farbe=(.80, .80, .77), dichte=.5)
    ROT = L_('#7a261b')
    lackholz('rot', ROT)
    lackholz('rot_q', ROT, quer=True, dichte=.6)
    lackholz('sparren', L_('#6a3327'), dichte=.6)
    lackholz('gruen_k', L_('#3d6353'), dichte=.8)          # Stirnen der Sparren
    lackholz('schalung', L_('#7a4433'), dichte=.4, bretter=.16)
    lackholz('tor', (.62, .62, .62), tint='akzent', dichte=1.)          # Torflügel: Farbe je Haus
    lackholz('dunkelholz', L_('#4b2f22'), dichte=.7)
    K.lack('fenster', 'PaintedWood009C', 1.1, tint=None, hell=.50)
    lampion()
    Z = Ziegel(.21, 9, .185, 10, [(0, .000), (.10, -.018), (.38, -.018), (.49, .004), (.56, .044), (.68, .060), (.80, .060), (.92, .044), (1, .000)], (.74, .060, .004), (.178, .182, .182), tropf=(.24, .058, .105), siegel='lotos', gruen=.12)
    ziegelmat('ziegel', Z, 28)
    K.farbton('tropf', (.155, .158, .158), rau=.8, schmutz=.5, var=.12, dichte=1.)
    K.farbton('first_z', (.165, .168, .168), rau=.8, schmutz=.6, var=.15, dichte=.7)
    X = BW / 2

    # ---------- Tore ----------
    def torblatt(b, xa, xb, y0, y1, z, s, paar, key):
        """Bretterflügel mit Spruchtafel, Klopfer und Beschlag unten; s = -1 linker, 1 rechter Flügel"""
        vorn(b, xa, y0, xb, y1, z, 'tor', '%s%d%d' % (key, s, paar is not None))
        m = (xa + xb) / 2
        if paar is not None:      # von außen gesehen hängt die erste Zeile rechts
            w, h = .20, 1.30
            vorn(b, m - w / 2, y0 + .62, m + w / 2, y0 + .62 + h, z + .008, druck('paar%d%d' % (paar, 0 if s > 0 else 1), 'x', m - w / 2, m + w / 2, y0 + .62, y0 + .62 + h, rau=.8, schmutz=.35, dichte=1.3), 'paar%d%d' % (paar, s))
        x = xb - .10 if s < 0 else xa + .10
        scheibe(b, x, y0 + 1.12, .066, z + .014, 'messing', 6, 'klopf', 30)
        scheibe(b, x, y0 + 1.12, .030, z + .030, 'messing', 10, 'klopf2')
        b.quader(x - .012, y0 + .98, z + .016, x + .012, y0 + 1.10, z + .034, 'messing', ohne='ho')
        b.quader(xa, y0, z, xb, y0 + .16, z + .006, 'eisen', ohne='hlru')

    def tor(name, paar, gewicht, trommel=True, blatt_h=2.12, **meta):
        """Haustor eines Hofhauses (Ruyi-Tor): Granitstufe, tiefe Laibung, Rahmen mit zwei Zapfen „平安“ „如意“, Steintrommeln, gemauertes Gesims"""
        W, H = 1.62, 2.44
        LO = loch(W, H)
        b = K.teil(name, 'eg', art='tuer', loch=LO, sitz=.14, gewicht=gewicht, boden=1, breit=1, bank=0, **meta)
        b.quader(-W / 2 - .30, -.14, -.42, W / 2 + .30, 0, .34, 'granit', ohne='hu')
        b.laibung(LO, .42, 'ziegel_grau', unten=False)
        for s in (-1, 1):      # glatte Ziegelpfeiler neben dem Tor
            b.quader(s * (W / 2 + .11) - .11, 0, 0, s * (W / 2 + .11) + .11, H, .035, 'ziegel_grau', ohne='huo')
        z = -.30
        vorn(b, -W / 2, 0, W / 2, H, -.42, 'dunkel')
        b.quader(-W / 2, 0, z - .06, -W / 2 + .11, H, z + .05, 'rot', ohne='huol')
        b.quader(W / 2 - .11, 0, z - .06, W / 2, H, z + .05, 'rot', ohne='huor')
        b.quader(-W / 2 + .11, blatt_h, z - .06, W / 2 - .11, blatt_h + .13, z + .05, 'rot_q', ohne='hlr')
        vorn(b, -W / 2 + .11, blatt_h + .13, W / 2 - .11, H, z, 'rot_q', 'kampf')
        b.quader(-W / 2 + .11, 0, z - .06, W / 2 - .11, .15, z + .02, 'rot_q', ohne='hlru')          # hohe Schwelle
        for s, f in ((-1, 'ping'), (1, 'ruyi')):          # Türzapfen, sechseckig
            cx, cy, r = s * .30, blatt_h + .065, .075
            p = [(cx + r * math.cos(R(t)), cy + r * math.sin(R(t))) for t in range(0, 360, 60)]
            b.zug([(0, z + .05), (0, z + .15)], p, 'rot')
            Q(b, [(x, y, z + .15) for x, y in p], druck(f, 'x', cx - .085, cx + .085, cy - .085, cy + .085, dichte=1.6))
        torblatt(b, -W / 2 + .11, -.003, .15, blatt_h, z - .02, -1, paar, 'fl')
        torblatt(b, .003, W / 2 - .11, .15, blatt_h, z - .02, 1, paar, 'fl')
        if trommel:
            for s in (-1, 1):
                cx = s * (W / 2 - .13)
                b.quader(cx - .09, 0, z + .05, cx + .09, .26, .10, 'granit', ohne='hu')
                r, cy, cz, n = .19, .43, -.08, 16
                ring = [(cy + r * math.cos(R(t * 360 / n)), cz + r * math.sin(R(t * 360 / n))) for t in range(n)]
                o = oh.jh.platz(b, ('trommel', s))
                l = 2 * math.pi * r / n
                for i in range(n):
                    (y0_, z0_), (y1_, z1_) = ring[i], ring[(i + 1) % n]
                    b.viereck((cx - .07, y0_, z0_), (cx - .07, y1_, z1_), (cx + .07, y1_, z1_), (cx + .07, y0_, z0_), 'granit', [(o + i * l, 0), (o + (i + 1) * l, 0), (o + (i + 1) * l, .14), (o + i * l, .14)])
                Q(b, [(cx + .07, y, z_) for y, z_ in ring], 'granit', 'trs')
                Q(b, [(cx - .07, y, z_) for y, z_ in reversed(ring)], 'granit', 'trs')
        # gemauertes Gesims über dem Tor: drei vorkragende Lagen
        vorn(b, -W / 2 - .22, H, W / 2 + .22, H + .13, .036, 'ziegel_flach', 'fries')
        b.profil([(0, H + .13), (.07, H + .13), (.07, H + .18), (.11, H + .18), (.11, H + .24), (0, H + .26)], -W / 2 - .26, W / 2 + .26, 'ziegel_grau', enden=True)
        vorn(b, -W / 2 - .22, H - .001, -W / 2, H, .036, 'ziegel_flach')
        return b

    tor('eg_tor', 0, 2.4)
    tor('eg_tor_b', 1, 2.0)
    tor('eg_tor_c', None, 1.2, trommel=False)
    # kleine Tür in der Hofmauer mit Spruchpaar auf Papier am Gewände und „福“ auf den Flügeln
    for i in range(2):
        W, H = 1.10, 2.12
        LO = loch(W, H)
        b = K.teil('eg_pforte' + ('' if not i else '_b'), 'eg', art='tuer', loch=LO, sitz=.14, gewicht=2.2, boden=1, bank=0)
        b.quader(-W / 2 - .206, -.14, -.26, W / 2 + .206, .003, .30, 'granit', ohne='hu')
        b.zug([(.20, 0), (.20, .02), (0, .02), (0, -.26)], LO, 'ziegel_grau')
        vorn(b, -W / 2, 0, W / 2, H, -.26, 'dunkel')
        rahmen(b, -W / 2, .0, W / 2, H, -.26, -.14, .075, 'rot')
        for s in (-1, 1):
            xa, xb = (-W / 2 + .075, -.003) if s < 0 else (.003, W / 2 - .075)
            vorn(b, xa, .075, xb, H - .075, -.19, 'tor', 'pf%d%d' % (s, i))
            m = (xa + xb) / 2
            p = [(m + .19 * math.cos(R(t)), 1.38 + .19 * math.sin(R(t))) for t in (-90, 0, 90, 180)]
            Q(b, [(x, y, -.182) for x, y in p], druck('fu', 'x', m - .20, m + .20, 1.18, 1.58, rau=.8, dichte=1.3), 'fu%d' % s) if not i else None
            scheibe(b, (xb - .07) if s < 0 else (xa + .07), 1.02, .045, -.176, 'messing', 8, 'pk')
            h_, y_ = 1.32, .42
            cx = s * (W / 2 + .10)
            vorn(b, cx - .085, y_, cx + .085, y_ + h_, .024, druck('paar%d%d' % (2 - i, 0 if s > 0 else 1), 'x', cx - .085, cx + .085, y_, y_ + h_, rau=.85, schmutz=.3, dichte=1.2), 'papier%d%d' % (i, s))
        vorn(b, -.46, H + .0, .46, H + .20, .024, druck('quer%d' % i, 'x', -.46, .46, H - .01, H + .21, rau=.85, schmutz=.3, dichte=1.2))
        b.quader(-W / 2 - .24, H + .20, 0, W / 2 + .24, H + .27, .07, 'ziegel_grau', ohne='h')

    # ---------- Fenster zur Gasse: hoch und klein, dazu das Stufengitter der Hofhäuser ----------
    def fenster(name, rolle, W, H, sitz, muster, gewicht, gitter=False, **meta):
        LO = loch(W, H)
        b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **meta)
        b.zug([(.10, 0), (.10, .022), (0, .022), (0, -.14)], LO, 'ziegel_grau')
        b.quader(-W / 2 - .12, -.07, 0, W / 2 + .12, .004, .06, 'granit', ohne='h')
        if muster:
            vorn(b, -W / 2, 0, W / 2, H, -.12, gitterstoff('fg_' + name, (-W / 2, 0, W / 2, H), muster(-W / 2 + .03, .03, W / 2 - .03, H - .03), .030, flaechen=[(-W / 2, 0, -W / 2 + .06, H), (W / 2 - .06, 0, W / 2, H), (-W / 2, 0, W / 2, .06), (-W / 2, H - .06, W / 2, H), (-.035, 0, .035, H)] if W > 1 else [(-W / 2, 0, -W / 2 + .05, H), (W / 2 - .05, 0, W / 2, H), (-W / 2, 0, W / 2, .05), (-W / 2, H - .05, W / 2, H)], farbe=tuple(x * 1.2 for x in ROT), tint=None))
        else:
            b.fenster(LO, .10, 'fenster', 'glas', nx=2 if W > .6 else 1, ny=1, rb=.05)
        if gitter:
            b.gitter(-W / 2, 0, W / 2, H, -.03, max(3, round(W / .13)), 1, 'eisen', d=.016)
        return b

    fenster('eg_fenster', 'eg', 1.36, 1.30, 1.0, lambda *q: m_bubu(*q[:2], -.03, q[3], 2) + m_bubu(.03, q[1], q[2], q[3], 2), 2.2, art='fenster')
    fenster('eg_fenster_k', 'eg', 1.10, .95, 1.35, None, 2.6, gitter=True, art='fenster')
    fenster('eg_luke', 'eg', .78, .46, 2.02, None, 3.2, gitter=True, art='fenster')
    fenster('eg_schmal', 'eg', .62, .95, 1.35, None, 1.2, gitter=True, art='fenster')
    fenster('og_gitter', 'og', 1.36, 1.35, .85, lambda *q: m_bubu(*q[:2], -.03, q[3], 2) + m_bubu(.03, q[1], q[2], q[3], 2), 3, familie='gitter')
    fenster('og_glas', 'og', 1.16, 1.30, .85, None, 2, familie='glas')
    fenster('og_schmal', 'og', .66, 1.30, .85, None, 1, familie='glas')

    # ---------- Läden ----------
    zz = 0
    for key, wort, _, stube, _, _, _, bau, tuer in LAEDEN:
        if bau == 'stein':           # Ziegelwand bleibt stehen, darin eine breite Ladenöffnung, darüber ein gedrucktes Schild
            W, H = 2.42, 2.18
            b = K.teil('eg_' + key, 'eg', art='laden', loch=[(x, y + .10) for x, y in loch(W, H)], rahmen=1, breite=BW, gewicht=1, boden=1, wort=wort, bank=0, laden=0)
            y0, y1 = .10, .10 + H
            for s in (-1, 1):
                seite(b, s * W / 2, y0, y1, -.16, 0, 'ziegel_grau', -s, 'lbs%d' % s)
            liegt(b, -W / 2, W / 2, y1, -.16, 0, 'ziegel_grau', -1, 'lbo')
            qk(b, -W / 2 - .06, 0, -.16, W / 2 + .06, .10, .24, 'granit', ohne='hu')
            ladenholz(b, stube, -W / 2, W / 2, y0, y1, -.10, 'dunkelholz', tuer, bruest=.45, key='st')
            schildkasten(b, 's_' + key, -1.25, 2.33, 1.25, 2.83, .0, .10)
            # Hüllkasten bis Geschosshöhe, damit das Feld nicht gestaucht wird
            liegt(b, -X, -X + .004, HE, 0, .002, 'dunkel'), liegt(b, X - .004, X, HE, 0, .002, 'dunkel')
            continue
        b = K.teil('eg_' + key, 'eg', art='laden', loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, gewicht=1, boden=1, wort=wort, bank=0, laden=0)
        zz += 1
        qk(b, -X, 0, -.30, X, .12, .22, 'granit', ohne='hu')
        for s in (-1, 1):
            kopfsaeule(b, s, .12, .22, 2.56, .04, 'rot')
            scheibe_ = [(s * X + .17 * math.sin(R(t)), .04 + .17 * math.cos(R(t))) for t in range(-90, 91, 30)]
            saeule(b, s * X, .17, .12, .22, .04, 'granit', 4, *((-90, 0) if s > 0 else (0, 90)), key='basis%d' % s)
            Q(b, [(s * X, .22, .04)] + [(x, .22, z) for x, z in (scheibe_[:4] if s > 0 else scheibe_[3:])], 'granit', 'basiso%d' % s)
        ladenholz(b, stube, -X + .10, X - .10, .12, 2.02, -.02, 'rot', tuer, bruest=.55, key='ho')
        # Oberlicht mit Stufengitter, Balken, Tafel
        qk(b, -X + .10, 2.02, -.10, X - .10, 2.09, .02, 'rot_q', ohne='hlr')
        gm = 'og_%d' % (zz % 2)
        if gm not in K.mats:
            m0 = []
            for i in range(4):
                xa = -X + .10 + i * (BW - .20) / 4
                m0 += (m_bubu(xa + .03, 2.12, xa + (BW - .20) / 4 - .03, 2.41, 1) if zz % 2 else m_raute(xa + .03, 2.12, xa + (BW - .20) / 4 - .03, 2.41, 5))
            gitterstoff(gm, (-X + .10, 2.09, X - .10, 2.44), m0, .020, flaechen=[(-X + .10 + i * (BW - .20) / 4 - .03, 2.09, -X + .10 + i * (BW - .20) / 4 + .03, 2.44) for i in range(5)], grund='papier', farbe=tuple(x * 1.2 for x in ROT), tint=None)
        vorn(b, -X + .10, 2.09, X - .10, 2.44, -.03, gm, 'oberlicht%d' % (zz % 2))
        if bau == 'bunt':
            qk(b, -X, 2.44, -.10, X, 2.56, .06, 'rot_q', ohne='hlro')
            qk(b, -X, 2.56, -.02, X, 2.90, .10, 'rot_q', ohne='hlrvo')
            vorn(b, -X, 2.56, X, 2.90, .10, druck('balken', 'x', -X, X, 2.56, 2.90, rau=.6, schmutz=.35, dichte=1.), 'balken')
        else:
            qk(b, -X, 2.44, -.10, X, 2.90, .08, 'rot_q', ohne='hlro')
        vorn(b, -X, 2.90, X, HE, .0, 'rot_q', 'uebr')
        liegt(b, -X, X, 2.90, .0, .10 if bau == 'bunt' else .08, 'rot_q', 1, 'uebo' + bau)
        tafelschild(b, 's_' + key, TW, TH, 2.42, .19, 'dunkelholz')

    lackholz('bohlen', L_('#5a2a20'), bretter=.20, dichte=.45)
    stillfront('eg_geshan', langfenster('geshan', -X + .13, X - .13, .12, 2.42, 6, lambda *q: m_bubu(*q, 2), farbe=tuple(x * 1.2 for x in ROT), tint=None), 'rot', .8, BW, HE, quer='rot_q')
    stillfront('eg_bohlen', 'bohlen', 'rot', .6, BW, HE, quer='rot_q', riegel=(.55, 1.80))

    # Halle: Säulen, vier Gittertüren je Feld, bemalter Balken (Tempel, große Hofhallen, Palastwände)
    gt, ri = [], []
    TB = (BW - .24) / 4
    for i in range(4):
        xa = -X + .12 + i * TB
        gt += m_raute(xa + .07, 1.02, xa + TB - .07, 2.30, 4)
        ri += m_kasten(xa + .10, .24, xa + TB - .10, .80) + m_kasten(xa + .13, .27, xa + TB - .13, .77) + m_kasten(xa + .10, .87, xa + TB - .10, .97) + [(xa, .12, xa, 2.44, .010)]
    fl = [(-X + .12 + i * TB - .07, .12, -X + .12 + i * TB + .07, 2.44) for i in range(5)] + [(-X + .12, y, X - .12, y1_) for y, y1_ in ((.12, .22), (.80, 1.02), (2.30, 2.44))]
    gitterstoff('hallentuer', (-X + .12, .12, X - .12, 2.44), gt, .026, flaechen=fl + [(-X + .12, .12, X - .12, .84)], grund='papier', farbe=tuple(x * 1.25 for x in ROT), tint=None, rillen=ri)
    for nm, art, gw in (('eg_halle', 'tuer', 2), ('eg_halle_b', 'fenster', 3)):
        b = K.teil(nm, 'eg', art=art, loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, gewicht=gw, boden=1, waende=['halle'], bank=0)
        qk(b, -X, 0, -.30, X, .12, .30, 'granit', ohne='hu')
        if art == 'tuer':
            qk(b, -.95, 0, .30, .95, .06, .62, 'granit', ohne='hu')
        for s in (-1, 1):
            kopfsaeule(b, s, .15, .12, 2.56, .06, 'rot')
        vorn(b, -X + .12, .12, X - .12, 2.44, -.04, 'hallentuer', 'halle')
        qk(b, -X, 2.44, -.10, X, 2.56, .06, 'rot_q', ohne='hlro')
        qk(b, -X, 2.56, -.02, X, 2.90, .12, 'rot_q', ohne='hlrvo')
        vorn(b, -X, 2.56, X, 2.90, .12, druck('balken', 'x', -X, X, 2.56, 2.90, rau=.6, schmutz=.35, dichte=1.), 'balken')
        for i in range(3):      # Kragblöcke (Dougong) unter der Traufe
            cx = -X + BW * (i + .5) / 3
            qk(b, cx - .06, 2.90, 0, cx + .06, 3.0, .16, 'gruen_k', ohne='hu')
            b.quader(cx - .22, 3.0, 0, cx + .22, 3.08, .13, 'blau_k' if 'blau_k' in K.mats else lackholz('blau_k', L_('#3a4f77'), dichte=.8), ohne='h')
            qk(b, cx - .05, 3.0, .13, cx + .05, 3.08, .28, 'gruen_k', ohne='h')
        vorn(b, -X, 2.90, X, HE, .0, 'rot_q', 'uebr')
        liegt(b, -X, X, 2.90, .0, .12, 'rot_q', 1, 'uebo')

    # ---------- Traufe, First, Sockel ----------
    traufe(Z, .52, 28, sp=.27, d=.075, balken=(-.30, -.17, .06), mat_balken='ziegel_grau', stirn='gruen_k', zahn='ziegel_grau', stirnbrett='sparren')
    b = K.teil('dach_first', 'first', breite=1.6)
    fp = [(.19, -.13), (.19, .03), (.14, .04), (.14, .09), (.17, .10), (.17, .14), (.09, .15), (.09, .26), (.12, .27), (.12, .30)] + [(.075 * math.cos(R(t)), .31 + .07 * math.sin(R(t))) for t in (10, 50, 90, 130, 170)]
    fp += [(-z, y) for z, y in reversed(fp[:10])]
    b.profil(fp, 0, 1.6, 'first_z')
    b = K.teil('dach_first_ende', 'first_ende')          # Skorpionschwanz: der First läuft in einen schrägen Sporn aus, darunter die verzierte Platte
    Q(b, [(x, y, .015) for x, y in ((-.19, -.13), (.19, -.13), (.19, .03), (.17, .14), (.12, .30), (.075, .36), (-.075, .36), (-.12, .30), (-.17, .14), (-.19, .03))], 'first_z')
    b.quader(-.13, .14, .0, .13, .30, .10, 'first_z', ohne='h')
    for i, (z0_, y0_, z1_, y1_, w0, w1) in enumerate(((-.42, .30, .05, .52, .075, .06), (.05, .52, .52, .82, .06, .035))):
        for s in (-1, 1):
            p = [(s * w0, y0_ - .07, z0_), (s * w1, y1_ - .05, z1_), (s * w1, y1_ + .02, z1_), (s * w0, y0_ + .03, z0_)]
            Q(b, p[::-1] if s > 0 else p, 'first_z')
        Q(b, [(-w0, y0_ + .03, z0_), (-w1, y1_ + .02, z1_), (w1, y1_ + .02, z1_), (w0, y0_ + .03, z0_)], 'first_z')
        Q(b, [(w0, y0_ - .07, z0_), (w1, y1_ - .05, z1_), (-w1, y1_ - .05, z1_), (-w0, y0_ - .07, z0_)], 'first_z')
    Q(b, [(-.035, .77, .52), (.035, .77, .52), (.035, .84, .52), (-.035, .84, .52)], 'first_z')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.045, 0), (.045, .34), (.0, .38)], 0, 2.0, 'granit')

    # ---------- Anbauten ----------
    holzladen = ['eg_' + l[0] for l in LAEDEN if l[7] != 'stein']
    b = K.teil('anbau_lampion', 'anbau', platz='mitte', an=holzladen, hoehe=2.46, anteil=.6, wort=0)      # ein Paar roter Laternen unter der Traufe
    for x in (-1.24, 1.24):
        laterne(b, x, .0, .36, .16)
        b.stab((x, .0, .10), (x, .0, .37), .014, 'eisen')
    b = K.teil('anbau_lampion_tor', 'anbau', platz='mitte', an=['eg_tor', 'eg_tor_b', 'eg_halle'], hoehe=2.52, anteil=.35, wort=0)
    for x in (-1.0, 1.0):
        laterne(b, x, .0, .28, .14, lang=.22)
        b.stab((x, .0, .10), (x, .0, .29), .014, 'eisen')
    for k_ in ('tee', 'wein', 'buch', 'kraeuter', 'nudel', 'kuchen'):       # Hängetafel mit einem Zeichen quer zur Gasse
        b = K.teil('anbau_ausleger_' + k_, 'anbau', platz='grenze', hoehe=2.30, anteil=.7, bei=['eg_' + k_], einmal=1, wort=0)
        b.stab((0, .52, 0), (0, .52, .66), .025, 'eisen')
        for z in (.22, .54):
            b.stab((0, .45, z), (0, .52, z), .01, 'eisen')
        nasenschild(b, 'h_' + k_, .15, .61, 0, .46, .035, 'dunkelholz', arm=False)
    hausnummern(['eg_tor', 'eg_tor_b', 'eg_tor_c'], 1.55, 1.10)
    pflanzen(['eg_pforte', 'eg_pforte_b', 'eg_fenster', 'eg_fenster_k'] + ['eg_' + l[0] for l in LAEDEN[:8]], .16)
    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.78, anteil=.22, geschosse='og')
    klima(b, 0, 0)
    b = K.teil('anbau_klima_eg', 'anbau', platz='grenze', hoehe=.42, anteil=.10, geschosse='eg')
    klima(b, 0, 0)
    b = K.teil('anbau_zaehler', 'anbau', platz='grenze', hoehe=1.45, anteil=.14, geschosse='eg')      # Stromzähler und Kabelrohr
    b.quader(-.16, 0, 0, .16, .42, .13, 'metall', ohne='h')
    b.stab((-.08, .42, .03), (-.08, 1.15, .03), .028, 'metall')
    alltag(['eg_' + l[0] for l in LAEDEN], ['eg_pforte', 'eg_pforte_b'], .15, ('hocker_h', 'hocker_r'))
    b = K.teil('anbau_bank', 'anbau', platz='mitte', an=['eg_luke', 'eg_fenster_k'], hoehe=0, anteil=.12)      # Steinbank der Nachbarn
    b.quader(-.62, .36, .14, .62, .44, .48, 'granit')
    for x in (-.44, .44):
        b.quader(x - .09, 0, .18, x + .09, .36, .44, 'granit', ohne='ou')

    # ---------- Flächen und Regeln ----------
    dachkachel('dach', 'dach_grau', Z)
    ziegelkachel('wand', 'grauziegel', 2.0, 8, 32, (.285, .276, .260), (.36, .35, .33), .007, .09, streu_ton=(.12, (.232, .228, .220)), wolke=.10, glatt=.84)
    fotokachel('putz', 'grauputz', 'Plaster001', 2.0, hell=.80)
    AKZ = ['#8c2a1e', '#7a2219', '#9a3324', '#6d1f18', '#a13c2a', '#3a2a22', '#2f4a3a', '#54281e']
    regeln = {
        'feld': [2.5, 3.5], 'geschoss': 2.95, 'erdgeschoss': HE, 'rand': .42,
        'wand': {'name': 'ziegel', 'kachel': 'wand', 'abplatzen': 0, 'feucht': .5, 'algen': .12, 'flecken': .20, 'laufspuren': .6, 'farben': ['#ffffff', '#f0f0ee', '#e2e4e4', '#f6f1e8', '#dad8d2']},
        'waende': [{'name': 'putz', 'kachel': 'putz', 'mauer': 'wand', 'gewicht': .22, 'abplatzen': .08, 'feucht': .5, 'algen': .12, 'flecken': .15, 'laufspuren': .7, 'farben': ['#a5a6a4', '#b1b0ab', '#999b9b']},
                   {'name': 'halle', 'kachel': 'putz', 'gewicht': .10, 'abplatzen': .04, 'feucht': .35, 'algen': .05, 'flecken': .12, 'laufspuren': .5, 'farben': ['#a2473a', '#96402f', '#a9503e'], 'bis': 1}],
        'farben': {'wand': ['#ffffff'], 'akzent': AKZ},
        'dach': {'form': 'fusswalm', 'formen': [['sattel', 5], ['fusswalm', 1.2]], 'neigung': 28, 'ueberstand': .52, 'ortgang': .10, 'schwung': .28, 'walm': .42, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#eceeee', '#dcdedd', '#f2ece2', '#cfd2d2'],
                 'kamine': 0, 'dicke': .10, 'rand': '#8d8f8e', 'unten': '#6a3a2c', 'first': .09, 'rinne': 0, 'giebelfenster': 0, 'flecken': .15, 'flechten': .10, 'raster': 0, 'zurStrasse': -1},
        'haus': {'breite': [7, 13], 'traufsprung': .25}, 'brandwand': {'farbe': '#e6e8e8', 'art': 'ziegel'},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .25, 'tueren': {'abstand': 9, 'mitte': .3, 'wand': 2.4}, 'glas': {'spiegel': .16}, 'hof': {'fenster': .5}}
    for b in K.teile:       # Palastwand trägt nur Hallenteile
        if b.rolle == 'eg' and not b.meta.get('waende'):
            b.meta['waende'] = ['ziegel', 'putz']
        b.meta.pop('laden', None)
    K.regeln = regeln
    bunt, rot, stein = [['eg_' + l[0] for l in LAEDEN if l[7] == q] for q in ('bunt', 'rot', 'stein')]
    kw = dict(wand=ZIEGEL, akzent=L_('#8c2a1e'), feld=3.0, eg=HE, og=2.95)
    schluss(AKZ, [
        ([['eg_tor+anbau_lampion_tor+anbau_schild_nr_12', 'eg_luke', 'eg_pforte', 'eg_fenster', 'eg_tor_c', 'eg_fenster_k+anbau_bank']], {**kw, 'blick': .15}),
        ([[bunt[0] + '+anbau_lampion', rot[0], bunt[1], rot[1], bunt[2] + '+anbau_lampion', rot[2]]], kw), ([stein[:6]], kw),
        ([['eg_halle_b', 'eg_halle', 'eg_halle_b'], ], {**kw, 'wand': L_('#a2473a'), 'breite': 1000}), ([[bunt[3], rot[3], stein[6]], ['og_gitter', 'og_glas', 'og_schmal']], {**kw, 'breite': 1000, 'hoehe': 800})], PNG)


# ====================================================================================================================== Gemeinsames der Holzfronten
def ecke_vier(b, s, w, y0, y1, zh, zv, mat, X):
    """Halber Vierkantpfosten am Feldrand; die andere Hälfte bringt das Nachbarfeld"""
    a_, e_ = (X - w, X) if s > 0 else (-X, -X + w)
    vorn(b, a_, y0, e_, y1, zv, mat, 'ev%d' % s)
    seite(b, a_ if s > 0 else e_, y0, y1, zh, zv, mat, -s, 'evi%d' % s)
    seite(b, s * X, y0, y1, 0, zv, mat, s, 'eva%d' % s)


def holzladen(key, wort, stube, tuer, feld, mat, ober, bw, he, tw, th, ty, sockel='granit', y0=.12, y1=2.02, yo=2.42, yb=2.90, post=.13, bruest=.55, tafelmat='dunkelholz', tz=.16, quer=None, oben=None, bz=.07, sz=.20):
    """Ladenfeld aus Holz: Schwelle, Pfosten, Glasfront mit Blick in die Stube, Oberlicht mit Gitter, Balken, Schrifttafel"""
    X, q = bw / 2, quer or mat
    b = K.teil('eg_' + key, 'eg', art='laden', loch=[(-X, 0), (X, 0), (X, he), (-X, he)], voll=1, breite=bw, gewicht=1, boden=1, wort=wort, bank=0)
    qk(b, -X, 0, -.30, X, y0, sz, sockel, ohne='hu')
    for s in (-1, 1):
        ecke_vier(b, s, post, y0, yo, -.10, .09, mat, X)
    ladenholz(b, stube, -X + post, X - post, y0, y1, -.02, mat, tuer, bruest=bruest, key='ho')
    qk(b, -X + post, y1, -.10, X - post, y1 + .07, .02, q, ohne='hlr')
    vorn(b, -X + post, y1 + .07, X - post, yo, -.03, ober, 'oberlicht')
    qk(b, -X, yo, -.10, X, yb, bz, q, ohne='hlro')
    vorn(b, -X, yb, X, he, 0, oben or q, 'uebr')
    liegt(b, -X, X, yb, 0, bz, q, 1, 'uebo')
    if feld:
        tafelschild(b, feld, tw, th, ty, tz, tafelmat)
    return b


def stillfront(name, fuell, mat, gewicht, bw, he, y0=.12, yo=2.42, yb=2.90, post=.13, quer=None, oben=None, bz=.07, sz=.20, sockel='granit', z=-.04, riegel=()):
    """Ladenfeld ohne Aufschrift: vorgesetzte Bohlen oder geschlossene Gittertüren. Jeder Ladenname hängt auf 60 m nur einmal, dazwischen steht so ein Feld statt eines Fensters in der Ladenzeile"""
    X, q = bw / 2, quer or mat
    b = K.teil(name, 'eg', art='laden', loch=[(-X, 0), (X, 0), (X, he), (-X, he)], voll=1, breite=bw, gewicht=gewicht, boden=1, wort=0, bank=0)
    qk(b, -X, 0, -.30, X, y0, sz, sockel, ohne='hu')
    for s in (-1, 1):
        ecke_vier(b, s, post, y0, yo, -.10, .09, mat, X)
    vorn(b, -X + post, y0, X - post, yo, z, fuell, 'still')
    for y in riegel:
        qk(b, -X + post, y, z, X - post, y + .075, z + .035, q, ohne='hlr')
    qk(b, -X, yo, -.10, X, yb, bz, q, ohne='hlro')
    vorn(b, -X, yb, X, he, 0, oben or q, 'uebr')
    liegt(b, -X, X, yb, 0, bz, q, 1, 'uebo')
    return b


def langfenster(name, x0, x1, y0, y1, n, muster, fuss=.36, d=.018, **kw):
    """Reihe hoher Gittertüren (geshan, changchuang): oben Gitter auf Papier, darunter Zwischenfeld und Füllung"""
    w, ym, st, fl, ri = (x1 - x0) / n, y0 + (y1 - y0) * fuss, [], [], []
    for i in range(n):
        xa = x0 + i * w
        st += muster(xa + .05, ym + .05, xa + w - .05, y1 - .05)
        fl += [(xa, y0, xa + .048, y1), (xa + w - .048, y0, xa + w, y1), (xa, y0, xa + w, ym + .045), (xa, y1 - .05, xa + w, y1)]
        ri += m_kasten(xa + .085, y0 + .07, xa + w - .085, ym - .17) + m_kasten(xa + .085, ym - .11, xa + w - .085, ym - .03) + [(xa, y0, xa, y1, .012)]
    return gitterstoff(name, (x0, y0, x1, y1), st, d, flaechen=fl, grund='papier', rillen=ri, **kw)


def oberlicht(name, x0, x1, y0, y1, muster, n, farbe=(.10, .045, .025), tint=None, grund='papier', hell=.62):
    """Band aus n Gitterfeldern über der Ladenfront"""
    w, st = (x1 - x0) / n, []
    for i in range(n):
        st += muster(x0 + i * w + .035, y0 + .03, x0 + (i + 1) * w - .035, y1 - .03)
    return gitterstoff(name, (x0, y0, x1, y1), st, .020, flaechen=[(x0 + i * w - .035, y0, x0 + i * w + .035, y1) for i in range(n + 1)] + [(x0, y0, x1, y0 + .03), (x0, y1 - .03, x1, y1)], grund=grund, farbe=farbe, tint=tint, hell=hell)


def dachl(b, xm, n, yo, ze, neigung, Z, siegel='siegel_k', brett='schalung'):
    """Kleines Ziegeldach über Tor oder Fenster: n Bahnen, Wandanschluss, Untersicht, geschlossene Enden"""
    x0, x1, ye = xm - n * Z.px / 2, xm + n * Z.px / 2, yo - ze * math.tan(R(neigung))
    ziegelbahn(b, Z, 0, yo, ze, ye, ze - .05, siegel, x0=x0, n=n)
    Q(b, [(x0, yo - .02, .10), (x1, yo - .02, .10), (x1, yo + .07, 0), (x0, yo + .07, 0)], 'first_z')
    Q(b, [(x1, ye - .05, ze - .05), (x0, ye - .05, ze - .05), (x0, yo - .08, 0), (x1, yo - .08, 0)], brett, 'dachl_u')
    enden(b, [(0, yo - .08), (ze - .05, ye - .05), (ze, ye - .05), (ze, ye + .03), (.10, yo - .01), (0, yo + .07)], x0, x1, 'first_z')


def mauerkappe(b, F, l0, l1, y, t0, t1, Z, auf=(1, 1), putz='putz_w', rueck=True, hoch=.17):
    """Ziegelkappe auf einem Mauerabsatz: zwei vorkragende Lagen, kleines Satteldach mit gezackter Traufe, First, an freien Enden hochgezogen. F(l, y, t) legt Länge, Höhe und Tiefe in den Raum"""
    q = lambda p, mat, key=None: Q(b, [F(*c) for c in p], mat, key)
    tm = (t0 + t1) / 2
    e0, e1 = l0 - (.10 if auf[0] else 0), l1 + (.10 if auf[1] else 0)
    for i, (ya, yb, v) in enumerate(((y - .15, y - .07, .035), (y - .07, y, .075))):          # Kraglagen
        a_, e_ = l0 - (v if auf[0] else 0), l1 + (v if auf[1] else 0)
        q([(a_, ya, t1 + v), (e_, ya, t1 + v), (e_, yb, t1 + v), (a_, yb, t1 + v)], putz)
        q([(a_, ya, t1 - .001), (e_, ya, t1 - .001), (e_, ya, t1 + v), (a_, ya, t1 + v)], putz)
        if rueck:
            q([(e_, ya, t0 - v), (a_, ya, t0 - v), (a_, yb, t0 - v), (e_, yb, t0 - v)], putz)
        for f, l in ((0, a_), (1, e_)):
            if auf[f]:
                p = [(l, ya, t0 - v), (l, ya, t1 + v), (l, yb, t1 + v), (l, yb, t0 - v)]
                q(p if not f else p[::-1], putz)
                p = [(l, ya, t0 - v), (l0 if not f else l1, ya, t0 - v), (l0 if not f else l1, ya, t1 + v), (l, ya, t1 + v)]
                q(p if not f else p[::-1], putz)
    u = .15
    q([(e0, y + .015, t1 + u), (e1, y + .015, t1 + u), (e1, y + hoch, tm), (e0, y + hoch, tm)], 'ziegel_k')
    q([(e1, y + .015, t0 - u), (e0, y + .015, t0 - u), (e0, y + hoch, tm), (e1, y + hoch, tm)], 'ziegel_k')
    q([(e1, y, t1 + u), (e0, y, t1 + u), (e0, y, t1), (e1, y, t1)][::1], 'first_z')
    n = max(2, round((e1 - e0) / Z.px))
    w = (e1 - e0) / n
    for i in range(n):          # Traufziegel mit Tropfen
        a_ = e0 + i * w
        q([(a_ + w * .5, y - .055, t1 + u + .004), (a_ + w * .92, y - .015, t1 + u + .002), (a_ + w, y + .03, t1 + u + .001), (a_, y + .03, t1 + u + .001), (a_ + w * .08, y - .015, t1 + u + .002)], 'first_z', 'mkz')
    q([(e1, y - .02, t0 - u), (e0, y - .02, t0 - u), (e0, y + .03, t0 - u), (e1, y + .03, t0 - u)], 'first_z')
    yf, d = y + hoch - .02, .055
    for s in (1, -1):
        p = [(e0, yf, tm + s * d), (e1, yf, tm + s * d), (e1, yf + .13, tm + s * d * .8), (e0, yf + .13, tm + s * d * .8)]
        q(p if s > 0 else p[::-1], 'first_r')
    q([(e0, yf + .13, tm + d * .8), (e1, yf + .13, tm + d * .8), (e1, yf + .13, tm - d * .8), (e0, yf + .13, tm - d * .8)], 'first_z')
    for f, l, s in ((0, e0, -1), (1, e1, 1)):
        p = [(l, y - .02, t1 + u), (l, y + .03, t1 + u), (l, y + hoch, tm), (l, y + .03, t0 - u), (l, y - .02, t0 - u)]
        q(p if f == 0 else p[::-1], 'first_z')
        if auf[f]:          # Pferdekopf: der First steigt über dem Ende in einem Bogen an und kragt vor
            li = [(-.34, .13, 0.), (-.10, .17, .0), (.08, .27, .05), (.20, .43, .20)]
            for (la, ha, ua), (lb, hb, ub) in zip(li, li[1:]):
                A_, B_ = (l + s * la, yf + ha), (l + s * lb, yf + hb)
                Ua, Ub = (l + s * la, yf + ua), (l + s * lb, yf + ub)
                d = .066          # etwas breiter als der First, damit keine zwei Flächen in einer Ebene liegen
                for t in (1, -1):
                    p = [(Ua[0], Ua[1], tm + t * d), (Ub[0], Ub[1], tm + t * d), (B_[0], B_[1], tm + t * d), (A_[0], A_[1], tm + t * d)]
                    q(p if t * s > 0 else p[::-1], 'first_z')
                p = [(A_[0], A_[1], tm + d), (B_[0], B_[1], tm + d), (B_[0], B_[1], tm - d), (A_[0], A_[1], tm - d)]
                q(p if s > 0 else p[::-1], 'first_z')
                if lb > 0:
                    p = [(Ua[0], Ua[1], tm - d), (Ub[0], Ub[1], tm - d), (Ub[0], Ub[1], tm + d), (Ua[0], Ua[1], tm + d)]
                    q(p if s > 0 else p[::-1], 'first_z')
            la, ha, ua = li[-1]
            p = [(l + s * la, yf + ua, tm + d), (l + s * la, yf + ua, tm - d), (l + s * la, yf + ha, tm - d), (l + s * la, yf + ha, tm + d)]
            q(p if s > 0 else p[::-1], 'first_z')


# ====================================================================================================================== Jiangnan
def jiangnan():
    GRUEN = '#2f5a48'
    LAEDEN = [   # Kürzel, Wort, zweite Zeile, Stube, Grund, Schriftfarbe, Schrift, Bauart, Tür
        ('tee', '碧螺春茶庄', None, 'tee', '#1d1a17', GOLD, 'kai', 'eis', 'm'), ('teehaus', '临水茶馆', None, 'teehaus', '#c99f66', '#23402f', 'kai', 'wan', 'l'),
        ('seide', '锦绣丝绸', None, 'stoff', '#1d1a17', GOLD, 'kai', 'eis', 'r'), ('qipao', '旗袍定制', None, 'stoff', '#5a1f1c', '#ecd9a8', 'kai', 'weiss', 'l'),
        ('kuchen', '桂花糕团', None, 'gebaeck', '#c99f66', '#7a1d18', 'kai', 'wan', 'm'), ('schirm', '油纸伞', None, 'schirm', '#26473a', '#efe4c4', 'kai', 'eis', 'l'),
        ('faecher', '折扇庄', None, 'schirm', '#c99f66', '#23211e', 'kai', 'weiss', 'r'), ('buch', '水巷书坊', None, 'buch', '#23302f', '#e9e2cc', 'kai', 'wan', 'r'),
        ('wein', '黄酒坊', None, 'schnaps', '#1d1a17', GOLD, 'kai', 'eis', 'm'), ('nudel', '苏式面馆', None, 'lokal', '#8c241d', '#f4e2b0', 'kai', 'wan', 'l'),
        ('keramik', '青瓷坊', None, 'kunst', '#26473a', '#efe4c4', 'kai', 'weiss', 'm'), ('kraeuter', '本草药铺', None, 'apotheke', '#1d1a17', GOLD, 'kai', 'eis', 'r'),
        ('kaffee', '小桥咖啡', None, 'cafe', '#3b2c22', '#eadfca', 'kai', 'weiss', 'r'), ('obst', '时令水果', None, 'obst', '#c99f66', '#23402f', 'kai', 'wan', 'm'),
        ('markt', '巷口小店', None, 'kiosk', '#e6dfcd', '#7a1d18', 'sc_s', 'weiss', 'l'), ('kunst', '巧手工艺', None, 'kunst', '#1d1a17', GOLD, 'kai', 'wan', 'r')]
    TW, TH = 1.95, .44

    def male(B):
        for k, w, nb, _, gr, fa, sch, _, _ in LAEDEN:
            B.schild('s_' + k, TW, TH, w, gr, fa, sch, gross=.70 if len(w) < 5 else .62, rand=fa if fa == GOLD else None, fett=.006)
        for k, w, gr, fa in (('tee', '茶', '#d9cfb4', '#23402f'), ('teehaus', '茶', '#26473a', '#efe4c4'), ('wein', '酒', '#a32a20', '#f2dfae'), ('nudel', '面', '#d9cfb4', '#8c241d')):          # Tuchfahnen
            B.feld('f_' + k, .46, .95, gr)
            B.kreis(.23, .55, .19, fa, .168)
            B.text(w, .23, .55, .25, fa, 'kai', .012)
            B.recht(0, .05, .46, .025, fa)
            B.recht(0, .885, .46, .025, fa)
        for k, w, gr, fa in (('seide', '绸', '#1d1a17', GOLD), ('schirm', '伞', '#26473a', '#efe4c4'), ('kuchen', '糕', '#c99f66', '#7a1d18'), ('buch', '书', '#23302f', '#e9e2cc'), ('faecher', '扇', '#c99f66', '#23211e'), ('kraeuter', '药', '#1d1a17', GOLD)):
            B.schild('h_' + k, .42, .42, w, gr, fa, 'kai', gross=.74, rand=fa)
        for i, (o, u) in enumerate((('门迎百福', '户纳千祥'), ('和顺满门添百福', '平安二字值千金'))):
            for j, t in enumerate((o, u)):
                B.feld('paar%d%d' % (i, j), .17, 1.25, '#9a211a')
                B.text(t, .085, .625, min(.15, 1.25 / len(t) * .94), '#17110d' if i else '#e2bb62', 'kai', .01, senkrecht=True, zeile=1.10)
        B.feld('fu', .40, .40, '#a01f18')
        B.text('福', .20, .20, .25, '#17110d', 'kai', .012)
        for n in (2, 5, 9, 14, 21, 28, 33):
            B.feld('nr_%d' % n, .24, .16, '#1f4a80')
            B.text('%d号' % n, .12, .08, .085, '#f4f1e8', 'sc_m')

    satz('ostasien_jiangnan', a[0], a[1], male, sorted({l[3] for l in LAEDEN}), ('kai', 'sc_s', 'sc_m'), seite=13.)
    grundstoffe()
    K.foto('putz_w', 'Plaster001', 2.4, tint='wand', hell=.80, schmutz=.8, var=.10, streifen=.95, moos=.08, relief=.7, dreck=(.085, .085, .078), dichte=.42)
    K.foto('putz_g', 'Plaster001', 2.4, tint='wand', hell=.95, schmutz=.35, var=.08, streifen=.95, moos=.05, relief=.7, dreck=(.085, .085, .078), dichte=.42)          # Giebelaufsätze: hoch oben kein Spritzschmutz, gleicher Ton wie die Hauswand darunter
    K.foto('granit', 'Granite002B', .45, schmutz=.8, var=.12, streifen=.3, moos=.15, relief=.6, kante=.012, farbe=(.70, .72, .68), dichte=.5)
    ziegelstein('ziegel_grau', (.185, .19, .19), .24, .055, .006, (.30, .295, .28), .10, dichte=.8)
    HOLZ = (.62, .62, .62)          # Farbe kommt je Haus vom Akzent
    lackholz('holz_j', HOLZ, tint='akzent', dichte=.9, unter=(1.3, 1.5, 1.7))
    lackholz('holz_q', HOLZ, tint='akzent', quer=True, dichte=.7, unter=(1.3, 1.5, 1.7))
    lackholz('sparren', L_('#4d3022'), dichte=.6)
    lackholz('schalung', L_('#5a3b2a'), dichte=.4, bretter=.16)
    lackholz('tor_s', L_('#211d1b'), rau=.5, dichte=1.)
    lackholz('tor_b', HOLZ, tint='akzent', bretter=.13, dichte=.9)
    lackholz('dunkelholz', L_('#3b271c'), dichte=.7)
    lampion()
    Z = Ziegel(.20, 9, .10, 18, [(0, .000), (.10, -.020), (.36, -.020), (.48, .002), (.58, .046), (.74, .060), (.90, .046), (1, .000)], (.74, .055, .004), (.070, .074, .078), tropf=(.23, .062, .10), stufe=.016, siegel='lotos', streu=.14, gruen=.16)
    ziegelmat('ziegel', Z, 27)
    ziegelmat('ziegel_k', Z, 27, flach=True)
    K.farbton('tropf', (.075, .078, .080), rau=.8, schmutz=.5, var=.15)
    K.farbton('first_z', (.072, .075, .078), rau=.85, schmutz=.6, var=.2, dichte=.6)
    ziegelstein('first_r', (.075, .078, .08), .030, .20, .006, (.02, .02, .02), .25, dichte=.8, versatz=0.)          # auf Kante gestellte Ziegel im First
    X = BW / 2
    WEISS = (.60, .60, .57)

    # ---------- Tore und Türen ----------
    def tor(name, gewicht, dach, paar=None, fu=False, W=1.30, H=2.08):
        """Steinernes Torgewände mit schwarzen Flügeln, auf Wunsch unter einem kleinen Ziegeldach auf Ziegelkonsolen"""
        LO = loch(W, H)
        b = K.teil(name, 'eg', art='tuer', loch=LO, sitz=.14, gewicht=gewicht, boden=1, breit=1, bank=0)
        b.quader(-W / 2 - .34, -.14, -.34, W / 2 + .34, 0, .32, 'granit', ohne='hu')
        b.laibung(LO, .30, 'granit', unten=False)
        for s in (-1, 1):
            b.quader(s * (W / 2 + .09) - .09, 0, 0, s * (W / 2 + .09) + .09, H, .045, 'granit', ohne='huo')
        b.quader(-W / 2 - .18, H, 0, W / 2 + .18, H + .20, .045, 'granit', ohne='h')
        vorn(b, -W / 2, 0, W / 2, H, -.30, 'dunkel')
        for s in (-1, 1):
            xa, xb = (-W / 2, -.003) if s < 0 else (.003, W / 2)
            vorn(b, xa, 0, xb, H, -.22, 'tor_s', 'tf%d%d' % (s, bool(fu)))
            x = xb - .11 if s < 0 else xa + .11
            scheibe(b, x, 1.05, .055, -.206, 'messing', 8, 'klopf')
            for i in range(8):          # eiserner Ring
                w0, w1 = R(i * 45), R(i * 45 + 45)
                Q(b, [(x + .062 * math.sin(w0), .97 - .062 * math.cos(w0), -.196), (x + .062 * math.sin(w1), .97 - .062 * math.cos(w1), -.196), (x + .044 * math.sin(w1), .97 - .044 * math.cos(w1), -.196), (x + .044 * math.sin(w0), .97 - .044 * math.cos(w0), -.196)], 'messing', 'ring')
            b.quader(xa, 0, -.22, xb, .14, -.212, 'eisen', ohne='hlru')
            if fu:
                m = (xa + xb) / 2
                Q(b, [(m + .19 * math.cos(R(t)), 1.45 + .19 * math.sin(R(t)), -.211) for t in (-90, 0, 90, 180)], druck('fu', 'x', m - .20, m + .20, 1.25, 1.65, rau=.8, dichte=1.2), 'fu%d' % s)
            if paar is not None:
                cx = s * (W / 2 + .09)
                vorn(b, cx - .085, .40, cx + .085, 1.65, .052, druck('paar%d%d' % (paar, 0 if s > 0 else 1), 'x', cx - .085, cx + .085, .40, 1.65, rau=.85, schmutz=.3, dichte=1.2), 'papier%d%d' % (paar, s))
        if dach:
            b.profil([(0, H + .20), (.09, H + .20), (.09, H + .27), (.16, H + .27), (.16, H + .34), (0, H + .36)], -W / 2 - .20, W / 2 + .20, 'ziegel_grau', enden=True)
            dachl(b, 0, 10, H + .60, .46, 27, Z)
        return b
    tor('eg_tor', 2.4, True, 0)
    tor('eg_tor_b', 2.0, True, None, fu=True)
    tor('eg_tor_c', 1.6, False, 1)
    for i in range(2):          # schmale Haustür aus Holz, auch für niedrige Häuser
        W, H = .98, 1.98
        LO = loch(W, H)
        b = K.teil('eg_pforte' + ('' if not i else '_b'), 'eg', art='tuer', loch=LO, sitz=.12, gewicht=1.8, boden=1, bank=0)
        b.quader(-W / 2 - .18, -.12, -.24, W / 2 + .18, 0, .28, 'granit', ohne='hu')
        b.laibung(LO, .18, 'putz_w', unten=False)
        rahmen(b, -W / 2, 0, W / 2, H, -.24, -.10, .07, 'holz_j')
        if i:
            gi = m_bubu(-W / 2 + .13, .95, -.035, H - .13, 2) + m_bubu(.035, .95, W / 2 - .13, H - .13, 2)
            vorn(b, -W / 2 + .07, .07, W / 2 - .07, H - .07, -.16, gitterstoff('pforte_g', (-W / 2 + .07, .07, W / 2 - .07, H - .07), gi, .024, flaechen=[(-W / 2 + .07, .07, W / 2 - .07, .93), (-W / 2 + .07, .07, -W / 2 + .12, H), (W / 2 - .12, .07, W / 2 - .07, H), (-.035, .07, .035, H), (-W / 2, H - .12, W / 2, H - .07)], rillen=m_kasten(-W / 2 + .15, .18, -.06, .82) + m_kasten(.06, .18, W / 2 - .15, .82) + [(0, .07, 0, H)]))
        else:
            for s in (-1, 1):
                xa, xb = (-W / 2 + .07, 0) if s < 0 else (0, W / 2 - .07)
                vorn(b, xa, .07, xb, H - .07, -.16, 'tor_b', 'pf')
                vorn(b, -.004, .07, .004, H - .07, -.158, 'dunkel') if s > 0 else None
                scheibe(b, (xb - .07) if s < 0 else (xa + .07), 1.0, .04, -.148, 'messing', 8, 'pk')

    # ---------- Fenster ----------
    def gitterfenster(W, H, muster, n=2):
        st, fl, w = [], [(-W / 2, 0, W / 2, .05), (-W / 2, H - .05, W / 2, H)], W / n
        for i in range(n):
            xa = -W / 2 + i * w
            st += muster(xa + .05, .05, xa + w - .05, H - .05)
            fl += [(xa, 0, xa + .05, H), (xa + w - .05, 0, xa + w, H)]
        return st, fl, [(-W / 2 + i * w, 0, -W / 2 + i * w, H, .010) for i in range(1, n)]

    def fenster(name, rolle, W, H, sitz, muster, n, gewicht, haube=0, **meta):
        LO = loch(W, H)
        b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **meta)
        b.laibung(LO, .13, 'putz_w', unten=False)
        b.quader(-W / 2 - .08, -.07, -.13, W / 2 + .08, 0, .07, 'granit', ohne='h')
        st, fl, ri = gitterfenster(W, H, muster, n)
        rahmen(b, -W / 2, 0, W / 2, H, -.13, -.07, .05, 'holz_j')
        vorn(b, -W / 2 + .05, .05, W / 2 - .05, H - .05, -.10, gitterstoff('fg_' + name, (-W / 2, 0, W / 2, H), st, .024, flaechen=fl, rillen=ri))
        if haube:
            dachl(b, 0, haube, H + .38, .34, 27, Z)
        return b
    eis = lambda *q: m_eis(*q, seed=round(q[0] * 10) % 7 + 1, n=9)
    fenster('eg_fenster', 'eg', 1.30, 1.25, .95, eis, 2, 2.0, art='fenster')
    fenster('eg_fenster_b', 'eg', 1.10, 1.15, 1.0, lambda *q: m_bubu(*q, 2), 2, 2.0, art='fenster')
    fenster('eg_fenster_h', 'eg', 1.10, 1.05, .95, lambda *q: m_wan(*q, 2), 2, 1.4, haube=7, art='fenster')
    fenster('eg_schmal', 'eg', .62, .95, 1.10, lambda *q: m_bubu(*q, 2), 1, 1.0, art='fenster')
    fenster('og_klein', 'og', 1.05, 1.10, .85, lambda *q: m_bubu(*q, 2), 2, 2, haube=7, familie='putz')
    fenster('og_klein_b', 'og', .90, 1.10, .85, eis, 2, 2, familie='putz')
    fenster('og_schmal', 'og', .58, 1.0, .90, lambda *q: m_wan(*q, 2), 1, 1.2, familie='putz')
    def mass(name, LO, muster, sitz, gewicht):          # Maßwerkfenster der Gartenmauer: Muster aus Ziegeln und Putz in grauem Ziegelrahmen, dahinter Grün im Schatten
        xs, ys = [p[0] for p in LO], [p[1] for p in LO]
        f = (min(xs), min(ys), max(xs), max(ys))
        b = K.teil(name, 'eg', art='fenster', loch=LO, sitz=sitz, gewicht=gewicht, bank=0)
        b.zug([(.09, 0), (.09, .035), (0, .035), (0, -.12)], LO, 'ziegel_grau')
        Q(b, [(x, y, -.09) for x, y in LO], gitterstoff('mw_' + name, f, muster(*f), .034, grund='loch', farbe=WEISS, tint=None, relief=.03))
    mass('eg_mass_rund', [(.52 * math.cos(R(t)), .52 + .52 * math.sin(R(t))) for t in range(0, 360, 18)], lambda *q: m_eis(*q, seed=5, n=16), 1.05, .9)
    mass('eg_mass_sechs', [(.60 * math.cos(R(t)), .52 + .60 * math.sin(R(t))) for t in range(0, 360, 60)], lambda *q: m_muenze(*q, 4), 1.05, .8)
    mass('eg_mass_vier', loch(1.05, 1.05), lambda *q: m_wan(*q, 4) + m_raute(*q, 2), 1.05, .8)

    # ---------- Läden ----------
    XA = X - .13
    muster = {'eis': oberlicht('ob_eis', -XA, XA, 2.09, 2.42, lambda *q: m_eis(*q, seed=round(q[0] * 7) % 9, n=7), 4), 'wan': oberlicht('ob_wan', -XA, XA, 2.09, 2.42, lambda *q: m_bubu(*q, 1), 4)}
    lackholz('bohlen', HOLZ, tint='akzent', bretter=.19, dichte=.45, unter=(1.3, 1.5, 1.7))
    stillfront('eg_langfenster', langfenster('langfenster', -XA, XA, .12, 2.42, 6, lambda *q: m_wan(*q, 2), farbe=(.110, .052, .030), tint=None), 'holz_j', .8, BW, HE, quer='holz_q')
    stillfront('eg_bohlen', 'bohlen', 'holz_j', .8, BW, HE, quer='holz_q', riegel=(1.98,))
    for key, wort, _, stube, _, _, _, bau, tuer in LAEDEN:
        if bau != 'weiss':
            holzladen(key, wort, stube, tuer, 's_' + key, 'holz_j', muster[bau], BW, HE, TW, TH, 2.44, quer='holz_q')
            continue
        W, H = 2.36, 2.08          # weiße Wand mit breiter Ladenöffnung in Steinrahmen, Tafel darüber
        b = K.teil('eg_' + key, 'eg', art='laden', loch=[(x, y + .10) for x, y in loch(W, H)], rahmen=1, breite=BW, gewicht=1, boden=1, wort=wort, bank=0)
        y0, y1 = .10, .10 + H
        for s in (-1, 1):
            b.quader(s * (W / 2 + .06) - .06, y0, -.16, s * (W / 2 + .06) + .06, y1, .035, 'granit', ohne='huo')
        b.quader(-W / 2 - .12, y1, -.16, W / 2 + .12, y1 + .14, .035, 'granit', ohne='h')
        b.quader(-W / 2 - .12, 0, -.16, W / 2 + .12, .10, .22, 'granit', ohne='hu')
        ladenholz(b, stube, -W / 2, W / 2, y0, y1, -.08, 'holz_j', tuer, bruest=.50, key='st')
        tafelschild(b, 's_' + key, TW, TH, 2.42, .09, 'dunkelholz')
        liegt(b, -X, -X + .004, HE, 0, .002, 'dunkel'), liegt(b, X - .004, X, HE, 0, .002, 'dunkel')

    # Obergeschoss aus Holz: Brüstung mit Füllungen, darüber die ganze Breite Gitterfenster
    OG = 2.9
    for nm, mu, gw in (('og_holz', eis, 1), ('og_holz_b', lambda *q: m_bubu(*q, 2), 1.4), ('og_holz_c', lambda *q: m_wan(*q, 3), 1)):
        b = K.teil(nm, 'og', loch=[(-X, 0), (X, 0), (X, OG), (-X, OG)], voll=1, breite=BW, gewicht=gw, familie='holz', bank=0)
        w, st, fl, ri = 2 * XA / 4, [], [(-XA, .0, XA, .86), (-XA, 2.36, XA, OG)], []
        for i in range(4):
            xa = -XA + i * w
            st += mu(xa + .06, .98, xa + w - .06, 2.26)
            fl += [(xa, .8, xa + .06, 2.4), (xa + w - .06, .8, xa + w, 2.4)]
            ri += m_kasten(xa + .07, .12, xa + w - .07, .78) + [(xa, .86, xa, 2.36, .010)]
        fl += [(-XA, .86, XA, .98), (-XA, 2.26, XA, 2.36)]
        vorn(b, -XA, 0, XA, 2.52, -.03, gitterstoff(nm, (-XA, 0, XA, 2.52), st, .024, flaechen=fl, rillen=ri), nm)
        for s in (-1, 1):
            ecke_vier(b, s, .13, 0, 2.52, -.05, .07, 'holz_j', X)
        b.quader(-XA, .84, -.03, XA, .92, .05, 'holz_q', ohne='hlr')
        b.quader(-X, 2.52, -.05, X, OG, .07, 'holz_q', ohne='hlro')

    # ---------- Pferdekopfgiebel: ein einziger Mauerkörper vom Wandkopf bis über den First, in fünf Absätzen, mit Ziegelkappen ----------
    KB, zh, zv = 8.0, -.30, .02
    F = lambda l, y, t: (l, y, t)
    x1, x2, h1, h2, h3 = 1.45, 2.80, 1.15, 1.92, 2.66
    b = K.teil('krone_ross', 'krone', breite=KB, nur='giebel', rundum=1, gleich=1, gewicht=3)
    U = [(0, 0), (KB, 0), (KB, h1), (KB - x1, h1), (KB - x1, h2), (KB - x2, h2), (KB - x2, h3), (x2, h3), (x2, h2), (x1, h2), (x1, h1), (0, h1)]
    Q(b, [(x, y, zv) for x, y in U], 'putz_g')
    Q(b, [(0, -.12, -.006), (KB, -.12, -.006), (KB, 0, zv), (0, 0, zv)], 'putz_g')
    Q(b, [(x, y, zh) for x, y in reversed(U)], 'putz_g')
    for xa, ya, yb, s in ((x1, h1, h2, -1), (x2, h2, h3, -1), (KB - x1, h1, h2, 1), (KB - x2, h2, h3, 1)):
        seite(b, xa, ya, yb, zh, zv, 'putz_g', s)
    for s, xe in ((-1, 0), (1, KB)):          # Konsolen: der Giebel kragt über die Traufe vor
        ya, vo = -.05, 0.
        for yb, v in ((.22, .12), (.46, .24), (.70, .36), (h1, .48)):
            xa, xb = (xe - v, xe) if s < 0 else (xe, xe + v)
            b.quader(xa, ya, zh, xb, yb, zv, 'putz_g', ohne='or' if s < 0 else 'ol')
            ya, vo = yb, v
    for l0, l1, y in ((-.48, x1, h1), (x1, x2, h2), (x2, KB - x2, h3), (KB - x2, KB - x1, h2), (KB - x1, KB + .48, h1)):
        frei = (l0 != KB - x2 and l0 != KB - x1, l1 != x1 and l1 != x2)
        mauerkappe(b, F, l0, l1, y, zh, zv, Z, auf=frei, putz='putz_g')
    # Guanyin-Haube: geschweifter Giebel der Häuser von Suzhou
    b = K.teil('krone_haube', 'krone', breite=KB, nur='giebel', rundum=1, gleich=1, gewicht=1)
    ob = []
    ob += [(0, .30), (1.3, .30 + 1.3 * .51), (2.25, .30 + 2.25 * .51 + .02)]          # Schulter entlang der Dachneigung
    ob += [(KB / 2 + 1.42 * math.sin(R(w)), 1.72 + 1.20 * math.cos(R(w))) for w in range(-78, 79, 13)]
    ob += [(KB - x, y) for x, y in reversed(ob[:3])]
    U = [(0, 0), (KB, 0)] + ob[::-1]
    Q(b, [(x, y, zv) for x, y in U], 'putz_g')
    Q(b, [(0, -.12, -.006), (KB, -.12, -.006), (KB, 0, zv), (0, 0, zv)], 'putz_g')
    Q(b, [(x, y, zh) for x, y in reversed(U)], 'putz_g')
    pr = [(-.13, zv), (-.13, zv + .05), (0, zv + .05), (0, zv + .14), (.05, zv + .14), (.17, (zh + zv) / 2 + .05), (.26, (zh + zv) / 2 + .04), (.26, (zh + zv) / 2 - .04), (.17, (zh + zv) / 2 - .05), (.05, zh - .14), (0, zh - .14), (0, zh - .05), (-.13, zh - .05), (-.13, zh)]
    ob = [(-.10, ob[0][1] - .05)] + ob[1:-1] + [(KB + .10, ob[-1][1] - .05)]
    nor = []
    for i in range(len(ob)):
        p, q = ob[max(0, i - 1)], ob[min(len(ob) - 1, i + 1)]
        l = math.hypot(q[0] - p[0], q[1] - p[1])
        nor.append((-(q[1] - p[1]) / l, (q[0] - p[0]) / l))
    P = lambda i, k: (ob[i][0] + nor[i][0] * pr[k][0], ob[i][1] + nor[i][1] * pr[k][0], pr[k][1])
    for k in range(len(pr) - 1):
        m, o, u = 'putz_g' if k < 2 or k > 10 else ('ziegel_k' if k in (4, 8) else 'first_z'), b._insel(), 0.
        br = math.hypot(pr[k + 1][0] - pr[k][0], pr[k + 1][1] - pr[k][1])
        for i in range(len(ob) - 1):
            l = math.dist(ob[i], ob[i + 1])
            b.viereck(P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1), m, [(o + u, 0), (o + u + l, 0), (o + u + l, br), (o + u, br)])
            u += l
    for i, s in ((0, 1), (len(ob) - 1, -1)):
        p = [P(i, k) for k in range(len(pr))]
        Q(b, p if s > 0 else p[::-1], 'first_z')
    # dasselbe auf der gemeinsamen Brandwand zweier Häuser: zwei Absätze am First
    b = K.teil('dach_ross', 'dach', art='kamin', brandwand=1, gewicht=1)
    G = lambda l, y, t: (-t, y, l)
    for l0, l1, y0_, y1_ in ((-1.45, -.80, -.75, .62), (.80, 1.45, -.75, .62), (-.80, .80, -.75, 1.22)):
        for t, s in ((.17, 1), (-.17, -1)):
            p = [(l0, y0_, t), (l1, y0_, t), (l1, y1_, t), (l0, y1_, t)]
            Q(b, [G(*c) for c in (p if s > 0 else p[::-1])], 'putz_g')
        for l, s in ((l0, -1), (l1, 1)):
            if abs(l) > 1 or y1_ > 1:
                p = [(l, y0_ if abs(l) > 1 else .62, .17), (l, y0_ if abs(l) > 1 else .62, -.17), (l, y1_, -.17), (l, y1_, .17)]
                Q(b, [G(*c) for c in (p if s > 0 else p[::-1])], 'putz_g')
        mauerkappe(b, G, l0, l1, y1_, -.17, .17, Z, auf=(l0 < 0, l1 > 0), putz='putz_g')

    # ---------- Traufe, First, Vordach, Sockel ----------
    traufe(Z, .50, 27, rund=False, sp=.24, d=.075, balken=(-.27, -.13, .06), stirnbrett='sparren', mat_balken='sparren')
    vordach(Z, 'lauf_vordach', .34, .80, 23, dict(vorn=1, anteil=.6, an=['laden'], ebene=[1], ab=2, gewicht=1, kernton='#4a4d50'))
    b = K.teil('dach_first', 'first', breite=1.6)
    b.profil([(.13, -.10), (.13, .02), (.08, .03), (.08, .06)], 0, 1.6, 'first_z')
    b.profil([(.075, .06), (.065, .24)], 0, 1.6, 'first_r')
    b.profil([(.075, .24), (.075, .27), (-.075, .27), (-.075, .24)], 0, 1.6, 'first_z')
    b.profil([(-.065, .24), (-.075, .06)], 0, 1.6, 'first_r')
    b.profil([(-.08, .06), (-.08, .03), (-.13, .02), (-.13, -.10)], 0, 1.6, 'first_z')
    b = K.teil('dach_first_ende', 'first_ende')
    # das Ende bleibt hinter der Giebelebene: vor einem Pferdekopfgiebel stäke es sonst durch die Mauer
    Q(b, [(x, y, -.012) for x, y in ((-.13, -.10), (.13, -.10), (.13, .02), (.075, .06), (.075, .27), (-.075, .27), (-.075, .06), (-.13, .02))], 'first_z')
    for za, ya, zb_, yb, w0, w1, d0, d1 in ((-.70, .25, -.28, .36, .07, .06, .02, .12), (-.28, .36, -.03, .62, .06, .045, .12, .10)):          # aufgebogenes Ende
        for s in (-1, 1):
            p = [(s * w0, ya - d0, za), (s * w1, yb - d1, zb_), (s * w1, yb, zb_), (s * w0, ya, za)]
            Q(b, p[::-1] if s > 0 else p, 'first_z')
        Q(b, [(-w0, ya, za), (-w1, yb, zb_), (w1, yb, zb_), (w0, ya, za)], 'first_z')
        Q(b, [(w0, ya - d0, za), (w1, yb - d1, zb_), (-w1, yb - d1, zb_), (-w0, ya - d0, za)], 'first_z')
    Q(b, [(-.045, .52, -.03), (.045, .52, -.03), (.045, .62, -.03), (-.045, .62, -.03)], 'first_z')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.037, 0), (.037, .40), (.0, .43)], 0, 2.0, 'granit')

    # ---------- Anbauten ----------
    holzig = ['eg_' + l[0] for l in LAEDEN if l[7] != 'weiss']
    b = K.teil('anbau_lampion', 'anbau', platz='mitte', an=holzig, hoehe=2.46, anteil=.55, wort=0)
    for x in (-1.20, 1.20):
        laterne(b, x, .0, .34, .15)
        b.stab((x, .0, .08), (x, .0, .35), .014, 'eisen')
    for k_ in ('tee', 'teehaus', 'wein', 'nudel'):          # Tuchfahne an der Stange
        b = K.teil('anbau_ausleger_fahne_' + k_, 'anbau', platz='grenze', hoehe=2.04, anteil=.9, bei=['eg_' + k_], einmal=1, wort=0)
        b.stab((0, .72, 0), (0, .74, .66), .03, 'holz_j')
        nasenschild(b, 'f_' + k_, .22, .56, 0, .70, .014, 'dunkelholz', arm=False)
        for z in (.25, .53):
            b.stab((0, .69, z), (0, .74, z), .008, 'eisen')
    for k_ in ('seide', 'schirm', 'kuchen', 'buch', 'faecher', 'kraeuter'):
        b = K.teil('anbau_ausleger_' + k_, 'anbau', platz='grenze', hoehe=2.32, anteil=.7, bei=['eg_' + k_], einmal=1, wort=0)
        b.stab((0, .48, 0), (0, .48, .62), .022, 'eisen')
        for z in (.20, .50):
            b.stab((0, .41, z), (0, .48, z), .01, 'eisen')
        nasenschild(b, 'h_' + k_, .14, .56, 0, .42, .035, 'dunkelholz', arm=False)
    hausnummern(['eg_tor', 'eg_tor_b', 'eg_tor_c'], 1.55, 1.02, (2, 5, 9, 14, 21, 28, 33))
    pflanzen(['eg_pforte', 'eg_pforte_b', 'eg_fenster', 'eg_fenster_b', 'eg_schmal', 'eg_mass_vier'] + holzig, .26)
    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.80, anteil=.16, geschosse='og', an=['putz'])
    klima(b, 0, 0)
    alltag(['eg_' + l[0] for l in LAEDEN], ['eg_pforte', 'eg_pforte_b'], .15, ('hocker_h', 'hocker_h'), zaehler=.14)
    b = K.teil('anbau_bank', 'anbau', platz='mitte', an=['eg_fenster', 'eg_mass_rund'], hoehe=0, anteil=.14)
    b.quader(-.62, .36, .14, .62, .44, .48, 'granit')
    for x in (-.44, .44):
        b.quader(x - .09, 0, .18, x + .09, .36, .44, 'granit', ohne='ou')

    dachkachel('dach', 'dach_schwarz', Z)
    ziegelkachel('mauer', 'grauziegel', 2.0, 8, 32, (.285, .276, .260), (.36, .35, .33), .007, .09, streu_ton=(.12, (.232, .228, .220)), wolke=.10, glatt=.84)
    fotokachel('wand', 'weissputz', 'Plaster001', 2.4, hell=.80, grau=.6)
    AKZ = ['#5e3424', '#6e3d28', '#4c2d20', '#3c271e', '#7a4a2f', '#542b20', '#46352a']
    K.regeln = {
        'feld': [2.5, 3.5], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .42,
        'wand': {'name': 'putz', 'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .13, 'feucht': .55, 'feuchtFarbe': '#7b7f72', 'algen': .24, 'flecken': .07, 'laufspuren': 1, 'farben': ['#fbfaf6', '#f4f2ec', '#efece4', '#f7f5ef', '#e8e6df']},
        'waende': [{'name': 'alt', 'kachel': 'wand', 'mauer': 'mauer', 'gewicht': .40, 'abplatzen': .32, 'feucht': .7, 'feuchtFarbe': '#6e7265', 'algen': .32, 'flecken': .16, 'laufspuren': 1, 'farben': ['#e2dfd3', '#cfccc2', '#dedbd0']}],
        'farben': {'wand': ['#ffffff'], 'akzent': AKZ},
        'dach': {'form': 'sattel', 'neigung': 27, 'ueberstand': .50, 'ortgang': .07, 'brandmauer': .36, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#f0f2f4', '#e2e4e4', '#f4efe6'],
                 'kamine': 0, 'dicke': .09, 'rand': '#55585a', 'unten': '#4d3022', 'first': .09, 'rinne': 0, 'giebelfenster': 0, 'flecken': .2, 'flechten': .22, 'raster': 0, 'zurStrasse': -1},
        'haus': {'breite': [6.5, 11.5], 'traufsprung': .55}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': .8, 'symmetrie': .25, 'tueren': {'abstand': 9, 'mitte': .35, 'wand': 2.4}, 'glas': {'spiegel': .16}, 'hof': {'fenster': .45}}
    kw = dict(wand=(.62, .61, .58), akzent=L_(AKZ[0]), feld=3.0, eg=HE, og=OG)
    A_ = ['eg_' + l[0] for l in LAEDEN]
    schluss(AKZ, [
        ([['eg_tor', 'eg_mass_rund', 'eg_pforte_b', 'eg_fenster', 'eg_tor_c', 'eg_mass_sechs']], {**kw, 'blick': .15}),
        ([[A_[0] + '+anbau_lampion', A_[1], A_[2], A_[3], A_[4], A_[5]], ['og_holz', 'og_holz', 'og_holz_b', 'og_klein', 'og_klein_b', 'og_holz_c']], kw), ([[*A_[6:12]]], kw),
        ([['eg_tor_b', 'eg_fenster_h', 'eg_pforte'], ['og_klein', 'og_klein_b', 'og_schmal']], {**kw, 'krone': 'krone_ross', 'breite': 1100, 'hoehe': 950, 'blick': .2}), ([['eg_tor_b', 'eg_mass_vier', 'eg_schmal']], {**kw, 'krone': 'krone_haube', 'breite': 1100, 'hoehe': 900, 'blick': -.2})], PNG)


# ====================================================================================================================== Jiufen
def teerpappe(datei, breite=2.7, n=1024, seed=11):
    """Dach der alten Bergmannshäuser: geteerte Dachpappe in waagerechten Bahnen, darüber senkrechte Latten; matt schwarz, ausgeblichen und geflickt"""
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n]
    x, y = (xx + .5) / n * breite, (yy + .5) / n * breite

    def wolken(a0, stufen, sd):
        r_, z = np.random.default_rng(sd), np.zeros((n, n), np.float32)
        for q in range(stufen):
            m = a0 * 2 ** q
            g = r_.random((m, m), np.float32)
            t = np.arange(n) / n * m
            i, f = t.astype(int), t - t.astype(int)
            f = f * f * (3 - 2 * f)
            a_, b_, c_, d_ = g[i][:, i], g[i][:, (i + 1) % m], g[(i + 1) % m][:, i], g[(i + 1) % m][:, (i + 1) % m]
            z += ((a_ * (1 - f) + b_ * f) * (1 - f)[:, None] + (c_ * (1 - f) + d_ * f) * f[:, None]) * .5 ** q
        z -= z.mean()
        return z / np.abs(z).max()
    lat, bahn = .45, .90
    dl = np.abs((x / lat) % 1 - .5) * lat          # Abstand zur Bahnmitte, die Latte sitzt am Rand
    latte = np.clip((dl - (lat / 2 - .022)) / .003, 0, 1)
    dn = (y / bahn) % 1 * bahn
    naht = np.clip(1 - np.abs(dn - .004) / .010, 0, 1) * (1 - latte)
    w1, w2, fein = wolken(3, 4, seed + 1), wolken(8, 4, seed + 2), wolken(128, 3, seed + 3)
    ton = .042 * (1 + .30 * w1 + .22 * w2 + .25 * fein) * (1 + .16 * (rnd.random((8, 8))[(y / bahn).astype(int) % 3, (x / lat).astype(int) % 6] - .5))
    rgb = np.stack([ton * 1.02, ton, ton * .97], 2)
    holz_ = np.array([.085, .072, .058]) * (1 + .3 * fein + .3 * w2)[:, :, None]
    rgb = rgb * (1 - latte)[:, :, None] + holz_ * latte[:, :, None]
    rgb *= (1 - .45 * naht)[:, :, None]
    sch = np.clip(1 - np.abs(dl - (lat / 2 - .030)) / .012, 0, 1) * (1 - latte)
    rgb *= (1 - .4 * sch)[:, :, None]
    h = latte * .9 + np.clip(dn / .02, 0, 1) * .12 + w2 * .10 + fein * .05
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.1, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.1
    l = np.sqrt(gx * gx + gy * gy + 1)
    name = 'ostasien_' + datei
    c = nach_srgb(np.clip(rgb, 0, 1).astype(np.float32))
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(K.aus, name + '_n.webp'), np.stack([-gx / l, -gy / l, 1 / l], 2).astype(np.float32) * .5 + .5, 92)
    K.kacheln['pappe'] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'breite': breite}
    K.quellen[name] = {'id': name, 'quelle': 'eigene Rechnung (scripts/blender/ostasien_alt.py, teerpappe)', 'lizenz': 'CC0 1.0'}


def jiufen():
    global HE, BW
    HE, BW, OG = 3.1, 2.8, 2.8
    LAEDEN = [   # Kürzel, Wort, zweite Zeile, Stube, Grund, Schriftfarbe, Schrift, Bauart (holz: Teehausfront, stand: offener Straßenstand), Tür
        ('teehaus', '山景茶坊', None, 'teehaus', '#1c1815', GOLD, 'kai_t', 'holz', 'm'), ('tee', '高山茶行', None, 'tee', '#5a1c18', '#ecd49a', 'kai_t', 'holz', 'l'),
        ('yuyuan', '手工芋圓', '甜湯 仙草', 'lokal', '#7d3f86', '#fff3d8', 'tc', 'stand', 'm'), ('fisch', '魚丸湯', '現做現煮', 'lokal', '#b02a20', '#ffe9a0', 'tc', 'stand', 'l'),
        ('nudel', '紅燒牛肉麵', '小菜', 'lokal', '#f0c93a', '#a01f18', 'tc', 'stand', 'r'), ('ananas', '鳳梨酥', '伴手禮', 'gebaeck', '#e8a92c', '#7a1d18', 'tc_s', 'stand', 'm'),
        ('guo', '草仔粿', '古早味', 'gebaeck', '#2f6b3f', '#fff3c8', 'tc', 'stand', 'r'), ('mochi', '手工麻糬', '花生 芝麻', 'gebaeck', '#f3ead2', '#a01f18', 'tc_s', 'stand', 'l'),
        ('schirm', '油紙傘', None, 'schirm', '#26352f', '#ecdcae', 'kai_t', 'holz', 'r'), ('keramik', '陶藝工坊', None, 'kunst', '#4a3020', '#f0e2c0', 'kai_t', 'holz', 'm'),
        ('laden', '柑仔店', '糖果 童玩 飲料', 'kiosk', '#c8361f', '#fff0b0', 'tc_s', 'stand', 'l'), ('kaffee', '山城咖啡', None, 'cafe', '#2a2522', '#e9dcc0', 'kai_t', 'holz', 'l'),
        ('buch', '舊書店', None, 'buch', '#2a3a3c', '#e9e0c6', 'kai_t', 'holz', 'r'), ('wein', '小酒館', None, 'schnaps', '#1c1815', '#e0563a', 'kai_t', 'holz', 'm'),
        ('kraeuter', '中藥行', None, 'apotheke', '#1c1815', GOLD, 'kai_t', 'holz', 'r'), ('gebaeck', '花生糖', '禮盒 試吃', 'gebaeck', '#b5562a', '#fff0c8', 'tc', 'stand', 'm'),
        ('obst', '新鮮水果', '現打果汁', 'obst', '#2f7a46', '#fff6c8', 'tc', 'stand', 'r')]
    TW, TH = 1.85, .44
    HOCH = [('茶坊', '#1c1815', GOLD, ('teehaus', 'tee')), ('芋圓', '#7d3f86', '#fff3d8', ('yuyuan',)), ('牛肉麵', '#b02a20', '#ffe9a0', ('nudel',)), ('魚丸', '#e8e0c8', '#a01f18', ('fisch',)), ('鳳梨酥', '#e8a92c', '#7a1d18', ('ananas',)), ('麻糬', '#a8324a', '#fff0d8', ('mochi',)),
            ('咖啡', '#2a2522', '#e9dcc0', ('kaffee',)), ('草仔粿', '#2f6b3f', '#fff3c8', ('guo',)), ('民宿', '#28527a', '#f4f2e6', None), ('觀景台', '#e8e0c8', '#23402f', None), ('舊書', '#2a3a3c', '#e9e0c6', ('buch',)), ('中藥', '#1c1815', GOLD, ('kraeuter',))]

    def male(B):
        for k, w, nb, _, gr, fa, sch, bau, _ in LAEDEN:
            if bau == 'stand':
                B.schild('s_' + k, 2.5, .56, w, gr, fa, sch, gross=.72, neben=nb, nschrift='tc_m', lage='rechts')
            else:
                B.schild('s_' + k, TW, TH, w, gr, fa, sch, gross=.72, rand=fa, fett=.008)
        for i, (w, gr, fa, _) in enumerate(HOCH):
            B.schild('v_%d' % i, .46, 1.35 if len(w) > 2 else 1.05, w, gr, fa, 'tc_s' if i % 2 else 'tc', gross=.8)
        B.feld('laterne', .30, .30, '#a81c14')
        B.text('茶', .15, .15, .20, '#1a0f0a', 'kai_t', .012)
        for i, (o, u) in enumerate((('茶香飄四海', '好客迎八方'), ('春風入喜門', '福氣滿華堂'))):
            for j, t in enumerate((o, u)):
                B.feld('paar%d%d' % (i, j), .17, 1.25, '#9a211a')
                B.text(t, .085, .625, .155, '#17110d' if i else '#e2bb62', 'kai_t', .01, senkrecht=True, zeile=1.45)
        for i, (t, gr, fa) in enumerate((('試吃', '#f0c93a', '#a01f18'), ('$50', '#f4efe0', '#a01f18'), ('$35', '#f4efe0', '#1c4a7a'), ('現做', '#b02a20', '#ffe9a0'))):
            B.feld('preis%d' % i, .34, .22, gr)
            B.text(t, .17, .11, .13, fa, 'tc')
        for n in (6, 11, 18, 27, 32, 45):
            B.feld('nr_%d' % n, .26, .16, '#1f5a42')
            B.text('%d號' % n, .13, .08, .085, '#f4f1e8', 'tc_m')

    satz('ostasien_jiufen', a[0], a[1], male, sorted({l[3] for l in LAEDEN}), ('kai_t', 'tc', 'tc_m', 'tc_s'), seite=13.)
    grundstoffe()
    HOLZ = (.62, .62, .62)
    lackholz('holz_f', HOLZ, tint='akzent', rau=.5, dichte=.9, unter=(1.2, 1.3, 1.4))
    lackholz('holz_q', HOLZ, tint='akzent', rau=.5, quer=True, dichte=.7, unter=(1.2, 1.3, 1.4))
    holz('bretter_f', 'wood_planks_grey', 1.6, grund=.50, silber=.25, bretter=.19, brettquer=True, dichte=.7)
    holz('dunkelholz', 'rough_wood', .6, grund=.40, silber=.1, farbe=(.24, .15, .10), dichte=.7)
    lackholz('sparren', L_('#3a2820'), dichte=.6)
    lackholz('schalung', L_('#463026'), dichte=.4, bretter=.16)
    K.foto('beton', 'concrete_wall_003', 2.0, hell=.42, schmutz=.9, var=.12, streifen=.6, moos=.2, dichte=.6)
    K.foto('putz_w', 'Plaster001', 2.0, tint='wand', hell=.75, schmutz=.9, var=.12, streifen=.6, moos=.15, dichte=.6)
    K.foto('bruch', 'castle_wall_slates', 2.0, hell=.26, farbe=(1.02, 1., .94), schmutz=.8, moos=.2, relief=1.2, dichte=.7)
    K.foto('blech', 'worn_corrugated_iron', 1.2, schmutz=.7, relief=1., dichte=.6)
    K.farbton('alu', (.40, .41, .41), rau=.4, schmutz=.5, var=.08)
    K.farbton('edelstahl', (.50, .51, .51), rau=.3, schmutz=.4, var=.06)
    K.farbton('pappe_k', (.045, .043, .041), rau=.95, schmutz=.4, var=.3)
    K.farbton('gruen_e', (.05, .16, .11), rau=.5, schmutz=.5, var=.1)
    lampion()
    lampion('laterne_g', (.62, .30, .05))
    stoffbahn('mk_rot', (.42, .05, .035), muster=((.62, .58, .50), .36))
    stoffbahn('mk_gruen', (.05, .20, .09), muster=((.60, .46, .08), .42))
    stoffbahn('mk_wein', (.22, .035, .035))
    X = BW / 2

    # ---------- Wohnhaus: Tür, Fenster, Bretterwand ----------
    def oeffnung(name, rolle, W, H, sitz, gewicht, stoff, tief=.12, **meta):
        LO = loch(W, H)
        b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **meta)
        b.laibung(LO, tief, stoff, unten=False)
        return b, LO
    for i, (fa, gi) in enumerate((('holz_f', 1), ('gruen_e', 0), ('holz_f', 2))):
        W, H = 1.02, 2.02
        b, LO = oeffnung('eg_tuer' + ('', '_b', '_c')[i], 'eg', W, H, .15, 2, 'putz_w', .20, art='tuer', boden=1, bank=0)
        b.quader(-W / 2 - .22, -.15, -.24, W / 2 + .22, 0, .34, 'beton', ohne='hu')
        rahmen(b, -W / 2, 0, W / 2, H, -.22, -.08, .07, fa)
        st = m_feld(-W / 2 + .13, .95, W / 2 - .13, H - .13, 4, 5) if gi else []
        fl = [(-W / 2 + .07, .07, W / 2 - .07, .92), (-W / 2 + .07, .07, -W / 2 + .13, H), (W / 2 - .13, .07, W / 2 - .07, H), (-W / 2, H - .13, W / 2, H)] if gi else [(-W / 2, 0, W / 2, H)]
        vorn(b, -W / 2 + .07, .07, W / 2 - .07, H - .07, -.15, gitterstoff('tuer_%d' % i, (-W / 2 + .07, .07, W / 2 - .07, H - .07), st, .024, flaechen=fl, rillen=m_kasten(-W / 2 + .16, .18, W / 2 - .16, .84) + ([(0, .07, 0, H)] if gi != 1 else []) + (m_kasten(-W / 2 + .16, 1.0, W / 2 - .16, 1.85) if not gi else []), farbe=None if gi else (.05, .16, .11), tint='akzent' if gi else None))
        scheibe(b, W / 2 - .13, 1.0, .032, -.13, 'messing', 8, 'knauf')
        if i != 1:          # Spruchpaar aus rotem Papier
            for s in (-1, 1):
                cx = s * (W / 2 + .12)
                vorn(b, cx - .085, .5, cx + .085, 1.75, .008, druck('paar1%d' % (0 if s > 0 else 1), 'x', cx - .085, cx + .085, .5, 1.75, rau=.85, schmutz=.35, dichte=1.2), 'papier%d' % s)

    def fenster(name, rolle, W, H, sitz, gewicht, art_, stoff='putz_w', **meta):
        b, LO = oeffnung(name, rolle, W, H, sitz, gewicht, stoff, **meta)
        b.quader(-W / 2 - .06, -.06, -.12, W / 2 + .06, 0, .07, 'beton', ohne='h')
        if art_ == 'holz':
            n = 2 if W < 1.3 else 4
            st, fl = [], [(-W / 2, 0, W / 2, .05), (-W / 2, H - .05, W / 2, H)]
            for i in range(n):
                xa = -W / 2 + i * W / n
                st += m_feld(xa + .05, .05, xa + W / n - .05, H - .05, 2, 4)
                fl += [(xa, 0, xa + .045, H), (xa + W / n - .045, 0, xa + W / n, H)]
            vorn(b, -W / 2, 0, W / 2, H, -.10, gitterstoff('ff_' + name, (-W / 2, 0, W / 2, H), st, .020, flaechen=fl, rillen=[(-W / 2 + i * W / n, 0, -W / 2 + i * W / n, H, .010) for i in range(1, n)]))
        else:
            b.fenster(LO, .09, 'alu', 'glas', nx=2 if W < 1.5 else 3, ny=1, rb=.045)
        if art_ == 'gitter':
            kaefig(b, -W / 2 - .04, W / 2 + .04, -.02, H + .04, .22, 'alu', nx=7)
        return b
    fenster('eg_fenster', 'eg', 1.30, 1.15, .95, 2, 'holz', art='fenster')
    fenster('eg_fenster_b', 'eg', 1.20, 1.05, 1.0, 2, 'gitter', art='fenster')
    fenster('eg_schmal', 'eg', .60, .85, 1.15, 1, 'alu', art='fenster')
    fenster('og_holz', 'og', 1.70, 1.25, .85, 2, 'holz', familie='putz')
    fenster('og_alu', 'og', 1.50, 1.20, .85, 2, 'alu', familie='putz')
    fenster('og_gitter', 'og', 1.30, 1.20, .85, 1.4, 'gitter', familie='putz')

    # ---------- Läden ----------
    XA = X - .13
    K.foto('rollo', 'painted_metal_shutter', 1.6, hell=.34, farbe=(1.12, .98, .84), schmutz=.9, dichte=.45)
    lackholz('bohlen', HOLZ, tint='akzent', bretter=.17, dichte=.45, rau=.5, unter=(1.2, 1.3, 1.4))
    stillfront('eg_bohlen', 'bohlen', 'holz_f', .7, BW, HE, yo=2.36, yb=2.80, quer='holz_q', oben='bretter_f', sockel='beton', riegel=(.50, 1.72))
    stillfront('eg_rolltor', 'rollo', 'holz_f', .6, BW, HE, yo=2.36, yb=2.80, quer='holz_q', oben='bretter_f', sockel='beton', z=-.07)
    ob = oberlicht('ob_f', -XA, XA, 2.07, 2.36, lambda *q: m_feld(*q, 3, 2), 5, grund='papier')
    for nr, (key, wort, _, stube, _, _, _, bau, tuer) in enumerate(LAEDEN):
        if bau == 'holz':
            holzladen(key, wort, stube, tuer, 's_' + key, 'holz_f', ob, BW, HE, TW, TH, 2.38, sockel='beton', y1=2.0, yo=2.36, yb=2.80, quer='holz_q', oben='bretter_f')
            continue
        W, H = 2.44, 2.16          # offener Stand: keine Scheibe, Theke zur Straße mit Preistafeln
        b = K.teil('eg_' + key, 'eg', art='laden', loch=loch(W, H + .04), rahmen=1, breite=BW, gewicht=1, boden=1, wort=wort, bank=0)
        y1 = H + .04
        for s in (-1, 1):
            seite(b, s * W / 2, 0, y1, -.34, 0, 'putz_w', -s, 'sls%d' % s)
        liegt(b, -W / 2, W / 2, y1, -.34, 0, 'beton', -1, 'slo')
        liegt(b, -W / 2, W / 2, .03, -.34, .0, 'beton', 1, 'slu')
        vorn(b, -W / 2, .0, W / 2, y1, -.34, stubenglas(stube, 0., .02, glas=0., hell=1.15), 'stand')
        th0, th1 = {'l': (-.35, 1.16), 'm': (-1.16, .42), 'r': (-1.16, .35)}[tuer]
        b.quader(th0, 0, -.33, th1, .82, .16, 'holz_f' if nr % 2 else 'edelstahl', ohne='hu')
        b.quader(th0 - .03, .82, -.33, th1 + .03, .87, .20, 'edelstahl', ohne='hu')
        for i, x in enumerate((th0 + .32, th1 - .32)):
            p = (nr + i * 2) % 4
            vorn(b, x - .17, .50, x + .17, .72, .166, druck('preis%d' % p, 'x', x - .17, x + .17, .50, .72, rau=.7, dichte=1.1), 'pr%d' % i)
        schildkasten(b, 's_' + key, -1.25, 2.26, 1.25, 2.82, .0, .13)
        liegt(b, -X, -X + .004, HE, 0, .002, 'dunkel'), liegt(b, X - .004, X, HE, 0, .002, 'dunkel')

    # ---------- Obergeschoss der Teehäuser: ganze Breite Fensterband aus dunklem Holz, dahinter rote Laternen ----------
    for i, (nm, gw) in enumerate((('og_tee', 2), ('og_tee_b', 1.4))):
        b = K.teil(nm, 'og', loch=[(-X, 0), (X, 0), (X, OG), (-X, OG)], voll=1, breite=BW, gewicht=gw, familie='tee', bank=0)
        for s in (-1, 1):
            ecke_vier(b, s, .11, 0, OG, -.05, .07, 'holz_f', X)
        xi = X - .11
        vorn(b, -xi, 0, xi, .78, .0, 'bretter_f', 'brett%d' % i)
        b.quader(-xi, .78, -.06, xi, .86, .10, 'holz_q', ohne='hlr')
        st, n = [], 4
        for q in range(n):
            xa = -xi + q * 2 * xi / n
            st += m_feld(xa + .045, .91, xa + 2 * xi / n - .045, 2.22, 2 if i else 3, 5)
        vorn(b, -xi, .86, xi, 2.27, -.04, gitterstoff(nm, (-xi, .86, xi, 2.27), st, .022, flaechen=[(-xi + q * 2 * xi / n - .035, .86, -xi + q * 2 * xi / n + .035, 2.27) for q in range(n + 1)] + [(-xi, .86, xi, .91), (-xi, 2.22, xi, 2.27)], grund=('teehaus', .25 * i, .20), farbe=(.075, .034, .020), tint=None), nm)
        b.quader(-xi, 2.27, -.04, xi, 2.36, .04, 'holz_q', ohne='hlr')
        vorn(b, -xi, 2.36, xi, OG, .0, 'bretter_f', 'brettob')

    # ---------- Traufe: Kanthölzer unter schwarzer Pappe ----------
    ue, tn = .55, math.tan(R(16))
    b = K.teil('sims', 'sims', breite=1.8, traufe=1)
    yr = lambda z: .04 - z * tn
    Q(b, [(1.8, yr(ue) - .07, ue), (0, yr(ue) - .07, ue), (0, -.04, 0), (1.8, -.04, 0)], 'schalung', 'schal')
    for i in range(4):
        x, w = (i + .5) * .45, .035
        for xs, s in ((x + w, 1), (x - w, -1)):
            p = [(xs, yr(ue) - .17, ue - .05), (xs, -.14, 0), (xs, -.04, 0), (xs, yr(ue) - .07, ue - .05)]
            Q(b, p if s > 0 else p[::-1], 'sparren', 'sp%d' % s)
        Q(b, [(x - w, -.14, 0), (x + w, -.14, 0), (x + w, yr(ue) - .17, ue - .05), (x - w, yr(ue) - .17, ue - .05)], 'sparren', 'spu')
        vorn(b, x - w, yr(ue) - .17, x + w, yr(ue) - .07, ue - .05, 'sparren', 'spst')
    b.quader(0, yr(ue) - .11, ue - .01, 1.8, yr(ue + .02) + .035, ue + .02, 'sparren', ohne='lrh')
    Q(b, [(0, yr(ue + .02) + .036, ue + .02), (1.8, yr(ue + .02) + .036, ue + .02), (1.8, yr(ue - .3) + .036, ue - .3), (0, yr(ue - .3) + .036, ue - .3)], 'pappe_k', 'kante')
    for i in range(4):          # Latten auf der Pappe enden an der Traufe
        x = (i + .5) * .45
        b.quader(x - .02, yr(ue + .02) + .03, ue - .06, x + .02, yr(ue + .02) + .075, ue + .035, 'sparren', ohne='hu')
    ohne_vorsprung(b)
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.05, 0), (.05, .52), (.0, .57)], 0, 2.0, 'bruch')

    # ---------- Läufe: Laternenkette, Balkon, Blechdach ----------
    b = K.teil('lauf_laternen', 'lauf', breite=1.9, ebene=[1], vorn=1, anteil=.95, ab=2, ecke=0, gruppe='vor', gewicht=2.4, kern=0)
    b.quader(0, .56, .50, 1.9, .575, .515, 'eisen', ohne='lr')
    b.stab((.95, .565, 0), (.95, .565, .51), .018, 'eisen')
    for x in (.475, 1.425):
        laterne(b, x, .565, .508, .16, n=12, lang=.24)
    b = K.teil('lauf_balkon', 'lauf', breite=1.4, ebene=[1], anteil=.95, ab=2, familien=['tee'], gruppe='vor', gewicht=1.4, vorn=1, kernton='#4a3228', kern=[[0, -.14], [.85, -.14], [.85, .95], [0, .95]])
    b.quader(0, -.12, 0, 1.4, .0, .85, 'holz_q', ohne='hlr')
    gb = [q for s_ in (m_bubu(.05, .22, .67, .80, 1), m_bubu(.73, .22, 1.35, .80, 1)) for q in s_]
    st = [(p[0], p[1], p[2], p[3]) for p in gb]
    for (ax, ay, bx, by) in st:
        if abs(ax - bx) > abs(ay - by):
            b.quader(min(ax, bx), ay - .013, .80, max(ax, bx), ay + .013, .83, 'holz_f', ohne='lr')
        else:
            b.quader(ax - .013, min(ay, by), .804, ax + .013, max(ay, by), .826, 'holz_f', ohne='ou')
    b.quader(0, .84, .77, 1.4, .91, .86, 'holz_q', ohne='lr')
    b.quader(0, .10, .78, 1.4, .16, .85, 'holz_q', ohne='lr')
    b.quader(-.0, 0, .77, .07, .84, .86, 'holz_f', ohne='ou')
    b.stab((.70, .88, .85), (.70, .88, 1.04), .018, 'eisen')
    laterne(b, .70, .88, 1.03, .16, n=12, lang=.22)
    b = K.teil('lauf_blech', 'lauf', breite=1.4, ebene=[1], anteil=.95, ab=2, gruppe='vor', gewicht=.9, vorn=1, an=['laden'], kernton='#5a5652', kern=[[.08, .315], [.95, .04], [.95, .10], [.08, .395]])
    Q(b, [(0, .06, .95), (1.4, .06, .95), (1.4, .38, 0), (0, .38, 0)], 'blech', 'bl')
    Q(b, [(1.4, .045, .95), (0, .045, .95), (0, .365, 0), (1.4, .365, 0)], 'blech', 'blu')
    vorn(b, 0, .02, 1.4, .07, .952, 'blech', 'bls')
    b.stab((.7, .36, .0), (.7, .05, .92), .035, 'eisen')
    b.stab((.7, -.22, .0), (.7, .05, .80), .025, 'eisen')

    # ---------- Anbauten ----------
    hz, sd = ['eg_' + l[0] for l in LAEDEN if l[7] == 'holz'], ['eg_' + l[0] for l in LAEDEN if l[7] == 'stand']
    b = K.teil('anbau_lampion', 'anbau', platz='mitte', an=hz, hoehe=2.44, anteil=.75, wort=0)
    for x in (-1.10, 1.10):
        laterne(b, x, .0, .36, .17)
        b.stab((x, .0, .06), (x, .0, .37), .014, 'eisen')
    b = K.teil('anbau_lampion_tee', 'anbau', platz='mitte', an=['eg_teehaus', 'eg_tee', 'eg_tuer'], hoehe=2.42, anteil=.5, wort=0)
    laterne(b, -.95, .0, .34, .20, 'laterne_g')
    b.stab((-.95, .0, .0), (-.95, .0, .35), .014, 'eisen')
    for i, m in enumerate(('mk_rot', 'mk_gruen', 'mk_wein')):
        b = K.teil('anbau_markise_%d' % i, 'anbau', platz='mitte', an=sd, hoehe=2.12, anteil=.30, vorn=1, wort=0)
        markise(b, -1.24, 1.24, .27, .80, m, fall=.26, volant=.13)
    for i, (w, _, _, bei) in enumerate(HOCH):          # senkrechte Leuchtkästen quer zur Gasse, in zwei Höhen
        h = 1.35 if len(w) > 2 else 1.05
        kw = dict(bei=['eg_' + k for k in bei], einmal=1) if bei else dict(an=['putz', 'tee'], einmal=1)
        b = K.teil('anbau_ausleger_hoch_%d' % i, 'anbau', platz='grenze', geschosse='og', hoehe=.55 + .12 * (i % 3), anteil=.75 if bei else .06, wort=w, **({'bei': kw['bei']} if bei else {}), einmal=1)
        nasenschild(b, 'v_%d' % i, .16, .62, 0, h, .12)
    for i in range(6):
        n = (6, 11, 18, 27, 32, 45)[i]
        b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['eg_tuer', 'eg_tuer_b', 'eg_tuer_c'], hoehe=1.92, anteil=.5, einmal=1, vorn=1, beiLaden=0, wort=0)
        vorn(b, .72, 0, .98, .16, .012, druck('nr_%d' % n, 'x', .72, .98, 0, .16, rau=.3, schmutz=.35, dichte=1.8))
        b.quader(.72, 0, 0, .98, .16, .0118, 'metall', ohne='hv')
    pflanzen(['eg_tuer', 'eg_tuer_b', 'eg_tuer_c', 'eg_fenster', 'eg_fenster_b', 'eg_schmal'], .45)
    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.80, anteil=.30, geschosse='og', an=['putz'])
    klima(b, 0, 0)
    alltag(hz + sd, ['eg_tuer', 'eg_tuer_b', 'eg_tuer_c'], .20, zaehler=.18)
    b = K.teil('dach_tank', 'dach', art='tank', gewicht=1, nur='flach')          # Edelstahltank auf Gestell
    b.dreh([(.55, 0), (.55, 1.15), (.42, 1.32), (.10, 1.38), (0, 1.38)], 0, 0, 16, 'edelstahl', y0=.6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.stab((sx * .4, 0, sz * .4), (sx * .4, .6, sz * .4), .05, 'eisen')
    b.quader(-.5, .55, -.5, .5, .6, .5, 'eisen')

    # ---------- Flächen und Regeln ----------
    teerpappe('teerpappe')
    fotokachel('blech', 'rostblech', 'rusty_corrugated_iron', 2.4, orm=True)
    fotokachel('putz', 'bergputz', 'damaged_plaster', 2.6, hell=.75, grau=.7)
    fotokachel('bretter', 'schwarzbretter', 'wood_planks_grey', 2.0, hell=.55, grau=.4)
    fotokachel('bruchwand', 'bruchstein', 'castle_wall_slates', 2.4, hell=.30, grau=.2)
    fotokachel('beton', 'bergbeton', 'concrete_wall_003', 2.6, hell=.62, grau=.4)
    AKZ = ['#4a2c20', '#5c3524', '#38251d', '#6a3a26', '#43302a', '#2e221d']
    K.regeln = {
        'feld': [2.3, 3.3], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .42,
        'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': 1, 'feuchtFarbe': '#4f554a', 'algen': .6, 'flecken': .45, 'laufspuren': 1, 'farben': ['#d8d2c2', '#cfd0c4', '#c2cbbf', '#ddd3b8', '#c9c4b8'], 'eg': 'bruch', 'egAnteil': .25},
        'waende': [{'name': 'bretter', 'kachel': 'bretter', 'gewicht': .7, 'abplatzen': 0, 'feucht': .5, 'algen': .12, 'flecken': .4, 'farben': ['#6a5244', '#574438', '#7a5c48'], 'familien': ['tee']},
                   {'name': 'beton', 'kachel': 'beton', 'gewicht': .5, 'abplatzen': 0, 'feucht': .9, 'algen': .5, 'flecken': .35, 'laufspuren': 1, 'farben': ['#c9c8c0', '#b8b8b0']},
                   {'name': 'bruch', 'kachel': 'bruchwand', 'nur': 'eg', 'abplatzen': 0, 'feucht': .5, 'algen': .4, 'farben': ['#ffffff']}],
        'farben': {'wand': ['#d8d2c2'], 'akzent': AKZ},
        'dach': {'form': 'sattel', 'formen': [['sattel', 4], ['flach', 1.1]], 'neigung': 16, 'ueberstand': .55, 'ortgang': .30, 'kachel': 'pappe', 'farbe': '#ffffff', 'farben': ['#ffffff', '#e8e4de', '#f4f4f4'],
                 'kacheln': [{'kachel': 'blech', 'gewicht': .35, 'blech': 1, 'formen': ['sattel'], 'farben': ['#b8a898', '#9a9a98', '#8fa6a8']}],
                 'kamine': 1, 'dicke': .07, 'rand': '#3a2a22', 'unten': '#3e2b22', 'first': .10, 'rinne': 0, 'giebelfenster': .5, 'flecken': .35, 'flechten': .2, 'raster': 0, 'attika': .8},
        'haus': {'breite': [5.0, 9.0], 'traufsprung': 1.0}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .1, 'tueren': {'abstand': 7, 'mitte': .3, 'wand': 2.3}, 'glas': {'spiegel': .16}, 'hof': {'fenster': .6}}
    kw = dict(wand=(.52, .50, .42), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
    schluss(AKZ, [
        ([[hz[0] + '+anbau_lampion', sd[0], hz[1], sd[1], sd[2] + '+anbau_markise_0', hz[2]], ['og_tee', 'og_tee_b', 'og_tee', 'og_holz', 'og_gitter', 'og_alu']], kw),
        ([[sd[3], hz[3] + '+anbau_lampion', sd[4], hz[4], sd[5] + '+anbau_markise_1', hz[5]]], kw), ([[sd[6], hz[6], sd[7], hz[7], sd[8]]], kw),
        ([['eg_tuer', 'eg_fenster', 'eg_tuer_b', 'eg_fenster_b', 'eg_tuer_c']], {**kw, 'blick': .15})], PNG)


# ====================================================================================================================== Hanok
def maeander(pfad, w, h, ppm=300):
    """Band aus rotem Ziegel mit weißem Mäander, wie an den Straßenmauern von Bukchon"""
    W, H = int(w * ppm), int(h * ppm)
    b, u = np.zeros((H, W), np.float32), h * 1.02
    n = max(1, round(w / u))
    u = w / n
    zug = [(0, .10, 1, .10), (.10, .10, .10, .88), (.10, .88, .84, .88), (.84, .88, .84, .30), (.84, .30, .34, .30), (.34, .30, .34, .66), (.34, .66, .60, .66)]
    for i in range(n):
        for x0, y0, x1, y1 in zug:
            oh._strich(b, ppm, (i + x0) * u, y0 * h, (i + x1) * u, y1 * h, .040)
    yy, xx = np.mgrid[0:H, 0:W]
    rnd = np.random.default_rng(4)
    reihe_ = (yy / ppm / .062).astype(int)
    fug = (np.abs((yy / ppm / .062) % 1 - .5) > .45) | (np.abs(((xx / ppm / .20) + .5 * (reihe_ % 2)) % 1 - .5) > .485)
    ton = 1 + (rnd.random((40, 200))[reihe_ % 40, ((xx / ppm / .20) + .5 * (reihe_ % 2)).astype(int) % 200] - .5) * .3
    rot = np.array([.26, .062, .036])[None, None, :] * ton[:, :, None] * np.where(fug, .72, 1.)[:, :, None]
    c = rot * (1 - b)[:, :, None] + np.array([.62, .60, .55])[None, None, :] * b[:, :, None]
    schreibe(pfad, nach_srgb(np.clip(c, 0, 1).astype(np.float32)))
    return pfad


def hanok():
    global HE, BW
    HE, BW = 3.1, 2.7
    LAEDEN = [   # Kürzel, Wort, Stube, Grund, Schriftfarbe, Schrift, Tür
        ('chat', '전통찻집', 'teehaus', '#2a1d15', '#ecdcae', 'kr_p', 'm'), ('hanbok', '고운 한복', 'stoff', '#cfa56c', '#231a14', 'kr_s', 'l'), ('ttok', '우리 떡집', 'gebaeck', '#e8dfc8', '#7a1d18', 'kr_s', 'r'),
        ('guksu', '손칼국수', 'lokal', '#cfa56c', '#231a14', 'kr_p', 'l'), ('hansik', '한정식', 'lokal', '#2a1d15', '#ecdcae', 'kr_s', 'm'), ('ton', '도자기 공방', 'kunst', '#e8dfc8', '#231a14', 'kr_d', 'r'),
        ('hanji', '부채와 우산', 'schirm', '#26473a', '#efe4c4', 'kr_p', 'l'), ('buch', '골목책방', 'buch', '#23303a', '#e9e2cc', 'kr_d', 'm'), ('yak', '한약방', 'apotheke', '#2a1d15', '#ecdcae', 'kr_s', 'r'),
        ('sul', '전통주', 'schnaps', '#cfa56c', '#231a14', 'kr_p', 'm'), ('kaffee', '한옥 카페', 'cafe', '#24272a', '#eee6d2', 'kr_d', 'l'), ('bingsu', '팥빙수', 'cafe', '#8c2a20', '#f6ead0', 'kr_d', 'r'),
        ('maedup', '매듭공방', 'stoff', '#e8dfc8', '#7a1d18', 'kr_p', 'r'), ('sopum', '소품가게', 'kunst', '#2f4a5a', '#f0ead6', 'kr_d', 'l'), ('kkot', '꽃집', 'blumen', '#e8dfc8', '#2f5a3a', 'kr_d', 'm'), ('yakgwa', '약과 한과', 'gebaeck', '#cfa56c', '#231a14', 'kr_s', 'm')]
    TW, TH = 1.60, .38

    def male(B):
        for k, w, _, gr, fa, sch, _ in LAEDEN:
            B.schild('s_' + k, TW, TH, w, gr, fa, sch, gross=.66 if sch != 'kr_p' else .84, fett=.012 if sch == 'kr_p' else 0.)
        for k, w, gr, fa, sch in (('chat', '찻집', '#2a1d15', '#ecdcae', 'kr_p'), ('hanbok', '한복', '#cfa56c', '#231a14', 'kr_s'), ('guksu', '국수', '#e8dfc8', '#7a1d18', 'kr_p'), ('buch', '책방', '#23303a', '#e9e2cc', 'kr_d'), ('kaffee', '카페', '#24272a', '#eee6d2', 'kr_d'), ('ttok', '떡', '#8c2a20', '#f6ead0', 'kr_s'), ('sul', '술', '#e8dfc8', '#231a14', 'kr_p')):
            B.schild('h_' + k, .34, .72 if len(w) > 1 else .40, w, gr, fa, sch, gross=.75, fett=.012 if sch == 'kr_p' else 0.)
        for j, t in enumerate(('立春大吉', '建陽多慶')):          # Papier zum Frühlingsanfang, in Korea bis heute mit chinesischen Zeichen
            B.feld('paar0%d' % j, .15, .74, '#e9e2cc')
            B.text(t, .075, .37, .135, '#17130f', 'kai_t', .012, senkrecht=True, zeile=1.25)
        for n in (4, 7, 13, 19, 26, 31, 38):
            B.feld('nr_%d' % n, .24, .24, '#1d4f8a')
            B.text(str(n), .12, .10, .13, '#f4f1e8', 'kr_m')
            B.recht(.02, .185, .20, .012, '#f4f1e8')
        B.bild('maeander', BW, .42, maeander(os.path.join(oh.LAGER, 'maeander.png'), BW, .42))

    satz('ostasien_hanok', a[0], a[1], male, sorted({l[2] for l in LAEDEN}), ('kr_s', 'kr_d', 'kr_m', 'kr_p', 'kai_t'), seite=13.)
    grundstoffe()
    WEISS = (.60, .585, .54)
    K.foto('granit', 'Granite002B', .45, schmutz=.6, var=.12, streifen=.2, relief=.8, kante=.012, farbe=(.98, .93, .84), dichte=.55)
    ziegelstein('quader', (.36, .335, .29), .30, .21, .034, WEISS, .20, dichte=.75, tex='Granite002B', tief=.016)          # Sagoseok: gespitzte Granitwürfel, breite weiße Fugen
    ziegelstein('ziegel_r', (.27, .068, .040), .21, .068, .013, WEISS, .16, dichte=.8, tief=.007)
    ziegelstein('ziegel_s', (.055, .058, .062), .23, .070, .013, WEISS, .16, dichte=.8, tief=.007)
    K.foto('putz_h', 'Plaster001', 2.0, hell=.68, farbe=(1.02, 1., .95), schmutz=.35, var=.05, streifen=.2, dichte=.5)
    HOLZ = (.62, .62, .62)
    lackholz('holz_h', HOLZ, tint='akzent', rau=.55, dichte=.9, unter=(.95, 1.05, 1.15), abrieb=.3)
    lackholz('holz_q', HOLZ, tint='akzent', rau=.55, quer=True, dichte=.75, unter=(.95, 1.05, 1.15), abrieb=.3)
    lackholz('tor_h', HOLZ, tint='akzent', rau=.55, bretter=.145, dichte=1., abrieb=.3)
    lackholz('sparren', L_('#6f4227'), dichte=.6)
    lackholz('schalung', (.50, .485, .44), dichte=.35, abrieb=0.)          # weißer Lehm zwischen den Sparren
    lackholz('dunkelholz', L_('#4b2f22'), dichte=.7)
    K.farbton('weiss_h', (.64, .62, .56), rau=.8, schmutz=.4, var=.1, dichte=.8)
    lampion('laterne_w', (.68, .60, .42))
    Z = Ziegel(.30, 6, .30, 6, [(0, .000), (.12, -.026), (.38, -.026), (.51, .004), (.56, .056), (.67, .088), (.83, .088), (.94, .056), (1, .000)], (.75, .080, .010), (.098, .106, .114), stufe=.020, siegel='kalk', streu=.13, gruen=.06)
    ziegelmat('ziegel', Z, 30)
    K.farbton('first_z', (.100, .106, .112), rau=.8, schmutz=.5, var=.15, dichte=.7)
    X = BW / 2
    PF, YP = .10, 2.42          # halbe Pfostenbreite, Unterkante des Rähms

    def feld(name, art, gewicht, **meta):
        """Ein Feld des Fachwerks: Pfosten an den Rändern, Rähm oben, darüber weißer Putz zwischen den Sparren"""
        b = K.teil(name, 'eg', art=art, loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, gewicht=gewicht, boden=1, bank=0, **meta)
        b.quader(-X, YP, -.05, X, YP + .20, .08, 'holz_q', ohne='hlr')
        vorn(b, -X, YP + .20, X, HE, .0, 'putz_h', 'oben')
        return b

    def pfosten(b, y0, zv=.075):
        for s in (-1, 1):
            ecke_vier(b, s, PF, y0, YP, -.05, zv, 'holz_h', X)

    def mauer(b, x0, x1, lagen, z=.07, key='m'):
        """Straßenmauer: Lagen [(y0, y1, Stoff, Vorsprung)], oben eine weiße Schräge an die Wand zurück; die Enden sind geschlossen"""
        for i, (y0, y1, stoff, v) in enumerate(lagen):
            m = druck('maeander', 'x', -X, X, y0, y1, rau=.85, schmutz=.35, dichte=.9) if stoff == 'maeander' else stoff
            vorn(b, x0, y0, x1, y1, z + v, m, '%s%d_%s' % (key, i, stoff))
            for x, s in ((x0, -1), (x1, 1)):
                seite(b, x, y0, y1, -.02, z + v, 'quader' if stoff == 'maeander' else stoff, s, key + 'e%d%s' % (i, stoff))
            if i + 1 < len(lagen) and lagen[i + 1][3] < v:
                liegt(b, x0, x1, y1, z + lagen[i + 1][3], z + v, 'granit', 1, key + 'absatz')
        y = lagen[-1][1]
        Q(b, [(x0, y, z + lagen[-1][3]), (x1, y, z + lagen[-1][3]), (x1, y + .05, 0), (x0, y + .05, 0)], 'weiss_h', key + 'schraeg')
        return y + .05

    def hochfenster(b, x0, x1, y0, y1, name, stern):
        """Kleines Gitterfenster hoch in der weißen Wand: Rahmen vor der Wand, Papier dahinter"""
        rahmen(b, x0, y0, x1, y1, -.02, .045, .055, 'holz_h')
        vorn(b, x0 + .055, y0 + .055, x1 - .055, y1 - .055, .008, name, name)

    # ---------- Straßenmauern ----------
    tti = lambda nm, x0, x1, y0, y1, n, nv, bd: gitterstoff(nm, (x0, y0, x1, y1), [s_ for i in range(n) for s_ in m_tti(x0 + (x1 - x0) * i / n + .045, y0 + .045, x0 + (x1 - x0) * (i + 1) / n - .045, y1 - .045, nv, bd)], .015, flaechen=[(x0 + (x1 - x0) * i / n - .028, y0, x0 + (x1 - x0) * i / n + .028, y1) for i in range(n + 1)] + [(x0, y0, x1, y0 + .045), (x0, y1 - .045, x1, y1)], grund='papier', farbe=BRAUN, tint=None)
    BRAUN = (.20, .088, .042)
    hf = [tti('hf_a', -.655, .655, 1.735, 2.245, 2, 9, ((.5, 3),)), gitterstoff('hf_b', (-.545, 1.735, .545, 2.245), m_wan(-.50, 1.78, -.02, 2.20, 2) + m_wan(.02, 1.78, .50, 2.20, 2), .020, flaechen=[(-.545, 1.735, -.49, 2.245), (.49, 1.735, .545, 2.245), (-.03, 1.735, .03, 2.245)], grund='papier', farbe=BRAUN, tint=None), None, tti('hf_d', -.30, .30, 1.735, 2.245, 1, 8, ((.5, 3),))]
    for nm, gw, lagen, fe in (
            ('eg_mauer', 2.6, [(0, .36, 'granit', .05), (.36, 1.22, 'quader', 0.), (1.22, 1.56, 'ziegel_r', 0.)], 0), ('eg_mauer_b', 2.0, [(0, .36, 'granit', .05), (.36, 1.18, 'quader', 0.), (1.18, 1.60, 'maeander', 0.)], 1),
            ('eg_mauer_c', 2.0, [(0, .52, 'granit', .05), (.52, 1.58, 'ziegel_s', 0.)], 0), ('eg_mauer_d', 1.5, [(0, .36, 'granit', .05), (.36, 1.58, 'quader', 0.)], 3), ('eg_mauer_e', 1.2, [(0, .52, 'granit', .05), (.52, 1.58, 'ziegel_r', 0.)], 2)):
        b = feld(nm, 'fenster', gw)
        y = mauer(b, -X, X, lagen)
        pfosten(b, y - .05, .075 + (.0))
        vorn(b, -X + PF, y, X - PF, YP, 0, 'putz_h', 'wand')
        if hf[fe]:
            w = {0: .71, 1: .60, 3: .355}[fe]
            hochfenster(b, -w, w, 1.68, 2.30, hf[fe], fe)

    # ---------- Tor: Bretterflügel mit Eisenband, Ringen und Frühlingspapier ----------
    def tor(name, gewicht, paar, seitlich):
        b = feld(name, 'tuer', gewicht, breit=1)
        W = .80          # halbe Torbreite
        b.quader(-W - .25, 0, .10, W + .25, .16, .62, 'granit', ohne='hu')
        b.quader(-W - .12, .16, -.10, W + .12, .30, .34, 'granit', ohne='hu')
        liegt(b, -W - .12, W + .12, .16, .10, .12, 'granit')
        for x0, x1 in ((-X, -W - .15), (W + .15, X)):
            y = mauer(b, x0, x1, seitlich, key='t')
            vorn(b, x0, y, x1, YP, 0, 'putz_h', 'tw')
        for s in (-1, 1):
            b.quader(s * (W + .075) - .075, .16, -.16, s * (W + .075) + .075, YP, .11, 'holz_h', ohne='hou')
        z = -.10
        b.quader(-W, .30, z - .03, W, .42, .06, 'holz_q', ohne='hlru')          # geschwungene Schwelle, hier gerade
        b.quader(-W, 2.20, z - .03, W, YP, .05, 'holz_q', ohne='hlro')
        for s in (-1, 1):
            xa, xb = (-W, 0) if s < 0 else (0, W)
            vorn(b, xa, .42, xb, 2.20, z, 'tor_h', 'tb%d%d' % (s, paar))
            for y in (.66, 1.92):
                b.quader(xa, y, z, xb, y + .09, z + .022, 'holz_q', ohne='hlr')
                for i in range(4):
                    scheibe(b, xa + .10 + i * (W - .2) / 3, y + .045, .020, z + .030, 'eisen', 6, 'nagel')
            x = xb - .10 if s < 0 else xa + .10
            scheibe(b, x, 1.28, .062, z + .012, 'eisen', 10, 'platte')
            for i in range(10):
                w0, w1 = R(i * 36), R(i * 36 + 36)
                Q(b, [(x + .072 * math.sin(w0), 1.215 - .072 * math.cos(w0), z + .026), (x + .072 * math.sin(w1), 1.215 - .072 * math.cos(w1), z + .026), (x + .052 * math.sin(w1), 1.215 - .052 * math.cos(w1), z + .026), (x + .052 * math.sin(w0), 1.215 - .052 * math.cos(w0), z + .026)], 'eisen', 'ring')
            if s > 0:          # Fuge zwischen den Flügeln
                vorn(b, -.007, .42, .007, 2.20, z + .003, 'dunkel', 'fuge')
            if paar:
                m = (xa + xb) / 2 + s * .06
                vorn(b, m - .075, 1.08, m + .075, 1.82, z + .006, druck('paar0%d' % (0 if s > 0 else 1), 'x', m - .075, m + .075, 1.08, 1.82, rau=.9, schmutz=.3, dichte=1.3), 'papier%d' % s)
    tor('eg_tor', 2.4, 1, [(0, .36, 'granit', .05), (.36, 1.56, 'quader', 0.)])
    tor('eg_tor_b', 2.0, 0, [(0, .36, 'granit', .05), (.36, 1.56, 'ziegel_r', 0.)])
    tor('eg_tor_c', 1.6, 1, [(0, .52, 'granit', .05), (.52, 1.56, 'ziegel_s', 0.)])

    # ---------- Wohnräume zum Hof: vier Schiebetüren mit Papiergitter über Steinstufe und Holzschwelle ----------
    for nm, art, gw, mu in (('eg_papier', 'fenster', 1.3, 'tti'), ('eg_papier_b', 'tuer', 1.0, 'wan')):
        b = feld(nm, art, gw)
        b.quader(-X, 0, -.10, X, .30, .22, 'granit', ohne='hu')
        b.quader(-X, .30, -.10, X, .44, .16, 'holz_q', ohne='h')
        pfosten(b, .44)
        xi = X - PF
        w, st, fl, ri = 2 * xi / 4, [], [(-xi, .44, xi, .50), (-xi, 2.32, xi, YP)], []
        for i in range(4):
            xa = -xi + i * w
            st += m_tti(xa + .055, .98, xa + w - .055, 2.30, 7, ((.10, 3), (.5, 5), (.90, 3))) if mu == 'tti' else m_wan(xa + .055, .98, xa + w - .055, 2.30, 3)
            fl += [(xa, .44, xa + .05, YP), (xa + w - .05, .44, xa + w, YP), (xa, .50, xa + w, .96)]
            ri += m_kasten(xa + .09, .56, xa + w - .09, .90) + [(xa, .44, xa, YP, .012)]
        vorn(b, -xi, .44, xi, YP, -.03, gitterstoff(nm, (-xi, .44, xi, YP), st, .016, flaechen=fl, grund='papier', rillen=ri, farbe=BRAUN, tint=None), nm)
        b.quader(-xi, .92, -.03, xi, .985, .02, 'holz_q', ohne='hlr')

    # ---------- Läden ----------
    xi = X - .12
    ober = tti('ob_h', -xi, xi, 2.03, 2.32, 5, 7, ((.5, 2),))
    kw_ = dict(y0=.26, yo=2.32, yb=2.62, post=.12, quer='holz_q', oben='putz_h', bz=.08, sz=.24)
    lackholz('bohlen', HOLZ, tint='akzent', rau=.55, bretter=.21, dichte=.45, unter=(.95, 1.05, 1.15), abrieb=.3)
    stillfront('eg_bunhap', langfenster('bunhap', -xi, xi, .26, 2.32, 4, lambda *q: m_tti(*q, 9, ((.10, 3), (.5, 5), (.90, 3))), fuss=.27, d=.015, farbe=BRAUN, tint=None), 'holz_h', .8, BW, HE, **kw_)
    stillfront('eg_bohlen', 'bohlen', 'holz_h', .5, BW, HE, riegel=(.80, 1.62), **kw_)
    for key, wort, stube, _, _, _, tuer in LAEDEN:
        holzladen(key, wort, stube, tuer, 's_' + key, 'holz_h', ober, BW, HE, TW, TH, 2.10, y0=.26, y1=1.96, yo=2.32, yb=2.62, post=.12, bruest=.36, quer='holz_q', oben='putz_h', bz=.08, sz=.24)

    # ---------- Traufe, First, Sockel ----------
    traufe(Z, .66, 28, sp=.30, d=.105, balken=(-.36, -.16, .11), stirn='weiss_h', stirnbrett='sparren', tief=.40, mat_balken='sparren', hoch=.10)
    b = K.teil('dach_first', 'first', breite=1.8)          # Yongmaru: helle Mörtellage, geschichtete Ziegel, oben eine Reihe runder Ziegel
    b.profil([(.17, -.14), (.17, .02)], 0, 1.8, 'first_z')
    b.profil([(.17, .02), (.155, .07)], 0, 1.8, 'weiss_h')
    for i in range(3):
        y = .07 + i * .065
        b.profil([(.15, y), (.15, y + .045), (.125, y + .045), (.125, y + .065)], 0, 1.8, 'first_z')
    b.profil([(.125, .265), (.105, .295)], 0, 1.8, 'weiss_h')
    b.profil([(.09 * math.cos(R(t)), .295 + .085 * math.sin(R(t))) for t in (0, 40, 90, 140, 180)], 0, 1.8, 'first_z')
    b.profil([(-.105, .295), (-.125, .265)], 0, 1.8, 'weiss_h')
    for i in reversed(range(3)):
        y = .07 + i * .065
        b.profil([(-.125, y + .065), (-.125, y + .045), (-.15, y + .045), (-.15, y)], 0, 1.8, 'first_z')
    b.profil([(-.155, .07), (-.17, .02)], 0, 1.8, 'weiss_h')
    b.profil([(-.17, .02), (-.17, -.14)], 0, 1.8, 'first_z')
    b = K.teil('dach_first_ende', 'first_ende')          # Mangwa: der First steigt an und endet in einem stehenden Ziegel
    Q(b, [(x, y, .01) for x, y in ((-.17, -.14), (.17, -.14), (.17, .02), (.125, .265), (.09, .30), (-.09, .30), (-.125, .265), (-.17, .02))], 'weiss_h')
    for za, ya, zb_, yb, w0, w1 in ((-.70, .375, -.25, .43, .092, .105), (-.25, .43, .10, .56, .105, .115)):
        for s in (-1, 1):
            p = [(s * w0, ya - .13, za), (s * w1, yb - .20, zb_), (s * w1, yb, zb_), (s * w0, ya, za)]
            Q(b, p[::-1] if s > 0 else p, 'first_z')
        Q(b, [(-w0, ya, za), (-w1, yb, zb_), (w1, yb, zb_), (w0, ya, za)], 'first_z')
    Q(b, [(.115, .36, .10), (-.115, .36, .10), (-.13, .28, .01), (.13, .28, .01)][::1], 'first_z')
    bo = [(-.135, .27), (.135, .27)] + [(.135 * math.cos(R(t)), .50 + .16 * math.sin(R(t))) for t in range(0, 181, 30)]
    Q(b, [(x, y, .16) for x, y in bo], 'first_z')
    Q(b, [(x, y, .10) for x, y in reversed(bo)], 'first_z')
    for i in range(len(bo)):
        (xa, ya), (xb, yb) = bo[i], bo[(i + 1) % len(bo)]
        Q(b, [(xa, ya, .10), (xb, yb, .10), (xb, yb, .16), (xa, ya, .16)], 'first_z')
    scheibe(b, 0, .49, .085, .166, 'weiss_h', 12, 'gesicht')
    b = K.teil('sockel', 'sockel', breite=1.8, boden=1)
    b.profil([(.07, 0), (.07, .36)], 0, 1.8, 'granit')
    b.profil([(.07, .36), (.05, .36)], 0, 1.8, 'granit')
    b.profil([(.05, .36), (.05, .94)], 0, 1.8, 'quader')
    b.profil([(.05, .94), (0, .98)], 0, 1.8, 'weiss_h')
    # Eckpfosten auf Steinfuß: an jedem Hausende steht Holz, kein nackter Putzstreifen
    b = K.teil('ecke', 'ecke', grenze=1)
    b.quader(-.095, 0, 0, .095, .36, .105, 'granit', ohne='hu')
    b.quader(-.075, .36, 0, .075, HE, .085, 'holz_h', ohne='hou')

    # ---------- Anbauten ----------
    alle = ['eg_' + l[0] for l in LAEDEN]
    for k_ in ('chat', 'hanbok', 'guksu', 'buch', 'kaffee', 'ttok', 'sul'):
        h = .50 if k_ not in ('ttok', 'sul') else .34
        b = K.teil('anbau_ausleger_' + k_, 'anbau', platz='grenze', hoehe=2.52 - h, anteil=.75, bei=['eg_' + k_], einmal=1, wort=0)
        b.stab((0, h + .05, .08), (0, h + .05, .50), .022, 'eisen')
        for z in (.22, .38):
            b.stab((0, h - .02, z), (0, h + .05, z), .01, 'eisen')
        nasenschild(b, 'h_' + k_, .18, .18 + h * (.48 if h > .4 else .85), 0, h, .035, 'dunkelholz', arm=False)
    b = K.teil('anbau_laterne', 'anbau', platz='mitte', an=['eg_tor', 'eg_tor_b', 'eg_tor_c'] + alle[::3], hoehe=2.10, anteil=.4, wort=0)          # Papierleuchte am Torpfosten
    b.stab((-.98, .30, .08), (-.98, .30, .26), .02, 'eisen')
    b.quader(-1.06, .02, .12, -.90, .24, .28, 'laterne_w', ohne='ou')
    for y0, y1 in ((-.01, .02), (.24, .27)):
        b.quader(-1.075, y0, .105, -.885, y1, .295, 'dunkelholz')
    hausnummern(['eg_tor', 'eg_tor_b', 'eg_tor_c'], 1.72, 1.10, (4, 7, 13, 19, 26, 31, 38), .16, .16)
    pflanzen(['eg_mauer_d', 'eg_mauer_c', 'eg_mauer'] + alle, .14)
    b = K.teil('anbau_onggi', 'anbau', platz='mitte', an=['eg_papier', 'eg_papier_b', 'eg_mauer_e', 'eg_ttok', 'eg_sul', 'eg_hansik'], hoehe=0, anteil=.30, wort=0)          # Vorratskrüge
    K.farbton('onggi', (.085, .035, .018), rau=.22, schmutz=.35, var=.2)
    for x, z, k in ((-.62, .42, 1.), (-.22, .50, .78), (.62, .44, .9)):
        b.dreh([(r * k, y * k) for r, y in ((.12, 0), (.215, .15), (.245, .30), (.215, .45), (.165, .52), (.18, .56), (.05, .61), (0, .64))], x, z, 24, 'onggi')
    alltag(alle, ['eg_tor', 'eg_tor_b', 'eg_tor_c'], .12, ('hocker_h', 'hocker_h'), zaehler=.08)
    b = K.teil('anbau_gasrohr', 'anbau', platz='grenze', hoehe=.0, anteil=.10, geschosse='eg', kern=0)          # Gasleitung mit Zähler, in Seoul außen verlegt
    b.stab((0, .2, .12), (0, 2.36, .12), .035, 'ton')
    b.quader(.04, 1.05, .10, .26, 1.32, .24, 'klima', ohne='h')

    # ---------- Flächen und Regeln ----------
    dachkachel('dach', 'dach_giwa', Z)
    fotokachel('wand', 'hanokputz', 'Plaster001', 2.4, hell=.80, grau=.4)
    AKZ = ['#b06a34', '#9c5a2a', '#bd7a44', '#8a5029', '#a8632c', '#6e4226']          # Kiefer, geölt: an vier Fotos aus Bukchon gemessen, Farbton 23 bis 27
    K.regeln = {
        'feld': [2.2, 3.2], 'geschoss': 2.9, 'erdgeschoss': HE, 'rand': .42,
        'wand': {'name': 'putz', 'kachel': 'wand', 'abplatzen': 0, 'feucht': .5, 'feuchtFarbe': '#9a8c74', 'algen': .03, 'flecken': .08, 'laufspuren': .25, 'farben': ['#f3eee0', '#ece6d6', '#f7f3e8', '#e6dfcd']},
        'farben': {'wand': ['#f3eee0'], 'akzent': AKZ},
        'dach': {'form': 'fusswalm', 'formen': [['fusswalm', 4], ['sattel', 1], ['walm', .6]], 'neigung': 28, 'ueberstand': .66, 'ortgang': .30, 'schwung': .24, 'walm': .46, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#eef2f6', '#dfe3e6', '#f2efe8'],
                 'kamine': 0, 'dicke': .12, 'rand': '#5a5f63', 'unten': '#8f5a30', 'first': .09, 'rinne': 0, 'giebelfenster': 0, 'flecken': .15, 'flechten': .08, 'raster': 0, 'zurStrasse': -1},
        'haus': {'breite': [7, 13], 'traufsprung': .25}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .2, 'tueren': {'abstand': 9, 'mitte': .3, 'wand': 2.3}, 'glas': {'spiegel': .16}, 'hof': {'fenster': .7}}
    kw = dict(wand=(.62, .60, .54), akzent=L_(AKZ[0]), feld=BW, eg=HE)
    schluss(AKZ, [
        ([['eg_mauer', 'eg_tor+anbau_laterne+anbau_schild_nr_13', 'eg_mauer_b', 'eg_mauer_c', 'eg_tor_b', 'eg_mauer_d']], {**kw, 'blick': .15}),
        ([alle[:6]], kw), ([alle[6:12]], kw), ([['eg_papier+anbau_onggi', 'eg_papier_b', 'eg_mauer_e', *alle[12:]]], kw)], PNG)


{'hutong': hutong, 'jiangnan': jiangnan, 'jiufen': jiufen, 'hanok': hanok}[WAS]()
