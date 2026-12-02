"""Compression LZ des entrées MRG de SEGAGAGA (rétro-ingénierie).
En-tête 8 octets : [t][b'S8' + id][taille décompressée u32 BE].
Blocs : 1 octet de drapeaux (bit de poids fort d'abord) ; 1 = littéral, 0 = copie codée
sur un mot BE de 16 bits : longueur = (mot >> (12 - t)) + 3 sur (t + 4) bits,
distance = les (12 - t) bits bas ; fenêtre initiale remplie de zéros."""
import struct


def est_lz(s):
    return len(s) >= 8 and s[1:3] == b'S8' and s[0] < 4


def decompresser(s):
    t = s[0]; db = 12 - t; masque = (1 << db) - 1
    taille = struct.unpack('>I', s[4:8])[0]
    o = bytearray(); i = 8
    while len(o) < taille:
        f = s[i]; i += 1
        for b in range(7, -1, -1):
            if len(o) >= taille:
                break
            if f >> b & 1:
                o.append(s[i]); i += 1
            else:
                w = s[i] << 8 | s[i + 1]; i += 2
                L, D = (w >> db) + 3, w & masque
                for _ in range(L):
                    o.append(o[-D] if 0 < D <= len(o) else 0)
    return bytes(o[:taille]), i


def lire_mrg(d):
    n = struct.unpack_from('<I', d, 0)[0]
    return [struct.unpack_from('<II', d, 4 + 8 * k) for k in range(n)]


def compresser(data, t=2, ident=b'0'):
    """Compression gloutonne compatible avec decompresser (chaînes de hachage sur 3 octets)."""
    db = 12 - t; dmax = (1 << db) - 1; lmax = (1 << (t + 4)) - 1 + 3
    n = len(data); out = bytearray([t]) + b'S8' + ident[:1] + struct.pack('>I', n)
    tetes = {}; prec = [-1] * n
    def inserer(p):
        if p + 3 <= n:
            k = data[p:p + 3]; prec[p] = tetes.get(k, -1); tetes[k] = p
    i = 0
    while i < n:
        pos_drap = len(out); out.append(0); drap = 0
        for b in range(7, -1, -1):
            if i >= n:
                break
            meil_l, meil_d = 0, 0
            if i + 3 <= n:
                c = tetes.get(data[i:i + 3], -1); essais = 0
                while c >= 0 and i - c <= dmax and essais < 64:
                    l = 3
                    while l < lmax and i + l < n and data[c + l] == data[i + l]:
                        l += 1
                    if l > meil_l:
                        meil_l, meil_d = l, i - c
                        if l == lmax:
                            break
                    c = prec[c]; essais += 1
            if meil_l >= 3:
                w = (meil_l - 3) << db | meil_d
                out += bytes([w >> 8, w & 255])
                for p in range(i, i + meil_l):
                    inserer(p)
                i += meil_l
            else:
                drap |= 1 << b; out.append(data[i]); inserer(i); i += 1
        out[pos_drap] = drap
    return bytes(out)


def ecrire_mrg(entrees, alignement=0x800):
    """entrees : liste de bytes (déjà compressées). Reconstruit l'archive MRG."""
    n = len(entrees)
    pos = max(alignement, (4 + 8 * n + alignement - 1) // alignement * alignement)
    table = bytearray(struct.pack('<I', n)); corps = []
    for e in entrees:
        table += struct.pack('<II', pos, len(e))
        corps.append((pos, e)); pos = (pos + len(e) + alignement - 1) // alignement * alignement
    out = bytearray(pos)
    out[:len(table)] = table
    for p, e in corps:
        out[p:p + len(e)] = e
    return bytes(out)
