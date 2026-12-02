import sys, pvr
from PIL import Image
from planche_ab import planche_ab
noms = sys.argv[2:]
f = {n: (pvr.decoder(open(f'/home/claude/tex/brut/{n}.bin','rb').read())[0], pvr.decoder(open(f'/home/claude/tex/fr/{n}.bin','rb').read())[0]) for n in noms}
planche_ab(f, sys.argv[1], colonnes=int(__import__('os').environ.get('COL', 2)), larg_case=int(__import__('os').environ.get('LC', 780)))
