"""Planche de contrôle : pour chaque segment, 3 images (début, milieu, fin) de la bande basse de la vidéo anglaise.
python3 planche_st.py EN.SFD st_dir"""
import sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
from extraire_st import taille, flux
fen, d = sys.argv[1], sys.argv[2]
j = json.load(open(f'{d}/st.json')); off = j['decalage']
W, H = taille(fen)
voulu = {}
for s in j['st']:
    for q, k in enumerate([s['debut'] + 2, (s['debut'] + s['fin']) // 2, s['fin'] - 2]):
        voulu.setdefault(k + off, []).append((s['i'], q))
y0 = int(H * 0.64)
bandes = {}
for k, im in enumerate(flux(fen, W, H)):
    if k in voulu:
        for key in voulu[k]:
            bandes[key] = im[y0:]
    if k > max(voulu, default=0):
        break
n = len(j['st']); bh = H - y0
for page in range(0, n, 12):
    seg = j['st'][page:page + 12]
    P = Image.new('RGB', (W * 3 + 40, bh * len(seg)), (40, 40, 40)); dr = ImageDraw.Draw(P)
    for r, s in enumerate(seg):
        for q in range(3):
            if (s['i'], q) in bandes:
                P.paste(Image.fromarray(bandes[(s['i'], q)]), (40 + q * W, r * bh))
        dr.text((2, r * bh + 4), str(s['i']), fill=(255, 255, 0))
    P.save(f'{d}/planche_{page // 12}.png')
    print(f'{d}/planche_{page // 12}.png')
