"""Table de conversion des accents, commune au binaire (1_SGGG.BIN) et aux dialogues (.MES).

Le jeu n'affiche que de l'ASCII : chaque lettre accentuée est écrite avec un caractère ASCII
dont le glyphe est remplacé, dans la police du jeu, par celui de la lettre accentuée
(police_fr.py copie les glyphes accentués que la police Dreamcast contient déjà).
$ = [ ] ` | } ne servent jamais dans la traduction anglaise ; ^ _ # < > ; très rarement (« ~ » est affiché tel quel par le moteur de dialogue).
Ne pas utiliser { : le jeu l'affiche déjà comme %.
"""

TABLE_ACCENTS = {
    "é": "$", "è": "=", "à": "[", "ê": "]", "ç": "`", "ù": "|", "â": "}",
    "ô": "^", "î": "_", "û": "#", "É": "<", "À": ">", "Ç": ";",
}
# Caractères ASCII réservés : leur glyphe est remplacé par une lettre accentuée (police_fr.py).
RESERVES = "".join(TABLE_ACCENTS.values())

# Repli sans accent pour les caractères sans case dans la police.
REPLI = {
    "ë": "e", "È": "E", "Â": "A", "°": "", "Ê": "E", "Ô": "O", "Î": "I", "ï": "i", "ü": "u", "ÿ": "y",
    "œ": "oe", "Œ": "OE", "«": '"', "»": '"', "’": "'", "‘": "'", "“": '"', "”": '"',
    "…": "...", " ": " ", " ": " ", "–": "-", "—": "--",
    "%": "{",  # le glyphe % du jeu est à la place de {
}


import re

# Variables du jeu (%s, %d, %02d, %-16s...) : à recopier telles quelles, jamais converties.
VARIABLE = re.compile(r"%[-0-9.']*[a-zA-Z]")


def _conv(m: str, pourcent: bool = True) -> str:
    # « ; » sert à Ç (le jeu affiche « ~ » tel quel dans les dialogues) : le point-virgule français devient une virgule
    m = m.replace(" ;", ",").replace(";", ",")
    return "".join(c if (c == "%" and not pourcent) else (TABLE_ACCENTS.get(c) or REPLI.get(c) or c) for c in m)


def convertir(txt: str, pourcent: bool = True) -> str:
    """pourcent=False (binaire) : les % restent tels quels ; le pourcentage s'y écrit {."""
    if not pourcent:
        return _conv(txt, False)
    out, pos = [], 0
    for m in VARIABLE.finditer(txt):
        out.append(_conv(txt[pos:m.start()]))
        out.append(m.group())
        pos = m.end()
    out.append(_conv(txt[pos:]))
    return "".join(out)


def reserves_tapes(txt: str) -> str:
    """Caractères réservés tapés tels quels dans le texte FR : ils s'afficheraient en lettre accentuée."""
    return "".join(sorted({c for c in txt if c in RESERVES and c != ";"}))  # « ; » est converti en virgule


def non_pris_en_charge(txt: str) -> str:
    return "".join(sorted({c for c in txt if not (32 <= ord(c) < 127 or c in "\r\n")}))
