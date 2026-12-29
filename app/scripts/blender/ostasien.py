# Heutige Stadtstraßen Ostasiens, drei eigenständige Bausätze:
#   ostasien         chinesisches Festland: Wohnblöcke ohne Aufzug mit Fliesen, verglasten Balkonen, Gitterkästen; unten Läden mit breiten Leuchtschildern (vereinfachte Zeichen)
#   ostasien_taiwan  Taipeh: Laubengänge (Qilou), Klinkerriemchen und Waschputz, Fenstergitter mit Regendach, gestapelte Hochschilder, Dachhütten (Langzeichen)
#   ostasien_hongkong  Hongkong: schmale hohe Häuser mit Mosaikfliesen, winzigen Fenstern, Klimageräten, Neonschildern weit über der Straße, Bambusgerüst
#   ostasien_korea   Seoul: gedämpft rotbraune Backsteinvillen, Granitsockel, graugrüne Dachhaut, Wassertanks, Gasleitungen (Hangul)
# Aufruf: OSTASIEN=china|taiwan|korea|hongkong blender -b --factory-startup -P ostasien.py -- <Texturensammlung> <Ausgabeordner> [Vorschau.png]
# Umgebung wie bei ostasien_alt.py: OSTASIEN_ROH, RAMPE_SCHNELL, OSTASIEN_BOGEN
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ostasien_hilfen as oh
from ostasien_hilfen import *
from rampe import argumente
from ostasien_auslagen import lin as L_

a = argumente()
WAS = os.environ.get('OSTASIEN', 'china')
PNG = a[2] if len(a) > 2 else None
HE, OG, BW = 3.6, 2.95, 3.2
X, PB = BW / 2, .15
CN, TW, KR, HK = (WAS == k for k in ('china', 'taiwan', 'korea', 'hongkong'))
NUMMERN = (5, 12, 18, 23, 36, 47) + ((52, 61, 74) if TW else ())          # an den Arkaden Taiwans steht Tür neben Tür: dort reichen sechs Zahlen nicht für 25 m ohne Wiederholung


def je(china, taiwan, korea, hongkong):
    return {'china': china, 'taiwan': taiwan, 'korea': korea, 'hongkong': hongkong}[WAS]


# Kürzel, Wort, ehrliche zweite Zeile, Blick in den Laden, Grund, Schriftfarbe, Schrift, Tür
LAEDEN = {
    'china': [
        ('markt', '便民超市', '烟酒 饮料 日用百货', 'kiosk', '#b3281e', '#ffe9a0', 'sc', 'l'), ('nudel', '牛肉拉面', '拉面 炒饭 小菜', 'lokal', '#1f6a45', '#ffffff', 'sc', 'm'),
        ('obst', '新鲜水果', '水果 干果', 'obst', '#f1c232', '#a01f18', 'sc', 'r'), ('drogerie', '大众药房', '中药 西药', 'drogerie', '#f2f2ee', '#1f7a4a', 'sc', 'm'),
        ('friseur', '美发沙龙', '剪 烫 染', 'friseur', '#23262b', '#e9e4da', 'sc_m', 'l'), ('back', '面包蛋糕', '现烤面包 生日蛋糕', 'gebaeck', '#8a4a22', '#ffeccb', 'sc_s', 'r'),
        ('eisen', '五金建材', '水暖 电工 锁具', 'eisen', '#1f4f8f', '#ffffff', 'sc', 'm'), ('tee', '茶叶行', '绿茶 红茶 普洱', 'tee', '#23382c', '#e3c987', 'sc_s', 'l'),
        ('wasch', '洗衣店', '干洗 水洗 熨烫', 'waesche', '#2f7fb5', '#ffffff', 'sc', 'r'), ('brille', '眼镜店', '配镜 验光', 'brille', '#f2f2ee', '#1f3f7a', 'sc_m', 'm'),
        ('kleid', '服装店', '男装 女装', 'stoff', '#5a2238', '#f2d9c8', 'sc_m', 'l'), ('blumen', '鲜花店', '花束 绿植', 'blumen', '#e8dfe2', '#8a2a50', 'sc_s', 'r'),
        ('buch', '文具书店', '文具 图书', 'buch', '#d9e2e6', '#1f4a6a', 'sc_s', 'm'), ('kaffee', '咖啡馆', 'COFFEE', 'cafe', '#2b2521', '#e8dcc4', 'sc_m', 'l'),
        ('frueh', '早餐店', '包子 豆浆 油条', 'lokal', '#d9531e', '#fff4d8', 'sc', 'r'), ('imbiss', '重庆小吃', '米线 麻辣烫', 'lokal', '#8f1f1a', '#ffdf7a', 'sc', 'l'),
        ('wein', '名烟名酒', '白酒 红酒 礼品', 'schnaps', '#7a1713', '#f0cf7a', 'sc_s', 'm'), ('kraeuter', '中医馆', '针灸 推拿', 'apotheke', '#4a3322', '#ecd9a8', 'sc_s', 'r')],
    'taiwan': [
        ('markt', '便利商店', '飲料 零食 代收', 'kiosk', '#1f7a4a', '#ffffff', 'tc', 'l'), ('nudel', '牛肉麵', '紅燒 清燉 水餃', 'lokal', '#c0281c', '#ffe58a', 'tc', 'm'),
        ('obst', '水果行', '新鮮水果 禮盒', 'obst', '#f1c232', '#a01f18', 'tc', 'r'), ('drogerie', '健保藥局', '處方箋 保健', 'drogerie', '#f2f2ee', '#1f7a4a', 'tc', 'm'),
        ('friseur', '美髮設計', '洗 剪 燙 染', 'friseur', '#23262b', '#f0e8dc', 'tc_m', 'l'), ('back', '手工麵包', '吐司 蛋糕', 'gebaeck', '#8a4a22', '#ffeccb', 'tc_s', 'r'),
        ('eisen', '五金行', '水電 材料 打鑰匙', 'eisen', '#1f4f8f', '#ffe58a', 'tc', 'm'), ('tee', '老茶行', '高山茶 烏龍 包種', 'tee', '#23382c', '#e3c987', 'tc_s', 'l'),
        ('wasch', '自助洗衣', '24小時 烘衣', 'waesche', '#2f7fb5', '#ffffff', 'tc', 'r'), ('brille', '眼鏡行', '驗光 配鏡', 'brille', '#f2f2ee', '#1f3f7a', 'tc_m', 'm'),
        ('kleid', '服飾店', '男裝 女裝', 'stoff', '#5a2238', '#f2d9c8', 'tc_m', 'l'), ('blumen', '花坊', '花束 盆栽', 'blumen', '#e8dfe2', '#8a2a50', 'tc_s', 'r'),
        ('buch', '文具書局', '文具 參考書', 'buch', '#d9e2e6', '#1f4a6a', 'tc', 'm'), ('kaffee', '咖啡店', 'COFFEE', 'cafe', '#2b2521', '#e8dcc4', 'tc_m', 'l'),
        ('frueh', '早餐店', '蛋餅 豆漿 飯糰', 'lokal', '#e8a02c', '#7a1d18', 'tc', 'r'), ('reis', '滷肉飯', '小吃 便當', 'lokal', '#a82018', '#ffffff', 'tc_s', 'l'),
        ('kraeuter', '中藥行', '蔘茸 藥材', 'apotheke', '#4a1c14', '#ecc978', 'tc_s', 'm'), ('getr', '珍珠奶茶', '現泡茶飲', 'cafe', '#7a3f8a', '#fff0d0', 'tc', 'r'),
        ('trocken', '南北貨', '香菇 干貝 乾果', 'kiosk', '#b3281e', '#ffe9a0', 'tc_s', 'l')],
    'hongkong': [
        ('markt', '便利店', '汽水 零食 報紙', 'kiosk', '#1f7a4a', '#ffffff', 'tc', 'l'), ('nudel', '雲吞麵家', '粥品 粉麵', 'lokal', '#c0281c', '#ffe58a', 'tc_s', 'm'),
        ('obst', '生果檔', '新鮮生果 果籃', 'obst', '#2f7a3f', '#fff6c8', 'tc', 'r'), ('drogerie', '藥房', '西藥 中成藥', 'drogerie', '#f2f2ee', '#c0281c', 'tc', 'm'),
        ('friseur', '髮型屋', '洗 剪 吹 染', 'friseur', '#23262b', '#f0e8dc', 'tc_m', 'l'), ('back', '麵包餅店', '蛋撻 菠蘿包', 'gebaeck', '#f1c232', '#7a1d18', 'tc', 'r'),
        ('eisen', '五金舖', '水喉 電器 油漆', 'eisen', '#1f4f8f', '#ffe58a', 'tc', 'm'), ('tee', '茶莊', '普洱 鐵觀音', 'tee', '#23382c', '#e3c987', 'tc_s', 'l'),
        ('wasch', '洗衣店', '乾洗 磅洗', 'waesche', '#2f7fb5', '#ffffff', 'tc', 'r'), ('brille', '眼鏡店', '驗眼 配鏡', 'brille', '#f2f2ee', '#1f3f7a', 'tc_m', 'm'),
        ('kleid', '時裝店', '男裝 女裝', 'stoff', '#5a2238', '#f2d9c8', 'tc_m', 'l'), ('blumen', '花店', '花束 花籃', 'blumen', '#e8dfe2', '#8a2a50', 'tc_s', 'r'),
        ('buch', '圖書文具', '文具 影印', 'buch', '#d9e2e6', '#1f4a6a', 'tc', 'm'), ('cafe', '茶餐廳', '奶茶 常餐 快餐', 'lokal', '#d9481e', '#fff4d8', 'tc', 'l'),
        ('eis', '冰室', '凍飲 西餅 咖啡', 'cafe', '#2f6a5a', '#f6ead0', 'tc_s', 'r'), ('grill', '燒臘飯店', '叉燒 燒鵝 油雞', 'lokal', '#a82018', '#ffdf7a', 'tc_s', 'm'),
        ('kraeuter', '參茸藥行', '參茸 燕窩', 'apotheke', '#4a1c14', '#ecc978', 'tc_s', 'm'), ('trocken', '海味行', '鮑魚 花膠 冬菇', 'kiosk', '#b3281e', '#ffe9a0', 'tc_s', 'l'),
        ('kuehl', '涼茶舖', '廿四味 龜苓膏', 'teehaus', '#1c5a3a', '#ffe58a', 'tc_s', 'r')],
    'korea': [
        ('markt', '편의점', '음료 간식 생필품', 'kiosk', '#1f5f9f', '#ffffff', 'kr', 'l'), ('snack', '분식', '떡볶이 김밥 순대', 'lokal', '#d9481e', '#fff4d8', 'kr_b', 'm'),
        ('obst', '과일 채소', '신선한 과일', 'obst', '#2f7a3f', '#fff6c8', 'kr', 'r'), ('drogerie', '약국', '처방 조제', 'drogerie', '#f2f2ee', '#1f7a4a', 'kr', 'm'),
        ('friseur', '미용실', '커트 펌 염색', 'friseur', '#26242c', '#f0dfe4', 'kr_d', 'l'), ('back', '동네빵집', '매일 굽는 빵', 'gebaeck', '#e9dcc2', '#5a3018', 'kr_s', 'r'),
        ('eisen', '철물점', '열쇠 전기 수도', 'eisen', '#f0c93a', '#1c1c1c', 'kr_b', 'm'), ('wasch', '세탁소', '드라이 수선', 'waesche', '#2f7fb5', '#ffffff', 'kr', 'r'),
        ('brille', '안경', '시력검사', 'brille', '#f2f2ee', '#1f3f7a', 'kr', 'm'), ('kleid', '옷가게', '여성의류', 'stoff', '#e6dfe0', '#3a2a34', 'kr_d', 'l'),
        ('blumen', '꽃집', '꽃다발 화분', 'blumen', '#2c4034', '#f2e6e0', 'kr_d', 'r'), ('buch', '문구 서점', '책 문구 복사', 'buch', '#1f4a6a', '#ffffff', 'kr', 'm'),
        ('kaffee', '카페', 'COFFEE', 'cafe', '#2b2725', '#e8dcc4', 'kr_d', 'l'), ('huhn', '치킨 호프', '치킨 맥주', 'lokal', '#b3241c', '#ffe58a', 'kr_b', 'r'),
        ('suppe', '국밥', '순대국 설렁탕', 'lokal', '#5a2a1c', '#ffeccb', 'kr_s', 'l'), ('reis', '떡방앗간', '떡 참기름 고춧가루', 'gebaeck', '#f2ecdc', '#7a1d18', 'kr_b', 'm'),
        ('super', '동네슈퍼', '쌀 라면 과자', 'kiosk', '#c8362a', '#ffffff', 'kr_b', 'r'), ('kraeuter', '한의원', '침 뜸 한약', 'apotheke', '#4a3322', '#ecd9a8', 'kr_s', 'm')]}[WAS]
