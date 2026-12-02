"""Lecture / écriture des textures PVR (Dreamcast) utilisées par SEGAGAGA.

Formats pris en charge : pixels ARGB1555 (0), RGB565 (1), ARGB4444 (2) ;
organisations twiddled (1), twiddled + mipmaps (2, 0x12), VQ (3), rectangle (9).
"""
import struct
import numpy as np
from PIL import Image

FORMATS_OK = {1, 2, 3, 9, 0x12}


def entete(d):
    """Renvoie (position PVRT, fmt, dt, w, h) ou None."""
    p = 0
    if d[:4] == b'GBIX':
        p = 8 + struct.unpack_from('<I', d, 4)[0]
    if d[p:p + 4] != b'PVRT':
        return None
    fmt, dt = d[p + 8], d[p + 9]
    w, h = struct.unpack_from('<HH', d, p + 12)
    return p, fmt, dt, w, h


def _twiddle_table(n):
    t = np.zeros(n, dtype=np.int64)
    for i in range(n):
        v, b = 0, 0
        while (1 << b) <= i:
            if i >> b & 1:
                v |= 1 << (2 * b)
            b += 1
        t[i] = v
    return t


_TW = {}


def twiddle_index(w, h):
    """Index du texel (x, y) dans la mémoire twiddled (carré min(w,h), pavés si rectangle)."""
    key = (w, h)
    if key not in _TW:
        m = min(w, h)
        t = _twiddle_table(max(w, h))
        ys, xs = np.mgrid[0:h, 0:w]
        # x -> bits impairs, y -> bits pairs (ordre Dreamcast : y en bit 0)
        bloc = (ys // m) * (w // m) + (xs // m) if w != h else 0
        idx = (t[xs % m] << 1) | t[ys % m]
        _TW[key] = (bloc * m * m + idx).astype(np.int64)
    return _TW[key]


def _mip_offset(w, unit):
    """Taille (en unités) des niveaux de mipmap plus petits que w, + 1 unité de remplissage."""
    off, s = 0, 1
    while s < w:
        off += s * s
        s *= 2
    return off


def _vers_rgba(px, fmt):
    px = px.astype(np.uint32)
    if fmt == 0:
        a = np.where(px & 0x8000, 255, 0)
        r = (px >> 10 & 31) * 255 // 31; g = (px >> 5 & 31) * 255 // 31; b = (px & 31) * 255 // 31
    elif fmt == 1:
        a = np.full_like(px, 255)
        r = (px >> 11 & 31) * 255 // 31; g = (px >> 5 & 63) * 255 // 63; b = (px & 31) * 255 // 31
    elif fmt == 2:
        a = (px >> 12 & 15) * 17; r = (px >> 8 & 15) * 17; g = (px >> 4 & 15) * 17; b = (px & 15) * 17
    else:
        raise ValueError(f"format de pixel {fmt}")
    return np.stack([r, g, b, a], -1).astype(np.uint8)


def depuis_rgba(img, fmt):
    a = img[..., 3].astype(np.uint32); r = img[..., 0].astype(np.uint32)
    g = img[..., 1].astype(np.uint32); b = img[..., 2].astype(np.uint32)
    if fmt == 0:
        return ((a >= 128) << 15 | (r * 31 + 127) // 255 << 10 | (g * 31 + 127) // 255 << 5 | (b * 31 + 127) // 255).astype(np.uint16)
    if fmt == 1:
        return ((r * 31 + 127) // 255 << 11 | (g * 63 + 127) // 255 << 5 | (b * 31 + 127) // 255).astype(np.uint16)
    if fmt == 2:
        return ((a + 8) // 17 << 12 | (r + 8) // 17 << 8 | (g + 8) // 17 << 4 | (b + 8) // 17).astype(np.uint16)
    raise ValueError(fmt)


def decoder(d):
    if d[:4] == b'PVRX':  # enveloppe de 36 octets autour d'un GBIX/PVRT
        return decoder(d[d.find(b'GBIX'):])
    e = entete(d)
    if not e:
        return None
    p, fmt, dt, w, h = e
    if dt not in FORMATS_OK or fmt > 2:
        return None
    data = d[p + 16:]
    if dt == 9:
        px = np.frombuffer(data, '<u2', w * h).reshape(h, w)
    elif dt in (1, 2, 0x12):
        off = 0
        if dt == 2:
            off = (_mip_offset(w, 1) + 1) * 2
        elif dt == 0x12:
            off = _mip_offset(w, 1) * 2 + 6  # variante : 3 texels de remplissage
        lin = np.frombuffer(data, '<u2', w * h, off)
        px = lin[twiddle_index(w, h)]
    elif dt == 3:
        cb = np.frombuffer(data, '<u2', 1024).reshape(256, 4)
        idx = np.frombuffer(data, 'u1', (w // 2) * (h // 2), 2048)
        ti = twiddle_index(w // 2, h // 2)
        blocs = cb[idx[ti]]  # (h/2, w/2, 4) : ordre du bloc 2x2 twiddled (0,0)(0,1)(1,0)(1,1) en (x,y)
        px = np.zeros((h, w), np.uint16)
        px[0::2, 0::2] = blocs[..., 0]; px[1::2, 0::2] = blocs[..., 1]
        px[0::2, 1::2] = blocs[..., 2]; px[1::2, 1::2] = blocs[..., 3]
    return Image.fromarray(_vers_rgba(px, fmt), 'RGBA'), e


def encoder(d, img):
    if d[:4] == b'PVRX':
        k = d.find(b'GBIX')
        return d[:k] + encoder(d[k:], img)
    """Réécrit les pixels de la texture d (bytes) avec l'image PIL img (mêmes dimensions/format)."""
    p, fmt, dt, w, h = entete(d)
    arr = np.array(img.convert('RGBA'))
    assert arr.shape[:2] == (h, w), (arr.shape, w, h)
    px = depuis_rgba(arr, fmt)
    out = bytearray(d)
    if dt == 9:
        out[p + 16:p + 16 + w * h * 2] = px.tobytes()
    elif dt == 1:
        lin = np.zeros(w * h, np.uint16); lin[twiddle_index(w, h)] = px
        out[p + 16:p + 16 + w * h * 2] = lin.tobytes()
    elif dt in (2, 0x12):
        # régénère tous les niveaux de mipmap
        niveaux = []; s = w; im = Image.fromarray(arr, 'RGBA')
        while s >= 1:
            niveaux.append(np.array(im.resize((s, s), Image.LANCZOS)) if s != w else arr)
            s //= 2
        niveaux.reverse()
        pos = p + 16 + (2 if dt == 2 else 6)
        for lv in niveaux:
            s = lv.shape[0]; q = depuis_rgba(lv, fmt)
            lin = np.zeros(s * s, np.uint16); lin[twiddle_index(s, s)] = q
            out[pos:pos + s * s * 2] = lin.tobytes(); pos += s * s * 2
    else:
        raise ValueError(f"réencodage non géré pour le type {dt} (VQ : à convertir)")
    return bytes(out)
