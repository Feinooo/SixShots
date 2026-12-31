# ALL ABOARD et END OF THE LINE : les deux finishers du LAST TRAIN (id interne LastTrain)

- **ALL ABOARD** (chaque kill, 2,00 s) : une petite locomotive de fonte sombre sort d'un rond de vapeur, se glisse sous la victime figée et l'emmène,
  assise à l'avant, bras en l'air.
- **END OF THE LINE** (5 kills d'affilée et plus, 3,20 s) : des rails filent devant le tueur, le sifflet, la victime saute dans une bouffée, le train
  entier passe, et on la retrouve à la fenêtre du dernier wagon, qui fait signe.

**État : retouché puis posé et jugé en jeu le 2026-12-31 (GRIDLOCK, plein soleil).** Vu : les deux finishers, deux adversaires lisibles 5 et 10 studs
derrière les wagons, victime cachée par un mur, pied d'un mur, rafale de 4 kills, kill refusé (corps rendu en 0,05 s), couleurs Night Owl et Snowplow.
Ajout du pilote : `FROLE`. Quand la voie pivote au pied d'un mur, elle passe tout près des yeux du tueur ; à moins de 4 studs, la locomotive est translucide.
Ids en ligne : modèle 107039052192931, LT_Bouffee 124907795471858, LT_Rond 80901117081598.

## 0. La retouche du 2026-12-31 (planche : `etude/0_avant_apres.jpg`)

**À renvoyer en ligne**

| Fichier | À renvoyer ? | Ensuite |
|---|---|---|
| `LastTrain_Effets.fbx` | **oui** | remplace `ReplicatedStorage.LastTrainEffets`. Pièce nouvelle : `Loco_Chaudiere_Laiton`. Pièce supprimée : `Rond` |
| `LT_Bouffee.png`, `LT_Rond.png` | **oui** | mettre les deux nouveaux ids dans `IMAGES`. En attendant, les anciens marchent, en plus gris |
| `LT_AllAboard`, `LT_EndOfLine` (sons) | non | ids déjà dans le module |
| `FinisherLastTrain.lua` | à poser | **en même temps que le FBX** : le nouveau module avec l'ancien modèle ne trouve pas le laiton, et il n'y a plus de finisher |

**Ce qui change**

- **La locomotive est un objet plein** : fonte bleu nuit opaque, laiton et roues sans néon. Le néon ne reste que sur quelques lignes, le foyer, les
  fenêtres, le fanal et la bielle. Les facettes venaient des couleurs de sommets, calculées face par face : elles suivent maintenant l'arrondi.
- **Les ronds sont de la vapeur** : plus de maillage. Une image douce sur une plaque invisible, et des bouffées posées une à une sur son tour. Vue par la
  tranche, l'image s'efface (elle ne ferait qu'un trait) : de côté, un rond n'est plus que quelques bouffées en cercle.
- **Les wagons sont plus transparents** : volumes et vitres 0,22, arêtes 0,45 (avant : 0,35 à 0,42, et 0,70).
- **Qui ne voit pas la victime n'a qu'une voie courte** : au plus 4 studs de chaque côté (`CONFORT`), au lieu de 10 ou 18.
- **Couleurs** : aucune constante renommée ni ajoutée. `VAPEUR` passe de 206,212,222 à **246,249,255**, le repère « vapeur » qui existe déjà dans
  `CouleursSkins` et dans les quatre palettes. `AMBRE` sert aussi au laiton, `BRAISE` aux roues pleines.

**La locomotive cache-t-elle un adversaire ?** `etude/couverture.py` tire des rayons depuis l'œil du tueur sur le vrai modèle. Durée pendant laquelle
un point est caché, au pire (demandé : 0,12 s au plus) :

| | adversaire 5 studs derrière la voie | 10 studs derrière |
|---|---|---|
| END OF THE LINE, tueur à 5,5 studs | 0,120 s | 0,111 s |
| END OF THE LINE, tueur à 8 studs et plus | 0,116 s | 0,109 s |
| ALL ABOARD à 50 studs/s, tueur à 5,5 studs | 0,110 s | 0,098 s |
| ALL ABOARD à 50 studs/s, tueur à 8 studs et plus | 0,119 s | 0,109 s |

Un adversaire entier n'est caché à plus de 70 % que 0,093 s au pire. Ce calcul ne compte ni la vapeur ni la victime, et suppose que ni le tueur ni
l'adversaire ne bougent : quelqu'un qui court dans le sens du train reste caché plus longtemps. **Quand la voie est trop courte pour cette vitesse,
la locomotive devient translucide** (0,45, arêtes 0,60) : mur à 4 ou 5 studs, couloir, victime cachée.

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherLastTrain.lua` | le module, à poser dans ReplicatedStorage (ModuleScript « FinisherLastTrain ») |
| `LastTrain_Effets.fbx` | le train : 19 maillages + 3 repères, toutes les pièces du train en gris. Fait par `train.py` (relançable), mesures dans `fiche.json` |
| `LT_Bouffee.png`, `LT_Rond.png` | 256 x 256, en gris (le code les teinte) : une bouffée, un anneau de vapeur. Faites par `textures.py` |
| `etude/0_avant_apres.jpg` | l'ancien et le nouveau train, sur fond clair et sur fond bleu, écran du tueur et de côté |
| `etude/1_` à `9_*.jpg`, `etude/film_*.mp4` | les deux déroulés : écran du tueur, de côté, à 40 studs, cas difficiles (7 et 8, une rangée par cas : mur à gauche, couloir, plafond bas, victime en l'air, victime cachée par un mur), de nuit ; les films passent à vitesse réelle, puis quatre fois plus lents |
| `etude/banc.py` + `.lua`, `etude/couverture.py`, `etude/etude.py`, `etude/rendu.py`, `etude/maquette.py` | banc d'essai, calcul du temps caché, scripts de rendu (outils, rien à mettre dans le jeu) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherLastTrain`.
2. **Modèle** : importer `LastTrain_Effets.fbx`, le nommer `LastTrainEffets`, dans ReplicatedStorage. Garder les noms des pièces et les trois
   `Marqueur_*` (échelle et orientation). Les couleurs des sommets sont des gris : le code pose la teinte (`Color`). Pas de texture.
   Si le modèle manque ou n'est pas arrivé en entier, `demarrer` rend nil : le corps disparaît au bon moment, sans erreur.
3. **Registre**, dans `Couteaux.lua` (`M.FICHES`) : `LastTrain = { anims = "AnimsLastTrain", finisher = "FinisherLastTrain", cache = 0.85 },`
   (`cache` ne sert que si le module ne se charge pas ; sinon `M.eclat(serie)` répond 0,85 ou 1,55.)
4. **Textures** : envoyer les deux PNG en type Image, mettre les ids dans `IMAGES` (§0).
5. **Sons** : déjà en ligne, ids dans `SON`, volumes réglés (1,19 et 1,22).
6. Rien à changer dans `Finishers.client.lua` : `Couteaux.prechauffer` charge le module dès que le couteau est vu en main.

## 3. Le déroulé, calé sur les sons

| ALL ABOARD | | END OF THE LINE | |
|---|---|---|---|
| 0 à 0,30 | elle part en arrière et se fige | 0 à 0,30 | elle se fige |
| 0,35 | rond de vapeur à gauche | 0,30 à 0,79 | les rails avancent, une traverse par coup de bois |
| 0,40 | la locomotive sort ; un coussin de vapeur soulève la victime | 0,70 | sifflet, le rond de gauche s'ouvre |
| 0,62 | cloche : elle est assise, emmenée | 0,87 | fanal à gauche, elle tourne la tête |
| 0,85 | second rond (`ECLAT`) | 0,99 à 1,10 | elle saute dans une bouffée |
| 1,03 à 1,75 | cinq bouffées, la dernière en anneau | 1,20 à 1,65 | le train passe, jonctions sur les « ta-tac » |
| 2,20 | fin (0,20 s de plus que le son : l'anneau s'efface) | 1,55 / 1,87 | `ECLAT` / la queue est rentrée |
| | | 1,90 à 3,20 | les rails s'effacent, trois anneaux montent |

## 4. Réglages, en tête du module

| Réglage | Valeur | Effet |
|---|---|---|
| `NORMAL`, `SPECIAL` | voir le module | tous les instants (s), la hauteur `HAUT` (4,5 / 6), la longueur de voie `PORTEE` par côté (10 / 18) |
| `OPACITE` | `loco` 1 ; `lente` 0,45 et `traitLent` 0,60 ; `wagon` et `vitre` 0,22 ; `traitWagon` 0,45 ; `rond` 0,62 | **ne pas remonter les wagons (équité)**. Si le néon bave : baisser `rail`, puis `trait` |
| `PASSAGE` | 8 / 0,1201 | la locomotive n'est pleine que si 8 studs du modèle passent en 0,12 s |
| `COURONNE` | 0,90 / 0,78 | où est l'anneau dans `LT_Rond.png` : à changer seulement avec l'image |
| `PRES` | 5 / 8 studs, 0,90 / 0,75 | plus petit quand le tueur est tout près |
| `DERRIERE`, `MARGE` | 1,5 / 1 | recul de la voie derrière la victime ; distance rond-mur |
| `CONFORT`, `MINIMUM`, `ANGLES` | 4 / 1,5 / 0, 30, 60, -30, -60 | quand la voie pivote, et quand il n'y a pas de train |
| `VITESSE` | 18 à 50 | ALL ABOARD (studs/s). Le grand train : 30 x échelle / `DEFILE`, soit 48 à 64 studs/s |
| `WAGONS` | 3 | 2 puis 1 en version allégée |
| `ASSISE`, `FAIT_SIGNE`, `SAUTE`, `FIGEE` | radians | les poses de la victime |

## 5. Ce que ça coûte, par finisher (mesuré par le banc)

| | ALL ABOARD seul | allégé | END OF THE LINE seul | 1 ou 2 effets déjà en cours | 3 et plus |
|---|---|---|---|---|---|
| Pièces (hôtes invisibles compris) | 15 | 14 | 45 | 30 | 26 |
| Triangles affichés, au plus | 3 407 | 3 295 | 5 775 | 4 899 | 4 295 |
| Bouffées vivantes, au plus | 25 | 13 | 29 | 24 | 18 |
| Déplacées par image (corps compris) | 28 | 27 | 47 | 37 | 33 |
| Lumière / émetteurs | 1 / 6 | 0 / 6 | 1 / 5 | 0 / 5 | 0 / 5 |
| *Avant la retouche : pièces, triangles, bouffées* | *16, 3 996, 25* | *14, 3 812, 19* | *46, 8 144, 29* | *30, 6 460, 28* | *26, 5 260, 19* |

**Connexions : 0** (la boucle commune de Finishers l'appelle). Un seul `BulkMoveTo` par image. Au départ : 54 à 143 rayons (un de plus qu'avant : voit-on la victime ?), dont 2 à 10 tirs de
forme (`Blockcast`), zéro ensuite. Les pièces du train sont fabriquées peu à peu avant sa sortie, pas à l'instant du kill. Pas de réserve entre deux
kills : tout est détruit à la fin. Le coût le moins connu est le changement de `Size` des tronçons qui traversent un rond (environ 360 en tout pour
le grand train) : à regarder au MicroProfiler. Toutes les pièces : `Anchored`, sans collision, requête, contact ni ombre.

## 6. À essayer en jeu (pilote)

Attributs de test sur le joueur local : `TestFinisherVitesse` (0,1 = dix fois plus lent), `TestFinisherFige` (fige à un instant).

0. **Les trois points de la retouche, d'abord** : (a) la locomotive est pleine et sombre, sans quadrillage, ALL ABOARD comme END OF THE LINE ; (b) les deux
   ronds sont blancs et doux, vus de face et de côté, et leur image ne montre pas de bord carré ; (c) mesure M7 de l'audit : figer à 1,30, 1,45 et
   1,60 s avec un adversaire 5 puis 10 studs derrière, vu par le tueur et de l'autre côté.
   Puis **derrière un mur** : un joueur qui ne voit pas la victime, près du coin, ne doit pas voir le train passer. Enfin, un kill à 4 studs d'un mur
   de droite, pour juger la locomotive translucide d'ALL ABOARD (les transparences de Roblox peuvent s'y trier de travers).
1. **Plein air**, chaque version, à 3, 6 et 9 studs, victime de face et de dos. La locomotive se reconnaît-elle du premier coup ? Le néon bave-t-il ?
2. **L'embarquement** (0,55 à 0,70 s, au ralenti) : le siège se glisse sous elle, aucun choc. Avec un avatar R15 fin, un trapu, un gros chapeau.
3. **La fenêtre** (1,35 à 1,75 s) : elle dépasse côté tueur, regarde vers lui, le bras s'agite.
4. **Mur à gauche**, puis **mur à droite**, à 7, 3 et 1,5 studs. Regarder aussi **depuis l'autre côté du mur** : rien ne doit dépasser.
5. **Couloir étroit** (6 studs, puis 4) : à 6, le train sort d'un rond et rentre dans l'autre ; à 4, pas de train, elle part dans une bouffée.
6. **Plafond bas** : 6,5 puis 5,5 (train réduit), puis moins de 5 (bouffée seule).
7. **Victime en l'air** (saut, jump pad), et au-dessus du vide : la voie flotte à la hauteur de ses pieds, rien au sol.
8. **4 kills en 2 s** au téléphone d'entrée de gamme : fluidité, et `ArenaFinishers` vide après 3,20 s.
9. **Deux finishers en même temps** : le second doit être allégé (deux wagons, une traverse sur deux, pas de lumière ni de vitres).
10. **Kill refusé** (latence simulée) à 0,3, 0,7, 1,3 et 1,6 s : tout disparaît d'un coup, le vrai corps revient entier et opaque.
11. **Vu de côté et par un autre joueur** à 40 studs, puis debout **sur la voie** : le train doit s'effacer devant sa caméra.
12. **5e kill** : END OF THE LINE part bien à 5 et au-delà, ALL ABOARD de 1 à 4. Pendant le passage, un adversaire derrière reste visible.
13. **Interruption** (fin de manche, téléportation) à 1,3 s, puis la **vitrine** du lobby.
14. **Les sons**, une fois en ligne : traverses, « ta-tac » et cloche tombent-ils sur l'image ?
15. Pente ou marche sous la voie : elle est plate, posée au niveau des pieds. Une bosse plus haute que 0,35 stud doit l'arrêter.

## 7. Ce qui est vérifié, et comment

`etude/banc.py` fait tourner **le vrai module et le vrai OutilsPremium.lua** hors de Roblox, dans un faux moteur sévère (propriété inconnue, NaN,
vecteur nul : erreur). 904 situations (452 par version) : les cas ci-dessus et 400 tirages au hasard de murs, plafonds, caisses, places et cadences
de 15 à 60 images/s, dont 210 où la caméra ne voit pas la victime. À chaque image : rien d'enfoncé dans un mur, rien hors des deux ronds, wagons à 0,22
au plus et leurs arêtes à 0,45, jamais de locomotive à la fois pleine et trop lente, voie de 4 studs au plus pour qui ne voit pas la victime, pièces
inertes, victime jamais dans la locomotive. Et à la fin, après une interruption ou une panne au démarrage : plus rien.

Résultat : **899 bonnes sur 904**. Les cinq autres (tirages 149, 277 et 286) sont le même défaut : figée ou assise tout près d'un mur, sa main gauche y
entre de 0,50 à 0,59 stud pour 0,45 toléré. L'ancien module, sur les mêmes murs, a aussi ce défaut (149 et 277, jusqu'à 0,62) ; le tirage 286 est nouveau,
sur une seule image. Tolérances : 0,45 pour ses membres, 0,35 pour les bouffées, 0,06 pour le train, 0,12 pour la voie, 0,42 pour elle dans la locomotive.
Le module a aussi tourné avec tous les ids à 0 (images et sons de secours), sans erreur.

