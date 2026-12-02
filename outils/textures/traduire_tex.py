"""Applique les recettes : textures/brut -> textures FR, puis reconstruit les MRG modifiés.

python3 traduire_tex.py apercu       : planches avant/après dans /tmp/apercu_*.png
python3 traduire_tex.py mrg SORTIE   : écrit les .MRG modifiés dans SORTIE/
"""
import os, sys, struct, inspect
from PIL import Image
import pvr, lz
from recettes import R

MRG = '/home/claude/mrg/mrg'
BRUT = '/home/claude/tex/brut'
FR = '/home/claude/tex/fr'


def appliquer():
    os.makedirs(FR, exist_ok=True)
    faits = {}
    for nom, f in sorted(R.items()):
        d = open(f'{BRUT}/{nom}.bin', 'rb').read()
        img, e = pvr.decoder(d)
        res = f(img, nom=nom) if 'nom' in inspect.signature(f).parameters else f(img)
        if res is None:
            continue
        nd = pvr.encoder(d, res)
        open(f'{FR}/{nom}.bin', 'wb').write(nd)
        faits[nom] = (img, pvr.decoder(nd)[0])
    return faits


def apercu(faits):
    from planche_ab import planche_ab
    planche_ab(faits, '/tmp/apercu')


def reconstruire(sortie):
    os.makedirs(sortie, exist_ok=True)
    par_mrg = {}
    for f in os.listdir(FR):
        nom = f[:-4]; base, k = nom.rsplit('_', 1)
        par_mrg.setdefault(base, {})[int(k)] = open(f'{FR}/{f}', 'rb').read()
    for base, modifs in sorted(par_mrg.items()):
        d = open(f'{MRG}/{base}.MRG', 'rb').read()
        entrees = []
        for k, (off, sz) in enumerate(lz.lire_mrg(d)):
            s = d[off:off + sz]
            if k in modifs:
                assert lz.est_lz(s)
                c = lz.compresser(modifs[k], s[0], s[3:4])
                assert lz.decompresser(c)[0] == modifs[k]
                entrees.append(c)
            else:
                entrees.append(s)
        open(f'{sortie}/{base}.MRG', 'wb').write(lz.ecrire_mrg(entrees))
        print(f'{base}.MRG : {len(modifs)} texture(s) modifiée(s)')
    # MAP/_NEGO.MRG : copie presque identique de DATA/_NEGO.MRG, utilisée pendant les recrutements
    import hashlib
    d = open('/home/claude/mrg/map/MAP/_NEGO.MRG', 'rb').read(); dd = open(f'{MRG}/_NEGO.MRG', 'rb').read()
    ref = [lz.decompresser(dd[o:o + s])[0] for o, s in lz.lire_mrg(dd)]
    entrees = []; n = 0
    for k, (off, sz) in enumerate(lz.lire_mrg(d)):
        s = d[off:off + sz]
        if k in par_mrg.get('_NEGO', {}) and lz.decompresser(s)[0] == ref[k]:
            c = lz.compresser(par_mrg['_NEGO'][k], s[0], s[3:4]); entrees.append(c); n += 1
        else:
            entrees.append(s)
    os.makedirs(f'{sortie}/../MAP', exist_ok=True)
    open(f'{sortie}/../MAP/_NEGO.MRG', 'wb').write(lz.ecrire_mrg(entrees))
    print(f'MAP/_NEGO.MRG : {n} texture(s) modifiée(s)')


if __name__ == '__main__':
    faits = appliquer()
    print(len(faits), 'textures traduites')
    if sys.argv[1:2] == ['apercu']:
        apercu(faits)
    elif sys.argv[1:2] == ['mrg']:
        reconstruire(sys.argv[2])
