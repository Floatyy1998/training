# Ladenstraßen, in denen jedes Erdgeschoss offen steht, zwei eigenständige Bausätze:
#   suedostasien_hanoi  Altstadt von Hanoi: Röhrenhäuser, 3 bis 4 m breit, blätternder gelber und pastellener Putz, Lamellenläden, kleine Balkone, Blech- und Planendächer, Ware bis auf den Gehweg
#   japan_ginza         Einkaufsgasse der Tokioter Unterstadt (Shotengai): zweigeschossige Holz- und Putzhäuser, Ziegelvordächer, gestreifte Markisen, Fahnen, Laternen, Getränkeautomaten
# Aufruf: LADEN=hanoi|ginza blender -b --factory-startup -P ladenzeile.py -- <Texturensammlung> <Ausgabeordner> [Vorschau.png]
# Umgebung wie bei ostasien.py: OSTASIEN_ROH, RAMPE_SCHNELL, OSTASIEN_BOGEN, OSTASIEN_REIHE. Ladennamen sind erfunden.
import functools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_hilfen as oh
import ladenzeile_stuben as LS
from ostasien_hilfen import *
from rampe import argumente
from ostasien_auslagen import lin as L_

a = argumente()
VN = os.environ.get('LADEN', 'hanoi') == 'hanoi'
PNG = a[2] if len(a) > 2 else None
HE, OG, BW, YS, T_ = (3.9, 3.3, 3.4, 2.72, 1.0) if VN else (2.95, 2.6, 3.6, 2.42, 1.0)
X, PB = BW / 2, .13
XI = X - PB
SD = os.path.join(os.path.abspath(a[0]), 'schrift', 'ladenzeile')
for k_, f_ in {'vn': 'BeVietnamPro-Black.ttf', 'vn_m': 'BeVietnamPro-Bold.ttf', 'vn_p': 'Pacifico-Regular.ttf', 'vn_b': 'Bungee-Regular.ttf', 'jp': 'MPLUS1p-Black.ttf', 'jp_m': 'MPLUS1p-Bold.ttf',
               'jp_d': 'DelaGothicOne-Regular.ttf', 'jp_h': 'YuseiMagic-Regular.ttf', 'jp_k': 'KaiseiDecol-Bold.ttf'}.items():
    oh.SCHRIFT[k_] = os.path.join(SD, f_)

# Laden: Kürzel, Stube, Tisch, Schilder [(Name, zweite Zeile, Grund, Schrift, Schriftart)]
if VN:
    BM, BL = 'Bán buôn – bán lẻ', 'Uy tín – chất lượng'
    LAEDEN = [
        ('stoff', 'stoff', 'stoffe', [('VẢI LỤA HỒNG NGỌC', BM, '#1b4f9c', '#ffffff', 'vn'), ('TƠ TẰM MINH CHÂU', 'Lụa – gấm – khăn', '#7c1420', '#f6d98a', 'vn'), ('VẢI SỢI AN PHÚ', BL, '#f3efe2', '#1c3f7a', 'vn')]),
        ('kleid', 'kleider', 'stoffe', [('THỜI TRANG THU HÀ', 'Quần áo nam – nữ', '#c2185b', '#ffffff', 'vn'), ('Áo dài Bích Liên', 'May đo lấy ngay', '#f6e7e4', '#a3123a', 'vn_p'), ('QUẦN ÁO MAI ANH', BM, '#1d6fb8', '#fff36b', 'vn')]),
        ('eisen', 'eisen', 'eisen', [('KIM KHÍ ĐỨC THỊNH', 'Bu lông – ốc vít – khóa', '#1b4f9c', '#ffffff', 'vn'), ('ĐIỆN NƯỚC HẢI LONG', 'Sửa chữa tại nhà', '#d8231c', '#fff36b', 'vn'), ('KHÓA – ỐC VÍT TOÀN', BM, '#f2c21e', '#a5161b', 'vn')]),
        ('plastik', 'plastik', 'plastik', [('ĐỒ NHỰA BÌNH MINH', BM, '#0f7a4a', '#ffffff', 'vn'), ('HÀNG GIA DỤNG LAN ANH', 'Nồi – chảo – xô – chậu', '#1d6fb8', '#ffffff', 'vn'), ('NHỰA GIA ĐÌNH PHÚC LỘC', '', '#e8641b', '#ffffff', 'vn')]),
        ('schuh', 'schuhe', 'schuhe', [('GIÀY DÉP THANH TÙNG', BM, '#d8231c', '#ffffff', 'vn'), ('DÉP DA HOÀNG YẾN', 'Hàng Việt Nam', '#3a241a', '#f0d6a2', 'vn'), ('GIÀY VẢI KIM OANH', '', '#1b4f9c', '#fff36b', 'vn')]),
        ('papier', 'papier', 'papier', [('HÀNG MÃ PHÚC AN', 'Đèn lồng – đồ trang trí', '#b5121b', '#ffe07a', 'vn'), ('ĐÈN LỒNG HỘI XUÂN', BM, '#f2c21e', '#b5121b', 'vn'), ('GIẤY MÀU TÂM ĐỨC', 'Phông bạt – trang trí', '#c2185b', '#fff3c0', 'vn')]),
        ('tasche', 'taschen', 'stoffe', [('TÚI XÁCH NGỌC LAN', BL, '#1c1c22', '#f0d6a2', 'vn'), ('MŨ NÓN QUÊ HƯƠNG', 'Nón lá – mũ cói', '#0f6a5c', '#ffffff', 'vn'), ('BA LÔ VIỆT HƯNG', 'Va li – túi du lịch', '#1b4f9c', '#ffffff', 'vn')]),
        ('obst', 'obst', 'obst', [('HOA QUẢ TƯƠI', 'Ngon – sạch mỗi ngày', '#1f8a3c', '#fff36b', 'vn'), ('TRÁI CÂY BỐN MÙA', 'Giỏ quà – hoa quả', '#f3efe2', '#1f7a34', 'vn')]),
        ('trocken', 'kiosk', 'trocken', [('HÀNG KHÔ BÀ TƯ', 'Nấm – miến – măng', '#d8231c', '#ffffff', 'vn'), ('THUỐC NAM BẢO AN', 'Gia truyền ba đời', '#0f5f3a', '#ffe07a', 'vn')]),
        ('omai', 'gebaeck', 'tueten', [('Ô MAI GIA TRUYỀN', 'Đặc sản Hà Nội', '#8a1c18', '#ffe07a', 'vn'), ('Bánh cốm Hoa Sen', 'Bánh – mứt – kẹo', '#2f7a3f', '#ffffff', 'vn_p')]),
        ('pho', 'lokal', None, [('PHỞ GÀ BÀ LOAN', 'Phở – miến – cháo', '#d8231c', '#fff36b', 'vn'), ('BÚN CHẢ CÔ THẢO', 'Nem cua bể', '#f2c21e', '#a5161b', 'vn'), ('CƠM BÌNH DÂN', 'Cơm – canh – món xào', '#1b4f9c', '#ffffff', 'vn')]),
        ('cafe', 'cafe', None, [('Cà phê Phố Cổ', 'Nâu – đen – trứng', '#33221a', '#f2dcb0', 'vn_p'), ('CÀ PHÊ TRỨNG BÀ NGA', '', '#f3e6c6', '#4a2a18', 'vn'), ('TRÀ CHANH VỈA HÈ', 'Hướng dương – nhân trần', '#1f8a3c', '#ffffff', 'vn')]),
        ('taphoa', 'kiosk', 'tueten', [('TẠP HÓA CÔ SÁU', 'Bia – nước ngọt – mì', '#1d6fb8', '#ffffff', 'vn'), ('TẠP HÓA THÀNH ĐẠT', '', '#d8231c', '#ffffff', 'vn')]),
        ('gom', 'kunst', 'keramik', [('GỐM SỨ LÀNG TA', 'Bát đĩa – lọ hoa', '#1c3f7a', '#ffffff', 'vn'), ('Quà lưu niệm Hoa Gạo', 'Tranh – sơn mài', '#7c1420', '#fff0c8', 'vn_p')])]
    SW_, SH_ = 2.9, .60
    AUSL = [('phoga', 'PHỞ GÀ', '#d8231c', '#fff36b'), ('caphe', 'CÀ PHÊ', '#33221a', '#f2dcb0'), ('nha', 'NHÀ NGHỈ', '#1b4f9c', '#ffffff'), ('nhakhoa', 'NHA KHOA', '#f3f3ef', '#1b4f9c'), ('cattoc', 'CẮT TÓC', '#d8231c', '#ffffff'),
            ('suaxe', 'SỬA XE', '#f2c21e', '#a5161b'), ('maydo', 'MAY ĐO', '#7c1420', '#f6d98a'), ('photo', 'PHOTO', '#1f8a3c', '#ffffff'), ('chothue', 'CHO THUÊ NHÀ', '#f3f3ef', '#d8231c'), ('hoasi', 'VẼ TRANH', '#1c1c22', '#f0d6a2')]
    AW, AH = 1.05, .55
    ALLG = {'stoff': ('VẢI – LỤA', '#1b4f9c', '#ffffff'), 'kleid': ('QUẦN ÁO', '#d8231c', '#ffffff'), 'eisen': ('KIM KHÍ – ĐIỆN', '#1f6f4a', '#ffffff'), 'plastik': ('ĐỒ NHỰA – GIA DỤNG', '#1b4f9c', '#fff36b'), 'schuh': ('GIÀY – DÉP', '#f2c21e', '#a5161b'), 'papier': ('HÀNG MÃ', '#c4161c', '#ffe07a'), 'tasche': ('TÚI – MŨ – VÍ', '#1b4f9c', '#ffffff'),
            'obst': ('HOA QUẢ', '#1f8a3c', '#ffffff'), 'trocken': ('HÀNG KHÔ', '#d8231c', '#fff36b'), 'omai': ('Ô MAI – BÁNH KẸO', '#1f7a4a', '#ffe07a'), 'pho': ('PHỞ – BÚN', '#d8231c', '#ffffff'), 'cafe': ('CÀ PHÊ', '#3a241a', '#f2dcb0'), 'taphoa': ('TẠP HÓA', '#1b4f9c', '#ffffff'), 'gom': ('GỐM SỨ', '#f3efe2', '#1c3f7a')}
