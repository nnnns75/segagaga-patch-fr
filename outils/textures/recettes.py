"""Recettes de traduction des textures (lot 1 : interface)."""
import numpy as np
from PIL import Image
from retouche import rendu, placer, ajuster, effacer, effacer_masque

R = {}


def recette(*noms):
    def deco(f):
        for n in noms:
            R[n] = f
        return f
    return deco


def bbox_alpha(img, seuil=0):
    a = np.array(img)[..., 3]
    ys, xs = np.where(a > seuil)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def groupes_colonnes(img, ecart=6):
    """Découpe le contenu opaque en blocs horizontaux séparés par au moins `ecart` colonnes vides."""
    a = np.array(img)[..., 3] > 0
    cols = a.any(0); blocs = []; debut = None; vide = 0
    for x, c in enumerate(cols):
        if c:
            if debut is None:
                debut = x
            vide = 0; fin = x
        elif debut is not None:
            vide += 1
            if vide >= ecart:
                blocs.append((debut, fin + 1)); debut = None
    if debut is not None:
        blocs.append((debut, fin + 1))
    res = []
    for x0, x1 in blocs:
        ys = np.where(a[:, x0:x1].any(1))[0]
        res.append((x0, ys.min(), x1, ys.max() + 1))
    return res


def etiquette(orig, texte, pol, rempl, contour=None, ep=0, boite=None, marge_x=0, **kw):
    """Efface tout et redessine le texte dans la boîte du texte d'origine (élargie si besoin)."""
    b = boite or bbox_alpha(orig)
    W = orig.size[0]
    b = (max(0, b[0] - marge_x), b[1], min(W, b[2] + marge_x), b[3])
    img = Image.new('RGBA', orig.size, (0, 0, 0, 0))
    c = ajuster(texte, pol, b, remplissage=rempl, contour=contour, ep=ep, **kw)
    return placer(img, c, b)


# ---------- lieux de la carte (_MOVE) ----------
GRIS, JAUNE, NOIR = (131, 131, 131), (255, 213, 0), (0, 0, 0)
for n, t in [('_MOVE_020', 'Salle de\nréunion'), ('_MOVE_021', 'Salle de\nréunion'),
             ('_MOVE_022', 'Labo de\nrecherche'), ('_MOVE_023', 'Labo de\nrecherche'),
             ('_MOVE_035', 'Boutique'), ('_MOVE_036', 'Boutique')]:
    actif = n in ('_MOVE_021', '_MOVE_023', '_MOVE_036')
    R[n] = (lambda t, actif: lambda o: etiquette(
        o, t, 'adventor', JAUNE if actif else GRIS, NOIR, 2, boite=(1, 0, 127, 32), interligne=0.82))(t, actif)


# ---------- jauges de l'écran d'état (_VIEW) ----------
@recette('_VIEW_058', '_VIEW_059', '_VIEW_060', '_VIEW_061', '_VIEW_062')
def view_eval(o, nom=None):
    t = {'_VIEW_058': 'EXCELLENT', '_VIEW_059': 'DANGER', '_VIEW_060': 'FAIBLE',
         '_VIEW_061': 'FAVORABLE', '_VIEW_062': 'STABLE'}[nom]
    return etiquette(o, t, 'heros_cn_b', ((255, 210, 40), (230, 150, 0)), (131, 41, 0), 2,
                     boite=(6, 5, 122, 28))


MOIS = {'Jan': 'Jan', 'Feb': 'Fév', 'Mar': 'Mars', 'Apr': 'Avr', 'May': 'Mai', 'Jun': 'Juin',
        'Jul': 'Juil', 'Aug': 'Août', 'Sep': 'Sep', 'Oct': 'Oct', 'Nov': 'Nov', 'Dec': 'Déc'}
NOTES = {'GREAT': 'SUPER', 'GOOD': 'BIEN', 'OKAY': 'MOYEN', 'BAD': 'MAUVAIS', 'AWFUL': 'HORRIBLE'}
VIEW_MOIS = {'_VIEW_008': ('Apr', 'GOOD'), '_VIEW_009': ('Aug', 'GREAT'), '_VIEW_010': ('Dec', 'GREAT'),
             '_VIEW_011': ('Feb', 'BAD'), '_VIEW_012': ('Jan', 'AWFUL'), '_VIEW_013': ('Jul', 'GOOD'),
             '_VIEW_014': ('Jun', 'BAD'), '_VIEW_015': ('Mar', 'OKAY'), '_VIEW_016': ('May', 'OKAY'),
             '_VIEW_017': ('Nov', 'OKAY'), '_VIEW_018': ('Oct', 'BAD'), '_VIEW_019': ('Sep', 'AWFUL')}


@recette(*VIEW_MOIS)
def view_mois(o, nom=None):
    m, n = VIEW_MOIS[nom]
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    cm = ajuster(MOIS[m], 'fira_b', (0, 2, 1, 30), remplissage=(255, 255, 255), contour=(0, 24, 90), ep=2)
    placer(img, cm, (18, 2, 80, 30))
    cn = ajuster(NOTES[n], 'heros_cn_b', (0, 2, 1, 30), remplissage=((255, 205, 40), (246, 150, 16)),
                 contour=(222, 65, 0), ep=2)
    placer(img, cn, (86, 2, 236, 30), align='g')
    return img


@recette('_VIEW_035')
def view_035(o, nom=None):
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    st = dict(remplissage=((255, 210, 40), (222, 148, 0)), contour=(123, 32, 0), ep=2)
    for t, b in [('AVANCEMENT', (6, 5, 104, 27)), ('ATTRAIT', (172, 5, 250, 27))]:
        placer(img, ajuster(t, 'heros_cn_b', b, **st), b)
    return img


# ---------- évaluations de forme (_SIM_049-053, 64x16) ----------
SIM_FORME = {'_SIM_049': 'Super', '_SIM_050': 'Au fond', '_SIM_051': 'Mou', '_SIM_052': 'Bien', '_SIM_053': 'Moyen'}


@recette(*SIM_FORME)
def sim_forme(o, nom=None):
    return etiquette(o, SIM_FORME[nom], 'fira_b', (255, 123, 65), (65, 0, 0), 1, boite=(1, 0, 63, 16))


# ---------- options (_OPTION) ----------
OR_ACTIF, OR_INACTIF = ((255, 148, 0), (57, 32, 0)), ((156, 98, 0), (57, 41, 0))
OPT = {'_OPTION_014': ('SON', 0), '_OPTION_015': ('SON', 1), '_OPTION_004': ('SORTIE', 0),
       '_OPTION_005': ('SORTIE', 1), '_OPTION_000': ('MUSIQUE', 0), '_OPTION_001': ('MUSIQUE', 1)}


@recette(*OPT)
def option(o, nom=None):
    t, actif = OPT[nom]
    f, c = OR_ACTIF if actif else OR_INACTIF
    b = bbox_alpha(o)
    if nom in ('_OPTION_000', '_OPTION_001'):
        b = (20, b[1], 160, b[3])
    return etiquette(o, t, 'archivo', f, c, 2, boite=b)


@recette('_OPTION_010', '_OPTION_012')
def option_mono(o, nom=None):
    t = 'MONO' if nom == '_OPTION_010' else 'STÉRÉO'
    return etiquette(o, t, 'heros_cn_b', (57, 123, 0), (24, 24, 0), 2, boite=(14, 3, 114, 26))


@recette('_OPTION_011', '_OPTION_013')
def option_mono_cadre(o, nom=None):
    """Étiquette sélectionnée : texte clair à contour noir sur fond transparent, dans un double cadre.
    On rend transparente la zone du texte (sans toucher aux traits du cadre), puis on réécrit."""
    t = 'MONO' if nom == '_OPTION_011' else 'STÉRÉO'
    a = np.array(o.convert('RGBA'))
    H, W = a.shape[:2]
    clair = a[..., :3].astype(int).sum(-1) > 500
    ys, xs = np.where((a[..., 3] > 0) & ~clair)          # pixels du texte (contour sombre)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    zone = np.zeros((H, W), bool); zone[y0:y1, x0:x1] = True
    # les traits du cadre traversant la zone (lignes entières claires) sont conservés
    for y in range(y0, y1):
        ligne = clair[y, x0:x1]
        for x in range(x0, x1):
            pass
    cadre = np.zeros((H, W), bool)
    for y in range(y0, y0 + 2):
        run = 0
        for x in range(W):
            run = run + 1 if clair[y, x] else 0
            if run >= 8:
                cadre[y, x - 7:x + 1] = True
    a[zone & ~cadre] = 0
    img = Image.fromarray(a, 'RGBA')
    c = ajuster(t, 'heros_cn_b', (x0, y0 + 1, x1, y1 - 1), remplissage=(255, 255, 215), contour=(0, 0, 0), ep=2)
    return placer(img, c, (x0, y0 + 1, x1, y1 - 1))


@recette('_OPTION_002')
def option_002(o, nom=None):
    a = np.array(o)
    # cherche le texte jaune "OPTION" et l'efface avec la couleur de fond verte de la barre
    jaune = (a[..., 0] > 180) & (a[..., 1] > 150) & (a[..., 2] < 90)
    ys, xs = np.where(jaune[:, 300:] if a.shape[1] > 300 else jaune)
    return None  # traité plus tard (cadre complexe)


