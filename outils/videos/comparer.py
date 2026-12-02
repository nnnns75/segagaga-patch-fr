"""python3 comparer.py VIDEO décalage k1 k2 ... -> /tmp/cmp.png (EN à gauche, JP à droite)"""
import sys, subprocess, io
from PIL import Image
v, off = sys.argv[1], int(sys.argv[2]); ks = [int(x) for x in sys.argv[3:]]
def fr(f, k):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'select=eq(n\\,%d),scale=480:336' % k, '-vframes', '1',
                        '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(p)).convert('RGB')
P = Image.new('RGB', (960, 336 * len(ks)))
for i, k in enumerate(ks):
    P.paste(fr(f'EN/{v}.SFD', k + off), (0, 336 * i)); P.paste(fr(f'JP/{v}.SFD', k), (480, 336 * i))
P.save(sys.argv[0].replace('comparer.py', '') + '../../../tmp/cmp.png' if False else '/tmp/cmp.png')