else:
    LAEDEN = [
        ('gemuese', 'obst', 'gemuese', [('八百屋 まる正', '新鮮野菜・くだもの', '#1f6a3a', '#ffffff', 'jp'), ('青果 はま田', '産地直送', '#f4f0e2', '#1f6a3a', 'jp_d')]),
        ('fisch', 'fisch', 'fisch', [('鮮魚 魚とみ', '刺身・焼魚', '#1c4f8f', '#ffffff', 'jp_d'), ('魚処 かね浜', '朝どれ鮮魚', '#f4f0e2', '#1c3f7a', 'jp_k')]),
        ('fleisch', 'fleisch', None, [('肉のさくら屋', 'メンチカツ・コロッケ', '#c0281c', '#ffffff', 'jp_d'), ('精肉 やま喜', '揚げたて', '#f4f0e2', '#b3241c', 'jp')]),
        ('senbei', 'senbei', 'gebaeck', [('手焼きせんべい みの屋', '昔ながらの味', '#3a2417', '#f0dcb0', 'jp_k'), ('せんべい処 松月', '', '#efe4c8', '#3a2417', 'jp_h')]),
        ('tee', 'tee', 'trocken', [('お茶の香林園', '煎茶・ほうじ茶', '#24452f', '#f0e2b8', 'jp_k'), ('茶舗 青葉', '静岡・狭山', '#efe4c8', '#24452f', 'jp_k')]),
        ('keramik', 'kunst', 'keramik', [('うつわ 陶の実', '器と暮らしの道具', '#ece6d8', '#2f3f5a', 'jp_h'), ('瀬戸物 いろは', '茶碗・湯呑', '#1f3352', '#f2ecd8', 'jp_k')]),
        ('kuchen', 'gebaeck', 'gebaeck', [('和菓子 花むすび', '大福・団子', '#7a2440', '#fdeee4', 'jp_k'), ('パン工房 こむぎ', '焼きたてパン', '#e9c47c', '#5a2f16', 'jp_h')]),
        ('blumen', 'blumen', None, [('花のみどり園', '花束・鉢植え', '#f2e6ea', '#a02a5a', 'jp_h')]),
        ('dagashi', 'kiosk', 'tueten', [('だがし屋 ゆうひ', 'おもちゃ・くじ', '#f1c232', '#b3241c', 'jp_h'), ('食料品 ひのや', '酒・たばこ・日用品', '#c0281c', '#fff3d0', 'jp')]),
        ('kleid', 'kleider', 'stoffe', [('洋品 ふじ乃', '婦人服・肌着', '#6a3a7a', '#ffffff', 'jp'), ('衣料のたけ屋', 'お買得品', '#f1e23a', '#c0281c', 'jp_d')]),
        ('schuh', 'schuhe', 'schuhe', [('はきもの 三河', '下駄・草履・サンダル', '#1f3352', '#ffffff', 'jp')]),
        ('korb', 'taschen', 'keramik', [('荒物 竹よし', '竹かご・ほうき', '#4a3320', '#f0dcb0', 'jp_k')]),
        ('lokal', 'lokal', None, [('お食事処 夕やけ', '定食・丼もの', '#8f1f1a', '#fff3d0', 'jp_h'), ('喫茶 らんぷ', 'COFFEE', '#33241c', '#ecd9b0', 'jp_k')])]
    SW_, SH_ = 3.05, .56
    AUSL = [('cha', 'お茶', '#24452f', '#f0e2b8'), ('sake', '酒', '#f4f0e2', '#b3241c'), ('kusuri', 'くすり', '#1f7a4a', '#ffffff'), ('pan', 'パン', '#e9c47c', '#5a2f16'), ('tokei', '時計', '#23262b', '#f0e8dc'), ('hana', '花', '#f2e6ea', '#a02a5a')]
    AW, AH = .62, .62
    ALLG = {'gemuese': ('野菜・果物', '#1f6a3a', '#ffffff'), 'fisch': ('鮮魚', '#1c4f8f', '#ffffff'), 'fleisch': ('精肉・惣菜', '#c0281c', '#ffffff'), 'senbei': ('せんべい', '#efe4c8', '#3a2417'), 'tee': ('日本茶', '#24452f', '#f0e2b8'), 'keramik': ('陶器', '#1f3352', '#f2ecd8'), 'kuchen': ('和菓子', '#7a2440', '#fdeee4'), 'blumen': ('生花・鉢植え', '#f2e6ea', '#a02a5a'), 'dagashi': ('お菓子', '#f1c232', '#b3241c'),
            'kleid': ('婦人服', '#e9dcc8', '#6a3a7a'), 'schuh': ('はきもの', '#efe4c8', '#1f3352'), 'korb': ('荒物・雑貨', '#e8dcc0', '#4a3320'), 'lokal': ('お食事', '#8f1f1a', '#fff3d0')}
    NOBORI = [('大福', '#c0281c', '#ffffff'), ('新茶', '#1f6a3a', '#ffffff'), ('焼きたて', '#e8811e', '#ffffff'), ('コロッケ', '#f1c232', '#b3241c'), ('せんべい', '#3a2417', '#f0dcb0'), ('かき氷', '#2f8fc4', '#ffffff'), ('大売出し', '#c0281c', '#fff36b'), ('鮮魚', '#1c4f8f', '#ffffff')]

LAEDEN = [(k, s, t, n + [(ALLG[k][0], '', *ALLG[k][1:], 'vn' if VN else 'jp_d')]) for k, s, t, n in LAEDEN]          # zuletzt ein Schild nur mit der Ware: es darf sich wiederholen und hängt, wo jeder Name in der Nähe schon vergeben ist
TISCHE = sorted({l[2] for l in LAEDEN if l[2]})
STUBEN = sorted({l[1] for l in LAEDEN})


def hv(y, z):
    e = R(LS.EL)
    return y * math.cos(e) - z * math.sin(e)


LO_, HI_ = hv(LS.A0, 0), hv(LS.A1, -LS.TT)


def zeile_(B, s, cx, cy, h, farbe, schrift, breite=None, fett=0., **kw):
    """h = Höhe der Großbuchstaben (lateinisch) bzw. des Zeichens"""
    jh.Bogen.text(B, s, cx, cy, h / (.72 if VN else .98), farbe, schrift, fett, breite, **kw)