# ---------- sauvegarde (_SVLD) ----------
@recette('_SVLD_007', '_SVLD_008')
def svld(o, nom=None):
    t = 'CHARGER' if nom == '_SVLD_007' else 'SAUVER'
    return etiquette(o, t, 'archivo', (57, 180, 255), (0, 82, 123), 2, boite=(6, 5, 122, 26))


# ---------- placement du personnel (_ZASHIKI) ----------
@recette('_ZASHIKI_018')
def z18(o, nom=None):
    return etiquette(o, 'DIRECTEUR', 'archivo', ((255, 230, 40), (222, 164, 0)), (115, 41, 0), 1, boite=(4, 1, 124, 15))


@recette('_ZASHIKI_019')
def z19(o, nom=None):
    return etiquette(o, 'GRAPHISTES', 'archivo', ((0, 255, 0), (0, 180, 0)), (0, 49, 0), 1, boite=(3, 1, 125, 15))


@recette('_ZASHIKI_020')
def z20(o, nom=None):
    return etiquette(o, 'PROGRAMMEURS', 'archivo', ((0, 255, 255), (0, 115, 255)), (32, 0, 197), 1, boite=(0, 1, 128, 15))


# ---------- boutons hexagonaux ----------
BOUTONS = {'_SIM_000': 'Ordres', '_SIM_001': 'Ordres', '_SIM_002': 'État', '_SIM_003': 'État',
           '_SIM_027': 'Autre', '_SIM_028': 'Autre', '_SIM_105': 'Parler', '_SIM_106': 'Parler',
           '_MEETING_007': 'État', '_MEETING_008': 'État', '_MEETING_016': 'Aller', '_MEETING_017': 'Aller',
           '_MEETING_029': 'Sauver', '_MEETING_030': 'Sauver', '_MEETING_031': 'Parler', '_MEETING_032': 'Parler'}


@recette(*BOUTONS)
def bouton(o, nom=None):
    import cv2
    a = np.array(o).astype(int)
    rouge = a[22:42, 20:108, 0].mean() > a[22:42, 20:108, 2].mean()
    x0, y0, x1, y1 = (29, 19, 99, 46) if rouge else (24, 14, 104, 50)
    s_ = a[y0:y1, x0:x1]
    if rouge:
        coeur = (s_[..., 0] > 150) & (s_[..., 1] > 100) & (s_[..., 2] < 140)     # jaune / orangé
        bord = (s_[..., 0] > 140) & (s_[..., 1] <= 100)                           # rouge
    else:
        coeur = s_[..., :3].sum(-1) < 150                                         # noir
        bord = (s_[..., 0] > 140) & (s_[..., 1] > 140) & (s_[..., 2] > 150)       # gris clair
    k = np.ones((7, 7), np.uint8)
    zone = cv2.dilate(coeur.astype(np.uint8), k) > 0
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = ((coeur | (bord & zone)) * 255).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    rgb = cv2.inpaint(np.ascontiguousarray(np.array(o)[..., :3]), m, 4, cv2.INPAINT_TELEA)
    b = np.array(o); b[..., :3] = rgb
    img = Image.fromarray(b, 'RGBA')
    if rouge:
        img = bouton_rouge_propre(o)
    if rouge:
        c = ajuster(BOUTONS[nom], 'carlito_b', (0, 0, 1, 25), remplissage=(240, 230, 0), contour=(255, 0, 0), ep=2)
    else:
        c = ajuster(BOUTONS[nom], 'carlito_b', (0, 0, 1, 25), remplissage=(0, 0, 0), contour=(200, 200, 215), ep=2)
    return placer(img, c, (31, 20, 97, 44))


def bouton_rouge_propre(o):
    """Reconstruit un bouton hexagonal rouge sans texte : bandes de contour selon la distance au bord,
    intérieur turquoise en dégradé vertical estimé sur les rangées sans texte."""
    import cv2
    a = np.array(o)
    M = (a[..., 3] > 0).astype(np.uint8)
    dist = cv2.distanceTransform(M, cv2.DIST_L2, 5)
    xc = a.shape[1] // 2
    col = a[:, xc]
    ys = np.where(M[:, xc])[0]
    turq = lambda p: p[0] < 90 and p[1] > 110
    profil = []
    for y in ys:
        if turq(col[y]):
            break
        profil.append((dist[y, xc], col[y]))
    d_int = profil[-1][0] + 0.5
    # dégradé intérieur : rangées turquoise visibles au centre
    lignes = [(y, col[y, :3].astype(float)) for y in ys if turq(col[y]) and not (19 <= y <= 45)]
    Y = np.array([l[0] for l in lignes]); C = np.array([l[1] for l in lignes])
    coef = [np.polyfit(Y, C[:, k], 1) for k in range(3)]
    out = a.copy()
    dd = np.array([p[0] for p in profil]); cc = np.array([p[1] for p in profil])
    H, W = M.shape
    for y in range(H):
        for x in range(W):
            if not M[y, x]:
                continue
            d = dist[y, x]
            if d < d_int:
                k = int(np.argmin(np.abs(dd - d)))
                out[y, x] = cc[k]
            else:
                out[y, x, :3] = np.clip([np.polyval(coef[k], y) for k in range(3)], 0, 255)
                out[y, x, 3] = 255
    return Image.fromarray(out, 'RGBA')


# ---------- consignes (_SIM_058-069) ----------
CONSIGNES = {'_SIM_058': 'Étudiez !', '_SIM_059': 'Étudiez !', '_SIM_060': 'Ménagez-vous !',
             '_SIM_061': 'Ménagez-vous !', '_SIM_062': 'On donne tout !', '_SIM_063': 'On donne tout !',
             '_SIM_064': 'Bossez dur !', '_SIM_065': 'Bossez dur !', '_SIM_066': 'Moe Moe !',
             '_SIM_067': 'Moe Moe !', '_SIM_068': 'Entendez-vous !', '_SIM_069': 'Entendez-vous !'}


@recette(*CONSIGNES)
def consigne(o, nom=None):
    a = np.array(o)
    fond = tuple(int(v) for v in np.median(a[30:34, 40:60, :3].reshape(-1, 3), 0))
    test = lambda s: s[..., :3].astype(int).sum(-1) > sum(fond) + 120
    img = effacer_masque(o, (34, 16, 222, 48), test, dilat=1, rayon=3)
    c = ajuster(CONSIGNES[nom], 'carlito_b', (0, 0, 1, 22), remplissage=(255, 255, 255))
    return placer(img, c, (44, 21, 212, 43))


# ---------- âmes (_ITEM_056-070) ----------
AMES = {'_ITEM_056': 'PASSION', '_ITEM_057': 'SON', '_ITEM_058': 'TALENT', '_ITEM_059': 'FORCE',
        '_ITEM_060': 'DÉCLIN', '_ITEM_061': 'PLAISIR', '_ITEM_062': 'GENTILLESSE', '_ITEM_063': 'RÊVES',
        '_ITEM_064': 'CHEVAL', '_ITEM_065': 'RIRE', '_ITEM_066': 'VITESSE', '_ITEM_067': 'BEAUTÉ',
        '_ITEM_068': 'SAGESSE', '_ITEM_069': 'POISSON', '_ITEM_070': 'ÉTOILES'}


@recette(*AMES)
def ame(o, nom=None):
    if nom == '_ITEM_056':
        return None  # "PASSION" est identique en français
    a = np.array(o).astype(int)
    r, g, b = a[60:68, 30:40, :3].reshape(-1, 3).mean(0)
    dom = int(np.argmax([r, g, b]))
    # texte clair (pâle) + contour sombre au centre de la sphère
    def test(s):
        s = s.astype(int)
        autres = [k for k in range(3) if k != dom]
        pale = (s[..., autres[0]] > 120) & (s[..., autres[1]] > 120)
        sombre = s[..., :3].sum(-1) < 120
        return pale | sombre
    boite = (22, 46, 106, 80)
    img = effacer_masque(o, boite, test, dilat=1, rayon=5)
    pale = [(235, 175, 175), (175, 235, 175), (180, 195, 240)][dom]
    c = ajuster(AMES[nom], 'anton', (0, 0, 1, 21), remplissage=pale, contour=(25, 10, 10), ep=2)
    return placer(img, c, (26, 52, 102, 75))


# ---------- cartons de chapitre (_STORY) ----------
def carton(o, blocs, taille=67, pas=58, police_='carlito', couleur=(255, 255, 255), xc=256, larg=470):
    """blocs : liste de (y_haut, [lignes]) ; chaque ligne centrée en xc."""
    a0 = np.array(o); a0[..., :3] = 0
    img = Image.fromarray(a0, 'RGBA')
    from retouche import rendu
    for y, lignes, *opt in blocs:
        t = opt[0] if opt else taille; p = opt[1] if len(opt) > 1 else pas
        for k, l in enumerate(lignes):
            c = rendu(l, police_, t, remplissage=couleur)
            ref = rendu('Hg', police_, t, remplissage=couleur)
            w = min(c.width, larg)
            if w < c.width:
                c = c.resize((w, c.height), Image.LANCZOS)
            # aligne la ligne de base : on se cale sur la hauteur des capitales sans accent
            from retouche import sans_accents
            h_sa = rendu(sans_accents(l), police_, t).height
            img.alpha_composite(c, (int(xc - w / 2), int(y + k * p - (c.height - h_sa))))
    return img