NK = je('sc_m', 'tc_m', 'kr_m', 'tc_m')
SW_, SH_ = 3.0, je(.70, .82, .62, .78)
KURZ = {      # Ausleger quer zur Straße: Kürzel des Ladens -> Aufschrift
    'china': {'nudel': '面', 'drogerie': '药', 'friseur': '美发', 'tee': '茶', 'markt': '烟酒', 'brille': '眼镜', 'kaffee': '咖啡', 'back': '面包'},
    'taiwan': {'nudel': '牛肉麵', 'drogerie': '藥局', 'friseur': '美髮', 'tee': '茶行', 'brille': '眼鏡', 'kraeuter': '中藥行', 'reis': '滷肉飯', 'buch': '書局', 'eisen': '五金行', 'getr': '奶茶', 'back': '麵包', 'trocken': '南北貨'},
    'hongkong': {'nudel': '粥麵', 'drogerie': '藥房', 'friseur': '髮型屋', 'tee': '茶莊', 'brille': '眼鏡', 'kraeuter': '參茸', 'grill': '燒臘', 'buch': '圖書', 'eisen': '五金', 'cafe': '茶餐廳', 'eis': '冰室', 'trocken': '海味', 'back': '餅店', 'kuehl': '涼茶'},
    'korea': {'snack': '분식', 'drogerie': '약', 'friseur': '미용실', 'back': '빵', 'eisen': '철물', 'wasch': '세탁', 'brille': '안경', 'kaffee': '카페', 'huhn': '치킨', 'suppe': '국밥', 'kraeuter': '한의원', 'markt': '편의점'}}[WAS]
OBEN = {      # Betriebe in den Obergeschossen, unabhängig vom Laden darunter
    'china': [('棋牌室', '#1f4f8f', '#ffffff'), ('宾馆', '#b3281e', '#ffe9a0'), ('培训中心', '#f2f2ee', '#1f4f8f')],
    'taiwan': [('補習班', '#f1c232', '#1f3f7a'), ('牙醫', '#f2f2ee', '#1f7a4a'), ('當鋪', '#c0281c', '#ffe58a'), ('旅社', '#1f4f8f', '#ffffff'), ('律師', '#23262b', '#e9e4da'), ('推拿', '#8a4a22', '#ffeccb')],
    'hongkong': [('補習社', '#f1c232', '#1f3f7a'), ('牙醫', '#f2f2ee', '#1f7a4a'), ('旅館', '#1f4f8f', '#ffffff'), ('裁縫', '#23262b', '#e9e4da'), ('跌打', '#c0281c', '#ffe58a'), ('琴行', '#5a2238', '#f2d9c8')],
    'korea': [('당구장', '#1f7a4a', '#ffffff'), ('노래방', '#5a2a7a', '#ffe58a'), ('학원', '#f0c93a', '#1c1c1c'), ('치과', '#f2f2ee', '#1f5f9f'), ('태권도', '#1f3f7a', '#ffffff'), ('PC방', '#23262b', '#7ad0ff')]}[WAS]
VB, VH = je((.62, 1.5), (.80, 2.1), (.66, .95), (.95, 2.3))
NEON = [('大酒樓', '#5a0f12', '#ffd84a'), ('海鮮酒家', '#0f2f4a', '#ff5a3c'), ('大押', '#0f3a26', '#ff4a34'), ('珠寶金行', '#5a0f12', '#ffcf4a'), ('麵包西餅', '#10283f', '#7ae0ff'), ('跌打醫館', '#16331f', '#8aff9a'), ('時裝百貨', '#2a1238', '#ff7ad0'), ('粥粉麵飯', '#4a1410', '#fff0b0')] if HK else []


def male(B):
    for k, w, nb, _, gr, fa, sch, _ in LAEDEN:
        lage = 'unten' if TW or HK or (KR and len(w) > 3) else 'rechts'
        B.schild('s_' + k, SW_, SH_, w, gr, fa, sch, gross={'rechts': .74, 'unten': .58}[lage], neben=nb, nschrift=NK, lage=lage)
    farbe = {l[0]: l for l in LAEDEN}
    for k, w in KURZ.items():
        _, _, nb, _, gr, fa, sch, _ = farbe[k]
        if KR:
            B.feld('v_' + k, VB, VH, gr)
            n = len(w)
            B.text(w, VB / 2, VH * .56, min(.40, VB * .86 / n), fa, sch) if n < 3 else [B.text(w[i * 2:i * 2 + 2], VB / 2, VH * (.70 - .36 * i), .27, fa, sch) for i in range(2)]
            B.text(nb, VB / 2, .10, .085, fa, NK, breite=VB * .86)
        else:
            B.schild('v_' + k, VB, VH, w, gr, fa, sch, gross=.8, rand=fa if len(w) < 3 else None)
    for i, (w, gr, fa) in enumerate(OBEN):
        if KR:
            B.schild('o_%d' % i, VB, VH * 1.5, w, gr, fa, 'kr', gross=.8)
        else:
            B.schild('o_%d' % i, VB, VH, w, gr, fa, 'tc' if TW or HK else 'sc', gross=.8)
    for i, (w, gr, fa) in enumerate(NEON):          # Neonröhren vor dunklem Blech: doppelte Umrandung, Zeichen mit hellem Kern
        B.feld('neon%d' % i, 2.6, 1.05, gr)
        for d, s_ in ((.05, .022), (.105, .014)):
            for q in ((d, d, 2.6 - 2 * d, s_), (d, 1.05 - d - s_, 2.6 - 2 * d, s_), (d, d, s_, 1.05 - 2 * d), (2.6 - d - s_, d, s_, 1.05 - 2 * d)):
                B.recht(*q, fa)
        B.text(w, 1.3, .525, min(.66, 2.2 / len(w)), fa, 'tc', .014)
        B.text(w, 1.3, .525, min(.66, 2.2 / len(w)), '#fffbe8', 'tc_m')
    if TW or HK:
        for j, t in enumerate(('春風入喜門', '福氣滿華堂')):
            B.feld('paar%d' % j, .15, 1.15, '#a8241b')
            B.text(t, .075, .575, .14, '#17110d', 'kai_t', .01, senkrecht=True, zeile=1.50)
        B.feld('fu', .34, .34, '#a8241b')
        B.text('春', .17, .17, .22, '#17110d', 'kai_t', .012)
    if CN:
        for j, t in enumerate(('出入平安', '万事如意')):
            B.feld('paar%d' % j, .15, 1.05, '#a8241b')
            B.text(t, .075, .525, .145, '#e2bb62', 'kai', .01, senkrecht=True, zeile=1.62)
        B.feld('fu', .34, .34, '#a8241b')
        B.text('福', .17, .17, .22, '#e2bb62', 'kai', .012)
    for i in range(3):          # Hauseingänge
        B.feld('eingang%d' % i, .80, .22, je('#1f4f8f', '#3a3a38', '#4a4640', '#6a5a2a'))
        B.text(je(('一单元', '二单元', '三单元'), ('松柏大樓', '永安大廈', '福德公寓'), ('햇살빌라', '은하빌라', '소나무빌라'), ('福榮大廈', '永興樓', '金輝大廈'))[i], .40, .11, .13, '#f0ece0', NK)
    for n in NUMMERN:
        B.feld('nr_%d' % n, .26, .17, je('#1f4a8a', '#1f5a42', '#1d4f8a', '#8a2018'))
        B.text(str(n) + je('号', '號', '', '號'), .13, .085, .095, '#f6f4ec', NK)


