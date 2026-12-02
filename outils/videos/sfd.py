"""Démultiplexage / remultiplexage des vidéos Sofdec (.SFD) de SEGAGAGA.

Structure (identique à CRI SFDMUX 1.07) : secteurs de 2048 octets, chacun = en-tête de pack MPEG-1 (12 o)
+ un paquet PES de 2036 o (en-tête 12 o avec bourrage, charge utile 2018 o).
Secteurs 0-1 : en-tête système + bourrage ; secteur 2 : paquet privé 0xBF "SofdecStream" ;
puis audio ADX (0xC0) et vidéo MPEG-1 (0xE0) entrelacés ; dernier secteur : code de fin + 0xFF.
"""
import struct

SECTEUR, CHARGE = 2048, 2018


def lire_ts(b):
    return ((b[0] >> 1) & 7) << 30 | b[1] << 22 | (b[2] >> 1) << 15 | b[3] << 7 | b[4] >> 1


def ecrire_ts(prefixe, t):
    return bytes([prefixe << 4 | ((t >> 30) & 7) << 1 | 1, (t >> 22) & 0xFF, ((t >> 15) & 0x7F) << 1 | 1,
                  (t >> 7) & 0xFF, (t & 0x7F) << 1 | 1])


def demux(d):
    """Renvoie (secteurs_entete[3], paquets_audio[(pts|None, charge)], flux_video bytes, paquets_video_orig)."""
    entete = [d[k * SECTEUR:(k + 1) * SECTEUR] for k in range(3)]
    audio, video = [], bytearray()
    pos = 3 * SECTEUR
    while pos + SECTEUR <= len(d):
        s = d[pos:pos + SECTEUR]; pos += SECTEUR
        if s[12:16] == b'\0\0\1\xb9' or s[:4] == b'\0\0\1\xb9':
            break
        assert s[:4] == b'\0\0\1\xba', hex(pos)
        sid = s[15]; L = struct.unpack('>H', s[16:18])[0]
        j = 18
        while s[j] == 0xFF:
            j += 1
        if s[j] & 0xC0 == 0x40:
            j += 2
        pts = None
        if s[j] & 0xF0 == 0x30:
            pts = lire_ts(s[j:j + 5]); j += 10
        elif s[j] & 0xF0 == 0x20:
            pts = lire_ts(s[j:j + 5]); j += 5
        else:
            j += 1
        charge = s[j:18 + L]
        if sid == 0xC0:
            audio.append((pts, bytes(charge)))
        elif sid == 0xE0:
            video += charge
    return entete, audio, bytes(video)


def images_video(es):
    """Positions des codes d'image (00 00 01 00) et type (1=I, 2=P, 3=B) dans le flux élémentaire."""
    res = []; i = es.find(b'\0\0\1\0')
    while i >= 0:
        res.append((i, (es[i + 5] >> 3) & 7))
        i = es.find(b'\0\0\1\0', i + 4)
    return res


def pes(sid, charge, pts=None, dts=None):
    """Paquet PES MPEG-1 de 2036 octets avec en-tête de 12 octets (bourrage 0xFF), comme SFDMUX."""
    if pts is not None and dts is not None:
        opt = ecrire_ts(3, pts) + ecrire_ts(1, dts)
    elif pts is not None:
        opt = ecrire_ts(2, pts)
    else:
        opt = b'\x0f'
    # std buffer (2 o) comme l'original : 0x40 | ... ; on garde la forme observée
    tete = b'\xff' * (12 - len(opt)) + opt
    corps = tete + charge
    assert len(corps) <= 2030
    corps = corps + b'\xff' * 0 if len(corps) == 2030 else corps
    return b'\0\0\1' + bytes([sid]) + struct.pack('>H', len(corps)) + corps


def pack_entete(scr, mux_rate):
    return (b'\0\0\1\xba' + ecrire_ts(2, scr) +
            bytes([0x80 | (mux_rate >> 15) & 0x7F, (mux_rate >> 7) & 0xFF, (mux_rate & 0x7F) << 1 | 1]))


def remux(entete, audio, es, duree_ms, n_images, decalage_audio=7000, pas=3000):
    """Reconstruit un SFD : audio d'origine + nouveau flux vidéo (sans images B, 30 i/s)."""
    imgs = images_video(es)
    # découpe vidéo en charges de 2018 o ; PTS/DTS sur le paquet où commence une image
    vpaq = []
    k_img = 0
    for p in range(0, len(es), CHARGE):
        bloc = es[p:p + CHARGE]
        # première image qui commence dans ce bloc
        pts = dts = None
        while k_img < len(imgs) and imgs[k_img][0] < p:
            k_img += 1
        if k_img < len(imgs) and imgs[k_img][0] < p + CHARGE:
            pts, dts = pas * k_img, pas * (k_img + 1)
        t = pas * min(k_img, len(imgs) - 1) if imgs else 0
        vpaq.append((t, pts, dts, bloc))
    # entrelacement : avant chaque paquet vidéo de temps t, tous les paquets audio de PTS <= t + avance
    sortie = []
    ia = 0
    apaq = []
    dernier = 0
    for pts, charge in audio:
        if pts is not None:
            dernier = pts
        apaq.append((dernier, pts, charge))
    for t, pts, dts, bloc in vpaq:
        while ia < len(apaq) and apaq[ia][0] <= t + decalage_audio:
            sortie.append(('a', apaq[ia][1], None, apaq[ia][2])); ia += 1
        sortie.append(('v', pts, dts, bloc))
    while ia < len(apaq):
        sortie.append(('a', apaq[ia][1], None, apaq[ia][2])); ia += 1
    n_secteurs = 3 + len(sortie) + 1
    taille = n_secteurs * SECTEUR
    mux_rate = int(taille / (duree_ms / 1000) / 50) + 1
    pas_scr = duree_ms * 90 / n_secteurs
    out = bytearray()
    # en-têtes : on réécrit le SCR / mux_rate des packs et la durée / nb d'images dans l'en-tête Sofdec
    for k, s in enumerate(entete):
        s = bytearray(s)
        s[:12] = pack_entete(int(k * pas_scr) + 2, mux_rate)
        out += s
    # champs de l'en-tête Sofdec (paquet 0xBF du 3e secteur) : durée en ms et nombre d'images
    s2 = 2 * SECTEUR
    struct.pack_into('<I', out, s2 + 0xBC, duree_ms)
    struct.pack_into('<I', out, s2 + 0xC0, n_images)
    out[s2 + 0x19A:s2 + 0x19C] = b'\xff\xff'   # débit vidéo : 0xFFFF comme le patch anglais
    for k, (typ, pts, dts, charge) in enumerate(sortie):
        scr = int((3 + k) * pas_scr) + 2
        p = pes(0xC0 if typ == 'a' else 0xE0, charge, pts, dts)
        sect = pack_entete(scr, mux_rate) + p
        if len(sect) < SECTEUR:
            # dernier paquet vidéo incomplet : on complète par un paquet de bourrage
            reste = SECTEUR - len(sect)
            if reste >= 6:
                sect += b'\0\0\1\xbe' + struct.pack('>H', reste - 6) + b'\xff' * (reste - 6)
            else:
                sect = pack_entete(scr, mux_rate) + pes(0xE0, charge + b'\0' * reste, pts, dts)  # rare
        assert len(sect) == SECTEUR, len(sect)
        out += sect
    out += b'\0\0\1\xb9' + b'\xff' * (SECTEUR - 4)
    return bytes(out)
