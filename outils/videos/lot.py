"""Fabrique les SFD FR d'un lot.  python3 lot.py DOSSIER_LOT module_trad [VIDEO...]"""
import sys, os, json, importlib.util, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fabriquer as F

dossier, mod = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location('trad', mod); trad = importlib.util.module_from_spec(spec); spec.loader.exec_module(trad)
videos = sys.argv[3:] or sorted(trad.T)
os.makedirs(f'{dossier}/sortie', exist_ok=True)


def couleur(c):
    c = np.array(c, float)
    if c.max() - c.min() < 40:
        return [255, 255, 255]
    return [int(v) for v in np.clip(c * 255 / c.max(), 0, 255)]


def carton_bornes(src, a, b):
    p = F.params(src)
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'select=between(n\\,{a}\\,{b})', '-vsync', '0',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    fr = np.frombuffer(o, np.uint8).reshape(-1, p['h'], p['w'])
    noir = [a + k for k in range(len(fr)) if fr[k][int(p['h'] * 0.8):].mean() < 1 and fr[k].max() > 200]
    return min(noir), max(noir)


for v in videos:
    st = json.load(open(f'{dossier}/st_{v}/st.json'))['st']
    sts = []
    for item in trad.T[v]:
        ids, fr = item[0], item[1]
        opts = item[2] if len(item) > 2 else {}
        ids = ids if isinstance(ids, tuple) else (ids,)
        segs = [st[i] for i in ids]
        d = {'debut': min(s['debut'] for s in segs), 'fin': max(s['fin'] for s in segs), 'fr': fr,
             'couleur': couleur(segs[0]['couleur'])}
        d.update(opts)
        sts.append(d)
    for c in getattr(trad, 'CARTONS', {}).get(v, []):
        a, b = carton_bornes(f'{dossier}/JP/{v}.SFD', *c['cherche'])
        sts.append({'debut': a, 'fin': b, 'fr': c['fr'], 'carton': c})
    for b in getattr(trad, 'LIBRES', {}).get(v, []):
        sts.append(dict(b))
    print(v, F.sous_titres(f'{dossier}/JP/{v}.SFD', sts, f'{dossier}/sortie/{v}.SFD', bandes=getattr(trad, 'BANDES', {}).get(v, [])))