SCHRIFTEN = je(('sc', 'sc_m', 'sc_s', 'kai'), ('tc', 'tc_m', 'tc_s', 'kai_t'), ('kr', 'kr_m', 'kr_s', 'kr_d', 'kr_b'), ('tc', 'tc_m', 'tc_s', 'kai_t'))
NAME = je('ostasien', 'ostasien_taiwan', 'ostasien_korea', 'ostasien_hongkong')
K = oh.beginne(NAME, a[0], a[1], male, sorted({l[3] for l in LAEDEN}), SCHRIFTEN, seite=17. if HK else 16.)
druck = oh.druck

# ---------- Materialien ----------
K.eisen('eisen')
K.farbton('dunkel', (.045, .042, .038), rau=.9, schmutz=0, var=.3, dichte=.25)
K.farbton('daemmer', (.10, .095, .085), rau=.9, schmutz=.3, var=.2, dichte=.3)
K.farbton('metall', (.40, .40, .39), rau=.45, schmutz=.5, var=.1)
K.farbton('alu', (.44, .45, .45) if not TW else (.16, .13, .11), rau=.38, schmutz=.5, var=.06, dichte=.6)          # Taiwan: braun eloxierte Fenster
K.farbton('pvc', (.60, .60, .57), rau=.45, schmutz=.55, var=.05, dichte=.6)
K.farbton('edelstahl', (.50, .51, .51), rau=.3, schmutz=.5, var=.06, dichte=.5)
K.farbton('klima', (.60, .59, .55), rau=.5, schmutz=.65, var=.06)
K.farbton('luefter', (.07, .075, .08), rau=.5, schmutz=.2, var=.1)
K.farbton('messing', (.42, .27, .07), rau=.32, schmutz=.35, var=.15)
K.farbton('ton', (.17, .085, .05), rau=.6, schmutz=.5, var=.2)
K.farbton('topfblau', (.05, .09, .17), rau=.2, schmutz=.4, var=.2)
K.farbton('kabel', (.02, .02, .022), rau=.7, schmutz=.2, var=.1, dichte=.3)
blattwerk('blatt', (.045, .105, .028))
blattwerk('blatt_h', (.085, .15, .04))
K.farbton('blatt_d', (.012, .025, .010), rau=.8, schmutz=0, var=.2, dichte=.3)
K.glas('glas', vorhang=.45)
K.glas('glas_b', vorhang=.30, farbe=(.030, .062, .066) if CN else (.028, .050, .040))
K.foto('beton', 'Plaster001', 2.4, hell=.36, farbe=(1.02, 1., .95), schmutz=.7, var=.10, streifen=.55, moos=.06, dichte=.45)
K.foto('huettenwand', 'Plaster001', 2.4, tint='wand', hell=.72, schmutz=.6, var=.1, streifen=.5, dichte=.22)
K.foto('laib', 'Plaster001', 2.0, tint='wand', hell=.78, schmutz=.6, var=.08, streifen=.4, dichte=.45)
K.foto('granit', 'Granite002B', .45, schmutz=.6, var=.10, streifen=.25, relief=.6, kante=.01, farbe=(.92, .90, .86), dichte=.5)
if KR:
    ziegelstein('wandstein', (.62, .62, .62), .20, .067, .010, (.53, .52, .49), .13, tint='wand', dichte=.9)
elif TW:
    ziegelstein('wandstein', (.62, .62, .62), .235, .080, .010, (.53, .53, .51), .10, tint='wand', dichte=1., versatz=0., glatt=.45)
else:
    ziegelstein('wandstein', (.64, .64, .64), .20, .10, .010, (.54, .54, .52), .05, tint='wand', dichte=.9, versatz=0., glatt=.35)
K.lack('stahltuer', 'PaintedMetal012', 1.2, tint='akzent', hell=.62)
K.foto('blende', 'Plaster001', 3.0, tint='akzent', hell=.72, relief=.1, schmutz=.55, var=.06, streifen=.35, dichte=.35)
K.foto('well_g', 'box_profile_metal_sheet', 1.4, hell=.40, farbe=(.62, 1.05, .82), schmutz=.7, dichte=.28)
K.foto('well_r', 'box_profile_metal_sheet', 1.4, hell=.34, farbe=(1.5, .62, .48), schmutz=.7, dichte=.28)
K.foto('rollo', 'painted_metal_shutter', 1.6, hell=.50, schmutz=.7, dichte=.6)
stoffe = {'weiss': (.62, .61, .58), 'blau': (.06, .12, .27), 'rot': (.36, .05, .05), 'grau': (.20, .21, .22), 'gelb': (.52, .36, .10), 'rosa': (.52, .24, .26), 'hblau': (.25, .38, .50), 'schwarz': (.03, .03, .035)}
for n_, f_ in stoffe.items():
    stoffbahn('st_' + n_, f_, dichte=.45)
PF = 'granit' if KR else 'wandstein'


# ---------- Läden ----------
def laden(key, wort, stube, tuer, nr, grund=None, gewicht=1):
    """Ladenfeld; grund: statt der Stube, dann ohne Aufschrift mit blanker Blende (Büro, Praxis, leerer Laden)"""
    b = K.teil('eg_' + key, 'eg', art='laden', loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, gewicht=gewicht, boden=1, wort=wort, bank=0)
    xi, ys = X - PB, (2.52 if TW else 2.74)
    for s in (-1, 1):
        x0, x1 = (xi, X) if s > 0 else (-X, -xi)
        vorn(b, x0, 0, x1, ys, 0, PF, 'pf%d' % s)
        seite(b, xi * s, 0, 2.62, -.16, 0, PF, -s, 'pfi%d' % s)
    qk(b, -xi, 0, -.16, xi, .10, .0, 'granit', 'hlru', 'schwelle')
    zg, yk = -.12, 2.62 if not TW else 2.44
    vorn(b, -xi, .10, xi, yk, zg, grund or stubenglas(stube, 0., .10, mass=1.165), 'stube_%s_%s%d' % (stube, tuer, nr % 3 > 0))
    tb = 1.0 if tuer != 'm' else 1.5
    t0 = {'l': -xi + .05, 'm': -tb / 2, 'r': xi - .05 - tb}[tuer]          # Türpfosten = Randpfosten, sonst liegen zwei fast aufeinander
    t1, m = t0 + tb, 'alu' if nr % 3 else 'edelstahl'
    fl = lambda x0, y0, x1, y1, z1=.03, ohne='hou': qk(b, x0, y0, zg, x1, y1, zg + z1, m, ohne, 'pfosten')
    xs = sorted({round(x, 4) for x in (-xi, t0 - .05, t1, xi - .05)})
    for x in xs:
        fl(x, .10, x + .05, yk, .05)
    for f0, f1 in ((-xi + .05, t0 - .05), (t1 + .05, xi - .05)):
        if f1 - f0 > .1:
            fl(f0, .10, f1, .20, .04, 'hulr')
            n = max(1, round((f1 - f0) / 1.1))
            for i in range(1, n):
                fl(f0 + (f1 - f0) * i / n - .02, .20, f0 + (f1 - f0) * i / n + .02, yk, .035)
    fl(t0, 2.12, t1, 2.18, .045, 'hlr')
    for i in range(1 if tb < 1.2 else 2):          # Türflügel mit Rahmen und senkrechtem Griff
        n = 1 if tb < 1.2 else 2
        u, v = t0 + i * tb / n + .005, t0 + (i + 1) * tb / n - .005
        rahmen(b, u, .10, v, 2.12, zg, zg + .03, .05, m, key='tfl')
        xg = v - .11 if (i == 0 and n == 2) or tuer == 'l' else u + .11
        b.stab((xg, .85, zg + .07), (xg, 1.45, zg + .07), .025, 'edelstahl')
    if TW:          # Rollladenkasten, darüber kleines Ladenschild in der Laube; das große hängt außen über dem Laden (ueber)
        qk(b, -xi, yk, -.16, xi, ys, .02, 'rollo', 'hlr', 'kasten')
        if grund:
            b.quader(-1.02, ys + .02, .0, 1.02, ys + .56, .06, 'blende', ohne='h')
        else:
            schildkasten(b, 's_' + key, -1.02, ys + .02, 1.02, ys + .56, .0, .10, dichte=.7)
        vorn(b, -X, ys, X, HE, .0, 'laib', 'sturz')
    else:
        qk(b, -xi, yk, -.16, xi, ys, .03, 'rollo', 'hlr', 'kasten')
        vorn(b, -X, ys, X, HE, .0, 'beton' if CN else PF, 'sturz')
        h0 = ys + .02
        if grund:
            b.quader(-SW_ / 2, h0, .0, SW_ / 2, h0 + SH_, .08, 'blende', ohne='h')
        else:
            schildkasten(b, 's_' + key, -SW_ / 2, h0, SW_ / 2, h0 + SH_, .0, .15 if CN else .11)
    return b


for nr, (key, wort, _, stube, _, _, _, tuer) in enumerate(LAEDEN):
    laden(key, wort, stube, tuer, nr)
