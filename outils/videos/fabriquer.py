"""Fabrique les vidéos SFD françaises.
- mode « sous-titres » : vidéo japonaise + sous-titres FR (libass) aux temps des sous-titres anglais ;
- mode « cartons »     : cartons de texte FR fondus comme dans la vidéo anglaise.
"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import sfd

W, H = 480, 336
POLICE_B = '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
ENC = ['-c:v', 'mpeg1video', '-bf', '0', '-g', '12', '-b:v', '2800k', '-maxrate', '3600k', '-minrate', '0',
       '-bufsize', '1228800', '-s', f'{W}x{H}', '-aspect', '2000:1533', '-r', '30', '-f', 'mpeg1video']


def params(src):
    """Paramètres de la vidéo japonaise : taille, cadence, rapport d'aspect, débit max."""
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                        'stream=width,height,avg_frame_rate,display_aspect_ratio,bit_rate', '-of', 'json', src],
                       capture_output=True, text=True).stdout
    s = json.loads(o)['streams'][0]
    n, d = map(int, s['avg_frame_rate'].split('/'))
    fps = n / d
    br = int(s.get('bit_rate') or 3600000)
    enc = ['-c:v', 'mpeg1video', '-bf', '0', '-g', '12', '-b:v', f'{int(br * 0.8) // 1000}k', '-maxrate', f'{br // 1000}k',
           '-minrate', '0', '-bufsize', '1228800', '-s', f"{s['width']}x{s['height']}",
           '-aspect', s['display_aspect_ratio'], '-r', s['avg_frame_rate'], '-f', 'mpeg1video']
    return {'w': s['width'], 'h': s['height'], 'fps': fps, 'enc': enc, 'pas': round(90000 / fps)}


def ass_echapper(t):
    return t.replace('\n', '\\N')


DECALE = 2   # le décodeur japonais présente les images avec 2 images d'avance sur l'horloge des filtres


def ecrire_ass(sts, chemin, p=None):
    p = p or {'w': W, 'h': H, 'fps': 30}
    sx = 93 if p['w'] == 448 else 100   # vidéos 448 px : glyphes affinés, l'image est étirée à l'affichage
    fs = 22 if p['h'] >= 300 else 15
    ol = 2 if p['h'] >= 300 else 1.5
    mv = 10 if p['h'] >= 300 else 5
    tete = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {p['w']}
PlayResY: {p['h']}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ST,Carlito,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,{sx},100,0,0,1,{ol},0,2,8,8,{mv},1
Style: CA,Carlito,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,{sx},100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def tc(f):
        s = f / p['fps']; h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
        return f'{h}:{m:02d}:{sec:05.2f}'
    def coul(c):
        r, g, b = c
        return '&H%02X%02X%02X&' % (b, g, r)
    lignes = []
    for st in sts:
        txt = ass_echapper(st['fr'])
        deb, fin = tc(max(0, st['debut'] - DECALE)), tc(st['fin'] + 1 - DECALE)
        if st.get('carton'):
            c = st['carton']
            x0, y0, x1, y1 = c['cache']
            fad = c.get('fondu', (0, 0))
            lignes.append(f"Dialogue: 0,{deb},{fin},CA,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\c&H000000&\\fad({fad[0]},{fad[1]})}}"
                          f"m {x0} {y0} l {x1} {y0} l {x1} {y1} l {x0} {y1}{{\\p0}}")
            lignes.append(f"Dialogue: 1,{deb},{fin},CA,,0,0,0,,{{\\an5\\pos({c['pos'][0]},{c['pos'][1]})\\fs{c.get('taille', 28)}"
                          f"\\fad({fad[0]},{fad[1]})}}{txt}")
            continue
        pre = ''
        if st.get('couleur'):
            pre += '\\c' + coul(st['couleur'])
        if st.get('italique'):
            pre += '\\i1'
        if st.get('pos'):
            pre += '\\an2\\pos(%d,%d)' % tuple(st['pos'])
        lignes.append(f"Dialogue: 0,{deb},{fin},ST,,0,0,0,,{{{pre}}}{txt}" if pre else
                      f"Dialogue: 0,{deb},{fin},ST,,0,0,0,,{txt}")
    open(chemin, 'w').write(tete + '\n'.join(lignes) + '\n')


