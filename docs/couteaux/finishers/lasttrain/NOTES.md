# ALL ABOARD et END OF THE LINE : les deux finishers du LAST TRAIN (id interne LastTrain)

- **ALL ABOARD** (chaque kill, 2,00 s) : une petite locomotive de lumière sort d'un rond de vapeur, se glisse sous la victime figée et l'emmène,
  assise à l'avant, bras en l'air.
- **END OF THE LINE** (5 kills d'affilée et plus, 3,20 s) : des rails filent devant le tueur, le sifflet, la victime saute dans une bouffée, le train
  entier passe, et on la retrouve à la fenêtre du dernier wagon, qui fait signe.

**État : écrit, exécuté hors de Roblox (voir §7). Jamais lancé dans Studio : c'est au pilote de le faire.**

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherLastTrain.lua` | le module, à poser dans ReplicatedStorage (ModuleScript « FinisherLastTrain ») |
| `LastTrain_Effets.fbx` | le train : 19 maillages + 3 repères. Fait par `train.py` (relançable), mesures dans `fiche.json` |
| `LT_Bouffee.png`, `LT_Rond.png` | 256 x 256, en gris (le code les teinte) : une bouffée, un anneau de vapeur. Faites par `textures.py` |
| `etude/1_` à `9_*.jpg`, `etude/film_*.mp4` | les deux déroulés : écran du tueur, de côté, à 40 studs, cas difficiles, de nuit ; les films passent à vitesse réelle, puis quatre fois plus lents |
| `etude/banc.py` + `.lua`, `etude/etude.py`, `etude/maquette.py` | banc d'essai et scripts de rendu (outils, rien à mettre dans le jeu) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherLastTrain`.
2. **Modèle** : importer `LastTrain_Effets.fbx`, le nommer `LastTrainEffets`, dans ReplicatedStorage. Garder les noms des pièces et les trois
   `Marqueur_*` (échelle et orientation). Les couleurs des sommets sont des gris : le code pose la teinte (`Color`). Pas de texture.
   Si le modèle manque ou n'est pas arrivé en entier, `demarrer` rend nil : le corps disparaît au bon moment, sans erreur.
3. **Registre**, dans `Couteaux.lua` (`M.FICHES`) : `LastTrain = { anims = "AnimsLastTrain", finisher = "FinisherLastTrain", cache = 0.85 },`
   (`cache` ne sert que si le module ne se charge pas ; sinon `M.eclat(serie)` répond 0,85 ou 1,55.)
4. **Textures** : envoyer les deux PNG en type Image, mettre les ids dans `IMAGES`. À 0, la fumée de base de Roblox et l'onde du Dawnlotus les
   remplacent : ça marche, mais la vapeur est moins ronde.
5. **Sons** : les ids de `LT_AllAboard` et `LT_EndOfLine` dans `SON`. Volumes déjà réglés (1,19 et 1,22). À 0, un simple souffle du jeu.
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
| `OPACITE` | volumes 0,35 à 0,45 ; `trait` 1, `traitWagon` 0,70 | les arêtes font la silhouette. **Si le néon éblouit, bave ou gêne la vue : baisser `traitWagon`, puis `trait`** |
| `PRES` | 5 / 8 studs, 0,90 / 0,75 | plus petit quand le tueur est tout près |
| `DERRIERE`, `MARGE` | 1,5 / 1 | recul de la voie derrière la victime ; distance rond-mur |
| `CONFORT`, `MINIMUM`, `ANGLES` | 4 / 1,5 / 0, 30, 60, -30, -60 | quand la voie pivote, et quand il n'y a pas de train |
| `VITESSE` | 18 à 45 | ALL ABOARD (studs/s). Le grand train : 30 x échelle / `DEFILE`, soit 48 à 64 studs/s |
| `WAGONS` | 3 | 2 puis 1 en version allégée |
| `ASSISE`, `FAIT_SIGNE`, `SAUTE`, `FIGEE` | radians | les poses de la victime |

## 5. Ce que ça coûte, par finisher (mesuré par le banc)

| | ALL ABOARD seul | allégé | END OF THE LINE seul | 1 ou 2 effets déjà en cours | 3 et plus |
|---|---|---|---|---|---|
| Pièces (hôtes invisibles compris) | 16 | 14 | 46 | 30 | 26 |
| Triangles affichés, au plus | 3 996 | 3 812 | 8 144 | 6 460 | 5 260 |
| Bouffées vivantes, au plus | 25 | 19 | 29 | 28 | 19 |
| Déplacées par image (corps compris) | 29 | 27 | 48 | 37 | 33 |
| Lumière / émetteurs | 1 / 6 | 0 / 6 | 1 / 5 | 0 / 5 | 0 / 5 |

**Connexions : 0** (la boucle commune de Finishers l'appelle). Un seul `BulkMoveTo` par image. Au départ : 53 à 142 rayons, dont 2 à 10 tirs de
forme (`Blockcast`), zéro ensuite. Les pièces du train sont fabriquées peu à peu avant sa sortie, pas à l'instant du kill. Pas de réserve entre deux
kills : tout est détruit à la fin. Le coût le moins connu est le changement de `Size` des tronçons qui traversent un rond (environ 360 en tout pour
le grand train) : à regarder au MicroProfiler. Toutes les pièces : `Anchored`, sans collision, requête, contact ni ombre.

## 6. À essayer en jeu (pilote)

Attributs de test sur le joueur local : `TestFinisherVitesse` (0,1 = dix fois plus lent), `TestFinisherFige` (fige à un instant).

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
vecteur nul : erreur). 890 situations (445 par version) : les cas ci-dessus et 400 tirages au hasard de murs, plafonds, caisses, places et
cadences de 15 à 60 images/s. À chaque image : rien d'enfoncé dans un mur, rien hors des deux ronds, opacités des volumes sous 0,45, pièces inertes, victime
jamais dans la locomotive, siège qui ne la dépasse jamais. Et à la fin, après une interruption ou une panne au démarrage : plus rien.

Résultat : **888 bonnes sur 890**. Les deux autres sont le même tirage, une fois par version (« hasard 329 ») : figée tout contre un mur, une main
y entre de 0,58 stud pour 0,45 toléré. Tolérances : 0,45 pour ses membres, 0,35 pour les bouffées, 0,06 pour le train, 0,12 pour la voie, 0,42 pour elle dans la locomotive.

**Pas vérifié** : l'aspect réel dans Roblox (néon, transparences empilées, particules), le coût au téléphone, la mort prédite avec un vrai avatar, les sons (personne ne les a écoutés avec l'image).
Les images d'étude sont des rendus Blender : bonnes places et bons moments, couleurs approchées, victime en blocs.
Limite connue : le banc ne connaît que des murs droits. Pentes et objets fins de travers restent à voir en jeu.

