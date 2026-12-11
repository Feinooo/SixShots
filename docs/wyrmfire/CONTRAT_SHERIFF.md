# Contrat du modèle : Sheriff « WYRMFIRE » (le revolver dragon, MYTHIC)

À lire avec `docs/wyrmfire/DIRECTION_ARTISTIQUE.md` (l'intention, la palette, les motifs, **la règle d'or §0**) et
`docs/skins_basiques/CONTRAT_MODELE.md` (le contrat des skins de base : lis-le en entier ; ses §2, §3 et §4
s'appliquent ici sauf ce qui est dit ci-dessous).

Le pilote de la mission fait les uploads, l'installation dans Studio, le code des animations / sons / effets et les
tests en jeu. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Ce que c'est

- Le 10e et dernier revolver du LOADOUT, rareté MYTHIC. Niveau attendu : celui du Water Gun
  (`blender/build_watergun.py`, rendus dans `blender/watergun/rendus/`) : silhouette forte, matières riches, détails
  ciselés, lisible en vue FPS.
- **Il reste sous le bundle de Noël HOLLYQUILL** (le user y tient) : ne reprends AUCUN motif ni aucune idée du
  Hollyquill (`blender/hollyquill/`) : pas de piquants, pas de crête dorsale, pas de rangée de lumières, pas de
  houx / givre / or ciselé façon décoration. Tu peux lire `blender/hollyquill/sheriff/build_hollyquill.py` pour la
  TECHNIQUE (vérifications réécrites, atlas 2048, cuisson, contrôle de la garde au bras), jamais pour le design.
- Un **vrai revolver à barillet de 6 coups** (le HUD, les balles, la recharge l'attendent), forgé dans un dragon.
  Modèle neuf, pas une recoloration.
- Pur cosmétique : même taille, même prise en main, même ligne de tir que les autres Sheriff.

## 2. Repères, axes, échelle : IDENTIQUES aux skins de base

Tout le §2 de `CONTRAT_MODELE.md` : mètres, X = flanc gauche, -Y = canon, Z = haut, transformations appliquées, les 8
repères aux mêmes positions et tolérances (`Marqueur_Prise`, `_Haut`, `_Bout`, `_Centre`, `_Visee`, `_AxeChien`,
`_AxeDetente`, `_AxeGrue`), même enveloppe de proportions. La visée ADS doit rester dégagée (rendu `vue_ads.png`).

**La tête du dragon** est au bout du canon : `Marqueur_Bout` (0, -0.235, 0.060) est **dans la gueule**, au centre
de l'ouverture (la balle et le jet de feu sortent de là). La tête est longue et basse ; **rien ne dépasse la ligne
de mire** (z de `Marqueur_Visee`, 0.0942) : le guidon est le haut de la tête (une petite arête ou le début d'une
corne, fin), et il doit apparaître dégagé dans le cran de mire en ADS. Les cornes sont couchées vers l'arrière le long
du canon, sous la ligne de mire.

## 3. Les pièces (noms EXACTS : le jeu s'en sert)

Les pièces mécaniques du §3 de `CONTRAT_MODELE.md`, avec les mêmes règles d'animation et de non-collision :
`Corps_*`, `Barillet` (+ `Barillet_<x>`), `Barillet_Cartouche_1` … `_6` (cartouches entières, une par chambre),
`Grue` (+ `Grue_<x>`), `Chien` (+ `Chien_<x>`), `Detente` (+ `Detente_<x>`), les 8 repères.

En plus, propres au Wyrmfire :

| Pièce | Obligatoire | Ce que c'est | Ce que le jeu en fait |
|---|---|---|---|
| `Machoire` | oui | la **mâchoire inférieure** du dragon avec ses dents (une seule pièce), modelée FERMÉE | elle **s'ouvre** en tournant autour de `Marqueur_AxeMachoire` (axe parallèle à X) : d'un coup à chaque tir, lentement à l'inspection, deux claquements dans une attente, à la recharge (le dragon expire la chaleur) |
| `Marqueur_AxeMachoire` | oui | repère sur l'axe de la charnière (vers l'arrière de la mâchoire, sous le canon) | lu par le jeu |
| `Marqueur_Naseaux` | oui | repère au bout du museau, entre les naseaux | le jeu y fait sortir de la fumée (attentes, inspection) |
| `Lave_Gorge` | oui | la **gorge de lave** au fond de la gueule (visible quand elle s'ouvre, un peu visible fermée entre les dents) | allumée en Neon, sa couleur suit la CHALEUR |
| `Lave_Braise` | oui | la **braise** ronde serrée par la griffe au bas de la crosse | pareil |
| `Lave_<x>` | conseillé | 1 à 3 pièces de **fentes de lave** en vraie géométrie (incrustées entre les écailles du flanc DROIT de la carcasse et du cou, celui qu'on voit en jeu ; ex. `Lave_Flanc`, `Lave_Cou`) | pareil : ce sont elles qui montrent la chaleur en vue FPS |
| `Barillet_Lave` | conseillé | les fentes de lave du barillet « œuf de dragon » (tournent avec lui) | pareil, et tourne avec le barillet |
| `Yeux` | oui | les deux yeux (une seule pièce), petits, en relief dans les orbites | allumés en Neon, leur couleur suit la série de kills |

- Une pièce `Lave_*` / `Barillet_Lave` / `Yeux` = SANS texture (couleur unie dans son matériau : lave (150, 40, 12),
  yeux (255, 150, 40)) ; elles ne vont pas dans l'atlas.
- **Les fines fentes** entre toutes les autres écailles sont dans la **carte d'émission** de l'atlas (§4) : elles
  brillent tout le temps, sans animation. Les pièces `Lave_*` sont les grosses, celles que le jeu anime.
- Le reste du décor (écailles, cornes, dents du haut, griffe, cuir, bagues de bronze) est dans les `Corps_*` (ou
  `Barillet_<x>` pour ce qui tourne avec le barillet). La tête et la mâchoire du HAUT sont dans `Corps_Tete`.

**Mâchoire** : ouverte au maximum, elle ne touche rien (ni le canon, ni la grue, ni la tige d'éjection, ni le
barillet basculé) et ne monte jamais dans la trajectoire de la balle (le long de -Y depuis `Marqueur_Bout`). Ouverte
à fond, la gorge de lave doit bien se voir en vue FPS (rendu `vue_jeu_gueule.png`). Donne dans `fiche.json` l'angle
« ouvert » proposé et l'angle maximum sans collision.

**Bras** : la griffe et la braise sont SOUS la main, jamais dedans. Vérifie la garde avec le bras du jeu
(`Bras.fbx`, posé comme dans `rendu_jeu` ; voir comment `build_hollyquill.py` le charge et mesure la garde).

Noms interdits (sous-chaînes) : ceux du §3 de `CONTRAT_MODELE.md` (`Aile`, `Shroud`, `Wing`, `Crystal`, `Reservoir`,
`Eau_`, `Neon`, `Verre`, `Teinte`, `Reflet`, `Eclat`, `Poli`, `Clair`, `Compteur`, `Bordure`, `Bordeaux`, `Rouge`,
`Noir`, `Fonce`, `Acier`, `Crosse_`, `Trigger`, `Crane`, `Handle`, `Bras`, `Interne`, `Flux`, `Piston`, `Pompe`) +
`Epines`, `Ampoule`, `Grelot`, `Etoile`. « Chien » seulement au début du nom. Seuls préfixes permis : `Corps_`,
`Barillet`, `Grue`, `Chien`, `Detente`, `Machoire`, `Lave_`, `Yeux`, `Marqueur_`.

## 4. Budget, UV, textures

- **12 000 à 18 000 triangles** pour toute l'arme (repères exclus), aucune pièce au-dessus de 9 500. Les écailles
  coûtent cher : relief dans la carte normale pour les petites, vraie géométrie seulement pour les grandes plaques du
  dos et du flanc droit (celles qu'on voit en jeu) et pour la silhouette de la tête.
- Un seul **atlas UV** pour toutes les pièces texturées (pas `Lave_*`, `Barillet_Lave`, `Yeux`), **2048 × 2048**,
  **5 cartes** cuites : `Wyrmfire_Couleur.png` (sRGB), `_Metal.png`, `_Rugosite.png`, `_Normale.png` (tangente
  OpenGL Y+), et `_Emissif.png` = **masque d'émission en niveaux de gris** (blanc = lave qui brille : les fines fentes
  entre les écailles, rien d'autre ; le jeu le teinte en orange avec une force réglable). Mêmes règles que le §4 de
  `CONTRAT_MODELE.md` (un seul Principled par matériau, usure par Pointiness/AO, motifs en coordonnées Object, pièges
  Roblox : métal sombre = noir pur, métal trop lisse = ciel blanc).
- Écailles : lisibles à la distance du jeu (la vue FPS voit surtout le flanc droit, le dessus du barillet, le cou et
  la tête) ; pas un bruit uniforme : des plaques nettes, plus grandes sur le dos.

## 5. Outils

`blender/skins_basiques/commun_basique.py` (voir §6 de `CONTRAT_MODELE.md`) fait déjà : scène dédiée en direct,
repères, matériaux, vérification, atlas, cuisson, rendus caméra du jeu (`rendu_jeu`, vue hanche et ADS), planche
mécanique, vitrine, export FBX (avec le découpage des cartouches). Exécute-le tel quel ; **ne le modifie pas** (ce qui
manque, comme la vérification des noms `Machoire` / `Lave_` / `Yeux`, la 5e carte ou la pose de la mâchoire :
réécris-le dans ton script et dis-le dans ton compte rendu). La skill de rendu
`C:\Users\User\.claude\skills\blender-armes\SKILL.md` (studio de rendu, goûts du user) : lis-la.

## 6. Ce que tu livres (dans `blender/wyrmfire/sheriff/`, et nulle part ailleurs)

1. `build_wyrmfire.py` : génère TOUT (aperçu en direct + UV/bake/rendus/export en headless), relançable ;
2. `Sheriff_Wyrmfire.fbx` (pièces + repères) ;
3. les 5 PNG 2048 ;
4. `fiche.json` :
   ```json
   { "id": "Wyrmfire", "nom": "Wyrmfire", "modele": "SheriffMesh_Wyrmfire",
     "corps": [r,g,b], "crosse": [r,g,b], "detail": [r,g,b], "accent": [r,g,b],
     "machoire": { "axe": [x,y,z], "angle_ouvert_deg": 0.0, "angle_max_deg": 0.0 },
     "naseaux": [x,y,z],
     "lave": [ { "nom": "Lave_Gorge", "couleur": [r,g,b] } ],
     "yeux": { "nom": "Yeux", "couleur": [r,g,b] },
     "emissif": { "teinte": [r,g,b], "force": 1.5 },
     "textures": { "couleur": "...", "metal": "...", "rugosite": "...", "normale": "...", "emissif": "..." } }
   ```
   `axe` = position du repère (m) ; `angle_ouvert_deg` = l'angle signé (rotation autour de +X en Blender, règle de la
   main droite) de la gueule « grande ouverte » que tu proposes ; `angle_max_deg` = l'angle signé au-delà duquel ça
   touche quelque chose ;
5. `triangles.txt` (compte par pièce + vérifications à 0 erreur, garde au bras) ;
6. `rendus/` : `vue_jeu.png`, `vue_jeu_gueule.png` (gueule ouverte, lave allumée), `vue_ads.png`,
   `vue_jeu_sombre.png`, `meca_repos_profil.png`, `meca_tir_profil.png`, `meca_barillet30_profil.png`,
   `meca_ouvert_hero.png`, `vitrine_hero.png`, `vitrine_profil.png`, `vitrine_detail.png` (la tête),
   `vitrine_gueule.png` (gueule ouverte) ; pour ces rendus, les pièces de lave et les yeux sont allumés (émission)
   comme en jeu ;
7. `COMPTE_RENDU.md` : 15 lignes max (intention, silhouette, matières, ce qui a été corrigé à l'auto-critique,
   triangles, points à surveiller en jeu).

## 7. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/wyrmfire/sheriff/`. Pas de Studio, pas d'upload, pas de `git`.
- **Blender en direct** (le user aime voir le travail dans SON Blender ; il n'y en a qu'un et un autre agent peut
  travailler en même temps) : verrou **commun** `C:\Users\User\Documents\SixShots\blender\.verrou_blender`, pris de
  façon atomique (Git Bash : `( set -o noclobber; echo wyrmfire_sheriff > /c/Users/User/Documents/SixShots/blender/.verrou_blender )` ;
  si la commande échoue, le verrou est pris : avance en headless et réessaie plus tard). Supprime-le en sortant,
  **même en cas d'erreur**, et ne le garde pas plus de 15 minutes d'affilée. En direct : ta scène à toi
  (`Wyrmfire_Sheriff`), ne vide que ta collection, jamais `read_factory_settings`, jamais de sauvegarde du .blend
  ouvert, ne touche pas aux scènes des autres ; avant de vider une scène, détache toute collection qui n'est pas à
  elle. Bake, rendus et export se font en headless
  (`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script>`, chemins ABSOLUS).
- **Auto-critique** avant de livrer, au moins 2 itérations : compare `vue_jeu.png`, `vue_jeu_gueule.png`,
  `vue_ads.png` et la vitrine à l'intention. Corrige ce qui est fade, illisible, trop chargé, trop sombre (écailles
  noires), trop brillant, une mire bouchée, une tête qui ressemble à un jouet ou à un lézard mignon, une lave qu'on ne
  voit pas, ou quoi que ce soit qui rappelle le Hollyquill. Le résultat doit donner envie : c'est le dernier revolver
  du jeu.