ALLE = ['eg_' + l[0] for l in LAEDEN]
# Fronten ohne Aufschrift: jeder Name hängt auf 60 m nur einmal, der Rest der Ladenzeile sind Büros mit Jalousien, Einfahrten und geschlossene Läden
_f = (-(X - PB), .10, X - PB, 2.62 if not TW else 2.44)
gitterstoff('jalousie', _f, [(_f[0], y, _f[2], y) for y in np.arange(.78, _f[3], .062)], .044, flaechen=[(x, .76, x + .012, _f[3]) for x in np.arange(-1.2, 1.3, .60)], grund='glas', farbe=(.50, .50, .47), tint=None, dichte=.55, relief=.006)
laden('buero', 0, 'leer', 'r', 1, 'jalousie', .5)
b = K.teil('eg_garage', 'eg', art='laden', loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, gewicht=.4, boden=1, wort=0, bank=0)          # Lager oder Einfahrt, Rolltor halb oben
for s in (-1, 1):
    x0, x1 = (X - PB, X) if s > 0 else (-X, -X + PB)
    vorn(b, x0, 0, x1, 2.74, 0, PF, 'pf%d' % s)
    seite(b, (X - PB) * s, 0, 2.62, -.42, 0, PF, -s, 'pfg%d' % s)
liegt(b, -X + PB, X - PB, .02, -.42, .0, 'beton', 1, 'gboden')
vorn(b, -X + PB, .02, X - PB, 1.95, -.42, stubenglas('eisen', 0., .02, glas=0., hell=.62, mass=1.165), 'garage')
vorn(b, -X + PB, 1.86, X - PB, 2.60, -.10, 'rollo', 'garagentor')
qk(b, -X + PB, 1.82, -.13, X - PB, 1.87, -.07, 'edelstahl', 'hlr', 'torkante')
qk(b, -X + PB, 2.60, -.16, X - PB, 2.74, .03, 'rollo', 'hlr', 'kasten')
vorn(b, -X, 2.74, X, HE, .0, 'laib' if TW else 'beton' if CN else PF, 'sturz')
b = K.teil('eg_rollladen', 'eg', art='laden', loch=[(-X, 0), (X, 0), (X, HE), (-X, HE)], voll=1, breite=BW, gewicht=.7, boden=1, wort=0, bank=0)          # geschlossener Laden
for s in (-1, 1):
    x0, x1 = (X - PB, X) if s > 0 else (-X, -X + PB)
    vorn(b, x0, 0, x1, 2.74, 0, PF, 'pf%d' % s)
    seite(b, (X - PB) * s, 0, 2.62, -.16, 0, PF, -s, 'pfi%d' % s)
vorn(b, -X + PB, 0, X - PB, 2.60, -.10, 'rollo', 'rollladen')
qk(b, -X + PB, 2.60, -.16, X - PB, 2.74, .03, 'rollo', 'hlr', 'kasten')
vorn(b, -X, 2.74, X, HE, .0, 'laib' if TW else 'beton' if CN else PF, 'sturz')


# ---------- Haustüren ----------
def loch(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, h)


for i in range(3):
    W, H = ((1.35, 2.25), (1.45, 2.25), (1.40, 2.25))[i] if not (TW or HK) else ((1.70, 2.25), (1.05, 2.20), (1.60, 2.25))[i]
    LO = loch(W, H)
    b = K.teil('eg_haustuer' + ('', '_b', '_c')[i], 'eg', art='tuer', loch=LO, sitz=.15, gewicht=2, boden=1, breit=1, bank=0)
    b.quader(-W / 2 - .25, -.15, -.30, W / 2 + .25, 0, .36, 'granit' if KR else 'beton', ohne='hu')
    b.laibung(LO, .24, PF if KR else 'laib', unten=False)
    vorn(b, -W / 2, 0, W / 2, H, -.24, 'daemmer')
    if KR:          # Villa: Granitgewände, Glastür in dunklem Rahmen, Betondach, Name des Hauses
        for s in (-1, 1):
            b.quader(s * (W / 2 + .13) - .13, 0, 0, s * (W / 2 + .13) + .13, H + .30, .06, 'granit', ohne='hu')
        b.quader(-W / 2, H, 0, W / 2, H + .30, .06, 'granit', ohne='hlr')
        vorn(b, -W / 2, 0, W / 2, H, -.18, 'glas_b', 'htglas')
        for x in (-W / 2, -.03, W / 2 - .06):
            b.quader(x, 0, -.18, x + .06, H, -.13, 'eisen' if i else 'edelstahl', ohne='hou')
        b.quader(-W / 2 + .06, 0, -.18, W / 2 - .06, .12, -.14, 'eisen' if i else 'edelstahl', ohne='hulr')
        b.stab((.09, .85, -.11), (.09, 1.35, -.11), .025, 'edelstahl')
        vorn(b, -.40, H + .04, .40, H + .26, .064, druck('eingang%d' % i, 'x', -.40, .40, H + .04, H + .26, rau=.4, dichte=1.), 'name')
        b.quader(-W / 2 - .40, H + .42, 0, W / 2 + .40, H + .56, .85, 'beton', ohne='h')
    else:
        z = -.14
        vorn(b, -W / 2, 0, W / 2, H, z, 'stahltuer', 'stahl%d' % i)
        nf = 2 if W > 1.2 else 1
        for q in range(nf):
            u, v = -W / 2 + q * W / nf, -W / 2 + (q + 1) * W / nf
            rahmen(b, u + .01, .01, v - .01, H - .01, z, z + .035, .06, 'stahltuer', key='stahlr')
            if CN or i:          # oben Gitter vor dunklem Glas, unten geprägtes Blech
                vorn(b, u + .12, 1.05, v - .12, H - .14, z + .004, 'glas_b', 'tglas')
                b.gitter(u + .10, 1.03, v - .10, H - .12, z + .02, max(3, round((v - u) / .11)), 2, 'stahltuer', d=.018)
                rahmen(b, u + .14, .16, v - .14, .92, z, z + .018, .03, 'stahltuer', key='praeg')
            else:
                for y0, y1 in ((.16, .80), (.92, 1.30), (1.42, 2.06)):
                    rahmen(b, u + .14, y0, v - .14, y1, z, z + .018, .03, 'stahltuer', key='praeg')
            if i < 2:
                cx = (u + v) / 2
                Q(b, [(cx + .17 * math.cos(R(t)), (1.55 if TW and not i else .55) + .17 * math.sin(R(t)), z + .045) for t in (-90, 0, 90, 180)], druck('fu', 'x', cx - .17, cx + .17, *((1.38, 1.72) if TW and not i else (.38, .72)), rau=.85, dichte=1.1), 'fu%d' % q)
        b.quader(.06 if nf > 1 else W / 2 - .16, .98, z + .02, .14 if nf > 1 else W / 2 - .08, 1.14, z + .06, 'edelstahl', ohne='h')
        if i != 1:
            for s in (-1, 1):
                cx, h = s * (W / 2 + .12), 1.05 if CN else 1.15
                vorn(b, cx - .075, .70, cx + .075, .70 + h, .008, druck('paar%d' % (0 if s > 0 else 1), 'x', cx - .075, cx + .075, .70, .70 + h, rau=.85, schmutz=.35, dichte=1.1), 'papier%d' % s)
        vorn(b, -.40, H + .07, .40, H + .29, .012, druck('eingang%d' % i, 'x', -.40, .40, H + .07, H + .29, rau=.4, dichte=1.), 'name')
        b.quader(-.41, H + .06, 0, .41, H + .30, .011, 'metall', ohne='hv')
        b.quader(W / 2 + .26, 1.10, 0, W / 2 + .42, 1.42, .035, 'edelstahl', ohne='h')          # Klingeltafel
        b.quader(-W / 2 - .35, H + .42, 0, W / 2 + .35, H + .54, .95, 'beton', ohne='h')


# ---------- Fenster ----------
def fenster(name, rolle, W, H, sitz, gewicht, rahmen_='alu', glas='glas', nx=2, **meta):
    LO = loch(W, H)
    b = K.teil(name, rolle, loch=LO, sitz=sitz, gewicht=gewicht, **meta)
    b.laibung(LO, .12, PF if KR else 'laib', unten=False)
    b.quader(-W / 2 - .06, -.07, -.12, W / 2 + .06, 0, .07, 'granit' if KR else 'beton', ohne='h')
    b.fenster(LO, .08, rahmen_, glas, nx=nx, ny=1, rb=.05)
    if KR:          # stehende Ziegel als Sturz
        vorn(b, -W / 2 - .05, H, W / 2 + .05, H + .20, .012, 'sturz_z', 'sturz_z')
        for (x, s) in ((-W / 2 - .05, -1), (W / 2 + .05, 1)):
            seite(b, x, H, H + .20, 0, .012, 'sturz_z', s)
    return b


def blech(b, x0, x1, y, t, mat='pvc_dach'):
    blechdach(b, x0, x1, y, t, mat, fall=.18, stuetz=False)


def waesche(b, x0, x1, y, z, saat, rahmen_=True):
    """Wäsche auf der Stange: Hemden, Hosen, Handtücher in wechselnder Folge"""
    rnd = random.Random(saat)
    b.stab((x0, y, z), (x1, y, z), .022, 'edelstahl')
    x = x0 + .10
    while x < x1 - .38:
        art, c = rnd.choice(('hemd', 'hemd', 'hose', 'tuch', 'hemd', 'tuch')), 'st_' + rnd.choice(tuple(stoffe))
        w = {'hemd': .46, 'hose': .30, 'tuch': rnd.choice((.34, .52))}[art]
        if x + w > x1 - .05:
            break
        d = rnd.uniform(-.012, .012)
        y0 = y - .03
        if art == 'hemd':
            h = rnd.uniform(.56, .70)
            p = [(x + .11, y0 - h), (x + w - .11, y0 - h), (x + w - .10, y0 - .24), (x + w - .02, y0 - .30), (x + w, y0 - .20), (x + w - .13, y0 - .01), (x + w / 2 + .05, y0), (x + w / 2, y0 - .05), (x + w / 2 - .05, y0), (x + .13, y0 - .01), (x, y0 - .20), (x + .02, y0 - .30), (x + .10, y0 - .24)]
        elif art == 'hose':
            h = rnd.uniform(.80, .95)
            p = [(x + .02, y0 - h), (x + .13, y0 - h), (x + .15, y0 - .28), (x + .17, y0 - h), (x + .28, y0 - h), (x + .27, y0), (x + .03, y0)]
        else:
            h = rnd.uniform(.50, .85)
            p = [(x, y0 - h), (x + w, y0 - h), (x + w, y0 + .02), (x, y0 + .02)]
        beid(b, [(u, v, z + d) for u, v in p], c)
        if art != 'tuch':
            b.stab((x + w / 2, y0 - .01, z), (x + w / 2, y + .02, z), .008, 'eisen')
        x += w + rnd.uniform(.05, .22)


