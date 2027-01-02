# JOURNAL : Sheriff SWITCHBACK (modèle et textures)

Dossier : `blender/skins_v2/switchback/sheriff/`. Commande : `docs/skins_v2/DIRECTION_ARTISTIQUE.md` §0, §1 + `docs/bundles/CONTRAT_SHERIFFS.md`.
Ordre : `formes_switchback.py` (contours, mm) -> `pieces_switchback.py` (pièces) -> `sans_blender.py fiche` (+ `deplier_numpy.py`) -> `controle_numpy.py` -> `ombre_numpy.py` -> `peindre_switchback.py` -> `couleurs_switchback.py` (tout en Python seul, 8 minutes)
-> Blender : `build_switchback.py -- modele` (FBX, .blend, contrôles) -> `tout_switchback.py` (rendus) -> `planche_switchback.py`.

## OÙ J'EN SUIS
- [x] formes, pièces, fiche.json. **VOLUMES PRÊTS** (2027-01-02, 03:09) : pivots, axes, longueur des bras et fiche.json sont DÉFINITIFS.
- [x] **FBX DÉFINITIF** : `Sheriff_Switchback.fbx` de **04:45:29** (celui de 04:34 est périmé : son dépliage ne va PAS avec les cartes de 04:41). Il va avec `fiche.json` (04:45:28) et les cartes de base de 04:41.
  Relu seul : 15 pièces, 19 322 triangles, 10 repères dont `Marqueur_AxeManche_G` et `_D`, à moins de 0,2 mm de la fiche ; bras rejoués depuis la fiche tous les 5° : 0 contact. Contrôles de Blender : 0 erreur.
- [x] **CARTES PRÊTES** (base 04:41, 4 couleurs 04:42 à 04:44), icônes, rendus, planche des cinq, compte rendu. Figé à la demande du pilote : ne plus toucher au FBX ni aux cartes de base.
- Reste, seulement si on le demande : rendus de vitrine en Cycles (`tout_switchback.py -- vitrine paire ech=48`).

## POUR L'AGENT DES GESTES (tout est dans fiche.json)
- `Manche_G` (X+, flanc gauche du joueur) et `Manche_D` (X-) : pivot (±13,5 ; -159 ; 65,5) mm, axe (1, 0, 0) pour LES DEUX, main droite : + = le bout libre monte, passe au-dessus du canon, par l'avant, revient par-dessous.
- FBX modélisé à 0 degré = la pose de repos (couchés le long du canon). Aucune butée, dans les deux sens, même barillet ouvert, même avec des angles différents à gauche et à droite.
- En visée : rester entre -10 et +10. Trou du bout (arcs d'argent) : `bouts` dans la fiche, à 92,6 mm du pivot.
- Chien 0 à 28, détente 0 à 26, grue 0 à 80 : comme les autres Sheriffs.

## Décisions
1. **L'arme est le couteau de la photo, plié à la prise** : canon = la lame (dos droit puis creusé, ventre plein, pointe qui remonte), crosse = les deux manches refermés avec un vrai jour entre eux. La pointe de la lame EST le guidon. Hausse : deux ailerons courbes percés d'un petit trou (le cran noir anguleux a été refusé).
2. Proportions relevées sur la photo (redressée de 47°) : trou du haut à 24 % du manche, rainure pilule de 41 à 85 %, flèche 6,7 %, biseau 42 % de la largeur de lame, contre-tranchant sur les derniers 45 %, deux encoches, goujon, éperon.
3. La vis six pans du manche arrière est l'axe du chien (0 ; 21 ; 41).
4. Bras (`Manche_G`, `_D`) : pivot à (±13,5 ; -159 ; 65,5), longueur vis -> trou du bout 92,6 mm. Ils vivent dans deux tranches (10,4 < |X| < 16,8) où RIEN d'autre n'existe dans un rayon de 101 mm : tour complet libre, dans les deux sens.
5bis. (retour du pilote, 03:00) LE CANON est un vrai tube d'acier (R 9,8, âme 5,7), du barillet à la bouche, dans l'axe de la chambre du haut, encastré dans la lame ; deux gorges, couronne fraisée, vrai trou. La lame est fendue dans son épaisseur pour ne pas boucher l'âme. Repère `Bout` au centre du trou.
5. Ligne de visée à Z 90,0 (tolérance du contrat), comme les derniers Sheriffs : lire le repère `Visee`.
6. Tout est en volumes fermés (`plaque`, `lentille`), aucun booléen ; la lame est un seul maillage à sommets partagés.

## Outils d'essai (la file d'attente de Blender dépasse l'heure)
- `sans_blender.py [fiche]` : construit toutes les pièces en Python seul (bmesh et la triangulation sont imités), contrôle les arêtes et le jeu des bras, écrit `_cache/libre.npz`.
- `apercu_numpy.py <png> <vues> uni|noir|peint|cartes` : rendu d'essai ; « peint » calcule la peinture au pixel, sans UV ni cuisson.

## Autocritique (images regardées)
1. v1, silhouette en noir plein : « lame + deux manches » tout de suite, mais la bouche du canon se perdait dans la pointe. -> décision 5bis.
2. v2, volumes unis : barillet et jour entre les manches bons ; biseau presque noir, cran de mire anguleux. -> biseau d'acier sombre brossé (94 à 150), hausse en deux ailerons percés.
3. p2 à p5, canon réel et carcasse : tube, gorges, couronne ; 22 contacts entre pièces fixes et mobiles relevés par Blender (talon de la lame, oeil, grue, pontet). -> talon arrêté à Y -49,6, oeil sans sa queue, dessous dégagé, détente raccourcie de 1,7 mm : 0 contact.
4. Vue du jeu x3 (04:10, puis 04:34) : bras, trous de la bande, barillet et vraie bouche se lisent ; titane trop uni -> satin dans la longueur ; usure en pointillé le long des rainures -> distance aux arêtes des facettes voisines aussi.
5. Visée, à la taille du jeu : la pointe claire disparaissait sur le ciel. -> grain de laiton dans une bague sombre, sous la ligne.
6. Paire (04:35) : mêmes teintes, même dessin. Le plat de la lame était un peu plus gris que celui du couteau -> +8 %.
7. Dernier passage (04:46) : le grain de mire se voit sur le ciel, l'usure des rainures est continue, les cinq couleurs se distinguent d'un coup d'oeil et vont avec leur couteau.

## La paire (`rendus/paire.png`)
Mêmes teintes ? Oui. Même univers sans lire le nom ? Oui : trous, rainures pilule, vis six pans, biseau sombre, contre-tranchant clair. Lequel fait le moins cher ? Le Sheriff, de peu : le bras couvre la moitié de la lame, la carcasse a de grandes faces unies.
