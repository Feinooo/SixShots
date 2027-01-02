# CONSTELLATION (1,80 s) et NEW PLANET (3,80 s) : les finishers du Sheriff ANDROMEDA (MYTHIC)

**Sons : tous les moments de la direction artistique sont gardés.** Précisions de l'image, pour caler au plus juste :

| `SA_Finisher` (CONSTELLATION) | | `SA_Finisher_Special` (NEW PLANET) | |
|---|---|---|---|
| 0,02 à 0,41 | treize étoiles s'allument, une à une, neuf instants : 0,02 0,08 0,14 0,19 0,24 0,285 0,33 0,37 0,41 | 0,24 à 0,50 | quatorze plaques de roche se referment une à une (la dernière claque à 0,50) |
| 0,55 | le corps s'efface | **0,50** | la boule de lave est fermée (les braises giclent) |
| 0,66 | son visage s'allume : deux yeux, un sourire (ajout, petit « ding » possible) | 0,86 à 1,16 | la lave refroidit, la croûte se soude (**1,00** au milieu) |
| **0,80 à 1,15** | elle salue (deux allers-retours de 0,20 s) | 1,34 à 1,58 | l'océan monte ; la vapeur part à 1,38 (**1,50** au milieu) |
| 1,15 | elle plie les genoux | 1,60 à 1,94 | l'herbe pousse ; l'arbre sort à 1,84 |
| 1,27 | elle s'envole, tête la première | 1,92 à 2,18 | les nuages (**2,00**) |
| 1,67 | l'étoile brille, tout en haut (fini à 1,80) | 2,06 puis 2,27 | elle ressort au pôle (petit « pop »), et retombe sur ses pieds |
| | | **2,30** | l'anneau d'or s'ouvre : *ding* |
| | | 2,44 | la lune (**2,50**) |
| | | 2,48 à la fin | elle fait signe, les bras en l'air |
| | | **2,90** | la planète part vers le ciel |
| | | 3,58 | elle devient une étoile (fini à 3,80) |

**CONSTELLATION.** Des étoiles s'allument sur ses articulations, dans sa pose, et des traits d'or les relient ; son corps devient un morceau de nuit et s'efface. Il reste une
constellation : elle sourit, salue, plie les genoux et file dans le ciel.
**NEW PLANET.** Elle roule en boule, des plaques de roche se referment sur elle : une planète de lave de 3 studs, qui refroidit, se couvre d'un océan, d'herbe et de nuages, gagne un anneau
d'or et une lune. Elle ressort, toute petite, debout au pôle à côté d'un arbre, et fait signe pendant que sa planète part rejoindre les étoiles.

**État : écrit et essayé hors du jeu. Jamais vu dans Roblox.**

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffAndromeda.lua` | le module, les deux finishers (`M.SERIE_SPECIAL = 5`) |
| `SheriffAndromeda_Effets.fbx` | 26 maillages et 3 repères, peints en couleurs de sommet. Fait par `objets.py` à partir de `formes.py` ; mesures dans `fiche.json` |
| `CO_Nuit.png`, `CO_Semis`, `CO_Nebuleuse`, `CO_Ombre`, `CO_Trainee`, `CO_Eclat`, `CO_Lueur` | 256 x 256, blancs, teintés par le code. Faits par `textures.py` |
| `etude/` | planches `1` (écran du tueur), `2` (40 studs), `3` (de côté), `4` (une rangée par cas difficile), `5` (quatre couleurs, puis à l'ombre et de nuit) ; `film_constellation.mp4`, `film_new_planet.mp4` (deux fois à la vraie vitesse, une fois au ralenti) ; banc d'essai (`banc.py`, `moteur.lua`, `scenes.lua`, `situations.lua`) ; images (`rendu.py`, `planches.py`, `film.py`) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherSheriffAndromeda`.
2. **Modèle** : importer `SheriffAndromeda_Effets.fbx`, le nommer `SheriffAndromedaEffets`, dans ReplicatedStorage. Garder les noms des pièces et les trois `Marqueur_*`.
   **Aucune texture à mettre** : la planète est en couleurs de sommet (une image posée pour la première fois sort grise une à trois secondes). Ne pas laisser l'import fusionner les pièces.
3. **Images** : envoyer les sept PNG en type Image, puis mettre les ids dans `IMAGES` : `CO_Nuit` → `nuit`, `CO_Semis` → `semis`, `CO_Nebuleuse` → `nebuleuse`, `CO_Ombre` → `ombre`,
   `CO_Trainee` → `trainee`, `CO_Eclat` → `eclat`, `CO_Lueur` → `lueur`. `bouffee` est déjà rempli (`LT_Bouffee`, en ligne). Un id laissé à 0 ne casse rien : pas de nuit, ni d'ombre, ni d'étincelles.