TILDE = lambda n: f'~ {n} ~'
CARTONS = {
    '_STORY_005': [(188, [TILDE(1)]), (279, ['Segagaga,', "c'est parti !"])],
    '_STORY_006': [(93, [TILDE(2)]), (169, ['Le développement', 'commence !']),
                   (300, ['Objectif : un million', "d'exemplaires !"])],
    '_STORY_007': [(124, [TILDE(3)]), (201, ['Le premier', 'assassin !']), (335, ['Kaorin arrive !'])],
    '_STORY_008': [(105, [TILDE(4)]), (183, ['Développement', 'de la machine', 'ultime nouvelle', 'génération !'])],
    '_STORY_009': [(121, [TILDE(5)]), (201, ['La chute !']), (284, ['Le piège de Cool !'])],
    '_STORY_010': [(136, [TILDE(6)]), (226, ['La renaissance', 'de Segagaga !'])],
    '_STORY_011': [(109, [TILDE(7)]), (196, ["C'est parti !"]), (292, ['Conquête de', "l'industrie !"]),
                   (442, ['– Vers un jour nouveau et radieux –'], 34)],
    '_STORY_012': [(115, [TILDE(8)]), (206, ['Combat final !']), (299, ['Le siège', 'de Dogma !'])],
    '_STORY_013': [(188, [TILDE(9)]), (278, ['Et vers la légende...'])],
    '_STORY_029': [(173, ['Un mois', 'plus tard'])],
}
for n, b in CARTONS.items():
    R[n] = (lambda b: lambda o: carton(o, b))(b)


@recette('_STORY_046')
def story_046(o, nom=None):
    img = Image.new('RGBA', o.size, (0, 0, 0, 255))
    c = ajuster('UNE SALLE DE RÉUNION\nDÉLABRÉE', 'comic', (0, 0, 1, 120), remplissage=(255, 255, 255), interligne=0.95)
    return placer(img, c, (40, 197, 472, 318))


@recette('_STORY_004')
def story_004(o, nom=None):
    a = np.array(o)
    a[105:145, 112:400, :3] = 0          # texte entre les flèches rouges
    a[320:360, 290:400, :3] = 0          # DAYS
    img = Image.fromarray(a, 'RGBA')
    c = ajuster('UN REPOS FORCÉ', 'opensans', (0, 0, 1, 22), remplissage=(225, 225, 255))
    placer(img, c, (116, 114, 398, 136))
    c = ajuster('JOURS', 'fira_b', (0, 0, 1, 28), remplissage=(255, 255, 255))
    return placer(img, c, (290, 326, 400, 354), align='d')


# ---------- divers libellés ----------
@recette('_MEETING_018')
def meeting_018(o, nom=None):
    from retouche import rendu
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    c = rendu('SALLE DE\nRÉUNION', 'fira_black', 40, remplissage=((255, 255, 40), (255, 200, 0)),
              contour=(255, 0, 0), ep=3, interligne=0.8)
    # italique par cisaillement
    w, h = c.size; sh = 0.25
    c = c.transform((int(w + h * sh), h), Image.AFFINE, (1, sh, -h * sh, 0, 1, 0), Image.BICUBIC)
    return placer(img, c, (40, 6, 216, 58))


