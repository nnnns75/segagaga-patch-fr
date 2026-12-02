#!/usr/bin/env python3
"""Ajoute les lettres accentuées françaises à la police de 1_SGGG.BIN (patch anglais).

Usage : python3 police_fr.py 1_SGGG.BIN [1_SGGG_sortie.BIN]

La police Dreamcast est intégrée à la fin du binaire (hack d'ateam). Chaque glyphe fait
12 x 24 pixels, 1 bit par pixel, soit 288 bits ; les glyphes se suivent sans alignement sur
l'octet. Le glyphe du caractère ASCII c est le n° c ; celui du caractère Latin-1 c (0xA0-0xFF)
est le n° c - 0x20. La police contient donc déjà é, à, ç... : on recopie leur dessin à la place
des caractères ASCII de substitution définis dans accents.py.
"""
import sys

from accents import TABLE_ACCENTS

ORIGINE = 0x27711A * 8 + 4 + 3 * 288 + 12  # position en bits du glyphe n° 0
TAILLE = 288                               # bits par glyphe


def lire(buf, n):
    pos = ORIGINE + n * TAILLE
    return [(buf[(pos + k) // 8] >> (7 - (pos + k) % 8)) & 1 for k in range(TAILLE)]


def ecrire(buf, n, bits):
    pos = ORIGINE + n * TAILLE
    for k, v in enumerate(bits):
        o, m = (pos + k) // 8, 1 << (7 - (pos + k) % 8)
        buf[o] = (buf[o] | m) if v else (buf[o] & ~m)


def numero(c):
    o = ord(c)
    return o - 0x20 if o >= 0xA0 else o


def verifier(buf):
    """Contrôle de cohérence : '!' = un trait vertical centré (colonne 6), 'A' plus d'encre que '!'."""
    excl = lire(buf, ord("!"))
    colonne6 = all(excl[r * 12 + 6] for r in range(1, 13))
    if not colonne6 or sum(lire(buf, ord("A"))) <= sum(excl):
        sys.exit("Police introuvable à l'adresse attendue : ce n'est pas le 1_SGGG.BIN du patch anglais ?")


def appliquer(buf):
    verifier(buf)
    for accent, ascii_ in TABLE_ACCENTS.items():
        ecrire(buf, ord(ascii_), lire(buf, numero(accent)))
    return buf


def apercu(buf, chars):
    gs = [lire(buf, ord(c)) for c in chars]
    for r in range(24):
        print(" ".join("".join("#" if g[r * 12 + x] else "." for x in range(12)) for g in gs))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) == 3 else src
    buf = appliquer(bytearray(open(src, "rb").read()))
    open(dst, "wb").write(buf)
    print(f"Police française écrite dans {dst} : " + " ".join(f"{a}->{s}" for a, s in TABLE_ACCENTS.items()))