def male(B):
    tische = LS.male_tische(a[0], os.path.join(os.path.dirname(os.path.abspath(a[1])), 'auslagen'), TISCHE)
    for t, p in tische.items():
        B.bild('tisch_' + t, LS.BW_, HI_ - LO_, p)
    for k, _, _, namen in LAEDEN:
        for i, (w, nb, gr, fa, sch) in enumerate(namen):
            n = 's_%s%d' % (k, i)
            B.feld(n, SW_, SH_, gr)
            d = .028
            if (len(w) + i) % 3 == 0:
                for q in ((.03, .03, SW_ - .06, d), (.03, SH_ - .03 - d, SW_ - .06, d), (.03, .03, d, SH_ - .06), (SW_ - .03 - d, .03, d, SH_ - .06)):
                    B.recht(*q, fa)
            if nb:
                zeile_(B, w, SW_ / 2, SH_ * .615, SH_ * (.42 if VN else .58), fa, sch, SW_ * .92)
                zeile_(B, nb, SW_ / 2, SH_ * .205, SH_ * (.145 if VN else .20), fa, 'vn_m' if VN else 'jp_m', SW_ * .8)
            else:
                zeile_(B, w, SW_ / 2, SH_ * .5, SH_ * (.48 if VN else .70), fa, sch, SW_ * .92)
    for k, w, gr, fa in AUSL:
        B.feld('v_' + k, AW, AH, gr)
        if VN and ' ' in w:
            p, q = w.rsplit(' ', 1) if w.count(' ') < 2 else ('CHO THUÊ', 'NHÀ')
            zeile_(B, p, AW / 2, AH * .72, AH * .31, fa, 'vn', AW * .86)
            zeile_(B, q, AW / 2, AH * .28, AH * .31, fa, 'vn', AW * .86)
        else:
            zeile_(B, w, AW / 2, AH / 2, min(AH * .7, AW * .86 / len(w)) if not VN else AH * .30, fa, 'vn' if VN else 'jp_d', AW * .84)
    if VN:          # aufgesprühte Telefonnummern (alle Ziffern verwischt) und Hausnummern
        for n in (12, 27, 34, 48, 59, 73):
            B.feld('nr_%d' % n, .24, .16, '#1c4f9c')
            zeile_(B, str(n), .12, .08, .085, '#ffffff', 'vn_m')
    else:
        for i, (w, gr, fa) in enumerate(NOBORI):
            B.feld('nobori%d' % i, .45, 1.55, gr)
            g = min(.34, 1.38 / len(w))
            for j, z in enumerate(w):
                zeile_(B, z, .225, 1.55 / 2 + ((len(w) - 1) / 2 - j) * g * 1.06, g * .95, fa, 'jp_d')
        for i, (w, gr) in enumerate((('いらっしゃい', '#1f3352'), ('お食事', '#7a2420'), ('花むすび', '#5a2a4a'))):          # Noren: Stoffbahnen mit Schlitzen
            B.feld('noren%d' % i, 1.8, .55, gr)
            for x in (.45, .9, 1.35):
                B.recht(x - .008, -.02, .016, .46, '#15120f')
            for j, z in enumerate(w):
                zeile_(B, z, 1.8 * (j + .5) / len(w), .27, min(.24, 1.5 / len(w)), '#f4eeda', 'jp_h')
        for i, (gr, streif) in enumerate((('#f2f2ee', '#2f6fb5'), ('#c0281c', '#f2f2ee'), ('#2458a0', '#f2f2ee'))):          # Automat, Vorderseite 1,0 x 1,83 m: Dosen und Flaschen hinter Glas, Tasten, Ausgabe
            B.feld('automat%d' % i, 1.0, 1.83, gr)
            B.recht(.0, 1.70, 1.0, .09, streif)
            B.recht(.07, .80, .86, .86, '#e9eef0')
            f = ('#c0281c', '#2f6fb5', '#1f7a4a', '#e8a02c', '#f4f0e6', '#4a2a18', '#7a3f8a', '#d9481e', '#58b0c8')
            for r in range(3):
                y = .87 + r * .27
                B.recht(.07, y - .045, .86, .035, '#b8bfc2')
                for c in range(9):
                    x = .11 + c * .092
                    h_ = .20 if (r + c // 3) % 2 else .145
                    B.recht(x, y, .055, h_ * .8, f[(c * 5 + r * 4 + i) % 9])
                    B.recht(x + .012, y + h_ * .8, .031, h_ * .2, '#d8d8d4')
                    B.recht(x, y + h_ * .28, .055, h_ * .24, f[(c * 2 + r + 3) % 9])
                    B.recht(x + .008, y - .036, .038, .018, '#2f6fb5' if r else '#c0281c')
            B.recht(.62, .50, .26, .20, '#2a2d30')
            B.recht(.70, .55, .10, .02, '#c8ccd0')
            B.recht(.12, .12, .76, .20, '#1a1c1e')
            B.recht(.15, .20, .70, .09, '#3a3e42')
            zeile_(B, 'つめた〜い', .32, .62, .06, '#2f6fb5', 'jp_m', .4)
        for n in (3, 7, 11, 14):
            B.feld('nr_%d' % n, .24, .16, '#f2f2ee')
            zeile_(B, str(n), .12, .08, .10, '#22303f', 'jp_m')


_B = oh.Bausatz
oh.Bausatz = functools.partial(_B, atlas=3072, flach=2048)
_qu = oh.QUELLE
oh.QUELLE = {**_qu, os.path.abspath(a[0])[:2]: 'https://github.com/google/fonts (OFL)'}
NAME = 'suedostasien_hanoi' if VN else 'japan_ginza'
SCHRIFTEN = ('vn', 'vn_m', 'vn_p') if VN else ('jp', 'jp_m', 'jp_d', 'jp_h', 'jp_k')
K = oh.beginne(NAME, a[0], a[1], male, STUBEN, SCHRIFTEN, seite=17.6 if VN else 16.4)
for q in [q for q in K.quellen if os.path.isabs(str(q))]:          # Dateiname statt des vollen Pfads
    e = K.quellen.pop(q)
    n = os.path.basename(q)
    K.quellen[n] = {**e, 'id': n.rsplit('.', 1)[0]}
druck = oh.druck

# ---------- Materialien ----------
K.eisen('eisen')
K.farbton('dunkel', (.045, .042, .038), rau=.9, schmutz=0, var=.3, dichte=.25)
K.farbton('daemmer', (.10, .092, .080), rau=.9, schmutz=.3, var=.2, dichte=.3)
K.farbton('metall', (.40, .40, .39), rau=.45, schmutz=.5, var=.1)
K.farbton('alu', (.44, .45, .45), rau=.38, schmutz=.5, var=.06, dichte=.6)
K.farbton('pvc', (.58, .58, .55), rau=.45, schmutz=.6, var=.05, dichte=.6)
K.farbton('edelstahl', (.50, .51, .51), rau=.3, schmutz=.5, var=.06, dichte=.5)
K.farbton('klima', (.58, .57, .53), rau=.5, schmutz=.75, var=.06)
K.farbton('luefter', (.07, .075, .08), rau=.5, schmutz=.2, var=.1)
K.farbton('ton', (.26, .105, .055), rau=.7, schmutz=.5, var=.2)
K.farbton('topfblau', (.05, .09, .17), rau=.2, schmutz=.4, var=.2)
K.farbton('kabel', (.02, .02, .022), rau=.7, schmutz=.2, var=.1, dichte=.3)
K.farbton('stroh', (.52, .38, .17), rau=.8, schmutz=.35, var=.18, dichte=.7)
for n_, f_ in {'k_rot': (.46, .035, .03), 'k_blau': (.03, .13, .42), 'k_gruen': (.03, .27, .10), 'k_gelb': (.62, .40, .03), 'k_rosa': (.58, .12, .25), 'k_weiss': (.62, .62, .60)}.items():
    K.farbton(n_, f_, rau=.4, schmutz=.3, var=.08, dichte=.6)
KUNST = ('k_rot', 'k_blau', 'k_gruen', 'k_gelb', 'k_rosa', 'k_weiss')
blattwerk('blatt', (.045, .105, .028))
blattwerk('blatt_h', (.085, .15, .04))
K.farbton('blatt_d', (.012, .025, .010), rau=.8, schmutz=0, var=.2, dichte=.3)
K.glas('glas', vorhang=.45)
K.glas('glas_b', vorhang=.25, farbe=(.030, .055, .055))
K.foto('beton', 'Plaster001', 2.4, hell=.38, farbe=(1.02, 1., .95), schmutz=.8, var=.12, streifen=.6, moos=.12, dichte=.45)
K.foto('laib', 'Plaster001', 2.0, tint='wand', hell=.78, schmutz=.8 if VN else .5, var=.12, streifen=.6 if VN else .3, moos=.05 if VN else 0, dichte=.5)
K.foto('rollo', 'painted_metal_shutter', 1.6, hell=.48, schmutz=.7, dichte=.6)
K.foto('rostwell', 'box_profile_metal_sheet', 1.4, hell=.30, farbe=(1.35, .80, .58), schmutz=.9, var=.25, dichte=.45)
K.foto('gruenwell', 'box_profile_metal_sheet', 1.4, hell=.38, farbe=(.55, 1.0, .80), schmutz=.8, dichte=.45)
K.foto('grauwell', 'box_profile_metal_sheet', 1.4, hell=.46, schmutz=.8, dichte=.45)
K.foto('huettenwand', 'Plaster001', 2.4, tint='wand', hell=.72, schmutz=.7, var=.12, streifen=.6, dichte=.22)
K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.6, abrieb=.6)
K.lack('tuerholz', 'PaintedWood009C', 1.1, schmutz=.6, abrieb=.6)
holz('theke', grund=.24 if VN else .30, tint=None, farbe=(1.12, .92, .72), dichte=.7)
holz('altholz', grund=.13 if VN else .16, tint=None, farbe=(1.1, .9, .75), dichte=.7)
stoffe = {'weiss': (.62, .61, .58), 'blau': (.05, .12, .32), 'rot': (.42, .04, .04), 'grau': (.20, .21, .22), 'gelb': (.58, .38, .08), 'rosa': (.56, .20, .27), 'hblau': (.22, .38, .54), 'schwarz': (.03, .03, .035), 'gruen': (.06, .22, .12)}
for n_, f_ in stoffe.items():
    stoffbahn('st_' + n_, f_, dichte=.55)
for n_, f_, z_, w_ in (('blauweiss', (.04, .13, .40), (.62, .62, .60), .40), ('gruenweiss', (.04, .26, .13), (.62, .62, .58), .40), ('rotweiss', (.46, .05, .04), (.64, .62, .58), .40), ('orange', (.62, .22, .04), (.62, .56, .46), .52)):
    stoffbahn('pl_' + n_, f_, falten=.18, dichte=.5, muster=(z_, w_))
stoffbahn('pl_blau', (.045, .15, .36), falten=.3, dichte=.45)
stoffbahn('pl_rot', (.36, .05, .035), falten=.3, dichte=.45)
if VN:
    PF, STURZ = 'laib', 'laib'
else:
    K.foto('granit', 'Granite002B', .45, schmutz=.5, var=.10, streifen=.2, relief=.6, kante=.01, farbe=(.92, .90, .86), dichte=.5)
    PF, STURZ = 'altholz', 'altholz'


def stubenwand(art, s, hell=1.):
    """Seitenwand des Ladens: ein Streifen des Stubenbilds, der an der hinteren Ecke dort anfängt, wo die Rückwand aufhört"""
    n = 'swand_%s%d' % (art, s > 0)
    if n not in K.mats:
        k = K._neu(n, None, .5)
        u = k.spanne(k.z, -T_, 0, *((.06, .34) if s < 0 else (.94, .66)))
        c = druck.farbe(k, 'stube_' + art, u, k.spanne(k.y, .10, .10 + SH * MASS, 0, 1))
        k.fertig(k.farbmal(c, (hell, hell, hell)), .75, None)
    return n


def tischbild(art, dx, y0, z0, hell=1.25):
    """Ware auf der Treppe, deren vordere Unterkante bei (y0, z0) liegt: das Bild ist schräg von oben aufgenommen und wird genauso zurückgeworfen"""
    n = 'ware_%s_%d_%d_%d' % (art, round(dx * 100), round(y0 * 100), round(z0 * 100))
    if n not in K.mats:
        k, e = K._neu(n, None, 1.15), R(LS.EL)
        u = k.spanne(k.x, dx - LS.BW_ / 2, dx + LS.BW_ / 2, 0, 1)
        h = k.plus(k.mal(k.plus(k.y, -y0), math.cos(e)), k.mal(k.plus(k.z, -z0), -math.sin(e)))
        c = druck.farbe(k, 'tisch_' + art, u, k.spanne(h, LO_, HI_, 0, 1))
        k.fertig(k.farbmal(c, (hell, hell, hell)), .6, None)
    return n


MASS = 2.62 / SH if VN else 2.36 / SH


