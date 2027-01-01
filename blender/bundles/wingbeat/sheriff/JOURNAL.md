# Journal : Sheriff WINGBEAT (id `Wingbeat`)

## État (au fil de l'eau)
- [x] Lu : direction artistique, contrat, contrat commun, skill, leçons, couteau (scripts + images), Mosquito, Pirate, méthode LAST TRAIN.
- [x] ÉTAPE 1 : volumes + fiche.json (pivots) : VOLUMES PRÊTS
- [x] ÉTAPE 2 : peinture (palette en paramètre)
- [ ] ÉTAPE 3 : rendus, icône, contrôles

## Décisions
1. Caméra du jeu, calculée : vers l'aile droite, elle vient de (0,41 ; 0,86 ; 0,31). Une aile droite PLATE n'est visible qu'au-delà de 52° :
   au repos (26°) on n'en verrait rien. Les ailes sont donc **cambrées** (30° de plus au bord qu'à la charnière) : elles s'ouvrent en corolle, et
   à 165° leurs bords se rejoignent presque au-dessus du canon, comme un papillon posé.
2. Aile = contour exact du manche du couteau (`AILE`), 96 mm pour 1 unité en long, 91 en haut ; même dessin de nervures ; points plus gros et moins nombreux (DA).
3. Tout ce qui est « panneau » (ailes, dos, crosse) sort d'une seule fonction : cadre chanfreiné, cellules creusées, comme `flasque` du couteau.

## VOLUMES PRÊTS (2027-01-01, 21 h 35)
Les repères et les pivots de `fiche.json` sont DÉFINITIFS. À savoir pour les gestes :
- Charnières : droites parallèles à Y, en (±10,5 ; -131 ; 73) mm. G : axe (0,-1,0) ; D : axe (0,1,0). Angle positif = l'aile s'ouvre, sur les deux flancs. 0 = plaquée = pose du FBX ; 165 = relevée.
- L'aile 2 passe SOUS l'aile 1 : elle peut traîner jusqu'à 12° à l'ouverture, mais ne doit jamais être plus ouverte que l'aile 1 de plus de 1°.
- Chien (0 ; 21 ; 41), 24°. Détente (0 ; -7,5 ; 11,5), 26°. Grue (9 ; -45,5 ; 14), 80°. Centre du barillet (0 ; -18,5 ; 46,5).
- **Ligne de visée à Z 90,0** (et non 94,2) : dans la tolérance du contrat (± 6 mm), comme le Mosquito (89,0) et le Pirate (89,4). À 94,2 le guidon devenait une corne de 20 mm. Lire le repère `Visee`, ne pas écrire le chiffre en dur.
- Les ailes sont plus larges que dans la DA (54 mm au lieu de 40) : voir tour 1.

