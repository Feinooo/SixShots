# Contrat du modèle : Sheriff « RECKONING » (MYTHIC)

À lire avec `docs/reckoning/DIRECTION_ARTISTIQUE.md` (l'intention, la palette, ce qu'il ne faut pas rappeler) et
`docs/skins_basiques/CONTRAT_MODELE.md` (§2 repères, §3 pièces, §4 UV et textures : ils s'appliquent ici, sauf ce qui est
dit ci-dessous). Exemples complets du même genre de livraison : `blender/wyrmfire/sheriff/` et `blender/dawnlotus/sheriff/`.

Le pilote fait les envois, l'installation dans Studio, le code et les tests. **Personne d'autre ne touche au code, à
Studio ni à git.**

## 1. Ce que c'est

Un vrai revolver à barillet de 6 coups : l'arme du Juge du dernier jour. C'est un MYTHIC, le niveau le plus haut après le
Hollyquill : quelqu'un qui le voit chez un autre joueur doit s'arrêter pour le regarder. Modèle neuf, même taille, même prise,
même ligne de tir que les autres Sheriffs. Les skins existants ont presque tous une carcasse en bloc rectangulaire :
**celui-ci doit casser ça** (marbre sculpté, moulures, creux, lame, balance).

**Ce qu'on voit en jeu** : l'arme est petite, en bas à droite, vue **de derrière et du côté GAUCHE** (+X Blender). On voit
le dos de la carcasse, son flanc gauche, le barillet, le dessus et la gauche du canon. Mets l'effort là : grandes formes
lisibles, couleurs franches. Le flanc droit se voit à l'inspection et chez les autres joueurs : même soin.

## 2. Repères

Ceux du §2 de `CONTRAT_MODELE.md`, aux mêmes positions et tolérances. Rien ne dépasse la ligne de mire (z de
`Marqueur_Visee`) sauf le guidon et la hausse ; en visée la mire est dégagée, fléau penché à fond compris.

## 3. Pièces (noms EXACTS)

Mécanique : `Corps_*` (fixes : au moins `Corps_Carcasse` marbre noir, `Corps_Canon` colonne blanche, `Corps_Lame` or,
`Corps_Moulures` or, `Corps_Crosse` cuir cramoisi, `Corps_Socle` pommeau), `Barillet`, `Barillet_Cartouche_1..6`, `Grue`,
`Chien`, `Detente` : mêmes règles d'animation et de non-collision que le contrat commun. Le `Chien` est le **maillet** :
manche court et tête de marbre blanc baguée d'or, qu'on reconnaît de derrière.

| Pièce | Ce que c'est | Ce que le jeu en fait |
|---|---|---|
| `Barillet_Sceau_1` … `_6` | 6 sceaux de cire cramoisie, un par chambre, sur le pourtour du barillet, visibles de derrière à gauche ; alignés avec `Barillet_Cartouche_1..6` | tournent avec le barillet ; celui de la chambre tirée se brise (disparaît) ; réapposés à la recharge |
| `Fleau` | le fléau de la balance, en travers du canon juste devant le barillet, bas (sous la mire), or ouvragé, 7 à 8 cm d'envergure | pivote autour de l'axe du canon (Y) de ±16° |
| `Marqueur_AxeFleau` | son pivot | lu par le jeu |
| `Plateau_G`, `Plateau_D` | un plateau d'or et ses 3 chaînes (épaisses, stylisées), pendus aux bouts du fléau, de part et d'autre de l'arme ; le fond du plateau reste au-dessus du bas de la carcasse | restent d'aplomb et se balancent jusqu'à ±25° dans tous les sens |
| `Marqueur_AxePlateau_G`, `_D` | leur crochet | lus par le jeu |
| `Paupiere_G_H`, `Paupiere_G_B` | les deux paupières d'or de l'**Œil** du flanc GAUCHE (+X), dans une amande sculptée, sur la carcasse derrière le barillet ; coques bombées | s'ouvrent chacune autour de l'axe des coins de l'œil |
| `Iris_G` | l'iris bombé, de face (disque de lumière) | néon, sa force suit la série ; glisse un peu : il « regarde » |
| `Pupille_G` | pupille sombre, verticale, au centre de l'iris | suit l'iris, se resserre |
| `Paupiere_D_H`, `Paupiere_D_B`, `Iris_D`, `Pupille_D` | le même œil en miroir sur le flanc droit | pareil |
| `Marqueur_AxeOeil_G`, `Marqueur_AxeOeil_D` | centre de chaque globe | lus par le jeu |
| `Lueur_Lame_1` … `_4` | la gouttière lumineuse de la lame, en 4 tronçons bout à bout, 1 = près du barillet, 4 = à la pointe | s'allument l'un après l'autre avec la série ; la lumière y court au tir |
| `Lueur_Fissure` | quelques fissures de lumière fines dans le marbre noir de la carcasse (2 ou 3, élégantes) | invisibles au repos, s'allument à 4 et 5 kills |

