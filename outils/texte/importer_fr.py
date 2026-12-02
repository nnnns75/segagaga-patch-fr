#!/usr/bin/env python3
"""Réinjecte la colonne FR dans sggg_data.txt (textes du binaire 1_SGGG.BIN).

Usage : python3 importer_fr.py sggg_data.txt sggg_bin_fr.csv sggg_data_fr.txt

- Les lignes dont la colonne FR est vide gardent le texte anglais.
- Les accents sont convertis selon accents.py.
- Contrôles : codes @ et variables %s/%d identiques à l'anglais, longueur de ligne,
  caractères non pris en charge, chaînes sans pointeur trop longues.
Ensuite : renommer sggg_data_fr.txt en sggg_data.txt, l'ouvrir dans sggg_bin_translation2 puis « Patch ».
"""
import csv
import re
import sys
from collections import Counter

from accents import VARIABLE, convertir, non_pris_en_charge, reserves_tapes

LIGNE_MAX = 45  # 99 % des lignes anglaises font 45 caractères ou moins (hors codes @)
CODE = re.compile(r"@c\d\d|@(?:bm|be|xa|xb|[a-zA-Z])(?:-?\d+)?")


# chaînes dont l'anglais contient une coquille de code (ex. '@highway')
CODES_EN_FAUTIFS = {'7416', 7416, '8666', 8666}

def codes(s):
    """Codes de contrôle à conserver (les sauts de ligne @n et attentes @k peuvent changer)."""
    # "@" + majuscule (accentuée ou non) = marqueur de bonne réponse, pas un code
    c = Counter(x for x in CODE.findall(s) if not x[1:2].isupper() and not x.startswith(("@n", "@k")))
    n = len(re.findall(r"@[A-ZÀ-ÖØ-Þ]", s))
    if n:
        c["@*"] = n
    return c


def verifier_lignes(i, r, texte):
    """Contrôles d'un texte FR du binaire ; renvoie la liste des alertes."""
    alertes = []
    en = r["New String Value"]
    conv = convertir(texte, pourcent=False)
    if reserves_tapes(texte):
        alertes.append(f"ID {i} : caractères réservés aux accents tapés tels quels : {reserves_tapes(texte)}")
    bad = non_pris_en_charge(conv)
    if bad:
        alertes.append(f"ID {i} : caractères non pris en charge {bad}")
    if codes(texte) != codes(en) and i not in CODES_EN_FAUTIFS:
        alertes.append(f"ID {i} : codes @ différents de l'anglais -> {en[:60]!r}")
    if Counter(VARIABLE.findall(texte)) != Counter(VARIABLE.findall(en)):
        alertes.append(f"ID {i} : variables % différentes de l'anglais -> {en[:60]!r}")
    # largeur permise : la plus longue ligne anglaise du même texte, 32 au minimum
    mini = 40 if 4036 <= int(i) <= 5010 else 46 if 10116 <= int(i) <= 10439 else 32  # 10116-10439 : descriptions des archives (jusqu'à 49 car. en anglais)  # fenêtre de questions/réponses des négociations : 41 car. en anglais
    largeur = max([mini] + [len(CODE.sub("", s)) for s in re.split(r"@n|@p|@k", en)])
    for seg in re.split(r"@n|@p|@k", texte):
        n = len(CODE.sub("", seg))
        if n > largeur:
            alertes.append(f"ID {i} : ligne de {n} car. (> {largeur}) : {seg[:50]!r}...")
    if not r["Pointers"] and len(conv) > int(r["Byte Count"]):
        alertes.append(f"ID {i} : sans pointeur, max {r['Byte Count']} octets -> sera tronqué")
    return alertes


def main(data, fr_csv, dst):
    with open(data, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(fr_csv, encoding="utf-8-sig", newline="") as f:
        fr = list(csv.DictReader(f, delimiter=";"))

    alertes, faits = [], 0
    for t in fr:
        texte = t["FR"]
        if not texte.strip():
            continue
        i = int(t["ID"])
        r = rows[i]
        if r["Location"] != t["Adresse"]:
            sys.exit(f"ID {i} : l'adresse ne correspond pas, sggg_data.txt a changé ?")
        alertes += verifier_lignes(i, r, texte)
        conv = convertir(texte, pourcent=False)
        r["New String Value"] = conv
        faits += 1

    with open(dst, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
        w.writerow(["Location", "Pointers", "Byte Count", "String Value", "New String Value"])
        for r in rows:
            w.writerow([r["Location"], r["Pointers"], r["Byte Count"], r["String Value"], r["New String Value"]])
    print(f"{faits} chaînes FR injectées dans {dst}, {len(alertes)} alerte(s)")
    for a in alertes:
        print("  -", a)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
