# Contrat du modèle : Sheriff « DAWNLOTUS » (LEGENDARY)

À lire avec `docs/dawnlotus/DIRECTION_ARTISTIQUE.md` (l'intention, la palette, ce qu'il ne faut pas rappeler) et
`docs/skins_basiques/CONTRAT_MODELE.md` (§2 repères, §3 pièces, §4 UV et textures : ils s'appliquent ici, sauf ce qui est
dit ci-dessous). Exemple complet du même genre de livraison : `blender/wyrmfire/sheriff/` (script, fiche, rendus).

Le pilote fait les envois, l'installation dans Studio, le code et les tests. **Personne d'autre ne touche au code, à
Studio ni à git.**

## 1. Ce que c'est

Un vrai revolver à barillet de 6 coups, floral et précieux, du niveau « skin qu'on montre à ses amis ». Modèle neuf.
Même taille, même prise, même ligne de tir que les autres Sheriffs. Les skins existants ont presque tous une carcasse en
bloc rectangulaire : **celui-ci doit casser ça** (courbes, ajours, tiges qui s'enroulent, vrais pétales bombés).

**Ce qu'on voit en jeu** : l'arme est petite, en bas à droite, vue **de derrière et du côté GAUCHE** (+X Blender). On voit
le dos de la carcasse, son flanc gauche, le barillet, le dessus et la gauche du canon. Mets l'effort là : grandes formes
lisibles, couleurs franches. Le flanc droit se voit à l'inspection et chez les autres joueurs : même soin, moins critique.

## 2. Repères

Ceux du §2 de `CONTRAT_MODELE.md`, aux mêmes positions et tolérances (`Marqueur_Prise`, `_Haut`, `_Bout`, `_Centre`,
`_Visee`, `_AxeChien`, `_AxeDetente`, `_AxeGrue`). Rien ne dépasse la ligne de mire (z de `Marqueur_Visee`) sauf le guidon
et la hausse ; en visée (`vue_ads.png`) la mire est dégagée : aucun pétale dans le cran, même lotus grand ouvert.

## 3. Pièces (noms EXACTS)

Mécanique : `Corps_*` (fixes : au moins `Corps_Carcasse`, `Corps_Canon`, `Corps_Crosse`, `Corps_Tiges`, `Corps_Petales`,
`Corps_Feuilles`), `Barillet`, `Barillet_Cartouche_1..6`, `Grue`, `Chien`, `Detente` : mêmes règles d'animation et de
non-collision que le contrat commun. Barillet = réceptacle de lotus ; cartouche = graine (culot or, corps, petite bille
rose nacrée visible à l'arrière).

| Pièce | Ce que c'est | Ce que le jeu en fait |
|---|---|---|
| `Lotus_G_Ext_1` … `_6` | les 6 pétales EXTÉRIEURS du grand lotus du flanc GAUCHE (+X), en rosace autour de son centre, sur la carcasse juste derrière le barillet ; un pétale = une pièce | chacun pivote sur sa charnière (sa base) : du bouton fermé à grand ouvert |
| `Lotus_G_Int_1` … `_5` | les 5 pétales INTÉRIEURS, plus petits et plus dressés, décalés d'un demi-pas | pareil |
| `Coeur_G` | le cœur d'étamines doré (petite couronne de grains) | néon or, sa force suit la série |
| `Lotus_D_Ext_1..6`, `Lotus_D_Int_1..5`, `Coeur_D` | le même lotus en miroir sur le flanc droit | pareil |
| `Marqueur_AxeLotus_G`, `Marqueur_AxeLotus_D` | repère au CENTRE de la base de chaque lotus | lus par le jeu |
| `Bouche_1` … `_5` | les 5 petits pétales du bouton de la bouche du canon (celui du haut plus court : sous la mire) | s'écartent au tir et se referment |
| `Marqueur_AxeBouche` | centre du cercle des charnières de ces pétales, dans l'axe du canon | lu par le jeu |
| `Bourgeon_1` … `_4` | 4 petits bourgeons clos le long des tiges, sur le dessus-gauche du canon et de la carcasse, 1 = près de la carcasse, 4 = près de la bouche | toujours visibles |
| `Fleur_1` … `_4` | la petite fleur ouverte (une pièce, 6-8 pétales) autour de chaque bourgeon, centrée dessus | le jeu la fait grandir de 0 à sa taille quand elle éclot |
| `Goutte` | une goutte de rosée (sphère un peu aplatie, 5-6 mm) posée dans une feuille de nénuphar en coupe, à l'arrière-gauche de la carcasse, visible en jeu | roule dans la coupe |
| `Marqueur_AxeGoutte` | fond de la coupe | lu par le jeu |

- **Pose modélisée** = lotus **à demi ouvert** (belle pose d'inventaire), fleurs du canon ouvertes, bouton de la bouche
  presque fermé.
- **Charnières** : pour chaque pétale mobile, donne dans `fiche.json` le point de charnière, la direction de l'axe et les
  angles signés « fermé » et « grand ouvert » par rapport à la pose modélisée. Sans aucune collision franche : ni avec le
  barillet qui tourne ou bascule à 80°, ni avec le chien, ni avec la main (`Bras.fbx`, garde ≥ 5 mm).
- Vu de derrière à gauche, le grand lotus fait **4 à 5 cm** de diamètre ouvert et se lit tout de suite comme un lotus :
  pétales larges, pointus, bombés, en deux rangs, dégradé crème vers magenta.
- `Coeur_*` et `Goutte` : sans texture (couleur unie). Toutes les autres pièces sont dans l'atlas.
- Noms interdits (sous-chaînes) : la liste du §3 du contrat commun, plus `Epines`, `Ampoule`, `Grelot`, `Etoile`, `Lave`,
  `Yeux`, `Machoire`, `Ame_`, `Linceul`, `Couronne`, `Lueur`. Seuls préfixes permis : `Corps_`, `Barillet`, `Grue`,
  `Chien`, `Detente`, `Lotus_`, `Coeur_`, `Bouche_`, `Bourgeon_`, `Fleur_`, `Goutte`, `Marqueur_`.

## 4. Budget, UV, textures

- **14 000 à 20 000 triangles** (repères exclus), aucune pièce au-dessus de 9 500. Pétales : bombés et épais (jamais un
  plan sans épaisseur ; les deux faces se voient), 90 à 220 triangles chacun.
- Un seul atlas **2048**, 4 cartes : `Dawnlotus_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`, `_Normale.png` (OpenGL
  Y+). Pétales : dégradé base → pointe et nervures dans la couleur, nervures aussi dans la normale. Laque prune : léger motif
  d'**ondes d'eau** gravées à l'or très fin (cercles concentriques qui se croisent), discret. Mêmes pièges Roblox que le §4
  du contrat commun (métal sombre = noir pur, métal trop lisse = ciel blanc). Les pétales doivent rester ROSES sur une map
  très claire : saturer.

## 5. Livraison (dans `blender/dawnlotus/sheriff/`, nulle part ailleurs)

1. `build_dawnlotus.py` : génère TOUT, relançable (en direct = la scène ; en arrière-plan = UV, cuisson, rendus, export) ;
2. `Dawnlotus_Sheriff.blend` (scène sauvée à part, jamais le fichier ouvert du user) ;
3. `Sheriff_Dawnlotus.fbx`, les 4 PNG ;
4. `fiche.json` : `id`, `nom`, `modele: "SheriffMesh_Dawnlotus"`, `corps` / `crosse` / `detail` / `accent` (sRGB), les
   positions des repères, et `petales` : liste de `{ "nom", "charniere": [x,y,z], "axe": [x,y,z], "ferme_deg", "ouvert_deg" }`
   (repère Blender en mètres, règle de la main droite, 0° = pose modélisée), `goutte` : `{ "coupe": [x,y,z], "normale":
   [x,y,z], "rayon_m" }` ;
5. `triangles.txt` (par pièce + vérifications à 0 erreur + garde au bras) ;
6. `rendus/` : `vue_jeu.png` (demi ouvert), `vue_jeu_ferme.png`, `vue_jeu_ouvert.png` (5 kills), `vue_ads.png`,
   `vue_ads_ouvert.png`, `vue_jeu_clair.png` (ciel très clair), `vue_jeu_sombre.png`, `meca_*.png` (les 4 poses habituelles),
   `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png` (le lotus), `vitrine_ouvert.png`, `vitrine_dos.png` ;
7. `COMPTE_RENDU.md` (15 lignes max).

## 6. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/dawnlotus/sheriff/` (lire les autres : oui). Pas de Studio, pas d'envoi, pas de
  `git`, rien de payant.
- **Journal** : tiens `blender/dawnlotus/sheriff/JOURNAL.md` (état, décisions, ce qui reste) pour qu'on puisse reprendre.
- **Blender en direct** : le user aime voir l'arme se monter dans SON Blender. Un seul agent à la fois : verrou
  `C:\Users\User\Documents\SixShots\blender\.verrou_blender`, pris de façon atomique
  (`( set -o noclobber; echo dawnlotus > /c/Users/User/Documents/SixShots/blender/.verrou_blender )`), supprimé en sortant
  **même en cas d'erreur**. Ta scène `Dawnlotus_Sheriff`, ta collection ; ne vide jamais ce qui n'est pas à toi (détache avant
  de vider), jamais `read_factory_settings`, jamais de sauvegarde du .blend ouvert. Monte l'arme pièce par pièce. Cuisson,
  rendus et export se font en arrière-plan :
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>` (chemins ABSOLUS).
- **Auto-critique, au moins 3 tours**, en regardant tes images : est-ce qu'on lit « lotus » en une seconde dans
  `vue_jeu.png`, à sa vraie petite taille ? Est-ce que ça fait envie ? Corrige : carcasse en bloc, pétales plats ou en
  plastique, rose délavé, prune noire, tiges en spaghetti, mire bouchée, ressemblance avec Gaia, Kitsune ou Eclipse.