**Pas vérifié** : cette version dans Roblox (néon, transparences, image des ronds, particules), le coût au téléphone, les sons avec l'image, les
couleurs à 10 R$ sur le nouveau modèle. Les images d'étude sont des rendus Blender calés à l'œil sur les captures du pilote : bonnes places et bons moments,
couleurs approchées, victime en blocs. Limite connue : le banc ne connaît que des murs droits. Pentes et objets fins de travers restent à voir en jeu.

## 8. Écarts avec la direction artistique

- **La locomotive est opaque**, alors que la DA la voulait translucide : demandé après les captures en jeu, et borné par la règle des 0,12 s (§0).
- **ALL ABOARD à 90 %** (et non 75) quand le tueur est à moins de 5 studs : plus petite, la locomotive disparaissait derrière la victime.
- **La voie reste droite dès 1,5 stud libre de chaque côté** si pivoter n'apporte pas nettement plus, et ne va vers le tueur qu'en dernier recours :
  la victime lui fonçait dans les yeux.
- **Tout bouché (moins de 1,5 stud d'un côté, sur toutes les voies), ou moins de 5 studs de plafond : pas de train du tout**, elle part dans une bouffée.
  La DA voulait une version courte entre deux ronds à 2 studs, et seulement sous 3,5 studs de plafond. Choix de ma part, pas essayé autrement.
- **Elle saute avant que le train arrive** (disparue à 1,10, locomotive encore à 5 studs), pour que personne ne lise un choc.
- **La queue rentre à 1,87** (la DA disait 1,65 à 1,90) : la voie de droite fait 10 à 15 studs au lieu de 18.
- **END OF THE LINE roule de 48 à 64 studs/s** au lieu de 70 : la vitesse suit la taille du train, pour garder les jonctions sur le son.
- **La bouffée du saut** monte à 0,64 d'opacité par bouffée. Chacune vit 0,20 à 0,30 s, à la seule place de son corps ; un adversaire juste derrière
  est donc masqué un court instant, comme il l'était par la victime.