def ware(b, art, x0, x1, y0, z0, dx=0., n=3, front='theke', boden_=0., reihen=3):
    """Treppe voller Ware mit Brett oder Tuch davor: n von drei Stufen"""
    m, H, D = tischbild(art, dx, y0, z0), (LS.A1 - LS.A0) / 3, LS.TT / 3
    for i in range(n):
        y, z = y0 + H * i, z0 - D * i
        vorn(b, x0, y, x1, y + H + .02, z, m)
        liegt(b, x0, x1, y + H + .02, z - D, z, m, 1)
        for x, s in ((x0, -1), (x1, 1)):
            seite(b, x, y, y + H + .02, z - D, z, front, s, 'wst')
    if y0 > boden_ + .05:
        zf = z0 - .02
        vorn(b, x0, boden_, x1, y0, zf, front, 'wfront')
        for x, s in ((x0, -1), (x1, 1)):
            seite(b, x, boden_, y0, z0 - D * n, zf, front, s, 'wfs')
        b.quader(x0 - .01, y0 - .03, zf - .02, x1 + .01, y0 + .015, z0 + .02, front, ohne='hu')


def eimer(b, x, z, r=.17, n=4, erste=0, h=.26):
    """Gestapelte Eimer oder Wannen: nur die Ränder der oberen schauen heraus"""
    y = 0.
    for i in range(n):
        m = KUNST[(erste + i * 2) % len(KUNST)]
        dreh(b, [(r * .78, 0), (r * .96, h if not i else .085), (r * 1.06, h + .005 if not i else .09), (r * 1.06, h + .03 if not i else .115)] + ([(r * .90, h * .4), (0, h * .4)] if i == n - 1 else []), x, z, y, m, 'eimer%d' % (not i), 5, -110, 110)
        y += (h if not i else .085) - .03


def kleid(b, x, y, z, farbe, w=.44, h=.66, d=0.):
    p = [(x - w / 2 + .10, y - h), (x + w / 2 - .10, y - h), (x + w / 2 - .09, y - .24), (x + w / 2 - .02, y - .30), (x + w / 2, y - .20), (x + w / 2 - .13, y - .01), (x + .05, y), (x, y - .05), (x - .05, y), (x - w / 2 + .13, y - .01), (x - w / 2, y - .20), (x - w / 2 + .02, y - .30), (x - w / 2 + .09, y - .24)]
    beid(b, [(u, v, z + d) for u, v in p], 'st_' + farbe, 'kleid')


def reihe_kleider(b, x0, x1, y, z, saat, h=.66):
    rnd, x, f = random.Random(saat), x0 + .24, list(stoffe)
    b.stab((x0, y + .03, z), (x1, y + .03, z), .024, 'edelstahl')
    while x < x1 - .2:
        kleid(b, x, y, z, rnd.choice(f), rnd.uniform(.40, .48), h * rnd.uniform(.9, 1.1), rnd.uniform(-.015, .015))
        x += rnd.uniform(.40, .50)


def lampion(b, x, y, z, r, mat='k_rot', kappe='k_gelb', n=8, lang=1.5):
    h = r * lang
    duennstab(b, (x, y - .10, z), (x, y + .08, z), .008, 'eisen')
    dreh(b, [(r * .4, -h), (r * .85, -h * .82), (r, -h * .5), (r * .85, -h * .18), (r * .4, 0)], x, z, y - .10, mat, 'lamp%d' % round(lang * 10), n - 2, -125, 125)
    dreh(b, [(r * .42, 0), (r * .42, .025)], x, z, y - .11, kappe, 'lampk', 5, -110, 110)
    dreh(b, [(.012, -.13), (.03, -.02), (r * .4, 0)], x, z, y - .10 - h, kappe, 'lampu', 4, -110, 110)


def ballen(b, x0, x1, z, saat, n=7, h=1.15):
    """Stehende Stoffrollen"""
    rnd, f = random.Random(saat), list(stoffe)
    for i in range(n):
        x, r = x0 + (x1 - x0) * (i + .5) / n, (x1 - x0) / n * .50
        dreh(b, [(r, 0), (r, h * rnd.uniform(.85, 1.1)), (r * .3, h * 1.12), (0, h * 1.12)][:3] + [(0, h * 1.125)], x, z + rnd.uniform(-.03, .03), 0, 'st_' + f[(i * 5 + saat) % len(f)], 'ballen%d%d' % (saat, i), 7)


def topf(b, x, z, i=0, gross=1., m='ton', klein=False):
    """Blumentopf mit Strauch oder langen Blättern"""
    r = .13 * gross
    dreh(b, [(r * .72, 0), (r * 1.08, .23 * gross), (0, .21 * gross)] if klein else [(r * .72, 0), (r, .20 * gross), (r * 1.1, .205 * gross), (r * 1.1, .24 * gross), (0, .21 * gross)], x, z, 0, m, 'topf%d' % round(gross * 10), 4 if klein else 7, *((-100, 100) if klein else (-180, 180)))
    if i % 2:
        for q in range(3 if klein else 7):
            langblatt(b, x, .20 * gross, z, q * 2.4, (.42, .55, .34)[q % 3] * gross, .055, (.5, .3, .8)[q % 3], 'blatt_h', 'tl%d' % (q % 3))
    else:
        strauch(b, x, (.24 + .17) * gross, z, .20 * gross, 5 if klein else 13, 'blatt' if i % 4 else 'blatt_h', 3 + i, 1.1)


def nische(b, stube, y1=None, boden_='beton', decke='dunkel', zurueck=None):
    """Offener Laden: Boden, Decke, Rückwand und Seitenwände mit Ware, alles vom Stubenbild"""
    t, y1 = zurueck or T_, y1 or YS
    liegt(b, -XI, XI, .10, -t, 0, boden_, 1, 'nboden')
    liegt(b, -XI, XI, y1, -t, 0, decke, -1, 'ndecke')
    vorn(b, -XI, .10, XI, y1, -t, stubenglas(stube, 0., .10, glas=0., hell=1.75 if VN else 1.6, dichte=.80, mass=MASS), 'nrueck_' + stube)
    for s in (-1, 1):
        seite(b, s * XI, .10, y1, -t, 0, stubenwand(stube, s, 1.45), -s, 'nseite%d_%s' % (s, stube))
    vorn(b, -XI, 0, XI, .10, 0, boden_, 'schwelle')


def rohling(name, laden=1, **meta):
    b = K.teil(name, 'eg', art='laden' if laden else 'tuer', loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, boden=1, wort=0, bank=0, **meta)
    for s in (-1, 1):
        x0, x1 = (XI, X) if s > 0 else (-X, -XI)
        vorn(b, x0, 0, x1, YS, 0, PF, 'pf%d' % s)
    vorn(b, -X, YS, X, HE, 0, STURZ if VN else 'laib', 'sturz')
    return b


def rolle(b, unten=None):
    """Kasten des Rollladens, auf Wunsch halb heruntergelassen"""
    qk(b, -XI, YS - .26, -.10, XI, YS, .03, 'rollo', 'hlro', 'kasten')
    if unten:
        vorn(b, -XI, unten, XI, YS - .26, -.06, 'rollo', 'rolltor')
        qk(b, -XI, unten - .05, -.09, XI, unten, -.03, 'edelstahl', 'hlro', 'torkante')
    else:
        qk(b, -XI, YS - .32, -.07, XI, YS - .26, -.03, 'edelstahl', 'hlro', 'torkante')


