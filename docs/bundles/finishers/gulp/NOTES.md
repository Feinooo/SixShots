# GULP : finisher du Sheriff BIG CATCH (EPIC)

L'adversaire se fige. Un rond d'eau s'ouvre à côté de lui, une ombre de poisson tourne dessous. Un leurre de pêche géant en bois verni en jaillit, gueule
ouverte, le gobe par les pieds (ses mains disparaissent en dernier), CLAC, jette un coup d'œil au tueur, une bosse gigote deux fois dans son ventre et dans
son dos, puis il replonge dans un second rond, la queue en l'air. Une bulle remonte, éclate. 2,00 s, une seule version (pas de finisher de série).

**État : écrit, exécuté hors de Roblox (banc d'essai, images). Jamais lancé dans Studio : c'est au pilote de le faire.**
**Les moments du §2.6 sont tenus tels quels : rien à changer dans `SB_Finisher`.** `OutilsPremium.lua` n'a pas besoin de changer non plus.

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffBigCatch.lua` | le module, à poser dans ReplicatedStorage |
| `SheriffBigCatch_Effets.fbx` | le leurre en 11 morceaux, son ombre, ses repères (`Marqueur_...`) ; l'image est dedans |
| `SB_Leurre.png` (1024) | la peinture du leurre : écailles, points, œil, lèvres, ligatures |
| `couleurs/SB_Leurre_<Nom>.png` | la même, pour FireTiger, Bobber, Bluegill, RainbowTrout (les 4 couleurs du couteau) |
| `SB_Eau.png` (512), `SB_Cercle`, `SB_Goutte`, `SB_Bulle`, `SB_Clac` (256) | rond d'eau, cercle fin, goutte, bulle, traits du clac. Blanches, le module les teinte |
| `fiche.json` | taille, place, triangles et pivots de chaque objet |
| `leurre.py`, `formes_leurre.py`, `peindre_leurre.py`, `textures.py` | les scripts qui fabriquent le FBX et les images |
| `etude/1_ecran_du_tueur.jpg` | rendu Blender avec le vrai FBX : resserré, puis l'écran entier avec la place de l'arme et deux adversaires derrière |
| `etude/2_a_40_studs.jpg` (resserré deux fois), `3_de_cote.jpg`, `4_cas_difficiles.jpg`, `5_couleurs.jpg` | aperçu sans Blender (`apercu.py` : mêmes maillages, mêmes images, mêmes places, lumière plus dure). **Pas de film** : la file des rendus était pleine, on juge le mouvement en jeu |
| `etude/banc.py` + `.lua`, `etude.py`, `serie.py`, `rendu.py`, `apercu.py`, `mailles.py`, `couverture.py`, `maquette.py`, `planche.py` | banc d'essai, rendus, mesure d'équité (outils, rien à mettre dans le jeu) |

## 2. À poser dans le jeu

1. **Modèle** : importer le FBX, le ranger en `ReplicatedStorage.SheriffBigCatchEffets` (Model), garder les `Marqueur_...` et les noms
   des MeshPart (`Leurre_Tete`, `_Machoire`, `_Avant`, `_Arriere`, `_Queue`, `_Nageoire_G/_D`, `_Oeil_G/_D`, `_Bosse_1/_2`, `Ombre`) : s'il en manque un, le
   module rend nil et le kill se fait sans leurre. Échelle : 1 unité = 1 stud, `Leurre_Tete` doit mesurer 2,93 x 3,78 x 3,37 studs (toute autre mesure =
   mauvaise échelle à l'import). Ne pas confondre avec les objets du couteau.
2. **Module** : `ReplicatedStorage.FinisherSheriffBigCatch`.
3. **Fiche** dans `SkinsPremium.lua` : `BigCatch = { anims = <au pilote>, finisher = "FinisherSheriffBigCatch", cache = 0.70, secousse = <au pilote>, vitrine = <au pilote> },`
   `cache` = 0,70 : le corps disparaît au CLAC.
4. **Ids**, en tête du module. Tant qu'un id vaut 0, un secours prend sa place et rien ne casse :

| Réglage | Fichier | Sans id |
|---|---|---|
| `SON.finisher` | `SB_Finisher.wav` | un souffle à 0,40 s et un clac à 0,70 s, déjà dans le jeu |
| `IMAGES.leurre` | `SB_Leurre.png` | l'image arrivée avec le FBX reste |
| `IMAGES.eau`, `.cercle`, `.bulle` | `SB_Eau`, `SB_Cercle`, `SB_Bulle` | l'onde du Dawnlotus, déjà en ligne (**moins bien : à envoyer**) |
| `IMAGES.goutte` | `SB_Goutte.png` | l'étincelle de Roblox |
| `IMAGES.clac` | `SB_Clac.png` | pas de traits |
| `PEINTURES.BigCatch_...` | `couleurs/SB_Leurre_...png` | il garde la peinture de base |

5. **Couleurs à 10 Robux** : le leurre change de **peinture**, pas de teinte. L'eau reste de l'eau. Dans `CouleursSkins.lua`, clé libre (celle du couteau est `K_BigCatch`) :
   `BigCatch = { { 120, 205, 165, "garde" }, { 200, 235, 215, "garde" }, { 46, 98, 48, "garde" }, { 232, 218, 184, "garde" } },` à fondre avec les repères de l'arme en main.

**Teintes repères du module (4)** : `EAU` (120,205,165) les ronds ; `EAU_CLAIRE` (200,235,215) cercles, gouttes, bulle ; `EAU_SOMBRE` (46,98,48) l'ombre du
poisson ; `CREME` (232,218,184) les traits du clac. Le reste est dans l'image du leurre.

## 3. Le déroulé, calé sur `SB_Finisher`

| Moment | Image |
|---|---|
| 0,00 à 0,22 | elle se raidit ; le rond 1 s'ouvre (7 studs), deux cercles partent |
| 0,15 à 0,45 | l'ombre du leurre tourne sous la surface ; elle tourne la tête vers le rond (0,20) |
| **0,45** | il jaillit, gueule grande ouverte (64°), gouttes, troisième cercle |
| 0,47 à 0,69 | elle bondit, bras en l'air, bascule les pieds devant, glisse dans la gueule |
| **0,70** | **CLAC** (`eclat`) : gueule fermée, traits courts ; l'œil roule vers le tueur |
| **0,82 / 0,95** | bosse du ventre, puis bosse du dos |
| **1,10** | il plonge, PLOC, couronne de gouttes ; la queue bat seule jusqu'à 1,40 |
| 1,11 / 1,23 / 1,38 | trois cercles |
| **1,50 / 1,70** | la bulle sort, éclate |
| 1,66 à 1,94 | le rond 2 se referme ; plus rien à 2,00 |

Le module peut démarrer le son avec un peu de retard (0,12 s au plus) : il se recale tout seul.

**Deux mises en scène.** L'arche (ci-dessus) part à droite du tueur et finit à gauche : le Sheriff tenu en main cache le bas droit de l'écran, le CLAC, le
regard, le plongeon et la bulle tombent donc du côté dégagé. Le début (rond 1, ombre) est en partie derrière l'arme, c'est le prix. S'il n'y a pas 5 studs
de chaque côté, si le tueur est à moins de 3 studs, ou si un mur sépare cet écran de la victime, c'est **le puits** : un seul rond sous elle, il sort droit,
la gobe et redescend.

## 4. Réglages, en tête du module

| Réglage | Valeur | Effet |
|---|---|---|
| `C` | voir le module | tous les instants |
| `VOLUME` | 1,10 | volume du son |
| `TAILLE` | 1 / 0,56 | taille du leurre (1 = 9 studs), et la plus petite permise pour l'arche |
| `PRES` | 2,5 / 12 / 0,50 | tueur tout près : leurre à 50 %, pleine taille à 12 studs. **S'il paraît petit de près : monter 0,50** (l'équité baisse, voir § 7) |
| `ARC` | 4 / 9,6 / 5,6 / 4,7 / 1,8 | distance rond 1 à victime, victime à rond 2 (voulue, minimale), hauteur de la gueule, rondeur de l'arche |
| `ROND` | 3,5 | rayon des ronds |
| `BOUCHEE` | 1,75 | elle est à cette distance du museau au CLAC |
| `GUEULE`, `NUQUE` | 64° / 17° | ouverture de la mâchoire, tête relevée |
| `VOIES` | de 0 à 50° | directions essayées. Au-delà on ne verrait que son dos : le puits est plus drôle |
| `FIGEE`, `AVALEE`, `RAMASSE` | radians / 0,45 | ses poses ; à quel point elle se ramasse dans la gueule (place des membres seulement, jamais leur taille) |

## 5. Ce que ça coûte, par finisher (mesuré par le banc)

| | Seul | 2e, 3e kill rapproché | 4e et suivants | Budget |
|---|---|---|---|---|
| Pièces | 22 | 20 | 18 | 30 |
| Triangles affichés, au plus | 5 384 | 5 384 | 5 042 | 6 000 |
| Particules vivantes, au plus | 14 | 11, puis 9 | 7, puis 5 | 60 |
| Lumières | 0 | 0 | 0 | 1 |

Quatre kills en deux secondes, joués ensemble : 80 pièces au plus en tout, rien ne reste. Un seul `BulkMoveTo` par image (25 pièces au plus : les membres de la victime et ce qu'on voit du leurre). Au départ, 28 rayons et 4 blocs en plein air, 212 en tout dans le pire cas ; zéro ensuite. Les pièces sont
fabriquées peu à peu sur 0,30 s. Environ 550 changements de taille sur les 2 s (le leurre s'étire par petits crans, les ronds s'ouvrent) : si un téléphone
peine, c'est la première chose à réduire (étirement `long` dans `poserLeurre`). Ni lumière, ni voile, ni traînée, ni secousse.

## 6. À essayer en jeu (pilote)

Attributs de test sur le joueur local : `TestFinisherVitesse` (0,1 = dix fois plus lent), `TestFinisherFige` (fige à un instant).

1. **Le FBX** : la peinture tombe juste (œil rond, lèvres rouges sur le bord de la gueule), aucune face manquante dans la gueule. **C'est le point le moins sûr.**
2. **Plein air à 14 studs**, figer à 0,60 (les pieds dans la gueule), 0,68 (il ne reste que la tête et les mains), 0,72 (fermée, rien ne dépasse), 0,82 et 0,95
   (les bosses), 1,20 (la queue seule). Essayer de vrais avatars : gros chapeau, ailes, très large. Un accessoire immense peut dépasser du leurre avant 0,69.
3. **Le Sheriff en main** : vérifier que le CLAC et le plongeon sont bien du côté libre. Sinon, inverser les deux premières `VOIES`.
4. **Les ronds** : des `Decal` à plat à 0,03 stud du sol, les cercles un peu au-dessus. S'ils scintillent sur une map, monter `y` dans `preparerEau`.
5. **Près d'un mur** (1,5, 3, 7 studs), coin, couloir, plafond de 6, rebord, marche, caisse : rien ne traverse. Regarder aussi **de l'autre côté du mur**.
6. **Tueur collé (2 studs)** : le leurre est petit ; il ne devient transparent que si la caméra arrive à moins d'un stud de lui.
7. **Victime en l'air** : les ronds flottent sous ses pieds ; il s'enfonce dedans sans pendre dessous.
8. **Étage au-dessus d'une pièce** : regarder depuis la pièce du dessous, rien ne doit passer le plafond.
9. **Kill refusé** à 0,3, 0,6 et 1,0 s : tout disparaît, le vrai corps revient entier et opaque.
10. **Quatre kills en deux secondes** sur un téléphone d'entrée de gamme.
11. **Les 4 couleurs**, puis la **vitrine** du lobby et un autre joueur qui regarde de côté.

## 7. Ce qui est vérifié, et comment

- **Le vrai module et le vrai `OutilsPremium.lua`** tournent dans le banc (faux moteur, LuaJIT) : 467 situations, dont 400 tirées au hasard (murs, plafond, caisse,
  distance, angle, de 15 à 60 images par seconde). À chaque image : aucun morceau du leurre, rond, membre ou goutte dans un mur ou un plafond (tolérances : leurre et ronds 0,10 stud,
  nageoires 0,25, gouttes 0,35, membres 0,45), ronds posés sur du sol, corps caché au CLAC, rien d'oublié à la fin.
- Modèle absent ou incomplet : rien, sans erreur. Panne en préparation : rien ne reste. Kill refusé : essayé à 7 instants.
- **Équité** (`etude/couverture.py`, rayons sur les vrais maillages) : un adversaire placé 3, 8 ou 15 studs derrière la victime est caché à plus de 70 %
  pendant **0,25 s au pire** à 14 studs (0,23 à 7, 0,20 à 4, 0,05 à 2, 0,19 dans le puits). **Un point isolé** de l'écran peut l'être plus longtemps : 0,36 s à 14 studs, et 0,53 s au
  ras du sol dans le puits (derrière la place de la victime).
- Images : vraies peintures, places calculées par le vrai module ; vrai FBX pour la planche 1. L'éclairage n'est pas celui de Roblox.
- Lignes de la planche 4, de haut en bas : tueur à 2 studs, à 4 studs, mur à 1,5 stud, couloir de 4, placard, plafond de 6, victime en l'air, glissade, avatar très grand.

**Pas vérifié** : l'aspect dans Roblox, l'import du FBX, le son (jamais écouté), la fluidité sur un téléphone, de vrais avatars.

## 8. Écarts avec la direction artistique

- Il la gobe **par les pieds**, bras en l'air : roulée en boule, ses mains dépassaient de la gueule et cachaient l'œil du leurre.
- Une bosse au ventre, une au dos (pas deux fois la même) : de profil, le mouvement se lit bien mieux.
- Leurre plus petit quand le tueur est à moins de 12 studs : sans ça, il cachait un adversaire plus d'un quart de seconde.
