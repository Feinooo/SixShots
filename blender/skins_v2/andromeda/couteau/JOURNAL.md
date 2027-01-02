# JOURNAL : couteau ANDROMEDA (karambit, MYTHIC ; « Andromeda » / `K_Andromeda`)

Commande : `docs/skins_v2/DIRECTION_ARTISTIQUE.md` §0, §2, §4. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`. Images avec la capture du user : dossier privé
`SixShots_fichiers_prives/skins_v2/andromeda_couteau/` (jamais ici).

## OÙ J'EN SUIS

- [x] lectures, mesure de la capture, banc de la tenue (`banc_tenue.py`)
- [x] formes (`formes_andromeda.py`), maille (`outils_maille.py`, `build_andromeda.py`)
- [x] **VOLUMES PRÊTS** (2027-01-02, vers 3 h ; **FBX définitif à 3 h 55**) : `Knife_Andromeda.fbx` (11 518 triangles), pivots et `fiche.json` définitifs (7 articulations).
  Contrôles dans `verification.txt` : zéro arête ouverte, zéro rayon au travers de la lame, zéro collision sur les tours complets, repères du Classic à 0,000001 près.
- [x] **CARTES PRÊTES, FIGÉES** (2027-01-02) : base peinte à 4 h 33, couleurs à 4 h 34 - 4 h 36. Plus aucune retouche (demande du pilote).
- [x] **masques gris** `*_Emissif_Gris.png` (1 canal, maximum de R, V, B : Roblox n'en veut pas d'autre), base et 4 couleurs, 4 h 46 : `masques_gris.py`, à relancer après chaque peinture
- [x] `Andromeda_Icone.png` (pointe en bas à gauche comme les autres couteaux)
- [x] icônes des 4 couleurs, 4 h 47 - 4 h 48 (`planches_andromeda.py -- icones seules`) et `couleurs/PLANCHE_COULEURS.png` (les cinq icônes côte à côte)
- ATTENTION : les cartes envoyées à Roblox (relevé à 4 h 47) datent de 3 h 42 à 4 h 14, avant la version figée. Le FBX envoyé est le définitif.
- Les images de `rendus/` datent de 4 h 11 à 4 h 34 : FBX définitif, mais cartes d'AVANT la dernière retouche (raccord du disque, rayons du collier, laque). Pas refaites : plus de
  rendu demandé. Pour les refaire : `passe_andromeda.py -- <vues>` puis `planches_andromeda.py -- icones couleurs finale` (les deux grandes planches n'ont jamais été lancées).

## Les fichiers

- `formes_andromeda.py` : tous les contours + LA TENUE (TILT, PENTE, CENTRE). `outils_maille.py` : moteur repris de lasttrain. `build_andromeda.py` : pièces, FBX, pivots.
- `verifier_andromeda.py` : contrôles -> `verification.txt`, `fiche.json`. `cuire_andromeda.py` -> `_cache/`. `palettes_andromeda.py` + `peindre_andromeda.py` -> cartes.
- `sans_blender.py` : la même maille avec numpy seul (contrôle, cuisson, rendu approché) : on ne dépend plus de la file d'attente pour régler.
- `rendre_andromeda.py` : rendus depuis le FBX et les cartes. `banc_tenue.py` : contours posés sur la capture (sortie dans le dossier privé).
- Ordre : `sans_blender.py maille` puis `cuire` ; `peindre_andromeda.py` (base), `peindre_andromeda.py couleurs` ; `masques_gris.py` ; `couleurs/assembler.py` ; Blender : `passe_andromeda.py -- modele <vues>`.

## Décisions

- **La tenue est dans la géométrie** : le plan du couteau est tourné de 24 degrés (la lame s'éloigne de l'oeil), le manche descend de 10 degrés vers la droite. L'anneau touche
  presque la face gauche du poing sans y entrer ; la lame sort derrière l'arête du bras et remonte.
- Notre poing est 70 px plus à gauche et 60 px plus haut que celui de la capture, et le bras penche plus : l'anneau suit le poing (56 % x, 65 % y au lieu de 58,6 et 68,2),
  la lame, elle, tombe presque exactement sur celle de la capture (un peu plus grande).
- Repère de dessin (x, u, v), x = -w : `fiche.json` donne les axes dans le repère du modèle ET dans celui de l'outil (`direction_outil`).
- L'orbite (second anneau) est inclinée de 40 degrés autour de l'anneau, plus large que lui : elle passe devant le col du manche et tourne dans son plan sans rien toucher.
  La planète est une perle sur ce fil ; elle a son petit anneau (jamais un croissant à côté d'une étoile seule).
- La galaxie du plat : un disque bombé `Galaxie` posé au plus large de la fenêtre ; disque et fenêtre lisent la même fonction de peinture, le raccord est donc exact au repos.

## La tenue : notre écran et la capture (1920 x 1080, en % de la largeur et de la hauteur)

| | capture | la nôtre | écart |
|---|---|---|---|
| centre de l'anneau | 58,6 / 68,2 | 56,1 / 65,3 | -2,5 / -2,9 |
| talon (bas de la garde) | 75,9 / 77,6 | 71,2 / 69,6 | -4,7 / -8,0 |
| pointe | 73,6 / 58,9 | 72,1 / 53,7 | -1,5 / -5,2 |

L'écart suit celui du POING : le nôtre est 70 px plus à gauche (-3,6 %) et 60 px plus haut (-5,6 %) que celui de la capture. Rapporté au poing, tout tombe à moins de
3 % de l'écran. Anneau et lame : 0 % dans la boîte du bras ; anneau, orbite et galaxie : 0 % cachés par le poing ; le bas du tranchant est caché à 18 %.

## Pièges trouvés en route

- **Lame repliée** : l'échancrure élargie dépassait la station suivante (s = 0,194 contre 0,178), d'où deux griffures noires. `build_andromeda.py` refuse maintenant des
  stations qui se croisent.
- **28 arêtes ouvertes** au bout de la fenêtre (faces aplaties) : la fenêtre garde 0,4 % de la largeur au lieu de zéro.
- **La planète touchait l'anneau** sur un tiers de son tour : orbite 0,432 -> 0,470, planète 0,066 -> 0,058. Plus petit jeu sur un tour : 0,013.
- Des traits en travers du second anneau faisaient du bambou : une gorge tout le long et des crans fins à la place.

## Autocritique sur images

1. (rendu argile) pose très proche de la capture ; collier percé, languette en tache, orbite trop près : corrigés.
2. (peinture à plat) la galaxie n'était qu'un S : bras secondaires pâles, halo, noyau plus large. Lisible à 47 px.
3. (vue du jeu) tache rose au milieu de la planète = un oeil : poussée au bord. Sillon de feu noyé dans l'or : lèvres sombres, lueur plus forte. Griffures : voir plus haut.
4. (à l'ombre) tranchant trop sombre : acier peint 140-182 -> 168-212, fil poli élargi. Manche trop uni : brume de nébuleuse, une orbite sur quatre en fil d'or.
5. (rendus Cycles, de près) un arc net au bas du disque Galaxie : l'ombre de contact et la vignette ne touchaient que la lame ; elles s'effacent contre le disque. Rayons du
   collier qui ondulaient (abscisse interpolée facette par facette) : calculés par l'angle autour de l'axe. Laque 0,38 -> 0,45 : le reflet du disque se voit moins.
6. (icône) lame toute blanche et couteau à l'envers des autres : lumière tournée de -0,5, pointe en bas à gauche.
7. (série de 5 kills, à l'ombre) galaxie tournée de 70 degrés, orbite de 40, planète de -120, lueur 2,4 : tout se lit, aucune fente.