if KR:
    ziegelstein('sturz_z', (.62, .62, .62), .067, .21, .009, (.50, .49, .46), .10, tint='wand', dichte=.8, versatz=0.)
if TW or HK:
    K.farbton('pvc_dach', (.10, .24, .20), rau=.4, schmutz=.7, var=.12, dichte=.5)
elif CN:
    K.farbton('pvc_dach', (.13, .22, .30), rau=.4, schmutz=.7, var=.12, dichte=.5)

b = fenster('eg_fenster', 'eg', 1.50, 1.35, 1.05, 2, 'pvc' if KR else 'alu', art='fenster')
b.gitter(-.75, 0, .75, 1.35, .02 if not KR else -.02, 11, 2, 'edelstahl' if not TW else 'pvc', d=.014)
b = fenster('eg_fenster_k', 'eg', .80, .80, 1.55, 1.2, 'pvc' if KR else 'alu', nx=1, art='fenster')
b.gitter(-.40, 0, .40, .80, .02 if not KR else -.02, 6, 1, 'edelstahl', d=.014)

if HK:
    def schmal(name, w, h, y, xk, gewicht, glas='glas', gitter=False, waesche_=0):
        """Winziges Fenster, daneben das Klimagerät auf seinem Betonbrett: beides zusammen füllt das schmale Feld"""
        x = -.62 if xk > 0 else .62
        LO = bogen('gerade', x - w / 2, x + w / 2, 0, h)
        b = K.teil(name, 'og', art='fenster', loch=LO, sitz=y, gewicht=gewicht, breit=1)
        b.laibung(LO, .12, 'laib', unten=False)
        b.quader(x - w / 2 - .06, -.07, -.12, x + w / 2 + .06, 0, .09, 'beton', ohne='h')
        b.quader(x - w / 2 - .10, h + .06, 0, x + w / 2 + .10, h + .14, .38, 'beton', ohne='h')          # Regenbrett aus Beton
        b.fenster(LO, .08, 'alu', glas, nx=2 if w > .8 else 1, ny=1, rb=.045)
        if gitter:
            kaefig(b, x - w / 2 - .08, x + w / 2 + .08, -.05, h + .05, .30, 'edelstahl', nx=7, d=.012, seiten=1)
        if waesche_:          # Stangen auf Auslegern unter dem Fenster
            for s in (-1, 1):
                b.stab((x + s * (w / 2 + .05), -.10, 0), (x + s * (w / 2 + .05), -.10, .62), .025, 'edelstahl')
            waesche(b, x - w / 2 - .02, x + w / 2 + .02, -.10, .56, waesche_)
        if xk:
            b.quader(xk - .48, h * .30 - .10, 0, xk + .48, h * .30 - .02, .42, 'beton', ohne='h')
            klima(b, xk, h * .30 - .02, 0, .74, .50, .27, gestell=False)
            b.stab((xk - .30, h * .30 + .40, .03), (xk - .30, h * .30 + .95, .03), .035, 'pvc')
        return b
    schmal('og_fenster', 1.10, 1.15, 1.0, .72, 2.4)
    schmal('og_fenster_b', 1.05, 1.15, 1.0, -.72, 2.0, 'glas_b')
    schmal('og_klein', .62, .75, 1.35, .60, 1.2, 'glas_b')
    schmal('og_kaefig', 1.10, 1.15, 1.0, .74, 1.6, gitter=True)
    schmal('og_waesche', 1.15, 1.10, 1.05, .76, .8, waesche_=5)
    schmal('og_waesche_b', 1.15, 1.10, 1.05, -.76, .7, waesche_=12)
elif KR:
    fenster('og_fenster', 'og', 1.80, 1.35, .90, 3, 'pvc', nx=2)
    fenster('og_fenster_b', 'og', 1.50, 1.20, 1.0, 2, 'alu', nx=2)
    fenster('og_klein', 'og', .75, .60, 1.55, 1, 'pvc', nx=1)
    b = fenster('og_gelaender', 'og', 1.70, 1.75, .45, 1.2, 'pvc', nx=2)          # tiefes Fenster mit niedrigem Geländer
    for y in (.08, .62):
        b.stab((-.85, y, .07), (.85, y, .07), .03, 'edelstahl')
    for i in range(13):
        b.stab((-.80 + i * 1.6 / 12, .08, .07), (-.80 + i * 1.6 / 12, .62, .07), .014, 'edelstahl')
else:
    fenster('og_fenster', 'og', 1.60, 1.45, .90, 2.2, 'alu', 'glas')
    fenster('og_fenster_b', 'og', 1.30, 1.40, .90, 1.6, 'alu', 'glas_b')
    b = fenster('og_kueche', 'og', .85, 1.05, 1.15, 1.2, 'alu', 'glas_b', nx=1)
    if CN:
        b.dreh([(.10, -.02), (.10, .02), (.075, .02), (.075, .0)], .22, .10, 12, 'metall', y0=.92)
    b = fenster('og_kaefig', 'og', 1.50, 1.40, .90, 2.0 if CN else 1.6, 'alu', 'glas')
    if CN:          # Diebstahlgitter als Kasten vor dem Fenster, unten Bretter mit Töpfen
        kaefig(b, -.85, .85, -.10, 1.50, .48, 'edelstahl', nx=11, d=.012, mitte=(.36,), seiten=3, dach='pvc_dach')
        b.quader(-.84, -.10, .03, .84, -.075, .46, 'beton', ohne='h')
        for i, x in enumerate((-.52, .46)):
            b.dreh([(.07, 0), (.10, .15), (.085, .15), (0, .14)], x, .26, 7, 'ton', y0=-.07)
            for q in range(6):
                langblatt(b, x, .07, .26, q * 1.05 + i, .34, .05, .6, 'blatt' if i % 2 else 'blatt_h', 'kl')
    else:          # geschmiedetes Fenstergitter mit Rauten und Kreisen, darüber ein Regendach
        t = .36
        for x in (-.82, .82):
            for y in (-.06, 1.46):
                duennstab(b, (x, y, 0), (x, y, t), .022, 'pvc')
        for y in (-.06, .46, .98, 1.46):
            duennstab(b, (-.82, y, t + .002), (.82, y, t + .002), .02, 'pvc')
        for i in range(7):
            x = -.82 + i * 1.64 / 6
            duennstab(b, (x, -.06, t), (x, 1.46, t), .014, 'pvc')
        for i in range(6):
            cx = -.82 + (i + .5) * 1.64 / 6
            for (xa, ya), (xb, yb) in zip(((cx, .50), (cx + .11, .72), (cx, .94), (cx - .11, .72)), ((cx + .11, .72), (cx, .94), (cx - .11, .72), (cx, .50))):
                duennstab(b, (xa, ya, t), (xb, yb, t), .012, 'pvc')
        for z in (.12, .24):
            for x in (-.82, .82):
                seitstab(b, x, -.06, 1.46, z, .014, 'pvc')
        blech(b, -.95, .95, 1.50, .55)
        b.quader(-.80, -.08, .03, .80, -.05, .34, 'beton', ohne='h')
        for i, x in enumerate((-.5, .45)):
            b.dreh([(.06, 0), (.09, .13), (.075, .13), (0, .12)], x, .19, 7, 'ton', y0=-.05)
            strauch(b, x, .20, .19, .13, 14, 'blatt_h' if i % 2 else 'blatt', 5 + i)

    # Balkone: verglast und offen mit Wäsche
    BB, BT = 1.36, .95 if CN else .80
    def balkon(name, gewicht, art_, saat=0):
        LO = loch(2.0, 2.15)
        b = K.teil(name, 'og', art='balkontuer', loch=LO, sitz=.12, gewicht=gewicht, balkon=1, bank=0)
        b.laibung(LO, .12, 'laib', unten=False)
        if art_ != 'glas':
            b.fenster(LO, .08, 'alu', 'glas', nx=3, ny=1, rb=.05)
        else:
            vorn(b, -1.0, 0, 1.0, 2.15, -.10, 'daemmer')
        b.quader(-BB, -.24, 0, BB, -.04, BT, 'laib', ohne='h')
        if art_ == 'gelaender':
            for x0, z0_, x1, z1_ in ((-BB + .03, BT - .03, BB - .03, BT - .03), (-BB + .03, 0, -BB + .03, BT - .03), (BB - .03, 0, BB - .03, BT - .03)):
                for y in (.05, .98):
                    b.stab((x0, y, z0_), (x1, y, z1_), .035, 'edelstahl')
            for i in range(19):
                b.stab((-BB + .10 + i * (2 * BB - .2) / 18, .05, BT - .03), (-BB + .10 + i * (2 * BB - .2) / 18, .98, BT - .03), .014, 'edelstahl')
        else:          # gemauerte Brüstung mit den Fliesen der Wand
            b.quader(-BB, -.04, BT - .10, BB, .92, BT, 'wandstein', ohne='u')
            for s in (-1, 1):
                b.quader(s * (BB - .05) - .05, -.04, 0, s * (BB - .05) + .05, .92, BT - .10, 'wandstein', ohne='huv')
        if art_ == 'glas':
            y0, y1 = .92, 2.46
            vorn(b, -BB + .04, y0, BB - .04, y1, BT - .06, 'glas_b' if saat else 'glas', 'bglas')
            for s in (-1, 1):
                seite(b, s * (BB - .04), y0, y1, 0, BT - .06, 'glas_b' if saat else 'glas', s, 'bglass')
                for z in (0., BT * .5):
                    b.quader(s * (BB - .035) - .02, y0, z, s * (BB - .035) + .02, y1, z + .04, 'alu', ohne='ou')
            n = 4 if saat else 5
            for i in range(n + 1):
                x = -BB + .02 + i * (2 * BB - .09) / n
                b.quader(x, y0, BT - .06, x + .05, y1, BT - .02, 'alu', ohne='hou')
            for y in (y0, 1.95, y1 - .05):
                b.quader(-BB + .02, y, BT - .06, BB - .02, y + .05, BT - .025, 'alu', ohne='hlr')
            b.quader(-BB - .05, y1, 0, BB + .05, y1 + .10, BT + .05, 'laib', ohne='h')
        elif saat:
            waesche(b, -BB + .12, BB - .12, 2.18, BT * .62, saat)
            for x in (-BB + .3, BB - .3):
                b.stab((x, 2.18, BT * .62), (x, 2.70, BT * .62), .016, 'edelstahl')
        return b
    balkon('og_balkon_glas', 3 if CN else 1.2, 'glas')
    balkon('og_balkon_glas_b', 2.4 if CN else 1.2, 'glas', 1)
    balkon('og_balkon', 2, 'gemauert')
    balkon('og_balkon_g', 1.6, 'gelaender')
    for i, s in enumerate((3, 8, 21)):
        balkon('og_balkon_w%d' % i, .55, 'gemauert' if i % 2 else 'gelaender', s)

