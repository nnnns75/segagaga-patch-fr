#!/usr/bin/env python3
"""Remplit la colonne FR de sggg_mes_fr.csv à partir des fichiers trad/STORYxx.txt.

Format d'un fichier trad : un bloc par texte
    ## STORY01.MES 60
    texte français sur une seule ligne (⏎ = retour chariot CR LF présent dans l'original)
"""
import csv
import glob
import sys

src, dst = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig", newline=""), delimiter=";"))
index = {(r["Fichier"], r["Adresse"]): r for r in rows}
vus = set()
for p in sorted(glob.glob("trad/*.txt")):
    cle, buf = None, []
    lignes = open(p, encoding="utf-8").read().split("\n") + ["## FIN"]
    for l in lignes:
        if l.startswith("## "):
            if cle:
                if cle not in index:
                    sys.exit(f"{p} : bloc inconnu {cle}")
                index[cle]["FR"] = "".join(buf).strip().replace("⏎", "\r\n")
                vus.add(cle)
            parts = l[3:].split()
            cle = (parts[0], parts[1]) if len(parts) == 2 else None
            buf = []
        elif l.strip():
            buf.append(l)
manque = [k for k, r in index.items() if k not in vus and "étiquette" not in r["Notes"]]
w = csv.DictWriter(open(dst, "w", encoding="utf-8-sig", newline=""), fieldnames=rows[0].keys(),
                   delimiter=";", quoting=csv.QUOTE_ALL)
w.writeheader()
w.writerows(rows)
print(f"{len(vus)} textes remplis, {len(manque)} restants")
for k in manque[:300]:
    pass
