# Contrat des 3 dernières maps de Six Shots (4e, 5e, 6e) — 2026-12-10

Le jeu a 3 maps : **TOYBOX**, **PORT CARGO**, **GRIDLOCK**. Il en faut 3 de plus, **exactement dans le même style**
que les précédentes. Le pilote de la mission installe les maps dans Studio, les branche dans le serveur et les teste
en vraie partie. **Personne d'autre ne touche au code, à Studio ni à git.**

| N° | id | Nom affiché | Direction |
|---|---|---|---|
| 4 | `Sandbar` | **SANDBAR** | DA **plage** |
| 5 | `Vertex` | **VERTEX** | **même DA que GRIDLOCK** (mêmes textures, mêmes couleurs, même finition), mais une map **différente** : nouvelle architecture, nouveau plan de jeu |
| 6 | `Snowglobe` | **SNOWGLOBE** | **Noël** : bonhommes de neige, sapins, cadeaux, Père Noël, la magie de Noël. Elle va avec le bundle de Noël « Hollyquill » (voir `docs/hollyquill/DIRECTION_ARTISTIQUE.md` : houx, guirlandes, or, rouge et vert sapin) |

## 1. Regarde d'abord comment sont faites les autres (OBLIGATOIRE)

- **GRIDLOCK** = la référence de méthode : `blender/map_gridlock.py` (plan en boîtes et rampes sur une grille de
  4 studs, symétrie par rotation de 180°, visuel fusionné par famille + collisions exactes en JSON, pièges des
  « filets blancs » : `ENTERRE`, `INCRUSTE`, `couvert()`, `verifier_chevauchements()`), `blender/map_gridlock_textures.py`,
  `blender/gridlock_caisse_texture.py`, `blender/gridlock_installer_gen.py` → `blender/gridlock/gridlock_installer.lua`,
  `blender/gridlock/gridlock_donnees.json`. Son entrée dans le serveur : `src/ServerScriptService/ArenaServer.server.lua`,
  table `CARTES`, entrée `id = "Gridlock"` (lumière sur mesure, spawns, murs invisibles, barils).
- **TOYBOX** et **PORT CARGO** sont construites en blocs par le code du serveur (même table `CARTES`, entrées
  `Toybox` et `Cargo`) : lis leurs palettes, leurs commentaires et leurs plans (tailles, hauteurs, couverts).
- Le style commun : plein jour très lumineux, couleurs saturées et franches, formes simples et nettes (blocs, arêtes
  vives), peu de détails mais bien choisis, 60 % neutre / 30 % couleur / 10 % accents, lisible d'un coup d'œil,
  « cartoon propre » façon shooter Roblox moderne. Ni réaliste, ni chargé, ni sombre.

## 2. Un vrai terrain de FPS (règles de jeu)

- Arène carrée de **200 à 240 studs** de côté (`demi` 100-120), murs d'enceinte pleins + murs invisibles jusqu'à
  Y = 300 (le serveur les pose, donne juste `demi`).
- Combat **rapproché à moyen** (revolver + couteau, 8 joueurs) : des couloirs, des places, des couverts à hauteur de
  poitrine (4 studs : on tire par-dessus) et des couverts pleins (≥ 8 studs) qui coupent les longues lignes de vue.
  Aucune ligne de vue de plus de ~120 studs dégagée d'un bout à l'autre.
- **Verticalité** raisonnable : 1-2 niveaux (plateformes à 8 studs, toits accessibles par rampes ; saut ≈ 6,6 studs
  de haut, marche 21 studs/s, glissade ; une marche de plus de 1 stud se saute).
- **Symétrie** (rotation de 180° autour du centre, ou 90°) : partie équitable.
- **Le décor ne gêne ni le tir ni la vue** : tout ce qui a l'air solide EST solide (collision) et tout ce qui est
  traversable a l'air traversable ; pas de poteaux fins au milieu des couloirs, pas de feuillage qui cache un joueur
  sans arrêter les balles, pas d'objet décoratif à hauteur de tête qui coupe la vue au milieu d'un combat. Le décor
  riche va au bord (contre l'enceinte, en hauteur, hors de l'arène derrière les murs).