# ---------- Laubengang (Taiwan): Pfeiler, Unterzug ohne Gewerbe darauf, die Schilder kommen je Laden einzeln darüber ----------
if TW:
    for i in range(2):
        b = K.teil('arkade' + ('', '_b')[i], 'arkade', breite=BW, loch=[(-X + .28, 0), (X - .28, 0), (X - .28, 3.0), (-X + .28, 3.0)], gewicht=(3, 1.5)[i], boden=1, voll=1)
        for s in (-1, 1):
            x0, x1 = (X - .28, X) if s > 0 else (-X, -X + .28)
            for y0, y1, m, v in ((0, .45, 'granit', .02), (.45, 3.0, 'wandstein', 0.)):
                vorn(b, x0, y0, x1, y1, v, m, 'arkp%d%d' % (i, s))
                seite(b, x0 if s > 0 else x1, y0, y1, -.55, v, m, -s, 'arki%d%d' % (i, s))
                Q(b, [(x1, y0, -.55), (x0, y0, -.55), (x0, y1, -.55), (x1, y1, -.55)], m, 'arkh%d%d' % (i, s))
                if v:
                    liegt(b, x0, x1, y1, 0, v, m, 1)
        b.quader(-X, 3.0, -.40, X, HE, 0, 'wandstein' if i else 'laib', ohne='lro')

# ---------- Gesimse, Sockel ----------
b = K.teil('sims', 'sims', breite=2.0)
if KR:
    b.profil([(0, -.62), (.03, -.62), (.03, -.44), (0, -.44)], 0, 2.0, 'granit')
    b.profil([(0, -.14), (.07, -.14), (.07, .02), (0, .02)], 0, 2.0, 'beton')
else:
    b.profil([(0, -.16), (.12, -.16), (.12, .02), (0, .02)] if CN else [(0, -.10), (.05, -.10), (.05, .02), (0, .02)], 0, 2.0, 'beton')
b = K.teil('band', 'band', breite=2.0)
b.profil([(0, -.10), (.045, -.10), (.045, .10), (0, .10)], 0, 2.0, 'granit' if KR else 'beton')
b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
b.profil([(.035, 0), (.035, .50), (0, .52)] if not KR else [(.05, 0), (.05, .95), (0, .97)], 0, 2.0, 'granit')

# ---------- Schilder ----------
if TW:          # großes Schild außen über dem eigenen Laden, auch vor der Laube
    for i, (k, w, *_) in enumerate(LAEDEN):          # je Laden ein wenig tiefer: in engen Feldern stoßen zwei Schilder aneinander
        b = K.teil('anbau_schild_' + k, 'anbau', platz='mitte', geschosse='og', ueber=['eg_' + k], hoehe=-.52, anteil=.96, vorn=1, wort=0)
        schildkasten(b, 's_' + k, -SW_ / 2, 0, SW_ / 2, SH_, .0, .17 + .007 * (i % 5))
for i, (k, w) in enumerate(KURZ.items()):
    b = K.teil('anbau_ausleger_' + k, 'anbau', platz='grenze', geschosse='og', ueber=['eg_' + k], hoehe=je(.20, .45, .10, .30) + .12 * (i % 3), anteil=.9 if not CN else .55, einmal=1, wort=0)
    nasenschild(b, 'v_' + k, .18, .18 + VB, 0, VH, .15)
for i, (w, _, _) in enumerate(OBEN):
    b = K.teil('anbau_ausleger_oben_%d' % i, 'anbau', platz='grenze', geschosse='og', hoehe=.45 + .15 * (i % 3), anteil=je(.03, .07, .08, .05), einmal=1, beiLaden=1, vorn=1, wort=w)
    nasenschild(b, 'o_%d' % i, .18, .18 + VB, 0, VH * (1.5 if KR else 1), .15)
for i, (w, _, _) in enumerate(NEON):          # Neonkasten quer über der Straße, an Stahlseilen abgespannt
    b = K.teil('anbau_ausleger_neon_%d' % i, 'anbau', platz='grenze', geschosse='og', hoehe=.95 + .25 * (i % 3), anteil=.10, einmal=1, beiLaden=1, vorn=1, wort=w)
    nasenschild(b, 'neon%d' % i, .40, 3.0, 0, 1.05, .20, arm=False)
    for y in (.16, .92):
        b.stab((0, y, 0), (0, y, .42), .05, 'eisen')
    for z in (1.6, 2.8):
        b.stab((0, 1.05 + z * .32, 0), (0, 1.05, z), .014, 'eisen')
for n in NUMMERN:
    b = K.teil('anbau_schild_nr_%d' % n, 'anbau', platz='mitte', an=['eg_haustuer', 'eg_haustuer_b', 'eg_haustuer_c'], hoehe=1.95, anteil=.6, einmal=1, vorn=1, beiLaden=0, wort=0)
    x = -1.28 if CN or KR else -1.36
    vorn(b, x - .13, 0, x + .13, .17, .012, druck('nr_%d' % n, 'x', x - .13, x + .13, 0, .17, rau=.3, schmutz=.35, dichte=1.6))
    b.quader(x - .13, 0, 0, x + .13, .17, .0118, 'metall', ohne='hv')
k = K._neu('friseur', None, 1.2)          # Drehsäule der Friseure
s_ = k.math('FRACT', k.plus(k.math('DIVIDE', k.math('ARCTAN2', k.x, k.math('SUBTRACT', k.z, .24)), 2 * math.pi), k.math('DIVIDE', k.y, .34)))
c_ = k.mix(k.math('LESS_THAN', s_, .30), k.mix(k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', s_, .62)), .10), (.62, .62, .60), (.03, .08, .30)), (.50, .03, .03))
k.fertig(c_, .25, None)
b = K.teil('anbau_friseur', 'anbau', platz='grenze', bei=['eg_friseur'], hoehe=1.55, anteil=1, einmal=1, wort=0)
b.dreh([(.085, 0), (.085, .72)], 0, .24, 14, 'friseur')
for y0 in (-.08, .72):
    b.dreh([(0, 0), (.10, 0), (.10, .07), (.06, .10), (0, .10)], 0, .24, 14, 'edelstahl', y0=y0)
b.quader(-.03, .30, 0, .03, .36, .16, 'edelstahl', ohne='h')

# ---------- Zutaten ----------
b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.80, anteil=je(.55, .50, .28, .0), geschosse='og')
klima(b, .10, 0)
b.stab((-.36, .30, .03), (-.36, .78, .03), .035, 'pvc')
b = K.teil('anbau_klima_g', 'anbau', platz='grenze', hoehe=1.75, anteil=je(.14, .16, .10, .12), geschosse='og')
klima(b, 0, 0)
b.stab((-.44, .20, .03), (-.44, -.90, .03), .035, 'pvc')
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)
b.stab((0, 0, .09), (0, 6., .09), .10, 'pvc')
for y in (.6, 2.4, 4.2, 5.8):
    b.quader(-.065, y, 0, .065, y + .05, .15, 'pvc', ohne='h')
b = K.teil('anbau_zaehler', 'anbau', platz='grenze', hoehe=1.25, anteil=.12, geschosse='eg')
for x in (-.22, .02):
    b.quader(x, 0, 0, x + .20, .32, .13, 'metall', ohne='h')
b.quader(-.24, .34, 0, .24, .62, .16, 'pvc', ohne='h')
b.stab((-.12, .62, .05), (-.12, 1.9, .05), .035, 'pvc')
b.stab((.08, .62, .04), (.08, 1.9, .04), .02, 'kabel')
b = K.teil('lauf_kabel', 'lauf', breite=3.2, ebene=[1], anteil=.55, ab=2, ecke=0, kern=0, vorn=1)          # Kabelbündel an der Fassade
for i, (y, d) in enumerate(((.10, .022), (.045, .016), (.15, .014))):
    p = [(3.2 * q / 4, y - .05 * math.sin(math.pi * q / 4) * (1 + i), .05 + .012 * i) for q in range(5)]
    for u, v in zip(p, p[1:]):
        b.stab(u, v, d, 'kabel')
b = K.teil('anbau_topf', 'anbau', platz='mitte', an=['eg_haustuer', 'eg_haustuer_b', 'eg_haustuer_c', 'eg_fenster', 'eg_friseur', 'eg_kaffee', 'eg_blumen'], hoehe=0, anteil=.28)
b.dreh([(.095, 0), (.13, .20), (.142, .205), (.142, .235), (.12, .235), (.115, .20), (0, .20)], -1.22, .30, 8, 'ton')
for i in range(11):
    langblatt(b, -1.22 + .04 * math.sin(i * 2.4), .20, .30 + .04 * math.cos(i * 2.4), i * 2.4, (.44, .56, .36)[i % 3], .06, (.55, .30, .80)[i % 3], 'blatt', 'lang%d' % (i % 3))
