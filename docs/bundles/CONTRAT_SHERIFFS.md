# Contrat des modèles : les 3 Sheriffs des bundles

Un agent par Sheriff. À lire d'abord, dans l'ordre : [DIRECTION_ARTISTIQUE.md](DIRECTION_ARTISTIQUE.md) (§0, ta partie, §4, §6), puis
`docs/skins_basiques/CONTRAT_MODELE.md` (**§2 repères, §3 pièces et noms interdits, §4 UV et pièges Roblox : ils s'appliquent, sauf ce qui est dit ici**), la skill
`C:\Users\User\.claude\skills\blender-armes\SKILL.md`, `docs/couteaux/LECONS_VAGUE_1.md` et `docs/couteaux/REGARD_CRITIQUE.md`.

**Concentre-toi uniquement sur ce skin et pousse sa qualité au maximum.** Le user est exigeant : « à peu près » le déçoit. Il veut un skin qui **colle
parfaitement** au couteau.

Le pilote fait les envois, Studio, le code et les tests. **Personne d'autre ne touche au code du jeu, à Studio ni à git.**

## 1. Ce que tu réutilises (le lire avant d'écrire une ligne)

- **Le couteau** : `blender/couteaux/<monarch | bigcatch | lasttrain>/` : `formes_*.py` (contours exacts), `peindre_*.py` (peinture calculée), `build_*.py`, et surtout ses
  images dans `rendus/` et `blender/couteaux/vitrine/`. Regarde-les longtemps. Tes chiffres de couleur, tes vis, tes gravures, tes lettres viennent de là.
- **La mécanique d'un Sheriff** : `blender/pirate/sheriff/` et `blender/moustique/sheriff/` (barillet percé, cartouches, grue, chien, détente, contrôles, vérification du
  FBX, planche mécanique, comparaison) ; `blender/skins_basiques/commun_basique.py` (caméra exacte du jeu : `rendu_jeu`, `mode="ads"`).
- **Méthode de peinture conseillée** : celle du LAST TRAIN (`cuire_lasttrain.py` + `peindre_lasttrain.py`) : Blender cuit une seule fois la position, la normale, la matière,
  l'ombre et les arêtes de chaque texel ; puis numpy peint **en volume**, en quelques secondes, autant de fois qu'on veut. La palette est un **dictionnaire en
  paramètre** : les 4 couleurs du §4 de la direction artistique en sortiront sans rien refaire.

## 2. Repères

Ceux du §2 du contrat commun, mêmes positions, mêmes tolérances. En plus, un cube de 3 mm `Marqueur_Axe...` par pivot du §3, et `fiche.json` les décrit.

- **Visée** : le sommet du guidon et le fond du cran de mire sont à la hauteur de `Marqueur_Visee` (Z 0,0942). Rien d'autre ne monte au-dessus de Z 0,0935 dans l'axe
  (|X| < 12 mm), à la pose de repos ET au tir. La hausse laisse au moins 5 mm de jour. Contrôle `vue_ads.png` : on voit le guidon, net, posé sous la cible.
- **La tige d'éjection est courte** : elle ne dépasse pas Y = -0,056 vers l'avant, pour que le barillet sorte à gauche (80°) sans toucher ni aile, ni nageoire, ni roue.
- **Garde au bras** ≥ 5 mm (`blender/Bras.fbx`), rien de large sur la crosse au-dessus de Z -0,02.

## 3. Les pièces (noms EXACTS)