@recette('_SVLD_018', '_SVLD_019')
def svld_port(o, nom=None):
    import cv2
    a = np.array(o).astype(int)
    b = (18, 9, 84, 31) if nom == '_SVLD_018' else (43, 9, 109, 31)
    texte = np.zeros(a.shape[:2], bool)
    x0, y0, x1, y1 = b
    s_ = a[y0:y1, x0:x1]
    texte[y0:y1, x0:x1] = (s_[..., 2] > 150) & (s_[..., 1] > 110) & (s_[..., 0] < 150)
    m = cv2.dilate(texte.astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    a2 = np.array(o); a2[..., :3] = cv2.inpaint(np.ascontiguousarray(a2[..., :3]), m, 3, cv2.INPAINT_TELEA)
    img = Image.fromarray(a2, 'RGBA')
    c = ajuster('CHANGER\nDE PORT', 'archivo', (0, 0, 1, 21), remplissage=(57, 180, 255), interligne=0.85)
    return placer(img, c, (b[0] + 2, b[1] + 1, b[2] - 2, b[3] - 1), align='g' if nom == '_SVLD_018' else 'd')


@recette('_MTRIAL_008', '_MTRIAL_009')
def mtrial_parodie(o, nom=None):
    import pvr
    vide = pvr.decoder(open('/home/claude/tex/brut/_MTRIAL_018.bin', 'rb').read())[0]
    actif = nom == '_MTRIAL_009'
    img = vide.copy()
    a = np.array(o).astype(int)
    lum = a[..., :3].sum(-1)
    col = (255, 255, 255) if actif else (190, 150, 70)
    c = ajuster('JEUX PARODIQUES', 'opensans_b', (0, 0, 1, 15), remplissage=col)
    return placer(img, c, (30, 8, 226, 24))


@recette('_MTRIAL_057')
def mtrial_057(o, nom=None):
    a = np.array(o).astype(int)
    texte = (a[..., 0] > 100) & (a[..., 1] > 180) & (a[..., 2] > 180)
    import cv2
    m = cv2.dilate(texte.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    a2 = np.array(o); a2[..., :3] = cv2.inpaint(np.ascontiguousarray(a2[..., :3]), m, 4, cv2.INPAINT_TELEA)
    img = Image.fromarray(a2, 'RGBA')
    from retouche import rendu
    c = rendu('INCONNU', 'adventor', 30, remplissage=(140, 240, 255), contour=(20, 60, 110), ep=2)
    c = c.rotate(45, expand=True, resample=Image.BICUBIC)
    return placer(img, c, (6, 18, 122, 128))


@recette('_TITLE_000')
def title_000(o, nom=None):
    return etiquette(o, 'APPUYEZ SUR START', 'archivo', ((255, 235, 120), (230, 190, 60)), (0, 0, 0), 1,
                     boite=(104, 5, 408, 27))


def _title_000_ancien(o, nom=None):
    a = np.array(o).astype(int)
    fond = np.array(o); 
    import cv2
    m = ((a[..., :3].sum(-1) > 300)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    fond[..., :3] = cv2.inpaint(np.ascontiguousarray(fond[..., :3]), m, 3, cv2.INPAINT_TELEA)
    img = Image.fromarray(fond, 'RGBA')
    ys, xs = np.where(m > 0)
    c = ajuster('APPUYEZ SUR START', 'opensans_b', (0, 0, 1, ys.max() - ys.min() + 1),
                remplissage=((255, 245, 200), (230, 190, 80)))
    return placer(img, c, (8, ys.min(), 504, ys.max() + 1))


# ---------- outil générique : remplacer des libellés orangés sur fond sombre/turquoise ----------
def test_orange(s):
    s = s.astype(int)
    return (s[..., 0] > 45) & (s[..., 0] - np.maximum(s[..., 1] // 2, s[..., 2]) > 30)


def relabel(o, items, test=test_orange, dilat=1, taille_fixe=None, aplat=False):
    """items : (boite_effacement, boite_texte, texte, police, style_dict, align)."""
    import cv2
    a = np.array(o)
    m = np.zeros(a.shape[:2], np.uint8)
    for be, *_ in items:
        x0, y0, x1, y1 = be
        m[y0:y1, x0:x1] = test(a[y0:y1, x0:x1]).astype(np.uint8) * 255
    if dilat:
        m = cv2.dilate(m, np.ones((2 * dilat + 1, 2 * dilat + 1), np.uint8))
    if aplat:
        for be, *_ in items:
            x0, y0, x1, y1 = be
            mm = m[y0:y1, x0:x1] > 0
            zone = a[y0:y1, x0:x1]
            libres = zone[~mm & (zone[..., 3] > 0)][:, :3]
            if len(libres):
                coul = np.median(libres, 0).astype(np.uint8)
                zone[mm & (zone[..., 3] > 0), :3] = coul
    else:
        a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, 3, cv2.INPAINT_TELEA)
    img = Image.fromarray(a, 'RGBA')
    for be, bt, texte, pol, st, al in items:
        if texte:
            if taille_fixe:
                from retouche import rendu
                c = rendu(texte, pol, taille_fixe, **st)
                placer(img, c, bt, align=al, max_echelle=1.0) if c.height > bt[3] - bt[1] else _coller(img, c, bt, al)
            else:
                c = ajuster(texte, pol, (0, 0, 1, bt[3] - bt[1]), **st)
                placer(img, c, bt, align=al)
    return img


def _coller(img, c, bt, al):
    x0, y0, x1, y1 = bt
    if c.width > x1 - x0:
        c = c.resize((x1 - x0, c.height), Image.LANCZOS)
    x = x0 if al == 'g' else (x1 - c.width if al == 'd' else x0 + (x1 - x0 - c.width) // 2)
    img.alpha_composite(c, (int(x), int(y0 + (y1 - y0 - c.height) // 2)))


ORANGE = dict(remplissage=((255, 190, 40), (240, 120, 0)), contour=(110, 25, 0), ep=1)
CREME = dict(remplissage=(255, 232, 180), contour=(150, 60, 0), ep=1)


@recette('_SIM_089')
def sim_089(o, nom=None):
    L = [((4, 8, 128, 34), (8, 11, 126, 31), 'ENDURANCE'), ((4, 63, 128, 90), (8, 66, 126, 87), 'MOTIVATION'),
         ((4, 118, 128, 146), (8, 121, 126, 142), 'TALENT'), ((4, 170, 128, 198), (8, 173, 126, 195), 'COOPÉRATION'),
         ((4, 225, 128, 253), (8, 228, 92, 250), 'SALAIRE')]
    img = relabel(o, [(be, bt, t, 'fira_b', ORANGE, 'g') for be, bt, t in L], aplat=True, dilat=2)
    c = ajuster('/mois', 'fira_b', (0, 0, 1, 9), remplissage=(255, 120, 0))
    return placer(img, c, (94, 240, 127, 250), align='g')


@recette('_SIM_090')
def sim_090(o, nom=None):
    return relabel(o, [((0, 0, 32, 256), (0, 0, 1, 1), '', 'fira_b', ORANGE, 'g')])


@recette('_SIM_094')
def sim_094(o, nom=None):
    L = [((50, 37, 230, 65), (55, 40, 225, 62), 'RÔLE'), ((50, 90, 230, 119), (55, 93, 225, 116), 'AURA'),
         ((50, 142, 230, 170), (55, 145, 225, 167), 'FORCES'), ((50, 192, 230, 222), (55, 195, 225, 219), 'FAIBLESSES')]
    return relabel(o, [(be, bt, t, 'fira_b', ORANGE, 'g') for be, bt, t in L], dilat=2, aplat=True)


@recette('_SIM_096')
def sim_096(o, nom=None):
    L = [((100, 19, 218, 45), (104, 22, 214, 42), 'AVANCEMENT'), ((100, 47, 218, 73), (104, 50, 214, 70), 'ATTRAIT'),
         ((100, 74, 218, 101), (104, 77, 214, 98), 'RESSOURCES')]
    return relabel(o, [(be, bt, t, 'fira_b', ORANGE, 'c') for be, bt, t in L])


@recette('_SIM_098')
def sim_098(o, nom=None):
    L = [((20, 38, 200, 60), (25, 41, 196, 57), "MOTIVATION DE L'ÉQUIPE"),
         ((20, 68, 200, 90), (25, 71, 196, 87), "TALENT DE L'ÉQUIPE"),
         ((20, 98, 200, 120), (25, 101, 196, 117), "SALAIRES DE L'ÉQUIPE"),
         ((20, 128, 200, 150), (25, 131, 196, 147), 'DÉPENSES MENSUELLES'),
         ((20, 158, 200, 180), (25, 161, 196, 177), 'BUDGET TOTAL')]
    return relabel(o, [(be, bt, t, 'carlito_b', CREME, 'g') for be, bt, t in L], taille_fixe=17, dilat=2)


@recette('_SIM_101')
def sim_101(o, nom=None):
    L = [((40, 51, 215, 75), (44, 54, 211, 72), 'FIN VISÉE'), ((40, 108, 215, 132), (44, 111, 211, 129), 'FIN RÉALISTE'),
         ((40, 165, 215, 190), (44, 168, 211, 187), 'MARCHÉ ACTUEL')]
    return relabel(o, [(be, bt, t, 'carlito_b', CREME, 'c') for be, bt, t in L], dilat=2, aplat=True)


SALLES = {'_SIM_102': 'A', '_SIM_103': 'B', '_SIM_104': 'C'}


@recette(*SALLES)
def sim_salle(o, nom=None):
    st = dict(remplissage=(255, 225, 40), contour=(220, 40, 0), ep=1)
    return relabel(o, [((30, 18, 226, 42), (36, 22, 220, 40), 'SALLE DE DÉVELOPPEMENT ' + SALLES[nom], 'carlito_b', st, 'c')])


@recette('_SIM_091')
def sim_091(o, nom=None):
    return relabel(o, [((2, 44, 128, 70), (6, 47, 124, 67), 'SALAIRE', 'fira_b', ORANGE, 'g')], aplat=True, dilat=2)


@recette('_SIM_054')
def sim_054(o, nom=None):
    blanc = lambda s: s[..., :3].astype(int).min(-1) > 150
    a = np.array(o)
    img = relabel(o, [((28, 18, 256, 48), (32, 21, 252, 45), 'CHOISISSEZ UNE CONSIGNE', 'carlito_b',
                       dict(remplissage=(255, 255, 255)), 'g')], test=lambda s: blanc(s) & (np.arange(s.shape[0])[:, None] > 2))
    return img


@recette('_SIM_055')
def sim_055(o, nom=None):
    blanc = lambda s: s[..., :3].astype(int).min(-1) > 150
    return relabel(o, [((14, 18, 90, 48), (0, 0, 1, 1), '', 'carlito_b', {}, 'g')], test=blanc)


BANDEAUX = {'_SIM_077': 'ÊTRE COSMIQUE', '_SIM_078': 'DEV INEFFICACE', '_SIM_079': "QUELQU'UN GUÉRIT",
            '_SIM_080': "QUELQU'UN FAIBLIT", '_SIM_081': "QUELQU'UN SE SURPASSE", '_SIM_082': 'CHAKRA SPÉCIAL',
            '_SIM_083': 'INVASION DE BUGS', '_SIM_084': 'TOUT LE MONDE FUIT', '_SIM_085': 'JACKPOT NUMÉRIQUE',
            '_SIM_086': 'TERMINÉ !', '_SIM_087': 'PERDU !'}


@recette(*BANDEAUX)
def bandeau(o, nom=None):
    a = np.array(o)
    cyan = tuple(int(v) for v in np.median(a[5:27, 230:250, :3].reshape(-1, 3), 0))
    a[3:29, 22:253, :3] = cyan
    img = Image.fromarray(a, 'RGBA')
    from retouche import rendu
    c = rendu(BANDEAUX[nom], 'archivo', 30, remplissage=((255, 225, 70), (240, 170, 20)), contour=(60, 30, 0), ep=2,
              ombre=(0, 0, 0), decal_ombre=(2, 2))
    return placer(img, c, (24, 3, 252, 30))


@recette('_SIM_088')
def sim_088(o, nom=None):
    a = np.array(o)
    orange = tuple(int(v) for v in np.median(a[6:26, 240:250, :3].reshape(-1, 3), 0))
    a[4:28, 64:252, :3] = orange
    img = Image.fromarray(a, 'RGBA')
    c = ajuster('Appuie sur A !', 'comic', (0, 0, 1, 22), remplissage=(255, 255, 255), contour=(150, 60, 0), ep=1)
    return placer(img, c, (66, 5, 250, 27))


_PAIRES = {}


def remplir_lignes(a, m):
    """Bouche les pixels masqués ligne par ligne avec des pixels non masqués de la même ligne (fond à stries)."""
    rng = np.random.default_rng(1)
    for y in range(a.shape[0]):
        libres = np.where(~m[y])[0]
        trous = np.where(m[y])[0]
        if len(trous) and len(libres):
            a[y, trous, :3] = a[y, rng.choice(libres, len(trous)), :3]
    return a


def termine_paire(gauche, droite):
    import pvr, cv2
    lg = pvr.decoder(open(f'/home/claude/tex/brut/{gauche}.bin', 'rb').read())[0]
    ld = pvr.decoder(open(f'/home/claude/tex/brut/{droite}.bin', 'rb').read())[0]
    tout = Image.new('RGBA', (512, 256)); tout.paste(lg, (0, 0)); tout.paste(ld, (256, 0))
    a = np.array(tout).astype(int)
    txt = (a[..., 2] - a[..., 0] > 18) | (a[..., :3].min(-1) > 165)
    txt[:, :] &= True
    m = cv2.dilate(txt.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    b = np.array(tout)
    frac = m.mean(1)
    propres = [y for y in range(256) if frac[y] < 0.12]
    rng = np.random.default_rng(3)
    for y in range(256):
        if frac[y] >= 0.12 or (12 < y < 244 and frac[max(0, y - 6):y + 7].max() >= 0.12):
            src = rng.choice(propres)
            b[y, :, :3] = b[src, :, :3]
    img = Image.fromarray(b, 'RGBA')
    from retouche import rendu
    c = rendu('DÉVELOPPEMENT\nANNULÉ', 'heros_cn_b', 90, remplissage=(255, 255, 255), contour=(30, 60, 235), ep=5,
              interligne=1.0)
    # halo bleu
    halo = c.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(4))
    placer(img, halo, (24, 34, 488, 222)); placer(img, c, (24, 34, 488, 222))
    return img.crop((0, 0, 256, 256)), img.crop((256, 0, 512, 256))


@recette('_SIM_110', '_SIM_111', '_SIMEVT_035', '_SIMEVT_036')
def dev_termine(o, nom=None):
    paire = ('_SIM_110', '_SIM_111') if nom.startswith('_SIM_') else ('_SIMEVT_035', '_SIMEVT_036')
    if paire not in _PAIRES:
        _PAIRES[paire] = termine_paire(*paire)
    return _PAIRES[paire][paire.index(nom)]


# ---------- écran d'état (_VIEW) ----------
def test_clair(s):
    s = s.astype(int)
    return (s[..., :3].max(-1) > 105) & (s[..., :3].min(-1) > 45)


GRIS_DIN = dict(remplissage=(205, 205, 220), contour=(10, 20, 50), ep=1)


@recette('_VIEW_003')
def view_003(o, nom=None):
    return relabel(o, [((20, 9, 168, 51), (22, 11, 166, 49), 'ÉTAT DU\nDÉVELOPPEMENT', 'heros_cn_b',
                        dict(remplissage=(255, 255, 255), interligne=0.9), 'c')], test=test_clair, aplat=True, dilat=1)


@recette('_VIEW_004')
def view_004(o, nom=None):
    return relabel(o, [((32, 66, 200, 92), (35, 70, 196, 88), 'DÉP. MENSUELLES', 'carlito_b',
                        dict(remplissage=(255, 190, 0), contour=(120, 30, 0), ep=1), 'g')], aplat=True, dilat=1)


@recette('_VIEW_036')
def view_036(o, nom=None):
    return relabel(o, [((68, 27, 186, 58), (72, 30, 182, 55), 'MARCHÉ', 'fira_b',
                        dict(remplissage=((255, 170, 40), (240, 110, 0)), contour=(90, 30, 0), ep=1), 'c')], aplat=True)


@recette('_VIEW_037')
def view_037(o, nom=None):
    return relabel(o, [((3, 17, 100, 46), (5, 18, 96, 45), 'ARGENT DE\nPOCHE', 'fira_b',
                        dict(remplissage=(200, 200, 210), interligne=0.9), 'g')], test=test_clair, aplat=True, dilat=2)


@recette('_VIEW_039')
def view_039(o, nom=None):
    L = [((4, 48, 240, 77), (8, 51, 236, 74), 'EXP. DE DÉVELOPPEMENT', 'g'),
         ((50, 83, 256, 112), (58, 86, 252, 109), '(AU NIVEAU SUIVANT', 'g'),
         ((236, 25, 256, 46), (0, 0, 1, 1), '', 'g')]
    return relabel(o, [(be, bt, t, 'fira_b', GRIS_DIN, al) for be, bt, t, al in L], test=test_clair, aplat=True, dilat=2)


@recette('_VIEW_040')
def view_040(o, nom=None):
    return relabel(o, [((0, 28, 50, 47), (4, 27, 48, 45), 'Niv.', 'fira_b', GRIS_DIN, 'g')], test=test_clair, aplat=True, dilat=2)


@recette('_VIEW_041')
def view_041(o, nom=None):
    mots = ['FORCE', 'RÊVES', 'PASSION', 'VITESSE', 'INTELLIGENCE', 'CHARISME']
    items = []
    for k, m in enumerate(mots):
        y = int(39 + k * 30.5)
        items.append(((12, y - 3, 240, y + 25), (16, y, 236, y + 22), m, 'fira_b', GRIS_DIN, 'g'))
    return relabel(o, items, test=test_clair, aplat=True, dilat=2)


@recette('_VIEW_042')
def view_042(o, nom=None):
    L = [((4, 16, 240, 42), (8, 19, 236, 39), "PUISSANCE D'ATTAQUE"),
         ((4, 78, 240, 104), (8, 81, 236, 101), 'PUISSANCE DE DÉFENSE')]
    return relabel(o, [(be, bt, t, 'fira_b', GRIS_DIN, 'g') for be, bt, t in L], test=test_clair, aplat=True)


GROS_BLANC = dict(remplissage=(255, 255, 255), contour=(0, 0, 0), ep=2, ombre=(0, 0, 0), decal_ombre=(2, 2))


def test_blanc_noir(s):
    return np.ones(s.shape[:2], bool)


@recette('_VIEW_046')
def view_046(o, nom=None):
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    c = ajuster('DÉLAI', 'fira_black', (0, 0, 1, 27), **GROS_BLANC)
    placer(img, c, (4, 0, 124, 28))
    c = ajuster('ANS', 'heros_cn_b', (0, 0, 1, 23), **GROS_BLANC)
    return placer(img, c, (36, 37, 70, 61))


@recette('_VIEW_047')
def view_047(o, nom=None):
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    c = ajuster('MOIS', 'heros_cn_b', (0, 0, 1, 23), **GROS_BLANC)
    return placer(img, c, (3, 37, 61, 61), align='g')


@recette('_VIEW_054')
def view_054(o, nom=None):
    a = np.array(o).astype(int)
    # on garde le cadre blanc (bord) : on efface l'intérieur
    out = np.array(o)
    out[8:64, 9:128] = 0
    img = Image.fromarray(out, 'RGBA')
    for t, b in [('PART DE', (12, 9, 126, 35)), ('MARCHÉ', (12, 39, 126, 63))]:
        c = ajuster(t, 'fira_black', (0, 0, 1, b[3] - b[1]), **GROS_BLANC)
        placer(img, c, b, align='g')
    return img


@recette('_VIEW_055')
def view_055(o, nom=None):
    out = np.array(o)
    out[8:64, 0:44] = 0
    return Image.fromarray(out, 'RGBA')


@recette('_VIEW_093')
def view_093(o, nom=None):
    vert = lambda s: (s[..., 1].astype(int) > 150) & (s[..., 0].astype(int) < 200)
    return relabel(o, [((8, 0, 100, 30), (12, 2, 96, 26), 'ÉTAT', 'carlito_b', dict(remplissage=(130, 240, 130)), 'g')],
                   test=vert, aplat=True)


# ---------- placement du personnel : panneaux ----------
@recette('_ZASHIKI_021')
def z21(o, nom=None):
    from retouche import rendu
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    b = bbox_alpha(o)
    c = rendu('PLACE\nLIBRE', 'crimson_b', 64, remplissage=(250, 250, 250), contour=(110, 110, 110), ep=2, interligne=0.85)
    return placer(img, c, (b[0] - 6, b[1], b[2] + 6, b[3]))


def panneau_noir(o, lignes):
    a = np.array(o)
    zone = a[32:224]
    zone[(zone[..., 3] > 0)] = [0, 0, 0, 255]
    img = Image.fromarray(a, 'RGBA')
    from retouche import rendu
    for t, taille, coul, y0, y1 in lignes:
        c = rendu(t, 'crimson_b', taille, remplissage=coul, interligne=0.9)
        placer(img, c, (6, y0, 250, y1), max_echelle=1.0)
    return img


@recette('_ZASHIKI_022')
def z22(o, nom=None):
    return panneau_noir(o, [('Choisissez le membre\nà déplacer.', 30, (175, 175, 175), 70, 136),
                            ('(Gâchette L : choisir dans la liste)\n(Bouton Y : retour à la liste)', 17, (235, 235, 235), 168, 208)])


@recette('_ZASHIKI_023')
def z23(o, nom=None):
    return panneau_noir(o, [('Choisissez où placer\nce membre.', 30, (175, 175, 175), 66, 126),
                            ('(Impossible de choisir cet emplacement)', 17, (175, 175, 175), 155, 177)])


ETIQ_V = {'_MOVE_037': 'RÉUNIR', '_MOVE_038': 'FOUILLE', '_MOVE_039': 'EN DEV'}


@recette(*ETIQ_V)
def move_vertical(o, nom=None):
    a = np.array(o).astype(int)
    noir = (a[..., :3].sum(-1) < 200) & (a[..., 3] > 0)
    # fond pastel de l'étiquette : couleur dominante
    fond = tuple(int(v) for v in np.median(a[40:90, 8:24, :3].reshape(-1, 3), 0))
    out = np.array(o)
    zone = out[30:100, 4:28]
    m = (zone[..., :3].astype(int).sum(-1) < 600) & (zone[..., 3] > 0)
    zone[m, :3] = fond
    img = Image.fromarray(out, 'RGBA')
    from retouche import rendu
    lettres = [c for c in ETIQ_V[nom] if c != ' ']
    n = len(ETIQ_V[nom])
    pas = min(11.0, 68 / n)
    y = 30 + (70 - pas * n) / 2
    for ch in ETIQ_V[nom]:
        if ch != ' ':
            c = rendu(ch, 'crimson_b', 12, remplissage=(20, 20, 20))
            img.alpha_composite(c, (int(16 - c.width / 2), int(y + (pas - c.height) / 2)))
        y += pas
    return img


@recette('_OPTION_002')
def option_002(o, nom=None):
    a = np.array(o)
    vert = tuple(int(v) for v in np.median(a[22:42, 135:145, :3].reshape(-1, 3), 0))
    # zone intérieure de la barre entre les deux disques
    zone = a[14:50, 128:378]
    jaune = (zone[..., 0].astype(int) > 120) & (zone[..., 2].astype(int) < 100) & (zone[..., 1].astype(int) > 100)
    sombre = zone[..., :3].astype(int).sum(-1) < 120
    import cv2
    m = cv2.dilate((jaune | sombre).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    m[:2] = m[-2:] = False
    zone[m, :3] = vert
    img = Image.fromarray(a, 'RGBA')
    c = ajuster('OPTIONS', 'adventor', (0, 0, 1, 26), remplissage=((255, 250, 90), (240, 200, 0)), contour=(30, 40, 0), ep=2)
    return placer(img, c, (140, 15, 366, 49))


@recette('_MOVIE_000')
def movie_000(o, nom=None):
    a = np.array(o)
    zone = a[12:118, 3:125]
    zone[..., :3] = 255
    img = Image.fromarray(a, 'RGBA')
    c = ajuster('<Notre devise>', 'carlito_b', (0, 0, 1, 7), remplissage=(0, 0, 0))
    placer(img, c, (30, 26, 98, 33))
    c = ajuster("Créer,\nc'est vivre !", 'carlito_b', (0, 0, 1, 40), remplissage=(0, 0, 0), interligne=0.95)
    return placer(img, c, (10, 54, 118, 96))


# ---------- mini-jeux (_MG1/_MG2) ----------
BOUTONS_MG = {'_MG1_006': ('QUITTER', 0), '_MG1_007': ('QUITTER', 1), '_MG1_008': ('JOUER', 0), '_MG1_009': ('JOUER', 1),
              '_MG2_033': ('QUITTER', 0), '_MG2_034': ('QUITTER', 1), '_MG2_037': ('JOUER', 0), '_MG2_038': ('JOUER', 1)}


@recette(*BOUTONS_MG)
def bouton_mg(o, nom=None):
    t, actif = BOUTONS_MG[nom]
    a = np.array(o)
    import cv2
    ref = np.zeros_like(a[..., :3]).astype(int)
    m = np.zeros(a.shape[:2], np.uint8)
    for x in range(40, 216):
        haut = np.median(a[16:19, x, :3].astype(int), 0); bas = np.median(a[45:48, x, :3].astype(int), 0)
        vert = lambda c: c[1] > 80 and c[1] > c[0] + 30 and c[1] > c[2] + 30
        if a[17, x, 3] > 0 and vert(haut) and vert(bas):
            for y in range(19, 45):
                f_ = (y - 17) / 29
                ref[y, x] = haut * (1 - f_) + bas * f_
            m[19:45, x] = (np.abs(a[19:45, x, :3].astype(int) - ref[19:45, x]).sum(-1) > 45)
    # ne garder que le bloc de texte central (pas les bords des embouts)
    cols = np.where(m[22:42].sum(0) >= 2)[0]
    if len(cols):
        cc = cols[(cols > 70) & (cols < 186)]
        x0, x1 = (cc.min() - 4, cc.max() + 5) if len(cc) else (0, 0)
        m[:, :x0] = 0; m[:, x1:] = 0
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0
    a[m, :3] = ref[m]
    img = Image.fromarray(a, 'RGBA')
    st = dict(remplissage=(160, 255, 150), contour=(0, 40, 0), ep=1) if actif else \
        dict(remplissage=(40, 110, 0), contour=(0, 25, 0), ep=1)
    c = ajuster(t, 'anton', (0, 0, 1, 24), **st)
    return placer(img, c, (70, 18, 186, 44))


@recette('_MG2_001')
def mg2_001(o, nom=None):
    return etiquette(o, 'BONUS TEMPS !', 'heros_cn_b', (130, 245, 170), (0, 70, 60), 2, boite=(2, 4, 254, 60))


@recette('_MG2_040')
def mg2_040(o, nom=None):
    from retouche import rendu
    img = Image.new('RGBA', o.size, (0, 0, 0, 0))
    c = rendu('BONUS PARFAIT !!', 'heros_cn_b', 60, remplissage=((255, 240, 80), (255, 200, 30)), contour=(200, 40, 0), ep=3)
    w, h = c.size; sh = 0.15
    c = c.transform((int(w + h * sh), h), Image.AFFINE, (1, sh, -h * sh, 0, 1, 0), Image.BICUBIC)
    return placer(img, c, (2, 4, 254, 60))


PIXELS = {'_MG2_041': 'CLASSEMENT TOP 3', '_MG2_042': '1ER', '_MG2_043': '2E', '_MG2_044': '3E'}


@recette(*PIXELS)
def mg_pixel(o, nom=None):
    a = np.array(o)
    fond = tuple(int(v) for v in a[1, 1, :4])
    img = Image.new('RGBA', o.size, fond)
    c = ajuster(PIXELS[nom], 'archivo', (0, 0, 1, 13), remplissage=(255, 255, 255))
    return placer(img, c, (2, 1, o.size[0] - 2, 15))


@recette('_MG1_013')
def mg1_013(o, nom=None):
    a = np.array(o).astype(int)
    out = np.array(o)
    texte = (a[..., 1] > 150) & (a[..., 0] < 120) & (np.arange(a.shape[0])[:, None] < 30)
    sombre = (a[..., :3].sum(-1) < 160) & (a[..., 3] > 0) & (np.arange(a.shape[0])[:, None] < 30)
    import cv2
    m = cv2.dilate((texte | sombre).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    m[30:] = False
    # l'anneau bleu commence plus bas : on ne touche qu'au texte en haut
    out[m] = 0
    img = Image.fromarray(out, 'RGBA')
    c = ajuster('MANCHE', 'heros_cn_b', (0, 0, 1, 24), remplissage=((80, 255, 255), (0, 200, 230)), contour=(0, 60, 120), ep=1)
    return placer(img, c, (18, 2, 112, 28))


# ---------- objets (_ITEM) avec texte incliné ----------
def item_txt(o, boite, test, texte, pol, angle, cible, rayon=4, dilat=2, **st):
    import cv2
    a = np.array(o)
    x0, y0, x1, y1 = boite
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = test(a[y0:y1, x0:x1].astype(int)).astype(np.uint8) * 255
    if dilat:
        m = cv2.dilate(m, np.ones((2 * dilat + 1, 2 * dilat + 1), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, rayon, cv2.INPAINT_TELEA)
    img = Image.fromarray(a, 'RGBA')
    from retouche import rendu
    c = rendu(texte, pol, 48, **st)
    c = c.rotate(angle, expand=True, resample=Image.BICUBIC)
    return placer(img, c, cible)


@recette('_ITEM_021')
def item_021(o, nom=None):
    return item_txt(o, (5, 12, 125, 76), lambda s: (s[..., 1] < 68) & (s[..., 0] > 80), 
                    'PAIN DU\nGÉNIE', 'fira_black', 4, (14, 22, 118, 70), dilat=1,
                    remplissage=(190, 30, 0), contour=(110, 15, 0), ep=2, interligne=0.85)


@recette('_ITEM_025')
def item_025(o, nom=None):
    return item_txt(o, (30, 45, 100, 122), lambda s: (s[..., 0] > 200) & (s[..., 1] < 80),
                    'GOUTTE\nDAMITIÉ'.replace('DAMITIÉ', "D'AMITIÉ"), 'comic', -10, (32, 50, 98, 118),
                    remplissage=(255, 200, 210), contour=(240, 0, 40), ep=2, interligne=0.85)


@recette('_ITEM_045')
def item_045(o, nom=None):
    return item_txt(o, (14, 30, 120, 100), lambda s: (s[..., 2] < 200) & (s[..., :3].min(-1) > 150) | (s[..., :3].sum(-1) < 200),
                    'CARTE\nPOPULAIRE', 'fira_black', 17, (16, 22, 122, 98),
                    remplissage=(255, 250, 220), contour=(20, 50, 110), ep=2, interligne=0.85)


@recette('_ITEM_046')
def item_046(o, nom=None):
    return item_txt(o, (30, 40, 100, 100), lambda s: (s[..., 2] > s[..., 0] + 30),
                    'CARTE\nÉLITE', 'fira_black', 15, (28, 36, 104, 102),
                    remplissage=(90, 170, 255), contour=(30, 80, 170), ep=2, interligne=0.85)


@recette('_ITEM_055')
def item_055(o, nom=None):
    img = Image.new('RGBA', o.size, (255, 255, 255, 255))
    from retouche import rendu
    c = rendu('PRO\nJET', 'comic', 80, remplissage=(0, 0, 0), gras=3, interligne=0.95)
    return placer(img, c, (4, 4, 124, 124))


@recette('_ITEM_027')
def item_027(o, nom=None):
    return item_txt(o, (20, 30, 128, 80), lambda s: s[..., :3].sum(-1) < 250,
                    'ONSEN', 'fira_black', 11, (26, 38, 120, 76),
                    remplissage=(20, 40, 60), interligne=0.85)


@recette('_ITEM_019')
def item_019(o, nom=None):
    return item_txt(o, (40, 34, 105, 90), lambda s: ((s[..., 0] > 180) & (s[..., 1] > 150) & (s[..., 2] < 100)) |
                    (s[..., :3].sum(-1) < 200) | ((s[..., 1] > 120) & (s[..., 0] < 100)),
                    'TICKET\nREPAS', 'fira_black', 8, (36, 34, 108, 90),
                    remplissage=((255, 230, 60), (240, 160, 0)), contour=(30, 30, 30), ep=2, interligne=0.85)


@recette('_ITEM_015')
def item_015(o, nom=None):
    return item_txt(o, (25, 15, 120, 95), lambda s: s[..., :3].sum(-1) < 240,
                    'Mochi\ncérébral', 'carlito_b', 33, (30, 12, 118, 92),
                    remplissage=(25, 25, 25), interligne=0.85)


@recette('_ITEM_028')
def item_028(o, nom=None):
    return item_txt(o, (18, 45, 112, 90), lambda s: (s[..., :3].sum(-1) < 220) | ((s[..., 0] > 200) & (s[..., 1] < 80)),
                    'Aloha !\nBienvenue\nà HAWAÏ', 'fira_black', 8, (22, 44, 110, 92),
                    remplissage=(25, 25, 25), interligne=0.85)


@recette('_ITEM_051')
def item_051(o, nom=None):
    import cv2
    a = np.array(o)
    img = item_txt(o, (20, 18, 115, 98), lambda s: (s[..., :3].sum(-1) < 160) | ((s[..., 0] > 200) & (s[..., 1] > 180) & (s[..., 2] < 90)),
                   'LÉGENDE\ndu\nMOE', 'fira_black', -6, (24, 20, 110, 96),
                   remplissage=((255, 240, 90), (240, 160, 0)), contour=(20, 20, 20), ep=2, interligne=0.85)
    return img


@recette('_ITEM_004')
def item_004(o, nom=None):
    return item_txt(o, (18, 8, 112, 120), lambda s: s[..., :3].sum(-1) < 260,
                    'BÂTON SPIRITUEL', 'crimson_b', 62, (22, 10, 110, 120), dilat=1,
                    remplissage=(40, 25, 10))


# ---------- illustrations d'événements (_SIMEVT) ----------
def inpaint_masque(o, boite, test, dilat=2, rayon=5):
    import cv2
    a = np.array(o)
    x0, y0, x1, y1 = boite
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = test(a[y0:y1, x0:x1].astype(int)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((2 * dilat + 1, 2 * dilat + 1), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, rayon, cv2.INPAINT_TELEA)
    return Image.fromarray(a, 'RGBA')


def cisaille(c, sh=0.2):
    w, h = c.size
    return c.transform((int(w + h * sh), h), Image.AFFINE, (1, sh, -h * sh, 0, 1, 0), Image.BICUBIC)


@recette('_SIMEVT_005')
def ev_005(o, nom=None):
    import cv2
    a = np.array(o)
    x0, y0, x1, y1 = 14, 18, 90, 160
    z = a[y0:y1, x0:x1, :3].astype(int)
    blanc = (z.sum(-1) > 650).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(blanc)
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    pts = np.argwhere(lab == k)[:, ::-1].astype(np.int32)
    hull = cv2.convexHull(pts)
    interieur = np.zeros(blanc.shape, np.uint8); cv2.fillConvexPoly(interieur, hull, 1)
    interieur = cv2.erode(interieur, np.ones((5, 5), np.uint8)) > 0
    zone = a[y0:y1, x0:x1]
    zone[interieur, :3] = 255
    img = Image.fromarray(a, 'RGBA')
    ys, xs = np.where(interieur)
    bx = (x0 + xs.min() + 4, y0 + ys.min() + 10, x0 + xs.max() - 3, y0 + ys.max() - 10)
    c = ajuster('ET SI\nTU\nBOSSAIS\nPOUR\nNOUS ?', 'fira_black', (0, 0, 1, bx[3] - bx[1]), remplissage=(10, 10, 10), interligne=0.9)
    return placer(img, c, bx)


@recette('_SIMEVT_006')
def ev_006(o, nom=None):
    img = inpaint_masque(o, (16, 150, 240, 235), lambda s: (s[..., 0] > 180) & (s[..., 1] < 90) | (s[..., :3].min(-1) > 235), dilat=2)
    from retouche import rendu
    c = rendu('Mariage !', 'heros_cn_b', 70, remplissage=(230, 30, 40), contour=(255, 255, 255), ep=3)
    return placer(img, c, (18, 152, 238, 232))


@recette('_SIMEVT_007')
def ev_007(o, nom=None):
    img = inpaint_masque(o, (8, 140, 248, 235), lambda s: ((s[..., 2] > 120) & (s[..., 0] < 120)) | ((s[..., 0] > 150) & (s[..., 1] < 80)) |
                         (s[..., :3].sum(-1) < 120), dilat=1)
    from retouche import rendu
    c = rendu('CŒUR BRISÉ', 'fira_black', 60, remplissage=((240, 60, 80), (40, 40, 200)), contour=(10, 10, 40), ep=2)
    return placer(img, c, (10, 148, 246, 228))


@recette('_SIMEVT_003')
def ev_003(o, nom=None):
    a = np.array(o)
    # zones de texte sur fond noir
    for (x0, y0, x1, y1) in [(8, 8, 180, 40), (8, 40, 42, 140), (140, 46, 238, 72), (205, 120, 240, 245)]:
        z = a[y0:y1, x0:x1]
        zi = z[..., :3].astype(int)
        texte = (zi.min(-1) > 70) | ((zi[..., 0] > 110) & (zi[..., 1] < 90))
        import cv2
        texte = cv2.dilate(texte.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        z[texte, :3] = 0
    img = Image.fromarray(a, 'RGBA')
    from retouche import rendu
    rouge, blanc = (220, 20, 20), (255, 255, 255)
    # E rouge partagé
    e = rendu('E', 'liberation_serif_b', 34, remplissage=rouge)
    img.alpha_composite(e, (11, 12))
    c = rendu('CHEC', 'liberation_serif_b', 30, remplissage=blanc)
    img.alpha_composite(c, (11 + e.width + 2, 14))
    y = 12 + e.height + 6
    for ch in 'FFROI':
        c = rendu(ch, 'liberation_serif_b', 26, remplissage=blanc)
        img.alpha_composite(c, (int(11 + (e.width - c.width) / 2), y)); y += c.height + 5
    c = rendu('DOUTE', 'liberation_serif_b', 15, remplissage=blanc)
    img.alpha_composite(c, (150, 52))
    y = 124
    for ch in 'DÉSESPOIR':
        c = rendu(ch, 'liberation_serif_b', 12, remplissage=blanc)
        img.alpha_composite(c, (int(222 - c.width / 2), y)); y += 13
    return img


@recette('_SIMEVT_010')
def ev_010(o, nom=None):
    img = inpaint_masque(o, (146, 50, 250, 175), lambda s: (s[..., 0] - s[..., 2] > 60) | (s[..., :3].sum(-1) < 200), dilat=2)
    from retouche import rendu
    c = rendu("JE SUIS\nAU TOP\nDE MA\nFORME !", 'fira_black', 40, remplissage=((240, 30, 20), (230, 150, 0)),
              contour=(255, 255, 255), ep=2, interligne=0.85)
    return placer(img, c, (150, 54, 248, 172))


@recette('_SIMEVT_015')
def ev_015(o, nom=None):
    img = inpaint_masque(o, (12, 18, 80, 135), lambda s: (s[..., :3].min(-1) > 170) | (s[..., :3].sum(-1) < 150), dilat=2)
    from retouche import rendu
    c = rendu("On ne\npeut pas\ncontinuer\ncomme ça !", 'comic', 34, remplissage=(250, 250, 240), contour=(40, 20, 0), ep=1, interligne=0.85)
    c = cisaille(c, 0.15)
    return placer(img, c, (12, 20, 84, 134))


@recette('_SIMEVT_025')
def ev_025(o, nom=None):
    a = np.array(o)
    zone = a[12:244, 12:244]
    zone[..., :3] = 255
    img = Image.fromarray(a, 'RGBA')
    from retouche import rendu
    c = rendu("Au plaisir\nde vous\nrevoir.", 'comic', 52, remplissage=(10, 10, 10), interligne=1.0)
    c = cisaille(c, 0.18)
    placer(img, c, (16, 16, 240, 190))
    c = cisaille(rendu('– Le personnel', 'comic', 26, remplissage=(10, 10, 10)), 0.18)
    return placer(img, c, (110, 200, 240, 236))


TITRE_VERSION = 'PATCH FR v2.7 by nnnns75'


@recette('_TITLE_001')
def title_001(o, nom=None):
    """« ENGLISH v1.0 » -> « PATCH FRANÇAIS by nnnns75 » (écran titre)."""
    from retouche import rendu
    a = np.array(o)
    rng = np.random.default_rng(5)
    voisins = np.r_[215:262, 378:425]
    for y in range(449, 466):
        a[y, 262:378, :3] = a[y, rng.choice(voisins, 116), :3]
    img = Image.fromarray(a, 'RGBA')
    c = rendu(TITRE_VERSION, 'adventor', 12, remplissage=(18, 24, 40),
              contour=(175, 190, 205), ep=1, espacement=2)
    c = c.resize((int(c.width * 1.18), c.height), Image.LANCZOS)   # police étirée comme « ENGLISH v1.0 »
    return placer(img, c, (190, 450, 446, 465))


# ---------- boutons hexagonaux (combat, statut) : texte effacé ligne par ligne puis réécrit ----------
HEX = {
    '_BATTLE_000': 'Fuir', '_BATTLE_001': 'Fuir', '_BATTLE_002': 'Bluff', '_BATTLE_003': 'Bluff',
    '_BATTLE_007': 'Objet', '_BATTLE_008': 'Objet', '_BATTLE_009': 'Narguer', '_BATTLE_010': 'Narguer',
    '_STATUS_000': 'Jeter', '_STATUS_001': 'Jeter', '_STATUS_002': 'Équiper', '_STATUS_003': 'Équiper',
    '_STATUS_004': 'Bluffs', '_STATUS_005': 'Bluffs', '_STATUS_006': 'Objets', '_STATUS_007': 'Objets',
    '_STATUS_029': 'Retirer', '_STATUS_030': 'Retirer', '_STATUS_032': 'Équipe', '_STATUS_033': 'Équipe',
    '_STATUS_034': 'Repos', '_STATUS_035': 'Repos', '_STATUS_036': 'Utiliser', '_STATUS_037': 'Utiliser',
}


_HEX_PROPRE = {}


def _hex_etat(nom):
    a = np.array(Image.open(f'/home/claude/tex/png/{nom}.png').convert('RGBA')).astype(int)
    c = a[32, 40:90, :3].mean(0)
    return 'sel' if c[1] > c[2] else 'nor'   # fond vert-turquoise = sélectionné


def _hex_propre(etat, nom):
    """Bouton sans texte : chaque ligne de l'intérieur de l'hexagone reçoit la couleur prise juste à
    l'intérieur du bord gauche (dégradé vertical, le texte n'atteint jamais le bord)."""
    import pvr
    o, _ = pvr.decoder(open(f'/home/claude/tex/brut/{nom}.bin', 'rb').read())
    a = np.array(o.convert('RGBA')).astype(int)
    H, W = a.shape[:2]
    def interieur(p):
        r, g, b, al = p
        if al < 200:
            return False
        return (b > r + 60) if etat == 'nor' else (g > r + 40 and b > r + 20)
    for y in range(H):
        l = next((x for x in range(W // 2) if interieur(a[y, x])), None)
        r = next((x for x in range(W - 1, W // 2, -1) if interieur(a[y, x])), None)
        if l is None or r is None or r - l < 10:
            continue
        cg, cd = a[y, l + 2, :3].copy(), a[y, r - 2, :3].copy()
        for x in range(l, r + 1):
            t = (x - l) / max(1, r - l)
            a[y, x, :3] = cg * (1 - t) + cd * t
    return a


@recette(*HEX)
def hexagone(o, nom=None):
    from retouche import ajuster, placer
    etat = _hex_etat(nom)
    donneur = {('_BATTLE', 'nor'): '_BATTLE_000', ('_BATTLE', 'sel'): '_BATTLE_001',
               ('_STATUS', 'nor'): '_STATUS_036', ('_STATUS', 'sel'): '_STATUS_037'}[(nom.rsplit('_', 1)[0], etat)]
    a = _hex_propre(etat, donneur).astype(np.uint8)
    img = Image.fromarray(a, 'RGBA')
    if etat == 'sel':
        remp, cont = (255, 238, 0), (240, 20, 0)
    else:
        remp, cont = (190, 190, 206), (0, 0, 0)
    c = ajuster(HEX[nom], 'carlito', (30, 20, 98, 43), remplissage=remp, contour=cont, ep=1)
    return placer(img, c, (30, 20, 98, 43))


def _remplir_lignes(a, x0, x1, y0, y1, xs=None):
    """Chaque ligne y0..y1 de x0..x1 prend la couleur de la colonne xs (fond en dégradé vertical)."""
    xs = x0 if xs is None else xs
    for y in range(y0, y1):
        a[y, x0:x1] = a[y, xs]
    return a


@recette('_NEGO_016')
def nego_016(o, nom=None):
    from retouche import ajuster, placer
    a = np.array(o.convert('RGBA'))
    a = _remplir_lignes(a, 21, 107, 10, 32, xs=20)
    img = Image.fromarray(a, 'RGBA')
    c = ajuster('AFFINITÉ', 'carlito_b', (22, 12, 106, 29), remplissage=((255, 200, 60), (240, 140, 20)),
                contour=(60, 10, 0), ep=1)
    return placer(img, c, (22, 12, 106, 29))


@recette('_NEGO_018')
def nego_018(o, nom=None):
    from retouche import ajuster, placer
    a = np.array(o.convert('RGBA'))
    a = _remplir_lignes(a, 13, 116, 50, 82, xs=12)
    img = Image.fromarray(a, 'RGBA')
    c = ajuster('TEMPS', 'carlito', (15, 54, 113, 74), remplissage=(250, 245, 160), contour=(40, 10, 0), ep=1)
    return placer(img, c, (15, 54, 113, 74))


@recette('_NEGO_020')
def nego_020(o, nom=None):
    from retouche import ajuster, placer
    a = np.array(o.convert('RGBA'))
    for y0 in (47, 165):
        a[y0:y0 + 32, 40:130] = 0
    img = Image.fromarray(a, 'RGBA')
    st = dict(remplissage=(250, 245, 150), contour=(90, 30, 0), ep=2)
    for t, b in [('ÉNERGIE', (42, 50, 128, 75)), ('COOPÉRATION', (42, 170, 128, 195))]:
        c = ajuster(t, 'heros_cn_b', b, **st)
        placer(img, c, b, align='g')
    return img


# ---------- écran de statut (_STATUS) : libellés ----------
LILAS = (172, 172, 200)
ORANGE_ST = ((255, 190, 40), (255, 120, 0))


def _relib(o, items):
    from retouche import ajuster, placer
    a = np.array(o.convert('RGBA'))
    for (x0, y0, x1, y1), xs, *_ in items:
        for y in range(y0, y1):
            a[y, x0:x1] = a[y, xs]
    img = Image.fromarray(a, 'RGBA')
    for (x0, y0, x1, y1), xs, t, police, st, boite, align in items:
        c = ajuster(t, police, boite, **st)
        placer(img, c, boite, align=align)
    return img


ST_L = dict(remplissage=(212, 212, 232), contour=(0, 20, 45), ep=1)
ST_O = dict(remplissage=ORANGE_ST, contour=(90, 20, 0), ep=1)


@recette('_STATUS_022')
def status_022(o, nom=None):
    lignes = [('FORCE', 41), ('RÊVES', 72), ('PASSION', 104), ('VITESSE', 134), ('INTEL.', 164), ('CHARISME', 195)]
    return _relib(o, [((14, y - 3, 150, y + 21), 160, t, 'carlito_b', ST_L, (17, y, 147, y + 18), 'g') for t, y in lignes])


@recette('_STATUS_025')
def status_025(o, nom=None):
    return _relib(o, [((6, 18, 198, 40), 4, "FORCE D'ATTAQUE", 'carlito_b', ST_L, (9, 18, 191, 37), 'g'),
                      ((6, 80, 198, 102), 4, 'FORCE DE DÉFENSE', 'carlito_b', ST_L, (9, 83, 191, 99), 'g')])


@recette('_STATUS_020')
def status_020(o, nom=None):
    return _relib(o, [((6, 49, 236, 74), 3, 'EXP. DE DÉVELOPPEMENT', 'carlito_b', ST_L, (9, 52, 232, 71), 'g'),
                      ((69, 85, 250, 110), 252, 'NIVEAU SUIVANT', 'carlito_b', ST_L, (72, 88, 246, 107), 'g')])


@recette('_STATUS_009')
def status_009(o, nom=None):
    from retouche import ajuster, placer
    img = _relib(o, [((3, 15, 75, 49), 78, '', 'carlito_b', ST_L, (6, 18, 70, 31), 'g')])
    st = dict(remplissage=(57, 164, 189))
    for t, b in [('ARGENT', (6, 18, 70, 31)), ('DE POCHE', (6, 33, 70, 46))]:
        placer(img, ajuster(t, 'carlito', b, **st), b, align='g')
    return img


@recette('_STATUS_011')
def status_011(o, nom=None):
    """Libellés orange : on repère le texte (orange + contour brun) et on le bouche par inpainting."""
    import cv2
    from retouche import ajuster, placer
    a = np.array(o.convert('RGBA'))
    rgb = a[..., :3].astype(int)
    orange = (rgb[..., 0] > 150) & (rgb[..., 2] < 90) & (rgb[..., 0] > rgb[..., 1] + 20)
    m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in [(124, 12, 242, 39), (4, 48, 64, 71), (4, 82, 64, 105)]:
        m[y0:y1, x0:x1] = orange[y0:y1, x0:x1]
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    rgbu = cv2.inpaint(a[..., :3].copy(), m, 4, cv2.INPAINT_TELEA)
    a[..., :3] = np.where(m[..., None] > 0, rgbu, a[..., :3])
    img = Image.fromarray(a, 'RGBA')
    for t, b, al in [('ÉQUIPÉ', (130, 13, 238, 36), 'd'), ('ARME', (7, 51, 61, 68), 'g'), ('TENUE', (7, 85, 61, 102), 'g')]:
        placer(img, ajuster(t, 'archivo', b, **ST_O), b, align=al)
    return img
