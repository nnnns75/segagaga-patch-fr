#!/usr/bin/env python3
"""Outils de traduction par lots du binaire.

  python3 lots_bin.py montrer ID_DEBUT ID_FIN     # affiche les textes EN pas encore traités (doublons masqués)
  python3 lots_bin.py remplir                     # applique trad_bin/*.txt à sggg_bin_fr.csv
  python3 lots_bin.py bilan

Format de trad_bin/*.txt : une ligne par texte, « ID<TAB>texte FR ». Un texte FR « = » garde l'anglais.
Une traduction s'applique aussi à tous les doublons (même texte anglais).
"""
import csv
import glob
import sys

CSV = "sggg_bin_fr.csv"


def charger():
    return list(csv.DictReader(open(CSV, encoding="utf-8-sig", newline=""), delimiter=";"))


def traductions():
    t = {}
    for p in sorted(glob.glob("trad_bin/*.txt")):
        for n, l in enumerate(open(p, encoding="utf-8").read().split("\n"), 1):
            if not l.strip():
                continue
            if "\t" not in l:
                sys.exit(f"{p}:{n} : tabulation manquante")
            i, fr = l.split("\t", 1)
            t[int(i)] = fr
    return t


def montrer(a, z):
    rows = charger()
    t = traductions()
    faits = {rows_by_id[i]["EN"] for i in t} if (rows_by_id := {int(r["ID"]): r for r in rows}) else set()
    vus = set()
    for r in rows:
        i = int(r["ID"])
        en = r["EN"]
        if en in vus or en in faits:
            vus.add(en)
            continue
        vus.add(en)
        if a <= i < z:
            print(f"{i}\t{en}")


def remplir():
    rows = charger()
    t = traductions()
    par_en = {}
    for r in rows:
        if int(r["ID"]) in t:
            par_en[r["EN"]] = t[int(r["ID"])]
    n = 0
    for r in rows:
        fr = t.get(int(r["ID"]), par_en.get(r["EN"]))
        if fr is None:
            continue
        r["FR"] = "" if fr == "=" else fr
        n += 1
    w = csv.DictWriter(open(CSV, "w", encoding="utf-8-sig", newline=""), fieldnames=rows[0].keys(),
                       delimiter=";", quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(rows)
    print(f"{n} textes remplis (dont doublons) sur {len(rows)}")


def bilan():
    rows = charger()
    t = traductions()
    par_en = {r["EN"] for r in rows if int(r["ID"]) in t}
    reste = [r for r in rows if r["EN"] not in par_en]
    print(f"traités : {len(rows) - len(reste)} / {len(rows)} ; reste {sum(len(r['EN']) for r in reste)} car.")



def montrer_budget(a, budget):
    """Affiche les textes non traités à partir de l'ID a, jusqu'à 'budget' caractères."""
    rows = charger()
    t = traductions()
    by_id = {int(r["ID"]): r for r in rows}
    faits = {by_id[i]["EN"] for i in t if i in by_id}
    vus, total = set(), 0
    for r in rows:
        i, en = int(r["ID"]), r["EN"]
        if en in vus or en in faits:
            vus.add(en)
            continue
        vus.add(en)
        if i >= a:
            print(f"{i}\t{en}")
            total += len(en)
            if total > budget:
                break


if __name__ == "__main__":
    c = sys.argv[1:]
    if c[:1] == ["montrer"]:
        montrer(int(c[1]), int(c[2]))
    elif c[:1] == ["remplir"]:
        remplir()
    elif c[:1] == ["budget"]:
        montrer_budget(int(c[1]), int(c[2]))
    elif c[:1] == ["bilan"]:
        bilan()
    else:
        sys.exit(__doc__)