4. **Son** : `SON.normal` = `SA_Finisher`, `SON.special` = `SA_Finisher_Special`. À 0, des bruits déjà dans le jeu jouent aux mêmes moments.
5. **Registre** : rien à faire, la fiche `Andromeda` de `SkinsPremium.lua` est déjà bonne (`cache = 0.55`). `M.eclat` répond 0,55 ou 0,50.
6. **Couleurs** : voir §5.

`demarrer(modele, impact, posTueur, serie, dossier, charge)` : moins de 5, ou pas la place d'une planète de 1,4 stud de large : CONSTELLATION. `M.constellation(...)`, mêmes arguments, la joue toujours.
`OutilsPremium.lua` n'a pas à changer.

## 3. Réglages (en tête du module)

| Nom | Effet |
|---|---|
| `N`, `P` | tous les moments de CONSTELLATION et de NEW PLANET |
| `RAYON` | rayon de la planète finie selon la distance du tueur : 1,35 tout près, 2,00 à 14 studs, 2,60 à 40 |
| `R_MIN` | rayon sous lequel il n'y a pas de planète (0,72) |
| `DESSUS` | hauteur du bas de la planète au-dessus du sol (5,4 : au-dessus des têtes) |
| `RECULE`, `ECART_MAX` | de combien elle s'éloigne d'un tueur tout proche, ou des murs |
| `MINI` | taille de la petite victime debout sur sa planète |
| `OPACITE` | ombre de la constellation, nuit derrière la planète, planète quand un adversaire passe derrière (`derriere` : 80 % transparente) |
| `SITES` | où part la planète dans le ciel |

## 4. Équité et place

- **Un adversaire que cet écran pourrait voir passe derrière** : la planète devient translucide en un dixième de seconde (une seule coque à la fois), la nuit s'efface, pas de vapeur ; l'ombre de la
  constellation tombe au cinquième. S'il est derrière un mur, rien ne change (sinon l'effet le trahirait). La planète passe au-dessus des têtes : au sol, elle ne cache personne.
- **Mur** : la planète s'en écarte (3 studs au plus), puis rétrécit ; les étoiles ne s'enfoncent pas dans un mur proche, elle salue de l'autre main. **Plafond bas** : la planète rapetisse et
  descend, l'étoile finale se fait dessous. **En l'air** : même chose, sans sol. **Glissade** : la constellation se relève.
- **Kill refusé** : tout est dans un seul dossier, rien ne reste.

## 5. Teintes repères et couleurs à 10 Robux

Huit teintes passent par `CouleursSkins` : `CIEL` 22,26,70 ; `BRAS` 96,168,226 ; `ROSE` 232,118,150 ; `NOYAU` 255,226,178 ; `OR` 212,162,74 ; `OR_CLAIR` 244,206,128 ; `LAVE` 196,62,12 ;
`VERT` 112,190,84. La roche, le sable, les nuages, la lune et l'arbre ne changent pas (`Color3.new`).
À ajouter dans `ANCRES`, **dans la même ligne que celles des gestes** (`Andromeda`, le Sheriff ; `K_Andromeda` est le couteau) ; les rôles sont à mettre dans `lumieres` de chaque palette :

```lua
{ 22, 26, 70, "ciel" }, { 96, 168, 226, "bras" }, { 232, 118, 150, "nebuleuse" }, { 255, 226, 178, "noyau" },
{ 212, 162, 74, "oro" }, { 244, 206, 128, "or_clair" }, { 196, 62, 12, "lave" }, { 112, 190, 84, "terre" },
```

Valeurs essayées sur la planche 5 (les six premières viennent de `blender/skins_v2/andromeda/couteau/palettes_andromeda.py`, noyau éclairci ; lave et terre sont à moi) :

| | ciel | bras | nebuleuse | noyau | oro | or_clair | lave | terre |
|---|---|---|---|---|---|---|---|---|
| Red Giant | 70,20,20 | 232,118,40 | 235,84,72 | 255,236,190 | 214,138,108 | 246,190,160 | 210,52,16 | 150,62,52 |
| Pulsar | 10,24,42 | 70,196,226 | 110,214,235 | 236,246,250 | 178,186,198 | 226,231,235 | 24,120,190 | 206,226,234 |
| Stardust | 84,60,128 | 232,152,186 | 235,176,168 | 255,240,214 | 222,190,132 | 246,226,180 | 214,88,130 | 150,128,206 |
| Wormhole | 12,54,48 | 64,214,178 | 178,112,232 | 236,246,214 | 176,122,74 | 222,172,118 | 132,60,210 | 150,98,226 |