def encoder_et_muxer(src_jp, flux_video, sortie, p=None):
    p = p or {'fps': 30, 'pas': 3000}
    d = open(src_jp, 'rb').read()
    ent, aud, _ = sfd.demux(d)
    es = open(flux_video, 'rb').read()
    n = len(sfd.images_video(es))
    out = sfd.remux(ent, aud, es, int(round(n * 1000 / p['fps'])), n, pas=p['pas'])
    open(sortie, 'wb').write(out)
    return len(out), n


def sous_titres(src_jp, sts, sortie, tmp='/tmp/fab', bandes=()):
    """bandes : (debut, fin, (x0, y0, x1, y1)) = zones de texte japonais à flouter et assombrir (comme la version anglaise)."""
    os.makedirs(tmp, exist_ok=True)
    p = params(src_jp)
    ecrire_ass(sts, f'{tmp}/st.ass', p)
    ass = f"ass={tmp}/st.ass:fontsdir=/usr/share/fonts/truetype/crosextra"
    if not bandes:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src_jp, '-an', '-vf', ass] + p['enc'] + [f'{tmp}/v.m1v'], check=True)
    else:
        fps = p['fps']; ch = []; cur = '0:v'
        for i, (deb, fin, (x0, y0, x1, y1)) in enumerate(bandes):
            t0, t1 = (deb - DECALE - 0.5) / fps, (fin - DECALE + 0.5) / fps
            w, h = x1 - x0, y1 - y0
            ch.append(f"[{cur}]split[a{i}][b{i}];[b{i}]crop={w}:{h}:{x0}:{y0},boxblur=luma_radius=14:luma_power=3:chroma_radius=7:chroma_power=3,eq=brightness=-0.18:saturation=0.6[c{i}];"
                      f"[a{i}][c{i}]overlay={x0}:{y0}:enable='between(t,{t0:.4f},{t1:.4f})'[v{i}]")
            cur = f'v{i}'
        fc = ';'.join(ch) + f';[{cur}]{ass}[out]'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src_jp, '-an', '-filter_complex', fc, '-map', '[out]'] + p['enc'] +
                       [f'{tmp}/v.m1v'], check=True)
    return encoder_et_muxer(src_jp, f'{tmp}/v.m1v', sortie, p)


def carton_image(elements):
    """elements : (texte, taille, y, align, x) ; fond blanc, texte noir gras."""
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    for texte, taille, y, align, x in elements:
        f = ImageFont.truetype(POLICE_B, taille)
        for k, l in enumerate(texte.split('\n')):
            w = d.textlength(l, font=f)
            xx = (W - w) / 2 if align == 'c' else x
            d.text((xx, y + k * taille * 1.05), l, font=f, fill=0)
    return np.array(img).astype(np.float32)


def cartons(src_jp, src_en, plan, sortie, tmp='/tmp/fab'):
    """plan : liste de (image_debut, carton) ; le fondu est repris de la vidéo anglaise (luminosité d'un coin blanc)."""
    from extraire_st import images
    os.makedirs(tmp, exist_ok=True)
    en = images(src_en)
    plein = np.percentile(en[:, 2:20, 2:20].mean((1, 2)), 99)
    frames = np.empty_like(en)
    for k in range(len(en)):
        c = [ca for (deb, ca) in plan if deb <= k]
        carton = c[-1] if c else np.zeros((H, W), np.float32)
        f = min(1.0, en[k, 2:20, 2:20].mean() / plein)
        frames[k] = np.clip(carton * f, 0, 255).astype(np.uint8)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '30',
                        '-i', '-', '-pix_fmt', 'yuv420p'] + ENC + [f'{tmp}/v.m1v'], input=frames.tobytes(), check=True)
    return encoder_et_muxer(src_jp, f'{tmp}/v.m1v', sortie)
