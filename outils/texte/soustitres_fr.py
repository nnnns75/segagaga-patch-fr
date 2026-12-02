"""Sous-titres NinjaSubs (combat final du shoot) : remplace les textes anglais intégrés au binaire.

Les chaînes sont lues par njPrint (police de debug ASCII) : pas d'accents possibles.
Table de 15 pointeurs à 0x2F5DF0 (la 1re entrée, vide, n'est pas touchée) ; zone texte 0x2F5EFC-0x2F6528.
"""
import struct

RAM = 0x8C010000
TABLE = 0x2F5DF4          # 14 pointeurs utiles
ZONE, ZONE_FIN = 0x2F5EFC, 0x2F6500

ANGLAIS = [
    "Go forth, my creations!",
    "Can you overcome SEGA's history?",
    "Why can't you see?",
    "Look around you!",
    "Humans are slaves to desire!\nThey will consume this planet!",
    "When will it end?!",
    "They must have a new place...\nA new home.",
    "A whole new world!\nThe Dolmexica will show the way!",
    "You're no savior!",
    "Your paradise is an illusion!",
    "I've seen countless worlds end,\ndrunk on blind delusion!",
    "Yes... the Dolmexica shows me.\nYour home destroyed itself as well.",
    "Long have you been lost,\nawaiting the Dolmexica's return...",
    "That time is now! I shall guide you!",
]

FRANCAIS = [
    "Allez, mes serviteurs !",
    "Vaincras-tu l'histoire de SEGA ?",
    "Pourquoi ne vois-tu pas ?",
    "Regarde autour de toi !",
    "L'humain est esclave de ses envies !\nIl va consumer ce monde !",
    "Quand cela finira-t-il ?!",
    "Il leur faut un nouveau lieu...\nUn nouveau foyer.",
    "Un monde tout neuf !\nLa Dolmexica montrera la voie !",
    "Tu n'es pas un sauveur !",
    "Ton paradis est une illusion !",
    "J'ai vu tant de mondes mourir,\nivres d'illusions aveugles !",
    "Oui... la Dolmexica me le montre.\nTon monde aussi a fini par mourir.",
    "Depuis si longtemps, vous attendez,\nperdus, le retour de la Dolmexica...",
    "L'heure est venue ! Je vous guiderai !",
]


def appliquer(b):
    # vérifie qu'on a bien le binaire attendu
    for k, en in enumerate(ANGLAIS):
        p = struct.unpack_from("<I", b, TABLE + 4 * k)[0] - RAM
        lu = bytes(b[p:p + len(en)]).decode("ascii")
        if lu != en:
            raise SystemExit(f"Sous-titre {k} inattendu à {p:#x} : {lu!r}")
    assert all(ord(c) < 128 for t in FRANCAIS for c in t), "njPrint : ASCII seulement"
    b[ZONE:ZONE_FIN] = bytes(ZONE_FIN - ZONE)
    pos = ZONE
    for k, fr in enumerate(FRANCAIS):
        data = fr.encode("ascii") + b"\0"
        if pos + len(data) > ZONE_FIN:
            raise SystemExit("Zone des sous-titres pleine")
        b[pos:pos + len(data)] = data
        struct.pack_into("<I", b, TABLE + 4 * k, RAM + pos)
        pos = (pos + len(data) + 3) & ~3
    return pos