# ---------- Läden ----------
ALLE = []
if VN:
    def laden(key, stube, gewicht=1., unten=None, **meta):
        b = rohling('eg_' + key, gewicht=gewicht, **meta)
        nische(b, stube)
        rolle(b, unten)
        ALLE.append(b.name)
        return b

    b = laden('stoff', 'stoff')
    ware(b, 'stoffe', -1.42, .10, .42, .50)
    ballen(b, .62, 1.50, .16, 3, 5)
    for i, (x, f_) in enumerate(((-1.15, 'rot'), (-.72, 'gelb'), (.95, 'hblau'), (1.28, 'rosa'))):          # Tücher von der Decke
        beid(b, [(x - .20, 1.55 + .1 * (i % 2), .06), (x + .20, 1.55 + .1 * (i % 2), .06), (x + .20, 2.44, .05), (x - .20, 2.44, .05)], 'st_' + f_, 'tuch%d' % (i % 2))
    b = laden('kleid', 'kleider', 1.6)
    reihe_kleider(b, -XI + .03, XI - .03, 2.30, .10, 4)
    reihe_kleider(b, .35, XI - .05, 1.42, .42, 9, .74)
    for x in (.40, 1.50):
        b.stab((x, 0, .42), (x, 1.46, .42), .03, 'edelstahl')
    ware(b, 'stoffe', -1.45, -.35, .42, .50, .3)
    b = laden('eisen', 'eisen')
    ware(b, 'eisen', -1.50, -.10, .40, .55)
    ware(b, 'eisen', .72, 1.50, .30, .52, -.4)
    for i in range(5):          # Schlauchringe und Kabelrollen am Sturz
        dreh(b, [(.11, -.02), (.17, -.03), (.19, .02), (.17, .07), (.11, .06), (.11, -.02)], -1.25 + i * .30, .10 + .02 * (i % 2), 2.20, ('k_gelb', 'k_blau', 'edelstahl', 'k_gruen', 'kabel')[i], 'ring', 6, -180, 180)
        duennstab(b, (-1.25 + i * .30, 2.27, .10), (-1.25 + i * .30, 2.46, .10), .01, 'eisen')
    for i in range(4):
        b.stab((1.02 + i * .12, .0, .14 - .02 * i), (1.02 + i * .12, 1.75 - .1 * i, .06), .03, 'theke' if i % 2 else 'edelstahl')
    b = laden('plastik', 'plastik', 1.4)
    ware(b, 'plastik', -1.45, -.05, .34, .46)
    for i, (x, z, r, n) in enumerate(((.62, .20, .20, 4), (1.05, .32, .22, 3), (1.40, .12, .19, 5), (-1.30, .72, .19, 2))):
        eimer(b, x, z, r, n, i)
    for i in range(6):          # Körbe und Siebe am Haken
        dreh(b, [(.0, 0), (.12, .02), (.17, .16), (.175, .19)], -1.28 + i * .50, .08, 2.06 + .06 * (i % 2), KUNST[(i * 5 + 1) % 6], 'sieb', 5, -110, 110)
        duennstab(b, (-1.28 + i * .50, 2.2, .08), (-1.28 + i * .50, 2.46, .08), .008, 'eisen')
    b = laden('schuh', 'schuhe', 1.2)
    ware(b, 'schuhe', -1.50, -.30, .34, .60)
    ware(b, 'schuhe', .42, 1.50, .34, .60, .5)
    for i in range(9):          # Paare an Schnüren
        for s in (-1, 1):
            b.quader(-1.38 + i * .34 + s * .055 - .04, 2.05 + .1 * (i % 2), .06, -1.38 + i * .34 + s * .055 + .04, 2.30 + .1 * (i % 2), .10, ('st_schwarz', 'st_rot', 'st_weiss', 'stroh', 'st_blau')[i % 5], ohne='h')
    b = laden('papier', 'papier', 1.5)
    ware(b, 'papier', -1.50, -.25, .38, .62)
    ware(b, 'papier', .55, 1.50, .38, .62, .4)
    for i, (x, r, y) in enumerate(((-1.35, .15, 2.62), (-.98, .11, 2.50), (-.62, .17, 2.62), (-.20, .12, 2.46), (.20, .16, 2.64), (.60, .11, 2.52), (.98, .17, 2.62), (1.38, .12, 2.48))):
        lampion(b, x, y - .05, .16 + .10 * (i % 3), r, ('k_rot', 'k_gelb', 'k_rot', 'k_rosa')[i % 4], 'k_gelb', n=6, lang=1.3 + .5 * (i % 2))
    b = laden('tasche', 'taschen')
    ware(b, 'stoffe', -1.50, -.70, .36, .52, -.2)
    for i in range(10):
        x, y = -1.36 + i * .30, 2.30 - .10 * (i % 3)
        b.quader(x - .12, y - .26, .05, x + .12, y, .13, ('st_schwarz', 'st_rot', 'stroh', 'st_blau', 'st_rosa', 'st_gruen')[i % 6], ohne='h')
        for s in (-1, 1):
            duennstab(b, (x + s * .07, y, .09), (x + s * .07, y + .14, .09), .012, 'eisen')
    for i in range(7):          # Kegelhüte gestapelt
        dreh(b, [(.22, 0), (.0, .16)], .95, .30, .62 + .05 * i, 'stroh', 'nonla', 7, -180, 180)
    b.quader(.68, 0, .06, 1.22, .62, .54, 'theke', ohne='hu')
    dreh(b, [(.19, 0), (.20, .02), (.11, .03), (.10, .13), (0, .14)], 1.40, .36, .30, 'stroh', 'hut', 9, -180, 180)
    b.quader(1.26, 0, .14, 1.52, .30, .56, 'altholz', ohne='hu')
    b = laden('obst', 'obst', 1.2)
    ware(b, 'obst', -1.52, -.22, .36, .72)
    ware(b, 'obst', .36, 1.52, .36, .72, .4)
    ware(b, 'gemuese' if 'gemuese' in TISCHE else 'obst', -1.35, -.40, .02, 1.02, -.5, n=1)
    for i in range(3):          # Bananenstauden
        for q in range(5):
            langblatt(b, .75 + i * .32, 2.10, .14, q * .9, -.30, .06, .5, 'k_gelb', 'ban%d' % (q % 2))
        duennstab(b, (.75 + i * .32, 2.08, .14), (.75 + i * .32, 2.46, .14), .014, 'eisen')
    b = laden('trocken', 'kiosk')
    ware(b, 'trocken', -1.50, -.10, .28, .62)
    ware(b, 'trocken', .62, 1.50, .28, .62, .3)
    for i in range(6):          # Tüten am Haken
        x = -1.25 + i * .22
        b.quader(x - .09, 2.0, .05, x + .09, 2.34, .10, ('stroh', 'st_weiss', 'st_rot', 'stroh', 'st_gelb', 'st_gruen')[i], ohne='h')
    b = laden('omai', 'gebaeck')
    ware(b, 'tueten', -1.52, .30, .44, .56)
    dreh(b, [(.16, 0), (.17, .30), (.13, .34), (.13, .37), (0, .38)], 1.05, .34, .40, 'glas', 'glasdose', 8)
    dreh(b, [(.16, 0), (.17, .30), (.13, .34), (.13, .37), (0, .38)], 1.38, .34, .40, 'k_rot', 'glasdose', 8)
    b.quader(.84, 0, .10, 1.54, .40, .56, 'theke', ohne='hu')
    b = laden('pho', 'lokal', 1.3)          # Garküche: Suppentopf vorn, niedrige Kunststoffhocker auf dem Gehweg
    b.quader(-1.50, 0, .02, -.62, .72, .52, 'edelstahl', ohne='hu')
    vorn(b, -1.46, .06, -.66, .66, .524, 'k_rot', 'phofront')
    dreh(b, [(.24, 0), (.25, .34), (.22, .35), (.22, .30), (0, .30)], -1.20, .27, .72, 'edelstahl', 'topfgross', 10, -180, 180)
    dreh(b, [(.14, 0), (.16, .18), (.0, .20)], -.82, .27, .72, 'edelstahl', 'topfklein', 8, -180, 180)
    for i, (x, z) in enumerate(((.10, .42), (1.32, .40), (.12, .92), (1.30, .95))):
        hocker(b, x, z, ('k_blau', 'k_rot')[i % 2], .28, .25)
    b.quader(.42, .42, .30, 1.02, .46, .98, 'k_blau', ohne='')
    for x in (.47, .97):
        for z in (.35, .93):
            duennstab(b, (x, 0, z), (x, .42, z), .034, 'k_blau')
    dreh(b, [(.035, 0), (.035, .14), (0, .18)], .62, .60, .46, 'k_rot', 'flasche', 6, -180, 180)
    dreh(b, [(.05, 0), (.05, .10), (0, .10)], .80, .66, .46, 'k_weiss', 'becher', 6, -180, 180)
    b = laden('cafe', 'cafe', 1.1)
    for i, (x, z) in enumerate(((-1.35, .34), (-.55, .36), (.45, .36), (1.30, .86))):
        hocker(b, x, z, 'altholz', .30, .26)
    for x in (-.95, .90):
        b.quader(x - .22, .36, .36, x + .22, .40, .80, 'theke', ohne='')
        for q in (-.17, .17):
            for z in (.41, .75):
                duennstab(b, (x + q, 0, z), (x + q, .36, z), .034, 'altholz')
        dreh(b, [(.04, 0), (.045, .11), (0, .11)], x, .58, .40, 'k_weiss', 'becher2', 6, -180, 180)
    topf(b, 1.38, .16, 1, 1.2, 'topfblau')
    b = laden('taphoa', 'kiosk', 1.1)
    ware(b, 'tueten', -1.50, -.35, .30, .60, .4)
    for i in range(4):          # Getränkekästen
        for j in range(3 - i % 2):
            b.quader(.52 + i * .26 - .0, j * .24, .16, .52 + i * .26 + .245, j * .24 + .23, .54, KUNST[(i * 2 + j) % 4], ohne='hu')
    for i in range(12):          # Streifen mit kleinen Tüten
        x = -1.40 + i * .25
        b.quader(x - .055, 1.80 + .1 * (i % 3), .05, x + .055, 2.42, .075, ('st_gelb', 'st_rot', 'st_gruen', 'st_weiss', 'st_hblau')[i % 5], ohne='h')
    b = laden('gom', 'kunst', .8)
    ware(b, 'keramik', -1.50, -.15, .36, .58)
    ware(b, 'keramik', .58, 1.50, .36, .58, .4)
    for i, x in enumerate((-1.35, -.95)):
        dreh(b, [(.10, 0), (.17, .16), (.15, .34), (.07, .44), (.09, .50), (0, .48)], x, .78, 0, 'topfblau' if i else 'ton', 'vase', 9, -180, 180)
    b = laden('halb', 'eisen', .5, 1.55)          # Rollladen halb unten
    ware(b, 'eisen', -1.45, -.5, .20, .40, .2, n=2)
    b = laden('halb_b', 'taschen', .4, 1.95)
    eimer(b, 1.25, .22, .18, 2, 1)
    ALLE.remove('eg_halb'), ALLE.remove('eg_halb_b')
    b = rohling('eg_zu', gewicht=.35)
    vorn(b, -XI, 0, XI, YS - .26, -.06, 'rollo', 'rolltor')
    rolle(b)

    # Wohnhäuser ohne Laden: offenes Scherengitter mit Moped im Flur, altes Holztor
    def moped(b, cx, z, farbe, nr=0):
        """Motorroller schräg von vorn, einfache Körper: im Halbdunkel des Flurs reicht das"""
        for zr in (z - 1.05, z):
            for s in (-1, 1):
                p = [(cx + s * .045, .27 + .27 * math.sin(R(q * 36)), zr + .27 * math.cos(R(q * 36))) for q in range(10)]
                Q(b, p if s < 0 else p[::-1], 'kabel', 'rad')
            vorn(b, cx - .045, .06, cx + .045, .48, zr + .24, 'kabel', 'reifen')
        p = [(cx - .10, .34, z - .10), (cx + .10, .34, z - .10), (cx + .20, .62, z - .20), (cx + .13, .98, z - .26), (cx - .13, .98, z - .26), (cx - .20, .62, z - .20)]          # Beinschild, nach unten schmal
        Q(b, p, farbe, 'schild'), Q(b, [(u, v, w - .07) for u, v, w in p[::-1]], 'dunkel', 'schildh')
        for (u0, v0, w0), (u1, v1, w1) in zip(p, p[1:] + p[:1]):
            Q(b, [(u0, v0, w0), (u0, v0, w0 - .07), (u1, v1, w1 - .07), (u1, v1, w1)], farbe)
        b.quader(cx - .06, .46, z - .22, cx + .06, .56, z + .24, farbe, ohne='h')
        for s in (-1, 1):
            duennstab(b, (cx + s * .24, 1.06, z - .24), (cx + s * .24, 1.22, z - .24), .014, 'eisen')
            b.quader(cx + s * .28 - .055, 1.20, z - .25, cx + s * .28 + .055, 1.28, z - .225, 'kabel')
        b.quader(cx - .15, .30, z - 1.15, cx + .15, .72, z - .50, farbe, ohne='h')
        b.quader(cx - .14, .72, z - 1.20, cx + .14, .80, z - .48, 'dunkel', ohne='h')
        b.quader(cx - .13, .26, z - .55, cx + .13, .32, z - .25, 'dunkel', ohne='h')
        b.quader(cx - .09, .98, z - .27, cx + .09, 1.10, z - .15, farbe)
        vorn(b, cx - .06, .98, cx + .06, 1.07, z - .145, 'k_weiss', 'licht')
        b.stab((cx - .32, 1.06, z - .24), (cx + .32, 1.06, z - .24), .03, 'kabel')
    for i, (st, f_, x) in enumerate((('tee', 'k_rot', .55), ('apotheke', 'st_schwarz', -.55))):
        if st not in STUBEN:
            st = 'kunst'
        b = rohling('eg_flur%s' % ('', '_b')[i], 0, gewicht=2.2)
        nische(b, st)
        moped(b, x, -.10, f_)
        for q in range(7):          # zusammengeschobenes Scherengitter
            xg = (-XI + .03 + q * .06) if x > 0 else (XI - .03 - q * .06)
            b.stab((xg, .10, -.05), (xg, YS, -.05), .022, 'gruenwell' if i else 'altholz')
        topf(b, -x * 1.9, .22, i, 1.1)
        qk(b, -XI, YS - .40, -.10, XI, YS, -.02, 'altholz', 'hlro', 'kaempfer')
    b = rohling('eg_tor', 0, gewicht=1.)          # vierflügeliges Holztor mit Oberlicht
    seite(b, -XI, 0, YS, -.14, 0, PF, 1, 'torl'), seite(b, XI, 0, YS, -.14, 0, PF, -1, 'torl')
    liegt(b, -XI, XI, YS, -.14, 0, PF, -1, 'torl_o')
    vorn(b, -XI, 0, XI, 2.10, -.14, 'tuerholz', 'torblatt')
    vorn(b, -XI, 2.10, XI, YS, -.14, 'glas', 'oberlicht')
    b.gitter(-XI, 2.14, XI, YS, -.10, 14, 1, 'eisen', d=.018)
    for q in range(5):
        x = -XI + q * 2 * XI / 4
        qk(b, x - .03, 0, -.14, x + .03, 2.10, -.10, 'tuerholz', 'hou', 'torst')
    for q in range(4):
        x = -XI + (q + .5) * 2 * XI / 4
        for y0, y1 in ((.14, .85), (.98, 2.0)):
            rahmen(b, x - .30, y0, x + .30, y1, -.14, -.115, .05, 'tuerholz', key='torf')
    qk(b, -XI, 2.07, -.14, XI, 2.15, -.08, 'tuerholz', 'hlr', 'torq')
else:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ladenzeile_ginza.py'), encoding='utf8').read())


def flacher_kasten():
    """Die Ware ragt bis 1 m auf den Gehweg. Stünde das im Kasten, hielte die Welt das ganze Feld für einen Vorbau und ließe das Vordach darüber weg"""
    for b in K.teile:
        if b.rolle == 'eg':
            lo, hi = b.grenzen()
            b.meta['kasten'] = [round(float(v), 3) for v in (*lo, hi[0], hi[1], min(hi[2], .44))]


def loch(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, h)


def waesche(b, x0, x1, y, z, saat):
    """Wäsche auf der Stange: Hemden, Hosen, Handtücher in wechselnder Folge"""
    rnd, x, f = random.Random(saat), x0 + .06, list(stoffe)
    b.stab((x0, y, z), (x1, y, z), .02, 'edelstahl')
    while x < x1 - .30:
        w = rnd.choice((.30, .42, .44, .50))
        if x + w > x1:
            break
        if w in (.42, .44):
            kleid(b, x + w / 2, y - .02, z, rnd.choice(f), w, rnd.uniform(.54, .66), rnd.uniform(-.01, .01))
        else:
            h = rnd.uniform(.5, .8)
            beid(b, [(x, y - h, z), (x + w, y - h, z), (x + w, y + .01, z), (x, y + .01, z)], 'st_' + rnd.choice(f))
        x += w + rnd.uniform(.04, .16)


def topf_an(b, x, y, z, i, gross=1.):
    n0 = len(b.v)
    topf(b, x, z, i, gross, klein=True)
    b.v[n0:] = [(p[0], p[1] + y, p[2]) for p in b.v[n0:]]


def plane(name, mat, gewicht, ze=1.25, fall=.62, volant=.20, blech=False, ton='#5a6a80', yo=-.68, anteil=.92):
    b = K.teil(name, 'lauf', breite=1.7, ebene=[1], ab=2, gruppe='vordach', gewicht=gewicht, an=['laden'], anteil=anteil, ecke=0, vorn=1, bank=0, kern=[[0, yo - .08], [ze, yo - .02 - fall], [ze, yo + .04 - fall], [0, yo]], kernton=ton, **({'vv': 0} if name != 'lauf_plane' else {}))
    ye, br = yo - fall, 1.7
    Q(b, [(0, ye, ze), (br, ye, ze), (br, yo, 0), (0, yo, 0)], mat, 'pl')
    Q(b, [(br, ye - .012, ze - .01), (0, ye - .012, ze - .01), (0, yo - .014, 0), (br, yo - .014, 0)], mat, 'plu')
    for x, s in ((0, -1), (br, 1)):
        p = [(x, ye - (0 if blech else volant), ze), (x, ye - (0 if blech else volant), ze - .02), (x, yo - .014, 0), (x, yo, 0), (x, ye, ze)]
        Q(b, p if s > 0 else p[::-1], mat, 'plw%d' % s)
    if blech:
        vorn(b, 0, ye - .05, br, ye + .003, ze + .002, mat, 'plst')
    else:          # gewellter Saum
        n = 6
        p = [(br * i / (2 * n), ye - volant * (1 if i % 2 else .72), ze + .003) for i in range(2 * n + 1)]
        Q(b, p + [(br, ye, ze + .003), (0, ye, ze + .003)], mat, 'plv')
        Q(b, [(q[0], q[1], ze - .008) for q in p[::-1]] + [(0, ye, ze - .008), (br, ye, ze - .008)], mat, 'plvr')
    b.stab((.12, ye + .02, .02), (.12, ye - .02, ze - .03), .022, 'eisen')
    return b


def buendel(name, n, y0, streu, anteil, saat, ebene, dick):
    b = K.teil(name, 'lauf', breite=3.4, ebene=ebene, anteil=anteil, ecke=0, kern=0, vorn=1, bank=0)
    rnd = random.Random(saat)
    for i in range(n):
        y, z, s_, d = y0 + rnd.uniform(-streu, streu), .13 + rnd.uniform(0, .16), rnd.uniform(.03, .16), rnd.choice((.012, .016, .022, dick))
        p = [(3.4 * q / 3, y - s_ * math.sin(math.pi * q / 3), z) for q in range(4)]
        for u, v in zip(p, p[1:]):
            duennstab(b, u, v, d, 'kabel')
    return b


