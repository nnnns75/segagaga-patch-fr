# SEGAGAGA — Patch de traduction française

**Version 2.7 — by nnnns75**

![Écran titre](captures/01_ecran_titre.jpg)


Traduction française intégrale de **SEGAGAGA** (Sega Simulation, Dreamcast, 2001), réalisée à partir du patch anglais *Segagaga English v1.0* de l'équipe ExxistanceDC.

> *An 2025. SEGA ne détient plus que 3 % du marché du jeu vidéo face au géant Dogma. Pour sauver l'entreprise, le Projet Segagaga est lancé… et c'est vous qui allez le diriger.*

---

## Contenu du patch

| Élément | État |
|---|---|
| Menus, objets, interface | ✅ Traduits |
| Dialogues et scénario (tous les chapitres) | ✅ Traduits |
| Descriptions des personnages et des jeux (archives) | ✅ Traduites |
| Sous-titres du shoot'em up (R-720) | ✅ Traduits |
| Textures (boutons, panneaux, titres, écrans de statut…) | ✅ Traduites |
| 23 cinématiques sous-titrées | ✅ Sous-titres français incrustés |
| Accents français (é, è, à, ç, ê…) | ✅ Police redessinée |

Les cinématiques reprennent l'image japonaise d'origine, sans les sous-titres anglais. Les sous-titres français y sont incrustés avec les couleurs de chaque personnage. Le son reste la voix japonaise d'origine.

---

## Captures d'écran

### En jeu

| | |
|---|---|
| ![Gestion du projet](captures/02_gestion.jpg) | ![Archives](captures/03_archives.jpg) |
| *Écran de gestion du développement* | *Menu des archives* |
| ![Objets](captures/04_objets.jpg) | ![Labo](captures/05_labo.jpg) |
| *Inventaire et équipement* | *Personnel du labo* |
| ![Options](captures/06_options.jpg) | |
| *Options* | |

### Dialogues

| | |
|---|---|
| ![Dialogue](captures/11_dialogue_1.jpg) | ![Dialogue](captures/12_dialogue_2.jpg) |
| *« Mais qu'est-ce qu'ils font ? »* | *« Si on unit notre sagesse et nos forces… »* |

### Cinématiques

| | |
|---|---|
| ![Devise](captures/07_video_devise.jpg) | ![Visite de SEGA](captures/08_video_visite.jpg) |
| *La devise de l'entreprise* | *La visite de SEGA* |
| ![Journal télévisé](captures/09_video_journal.jpg) | ![Fin](captures/10_video_fin.jpg) |
| *Le journal télévisé, incrustations refaites en français* | *La fin* |

---

## Ce qu'il vous faut

- Une image disque **GDI** de SEGAGAGA. Le patch fonctionne sur la version anglaise *Segagaga English v1.0* (recommandée) et sur la version japonaise.
- **Universal Dreamcast Patcher**, version 2.x (Windows, macOS ou Linux).
- Les deux fichiers du patch :
  - `SEGAGAGA_FR_v2.7_1-jeu.dcp` (textes, police, textures)
  - `SEGAGAGA_FR_v2.7_2-videos.dcp` (cinématiques)

> Le patch est livré en deux parties à cause de sa taille. **Il faut appliquer les deux, dans l'ordre.**

---

## Installation

1. Lancez **Universal Dreamcast Patcher**.
2. Sélectionnez le fichier **.gdi** de votre jeu.
3. Sélectionnez `SEGAGAGA_FR_v2.7_1-jeu.dcp`, puis appliquez le patch.
4. Relancez le patcher et sélectionnez cette fois le **.gdi produit à l'étape 3**.
5. Sélectionnez `SEGAGAGA_FR_v2.7_2-videos.dcp`, puis appliquez le patch.
6. Lancez le jeu obtenu. L'écran titre doit afficher **« PATCH FR v2.7 by nnnns75 »**.

### Sur Steam Deck (SteamOS)

Dans Konsole, avec la version Linux du patcher :

```bash
cd ~/udp/UniversalDreamcastPatcher.v2.1.9-linux-x64
chmod +x UniversalDreamcastPatcher
./UniversalDreamcastPatcher
```

Suivez ensuite les étapes ci-dessus. Le jeu patché se lance avec Flycast (RetroArch ou EmuDeck).

> ⚠️ Ne chargez pas une **sauvegarde d'état** de l'émulateur créée avant le patch : elle contient l'ancien jeu en mémoire. Les sauvegardes classiques (carte mémoire VMU) restent compatibles.

---

## Remarques

- Certains mots trop longs ont été abrégés pour tenir dans les cadres du jeu (« Tél. portable », « Consoles new gen »…).
- Les noms propres, les références à SEGA et les jeux de mots japonais intraduisibles ont été conservés ou adaptés.
- Le mot « O\*opa » reste volontairement censuré, comme dans la version d'origine.
- Quelques textures secondaires peuvent encore apparaître en anglais.

Si vous trouvez une faute, un texte qui dépasse ou un écran resté en anglais, signalez-le avec une capture d'écran.

---

## Historique des versions

| Version | Changements |
|---|---|
| 2.7 | Toutes les archives d'images de la version anglaise incluses (compatible avec l'ISO japonaise) ; patch en deux parties |
| 2.6 | Panneau de recrutement traduit (affinité, temps, énergie, coopération) |
| 2.5 | Écran de statut, options, labo et archives corrigés |
| 2.2 – 2.4 | Relecture orthographique complète, harmonisation « la Dolmexica » |
| 2.0 – 2.1 | Les 23 cinématiques en français ; boutons de combat ; bandeau de recrutement |
| 1.4 – 1.9 | Premières cinématiques ; corrections des caractères parasites, du « Ç » et des menus de sauvegarde |
| 1.0 – 1.3 | Traduction des textes et des textures |

---

## Pour les développeurs

Le dépôt contient les sources du patch, **sans aucun fichier du jeu** :

| Dossier | Contenu |
|---|---|
| `outils/texte/` | Injection des textes dans le binaire et les dialogues (`.MES`), police accentuée, sous-titres du shoot'em up, script de construction `construire_patch.sh` |
| `outils/textures/` | Archives MRG (compression LZ), textures PVR/PVRX, retouche et recettes de traduction des images |
| `outils/videos/` | Vidéos Sofdec (`.SFD`) : repérage des sous-titres anglais, incrustation des sous-titres français, réencodage et remultiplexage |
| `traduction/binaire/` | Textes français du programme, par lots (`ID<TAB>texte`, codes de contrôle `@n`, `@c`… conservés) |
| `traduction/dialogues_fr.tsv` | Textes français des dialogues (fichier, adresse, texte) |
| `traduction/videos/` | Sous-titres et incrustations des 23 cinématiques |

Les scripts attendent les fichiers extraits de votre propre copie du jeu ; les chemins sont à adapter en tête de chaque script. Dépendances : Python 3 (Pillow, NumPy, OpenCV), ffmpeg avec libass, tesseract.

---

## Crédits

- **Traduction française** : nnnns75
- **Patch anglais d'origine** : ExxistanceDC — *Segagaga English v1.0*
- **Jeu original** : SEGA / Hitmaker, 2001

Ce patch est une traduction de fans, gratuite et non officielle. Il ne contient pas le jeu : vous devez posséder votre propre copie de SEGAGAGA.

## Licence

Le patch (textes, textures et sous-titres français, documentation) est sous licence [CC BY-NC-SA 4.0](LICENSE) : partage et adaptation libres avec crédit, sans usage commercial, sous la même licence. Le jeu et le patch anglais d'ExxistanceDC ne sont pas concernés.
