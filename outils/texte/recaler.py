#!/usr/bin/env python3
"""Recale automatiquement les lignes trop longues des traductions du binaire (trad_bin/).

python3 recaler.py   -> réécrit les textes en alerte de longueur dont l'anglais a déjà plusieurs lignes.
Les mots sont redistribués dans chaque boîte (entre @p/@k), largeur = celle autorisée pour ce texte,
3 lignes maximum par boîte ; sinon le texte est laissé tel quel et signalé.
"""
import csv
import glob
import re

from importer_fr import CODE

DELIM = re.compile(r"(@p|@k)")


def mini_id(i):
    i = int(i) if i is not None else 0
    return 40 if 4036 <= i <= 5010 else 46 if 10116 <= i <= 10439 else 32


def largeur_permise(en, i=None):
    return max([mini_id(i)] + [len(CODE.sub("", s)) for s in re.split(r"@n|@p|@k", en)])


def visible(s):
    return len(CODE.sub("", s))


def max_lignes(en):
    return max([3] + [len(b.split("@n")) for b in DELIM.split(en)[::2]])


def recaler_boite(boite, w, nmax=3):
    if "@n@n" in boite:  # texte en paragraphes : chaque paragraphe est recalé à part
        paras = boite.split("@n@n")
        r = [recaler_boite(p, w, 99) for p in paras]
        return None if None in r else "@n@n".join(r)
    lignes = boite.split("@n")
    if all(visible(l) <= w for l in lignes):
        return boite
    lead = re.match(r"^((?:@c\d\d|@(?:bm|be|[a-zA-Z])(?:-?\d+)?)*)", boite).group(1)
    # les codes en tête de boîte restent en tête ; on refait la mise en ligne du reste
    corps = boite[len(lead):]
    if corps.startswith("@n"):  # boîte qui commence par une ligne vide volontaire
        return None
    brut = " ".join(l.strip() for l in corps.split("@n")).split(" ")
    mots = []
    for m in brut:  # la ponctuation double (? ! : ;) reste collée au mot précédent
        if mots and m and all(c in "?!:;.»" for c in m):
            mots[-1] += " " + m
        else:
            mots.append(m)
    out, cur = [], ""
    for m in mots:
        if not m:
            continue
        essai = (cur + " " + m) if cur else m
        if visible(essai) <= w:
            cur = essai
        else:
            out.append(cur)
            cur = m
    out.append(cur)
    if len(out) > nmax or any(visible(l) > w for l in out):
        return None
    return lead + "@n".join(out)


def recaler(fr, en, i=None):
    w = largeur_permise(en, i)
    nmax = max_lignes(en)
    parts = DELIM.split(fr)
    for k in range(0, len(parts), 2):
        r = recaler_boite(parts[k], w, nmax)
        if r is None:
            return None
        parts[k] = r
    return "".join(parts)


if __name__ == "__main__":
    en = {r["ID"]: r["EN"] for r in csv.DictReader(open("sggg_bin_fr.csv", encoding="utf-8-sig", newline=""), delimiter=";")}
    faits, echecs = 0, []
    for p in glob.glob("trad_bin/*.txt"):
        ls = open(p, encoding="utf-8").read().split("\n")
        for k, l in enumerate(ls):
            if "\t" not in l:
                continue
            i, fr = l.split("\t", 1)
            if fr == "=" or "@n" not in en[i]:
                continue
            w = largeur_permise(en[i], i)
            if all(visible(s) <= w for s in re.split(r"@n|@p|@k", fr)):
                continue
            r = recaler(fr, en[i], i)
            if r is None:
                echecs.append(i)
            else:
                ls[k] = i + "\t" + r
                faits += 1
        open(p, "w", encoding="utf-8").write("\n".join(ls))
    print(f"{faits} textes recalés ; à corriger à la main : {echecs}")
