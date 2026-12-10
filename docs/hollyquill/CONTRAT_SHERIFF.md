# Contrat du modèle : Sheriff « HOLLYQUILL » (bundle exclusif Noël 2026)

À lire avec `docs/hollyquill/DIRECTION_ARTISTIQUE.md` (l'intention, la palette, les motifs) et
`docs/skins_basiques/CONTRAT_MODELE.md` (le contrat des skins de base, dont celui-ci reprend les repères et la
mécanique : lis-le en entier, ses §2, §3 et §4 s'appliquent ici sauf ce qui est dit ci-dessous).

Le pilote de la mission fait les uploads, l'installation dans Studio, le code des animations / sons / effets et les
tests en jeu. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Ce que c'est

- Le skin le plus rare du jeu. Niveau attendu : au moins celui du Water Gun (`blender/build_watergun.py`, rendus dans
  `blender/watergun/rendus/`), idéalement au-dessus : silhouette forte, matières riches, détails ciselés, lisible.
- Un **vrai revolver à barillet de 6 coups** (le HUD, les balles, la recharge l'attendent), habillé en « hérisson de
  Noël ». Ce n'est pas une recoloration d'un modèle existant : modèle neuf.
- Pur cosmétique : même taille, même prise en main, même ligne de tir que les autres Sheriff.

## 2. Repères, axes, échelle : IDENTIQUES aux skins de base

Tout le §2 de `CONTRAT_MODELE.md` : mètres, X = flanc gauche, -Y = canon, Z = haut, transformations appliquées, les 8
repères aux mêmes positions et tolérances (`Marqueur_Prise`, `_Haut`, `_Bout`, `_Centre`, `_Visee`, `_AxeChien`,
`_AxeDetente`, `_AxeGrue`), même enveloppe de proportions. La visée ADS doit rester dégagée (rendu `vue_ads.png`).

## 3. Les pièces (noms EXACTS : le jeu s'en sert)

Les pièces mécaniques du §3 de `CONTRAT_MODELE.md`, avec les mêmes règles d'animation et de non-collision :
`Corps_*`, `Barillet` (+ `Barillet_<x>`), `Barillet_Cartouche_1` … `_6` (cartouches entières, une par chambre),
`Grue` (+ `Grue_<x>`), `Chien` (+ `Chien_<x>`), `Detente` (+ `Detente_<x>`), les repères.

En plus, propres au Hollyquill :

| Pièce | Obligatoire | Ce que c'est | Ce que le jeu en fait |
|---|---|---|---|
| `Epines_1` … `Epines_N` (N = 3 à 6) | oui | les **crêtes de piquants** : chaque crête = une rangée de piquants (une seule pièce), couchés vers l'arrière au repos (« lissés ») | chaque crête **se hérisse** : elle tourne autour de son axe (`Marqueur_AxeEpines_<i>`, axe parallèle à X) jusqu'à « dressée », en vague (1 → N), au tir (un peu), au kill (fort), à l'inspection et au palier des 5 kills |
| `Marqueur_AxeEpines_1` … `_N` | oui | un repère par crête, sur la ligne de pivot (la base des piquants) | lu par le jeu |
| `Ampoule_1` … `Ampoule_6` | oui | 6 petites **ampoules de guirlande** (rouge, vert, or alternés), fixes, le long d'un fil (le fil est dans `Corps_Guirlande`) ; 1 = la plus à l'arrière, 6 = la plus à l'avant | **les balles restantes** : le jeu les allume (Neon) / les éteint une par une au tir et les rallume une par une à la recharge ; elles clignotent au kill. Une ampoule = une pièce SANS texture (couleur unie dans son matériau) |
| `Corps_Etoile` | oui | le **guidon en étoile** dorée à 5 branches : le sommet de la branche du haut = la ligne de mire (`Marqueur_Visee`) | rien (fixe) ; elle doit rester fine pour ne pas boucher la cible en visée |

Placement des crêtes (c'est l'image forte du skin, elles doivent se VOIR en vue FPS) : dos de la carcasse derrière le
chien, dos de la crosse, et/ou sous le canon. **Jamais au-dessus de la ligne de mire**, jamais là où la main tient la
crosse (face avant de la poignée), jamais dans la course du chien, du barillet basculé ou de la grue. Vérifie la
pose « dressée » : aucune collision avec une autre pièce, et rien qui monte dans le champ de visée en ADS.

Le reste du décor (houx et baies, filets dorés, pomme de pin du barillet, givre, petite tête de hérisson au bas de la
crosse si tu veux) est dans les `Corps_*` (ou `Barillet_<x>` pour ce qui tourne avec le barillet).

Noms interdits (sous-chaînes) : ceux du §3 de `CONTRAT_MODELE.md` (`Aile`, `Shroud`, `Wing`, `Crystal`, `Reservoir`,
`Eau_`, `Neon`, `Verre`, `Teinte`, `Reflet`, `Eclat`, `Poli`, `Clair`, `Compteur`, `Bordure`, `Bordeaux`, `Rouge`,
`Noir`, `Fonce`, `Acier`, `Crosse_`, `Trigger`, `Crane`, `Handle`, `Bras`, `Interne`, `Flux`, `Piston`, `Pompe`).
« Chien » seulement au début du nom. Seuls préfixes permis : `Corps_`, `Barillet`, `Grue`, `Chien`, `Detente`,
`Epines_`, `Ampoule_`, `Marqueur_`.

## 4. Budget, UV, textures

- **12 000 à 20 000 triangles** pour toute l'arme (repères exclus), aucune pièce au-dessus de 9 500. Les piquants
  coûtent cher : piquants à 5-6 côtés, et c'est la silhouette des rangées qui compte.
- Un seul **atlas UV** pour toutes les pièces texturées (pas les ampoules), **2048 × 2048** (le skin le plus rare
  mérite la résolution), 4 cartes PBR cuites : `Hollyquill_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`,
  `_Normale.png` (tangente OpenGL Y+). Mêmes règles que le §4 de `CONTRAT_MODELE.md` (un seul Principled par matériau,
  usure par Pointiness/AO, motifs en coordonnées Object, pièges Roblox : métal sombre = noir pur, métal trop lisse =
  ciel blanc).
- Les ampoules : matériau uni (une couleur par ampoule), pas dans l'atlas.

## 5. Outils

`blender/skins_basiques/commun_basique.py` (voir §6 de `CONTRAT_MODELE.md`) fait déjà : scène dédiée en direct,
repères, matériaux, vérification, atlas, cuisson, rendus caméra du jeu (`rendu_jeu`, vue hanche et ADS), planche
mécanique, vitrine, export FBX (avec le découpage des cartouches). Tu peux l'exécuter tel quel et l'utiliser ;
**ne le modifie pas** (s'il manque quelque chose, par exemple ses vérifications de noms qui ne connaissent pas
`Epines_` / `Ampoule_`, réécris la fonction dans ton script et dis-le dans ton compte rendu). La skill de rendu
`C:\Users\User\.claude\skills\blender-armes\SKILL.md` (studio de rendu, goûts du user) : lis-la.

## 6. Ce que tu livres (dans `blender/hollyquill/sheriff/`, et nulle part ailleurs)

1. `build_hollyquill.py` : génère TOUT (aperçu en direct + UV/bake/rendus/export en headless), relançable ;
2. `Sheriff_Hollyquill.fbx` (pièces + repères) ;
3. les 4 PNG 2048 ;
4. `fiche.json` :
   ```json
   { "id": "Hollyquill", "nom": "Hollyquill", "modele": "SheriffMesh_Hollyquill",
     "corps": [r,g,b], "crosse": [r,g,b], "detail": [r,g,b], "accent": [r,g,b],
     "epines": [ { "nom": "Epines_1", "axe": [x,y,z], "angle_dresse_deg": 0.0, "angle_max_sans_collision_deg": 0.0 } ],
     "ampoules": [ { "nom": "Ampoule_1", "couleur": [r,g,b], "position": [x,y,z] } ],
     "textures": { "couleur": "...", "metal": "...", "rugosite": "...", "normale": "..." } }
   ```
   `axe` = position du repère de la crête (m) ; `angle_dresse_deg` = l'angle (signé, rotation autour de +X en
   Blender, règle de la main droite) qui donne la pose « dressée » que tu proposes ; `angle_max...` = l'angle signé
   au-delà duquel ça touche quelque chose ;
5. `triangles.txt` (compte par pièce + vérifications à 0 erreur) ;
6. `rendus/` : `vue_jeu.png`, `vue_ads.png`, `vue_jeu_sombre.png`, `vue_jeu_herisse.png` (crêtes dressées),
   `meca_repos_profil.png`, `meca_tir_profil.png`, `meca_barillet30_profil.png`, `meca_ouvert_hero.png`,
   `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png`, `vitrine_herisse.png` ;
7. `COMPTE_RENDU.md` : 15 lignes max (intention, silhouette, matières, ce qui a été corrigé à l'auto-critique,
   triangles, points à surveiller en jeu).

## 7. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/hollyquill/sheriff/`. Pas de Studio, pas d'upload, pas de `git`.
- **Blender en direct** (le user aime voir le travail dans SON Blender ; il n'y en a qu'un et plusieurs agents
  travaillent en même temps) : verrou **commun à tous les agents** `C:\Users\User\Documents\SixShots\blender\.verrou_blender`,
  pris de façon atomique (Git Bash : `( set -o noclobber; echo hollyquill_sheriff > /c/Users/User/Documents/SixShots/blender/.verrou_blender )` ;
  si la commande échoue, le verrou est pris : avance en headless et réessaie plus tard). Supprime-le en sortant,
  **même en cas d'erreur**, et ne le garde pas plus de 15 minutes d'affilée. En direct : ta scène à toi
  (`Hollyquill_Sheriff`), ne vide que ta collection, jamais `read_factory_settings`, jamais de sauvegarde du .blend
  ouvert, ne touche pas aux scènes des autres. Bake, rendus et export se font en headless
  (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`, chemins ABSOLUS).
- **Auto-critique** avant de livrer, au moins 2 itérations : compare `vue_jeu.png`, `vue_ads.png`, la vitrine et la
  pose hérissée à l'intention. Corrige ce qui est fade, illisible, trop chargé, trop sombre, trop brillant, une mire
  bouchée, des piquants qui ressemblent à des pics de dragon ou à des épines de cactus, un « jouet en plastique ».
  Le résultat doit donner envie : c'est le skin le plus rare du jeu.
