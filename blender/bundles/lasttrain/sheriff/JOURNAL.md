# JOURNAL, Sheriff LAST TRAIN (modèle et textures)

Dossier : blender/bundles/lasttrain/sheriff/. Ordre des scripts : build (pièces, atlas, FBX, fiche, contrôles), cuire, peindre, rendre.

## Décisions
- Tout est en volumes fermés (aucun booléen), cotes dans formes_sheriff.py, lues par le modèle ET par la peinture.
- Cylindre à vapeur et crosse de piston à |X| 22 pour passer devant la roue porteuse ; dôme à Y -142 (et non -135) pour ne pas mordre la 3e bande.
- Toit de la cabine à Z 91,4 : la couronne de la cheminée (92,5) se voit au-dessus en visée, le guidon (94,2) la dépasse.
- Flanc droit = miroir du gauche (mêmes texels), sauf la chaudière et les lettres, lisibles des deux côtés.

## Tour 1 (volumes, 21 h 10) : ce que je vois
- vue_jeu : locomotive ET revolver se lisent tout de suite. MAIS le feu du flanc est invisible : à 60° les barreaux profonds le cachent. Je le remonte à 1,4 mm de la tôle, barreaux plus fins.
- Barillet : un tambour rouge lisse. Gorges plus étroites et plus creuses, nervures d'acier entre elles : il redevient un barillet.
- Crosse : un manche d'outil, trop mince. Ventre, creux du pouce et talon plus larges.
- Chasse-pierres : il pend sous une boîte vide. Le longeron descend derrière lui et le porte.
- Dos : grand panneau vide sous les arches. Une grille de cendrier, basse et large, qui rougeoie aussi.
- Visée : lame d'acier perdue sur le ciel. 3,2 mm de large, face arrière émaillée de rouge.
- 28 000 triangles : à ramener sous 20 000.

