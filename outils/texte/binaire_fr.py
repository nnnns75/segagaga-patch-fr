#!/usr/bin/env python3
"""Construit le 1_SGGG.BIN français à partir du 1_SGGG.BIN du patch anglais.

Usage : python3 binaire_fr.py 1_SGGG_EN.BIN sggg_data.txt sggg_bin_fr.csv 1_SGGG.BIN

Remplace l'outil Windows sggg_bin_translation2 (même algorithme que son bouton « Patch ») :
- chaque texte est écrit à sa place d'origine s'il tient dans la place japonaise ;
- sinon il est écrit dans la zone libre 0x279F07-0x2F6537 et ses pointeurs sont mis à jour.
Les textes sans traduction FR gardent l'anglais de sggg_data.txt. Comme tous les textes déplacés
sont réécrits, le binaire anglais sert de base sans avoir besoin du jeu japonais d'origine.
La police est ensuite complétée avec les lettres accentuées (police_fr.py).
Contrôle intégré : sans aucune traduction, le résultat est identique au binaire anglais.
"""
import csv
import struct
import sys

import police_fr
import soustitres_fr
from accents import convertir
from importer_fr import verifier_lignes

ZONE_DEBUT, ZONE_FIN = 0x279F07, 0x2F5C00  # 0x2F5C00+ : code et textes NinjaSubs, à ne pas écraser
RAM = 0x8C010000


def aligner_codes(t):
    """Le bandeau défilant (recrutement) lit le texte par paires d'octets, comme du japonais :
    un code @x n'est reconnu que s'il commence à une position paire. On insère une espace avant
    chaque @ mal placé."""
    out = []
    i = 0
    while i < len(t):
        if t[i] == "@" and len("".join(out)) % 2:
            out.append(" ")
        out.append(t[i]); i += 1
    return "".join(out)


def profil(r):
    ps = [int(p, 16) for p in r["Pointers"].split("|") if p]
    return bool(ps) and all(0xC4000 <= p < 0xCC000 for p in ps)


def construire(base, rows, textes, aligner=False):
    b = bytearray(base)
    b[ZONE_DEBUT:ZONE_FIN] = bytes(ZONE_FIN - ZONE_DEBUT)  # zone libre remise à zéro : chaque texte finit par \0
    pos = ZONE_DEBUT
    for r, t in zip(rows, textes):
        if not t:
            continue
        t = t.replace("\\0", "\0")
        data = t.encode("ascii", "replace")
        place = int(r["Byte Count"])
        if len(t) > place:
            if not r["Pointers"]:
                sys.exit(f"{r['Location']} : texte trop long et aucun pointeur pour le déplacer")
            if aligner and pos % 2:
                pos += 1  # textes FR : adresse paire (lecture par paires d'octets)
            if pos + len(data) + 2 > ZONE_FIN:
                sys.exit(f"Plus de place dans la zone libre (texte {r['Location']})")
            b[pos:pos + len(data) + 2] = data + b"\0\0"
            for p in r["Pointers"].split("|"):
                o = int(p, 16)
                b[o:o + 4] = struct.pack("<I", RAM + pos)
            pos += len(data) + 2
        else:
            loc = int(r["Location"], 16)
            b[loc:loc + place] = data[:place].ljust(place, b"\0")
            # le patch anglais a pu déplacer ce texte dans la zone libre : ramener ses pointeurs à sa place d'origine
            for p in filter(None, r["Pointers"].split("|")):
                o = int(p, 16)
                b[o:o + 4] = struct.pack("<I", RAM + loc)
    return b, pos


def main(bin_en, data, fr_csv, sortie):
    base = open(bin_en, "rb").read()
    rows = list(csv.DictReader(open(data, encoding="utf-8-sig", newline="")))
    fr = {int(r["ID"]): r["FR"] for r in csv.DictReader(open(fr_csv, encoding="utf-8-sig", newline=""), delimiter=";")
          if r["FR"].strip()}
    alertes = []
    textes = []
    for i, r in enumerate(rows):
        if i in fr:
            alertes += verifier_lignes(i, r, fr[i])
            conv = convertir(fr[i], pourcent=False)
            if profil(r):
                conv = aligner_codes(conv)
            if not r["Pointers"] and len(conv) > int(r["Byte Count"]):
                alertes.append(f"ID {i} : {len(conv)} octets pour {r['Byte Count']} de place (aucun pointeur) "
                               "-> anglais conservé, raccourcir")
                conv = r["New String Value"]
            textes.append(conv)
        else:
            textes.append(r["New String Value"])
    # contrôle : reconstruire l'anglais doit redonner le binaire anglais
    temoin, _ = construire(base, rows, [r["New String Value"] for r in rows])
    ecarts = sum(1 for a, c in zip(temoin, base) if a != c)
    print(f"contrôle anglais : {ecarts} octet(s) d'écart")
    if ecarts > 8:
        sys.exit(f"Le binaire de base ne correspond pas à sggg_data.txt ({ecarts} octets différents)")
    b, fin = construire(base, rows, textes, aligner=True)
    police_fr.appliquer(b)
    soustitres_fr.appliquer(b)
    open(sortie, "wb").write(b)
    print(f"{len(fr)} textes FR, zone libre utilisée jusqu'à {fin:#x} "
          f"({(fin - ZONE_DEBUT) * 100 // (ZONE_FIN - ZONE_DEBUT)} %), {len(alertes)} alerte(s) -> {sortie}")
    for a in alertes:
        print("  -", a)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
