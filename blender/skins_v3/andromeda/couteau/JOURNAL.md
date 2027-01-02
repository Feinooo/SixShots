# JOURNAL : couteau ANDROMEDA v3 (karambit d'après la photo du user, MYTHIC ; « Andromeda » / `K_Andromeda`)

Commande : `docs/skins_v3/DIRECTION_ARTISTIQUE.md` §0, §1, §4. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`. Images avec la photo du user : dossier privé
`SixShots_fichiers_prives/skins_v3/andromeda_couteau/` (jamais ici).

## OÙ J'EN SUIS

- [x] relevé au pixel (`relever.py` -> `releve_andromeda.py`), tenue réglée avec la photo posée dans la vue du jeu (`banc_tenue.py`)
- [x] **VOLUMES PRÊTS** (2027-01-02, 9 h 05) : `Knife_Andromeda.fbx`, `fiche.json`, `verification.txt`, `formes_andromeda.py`. 8 450 triangles, 4 pièces, zéro arête ouverte.
  Écart avec la photo, mesuré sur le rendu (`comparer.py`) : 0,15 % de la longueur au pire, 0,3 px en moyenne. Le contour, l'échelle, le centre de l'anneau et la tenue sont DÉFINITIFS.
- [x] peinture de la base (3 tours : fil moins métal pour rester clair, étoiles deux fois moins nombreuses, ligne de meulage discrète)
- [x] icône (`Andromeda_Icone.png`, 1024, transparente : pointe en bas à gauche, anneau en haut à droite)
- [x] les 4 couleurs (`couleurs/`, `palettes.json`, `PLANCHE_COULEURS.png` : origine, Red Giant, Pulsar, Stardust, Wormhole)
- [x] passage final : `bash tout.sh` (cartes, masques gris, rendus, icônes, planche, écart avec la photo) ; `bash tout.sh modele` refait aussi le modèle

Pour relancer une seule chose : `peindre_andromeda.py [couleurs [Nom]]` puis `masques_gris.py` ; `passe_andromeda.py -- <vues> dossier=<essais>` ; `planches_andromeda.py -- icones [seules] [Nom]` ; `planche_couleurs.py`.

## POUR L'AGENT DES GESTES

Repère du modèle : comme `blender/Knife.fbx`. Outil Roblox = (-x, z, y). Tout est dans `fiche.json`.
- centre du trou de l'anneau : modèle (-0,585, -0,390, -0,290) ; outil (0,585, -0,290, -0,390). Avant (v2) : (-0,584, -0,584, -0,392).
- base du couteau dans le modèle : u (anneau vers lame), v (vers la pointe, en haut), w (normale du plat, vers l'oeil) : `fiche.json` > `base`. TILT 18 degrés (v2 : 24), PENTE 10.
- articulations `Avance`, `Bascule`, `Roulis`, `Anneau` : mêmes noms, mêmes parents, mêmes sens. `Anneau` emporte les 4 pièces. `Galaxie`, `Orbite`, `Planete` n'existent plus.
- le couteau est plus grand que le v2 : pointe à 3,50 studs de l'anneau (v2 : 3,0). Pour un tour complet sans toucher le bras : `Avance` 1,20 (v2 : 1,40).
- à l'écran au repos : anneau 58,1 % x, 66,2 % y ; pointe 76,8 % x, 49,8 % y ; le couteau tient dans x 1046 à 1523, y 538 à 836.

- série de kills : `fiche.json` > `galaxie` donne, dans le repère du modèle, le noyau, le chemin des bras (`bras_pointe`, `bras_garde`, `bras_anneau`) et les grandes étoiles.

## POUR L'AGENT DU SHERIFF

La même galaxie : `ciel_andromeda.py` > `ciel(U, V, palette, etoiles)` (couleur et lueur pour des points du plan) et `palettes_andromeda.py` (origine + 4 couleurs) ; pour un autre objet, refaire la liste `BRAS`.
`formes_andromeda.py` (numpy seul, avec `releve_andromeda.py` à côté) : `contour_griffe()`, `lame_rangs(s)` + `lame_point(s, q)` (la lame par sections : fil, gorge, ligne de meulage, dos),
`contour_anneau()`, `contour_manche()`, `quadrille(a, b)`, `stries(d)`, `torx(x, y)`, `PANNEAU`, `PLATINE`, `BARRE`, `VIS`, `POINT`. En studs, dans le plan (u, v).
Ne pas le modifier : le copier, ou l'importer.

## Décisions

- La photo montre le flanc w- ; notre flanc w+ (vers l'oeil) est son miroir. Tranchant du côté creux : en haut à gauche de l'écran.
- Échelle 1,64 stud pour 1000 px de photo : la garde, la languette au point rouge et le panneau strié sortent du poing ; l'anneau entier à gauche ; pointe sous le réticule et loin à droite.
- Fil d'acier : 0,034 stud au lieu de 0,020 sur la photo (la direction artistique demande 8 à 12 % de la hauteur) ; le contour ne bouge pas.
- Le manche est un relief vu de côté : tous ses contours sont des arêtes du maillage, l'épaisseur vient de `relief_manche()`. Ses zones ne se lissent pas entre elles (bords nets).
- Le ciel est une fonction du plan (u, v), la même sur la lame et l'anneau. Un grand bras sort du noyau, longe le dos et va jusqu'à la pointe ; son jumeau va à la garde ; un arc fait le tour de l'anneau.
- Fil d'acier à 62 % métal : à 100 %, il devenait gris-bleu sombre dès qu'il ne reflétait que le ciel ou l'ombre. Vis à 68 % pour la même raison.
- Laque : métal 0,25, rugosité 0,36. Manche : métal 0, rugosité 0,42 à 0,66.

## Pièges

- Étoiles : pas sur les tranches (elles s'étirent en traits), et deux fois moins qu'au premier essai (à la taille du jeu, elles faisaient du bruit).
- La ligne de meulage ne doit pas passer claire sur le noyau : on croit voir une rayure.
- Dans la photo, le seuil de gris suit l'ombre du trou de l'anneau : le relevé prend la couleur. Les aller-retour du contour (reflets) sont enlevés par `sans_retour()`.
- Reconstruire le modèle peut déplacer les planches de l'atlas : refaire la cuisson ET toutes les cartes, couleurs comprises (`bash tout.sh modele`).

## Pas vérifié

- Rien n'a été vu dans Roblox Studio (règle de la mission) : lueur réelle, normales et couleurs se jugent là-bas.
- L'icône et les rendus sont en EEVEE.
