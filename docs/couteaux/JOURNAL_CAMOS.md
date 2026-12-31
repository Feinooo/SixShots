# JOURNAL : les 4 camouflages du Classic (agent CAMOS)

Dossier : `blender/couteaux/camos/` (rien d'autre). Contrat : `docs/couteaux/CONTRAT_COMMUN.md`.

## OÙ J'EN SUIS

- [x] Lecture (contrat, prompt C et 1, PALETTES, textures_v7, skins de base §4, couteau.py, serveur l.727-960)
- [x] 1_modele.py : UV + Knife_Camo.fbx + vérification (0 erreur, points du FBX brut identiques au bit près) + cartes de position (22 s)
- [x] les 8 idées existent et marchent (`idees.py`), rendus dans le dossier `_cache/`
- [x] planche de 8 idées
- [x] choix des 4, finition (3 tours d'autocritique)
- [x] livraison (cartes, icônes, planches, fiche.json, compte rendu)

## Décisions

- Pas de motif posé en 2D sur l'atlas : on calcule pour chaque texel sa position 3D sur le couteau, puis on peint en 3D
  (ou sur des « toiles » planes projetées). Aucune couture entre les îlots UV.
- À l'écran (1080p) le couteau fait environ 290 x 80 px, soit 157 px par stud : les motifs doivent être GROS
  (une fleur = 0,2 stud = 30 px).
- Vue du jeu : caméra et bras lus dans ArenaJeu.client.lua (COUTEAU_MAIN (1.415, -1.492, -4.041)), pas les vieilles
  valeurs écrites dans couteau.py.
- Face vue en jeu = X négatif du modèle ; le haut de l'écran = Z négatif (tranchant en haut, dents en bas).

## Comment relancer

Python de Blender (`...\5.3\python\bin\python.exe -I`) et Blender en arrière-plan, dans `blender/couteaux/camos/` :
1. `blender -b --factory-startup -P 1_modele.py` : FBX, `verification.txt`, `_cache/texels_2048.npz`
2. `blender -b --factory-startup -P polices.py` : lettres des planches
3. `python -I 2_peindre.py idees` puis `python -I 4_planches.py huit` : planche_8.png
4. `python -I 2_peindre.py finals` puis `comparer`, `python -I 4_planches.py quatre` puis `comparaison`, `python -I 5_livrer.py`

Fichiers : `outils_camos.py` (peinture 3D, toiles, export des cartes), `motifs.py` (petits dessins), `idees.py` (une fonction par
camouflage), `camos.py` (les 4 finis), `5_livrer.py` (icônes, fiche.json, contrôle), `3_rendre.py` (caméra du jeu), `planches_outils.py`.

## Pièges trouvés

- À l'import FBX, chaque pièce est tournée de 90° : il faut la remettre droite avant l'export, et remettre les normales à la main
  (`normals_split_custom_set`), sinon le lissage change (l'écart de normales montait à 1,9).
- Cuisson Cycles : joindre les 41 pièces avant (22 s au lieu de 2 min 40).
- OpenImageIO de Blender n'écrit pas de texte (pas de FreeType) : d'où `polices.py`.
- OIL SLICK : le vrai calcul d'interférence donne des boucles roses et vertes trop nombreuses (« écran cassé »). Remplacé par la
  suite des couleurs d'une nappe, dans le vrai ordre, étirée vers la pointe, avec 40 % de noir : c'est le noir qui le rend beau.

## Étape 1, jugement de la planche de 8 (à la vraie taille)

- OIL SLICK : le plus fort de tous de loin, au soleil comme à l'ombre. GARDÉ.
- DAZZLE : se reconnaît d'un coup d'œil, seul motif géométrique. GARDÉ.
- DOODLE : le seul blanc et le seul drôle ; crayon + gomme = une vraie idée de manche. GARDÉ.
- WILDFLOWER : le plus travaillé, le bleu nuit fait ressortir les fleurs même petites. GARDÉ.
- STICKER BOMB : très bien aussi (premier remplaçant), mais même famille que DOODLE (petits dessins) : un seul des deux.
- SUNBURST : beau bois, mais de loin on lit « lave » ou « braise ».
- DENIM : joli de près, bleu foncé et plat de loin, surtout à l'ombre.
- BANDANA : lisible, mais le motif cachemire fait « nappe ».

## Étape 2, tours d'autocritique

1. Gouttes de l'OIL SLICK = des yeux : retirées. Peinture du DAZZLE trop bosselée : grain divisé par 3. DOODLE : surligneur rose coupé
   par les crans, spirale devenue une tache, serpent illisible : retirés (couronne à la place). WILDFLOWER : ombelles blanches =
   taches : remplacées par des fougères.
2. DAZZLE : le milieu de lame se brouillait (corail et crème sur corail et crème) : triangle passé en noir et crème, éclats de
   peinture réduits d'un tiers. DOODLE : éclair collé au cactus : écarté ; papier un peu moins blanc pour garder ses détails au soleil.
3. (en 2048, vue 3/4) DOODLE : le grain du papier et de la gomme faisait « cuir » : divisé par deux. Studio trop sombre, les blancs
   étaient gris : éclairci. 1024 contre 2048 : aucune différence visible.
4. (après le retour de jeu sur GRIDLOCK) Peintures mates ou satinées, papier de DOODLE assombri, encre plus noire et plus épaisse,
   bleu nuit plus saturé.

## Retour de jeu du 31 décembre : le voile blanc

- Cause principale : `Eclat_Lame`, la copie blanche en Neon que `ArenaJeu.client.lua` (l. 4495-4509, 10442) pose sur `Teinte_Lame`.
  PAS la rugosité. Détail et preuves dans COMPTE_RENDU.md. À corriger dans le code du jeu pour les quatre `K_...`.
- Rendu d'épreuve : `python -I 2_peindre.py jeu` puis `python -I 4_planches.py soleil` (vue `jeu_grid` de `3_rendre.py`, option `voile`).
- Cartes gardées en 2048 (taille déjà installée).

## Reste à faire (hors de cette mission)

Correction du voile dans le code, renvoi des cartes changées (liste dans COMPTE_RENDU.md), contrôle dans Roblox.