Mécanique commune, dans les trois : `Corps_Carcasse` (carcasse, pontet, hausse), `Corps_Canon`, `Corps_Crosse`, `Barillet` (6 chambres percées, visibles devant et derrière),
`Barillet_Cartouche_1..6`, `Grue`, `Chien` (abattu ; s'arme de 24°), `Detente` (26°).

| Sheriff | Pièces en plus | Pivots (`Marqueur_...`) et course |
|---|---|---|
| **Wingbeat** | `Voilure_G_1`, `Voilure_G_2`, `Voilure_D_1`, `Voilure_D_2` (ailes avant et arrière ; G = flanc +X) ; `Barillet_Point_1..6` (points d'or, unis, sans texture) | `Marqueur_AxeVoilure_G`, `_D` : 0° plaquée, 165° relevée. **Zéro collision de 0 à 165°**, entre ailes, canon, guidon, carcasse |
| **BigCatch** | `Corps_Poisson` ; `Machoire` ; `Oeil_G`, `Oeil_D` ; `Nageoire_G`, `Nageoire_D` | `Marqueur_AxeMachoire` : 0 à 18° ; `Marqueur_AxeNageoire_G`, `_D` : 0 à 55° ; `Marqueur_AxeOeil_G`, `_D` (centre de la bille ; ±8° en tous sens) |
| **LastTrain** | `Corps_Cheminee` ; `Roue_G_1..3`, `Roue_D_1..3` ; `Bielle_G`, `Bielle_D` ; `BielleAv_G`, `BielleAv_D` ; `Coulisse_G`, `Coulisse_D` ; `Lueur_Foyer_G`, `Lueur_Foyer_D`, `Lueur_Foyer_Dos` (unis, sans texture) | `Marqueur_AxeRoue_G_1..3`, `_D_1..3` (tour complet) ; manetons et longueurs de bielles dans `fiche.json` (rayon du maneton 9 mm) |

- Aucune autre pièce sans raison forte (chaque pièce coûte sur téléphone) ; si tu en ajoutes une, dis pourquoi dans ton compte rendu.
- **Noms interdits** (sous-chaînes) : ceux du §3 du contrat commun (`Aile`, `Shroud`, `Wing`, `Crystal`, `Reservoir`, `Eau_`, `Neon`, `Verre`, `Teinte`, `Reflet`, `Eclat`, `Poli`, `Clair`, `Compteur`, `Bordure`,
  `Bordeaux`, `Rouge`, `Noir`, `Fonce`, `Acier`, `Crosse_`, `Trigger`, `Crane`, `Handle`, `Bras`, `Interne`, `Flux`, `Piston`, `Pompe`), plus `Epines`, `Ampoule`, `Grelot`, `Etoile`, `Lave`, `Yeux`, `Ame_`,
  `Linceul`, `Couronne`, `Lotus`, `Coeur`, `Iris`, `Membrane`, `Nervure`, `Hublot`, `Aiguille`, `Sabord`, `Vitrail`, `Silex`, `Doublon`, `Halo`, `Serum`, `Facette`. Un contrôle automatique dans ton script.
- Pièces visibles de trop près l'une de l'autre : elles s'enfoncent d'au moins 1,5 mm, ou sont soudées. Aucune arête ouverte, aucune normale retournée, aucune face double.

## 4. Budget, UV, textures

- **14 000 à 20 000 triangles** (BIG CATCH : 12 000 à 16 000), aucune pièce au-dessus de 9 500.
- Un seul atlas **2048** : `<Id>_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`, `_Normale.png` (OpenGL, Y+) ; **Wingbeat et LastTrain** : plus `_Emissif.png` (RVB sur fond noir). Le flanc gauche et le dos
  prennent le plus de texels ; l'intérieur des chambres et le dessous, le moins.
- Le vide de l'atlas prend la couleur des dessins voisins (sinon des bords noirs apparaissent au loin).

## 5. Le contrôle le plus important : LA PAIRE

`rendus/paire.png` : le couteau (son FBX et ses cartes livrées) et ton Sheriff, **même lumière, même plan, mêmes matériaux**, posés l'un au-dessus de l'autre comme dans une boutique. À refaire à chaque tour. Pose-toi trois
questions, et réponds par écrit dans ton journal : les teintes sont-elles les mêmes ? a-t-on reconnu, sans lire, que c'est le même univers ? lequel des deux a l'air moins cher, et pourquoi ?

## 6. Livraison (dans `blender/bundles/<wingbeat | bigcatch | lasttrain>/sheriff/`)

1. `build_*.py`, `formes_*.py`, `peindre_*.py`, `rendre_*.py` : tout est relançable, étape par étape ; 2. `<Id>_Sheriff.blend` ; 3. `Sheriff_<Id>.fbx` et les PNG ;
4. `fiche.json` : `id`, `nom`, `modele: "SheriffMesh_<Id>"`, `corps` / `crosse` / `detail` / `accent` (sRGB), les repères, et `pivots` : `{ "pieces": [...], "point": [x,y,z], "axe": [x,y,z], "min_deg", "max_deg", "pose_deg" }` (repère
   Blender en mètres, main droite), plus, pour LastTrain, la géométrie des bielles ;
5. `triangles.txt` (par pièce ; vérifications à 0 erreur ; garde au bras ; collisions à chaque butée) ;
6. `rendus/` : `vue_jeu.png`, `vue_jeu_clair.png` (GRIDLOCK : soleil fort, sol presque blanc), `vue_jeu_sombre.png` (PORT CARGO : hangar bleu), `vue_ads.png`, `meca_*.png` (repos, tir, barillet 30°, ouvert, chaque pièce mobile à ses butées), `vitrine_hero.png`,
   `vitrine_profil.png`, `vitrine_droite.png`, `vitrine_dos.png`, `vitrine_detail.png`, `paire.png`, `comparaison.png` (même caméra, à côté de ses voisins du §6 de la direction artistique) ;
7. **`<Id>_Icone.png`** 1024 x 1024, fond transparent, même cadrage et même lumière que les icônes des autres Sheriffs premium (regarde `blender/pirate/`, `blender/moustique/`, `blender/couteaux/*/..._Icone.png`) ;
8. **APRÈS l'accord du pilote sur la base : les 4 couleurs** dans `blender/bundles/<...>/couleurs/` : `<Id>_<Couleur>_Couleur.png` (2048 comme la base ; `_Metal.png` seulement si elle change), une planche des cinq, l'icône de chacune, `palettes.json` au format de
   `docs/couteaux/couleurs/palettes_couteaux.json` ;
9. `COMPTE_RENDU.md` (20 lignes au plus) et `JOURNAL.md`, tenu au fil de l'eau (état, décisions, reste à faire) pour pouvoir reprendre après une coupure.

## 7. Règles de travail

- N'écris que dans ton dossier. Pas de Studio, pas d'envoi, pas de `git`, rien de payant (aucun `generate_*`), aucun modèle ni image téléchargés.
- **Blender en arrière-plan seulement, et toujours par** `bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh <script.py> [-- arguments]` (3 au plus en même temps sur le PC, il attend son tour : lance-le en tâche de fond).
  Un seul à la fois pour toi. Aperçus petits et rapides, qualité finale à la fin. Le disque n'a que 26 Go de libres : ne garde pas de caches lourds.
- **Tu n'ouvres pas le Blender du user** (outils `mcp__blender__*`) : c'est le pilote qui lui montrera l'arme se monter. Prévois-le : ton `build` a une fonction `monter_en_direct(collection, pause)` qui pose les pièces une à une, dans une scène à toi, sans
  jamais rien effacer d'autre, et qui marche avec les cartes déjà peintes.
- Python seul : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B <script>` (numpy et OpenImageIO présents, pas PIL ni scipy).
- **Étape 1 (à rendre en premier)** : les volumes, sans texture, couleurs unies : `vue_jeu`, `vue_ads`, `vitrine_profil`, et `fiche.json` avec les pivots définitifs. Écris « VOLUMES PRÊTS » dans ton journal : d'autres agents attendent tes pivots. Puis la peinture.
- **Au moins 5 tours d'auto-critique sur images**, notés au journal. Chaque tour : à la vraie taille du jeu d'abord (`vue_jeu`), puis la paire, puis la vitrine. Lit-on « revolver » puis l'univers, en une demi-seconde ? Est-ce lourd, précis, coûteux, ou un jouet, un bibelot, un
  déguisement ? Le contour en noir plein est-il unique dans le jeu ? Qu'est-ce qu'un joueur montrerait à ses amis ? Refais ce qui est « à peu près ».
- Quand c'est fini, réponds au pilote en 15 lignes au plus : ce qui est livré, ce qui est moins réussi, ce que tu n'as pas pu vérifier. Des faits, pas de promesses.
