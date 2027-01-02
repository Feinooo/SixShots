# JOURNAL : Sheriff BLACKTHORN (EPIC), modèle et textures

Dossier : `blender/skins_v3/blackthorn/sheriff/`. Commande : `docs/skins_v3/DIRECTION_ARTISTIQUE.md` §0, §2 + `docs/bundles/CONTRAT_SHERIFFS.md`. Outils repris du Sheriff SWITCHBACK.
Ordre : `formes_blackthorn.py` (contours, mm) -> `pieces_blackthorn.py` -> `sans_blender.py fiche` (+ `deplier_numpy.py`) -> `controle_numpy.py` -> `ombre_numpy.py` -> `peindre_blackthorn.py` -> `couleurs_blackthorn.py` (tout en Python seul)
-> Blender : `build_blackthorn.py -- modele` -> `tout_blackthorn.py` -> `planche_blackthorn.py`.

## OÙ J'EN SUIS
- [x] **VOLUMES PRÊTS** (2027-01-02) : `Sheriff_Blackthorn.fbx`, `fiche.json`, `triangles.txt`. 13 704 triangles, 14 pièces, 0 arête ouverte, 0 normale de dos, 0 collision. Les pivots ci-dessous sont définitifs.
- [x] peinture de la base, émission du biseau (vue allumée dans `rendus/braise.png`)
- [x] paire, 8 tours d'autocritique
- [x] icône (Cycles 40, exposition 0,95)
- [x] 4 couleurs, leurs icônes, `couleurs/palettes.json`, `couleurs/planche.png`
- [x] `COMPTE_RENDU.md`
- [ ] jamais vu dans Roblox : à regarder au soleil et à l'ombre, puis régler la force de l'émission à 5 kills

## POUR L'AGENT DES GESTES : les pivots (repère Blender en mètres : X+ = flanc gauche en jeu, -Y = avant, Z = haut ; règle de la main droite)
| Pièce | Point | Axe | Course | Rôle |
|---|---|---|---|---|
| `Baionnette` (`Marqueur_AxeBaionnette`) | (0, -0,184, 0,0295) | (-1, 0, 0) | 0 à **185,6 degrés** | 0 = repliée dans la fente sous le canon (pose du FBX, du repos et de la visée) ; + = la pointe descend, passe sous l'arme, s'ouvre vers l'avant ; 95,6 = droit vers le bas ; 185,6 = à l'horizontale, droit devant, sous la bouche, fil en bas, dents en haut |

Zéro contact de 0 à 185,6, barillet fermé ou ouvert (0 à 80 degrés). Jamais moins de 0 ni plus de 185,6, jamais ouverte en visée. Rayon balayé : 105 mm.
Chien (armé 24, testé 28), détente (26), grue (80), barillet (60 par tir) : comme les autres Sheriffs. Points utiles dans `fiche.json` : pointe et fil de la baïonnette, `biseau.points` (le fil du canon, de la garde
à la bouche, pour les étincelles de meule de la série de kills).

## AUTOCRITIQUE (sur image, à la taille du jeu puis de près)
1. Volumes en couleurs unies : revolver lu d'abord, lame ensuite. Défauts : la lame faisait une marche autour du tube (ouverte en V, cachée dans sa peau), le bouclier derrière le barillet était plissé (points sur sa rondeur), la pointe des plaquettes était fripée.
2. Première peinture, sans ombre : la gorge du bas était un néon blanc, le contre-tranchant une tôle nuageuse (brossé long, moins clair), les dents de la baïonnette n'étaient pas meulées.
3. Première paire avec le couteau : même arme à l'évidence, mais chaque arête de la carcasse avait un trait clair continu et des coches aux coins (dessin au feutre). Les arrondis lissés ne comptent plus comme arêtes ; l'usure va au milieu des rondeurs, par plages.
4. Visée : guidon trop mince et grain de laiton invisible (guidon 4,8 mm, grain 3,4 mm). Dos des plaquettes : stries claires (même cause qu'au tour 3).
5. Recalé sur la peinture finale du couteau : halo clair le long du biseau, biseau et fil plus clairs et moins métalliques, marque gravée avec un bord dans l'ombre et un bord dans la lumière, toile plus fine (les gros fils faisaient des écailles).
6. Dessus de la garde : la bande perçait la garde de quelques dixièmes et dessinait deux petits rectangles clairs (garde relevée à Z 85,4, bande et dos abaissés).
7. Icône trop sombre à côté de celle du SWITCHBACK (clarté 0,32 contre 0,37) : exposition montée, 0,37 maintenant. Toile poncée sur les chants ronds des plaquettes, elle y faisait des écailles.
8. À l'ombre, le dos de la carcasse tombait à 27 sur 255 (fond 112) : trou noir. Carcasse et grue éclaircies (x 1,20 à 1,36) et un quart de métal en moins : 34 à l'ombre, 61 au soleil, 79 sur sol clair. Pas plus, sinon elle ne va plus avec la garde du couteau.

## LA PAIRE : les trois questions du contrat (sur `rendus/paire.png`)
- Les teintes sont-elles les mêmes ? Oui : mêmes fonctions et même palette que le couteau. Seule la carcasse est un peu plus claire que la garde, exprès (tour 8).
- Reconnaît-on le même univers sans lire ? Oui : le contour de la lame, les dents, la gorge, le biseau, la toile verte, les boulons fendus et la marque se répondent un à un.
- Lequel a l'air moins cher ? Le Sheriff, d'un rien : sa carcasse a de grandes faces unies, alors que chaque partie du couteau porte un détail.

## DÉCISIONS
- Canon = lame du Bowie (plat noirci, gorge, grand biseau clair, clip, dents entre la garde et l'épaule) ; le guidon est la plus grande des dents ; le tube rond sort du nez de la lame : revolver d'abord.
- La garde du couteau devient la plaque en travers à l'avant de la carcasse, son quillon du bas prolonge le pontet. Crosse : deux plaquettes, deux boulons fendus, pommeau à bec et téton fileté.
- Marque au barillet à six trous : poinçonnée sous l'arrière du barillet, sur les deux flancs (elle remplace le dessin de la photo).

## PIÈGES
- La baïonnette couchée monte de 5,6 degrés vers l'arrière : l'horizontale ouverte est à 180 + 5,6.
- L'avant de la lame s'ouvre en V caché dans la peau du tube (`SORTIE`), sinon une marche verticale se voit sur les flancs.
- Le bord d'avant du bouclier (derrière les culots) doit porter des points sur sa rondeur, sinon de grands triangles le coupent et les normales passent derrière.
- L'arrondi des plaquettes se resserre vers leur pointe du haut, sinon il se replie.
- Les cartes de couleur partent de la peinture de la base : toute retouche de `peindre_blackthorn.py` oblige à relancer `couleurs_blackthorn.py`, puis les icônes.

## REFAIRE
Peinture seule : `peindre_blackthorn.py` -> `couleurs_blackthorn.py` -> `lancer_blender.sh tout_blackthorn.py -- blend ech=16 jeu x3 vitrine paire braise meca` -> `... -- ech=16 couleurs` -> `... -- ech=40 icone` -> `... -- ech=40 icones` -> `planche_blackthorn.py`.
Volumes : toute la ligne « Ordre » du haut, puis `tout_blackthorn.py -- verif`. Comparaison avec les autres Sheriffs : `tout_blackthorn.py -- comparaison`.
Moins de 20 échantillons = EEVEE, 20 et plus = Cycles.