b.dreh([(.12, 0), (.165, .10), (.175, .25), (.16, .30), (.15, .28), (0, .28)], 1.24, .30, 9, 'topfblau')
strauch(b, 1.24, .52, .30, .20, 38, 'blatt_h', 3, 1.1)
alltag(ALLE, ['eg_haustuer', 'eg_haustuer_b', 'eg_haustuer_c'], .16, klima_seite=je(.5, .6, .25, .7))
if HK:          # Bambusgerüst ab dem ersten Obergeschoss, damit die Läden frei bleiben: Stangen mit leichtem Anzug, damit sich die Stöße überlappen, ohne ineinander zu liegen
    K.farbton('bambus', (.34, .27, .135), rau=.5, schmutz=.45, var=.22)
    b = K.teil('lauf_geruest', 'lauf', breite=1.6, ebene=list(range(2, 14)), anteil=.06, ab=4, ecke=0, kern=0, vorn=1, bank=0)
    for x in (.40,):
        for z in (.30, 1.05):
            b.stab((x, -3.05, z), (x + .05, .32, z + .05), .072, 'bambus')
    for y in (-2.0, -1.0, -.02):
        for z in (.40, 1.15):
            b.stab((0, y + .02 * (z > 1), z), (1.6, y + .02 * (z > 1), z), .06, 'bambus')
        b.stab((.30, y - .06, 0), (.30, y - .06, 1.30), .055, 'bambus')
    b.stab((.02, -2.7, 1.22), (1.58, -.3, 1.22), .052, 'bambus')
    b.quader(0, -1.94, .44, 1.6, -1.90, 1.10, 'huettenwand', ohne='lr')          # Laufbretter
if KR:
    b = K.teil('anbau_gasrohr', 'anbau', platz='grenze', geschosse='alle', hoehe=0, anteil=.10, vorn=0)          # gelbe Gasleitung mit Zähler neben dem Fenster
    K.farbton('gasgelb', (.50, .33, .05), rau=.5, schmutz=.4, var=.08)
    b.stab((0, .0, .10), (0, 2.9, .10), .04, 'gasgelb')
    for y in (.5, 2.3):
        b.quader(-.04, y, 0, .04, y + .03, .13, 'eisen', ohne='h')
    b.quader(.05, 1.1, .03, .27, 1.38, .19, 'klima', ohne='h')
    b.stab((.0, 1.44, .10), (.16, 1.44, .10), .028, 'gasgelb')

# ---------- Dach ----------
def zylinder(b, r, x0, x1, y, z, mat, n=14):
    p = [(z + r * math.cos(R(360 * i / n)), y + r * math.sin(R(360 * i / n))) for i in range(n)]
    b.profil(p + [p[0]], x0, x1, mat)
    Q(b, [(x1, q[1], q[0]) for q in reversed(p)], mat)
    Q(b, [(x0, q[1], q[0]) for q in p], mat)


def huette(name, art, w, t, h, wand, dachm, gewicht, geneigt=0., tuer=True):
    b = K.teil(name, 'dach', art=art, nur='flach', gewicht=gewicht)
    x, z = w / 2, t / 2
    vorn(b, -x, 0, x, h, z, wand)
    Q(b, [(x, 0, -z), (-x, 0, -z), (-x, h + geneigt, -z), (x, h + geneigt, -z)], wand)
    Q(b, [(x, 0, z), (x, 0, -z), (x, h + geneigt, -z), (x, h, z)], wand)
    Q(b, [(-x, 0, -z), (-x, 0, z), (-x, h, z), (-x, h + geneigt, -z)], wand)
    u, d = .22, .07 if geneigt else .14
    zv, zh = z + u, -z - u
    s = geneigt / t
    yv, yh = h - s * u, h + geneigt + s * u
    Q(b, [(-x - u, yv + d, zv), (x + u, yv + d, zv), (x + u, yh + d, zh), (-x - u, yh + d, zh)], dachm)
    Q(b, [(x + u, yv, zv), (-x - u, yv, zv), (-x - u, yh, zh), (x + u, yh, zh)], dachm)
    Q(b, [(-x - u, yv, zv), (x + u, yv, zv), (x + u, yv + d, zv), (-x - u, yv + d, zv)], dachm)
    Q(b, [(x + u, yh, zh), (-x - u, yh, zh), (-x - u, yh + d, zh), (x + u, yh + d, zh)], dachm)
    Q(b, [(x + u, yv, zv), (x + u, yh, zh), (x + u, yh + d, zh), (x + u, yv + d, zv)], dachm)
    Q(b, [(-x - u, yh, zh), (-x - u, yv, zv), (-x - u, yv + d, zv), (-x - u, yh + d, zh)], dachm)
    if tuer:
        b.quader(-x + .35, .0, z, -x + 1.25, 2.02, z + .03, 'metall', ohne='hu')
        vorn(b, -x + .42, .06, -x + 1.18, 1.95, z + .034, 'stahltuer')
    if w > 3:
        b.quader(x - 1.9, .85, z, x - .45, 2.0, z + .04, 'alu', ohne='h')
        for q in range(2):
            vorn(b, x - 1.84 + q * .69, .91, x - 1.21 + q * .69 - .03, 1.94, z + .045, 'glas', 'huettenglas')
    return b


huette('dach_aufgang', 'aufgang', 2.8, 2.6, 2.4, 'huettenwand', 'beton', 1.0)
b = K.teil('dach_tank', 'dach', art='tank', nur='flach', gewicht=je(.5, 2.6, .4, .8))          # Edelstahltank auf vier Beinen
b.dreh([(.02, 0), (.55, .04), (.55, 1.25), (.42, 1.42), (.10, 1.48), (0, 1.50)], 0, 0, 14, 'edelstahl', y0=.75)
for sx in (-1, 1):
    for sz in (-1, 1):
        b.stab((sx * .42, 0, sz * .42), (sx * .42, .8, sz * .42), .05, 'edelstahl')
for y in (1.15, 1.55):
    b.dreh([(.553, 0), (.570, .02), (.553, .04)], 0, 0, 14, 'metall', y0=y)
b.stab((.55, 1.0, 0), (.85, 1.0, 0), .04, 'pvc')
b.stab((.85, 1.0, 0), (.85, 0, 0), .04, 'pvc')
if CN:
    K.farbton('rohrglas', (.018, .020, .034), rau=.18, schmutz=.3, var=.15, dichte=.5)
    b = K.teil('dach_solar', 'dach', art='tank', nur='flach', gewicht=3.2)          # Solarboiler: Vakuumröhren unter liegendem Tank
    zylinder(b, .23, -.95, .95, 1.42, -.55, 'edelstahl')
    for i in range(16):
        x = -.84 + i * .112
        b.stab((x, .22, .62), (x, 1.32, -.42), .055, 'rohrglas')
    b.quader(-.95, .14, .58, .95, .22, .68, 'edelstahl')
    for x in (-.9, .9):
        b.stab((x, 0, .62), (x, 1.40, -.50), .035, 'edelstahl')
        b.stab((x, 0, -.62), (x, 1.40, -.55), .035, 'edelstahl')
        b.stab((x, .04, .62), (x, .04, -.62), .03, 'edelstahl')
if TW or HK:
    huette('dach_huette', 'aufbau', 5.0, 3.6, 2.3, 'well_g', 'well_g', 1.3, .45)
    huette('dach_huette_r', 'aufbau', 4.2, 3.2, 2.3, 'huettenwand', 'well_r', 1.1, .40)
if KR:
    huette('dach_oktap', 'aufbau', 4.4, 3.4, 2.45, 'huettenwand', 'beton', .8)
    for nm, f_, gw in (('gelb', (.52, .32, .035), 1.6), ('blau', (.05, .16, .36), 1.2)):
        K.farbton('tank_' + nm, f_, rau=.5, schmutz=.6, var=.1)
        b = K.teil('dach_tank_' + nm, 'dach', art='tank', nur='flach', gewicht=gw)          # Kunststofftank auf Betonsockel
        b.quader(-.85, 0, -.85, .85, .30, .85, 'beton', ohne='u')
        pr = [(.70, 0)] + [(r, y) for i in range(3) for r, y in ((.70, .36 * i + .12), (.74, .36 * i + .17), (.74, .36 * i + .30), (.70, .36 * i + .35))] + [(.70, 1.18), (.52, 1.36), (.22, 1.42), (.22, 1.50), (0, 1.50)]
        b.dreh(pr, 0, 0, 16, 'tank_' + nm, y0=.30)
b = K.teil('dach_antenne', 'dach', art='antenne', nur='flach', gewicht=.7, kern=0)
b.stab((0, 0, 0), (0, 2.4, 0), .035, 'metall')
for i in range(6):
    b.stab((-.28 + .02 * i, 2.3, -.4 + i * .15), (.28 - .02 * i, 2.3, -.4 + i * .15), .012, 'metall')
b.stab((0, 2.3, -.45), (0, 2.3, .4), .018, 'metall')