## 6. Coût mesuré (banc d'essai)

783 situations, vrai module, faux moteur :

| | limite | CONSTELLATION | 4e effet à la fois | NEW PLANET | 4e effet à la fois |
|---|---|---|---|---|---|
| pièces | 45 | 37 | 33 | 26 | 24 |
| triangles à l'écran | 6 000 | 1 422 | 1 422 | 5 644 | 5 292 |
| particules en même temps | 60 | 22 | 11 | 15 | 7 |
| lumière (sans ombre) | 1 | 1 | 0 | 1 | 0 |
| pièces déplacées, en un seul `BulkMoveTo` | | 44 | 42 | 34 | 32 |

- **Quatre kills en deux secondes** : CONSTELLATION, 107 pièces, 3 600 triangles, 24 particules en tout ; NEW PLANET (il faudrait une série de 5 kills et plus à chaque fois), 102 pièces, **19 800 triangles**.
- **Le départ est étalé** sur les premières images (0,02, 0,05, 0,08 et 0,10 s).
- Rayons au départ : 9 (CONSTELLATION), environ 170 (NEW PLANET, en plein air) ; 755 au pire, quand elle cherche une place entre des murs.
- Taille des pièces réécrite 1 772 fois au pire par effet, surtout la planète qui grandit et les étoiles qui scintillent. C'est le coût à surveiller sur un petit téléphone.
- Un adversaire visible n'est caché à plus de la moitié que 0,142 s au pire (limite 0,25 s).

## 7. Vérifié, pas vérifié

**Vérifié hors du jeu**, avec le vrai module et le vrai `OutilsPremium.lua`, chaque cas joué à 2 puis à 6 kills : plein air, murs de chaque côté et derrière, couloirs, coin, placard, caisses, plafonds bas, au-dessus
du vide, en l'air, en glissade, de dos, de profil, trapu, très grand, R6, chapeau, ailes, sans repères ; tueur à 2 et à 40 studs ; adversaire immobile ou qui passe, derrière un mur ; victime d'une mort prédite qui court ;
bot qui réapparaît ; **kill refusé à quinze moments (rien ne reste)** ; modèle absent ou incomplet, erreur en route ; ids d'images à 0 ; maillages tournés par l'import ; 300 situations au hasard.
Les étoiles sont sur ses articulations à 0,2 stud près (le recul du tir, que le corps suit aussi) ; contre un mur tout proche, elles s'en écartent (0,7 stud au pire).
Le FBX, relu après l'export : 29 objets, triangles, tailles et couleurs identiques à `formes.py` (c'est `formes.py` que le banc utilise).
Rien ne traverse un mur, le sol ou un plafond. Tolérances du contrôle : 0,20 stud pour la planète ; 0,25 pour le bord de la nuit ; 0,40 pour une plaque en vol ; 0,66 pour la pointe d'une étoile dont la main touche déjà le mur ;
0,70 pour une étincelle.

**Pas vérifié** : rien n'a été vu dans Roblox, aucun téléphone. Le banc traduit le module en Lua pour LuaJIT : le compilateur de Roblox ne l'a pas encore lu. Les images et les films sont calculés par `rendu.py` à partir des positions du module : la lumière, le néon et l'ordre des voiles sont des approximations.
Les sons n'existent pas encore. Les couleurs ont été vues avec les teintes du tableau, pas à travers de vraies palettes de `CouleursSkins`.

## 8. À regarder en jeu

1. **Les étoiles de la constellation, en plein soleil** (SANDBAR, VERTEX) : le néon de Roblox éclaircit ; si l'or vire au blanc, assombrir `TRAIT`. Si on ne lit pas les jambes, monter `OPACITE.ombre`.
2. **Les voiles** (`Beam`) : l'ombre et la nuit passent derrière les traits et la planète par `ZOffset` ; vérifier qu'aucun ne passe devant.
3. **La planète** : ses couleurs de sommet doivent se voir (pas grise, pas blanche). L'océan, l'herbe et les nuages sont des coques qui grandissent : si l'une scintille à 40 studs, écarter leurs rayons.
4. **Un vrai avatar très habillé** roulé en boule : ce qui dépasse des plaques avant 0,50, et les accessoires sur la petite silhouette du pôle.
5. **La planète translucide** quand un bot passe derrière, et rien quand il est derrière un mur.
6. **Une série de kills au téléphone** : quatre CONSTELLATION en deux secondes, puis une NEW PLANET.
7. **Le son** sur les moments du tableau du haut.
