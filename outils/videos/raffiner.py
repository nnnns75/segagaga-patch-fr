"""Découpe les segments fusionnés : dans chaque segment, coupe là où le texte (couleur du segment, dans sa boîte) change.
python3 raffiner.py EN.SFD st_dir  -> st_dir/st2.json + planche2_*.png"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from extraire_st import taille, flux
fen, d = sys.argv[1], sys.argv[2]
j = json.load(open(f'{d}/st.json')); off = j['decalage']; W, H = taille(fen)
segs = j['st']
par_img = {}
for s in segs:
    for k in range(s['debut'], s['fin'] + 1):
        par_img.setdefault(k + off, []).append(s['i'])
masques = {s['i']: [] for s in segs}; images = {s['i']: [] for s in segs}
fin_max = max(par_img) if par_img else 0
for k, e in enumerate(flux(fen, W, H)):
    if k > fin_max: break
    for i in par_img.get(k, []):
        s = segs[i]; x0, y0, x1, y1 = s['boite']; c = np.array(s['couleur'], int)
        z = e[y0:y1, x0:x1].astype(int)
        if c.max() - c.min() < 40:
            m = (z.min(-1) > 175)
        else:
            m = np.abs(z - c).sum(-1) < 110
        masques[i].append(m); images[i].append(e[y0:y1, x0:x1])
out = []
for s in segs:
    ms = masques[s['i']]; deb = s['debut']; coupes = [0]
    for t in range(1, len(ms)):
        a, b = ms[t - 1], ms[t]
        iou = (a & b).sum() / max(1, (a | b).sum())
        if iou < 0.3 and b.sum() > 30 and t - coupes[-1] >= 8:
            # confirmer : l'image t+3 ressemble à t
            if t + 3 < len(ms):
                c2 = ms[t + 3]; iou2 = (c2 & b).sum() / max(1, (c2 | b).sum())
                if iou2 < 0.4: continue
            coupes.append(t)
    coupes.append(len(ms))
    for a, b in zip(coupes, coupes[1:]):
        out.append({'debut': deb + a, 'fin': deb + b - 1, 'boite': s['boite'], 'couleur': s['couleur'],
                    'img': images[s['i']][min(a + 4, b - 1)]})
res = []
for n, s in enumerate(out):
    res.append({k: v for k, v in s.items() if k != 'img'} | {'i': n})
json.dump({'decalage': off, 'images': j['images'], 'st': res}, open(f'{d}/st2.json', 'w'), indent=1)
for p in range(0, len(out), 16):
    blk = out[p:p + 16]; wmax = max(s['img'].shape[1] for s in blk)
    hs = [s['img'].shape[0] for s in blk]
    P = Image.new('RGB', (wmax + 50, sum(hs) + 2 * len(blk)), (40, 40, 40)); dr = ImageDraw.Draw(P); y = 0
    for q, s in enumerate(blk):
        P.paste(Image.fromarray(s['img']), (50, y)); dr.text((2, y + 2), f"{p+q}", fill=(255, 255, 0))
        dr.text((2, y + 14), f"{s['debut']}", fill=(150, 150, 150)); y += s['img'].shape[0] + 2
    P.save(f'{d}/planche2_{p // 16}.png'); print(f'{d}/planche2_{p // 16}.png', len(out))
