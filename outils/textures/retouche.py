"""Outils de retouche de textures : effacer un texte et en dessiner un autre dans le même style."""
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

POLICES = {
    'adventor': '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreadventor-bold.otf',
    'adventor_r': '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreadventor-regular.otf',
    'anton': None, 'archivo': None, 'montserrat_b': None, 'poppins_b': None,
    'fira_b': None, 'fira_xb': None, 'opensans_b': None, 'opensans': None,
    'lora_b': None, 'crimson_b': None, 'heros_cn_b': None, 'comic': None, 'inter_b': None,
    'fira_black': None, 'liberation_serif_b': None, 'carlito_b': None, 'carlito': None,
}
_CHERCHE = {
    'anton': 'Anton-Regular', 'archivo': 'ArchivoBlack-Regular', 'montserrat_b': 'Montserrat',
    'poppins_b': 'Poppins-Bold', 'fira_b': 'FiraSans-Bold', 'fira_xb': 'FiraSans-ExtraBold',
    'fira_black': 'FiraSans-Black', 'opensans_b': 'OpenSans', 'opensans': 'OpenSans',
    'lora_b': 'Lora', 'crimson_b': 'CrimsonText-Bold', 'heros_cn_b': 'texgyreheroscn-bold',
    'comic': 'ComicRelief', 'inter_b': 'Inter', 'liberation_serif_b': 'LiberationSerif-Bold',
    'carlito_b': 'Carlito-Bold.', 'carlito': 'Carlito-Regular',
}


def _trouver():
    import subprocess
    lst = subprocess.run(['fc-list', '--format', '%{file}\n'], capture_output=True, text=True).stdout.split('\n')
    for k, motif in _CHERCHE.items():
        cands = [f for f in lst if motif.lower() in f.lower().replace('-', '').replace('_', '') or motif.lower() in f.lower()]
        if cands:
            # préférer les variantes grasses / non italiques
            cands.sort(key=lambda f: ('italic' in f.lower(), 'bold' not in f.lower() and k.endswith('_b'), len(f)))
            POLICES[k] = cands[0]


_trouver()


def police(nom, taille):
    f = ImageFont.truetype(POLICES[nom], int(taille))
    if nom.endswith('_b') and '[' in POLICES[nom] or 'Variable' in POLICES[nom]:
        try:
            f.set_variation_by_name('Bold')
        except Exception:
            pass
    return f