- **On ne reste coincé nulle part** : pas de trou plus étroit que 4 studs entre deux collisions, pas de coin d'où on
  ne peut pas ressortir en sautant, pas de toit plat inaccessible où l'on pourrait tomber sans pouvoir redescendre
  (ou alors on peut sauter en bas sans dégât : il n'y a pas de dégâts de chute), rampes ≤ 35°.
- **16 points d'apparition** sûrs : chacun libre dans une boîte de 4 × 5,5 × 4 studs (aucune collision), au sol
  (hauteur exacte du sol + 3,2), à ≥ 25 studs les uns des autres, à l'abri des grandes lignes de vue, répartis sur
  toute la map (symétriques).
- **4 à 6 barils explosifs** (positions au sol, libres sur 4 × 5 × 4) : le serveur pose le même baril rouge et blanc
  que sur GRIDLOCK / PORT CARGO. Pas dans un spawn, pas collés à un mur d'enceinte.
- Plan **original** : pas la copie d'une map d'un autre jeu.

## 3. Ce que fait la chaîne (comme GRIDLOCK)

- Un script Blender `map_<id>.py` construit la map dans la scène `Map_<Nom>` (en direct si tu as le verrou, sinon en
  headless) et exporte : `Map_<Nom>.fbx` (MeshParts visuels fusionnés par famille et par zone, + 4 marqueurs
  `Marqueur_Origine` / `_X` / `_Y` / `_Z` comme GRIDLOCK), et `<id>_donnees.json` : `collisions` (boîtes `box`,
  rampes `rampe`, et si tu en as besoin d'autres formes simples que tu ajoutes aussi à l'installeur), `spawns` (16),
  `barils`, `demi`, et `lumiere` = ta proposition de réglage de lumière au format de la table `lumiere` des `CARTES`
  (le pilote la règle en jeu).
- Des textures **faites maison** (numpy ou nœuds Blender cuits), 1024 × 1024 max, **8 familles au plus** (une
  texture + teinte par famille), répétées en coordonnées monde (comme le quadrillage de GRIDLOCK), + normal map
  seulement si utile. Pas d'image du web.
- `<id>_installer_gen.py` → `<id>_installer.lua` : copie et adapte `gridlock_installer_gen.py` (redresse le modèle avec
  les marqueurs, SurfaceAppearance par famille avec les IDs d'images que le pilote mettra après upload — laisse des
  `__ID_<famille>__` à remplacer —, collisions invisibles exactes, rangement dans `ServerStorage.Map<Nom>` avec les
  dossiers `Visuel` / `Collisions`). Couleur des collisions = couleur vue à l'écran (éclats d'impact).
- Budget : ≤ 60 MeshParts, aucune pièce > 15 000 triangles, ≤ 150 000 triangles en tout, ≤ 350 collisions.
- Pièges connus (GRIDLOCK, 12-09 / 12-10) : le soleil passe par les micro-jours entre meshes séparés (filets blancs)
  → enterrer les pieds, pas de faces coplanaires superposées (z-fighting), pas de petits décalages entre pièces
  empilées (le user les voit : tout doit être aligné et affleurant), arêtes nettes.

## 4. Ce que tu livres (dans `blender/maps/<id>/`, et nulle part ailleurs)

1. `map_<id>.py` (+ scripts de textures), relançables ;
2. `Map_<Nom>.fbx`, `<id>_donnees.json`, `textures/*.png`, `<id>_installer_gen.py`, `<id>_installer.lua` ;
3. `rendus/` (Eevee ou Cycles, lumière de plein jour proche du jeu) : `plan.png` (vue de dessus orthographique avec
   les spawns en points verts, les barils en points rouges et les collisions en contour), `aerien.png` (vue 3/4 de
   haut de toute la map), et 6 vues **à hauteur d'yeux** (caméra à 4,5 studs du sol, FOV vertical 70°) depuis des
   endroits clés : `oeil_1.png` … `oeil_6.png` ;
4. `verifs.txt` : sortie de tes contrôles automatiques : spawns libres (16/16), barils libres, distances entre spawns,
   chevauchements visuels (0), plus longue ligne de vue dégagée, passages < 4 studs (0), triangles par pièce ;
5. `COMPTE_RENDU.md` (20 lignes max) : le plan (zones, flux, lignes de vue), les choix, ce qui a été corrigé à
   l'auto-critique, la lumière proposée, les points à vérifier en jeu.

## 5. Règles de travail

- Ne modifie AUCUN fichier hors de `blender/maps/<id>/` (tu peux LIRE tout le dépôt). Pas de Studio, pas d'upload,
  pas de `git`. Python avec numpy : `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I`.
  Blender headless : `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <script> -- <args>`
  (chemins ABSOLUS).
- **Blender en direct** (le user aime voir le travail dans SON Blender ; il n'y en a qu'un et 5 agents travaillent en
  même temps) : verrou commun `C:\Users\User\Documents\SixShots\blender\.verrou_blender`, pris de façon atomique
  (Git Bash : `( set -o noclobber; echo map_<id> > /c/Users/User/Documents/SixShots/blender/.verrou_blender )` ; si
  la commande échoue, le verrou est pris : continue en headless et réessaie plus tard). Supprime-le en sortant, même
  en cas d'erreur, 15 minutes max d'affilée. En direct : ta scène `Map_<Nom>` seulement, jamais
  `read_factory_settings`, jamais de sauvegarde du .blend ouvert, ne touche pas aux scènes des autres. Si tu n'as
  jamais le verrou, ce n'est pas grave : tout peut se faire en headless.
- **Auto-critique** (au moins 2 itérations) sur `aerien.png` et les vues à hauteur d'yeux : est-ce lisible ? est-ce
  le même style que GRIDLOCK / TOYBOX / PORT CARGO ? le thème se voit-il tout de suite ? les couverts sont-ils bien
  répartis ? y a-t-il une ligne de vue trop longue, un coin mort, un endroit où l'on reste coincé, un décor qui gêne ?
  Corrige avant de livrer.