## Tours de critique
**Tour 1 (21 h 11, volumes, `vue_jeu`)** : on lit « revolver », pas encore « ailes » : à 40 mm de large l'aile gauche ne fait que 19 px de haut à l'écran, la droite est invisible au repos. Guidon en corne.
Barillet en boîte. -> ailes élargies à 54 mm, cambrées de 32° et penchées vers le joueur ; facettes du barillet adoucies.
**Tour 2 (21 h 26)** : l'aile gauche se lit tout de suite, les deux à 66° ; le dos fait un papillon fermé, le barillet de jade attire l'oeil. À reprendre : aile droite presque de chant à 26° (elle se montre à partir d'environ 36°) ;
guidon encore trop haut et trop fin -> ligne de visée à 90, guidon large à la base qui prolonge la feuille ; cellules du dos trop étroites -> cadre aminci ; percuteur d'acier qui fait un trou clair -> laque ; antennes plus écartées.
**Tour 3 (21 h 54 à 22 h 14, première peinture + PREMIER ESSAI DANS LE JEU par le pilote)** : ailes, jade, feuille, antennes, chien : validés. Le dos est noir : le fond des cellules était à 0,05 mm SOUS la peau de la carcasse (enterré) ;
ce n'était pas la peinture. -> plaque du dos relevée de 0,85 mm, cadre et nervures amincis, même ambre et même lueur que les ailes. Laque du corps en trou noir -> (34, 32, 38), métal 0, liseré clair aux arêtes (le cadre des ailes reste celui du couteau).
Ambre trop plat : la distance au bord plafonnait à 1,6 mm -> vraie distance, coeur lumineux comme le couteau. Points blancs du flanc supprimés (double rang confus à côté de ceux du dos). Jade éclairci pour tomber sur la médiane du couteau.
**Tour 4 (22 h 50, `vue_jeu` avec le dos repris)** : deux papillons se lisent du premier coup (ailes ouvertes devant, ailes fermées au dos). Collier de crosse mangé en dents de scie par le ventre de la carcasse -> élargi ;
cellule en éclat de 3 mm près de la vis de crosse -> supprimée ; ronds de micro-écailles visibles sur la laque claire -> trois fois plus légers ; taches sombres au dos de jade de l'aile arrière -> remplacées par les nervures de l'aile.
Essayé puis retiré : des nervures de laque en relief sur l'épaule (on lisait des moustaches).
**Tour 5 (22 h 55, `paire`)** : 1. Mêmes teintes ? Oui : orange médian (225, 100, 7) contre (224, 93, 5), or (215, 165, 72) contre (216, 166, 72), blanc identique ; seule la laque du corps est plus claire que celle du couteau, exprès (jeu).
2. Même univers sans lire ? Oui : même aile, mêmes nervures, mêmes points, même feuille gravée, mêmes vis fendues cerclées d'or. 3. Lequel a l'air moins cher ? Le Sheriff, d'un cheveu, au flanc de la carcasse : une grande plage de laque unie
à côté du couteau couvert de motifs. Gardée unie : elle fait ressortir le jade et le dos, et le reste est déjà chargé.
**Tour 6 (23 h 15, `paire` refaite)** : collier net, laque lisse, jade et nervures au dos des ailes ; la paire tient. Goutte du guidon passée du blanc à l'ambre (le blanc se perdait dans le ciel).
Carte émissive refaite en MASQUE GRIS (comme le couteau) : la teinte vient du jeu, par pièce. Modèle et dépliage refaits à 23 h 06 : FBX et cartes vont ensemble.

## LES 4 COULEURS (23 h 08 à 23 h 20), dossier `../couleurs/`
Teintes du couteau au chiffre près ; motifs réécrits en mm (bande du morpho, lunes, verre, yeux à la place exacte du couteau, et aussi sur le dos et la crosse). Choix à moi : laque du corps (Morpho bleu nuit, Luna prune, Glasswing cuivre plus sombre
que le cadre des ailes pour qu'elles ressortent, Peacock brun), barillet (brun à ocelles ; lilas ; nacre champagne ; bleu), argent clair pour le Glasswing. Métal refait pour Morpho et Glasswing seulement.

## TOUT EST SORTI (23 h 41)
Le lancement de 23 h 18 s'était arrêté à la première étape (« Cannot overwrite used library » : Blender refuse d'écrire sur un .blend dont il vient de prendre les objets ; le lanceur rend quand même 0). Corrigé dans `tout_wingbeat.py`
(on écrit sous un autre nom, puis on remplace ; une étape ratée n'arrête plus les autres ; bilan à la dernière ligne). Relancé : 6 minutes, toutes les étapes faites. Seules `vitrine_profil` et les `vue_*` n'ont pas été refaites (23 h 08 à 23 h 13 : même modèle).
**Tour 7 (les 4 couleurs sous une vraie lumière, `../couleurs/planche_couleurs.png`)** : les 4 paires tiennent. Le cuivre du Glasswing est bon en studio et au dos ; en plein soleil, à 26°, son aile gauche pâlit (verre et cuivre se rapprochent) ; à 66° elle se lit bien.
Icônes : même cadrage que Big Catch et Last Train. Voisins (`rendus/comparaison.png`) : pas de confusion avec le Mosquito, ni en couleur ni en silhouette ; mais à 26° la silhouette noire seule dit « canon large » plus que « ailes » : c'est l'orange qui fait l'aile.
Mécanique (`rendus/meca_*`) : tir, barillet à 30°, barillet sorti, ailes à 0, 90 et 165° : rien de faux à l'oeil. `monter_en_direct` : essai à blanc réussi sans fenêtre (23 pièces), pas encore dans le Blender du user.