def rendu(texte, nom_police, taille, remplissage=(255, 255, 255), contour=None, ep=0,
          ombre=None, decal_ombre=(1, 1), interligne=1.0, espacement=0, gras=0):
    """Rend un texte (éventuellement multiligne) sur fond transparent, rogné au plus près.
    remplissage : couleur RGB(A) ou (haut, bas) pour un dégradé vertical."""
    f = police(nom_police, taille)
    lignes = texte.split('\n')
    marge = ep + 4 + max(abs(decal_ombre[0]), abs(decal_ombre[1])) * (1 if ombre else 0)
    larg = []
    for l in lignes:
        w = 0
        for c in l:
            w += f.getlength(c) + espacement
        larg.append(max(1, int(w - espacement)))
    asc, desc = f.getmetrics()
    hl = int((asc + desc) * interligne)
    W = max(larg) + 2 * marge; H = hl * len(lignes) + 2 * marge
    masque = Image.new('L', (W, H), 0); d = ImageDraw.Draw(masque)
    for k, l in enumerate(lignes):
        x = marge + (max(larg) - larg[k]) / 2; y = marge + k * hl
        for c in l:
            d.text((x, y), c, font=f, fill=255, stroke_width=gras, stroke_fill=255)
            x += f.getlength(c) + espacement
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if ombre is not None:
        sm = Image.new('L', (W, H), 0); sm.paste(masque, decal_ombre)
        if ep:
            sm = sm.filter(ImageFilter.MaxFilter(2 * ep + 1))
        out.paste(Image.new('RGBA', (W, H), tuple(ombre[:3]) + (255,)), (0, 0), sm)
    if contour is not None and ep:
        cm = masque.filter(ImageFilter.MaxFilter(2 * ep + 1))
        out.paste(Image.new('RGBA', (W, H), tuple(contour[:3]) + (255,)), (0, 0), cm)
    if isinstance(remplissage[0], (tuple, list)):
        haut, bas = remplissage
        g = np.zeros((H, W, 4), np.uint8)
        ys, ye = np.where(np.array(masque).max(1) > 0)[0][[0, -1]]
        for y in range(H):
            t = min(1, max(0, (y - ys) / max(1, ye - ys)))
            g[y, :, :3] = [int(haut[i] * (1 - t) + bas[i] * t) for i in range(3)]
        g[..., 3] = 255
        out.paste(Image.fromarray(g, 'RGBA'), (0, 0), masque)
    else:
        out.paste(Image.new('RGBA', (W, H), tuple(remplissage[:3]) + (255,)), (0, 0), masque)
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def placer(img, calque, boite, align='c', valign='c', max_echelle=1.0):
    """Colle calque dans boite (x0, y0, x1, y1) : réduit si besoin (compression horizontale d'abord)."""
    x0, y0, x1, y1 = boite; bw, bh = x1 - x0, y1 - y0
    w, h = calque.size
    href = calque.info.get('h_ref', h)
    s = min(max_echelle, bh / href)
    nh = max(1, round(h * s)); nw = max(1, round(w * s))
    if nw > bw:
        nw = bw  # condensation horizontale
    calque = calque.resize((nw, nh), Image.LANCZOS)
    x = x0 + (bw - nw) // 2 if align == 'c' else (x0 if align == 'g' else x1 - nw)
    nref = round(href * s)
    # aligne la partie sans accent ; l'excédent (accents) dépasse vers le haut
    y = y0 + (bh - nref) // 2 - (nh - nref) if valign == 'c' else (y0 if valign == 'h' else y1 - nh)
    y = max(0, y) if y < 0 and img.size[1] >= nh else y
    img.alpha_composite(calque, (int(x), int(y)))
    return img


def sans_accents(t):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))


def ajuster(texte, nom_police, boite, **kw):
    """Rend le texte à la plus grande taille dont la version SANS accents tient en hauteur dans la boîte
    (les accents des majuscules peuvent déborder un peu au-dessus, comme dans les jeux)."""
    bh = boite[3] - boite[1]
    ref = sans_accents(texte)
    taille = bh * 1.4
    while taille > 5:
        c = rendu(ref, nom_police, taille, **kw)
        if c.size[1] <= bh:
            break
        taille *= 0.95
    vrai = rendu(texte, nom_police, taille, **kw)
    vrai.info['h_ref'] = c.size[1]
    return vrai


def effacer(img, boite, mode='transparent', couleur=None, rayon=3):
    """Efface une zone : 'transparent', 'couleur' (aplat) ou 'inpaint' (reconstruction du fond)."""
    a = np.array(img); x0, y0, x1, y1 = boite
    if mode == 'transparent':
        a[y0:y1, x0:x1] = 0
    elif mode == 'couleur':
        a[y0:y1, x0:x1] = list(couleur[:3]) + [255 if len(couleur) < 4 else couleur[3]]
    elif mode == 'inpaint':
        m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = 255
        rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, rayon, cv2.INPAINT_TELEA)
        al = cv2.inpaint(np.ascontiguousarray(a[..., 3]), m, rayon, cv2.INPAINT_TELEA)
        a[..., :3] = rgb; a[..., 3] = al
    return Image.fromarray(a, 'RGBA')


def effacer_masque(img, boite, test, mode='inpaint', dilat=1, rayon=3):
    """Efface seulement les pixels de la boîte qui vérifient test(rgba)->bool (ex. pixels de texte)."""
    a = np.array(img); x0, y0, x1, y1 = boite
    m = np.zeros(a.shape[:2], np.uint8)
    sous = a[y0:y1, x0:x1]
    m[y0:y1, x0:x1] = test(sous).astype(np.uint8) * 255
    if dilat:
        m = cv2.dilate(m, np.ones((2 * dilat + 1, 2 * dilat + 1), np.uint8))
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, rayon, cv2.INPAINT_TELEA)
    a[..., :3] = rgb
    return Image.fromarray(a, 'RGBA')