# ---------- Flächen und Regeln ----------
fotokachel('beton', 'altbeton', 'concrete_wall_003', 2.6, hell=.60, grau=.5)
fotokachel('putz', 'stadtputz', 'plastered_wall', 2.8, hell=.76, grau=.6)
if CN:
    AKZ = ['#7a2a20', '#2a5a48', '#4a4e54', '#2a4668', '#6a4a2c', '#8a857c']
    ziegelkachel('fliese', 'streifenfliese', 2.0, 10, 20, (.66, .66, .65), (.42, .42, .40), .005, .05, versatz=0., glatt=.38, wolke=.10, relief=.35)
    ziegelkachel('mosaik', 'mosaik', 1.2, 24, 24, (.64, .64, .63), (.42, .42, .40), .0045, .09, versatz=0., glatt=.40, wolke=.12, relief=.3)
    fotokachel('dach', 'flachdach', 'concrete_layers_02', 4.0, hell=.36, grau=.7, orm=True)
    wand = {'name': 'fliese', 'kachel': 'fliese', 'mauer': 'beton', 'abplatzen': .06, 'feucht': .5, 'algen': .08, 'flecken': .16, 'laufspuren': .8, 'gewicht': 2.4, 'rau': .5, 'farben': ['#e9e5da', '#dcd6c8', '#d9c6b4', '#cfd4d2', '#e2d6bd', '#c9b8a6', '#d6ccc4']}
    waende = [{'name': 'mosaik', 'kachel': 'mosaik', 'mauer': 'beton', 'abplatzen': .08, 'feucht': .5, 'algen': .1, 'flecken': .18, 'laufspuren': .85, 'gewicht': 1.2, 'farben': ['#d8c8a8', '#ccb8a4', '#c2c8b8', '#d2c0ae', '#b8c0c2']},
              {'name': 'putz', 'kachel': 'putz', 'mauer': 'beton', 'abplatzen': .08, 'feucht': .55, 'algen': .15, 'flecken': .20, 'laufspuren': .95, 'gewicht': 1.6, 'farben': ['#cdc5b4', '#d8caa8', '#c4b8a4', '#d0b8a0', '#bdbfba', '#d9cfc0']}]
    dach, haus, balk, extra = {'farbe': '#ffffff', 'farben': ['#ffffff', '#e4e2dc', '#cfc8bf']}, {'breite': [10, 18], 'traufsprung': .9}, .75, {'band': .35}
elif HK:
    AKZ = ['#8a8f8c', '#5c6a60', '#7a2a20', '#3f5a52', '#6a6660', '#8a7a4a']
    ziegelkachel('mosaik', 'mosaik', 1.2, 24, 24, (.64, .64, .63), (.42, .42, .40), .0045, .09, versatz=0., glatt=.40, wolke=.12, relief=.3)
    fotokachel('dach', 'flachdach', 'concrete_layers_02', 4.0, hell=.36, grau=.7, orm=True)
    wand = {'name': 'mosaik', 'kachel': 'mosaik', 'mauer': 'beton', 'abplatzen': .08, 'feucht': .6, 'algen': .2, 'flecken': .20, 'laufspuren': 1, 'gewicht': 2.6, 'farben': ['#c9d2c4', '#d8c2b8', '#d8d0b4', '#b8c6ca', '#cfcabc', '#c4b49c', '#d2d4cc']}
    waende = [{'name': 'putz', 'kachel': 'putz', 'mauer': 'beton', 'abplatzen': .12, 'feucht': .65, 'algen': .25, 'flecken': .25, 'laufspuren': 1, 'gewicht': 1.8, 'farben': ['#bdb9a8', '#c9b698', '#a9b8ae', '#c4a898', '#b4b2ac', '#cfc4a4']}]
    dach, haus, balk, extra = {'farbe': '#ffffff', 'farben': ['#ffffff', '#e4e2dc', '#c8b0a4']}, {'breite': [5.2, 10], 'traufsprung': 4.5}, 0, {'band': .2}
elif TW:
    AKZ = ['#8a2018', '#a09a90', '#5a2a20', '#2a4a44', '#6a6660', '#7a2a1e']
    ziegelkachel('riemchen', 'riemchen', 1.41, 6, 20, (.60, .60, .59), (.40, .39, .37), .008, .13, versatz=0., glatt=.55, wolke=.10, relief=.45)
    ziegelkachel('mosaik', 'mosaik', 1.2, 24, 24, (.64, .64, .63), (.42, .42, .40), .0045, .09, versatz=0., glatt=.40, wolke=.12, relief=.3)
    fotokachel('waschputz', 'waschputz', 'Granite002B', 1.1, hell=.60, grau=.6, n=512)
    fotokachel('dach', 'flachdach', 'concrete_layers_02', 4.0, hell=.36, grau=.7, orm=True)
    wand = {'name': 'riemchen', 'kachel': 'riemchen', 'mauer': 'beton', 'abplatzen': .06, 'feucht': .5, 'algen': .2, 'flecken': .20, 'laufspuren': .9, 'gewicht': 2.4, 'rau': .6, 'farben': ['#b08a6a', '#9a7258', '#c2a888', '#8f8478', '#a87564', '#b8a08c', '#a0887a', '#c8b8a0']}
    waende = [{'name': 'mosaik', 'kachel': 'mosaik', 'mauer': 'beton', 'abplatzen': .08, 'feucht': .55, 'algen': .22, 'flecken': .20, 'laufspuren': 1, 'gewicht': 1.5, 'farben': ['#c8ccc0', '#d6ccb8', '#b4c0bc', '#cdb8a8', '#d8d4c8']},
              {'name': 'waschputz', 'kachel': 'waschputz', 'mauer': 'beton', 'abplatzen': .06, 'feucht': .6, 'algen': .3, 'flecken': .25, 'laufspuren': 1, 'gewicht': 1.4, 'farben': ['#b4afa4', '#a8a69c', '#c0b8a8', '#a49c90']}]
    dach, haus, balk, extra = {'farbe': '#ffffff', 'farben': ['#ffffff', '#e4e2dc', '#c8b0a4']}, {'breite': [4.8, 9.6], 'traufsprung': 2.2}, .42, {'band': .15, 'arkade': {'anteil': .78, 'tiefe': 2.8}}
else:
    AKZ = ['#3a3834', '#4a3a30', '#2f4438', '#5a5650', '#6a3a2c', '#2c3844']
    ziegelkachel('backstein', 'rotziegel', 2.0, 10, 30, (.60, .60, .60), (.40, .385, .36), .010, .16, glatt=.82, wolke=.08, relief=.6, streu_ton=(.14, (.46, .45, .45)))
    ziegelkachel('granit', 'granitplatten', 2.4, 4, 6, (.60, .59, .57), (.26, .25, .24), .006, .05, versatz=.5, glatt=.6, wolke=.06, relief=.25)
    fotokachel('dach', 'dachhaut', 'clean_asphalt', 4.0, hell=.62, grau=1.)
    wand = {'name': 'backstein', 'kachel': 'backstein', 'abplatzen': 0, 'feucht': .4, 'algen': .06, 'flecken': .16, 'laufspuren': .5, 'gewicht': 3.2, 'farben': ['#93604f', '#845244', '#9c6a58', '#764a3d', '#8c5f50', '#a0786a', '#856658'], 'eg': 'granit', 'egAnteil': .45}
    waende = [{'name': 'putz', 'kachel': 'putz', 'mauer': 'beton', 'abplatzen': 0, 'feucht': .3, 'algen': .04, 'flecken': .10, 'laufspuren': .55, 'gewicht': .8, 'farben': ['#d8d2c4', '#cdc8bc', '#dcd0b8', '#c2c2bc', '#e0dcd0'], 'eg': 'granit', 'egAnteil': .5},
              {'name': 'granitwand', 'kachel': 'granit', 'gewicht': 1.3, 'abplatzen': 0, 'feucht': .3, 'algen': .04, 'flecken': .12, 'laufspuren': .45, 'farben': ['#cfcac0', '#bdb8ae', '#d8d0c4']},
              {'name': 'granit', 'kachel': 'granit', 'nur': 'eg', 'abplatzen': 0, 'feucht': .35, 'algen': .05, 'flecken': .12, 'laufspuren': .4, 'farben': ['#c9c4ba', '#b5b0a6', '#d2cabd']}]
    dach, haus, balk, extra = {'farbe': '#7a8f80', 'farben': ['#74897a', '#8a9a8e', '#6a8478', '#9a9c94', '#7f8a86']}, {'breite': [8, 14], 'traufsprung': .9}, 0, {'band': .45}
K.regeln = {
    'feld': [2.8, 3.6], 'geschoss': OG, 'erdgeschoss': HE, 'rand': .45, 'wand': wand, 'waende': waende, 'farben': {'wand': wand['farben'], 'akzent': AKZ},
    'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'kamine': 2, 'jeQm': je(.024, .026, .018, .024), 'attika': .9, 'rand': '#a09c94', **dach},
    'haus': haus, 'brandwand': {'farbe': '#a8a49a', 'art': 'putz'}, 'hof': {'fenster': .7}, 'balkon': balk, 'balkonGeschosse': list(range(1, 14)), 'edel': 0, 'dg': 0, 'krone': 0, 'symmetrie': .3,
    'tueren': {'abstand': 13, 'mitte': .3, 'wand': 3.2}, 'glas': {'spiegel': .22}, **extra}
kw = dict(wand=L_(wand['farben'][0]), akzent=L_(AKZ[0]), feld=BW, eg=HE, og=OG)
og = [b.name for b in K.teile if b.rolle == 'og']
A = ALLE
schluss(AKZ, [
    ([[A[0], A[1], A[2], A[3], A[4]], [og[0], og[-1] + '', og[3], og[1], og[2]], [og[3], og[-2], og[0], og[-4] if len(og) > 6 else og[1], og[2]]] if not HK else [[A[0], A[1] + '+anbau_ausleger_grill', A[2], A[3], A[4]], ['og_fenster', 'og_kaefig+anbau_ausleger_nudel', 'og_waesche', 'og_klein+anbau_ausleger_drogerie', 'og_fenster_b'], ['og_waesche_b', 'og_fenster+anbau_ausleger_neon_1', 'og_fenster_b', 'og_kaefig', 'og_fenster+anbau_ausleger_neon_0']], {**kw, 'hoehe': 900, 'blick': .3 if HK else 0.}),
    ([A[5:11]], {**kw, 'hoehe': 520}), ([A[11:17]], {**kw, 'hoehe': 520}),
    ([['eg_haustuer', 'eg_fenster', 'eg_haustuer_b', 'eg_rollladen', 'eg_haustuer_c', A[17]], ([og[3]] * 3 + [og[1]] * 3)], {**kw, 'blick': .15})], PNG, grund=.62)