## Tour 2 (volumes, 21 h 20)
- vue_jeu : le feu se lit au flanc et au dos, le barillet est redevenu un barillet (nervures d'acier, gorges rouges). 19 900 triangles, aucune collision du train, du barillet, de la grue.
- En visée, le dos devient UN VISAGE : deux yeux, un nez, et ma grille de cendrier fait la bouche. Je l'enlève, et j'allonge les deux arches jusqu'à Z 25 : ce sont des grilles de foyer, plus des yeux.
- Visée : la couronne de laiton colle au guidon. Couronne à 91,5 (au lieu de 92,5) : la lame la dépasse de 2,7 mm.
- Reste : collet du chien trop large pour son passage (au repos) ; corrigé.

## VOLUMES PRÊTS (21 h 22)
fiche.json est définitive : repères, pivots, bielles (formules, manetons, table de contrôle), fumée, série du foyer. Les pivots ne bougeront plus.
19 708 triangles, 29 pièces, 0 erreur de maillage, 0 collision : train tous les 5° (flancs décalés de 90°), barillet, grue 0 à 80°, chien 0 à 29°, détente 0 à 26°.
Roue_*_1 et _2 : 1 tour = 1 tour du train ; Roue_*_3 : x 1,85227 (elle est plus petite). Pièces du jeu : voir « triangles » dans fiche.json.
Étape suivante : la peinture (cuire, peindre), puis les rendus.

## Tour 3 (volumes, 21 h 30, avec le retour du pilote)
- Les arches hautes se lisent comme des grilles de foyer. Mais les deux rivets de laiton sous le toit et la boule du chien font encore un visage : rivets enlevés, remplacés par des rangées de petits rivets de fonte, peints.

## Tour 4 (première peinture, 21 h 50)
- vue_jeu, vue_ads : plus de visage ; les grilles rougeoient même à froid (70,16,6). 
- paire.png : mêmes teintes (mêmes chiffres, mêmes bruits, même échelle), même univers sans lire. Le moins cher des deux était le Sheriff, pour deux raisons : les montants de la cabine étaient de grandes
  barres de laiton plates (le couteau a des cadres moulurés), et les barreaux, éclairés de face par le reflet, se fondaient dans le feu.
  -> montant de laiton aussi à l'avant de la cabine, deux gorges dans chaque montant et moulure ; face des barreaux sombre, flancs éclairés.
- Trop propre pour une machine de 1890 : graisse en bas du châssis, coulures de rouille sur la cabine, suie derrière la cheminée et sur le toit.
- La couture de la chaudière coupait un numéro : tournée sous le longeron.

## Tour 5 (22 h 05)
- vue_jeu_5kills : le foyer explose d'orange entre des barreaux sombres, la tôle autour rougit ; c'est la preuve du MYTHIC à la vraie taille. « N° 5 » se lit. Montants moulurés : la cabine a l'air d'une vraie tôlerie.
- 19 732 triangles, 0 collision, 0 erreur après l'ajout du montant.

## Tour 6 (22 h 30) : retour du pilote après l'essai DANS LE JEU (validé ; un seul défaut, l'acier crayeux)
- Acier (bandages, rail, barillet, pontet, bielles) : 20 à 27 % plus sombre en moyenne (mesuré sur la carte), plaques ternies, griffes, creux gras, arête claire ; gorges tournées et cadre fraisé sur les nervures du barillet ;
  bande de roulement polie au milieu du rail. Les autres matières n'ont pas bougé d'un texel (contrôlé, à cette étape).
- `LastTrain_Emissif.png` est devenu un MASQUE GRIS, au format de celui du couteau : avant, l'orange était déjà dans la carte ET dans EmissiveTint, et aucune couleur bleue, verte ou rose n'aurait pu s'allumer.
  À renvoyer avec la carte de couleur. Dans mes rendus, la lueur est maintenant multipliée par la carte de couleur, comme dans Roblox.
- Étape 8 lancée : `../couleurs/palettes_sheriff.py` lit les palettes du couteau (aucun chiffre recopié) ; seuls les dessins de matière sont refaits sur les formes du Sheriff (losanges, neige, veines, plumes, iris).

## Tour 7 (22 h 45) : la paire et l'icône, qualité finale
Les 3 questions du contrat, devant `rendus/paire.png` et `paire_detail.png` :
1. Les teintes sont-elles les mêmes ? Oui : mêmes chiffres, même lumière, mêmes matériaux. Fonte bleu nuit, rouge des roues, laiton, bois et feu se confondent d'une arme à l'autre. Une seule différence voulue :
   les lettres de la chaudière sont plus claires que celles de la lame (arête polie + cerne noir), sinon « N° 5 » ne se lisait pas à la taille du jeu.
2. Même univers, sans lire ? Oui : porte du foyer, roues à cinq rayons et contrepoids, bielle, cheminée, pommeau-tampon rouge sont les mêmes objets, à la même taille.
3. Lequel a l'air moins cher ? Le couteau a la plus belle matière (sa grande lame brossée) ; le Sheriff gagne par la mécanique. Son point faible est le grand flanc lisse de la cabine sous le foyer ; rivets et coulures le tiennent.
Icône : même angle, même lumière, même remplissage que celle du couteau.

## Tour 8 (23 h 10) : base finie, premières images des 4 couleurs
- Base : tous les rendus de la livraison sont faits (jeu x4, visée x2, vitrine x5, mécanique x6, paire, comparaison). Essai d'icône éclairée comme le ciel « vitrine » du couteau : dessous éclairé, dessus noir ; rejeté, retour à la lumière du dessus.
- Snowplow : le plus réussi du premier coup (bandes de sécurité, neige sur la cheminée et le dôme). Golden Spike : les losanges partout faisaient de l'osier -> gravure seulement dans des panneaux encadrés d'un filet, le reste en or lisse.
  Night Owl : plumes sur les petites pièces = bruit -> seulement sur les grandes tôles, traits plus doux. Turquoise : veines trop régulières -> par bancs, avec de la pierre pure entre eux ; lettres d'argent plus franches.

## Tour 9 (23 h 35) : fin
- Les 4 couleurs sont finies et comparées au couteau dans la même couleur : même matière, mêmes teintes, même feu. `meca` emportait vitrine_hero et vitrine_profil (même nom de fichier) : corrigé, les deux images refaites.
- `monter_en_direct` essayée en arrière-plan : 29 pièces, un objet témoin intact. `.blend` réenregistré avec le matériau à masque gris. Le FBX est resté celui de 22 h 03.
- Reste : rien de mon côté. Cartes à renvoyer par le pilote (voir COMPTE_RENDU, point 7).
