# FANNED OUT : le finisher du Sheriff SWITCHBACK (LEGENDARY), 1,60 s

La balle allume un fil d'argent le long de la victime. Neuf lames courbes s'ouvrent derrière elle, cran par cran ; chaque cran la soulève et l'étale à plat contre
l'acier, bras et jambes ouverts comme des lames. L'éventail se referme d'un coup : elle est pliée dedans. Il monte en tournant comme une pièce et file en un trait de lumière.

**Le son : les moments de la direction artistique sont tous respectés tels quels.**

| Moment | Ce qu'on voit | Ce qu'on devrait entendre |
|---|---|---|
| 0,00 à 0,09 | un fil d'argent court de la balle à sa tête et à ses pieds ; la pile de lames jaillit à gauche | un fil qu'on tend |
| **0,100 / 0,156 / 0,213 / 0,269 / 0,325 / 0,381 / 0,438 / 0,494 / 0,550** | un cran, une lame, un reflet à sa pointe ; de gauche à droite | neuf « tic » de plus en plus aigus, du canal gauche au droit |
| 0,55 à 0,62 | il se referme | un souffle très bref, aspiré |
| **0,62** | **CLAC** : une seule plaque, plus personne ; il tremble jusqu'à 0,74 | le coup le plus lourd, neuf lames d'un coup |
| 0,74 à 1,35 | il monte, tourne sur un axe penché et fait la roue ; passages à 0,95 / 1,07 / 1,18 / 1,35 | des souffles d'acier à ces moments |
| **1,35** à 1,58 | il s'affine et file en un trait de lumière | un « zing » qui monte et s'éteint |

**État : écrit et essayé hors du jeu (le vrai module, dans un faux moteur). Jamais vu dans Roblox.**

## 1. Dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffSwitchback.lua` | le module, à poser dans ReplicatedStorage |
| `SheriffSwitchback_Effets.fbx` | 4 maillages (une lame, clonée neuf fois ; le pivot, sa vis, sa bague) et 3 repères. Mesures dans `fiche.json` |
| `etude/` | planches `1` à `5` et `film.mp4`, comme pour FOLDED |

Les scripts (géométrie, FBX, image, banc, aperçus) sont ceux de `../folded/`, communs aux deux finishers. L'image est `../folded/SB_Eclat.png`.

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherSheriffSwitchback`.
2. **Modèle** : importer `SheriffSwitchback_Effets.fbx`, le nommer `SheriffSwitchbackEffets`, dans ReplicatedStorage. Garder les noms et les trois `Marqueur_*`.
   **Aucune texture** : le code pose `Color`, `Material` (Metal) et `Reflectance`. Absent ou incomplet : nil, sans erreur.
3. **Image** : l'id de `SB_Eclat.png` dans `IMAGES.eclat` (la même que le couteau).
4. **Son** : l'id de `SS_Finisher` dans `SON.normal`. À 0 : des bruits déjà dans le jeu, neuf clics qui montent compris.
5. **Registre**, `SkinsPremium.lua` : `finisher = "FinisherSheriffSwitchback", cache = 0.62`.
6. **Pas de changement demandé** dans `OutilsPremium` ni dans `Finishers.client.lua`.

## 3. Réglages (en tête du module)

| Nom | Effet |
|---|---|
| `PRES`, `ELOIGNE` | tueur à 5 studs ou moins : 80 % ; jamais plus près de lui que 6 studs s'il y a la place derrière elle |
| `K_MIN` | sous 36 % : pas la place, elle part dans une étincelle, au même moment |
| `DEMI` | 76 degrés de chaque côté ; chaque côté se limite tout seul à ce que laisse le mur |
| `TOURS`, `PENCHE`, `MONTE` | deux tours, axe penché de 35 degrés, 2,2 studs de haut. La roue n'a lieu que s'il y a la largeur et la hauteur |
| `ECART` | l'écart entre deux lames, ouvert puis serré |
| `POSE` | 0,15 s : la longueur des arcs |
| `OPACITE` | transparence devant un adversaire (68 %) et collé à l'œil (60 %) |

## 4. Ce que ça coûte (mesuré au banc)

| | Seul | Le 2e en même temps | Le 4e |
|---|---|---|---|
| Pièces (hôtes compris) | 16 | 15 | 15 |
| Triangles | 5 068 | 5 068 | 5 068 |
| Arcs et fil (Beam) allumés au plus | 13 | 13 | 5 |
| Particules vivantes | 13 | 11 | 8 |

Une petite lumière sans ombre (le premier seulement), un seul `BulkMoveTo` par image (30 pièces au plus, elle comprise).

## 5. À essayer en jeu

1. **Les neuf lames** : chaque lame doit montrer son grand biseau sombre et son fil clair. Si Metal les éteint : monter le `Reflectance` (0,10).
2. **La fermeture** : au ralenti (`TestFinisherVitesse` = 0,1), la dernière lame passe devant elle, aucun bras ne dépasse à 0,62.
3. **Un vrai avatar** étalé : bras et jambes ouverts, sans membre tordu ; grands chapeaux et ailes s'effacent.
4. Contre un mur, dans un couloir, sous un plafond bas, tueur à 2 studs, kill refusé à 0,5 s.
5. Quatre kills en deux secondes au téléphone : c'est ici le plus lourd (20 000 triangles à quatre).

## 6. Vérifié, pas vérifié

- **Vérifié au banc** : comme FOLDED (voir `../folded/JOURNAL.md`). Un adversaire n'est jamais caché à plus de la moitié plus de 0,25 s.
- **Les images** : mêmes réserves que FOLDED (aperçu pour 1 à 4 et le film, Blender pour la 5, avant les derniers réglages).
- **Pas vérifié** : l'aspect dans Roblox, le son, un vrai téléphone.

## 7. Couleurs

`Switchback = { { 160, 176, 180, "manche" }, { 190, 196, 202, "vis" }, { 198, 164, 104, "laiton" }, { 222, 226, 232, "lame" }, { 166, 174, 184, "garde" }, { 214, 226, 232, "arc" }, { 150, 166, 178, "garde" } },`

Mêmes valeurs que le tableau des couleurs de `../folded/NOTES.md`. Blackout : les neuf lames sombres gardent leur fil clair (il est peint dans les sommets), c'est la plus forte des quatre.
