# Contrat du modèle : Sheriff « CURSED TREASURE » (id `Pirate`, LEGENDARY) et ses 4 couleurs

À lire d'abord : `docs/pirate/DIRECTION_ARTISTIQUE.md`, l'ANNEXE et la section M du prompt (`C:\Users\User\Documents\SixShots_fichiers_prives\
prompt_agent_retours_pirate.md`), `docs/skins_basiques/CONTRAT_MODELE.md` (§2 repères, §3 pièces et noms interdits, §4 UV et textures :
ils s'appliquent sauf ce qui est dit ici) et la skill `C:\Users\User\.claude\skills\blender-armes\SKILL.md`. Livraison modèle à suivre et
scripts à réutiliser : `blender/moustique/sheriff/` (`outils_mosquito.py`, `livrer_mosquito.py`, `suite_mosquito.py`, `verifier_fbx.py`) et
`blender/reckoning/sheriff/`. **Concentre-toi uniquement sur ce skin et pousse sa qualité au maximum** (mots du user).

Le pilote fait les envois, Studio, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Ce qu'on voit en jeu

L'arme est petite, en bas à droite, vue **de derrière et du côté GAUCHE** (+X Blender) : `blender/moustique/sheriff/rendus/vue_jeu.png`
donne la vraie taille. On voit le **château arrière** (dos de la carcasse), le flanc gauche, le barillet, le chien, le dessus et la gauche
du canon et du fût. Mets l'effort là : grandes formes, contraste fonte noire / or patiné / bois. Le flanc droit se voit à l'inspection et
chez les autres joueurs : même soin.

## 2. Repères

Ceux du §2 du contrat commun, mêmes positions et tolérances. La bouche évasée reste sous la ligne de mire (guidon posé dessus) : en visée,
la mire est dégagée, sabords fermés ET ouverts.

## 3. Pièces (noms EXACTS)

Mécanique commune : `Corps_Carcasse` (château arrière, pontet), `Corps_Canon` (pans, bouche évasée, guidon), `Corps_Fut` (bois, lisse
d'or), `Corps_Crosse` (bois, incrustations), `Corps_Calotte` (calotte d'or, crâne stylisé en bas-relief), `Barillet` (6 chambres percées,
visibles devant et derrière), `Barillet_Cartouche_1..6` (la tranche d'une pièce d'or en guise de culot), `Grue`, `Chien`, `Detente`.

| Pièce | Ce que c'est | Ce que le jeu en fait |
|---|---|---|
| `Barillet_Doublon_1..6` | 6 pièces anciennes en relief (rose des vents ou crâne, listel, bord irrégulier) serties entre les cannelures, une par chambre, alignées avec `Barillet_Cartouche_1..6` | tournent avec le barillet |
| `Barillet_Halo_1..6` | un liseré très fin autour de chaque doublon | s'éteint quand la balle part |
| `Sabord_G_1..5`, `Sabord_D_1..5` | les volets des sabords, gauche (+X) et droite ; 1 = le plus près du barillet ; charnière en haut ; les 5 charnières d'un flanc sont **sur une seule ligne droite** | s'ouvrent de 0° (fermé, pose modélisée) à 75° |
| `Lueur_Sabord_G_1..5`, `Lueur_Sabord_D_1..5` | le fond lumineux de chaque sabord, dans le bois, visible seulement volet ouvert | s'allume |
| `Lueur_Vitrail_1..5` | les 5 fenêtres du château arrière, face au joueur ; 1 = la première à s'allumer ; meneaux en `Corps_Carcasse` | une de plus par kill |
| `Lueur_Gravure_1..4` | un filet fin et continu dans les gravures du canon (dessus gauche et flanc gauche surtout), en 4 tronçons ; 1 = à la bouche, 4 = près du chien ; courbe et irrégulier (écume, ligne de rhumb), **jamais un trait de néon droit** | l'énergie y remonte |
| `Chien_Silex` | le silex taillé, serré dans les mâchoires du chien, 6 à 8 mm, lisible de derrière | lueur |
| `Marqueur_AxeSabord_G`, `_D` | un point de la ligne de charnières de chaque flanc | lus par le jeu |

- `Barillet_Halo_*`, `Lueur_*`, `Chien_Silex` : sans texture (couleur unie). Tout le reste est dans l'atlas.
- Noms interdits : la liste du §3 du contrat commun (dont **`Crane`**), plus `Epines`, `Ampoule`, `Grelot`, `Etoile`, `Lave`, `Yeux`, `Ame_`,
  `Linceul`, `Couronne`, `Lotus`, `Coeur`, `Iris`, `Membrane`, `Nervure`, `Hublot`, `Aiguille`. Préfixes permis : ceux du tableau, `Corps_`,
  `Barillet`, `Grue`, `Chien`, `Detente`, `Marqueur_`.
- Aucune collision : volets ouverts à 75°, barillet tourné ou basculé de 80°, chien, main (`blender/Bras.fbx`, garde ≥ 5 mm).
- **RIEN NE PEND** (règle absolue du user) : pas d'anneau de crosse, de chaîne, de corde libre, d'ancre, de charme.

## 4. Budget, UV, textures

- **14 000 à 20 000 triangles**, aucune pièce au-dessus de 9 500.
- Un seul atlas **2048**, 4 cartes : `Pirate_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`, `_Normale.png` (OpenGL Y+), et
  `Pirate_Masques.png` (mêmes UV ; rouge = bois, vert = or, bleu = fonte ; bronze = noir) pour les couleurs.
- Ciselures, bordages, veines et gravures : relief dans la **normale** et ombre dans les creux de la carte de couleur. L'or a des creux
  bruns et des arêtes claires ; le bois a un vrai fil et un vernis ancien ; la fonte a un grain.
- Pièges Roblox du §4 du contrat commun (métal sombre = noir pur ; métal lisse = ciel blanc ; or trop clair = jaune de jouet).

## 5. Livraison (dans `blender/pirate/sheriff/`)

1. `build_pirate.py` (+ modules) : génère TOUT, relançable ; 2. `Pirate_Sheriff.blend` ; 3. `Sheriff_Pirate.fbx` et les 5 PNG ;
4. `fiche.json` : `id`, `nom`, `modele: "SheriffMesh_Pirate"`, `corps` / `crosse` / `detail` / `accent` (sRGB), positions des repères, et
   `pivots` : `{ "pieces": [...], "point": [x,y,z], "axe": [x,y,z], "min_deg", "max_deg", "pose_deg" }` (repère Blender en mètres, main droite) ;
5. `triangles.txt` (par pièce, vérifications à 0 erreur, garde au bras) ;
6. `rendus/` : `vue_jeu.png` (0 kill), `vue_jeu_5kills.png`, `vue_ads.png`, `vue_ads_5kills.png`, `vue_jeu_clair.png`, `vue_jeu_sombre.png`,
   `meca_*.png`, `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_droite.png`, `vitrine_dos.png` (château arrière), `vitrine_detail.png`
   (barillet, doublons, sabords ouverts), `vitrine_calotte.png`, et `comparaison.png` : même caméra, côte à côte avec le Kraken, le Reckoning,
   Solaris, Chronos, Sovereign, RGX Gold et le Mosquito ;
7. **les 4 couleurs** (§9 de la direction artistique), APRÈS la validation de la base : `blender/couleurs/Pirate/<id>_Couleur.png`
   (1024 x 1024, sans alpha), `blender/couleurs/Pirate/planche.png` et `blender/couleurs/Pirate/palettes_pirate.json` (même format que les entrées du
   Mosquito dans `docs/couleurs/palettes.json`, à lire comme modèle) ; règles : `docs/couleurs/CONTRAT_PALETTES.md` ;
8. `COMPTE_RENDU.md` (15 lignes max) et `JOURNAL.md` tenu au fil de l'eau (état, décisions, reste à faire) pour pouvoir reprendre.

## 6. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/pirate/sheriff/` et `blender/couleurs/Pirate/`. Pas de Studio, pas d'envoi, pas de `git`, rien de
  payant (aucun `generate_*`, aucun modèle téléchargé).
- **Blender en direct** : le user aime voir l'arme se monter dans SON Blender ouvert (outils `mcp__blender__*`). Tu es le seul agent dessus.
  Verrou `C:\Users\User\Documents\SixShots\blender\.verrou_blender` pris de façon atomique et supprimé en sortant. Ta scène
  `Pirate_Sheriff`, ta collection ; ne vide ni ne supprime jamais ce qui n'est pas à toi, jamais `read_factory_settings`, jamais de
  sauvegarde du .blend ouvert. Monte l'arme pièce par pièce, visiblement. S'il n'est pas joignable, travaille en arrière-plan et dis-le.
- Cuisson, rendus, export en arrière-plan : `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`
  (chemins ABSOLUS), par lots, 2 au plus à la fois ; aperçus petits, qualité finale à la fin.
- **Au moins 4 tours d'auto-critique** sur les images : lit-on « revolver de capitaine » en deux secondes dans `vue_jeu.png`, à sa vraie
  petite taille ? est-ce magnifique, crédible et menaçant, ou un jouet / un accessoire de déguisement ? trop chargé ? la confusion
  avec le Kraken ou le Reckoning est-elle impossible, même en silhouette noire ? Le chien, les fenêtres et le premier sabord se
  lisent-ils de derrière ? Refais ce qui est « à peu près » : ça déçoit le user.
