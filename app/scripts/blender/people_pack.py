# Packt die fertigen Figuren für die Seite: Netze unter kurzen Kennungen, Bilder als WebP in voller und halber Größe,
# Auswahlbilder und ein Verzeichnis (people.json) mit Quelle und Lizenz jedes Menschen.
# Aufruf: blender -b --factory-startup -P people_pack.py -- <Bau-Ordner> <Ordner mit Auswahlbildern> <Zielordner> m01=Sports_Male_01 f01=...
import bpy, sys, os, json, shutil, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

bau, pics, pub = L.args()[:3]; pairs = [a.split('=') for a in L.args()[3:]]; os.makedirs(pub, exist_ok=True)
REPO = 'https://github.com/microsoft/Microsoft-Rocketbox'
yup = lambda p: [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]   # Blender (z oben) -> Seite (y oben)

def tris(path):
    with open(path, 'rb') as f: f.seek(12); n = struct.unpack('<I', f.read(4))[0]; f.seek(20); j = json.loads(f.read(n))
    return sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'])

def webp(src, dst, size, q, kind='rgb'):
    """kind: rgb (ohne Alpha), mask (Alpha ist eine Kennung, Farbe bleibt unberührt), cut (Alpha schneidet aus: Farbe gewichtet mitteln, damit keine dunklen Ränder entstehen)"""
    a = L.read_image(src)
    if kind == 'cut' and a.shape[0] != size:
        pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2); pm = L.resize(pm, size, size); a = np.concatenate([pm[..., :3] / np.maximum(pm[..., 3:], 1e-4), pm[..., 3:]], 2)
    elif a.shape[0] != size: a = L.resize(a, size, size)
    L.write_webp(a[..., :3] if kind == 'rgb' else a, dst, q); return os.path.getsize(dst)

index = {'licence': 'MIT', 'credit': 'Microsoft Rocketbox Avatar Library', 'src': REPO, 'body': {}, 'people': []}
for g in sorted({('f' if 'Female' in n else 'm') for _, n in pairs}):
    J = json.load(open(os.path.join(bau, f'neck_{g}.json'))); size = 0
    for far in ('', '_far'): shutil.copyfile(os.path.join(bau, f'body_{g}{far}.glb'), os.path.join(pub, f'body_{g}{far}.glb'))
    b = lambda n: os.path.join(bau, n); p = lambda n: os.path.join(pub, n)
    full = webp(b(f'body_{g}_c.png'), p(f'body_{g}_c.webp'), 2048, 88) + webp(b(f'body_{g}_n.png'), p(f'body_{g}_n.webp'), 1024, 90) + webp(b(f'extra_{g}_c.png'), p(f'extra_{g}_c.webp'), 1024, 90, 'mask') + webp(b(f'extra_{g}_n.png'), p(f'extra_{g}_n.webp'), 512, 90)
    half = webp(b(f'body_{g}_c.png'), p(f'body_{g}_c.h.webp'), 1024, 86) + webp(b(f'body_{g}_n.png'), p(f'body_{g}_n.h.webp'), 512, 88) + webp(b(f'extra_{g}_c.png'), p(f'extra_{g}_c.h.webp'), 512, 88, 'mask')
    index['body'][g] = {'skin': J['skin'], 'neck': yup(J['plane']['co']), 'up': yup(J['plane']['no']), 'head': yup(J['head']), 'tris': tris(p(f'body_{g}.glb')), 'far': tris(p(f'body_{g}_far.glb')),
                        'bytes': {'glb': os.path.getsize(p(f'body_{g}.glb')), 'farGlb': os.path.getsize(p(f'body_{g}_far.glb')), 'full': full, 'half': half}}
    print('KÖRPER', g, index['body'][g]['tris'], index['body'][g]['far'], 'Bilder voll', full // 1024, 'KB halb', half // 1024, 'KB')

for pid, name in pairs:
    I = json.load(open(os.path.join(bau, f'head_{name}.json'))); b = lambda s: os.path.join(bau, f'head_{name}{s}'); p = lambda s: os.path.join(pub, pid + s)
    shutil.copyfile(b('.glb'), p('.glb')); shutil.copyfile(b('_far.glb'), p('_far.glb'))
    full = webp(b('_c.png'), p('_c.webp'), 1024, 90, 'mask'); half = webp(b('_c.png'), p('_c.h.webp'), 512, 88, 'mask'); nrm = os.path.exists(b('_n.png'))
    if nrm: full += webp(b('_n.png'), p('_n.webp'), 512, 90)
    if I['hair']: full += webp(b('_h.png'), p('_h.webp'), 1024, 88, 'cut'); half += webp(b('_h.png'), p('_h.h.webp'), 512, 86, 'cut')
    th = os.path.join(pics, f'thumb_{name}.png'); thumb = 0
    if os.path.exists(th):
        a = L.read_image(th); L.write_webp(a, p('.webp'), 88); thumb = os.path.getsize(p('.webp'))
    eye = I['eye']; e = yup([sum(x[i] for x in eye) / len(eye) for i in range(3)]) if eye else None
    index['people'].append({'id': pid, 'g': I['g'], 'src': name, 'skin': I['skin'], 'hair': bool(I['hair']), 'nrm': nrm, 'top': round(I['top'], 4), 'eye': e, 'tris': I['tris'], 'far': I.get('far', 0),
                            'bytes': {'glb': os.path.getsize(p('.glb')), 'farGlb': os.path.getsize(p('_far.glb')), 'full': full, 'half': half, 'thumb': thumb}})
    print('MENSCH', pid, name, 'Dreiecke', I['tris'], 'fern', I.get('far'), 'Netz', os.path.getsize(p('.glb')) // 1024, 'KB Bilder voll', full // 1024, 'KB halb', half // 1024, 'KB Auswahlbild', thumb // 1024, 'KB')
json.dump(index, open(os.path.join(pub, 'people.json'), 'w'), separators=(',', ':'))
print('FERTIG', len(index['people']), 'Menschen, Ordner', sum(os.path.getsize(os.path.join(pub, f)) for f in os.listdir(pub)) // 1024, 'KB')