## 8. Écarts avec la direction artistique

- **Les arêtes dépassent 45 % d'opacité** : pleines sur la locomotive, 70 % sur les wagons. Le plafond de la DA n'est tenu que par les surfaces ; à 45 %
  partout, je craignais de perdre la silhouette en mouvement. Mesuré sur l'image du tueur à 5,5 studs, au plus fort du grand train (une demi-seconde) :
  6 % de l'écran est d'un orange franc, et 43 % est vu à travers le train ou sa vapeur. **À juger en jeu avec un adversaire derrière** (§6, point 12).
- **ALL ABOARD à 90 %** (et non 75) quand le tueur est à moins de 5 studs : plus petite, la locomotive disparaissait derrière la victime.
- **La voie reste droite dès 1,5 stud libre de chaque côté** si pivoter n'apporte pas nettement plus, et ne va vers le tueur qu'en dernier recours :
  la victime lui fonçait dans les yeux.
- **Tout bouché (moins de 1,5 stud d'un côté, sur toutes les voies), ou moins de 5 studs de plafond : pas de train du tout**, elle part dans une bouffée.
  La DA voulait une version courte entre deux ronds à 2 studs, et seulement sous 3,5 studs de plafond. Choix de ma part, pas essayé autrement.
- **Elle saute avant que le train arrive** (disparue à 1,10, locomotive encore à 5 studs), pour que personne ne lise un choc.
- **La queue rentre à 1,87** (la DA disait 1,65 à 1,90) : la voie de droite fait 10 à 15 studs au lieu de 18.
- **48 à 64 studs/s** au lieu de 70 : la vitesse suit la taille du train, pour garder les jonctions sur le son.
- **La bouffée du saut** monte à 0,58 d'opacité, un tiers de seconde, sur la seule place de son corps.
