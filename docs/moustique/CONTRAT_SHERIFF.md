# Contrat du modèle : Sheriff « MOSQUITO » (MYTHIC depuis le 2026-12-23)

À lire avec `docs/moustique/DIRECTION_ARTISTIQUE.md` (l'intention, l'anatomie, la palette, ce qu'il ne faut pas rappeler), l'annexe
du prompt (cahier des charges du user, il fait foi) et `docs/skins_basiques/CONTRAT_MODELE.md` (§2 repères, §3 pièces,
§4 UV et textures : ils s'appliquent ici, sauf ce qui est dit ci-dessous). Exemples complets du même genre de livraison :
`blender/reckoning/sheriff/` et `blender/dawnlotus/sheriff/` (scripts réutilisables : `outils_reckoning.py`,
`suite_reckoning.py`, `verifier_fbx.py`, `blender/skins_basiques/commun_basique.py`). Lis aussi la skill
`C:\Users\User\.claude\skills\blender-armes\SKILL.md`.

Le pilote fait les envois, l'installation dans Studio, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à
git.**

## 1. Ce que c'est

Un vrai revolver à barillet de 6 coups, et un vrai skin légendaire : modèle neuf, même taille, même prise, même ligne de tir que les
autres Sheriffs. Les skins existants ont presque tous une carcasse en bloc rectangulaire et des traits de néon : **celui-ci doit
casser ça** (bosse du thorax, segments qui se recouvrent, trompe effilée, ailes).

**Ce qu'on voit en jeu** : l'arme est petite, en bas à droite, vue **de derrière et du côté GAUCHE** (+X Blender). On voit le dos
bombé de la carcasse, son flanc gauche, le barillet, l'aile gauche, le dessus et la gauche du canon. Mets l'effort là : grandes formes
lisibles, contraste laque noire / anneaux d'argent. Le flanc droit se voit à l'inspection et chez les autres joueurs : même soin.

## 2. Repères

Ceux du §2 de `CONTRAT_MODELE.md`, mêmes positions et tolérances. Rien ne dépasse la ligne de mire (z de `Marqueur_Visee`) sauf le
guidon et la hausse. En visée la mire est dégagée, **ailes couchées ET ailes ouvertes à 40°**.

## 3. Pièces (noms EXACTS)

Mécanique, mêmes règles d'animation et de non-collision que le contrat commun : `Corps_Carcasse` (tête et thorax), `Corps_Canon`
(fourreau de la trompe, guidon), `Corps_Crosse` (abdomen annelé), `Corps_Anneaux` (les anneaux d'argent fixes), `Barillet`,
`Barillet_Cartouche_1..6`, `Grue`, `Chien` (la patte arrière relevée, crête au pouce lisible de derrière), `Detente`. Le barillet
garde **6 chambres percées, visibles à l'avant et à l'arrière**.

| Pièce | Ce que c'est | Ce que le jeu en fait |
|---|---|---|
| `Barillet_Serum_1` … `_6` | 6 ampoules allongées et bombées, une par chambre, serties dans le pourtour du barillet, alignées avec `Barillet_Cartouche_1..6` ; visibles de derrière à gauche | tournent avec le barillet ; s'assombrissent quand la balle part, se rallument à la recharge |
| `Lueur_Thorax_1` … `_5` | la lumière qui passe entre les 5 plaques du dos de la carcasse (arcs courbes, épaisseur irrégulière, jamais des traits droits) ; 1 = en bas, 5 = en haut ; bien visibles **de derrière** | une de plus par kill |
| `Lueur_Trompe_1` … `_4` | le filet de lumière au fond du fourreau ouvert, le long de l'aiguille, en 4 tronçons bout à bout ; 1 = à la bouche, 4 = près du barillet ; forme de goutte étirée, pas de bande | la « gorgée » y remonte de 1 vers 4 |
| `Membrane_G_1`, `Membrane_G_2` | l'aile GAUCHE (+X) en deux feuillets : 1 = la grande lame (9 à 10,5 cm, étroite, bout arrondi), 2 = le petit lobe arrière ; fine mais fermée (visible des deux côtés) ; **couleurs de sommet** (fumé → grenat au bord) | translucides ; pivotent autour de l'axe de l'aile, le 2 avec un peu de retard |
| `Nervure_G_1`, `Nervure_G_2` | les nervures en relief de chaque feuillet : 6 longues nervures qui rayonnent de l'attache, quelques traverses, un bord d'attaque plus épais | bougent avec leur feuillet, s'allument |
| `Membrane_D_1/2`, `Nervure_D_1/2` | l'aile DROITE en miroir | pareil |
| `Marqueur_AxeVoilure_G`, `_D` | l'attache de chaque aile, sur l'avant de la carcasse, au-dessus et en avant du barillet | lus par le jeu |
| `Aiguille` | la pointe de l'aiguille, qui dépasse du fourreau autour de la bouche (le trou du canon reste rond et net) | avance de 6 mm au tir |
| `Palpe_G`, `Palpe_D` | deux lames courtes et courbes de part et d'autre de la bouche | s'écartent de 14° au tir |
| `Marqueur_AxePalpe_G`, `_D` | leur charnière | lus par le jeu |
| `Patte_G_1`, `Patte_G_2`, `Patte_D_1`, `Patte_D_2` | 4 pattes fines repliées le long du dessous et des flancs bas du canon (genou haut, anneaux d'argent, bout effilé **posé contre** le fourreau) ; 1 = avant, 2 = arrière | pivotent de ±10° autour de leur attache |
| `Marqueur_AxePatte_G_1` … `_D_2` | leur attache | lus par le jeu |
| `Facette_G`, `Facette_D` | l'œil composé de chaque flanc : dôme de facettes hexagonales, 18 à 22 mm, juste devant le barillet, sans pupille | lueur sombre qui suit la série |

- **Pose modélisée** = ailes entrouvertes à **18°** (belle pose d'inventaire), pattes repliées, palpes fermés, chien abattu.
- Ouverture des ailes : 0° = couchée contre le canon, jusqu'à **75°** (inspection). L'axe est oblique, pour que l'aile s'ouvre vers
  l'extérieur, un peu vers le bas et **montre sa face au joueur**. Aucune collision : ni avec le barillet qui tourne ou bascule à 80°,
  ni avec la main (`blender/Bras.fbx`, garde ≥ 5 mm), ni entre feuillets. Le barillet et ses chambres restent visibles ailes couchées.
- **RIEN NE PEND** (règle absolue du user) : aucun charme, fil, goutte, chaîne ni bout libre qui tombe. Les pattes sont plaquées et
  raides ; les palpes et les ailes tiennent droit.
- `Barillet_Serum_*`, `Lueur_*`, `Facette_*` : sans texture (couleur unie). `Membrane_*` et `Nervure_*` : couleurs de sommet, sans
  texture. Tout le reste est dans l'atlas.
- Noms interdits (sous-chaînes) : la liste du §3 du contrat commun, plus `Epines`, `Ampoule`, `Grelot`, `Etoile`, `Lave`, `Yeux`,
  `Machoire`, `Ame_`, `Linceul`, `Couronne`, `Lotus`, `Coeur`, `Iris`, `Paupiere`. Seuls préfixes permis : ceux du tableau, `Corps_`,
  `Barillet`, `Grue`, `Chien`, `Detente`, `Marqueur_`.

## 4. Budget, UV, textures

- **14 000 à 20 000 triangles** (repères exclus), aucune pièce au-dessus de 9 500 ; les deux ailes ≤ 3 600 en tout.
- Un seul atlas **2048**, 4 cartes : `Mosquito_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`, `_Normale.png` (OpenGL Y+), et en
  plus `Mosquito_Masques.png` (mêmes UV ; rouge = laque, vert = anneaux d'argent, bleu = acier) : il servira aux 4 couleurs du skin.
- La laque est **profonde et brillante** : reflets d'huile violet et bleu nuit cuits en couleur sur les bombés, liseré plus clair sur les
  arêtes, micro-relief de chitine très fin. Mêmes pièges Roblox que le §4 du contrat commun (métal sombre = noir pur, métal trop lisse =
  ciel blanc). Elle doit rester lisible sur une map sombre : jamais sous (30, 28, 38) en grande surface.

## 5. Livraison (dans `blender/moustique/sheriff/`, nulle part ailleurs)

1. `build_mosquito.py` : génère TOUT, relançable (en direct = la scène ; en arrière-plan = UV, cuisson, rendus, export) ;
2. `Mosquito_Sheriff.blend` (scène sauvée à part, jamais le fichier ouvert du user) ;
3. `Sheriff_Mosquito.fbx` (couleurs de sommet comprises, `colors_type="SRGB"`), les 5 PNG ;
4. `fiche.json` : `id`, `nom`, `modele: "SheriffMesh_Mosquito"`, `corps` / `crosse` / `detail` / `accent` (sRGB), les positions des
   repères, et `pivots` : liste de `{ "pieces": [...], "point": [x,y,z], "axe": [x,y,z], "min_deg", "max_deg", "pose_deg" }` (repère
   Blender en mètres, règle de la main droite, 0° = pose modélisée) pour les ailes, palpes et pattes ;
5. `triangles.txt` (par pièce + vérifications à 0 erreur + garde au bras) ;
6. `rendus/` : `vue_jeu.png`, `vue_jeu_couchee.png` (ailes à 0°, 0 kill), `vue_jeu_5kills.png` (ailes à 40°, thorax plein),
   `vue_ads.png`, `vue_ads_5kills.png`, `vue_jeu_clair.png` (ciel très clair), `vue_jeu_sombre.png`, `meca_*.png` (les 4 poses
   habituelles), `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png` (œil, barillet, ampoules), `vitrine_ailes.png`
   (grandes ouvertes, à contre-jour), `vitrine_dos.png` (le thorax), `vitrine_droite.png` ;
7. `COMPTE_RENDU.md` (15 lignes max).

## 6. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/moustique/sheriff/` (lire les autres : oui). Pas de Studio, pas d'envoi, pas de `git`, rien
  de payant (aucun `generate_*`). Aucune photo de moustique dans le dépôt.
- **Journal** : tiens `blender/moustique/sheriff/JOURNAL.md` (état, décisions, ce qui reste) pour qu'on puisse reprendre.
- **Blender en direct** : le user aime voir l'arme se monter dans SON Blender ouvert (outils `mcp__blender__*`). Un seul agent à la
  fois : verrou `C:\Users\User\Documents\SixShots\blender\.verrou_blender`, pris de façon atomique
  (`( set -o noclobber; echo moustique > /c/Users/User/Documents/SixShots/blender/.verrou_blender )`), supprimé en sortant **même en cas
  d'erreur**. Ta scène `Mosquito_Sheriff`, ta collection ; ne vide ni ne supprime jamais ce qui n'est pas à toi, jamais
  `read_factory_settings`, jamais de sauvegarde du .blend ouvert. S'il n'est pas joignable, travaille en arrière-plan et dis-le.
  Cuisson, rendus et export se font en arrière-plan : `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b
  --factory-startup -P <script>` (chemins ABSOLUS).
- **Commandes lentes** : lance les rendus et cuissons en arrière-plan, par lots indépendants (2 à la fois au plus, une seule carte
  graphique) ; aperçus en petite taille et peu d'échantillons, qualité finale à la fin seulement.
- **Auto-critique, au moins 3 tours**, en regardant tes images : lit-on « revolver » puis « moustique » en deux secondes dans
  `vue_jeu.png`, à sa vraie petite taille ? Est-ce élégant et dangereux ? Mets `vitrine_hero.png` à côté de celui de Gaia, du RGX
  Crimson (`blender/rgx/rendus/rgx_chroma_ROUGE.png`), du Requiem, du Reckoning, de Crimsonite et de Valkyrie : on ne doit pas
  pouvoir les confondre. Corrige : carcasse en bloc, traits de néon droits, noir illisible, aile en plastique ou qui cache le barillet,
  pattes qui font araignée ou qui pendent, œil de mouche comique, surcharge.
