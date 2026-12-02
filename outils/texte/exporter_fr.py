#!/usr/bin/env python3
"""Extrait sggg_data.txt (outil sggg_bin_translation2) vers un tableau de traduction FR.

Usage : python exporter_fr.py sggg_data.txt sggg_bin_fr.csv

Le CSV produit (UTF-8, séparateur ';', ouvrable dans Excel / LibreOffice / Google Sheets)
contient une ligne par texte déjà traduit en anglais :
  ID ; Adresse ; Pointeurs ; JP (original) ; EN (patch anglais) ; FR (à remplir) ; Notes
Ne modifiez pas les colonnes ID/Adresse/Pointeurs : elles servent à la réinjection.
"""
import csv
import sys


def main(src, dst):
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    n = 0
    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", quoting=csv.QUOTE_ALL)
        w.writerow(["ID", "Adresse", "Pointeurs", "JP", "EN", "FR", "Notes"])
        for i, r in enumerate(rows):
            en = r["New String Value"]
            if not en.strip():
                continue  # chaînes techniques (noms de fichiers, debug) : rien à traduire
            w.writerow([i, r["Location"], r["Pointers"], r["String Value"], en, "", ""])
            n += 1
    print(f"{n} chaînes exportées vers {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
