#!/usr/bin/env python3
"""Dialogues des chapitres (STORY*.MES) : export vers un tableau FR et réinjection.

Remplace l'outil Windows SGGG_MES, fonctionne sous Linux / SteamOS avec le Python du système.

  python3 mes_fr.py export  DOSSIER_MES  sggg_mes_fr.csv
  python3 mes_fr.py import  DOSSIER_MES  sggg_mes_fr.csv  DOSSIER_SORTIE

DOSSIER_MES = les .MES d'origine (patch anglais). Les .MES traduits sont écrits dans DOSSIER_SORTIE,
à réinsérer ensuite dans DATA/TEXT/ du GDI.

Format d'un .MES : une table d'adresses 32 bits (petit-boutiste) terminée par 0, puis les textes
(Shift-JIS, chacun terminé par un octet nul). La dernière adresse marque la fin des textes ;
plusieurs entrées de la table peuvent pointer vers le même texte.
"""
import csv
import glob
import os
import re
import struct
import sys
from collections import Counter

from accents import VARIABLE, convertir, non_pris_en_charge, reserves_tapes

LIGNE_MAX = 32  # aucune ligne anglaise des .MES ne dépasse 33 caractères ; 99 % font 32 ou moins
LIGNES_BOITE = 3  # une boîte de dialogue affiche 3 lignes ; ensuite @k (suite) ou @p (page)
CODE = re.compile(r"@c\d\d|@(?:bm|be|xa|xb|[a-zA-Z])(?:-?\d+)?")  # @c = couleur sur 2 chiffres


def lire(path):
    b = open(path, "rb").read()
    offs, i = [], 0
    while True:
        v = struct.unpack_from("<I", b, i)[0]
        i += 4
        if v == 0:
            break
        offs.append(v)
    uniq = sorted(set(offs))
    textes = {o: b[o:uniq[k + 1] - 1] for k, o in enumerate(uniq[:-1])}
    for o, t in textes.items():
        assert b[o + len(t)] == 0 and 0 not in t, f"{path} : format inattendu à {o:#x}"
    queue = b[uniq[-1]:]  # 0 ou 1 octet nul final, conservé tel quel
    return offs, uniq, textes, queue


def ecrire(path, offs, uniq, nouveaux, queue):
    """nouveaux : {ancienne adresse: octets} pour chaque texte (sauf la sentinelle finale)."""
    hdr = 4 * (len(offs) + 1)
    corresp, pos, corps = {}, hdr, bytearray()
    for o in uniq[:-1]:
        corresp[o] = pos
        corps += nouveaux[o] + b"\0"
        pos += len(nouveaux[o]) + 1
    corresp[uniq[-1]] = pos
    table = b"".join(struct.pack("<I", corresp[o]) for o in offs) + b"\0\0\0\0"
    open(path, "wb").write(table + bytes(corps) + queue)


def est_dialogue(t: bytes) -> bool:
    return all(x < 0x80 for x in t)  # les étiquettes japonaises internes ne s'affichent pas


def exporter(dossier, dst):
    n = 0
    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        w.writerow(["Fichier", "Adresse", "EN", "FR", "Notes"])
        for p in sorted(glob.glob(os.path.join(dossier, "*.MES"))):
            _, _, textes, _ = lire(p)
            for o, t in textes.items():
                if not est_dialogue(t) or not t.strip():
                    continue
                note = "" if b"@" in t else "probablement une étiquette technique (aucun code @)"
                w.writerow([os.path.basename(p), f"{o:x}", t.decode("ascii"), "", note])
                n += 1
    print(f"{n} textes exportés vers {dst}")


def importer(dossier, fr_csv, sortie):
    with open(fr_csv, encoding="utf-8-sig", newline="") as f:
        fr = list(csv.DictReader(f, delimiter=";"))
    par_fichier = {}
    for r in fr:
        if r["FR"].strip():
            par_fichier.setdefault(r["Fichier"], {})[int(r["Adresse"], 16)] = r
    os.makedirs(sortie, exist_ok=True)
    alertes, faits = [], 0
    for p in sorted(glob.glob(os.path.join(dossier, "*.MES"))):
        nom = os.path.basename(p)
        offs, uniq, textes, queue = lire(p)
        nouveaux = dict(textes)
        for o, r in par_fichier.get(nom, {}).items():
            if o not in textes:
                sys.exit(f"{nom} {o:x} : adresse inconnue, mauvais dossier MES ?")
            en, texte = textes[o].decode("ascii"), r["FR"]
            if r["EN"].replace("\r\n", "\n") != en.replace("\r\n", "\n"):
                sys.exit(f"{nom} {o:x} : la colonne EN ne correspond plus au fichier")
            ref = f"{nom} {o:x}"
            conv = convertir(texte)
            if reserves_tapes(texte):
                alertes.append(f"{ref} : caractères réservés aux accents tapés tels quels : {reserves_tapes(texte)}")
            bad = non_pris_en_charge(conv)
            if bad:
                alertes.append(f"{ref} : caractères non pris en charge {bad}")
            # @n (ligne), @k (attente) et @p (page) suivent la mise en page ; les autres codes non.
            def codes(s):
                return Counter(c for c in CODE.findall(s) if not c.startswith(("@n", "@k", "@p")))
            if codes(texte) != codes(en):
                diff = (codes(texte) - codes(en)) + (codes(en) - codes(texte))
                alertes.append(f"{ref} : codes @ différents de l'anglais : {dict(diff)}")
            for box in re.split(r"@p|@k", texte):
                nb = sum(1 for l in box.split("@n") if CODE.sub("", l).strip())
                if nb > LIGNES_BOITE:
                    alertes.append(f"{ref} : {nb} lignes dans une boîte (max {LIGNES_BOITE}) : {box[:40]!r}")
            if Counter(VARIABLE.findall(texte)) != Counter(VARIABLE.findall(en)):
                alertes.append(f"{ref} : variables % différentes de l'anglais")
            for seg in re.split(r"@n|@p|@k", texte):
                lg = len(CODE.sub("", seg))
                if lg > LIGNE_MAX:
                    alertes.append(f"{ref} : ligne de {lg} car. (> {LIGNE_MAX}) : {seg[:40]!r}")
            nouveaux[o] = conv.encode("ascii", "replace")
            faits += 1
        ecrire(os.path.join(sortie, nom), offs, uniq, nouveaux, queue)
    print(f"{faits} textes FR injectés, fichiers écrits dans {sortie}, {len(alertes)} alerte(s)")
    for a in alertes:
        print("  -", a)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "export":
        exporter(a[1], a[2])
    elif len(a) == 4 and a[0] == "import":
        importer(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