- **Pose modélisée** = œil **à demi ouvert** (belle pose d'inventaire), fléau horizontal, plateaux d'aplomb, 6 sceaux.
- Dans `fiche.json` : pour chaque paupière, le point et l'axe de rotation, et les angles signés « clos » et « grand
  ouvert » par rapport à la pose modélisée. Aucune collision franche : ni avec le barillet qui tourne ou bascule à 80°, ni
  avec le maillet, ni avec la main (`Bras.fbx`, garde ≥ 5 mm) ; plateaux à ±25° compris.
- Vu de derrière à gauche, l'œil fait **3 à 4 cm** de large et se lit tout de suite comme un œil, noble et inquiétant (pas
  un œil de monstre ni de dessin animé). La balance se lit elle aussi en une seconde.
- La lame et sa garde ne forment **jamais une croix** ; aucune aile, aucune plume, aucun halo, aucun texte.
- `Iris_*`, `Pupille_*`, `Lueur_*` : sans texture (couleur unie). Toutes les autres pièces sont dans l'atlas.
- Noms interdits (sous-chaînes) : la liste du §3 du contrat commun, plus `Epines`, `Ampoule`, `Grelot`, `Etoile`, `Lave`,
  `Yeux`, `Machoire`, `Ame_`, `Linceul`, `Couronne`, `Lotus`, `Coeur`. Seuls préfixes permis : `Corps_`, `Barillet`, `Grue`,
  `Chien`, `Detente`, `Fleau`, `Plateau_`, `Paupiere_`, `Iris_`, `Pupille_`, `Lueur_`, `Marqueur_`.

## 4. Budget, UV, textures

- **15 000 à 22 000 triangles** (repères exclus), aucune pièce au-dessus de 9 500.
- Un seul atlas **2048**, 4 cartes : `Reckoning_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`, `_Normale.png` (OpenGL
  Y+). Marbre : de vraies veines (grandes veines qui traversent la pièce + réseau fin), veines d'or légèrement en creux et
  métalliques dans le marbre noir. Mêmes pièges Roblox que le §4 du contrat commun (métal sombre = noir pur, métal trop lisse
  = ciel blanc). Le marbre noir doit rester lisible sur une map sombre, le marbre blanc sur une map très claire.

## 5. Livraison (dans `blender/reckoning/sheriff/`, nulle part ailleurs)

1. `build_reckoning.py` : génère TOUT, relançable (en direct = la scène ; en arrière-plan = UV, cuisson, rendus, export) ;
2. `Reckoning_Sheriff.blend` (scène sauvée à part, jamais le fichier ouvert du user) ;
3. `Sheriff_Reckoning.fbx`, les 4 PNG ;
4. `fiche.json` : `id`, `nom`, `modele: "SheriffMesh_Reckoning"`, `corps` / `crosse` / `detail` / `accent` (sRGB), les
   positions des repères, `paupieres` : liste de `{ "nom", "point": [x,y,z], "axe": [x,y,z], "clos_deg", "ouvert_deg" }`
   (repère Blender en mètres, règle de la main droite, 0° = pose modélisée), `iris` : la course maximale du regard en mm ;
5. `triangles.txt` (par pièce + vérifications à 0 erreur + garde au bras) ;
6. `rendus/` : `vue_jeu.png` (demi ouvert), `vue_jeu_clos.png`, `vue_jeu_ouvert.png` (5 kills : œil ouvert, lame allumée,
   balance penchée), `vue_ads.png`, `vue_ads_ouvert.png`, `vue_jeu_clair.png` (ciel très clair), `vue_jeu_sombre.png`,
   `meca_*.png` (les 4 poses habituelles), `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png` (l'œil et le
   maillet), `vitrine_ouvert.png`, `vitrine_dos.png` ;
7. `COMPTE_RENDU.md` (15 lignes max).

## 6. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/reckoning/sheriff/` (lire les autres : oui). Pas de Studio, pas d'envoi, pas de
  `git`, rien de payant.
- **Journal** : tiens `blender/reckoning/sheriff/JOURNAL.md` (état, décisions, ce qui reste) pour qu'on puisse reprendre.
- **Blender en direct** : le user aime voir l'arme se monter dans SON Blender. Un seul agent à la fois : verrou
  `C:\Users\User\Documents\SixShots\blender\.verrou_blender`, pris de façon atomique
  (`( set -o noclobber; echo reckoning > /c/Users/User/Documents/SixShots/blender/.verrou_blender )`), supprimé en sortant
  **même en cas d'erreur**. Ta scène `Reckoning_Sheriff`, ta collection ; ne vide jamais ce qui n'est pas à toi (détache avant
  de vider), jamais `read_factory_settings`, jamais de sauvegarde du .blend ouvert. Cuisson, rendus et export se font en
  arrière-plan : `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>` (chemins
  ABSOLUS).
- **Auto-critique, au moins 3 tours**, en regardant tes images : est-ce qu'on lit « juge » (œil, balance, maillet) en deux
  secondes dans `vue_jeu.png`, à sa vraie petite taille ? Est-ce majestueux ? Corrige : carcasse en bloc, marbre en
  plastique, blanc ivoire et or jaune (= Seraph), œil comique, balance illisible ou qui gêne la mire, croix involontaire.
