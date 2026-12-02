"""Repère les sous-titres anglais incrustés (diff vidéo anglaise / japonaise) et les lit par OCR.
python3 extraire_st.py JP.SFD EN.SFD SORTIE_DIR
Les coordonnées sont dans la résolution de la vidéo anglaise ; la japonaise est mise à l'échelle pour comparer."""
import sys, os, subprocess, json
import numpy as np
from PIL import Image
import cv2


def taille(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1])


def petites(f):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=120:84', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 84, 120)


def flux(f, w, h):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    t = w * h * 3
    while True:
        b = p.stdout.read(t)
        if len(b) < t:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.kill()


def image_n(f, k, w, h):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'select=eq(n\\,{k}),scale={w}:{h}', '-vframes', '1',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(h, w, 3)


def decalage(fjp, fen):
    pj = petites(fjp).astype(np.int16); pe = petites(fen).astype(np.int16)
    best = None
    for off in range(-15, 16):
        ks = [k for k in range(0, len(pj), 5) if 0 <= k + off < len(pe)]
        s = np.mean([np.abs(pe[k + off] - pj[k]).mean() for k in ks])
        if best is None or s < best[1]:
            best = (off, s)
    return best[0]


def main(fjp, fen, sortie):
    os.makedirs(sortie, exist_ok=True)
    W, H = taille(fen)
    off = decalage(fjp, fen)
    gj, ge = flux(fjp, W, H), flux(fen, W, H)
    ms = []
    if off > 0:
        for _ in range(off):
            next(ge, None)
    if off < 0:
        for _ in range(-off):
            next(gj, None); ms.append(None)
    for j, e in zip(gj, ge):
        d = np.abs(e.astype(np.int16) - j.astype(np.int16)).max(-1)
        lum = e.max(-1)
        m = (d > 70) & (lum > 120)          # remplissage du texte
        if (d > 40).mean() > float(os.environ.get("SEUIL_GLOBAL", "0.12")):           # image entière différente (panoramique décalé) : ignorer
            m[:] = False
        m[:int(H * 0.68)] = False            # sous-titres : bande du bas seulement
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
        ms.append(np.packbits(m) if m.sum() > 60 else None)
    n = len(ms); T = W * H
    segs = []; cur = None
    for k in range(n):
        if ms[k] is None:
            continue
        m = np.unpackbits(ms[k])[:T].reshape(H, W).astype(bool)
        md = cv2.dilate(m.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
        mf = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if cur is not None and k - cur['fin'] <= 3:
            inter = (mf & cur['dern']).sum(); uni = (mf | cur['dern']).sum()
            if inter / max(1, uni) > 0.45:
                cur['fin'] = k; cur['md'] = cur['md'] | md; cur['dern'] = mf; cur['n'] += 1; continue
        if cur is not None:
            segs.append(cur)
        cur = {'debut': k, 'fin': k, 'md': md, 'dern': mf, 'n': 1}
    if cur is not None:
        segs.append(cur)
    segs = [s for s in segs if s['n'] >= 6]
    res = []
    for i, s in enumerate(segs):
        # garde la plus grande composante connexe (le bloc de texte)
        ys, xs = np.where(s['md'])
        x0, y0, x1, y1 = max(0, xs.min() - 2), max(0, ys.min() - 2), min(W, xs.max() + 3), min(H, ys.max() + 3)
        kmid = (s['debut'] + s['fin']) // 2
        e = image_n(fen, kmid + off, W, H)
        crop = e[y0:y1, x0:x1]
        mm = np.unpackbits(ms[kmid])[:T].reshape(H, W)[y0:y1, x0:x1].astype(bool) if ms[kmid] is not None else None
        col = np.median(crop[mm], 0).astype(int).tolist() if mm is not None and mm.sum() else [255, 255, 255]
        lum = crop.max(-1)
        big = cv2.resize(lum, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        bw = np.where(big > 115, 0, 255).astype(np.uint8)
        Image.fromarray(np.vstack([cv2.resize(crop, None, fx=3, fy=3)[..., 0] * 0 + big, bw])).save(f'{sortie}/st_{i:03d}.png')
        Image.fromarray(bw).save('/tmp/ocr.png')
        txt = subprocess.run(['tesseract', '/tmp/ocr.png', '-', '--psm', '6', '-l', 'eng'],
                             capture_output=True, text=True).stdout.strip()
        res.append({'i': i, 'debut': int(s['debut']), 'fin': int(s['fin']), 'boite': [int(x0), int(y0), int(x1), int(y1)],
                    'couleur': col, 'en': txt.replace('\n', ' / ')})
    json.dump({'decalage': off, 'images': n, 'taille_en': [W, H], 'st': res}, open(f'{sortie}/st.json', 'w'),
              ensure_ascii=False, indent=1)
    for r in res:
        print(r['i'], r['debut'], r['fin'], r['boite'], r['couleur'], r['en'])
    print('décalage', off, 'images', n)


if __name__ == '__main__':
    main(*sys.argv[1:])
