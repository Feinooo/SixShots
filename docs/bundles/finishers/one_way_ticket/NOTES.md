# ONE WAY TICKET : le finisher du Sheriff LAST TRAIN (MYTHIC), 2,30 s

La victime se fige. Un billet de train géant sort du sol derrière elle, en trois « tac ». Elle est plaquée dessus et devient une gravure à l'encre, debout
sur le quai, une main levée. Une pince de contrôleur en laiton poinçonne le coin du billet. Un train qu'on ne voit pas passe : le billet se plie,
s'envole, tourne deux fois et se défait en vapeur.

Les moments du §3.6 sont **tous respectés** : `SL_Finisher` peut être fait tel qu'il est écrit dans `CONTRAT_SONS.md`.

**État : écrit et essayé hors du jeu. Jamais vu dans Roblox.**

## 1. Ce qu'il y a dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffLastTrain.lua` | le module, point d'entrée du skin (séries 1 à 4, et 5 et plus si NIGHT EXPRESS ne peut pas jouer) |
| `SheriffLastTrain_Effets.fbx` | 19 maillages et 3 repères. Fait par `objets.py` ; mesures dans `fiche.json` |
| `OW_Billet.png` | le billet, 1024 x 1536 : la face à gauche, le dos à droite. Fait par `billet.py` (aucune police : lettres dessinées dans le script) |
| `OW_Billet_GoldenSpike.png`, `_Snowplow`, `_Turquoise`, `_NightOwl` | le même billet, imprimé aux quatre couleurs à 10 Robux (même script) |
| `OW_Visage.png`, `OW_Souffle.png` | 256 x 256, blancs, teintés par le code : le visage gravé, la traînée d'air. Faits par `textures.py` |
| `forme_billet.py` | le contour du billet et de la roue, commun à l'image et au maillage |
| `etude/` | planches `1` (écran du tueur), `1b` (le billet de près), `2` (à 40 studs), `3` (de côté), `4` (une rangée par cas : mur derrière, mur à droite, couloir, plafond bas, en l'air, tueur à 5,5 puis 2 studs, adversaire derrière) ; banc d'essai (`banc.py`, `moteur.lua`, `scenes.lua`, `situations.lua`) ; rendu (`tout.py`, `etude.py`, `rendu.py`, `montage.py`) |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherSheriffLastTrain`.
2. **Modèle** : importer `SheriffLastTrain_Effets.fbx`, le nommer `SheriffLastTrainEffets`, dans ReplicatedStorage. Garder les noms des pièces et les trois
   `Marqueur_*`. **Ne mettre aucune texture** : le code pose `TextureID` et `Color`. Ne pas laisser l'import fusionner les pièces.
3. **Images** : envoyer les PNG en type Image, puis mettre les ids :

   | Fichier | Où |
   |---|---|
   | `OW_Billet.png` | `IMAGES.billet` |
   | `OW_Visage.png` | `IMAGES.visage` |
   | `OW_Souffle.png` | `IMAGES.souffle` |
   | `OW_Billet_<Couleur>.png` (4) | `BILLETS.<Couleur>` |

   `IMAGES.bouffee` est déjà rempli : c'est `LT_Bouffee`, la vapeur du couteau, déjà en ligne. Un id laissé à 0 ne casse rien : carton crème sans dessin,
   visage d'origine, pas de traînées d'air, billet de base pour une couleur.
4. **Son** : `SON.normal` = l'id de `SL_Finisher`. À 0, des bruits déjà dans le jeu jouent aux mêmes moments.
5. **Registre** : rien à faire, la fiche `LastTrain` de `SkinsPremium.lua` a déjà `finisher = "FinisherSheriffLastTrain", cache = 0.62`.
6. **Couleurs**, dans `CouleursSkins.lua` : voir §5.

**NIGHT EXPRESS.** À partir de 5 kills, `demarrer` appelle `FinisherSheriffLastTrainNuit.demarrer` (même couleur de skin). S'il est absent, rend nil (pas la place)
ou tombe en erreur, c'est le billet. `M.billet(...)`, mêmes arguments que `demarrer`, joue toujours le billet et ne passe jamais la main.
Le relais marche aussi pour une **copie de couleur** : la copie dont l'attribut `Variante` vaut `LastTrain_Snowplow` appelle la copie Snowplow de NIGHT EXPRESS
(par `CouleursSkins.choisir`, qui la crée au besoin). Le nom de la couleur est lu après le dernier `_` : les ids doivent finir par `_GoldenSpike`, `_Snowplow`,
`_Turquoise`, `_NightOwl`. `EFFETS` n'a pas besoin de citer le module de nuit : celui-ci le charge d'avance.
`eclat(5)` répond le moment de NIGHT EXPRESS dès que son module est là, même si, faute de place, c'est le billet qui joue (0,62).

## 3. Réglages (en tête du module)

| Nom | Effet |
|---|---|
| `PRES` | tueur à 5 studs ou moins : billet à 66 % ; pleine taille à 12 studs |
| `K_MIN` | en dessous de 33 % (moins de 2,3 studs de large) : pas de billet, une bouffée au même moment |
| `RECUL` | distance du billet derrière elle |
| `SAUT` | à moins de 3 studs du sol, le billet sort du sol ; plus haut, il sort de l'air, sous ses pieds |
| `PLAT`, `ECHELLE` | épaisseur de la gravure, sa taille au plus |
| `OPACITE` | transparence du billet devant un adversaire (0,70) et tout contre l'œil (0,75) |
| `GRAVEE` | sa pose sur le papier (radians, tout est à plat) |

## 4. Le déroulé

| Moment | Ce qu'on voit | Dans le module |
|---|---|---|
| 0,00 | elle se fige et se redresse, les bras s'écartent | |
| 0,18 / 0,32 / 0,46 | le billet sort de sa fente de laiton, derrière elle, en trois crans | `TACS` |
| 0,45 à 0,60 | elle est aspirée contre le papier | `HAPPE` |
| 0,62 | à plat : gravure à l'encre, hachures, oblitération rouge, un peu de poussière **derrière** le papier (`eclat`) | `APLATIT`, `ECLAT` |
| 0,62 à 1,05 | on lit | |
| 1,05 | la pince arrive, bec ouvert | `PINCE` |
| 1,25 | CLAC : le coin est troué d'une roue, huit confettis | `CLAC` |
| 1,40 | la cloche ; la pince repart | `CLOCHE` |
| 1,45 à 1,95 | le souffle : le billet se plie, quitte sa fente, tourne deux fois et se défait en vapeur | `VENT`, `PLIE`, `VOL`, `FOND` |
| 2,30 | plus rien | `FIN` |

**Équité.** Le billet est grand et opaque : c'est le risque de ce finisher. Si un adversaire que l'écran pourrait voir (aucun mur entre les deux) passe derrière,
le billet devient translucide (70 %) en un dixième de seconde. S'il est derrière un mur, le billet ne bouge pas : sinon, il le trahirait. Même chose quand l'œil
du tueur est tout contre.

**La place.** Au départ, le module mesure le fond, les deux côtés et le plafond : le billet rétrécit s'il le faut, la pince essaie six angles puis l'autre coin,
l'envol est joué d'avance et raccourci s'il toucherait un mur.

## 5. Teintes repères et couleurs à 10 Robux

Huit teintes : `PAPIER`, `ENCRE`, `ROUGE` (elles suivent l'image de chaque couleur, tableau `ENCRES`, les mêmes que les `PALETTES` de `billet.py`), puis
`LAITON` 216,160,70, `ACIER` 186,192,201, `VAPEUR` 246,249,255, `LUEUR` 200,118,44 et `BLANC`. Seules les quatre du milieu passent par `CouleursSkins`.

Les ids de couleur attendus sont `LastTrain_GoldenSpike`, `LastTrain_Snowplow`, `LastTrain_Turquoise`, `LastTrain_NightOwl` (palettes à créer dans `PalettesCouleurs.lua`).
À ajouter dans `ANCRES`, **dans la même ligne que celles des gestes et de NIGHT EXPRESS** (`LastTrain`, le Sheriff ; `K_LastTrain` est le couteau) :

```lua
{ 216, 160, 70, "garde" }, { 246, 249, 255, "vapeur" }, { 200, 118, 44, "plein_feu|clair" },
```

`garde` : la pince reste en laiton dans toutes les couleurs. `ACIER` est un gris, il ne bouge pas. Les rôles `vapeur` et `plein_feu` demandent `lumieres` dans la
palette, comme pour le couteau. **Turquoise a un papier crème**, pas vert : un grand papier vert guilloché fait billet de banque.
Tant que le PNG d'une couleur n'est pas en ligne (`BILLETS` à 0), le billet, l'encre et le rouge restent ceux de base.

## 6. Coût mesuré (banc d'essai, 321 situations)

| | limite | 1er effet | 2e | 3e | 4e et après |
|---|---|---|---|---|---|
| pièces | 45 | 42 | 41 | 35 | 32 |
| triangles à l'écran | 6 000 | 5 550 | 5 550 | 5 178 | 5 118 |
| particules en même temps | 60 | 36 | 31 | 23 | 17 |
| lumière (sans ombre) | 1 | 1 | 0 | 0 | 0 |
| pièces déplacées, en un seul `BulkMoveTo` | | 53 | 51 | 45 | 42 |

- **Quatre kills en deux secondes** : 149 pièces, 9 330 triangles et 46 particules en tout.
- **Le départ est étalé** sur quatre images (gravure, puis envol et pince, puis confettis et vapeur), toutes avant le premier « tac » : la part faite dans l'image du
  kill est passée de 19 à 3 ms. Ces temps sont ceux de LuaJIT, sur un PC chargé : ils servent à comparer, pas à prévoir ceux du jeu.
- Rayons et blocs au départ : 43 en plein air, 143 au pire (aucune place pour la pince : elle essaie tout).
- Taille des pièces réécrite environ 260 fois par kill (571 au pire) : la sortie du billet, l'aplatissement, l'envol réduit.
- Un adversaire visible n'est caché à plus de la moitié que 0,059 s au pire (limite 0,25 s).

## 7. Vérifié, pas vérifié

**Vérifié hors du jeu**, avec le vrai module et le vrai FBX : plein air, mur à 7, 3 et 1,5 studs de chaque côté, couloirs de 3 à 5 studs, plafond bas, coin, placard, caisses,
en l'air, au milieu d'un saut, en glissade, de dos, de profil, au-dessus du vide, avatar trapu, très grand, ailes, chapeau d'avant, vêtement en couches, sans tête ; tueur à 2 et à
40 studs ; kill refusé à douze moments (rien ne reste) ; modèle absent ou incomplet ; erreur en route ; 5 et 12 images par seconde ; NIGHT EXPRESS absent, présent, sans place, en erreur (avec un faux module, pas le vrai) ; le relais dans les quatre couleurs, avec la vraie copie de module de `CouleursSkins` ;
250 situations au hasard. Rien ne traverse un mur, le sol ou un plafond (tolérance : 0,06 stud pour le billet, 0,10 pour les confettis, 0,22 pour les coins vides de la pince).

**Pas vérifié** : rien n'a été vu dans Roblox. Les images sont des rendus Blender à partir des positions calculées par le module. Le vrai NIGHT EXPRESS n'a pas été lancé depuis ce module.
La planche de nuit et des couleurs et le film n'ont pas été faits (file des rendus retirée à la demande du pilote) : `tout.py -- <dossier> 5,film` les fait. Les planches datent
d'avant l'étalement du départ, qui ne change rien à l'image.

## 8. À regarder en jeu

1. **La netteté du billet.** L'image fait 1024 x 1536. Si Roblox la réduit, comparer de près et à 14 studs : ONE WAY et N° 5 doivent rester nets.
2. **L'ordre des couches** sur le papier (gravure, hachures, visage, oblitération) : elles sont séparées de 0,006 à 0,012 stud. Si ça scintille à 40 studs, augmenter ces écarts dans
   `preparerGravure`.
3. **Un vrai avatar très habillé** : cheveux volumineux, sac, cape. Ce qui dépasserait de l'image n'est pas gravé, c'est voulu.
4. **Le visage gravé** sur une tête qui n'est pas celle de base : il est posé à plat devant la tête, aux 80 % de sa largeur.
5. **La teinte du papier** dans une map sombre (GRIDLOCK, hangar) et en plein soleil.
6. **Le billet translucide** quand un bot passe derrière, et l'absence de changement quand il est derrière un mur.
7. **Le son** : trois « tac », le tampon à 0,62, le CLAC à 1,25, la cloche à 1,40, le souffle à 1,45.
8. Une rafale de quatre kills sur téléphone.
