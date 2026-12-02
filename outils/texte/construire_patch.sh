#!/bin/sh
# Construit le patch .dcp complet : binaire FR + police + dialogues FR + textures FR (DATA/*.MRG).  Usage : ./construire_patch.sh NOM
set -e
cd /home/claude/src/kit
python3 lots_bin.py remplir >/dev/null
rm -rf /tmp/dcpb && mkdir -p /tmp/dcpb/DATA/TEXT
python3 mes_fr.py import /home/claude/mes_in sggg_mes_fr.csv /tmp/dcpb/DATA/TEXT | head -1
python3 binaire_fr.py /home/claude/bin/1_SGGG_EN.BIN sggg_data.txt sggg_bin_fr.csv /tmp/dcpb/1_SGGG.BIN | tail -2
(cd /home/claude/outils_tex && python3 traduire_tex.py mrg /tmp/dcpb/DATA | tail -3)
# toutes les archives de la version anglaise (le patch fonctionne ainsi sur l'ISO anglaise comme japonaise)
mkdir -p /tmp/dcpb/DATA/EFFECT /tmp/dcpb/DATA/SHOOT /tmp/dcpb/MAP /tmp/dcpb/ENDING
for f in /home/claude/mrg/mrg/*.MRG; do n=$(basename $f); case $n in FORM.MRG) d=DATA/EFFECT;; MARK3TAMA.MRG|MEGADTAMA.MRG|R720MOT.MRG|SG1000TAMA.MRG|_SHT2.MRG|_SHTBG.MRG|SHTMODEL.MRG|_SHT.MRG) d=DATA/SHOOT;; *) d=DATA;; esac; [ -f /tmp/dcpb/DATA/$n ] && [ $d != DATA ] && mv /tmp/dcpb/DATA/$n /tmp/dcpb/$d/; [ -f /tmp/dcpb/$d/$n ] || cp $f /tmp/dcpb/$d/; done
for f in /home/claude/mrg/map/MAP/*.MRG; do [ -f /tmp/dcpb/MAP/$(basename $f) ] || cp $f /tmp/dcpb/MAP/; done
cp /home/claude/mrg/map/ENDING/_EDSTFBG.MRG /tmp/dcpb/ENDING/
mkdir -p /tmp/dcpb/MOVIE && cp /home/claude/sfd/sortie/*.SFD /tmp/dcpb/MOVIE/
cd /tmp/dcpb && rm -f /home/claude/src/$1.dcp && python3 -m zipfile -c /home/claude/src/$1.dcp 1_SGGG.BIN DATA MOVIE MAP ENDING
ls -l /home/claude/src/$1.dcp