if VN:
    # ---------- Obergeschosse ----------
    def fluegel(b, x, y0, y1, w, s, offen=0., zv=.045):
        """Fensterladen mit Lamellen; s = -1 links, +1 rechts; offen: liegt neben der Öffnung an der Wand"""
        x0, x1 = (x - w, x) if s < 0 else (x, x + w)
        qk(b, x0, y0, .008, x1, y1, zv, 'lamellen', 'h', 'flg')
        rahmen(b, x0, y0, x1, y1, zv, zv + .012, .055, 'tuerholz', key='flr')
        qk(b, x0 + .055, (y0 + y1) / 2 - .03, zv, x1 - .055, (y0 + y1) / 2 + .03, zv + .012, 'tuerholz', 'houlr', 'flm')

    def oeffnung(name, w, h, sitz, gewicht, laeden=2, glas='glas', tuch=None, **meta):
        LO = loch(w, h)
        b = K.teil(name, 'og', loch=LO, sitz=sitz, gewicht=gewicht, **meta)
        b.laibung(LO, .16, 'laib', unten=False)
        if laeden == 0:          # geschlossene Läden
            for s in (-1, 1):
                x0, x1 = (0, w / 2) if s > 0 else (-w / 2, 0)
                vorn(b, x0, 0, x1, h, -.06, 'lamellen', 'zuflg')
                rahmen(b, x0 + .004, .004, x1 - .004, h - .004, -.06, -.04, .06, 'tuerholz', key='zufr')
        else:
            b.fenster(LO, .12, 'tuerholz', glas, nx=2, ny=3 if h > 1.8 else 2, rb=.055)
            for s in (-1, 1):
                if laeden == 2 or s < 0:
                    fluegel(b, s * w / 2, 0, h, w / 2, s)
                else:
                    x0 = 0
                    vorn(b, x0, 0, w / 2, h, -.05, 'lamellen', 'zuflg')
        return b

    def sturz(b, w, h):
        b.quader(-w / 2 - .12, h + .02, 0, w / 2 + .12, h + .12, .10, 'laib', ohne='h')

    def balkon(b, art, t, bb, saat, waesche_=0, pflanzen=()):
        b.quader(-bb, -.18, 0, bb, 0, t, 'laib', ohne='h')
        if art == 'eisen':
            for p, q in (((-bb + .02, t - .03), (bb - .02, t - .03)), ((-bb + .02, 0), (-bb + .02, t - .03)), ((bb - .02, 0), (bb - .02, t - .03))):
                for y in (.08, .92):
                    duennstab(b, (p[0], y, p[1]), (q[0], y, q[1]), .036, 'eisen')
            n = round(2 * bb / .17)
            for i in range(n + 1):
                duennstab(b, (-bb + .02 + i * (2 * bb - .04) / n, .08, t - .03), (-bb + .02 + i * (2 * bb - .04) / n, .92, t - .03), .018, 'eisen')
            for i in range(0, n // 2, 3):          # Schwung im Gitter
                cx = -bb + .02 + (i * 2 + 1) * (2 * bb - .04) / n
                for u, v in (((cx - .10, .50), (cx, .66)), ((cx, .66), (cx + .10, .50)), ((cx + .10, .50), (cx, .34)), ((cx, .34), (cx - .10, .50))):
                    duennstab(b, (*u, t - .03), (*v, t - .03), .014, 'eisen')
            for s in (-1, 1):
                for q in range(1, 4):
                    seitstab(b, s * (bb - .02), .08, .92, t * q / 4, .018, 'eisen')
        else:          # Baluster aus Beton
            b.quader(-bb, .82, t - .14, bb, .92, t + .02, 'laib', ohne='')
            for s in (-1, 1):
                b.quader(s * (bb - .07) - .07, 0, t - .14, s * (bb - .07) + .07, .82, t, 'laib', ohne='ou')
                b.quader(s * (bb - .05) - .05, .82, 0, s * (bb - .05) + .05, .92, t - .14, 'laib', ohne='hv')
                for q in range(1, 3):
                    dreh(b, [(.05, 0), (.065, .14), (.035, .46), (.055, .82)], s * (bb - .06), t * q / 3.4, 0, 'laib', 'balus', 3, -180, 180)
            n = round(2 * bb / .30)
            for i in range(1, n):
                dreh(b, [(.05, 0), (.065, .14), (.035, .46), (.055, .82)], -bb + .07 + i * (2 * bb - .14) / n, t - .07, 0, 'laib', 'balusv', 3, -100, 100)
        for i, (x, gr) in enumerate(pflanzen):
            topf_an(b, x, .03, t - .20, saat + i, gr)
        if waesche_:
            waesche(b, -bb + .08, bb - .08, 2.02, t - .10, waesche_)
            for x in (-bb + .25, bb - .25):
                duennstab(b, (x, 2.02, t - .10), (x, 2.35, t - .10), .012, 'eisen')
                duennstab(b, (x, 2.35, 0), (x, 2.35, t - .10), .014, 'eisen')

    b = oeffnung('og_laden', 1.25, 1.75, .75, 2.4, art='fenster'); sturz(b, 1.25, 1.75)
    b.quader(-.75, -.08, -.1, .75, 0, .10, 'laib', ohne='h')
    b = oeffnung('og_laden_b', 1.25, 1.75, .75, 1.5, 1, art='fenster', familie='og_laden'); sturz(b, 1.25, 1.75)
    b.quader(-.75, -.08, -.1, .75, 0, .10, 'laib', ohne='h')
    b = oeffnung('og_laden_zu', 1.25, 1.75, .75, 1.3, 0, art='fenster', familie='og_laden'); sturz(b, 1.25, 1.75)
    b.quader(-.75, -.08, -.1, .75, 0, .10, 'laib', ohne='h')
    for i, (art_, pf, wa, gw, lae) in enumerate((('eisen', ((-1.0, 1.), (-.62, .8), (.95, 1.1)), 0, 2.0, 2), ('eisen', ((1.0, .9),), 5, 1.5, 1), ('stein', ((-.9, .9), (.4, .8), (.9, 1.)), 0, 1.4, 2), ('stein', (), 12, .9, 0), ('eisen', ((-1.05, 1.2), (-.6, 1.), (.55, 1.), (1.05, 1.2)), 0, 1.1, 0))):
        b = oeffnung('og_balkon' + ('', '_b', '_c', '_d', '_e')[i], 1.30, 2.45, .06, gw, lae, art='balkontuer', familie='og_balkon' if art_ == 'eisen' else 'og_balustrade')
        balkon(b, art_, .82, 1.38, i * 3 + 1, wa, pf)
        if i in (1, 3):
            blechdach(b, -1.45, 1.45, 2.62, .95, ('gruenwell', 'rostwell')[i == 3], fall=.20, stuetz=False)
        else:
            sturz(b, 1.30, 2.45)
    LO = loch(2.5, 1.55)          # Fensterband aus Aluminium, darüber ein Blechdach
    for i in range(2):
        b = K.teil('og_band' + ('', '_b')[i], 'og', loch=LO, sitz=.85, gewicht=1.6 - .5 * i, art='fenster', familie='og_band')
        b.laibung(LO, .12, 'laib', unten=False)
        b.fenster(LO, .08, 'alu' if not i else 'tuerholz', 'glas_b' if not i else 'glas', nx=4, ny=1, rb=.05)
        b.quader(-1.25, 1.12, -.11, 1.25, 1.17, -.06, 'alu' if not i else 'tuerholz', ohne='hlr')
        b.quader(-1.32, -.08, -.1, 1.32, 0, .08, 'laib', ohne='h')
        blechdach(b, -1.42, 1.42, 1.66, .55, ('grauwell', 'rostwell')[i], fall=.16, stuetz=False)
    LO = loch(1.7, 1.45)          # Gitterkorb voller Pflanzen
    b = K.teil('og_korb', 'og', loch=LO, sitz=.85, gewicht=1.5, art='fenster')
    b.laibung(LO, .12, 'laib', unten=False)
    b.fenster(LO, .08, 'tuerholz', 'glas', nx=3, ny=1, rb=.05)
    kaefig(b, -1.0, 1.0, -.18, 1.60, .55, 'eisen', nx=10, d=.016, mitte=(.38,), seiten=2, dach='gruenwell')
    b.quader(-.99, -.18, .03, .99, -.15, .53, 'altholz', ohne='h')
    for i, (x, g) in enumerate(((-.70, 1.), (-.28, .8), (.15, 1.1), (.62, .9))):
        topf_an(b, x, -.15, .28, i + 1, g)
    LO = loch(2.6, 2.5)          # Balkon mit Blech und Fenstern zugebaut
    b = K.teil('og_vorbau', 'og', loch=LO, sitz=.05, gewicht=1.1, art='balkontuer', balkon=1)
    t = .80
    b.quader(-1.42, -.18, 0, 1.42, 0, t, 'laib', ohne='h')
    for s in (-1, 1):
        seite(b, s * 1.38, 0, 2.52, 0, t - .04, 'gruenwell', s, 'vbs')
    vorn(b, -1.38, 0, 1.38, 1.0, t - .04, 'gruenwell', 'vbv')
    vorn(b, -1.38, 1.0, 1.38, 2.30, t - .08, 'glas', 'vbg')
    vorn(b, -1.38, 2.30, 1.38, 2.52, t - .04, 'tuerholz', 'vbo')
    for i in range(6):
        x = -1.38 + i * (2.76 - .06) / 5
        qk(b, x, 1.0, t - .08, x + .06, 2.30, t - .03, 'tuerholz', 'hou', 'vbp')
    for y in (1.0, 1.95):
        qk(b, -1.38, y, t - .08, 1.38, y + .05, t - .025, 'tuerholz', 'hlr', 'vbq')
    blechdach(b, -1.50, 1.50, 2.54, t + .15, 'rostwell', fall=.18, stuetz=False)

    # ---------- Vordächer: Planen und Wellblech, an der Fassade durchlaufend ----------
    plane('lauf_plane', 'pl_blauweiss', 2.2, ton='#7f90b8')
    plane('lauf_plane_g', 'pl_gruenweiss', 1.4, ton='#7fa890')
    plane('lauf_plane_r', 'pl_rotweiss', 1.4, ton='#b8786c')
    plane('lauf_plane_b', 'pl_blau', 1.3, 1.35, .50, ton='#3f6494')
    plane('lauf_plane_o', 'pl_orange', .9, ton='#c08a58')
    plane('lauf_blech', 'rostwell', 1.5, 1.10, .34, blech=True, ton='#6f4c3a')
    plane('lauf_blech_g', 'gruenwell', 1.2, 1.15, .36, blech=True, ton='#4f7464')

    # ---------- Schilder ----------
    for k, _, _, namen in LAEDEN:
        for i, (w, *_) in enumerate(namen):
            b = K.teil('anbau_schild_%s%d' % (k, i), 'anbau', platz='mitte', an=['eg_' + k], hoehe=3.24 + .012 * i, anteil=1 if i else .8, einmal=1, vorn=1, wort=w if i < len(namen) - 1 else 0, fern=1)
            schildkasten(b, 's_%s%d' % (k, i), -SW_ / 2, 0, SW_ / 2, SH_, .0, .10)
    for i, (k, w, *_) in enumerate(AUSL):
        b = K.teil('anbau_ausleger_' + k, 'anbau', platz='grenze', geschosse='og', hoehe=.25 + .28 * (i % 4), anteil=.10, einmal=1, vorn=1, wort=w)
        nasenschild(b, 'v_' + k, .16, .16 + AW, 0, AH, .11)
    for n in (12, 27, 34, 48, 59, 73):
        b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['eg_tor', 'eg_flur', 'eg_flur_b'], hoehe=2.86, anteil=.6, einmal=1, vorn=1, beiLaden=0, wort=0)
        vorn(b, -.12, 0, .12, .16, .012, druck('nr_%d' % n, 'x', -.12, .12, 0, .16, rau=.3, schmutz=.35, dichte=1.6))
        b.quader(-.12, 0, 0, .12, .16, .0118, 'metall', ohne='hv')

    # ---------- Kabel, Klima, Kleinkram ----------
    b = buendel('lauf_kabel', 8, .16, .10, .85, 4, [1], .045)
    for cx, r in ((.7, .17), (2.4, .17)):          # aufgerollte Reserve hängt im Bündel
        for u in range(6):
            duennstab(b, (cx + r * math.cos(R(u * 60)), .02 + r * math.sin(R(u * 60)), .31), (cx + r * math.cos(R(u * 60 + 60)), .02 + r * math.sin(R(u * 60 + 60)), .31), .014, 'kabel')
    b.quader(1.45, -.02, .0, 1.75, .36, .16, 'metall', ohne='h')
    buendel('lauf_kabel_o', 6, .12, .06, .35, 9, [2], .025)
    b = K.teil('anbau_klima', 'anbau', platz='grenze', hoehe=1.70, anteil=.42, geschosse='og')
    klima(b, 0, 0)
    b.stab((-.44, .20, .03), (-.44, -.90, .03), .035, 'pvc')
    b = K.teil('anbau_klima_zwei', 'anbau', platz='grenze', hoehe=.55, anteil=.22, geschosse='og')
    klima(b, 0, 0), klima(b, .06, .72)
    b.stab((.50, .20, .03), (.50, 1.9, .03), .03, 'pvc')
    b = K.teil('anbau_klima_seite', 'anbau', platz='grenze', hoehe=1.9, anteil=.5, geschosse='alle', vorn=-1, wort=0)
    klima(b, 0, 0)
    b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)
    b.stab((0, 0, .07), (0, 6., .07), .09, 'pvc')
    for y in (.6, 2.4, 4.2, 5.8):
        b.quader(-.06, y, 0, .06, y + .05, .125, 'pvc', ohne='h')
    b = K.teil('anbau_fahne', 'anbau', platz='grenze', geschosse='og', hoehe=1.0, anteil=.10, einmal=1, vorn=1, wort=0)          # rote Fahne mit gelbem Stern an schräger Stange
    for q in range(4):
        b.stab((0, .30 * q, .28 * q), (0, .30 * q + .32, .28 * q + .02), .025, 'edelstahl')
        b.stab((0, .30 * q + .31, .28 * q), (0, .30 * q + .31, .28 * q + .30), .025, 'edelstahl')
    beid(b, [(0, .10, 1.10), (0, .16, .36), (0, .98, .72), (0, 1.22, 1.12)][::-1], 'k_rot')

    # ---------- Gesimse, Sockel, Dach ----------
    b = K.teil('sims', 'sims', breite=2.0)
    b.profil([(0, -.22), (.06, -.20), (.09, -.10), (.16, -.08), (.16, .02), (0, .02)], 0, 2.0, 'beton')
    b = K.teil('band', 'band', breite=2.0)
    b.profil([(0, -.09), (.05, -.09), (.05, .06), (0, .06)], 0, 2.0, 'beton')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(.03, 0), (.03, .48), (0, .50)], 0, 2.0, 'beton')
    for i, (form, gw) in enumerate((([(-1.7, 0), (1.7, 0), (1.7, .55), (1.15, .55), (1.0, .85), (.55, .95), (.35, 1.25), (-.35, 1.25), (-.55, .95), (-1.0, .85), (-1.15, .55), (-1.7, .55)], 1.), ([(-1.7, 0), (1.7, 0), (1.7, .95), (.7, .95), (.7, 1.2), (-.7, 1.2), (-.7, .95), (-1.7, .95)], 1.))):
        b = K.teil('krone_%s' % 'ab'[i], 'krone', breite=3.4, gewicht=gw)          # Schaugiebel aus Putz
        p = [(x + 1.7, y) for x, y in form]
        Q(b, [(x, y, .02) for x, y in p], 'laib'), Q(b, [(x, y, -.18) for x, y in p[::-1]], 'laib')
        for (xa, ya), (xb, yb) in zip(p[1:], p[2:] + p[:1]):
            Q(b, [(xa, ya, .02), (xa, ya, -.18), (xb, yb, -.18), (xb, yb, .02)], 'laib')
        b.quader(.55, .30, .02, 2.85, .36, .06, 'laib', ohne='h')

    def huette(name, w, t, h, wand_, dachm, gewicht, geneigt):
        b = K.teil(name, 'dach', art='aufbau', nur='flach', gewicht=gewicht)
        x, z, u = w / 2, t / 2, .25
        hi = h + geneigt
        vorn(b, -x, 0, x, h, z, wand_)
        Q(b, [(x, 0, -z), (-x, 0, -z), (-x, hi, -z), (x, hi, -z)], wand_)
        Q(b, [(x, 0, z), (x, 0, -z), (x, hi, -z), (x, h, z)], wand_)
        Q(b, [(-x, 0, -z), (-x, 0, z), (-x, h, z), (-x, hi, -z)], wand_)
        s, zv, zh = geneigt / t, z + u, -z - u
        yv, yh, d = h - s * u, hi + s * u, .05
        Q(b, [(-x - u, yv + d, zv), (x + u, yv + d, zv), (x + u, yh + d, zh), (-x - u, yh + d, zh)], dachm)
        Q(b, [(x + u, yv, zv), (-x - u, yv, zv), (-x - u, yh, zh), (x + u, yh, zh)], dachm)
        Q(b, [(-x - u, yv, zv), (x + u, yv, zv), (x + u, yv + d, zv), (-x - u, yv + d, zv)], dachm)
        Q(b, [(x + u, yh, zh), (-x - u, yh, zh), (-x - u, yh + d, zh), (x + u, yh + d, zh)], dachm)
        vorn(b, -x + .2, .0, -x + 1.0, 1.95, z + .01, 'tuerholz')
        vorn(b, -x + 1.2, .9, x - .2, 1.8, z + .01, 'glas')
    huette('dach_huette', 2.8, 3.0, 2.2, 'gruenwell', 'rostwell', 1.6, .4)
    huette('dach_huette_b', 2.6, 2.6, 2.3, 'huettenwand', 'grauwell', 1.3, .35)
    b = K.teil('dach_tank', 'dach', art='tank', nur='flach', gewicht=2.6)          # liegender Edelstahltank auf Gestell
    n, r = 12, .42
    p = [(r * math.cos(R(360 * i / n)), 1.25 + r * math.sin(R(360 * i / n))) for i in range(n)]
    b.profil(p + [p[0]], -.70, .70, 'edelstahl')
    Q(b, [(.70, q[1], q[0]) for q in reversed(p)], 'edelstahl'), Q(b, [(-.70, q[1], q[0]) for q in p], 'edelstahl')
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.stab((sx * .55, 0, sz * .32), (sx * .55, 1.0, sz * .32), .045, 'metall')
    b = K.teil('dach_antenne', 'dach', art='antenne', nur='flach', gewicht=.7, kern=0)
    b.stab((0, 0, 0), (0, 2.6, 0), .035, 'metall')
    for i in range(6):
        b.stab((-.28 + .02 * i, 2.5, -.4 + i * .15), (.28 - .02 * i, 2.5, -.4 + i * .15), .012, 'metall')
    b.stab((0, 2.5, -.45), (0, 2.5, .4), .018, 'metall')

    AKZ = ['#5f7a5c', '#4a6a58', '#6a4a30', '#7d9a8e', '#54402e', '#3f6a78', '#8a8268']
    K.kacheln.update({'wand': {'c': 'suedostasien_k_wand_c.webp', 'c_k': 'suedostasien_k_wand_c_k.webp', 'breite': 2.0, 'n': 'suedostasien_k_wand_n.webp'},
                      'mauer': {'c': 'suedostasien_k_mauer_c.webp', 'c_k': 'suedostasien_k_mauer_c_k.webp', 'breite': 2.2, 'n': 'suedostasien_k_mauer_n.webp'},
                      'dach': {'c': 'suedostasien_k_dach_c.webp', 'c_k': 'suedostasien_k_dach_c_k.webp', 'breite': 4.0, 'n': 'suedostasien_k_dach_n.webp', 'orm': 'suedostasien_k_dach_orm.webp'}})
    GELB = ['#e8c564', '#e2b64e', '#ecd183', '#d9ac52', '#efd998', '#e6be70']
    PASTELL = ['#e9e0c4', '#cfdcc0', '#bcd4c8', '#c4d3dc', '#e4c4b0', '#ddd3bd', '#e8d8a8']
    K.regeln = {
        'feld': [2.9, 4.1], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .10, 'wand': {'name': 'putz', 'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .24, 'feucht': .85, 'algen': .5, 'flecken': .7, 'laufspuren': 1},
        'farben': {'wand': GELB + PASTELL + GELB[:4], 'akzent': AKZ}, 'brandwand': {'farbe': '#a59c88'},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#b9b4a8', 'farben': ['#b9b4a8', '#a9a69c', '#c4a894', '#9fa39c', '#b3a694'], 'kamine': 1.8, 'attika': .8},
        'haus': {'breite': [3.2, 4.3], 'traufsprung': 4.4}, 'balkon': 0, 'edel': 0, 'band': .5, 'dg': 0, 'krone': .4, 'symmetrie': 0, 'tueren': {'abstand': 60, 'mitte': 0, 'wand': 2.9}, 'hof': {'fenster': .6}}
    kw = dict(wand=L_('#e2b64e'), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
    S_ = lambda k, i=0: 'eg_%s+anbau_schild_%s%d' % (k, k, i)
    flacher_kasten()
    schluss(AKZ, [([[S_('stoff'), S_('kleid'), S_('eisen'), S_('plastik'), S_('schuh')], ['og_laden', 'og_balkon', 'og_band', 'og_balkon_c', 'og_korb'], ['og_balkon_b', 'og_laden_b', 'og_vorbau', 'og_balkon_d', 'og_balkon_e']], kw),
                  ([[S_('papier'), S_('tasche'), S_('obst'), S_('trocken'), S_('omai')]], {**kw, 'hoehe': 560}), ([[S_('pho'), S_('cafe'), S_('taphoa'), S_('gom'), 'eg_halb']], {**kw, 'hoehe': 560}),
                  ([['eg_flur', 'eg_tor', 'eg_flur_b', 'eg_halb_b', 'eg_zu']], {**kw, 'hoehe': 560})], PNG, grund=.62)
else:
    flacher_kasten()
    ginza_oben()
