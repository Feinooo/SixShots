# Contrat : le LOBBY de SixShot Revolvers (monde 3D, Blender) — 2026-12-11

Aujourd'hui le menu du jeu est une petite scène 3D avec des boutons. On le remplace par un **vrai lobby où l'on
marche** (avatar Roblox normal, caméra 3e personne, PC et mobile), partagé par les joueurs du serveur, avec un
**endroit pour chaque fonction**. Le pilote de la mission (Opus) installe le modèle dans Studio, pose les invites,
les enseignes et les tableaux par code, et teste. **Toi, tu construis le monde 3D dans Blender et tu livres le FBX +
les données**, exactement avec la chaîne des maps (GRIDLOCK / VERTEX).

## 1. Lis d'abord (OBLIGATOIRE)
- `docs/maps_finales/CONTRAT_MAPS.md` (méthode, chaîne, pièges, budget, verrou Blender, auto-critique) : TOUT s'applique
  ici, sauf les règles de combat (pas de spawns de FPS, pas de barils, pas de lignes de vue).
- `blender/map_gridlock.py`, `blender/map_gridlock_textures.py`, `blender/gridlock_installer_gen.py`,
  `blender/maps/vertex/` (map_vertex.py, vertex_installer_gen.py, COMPTE_RENDU.md) : la référence de méthode et de DA.
- La DA = **celle des maps** : GRIDLOCK / VERTEX (sol blanc-bleu quadrillé à croix, enceinte lavande, bleu 62,130,255
  et orange 255,121,38 en couleurs franches, arêtes vives, lumière très claire et plate, saturé) ; SANDBAR et SNOWGLOBE
  (`blender/maps/...`) pour voir comment on décline la DA. Le lobby doit avoir l'air de faire partie du MÊME jeu.
  Tu peux réutiliser telles quelles les textures et IDs de GRIDLOCK/VERTEX (sol 137837774134668, bleu 109731399312651,
  orange 105414216855619, mur 111471146470267, caisse 92499916364706 + normale 123589441375235) : aucun envoi à faire
  pour elles. Une ou deux familles de plus au besoin (texture maison, `__ID_<famille>__` dans l'installeur).

## 2. Ce que le lobby doit être
- **Lisible pour un enfant** : en apparaissant, on comprend tout de suite où aller. Une place centrale (apparition),
  des chemins larges et clairs (bandes de couleur au sol, flèches/chevrons au sol vers chaque zone), une zone = une
  couleur d'accent + une grande enseigne. Tout à moins de ~60 studs de l'apparition (marche 16-21 studs/s).
- **Taille** : sol jouable d'environ 150 à 190 studs de côté, enceinte pleine (on ne tombe pas), pas de trou, pas de
  coin où l'on reste coincé, rampes <= 35°, marches <= 1 stud (ou on saute). Un ou deux petits reliefs (estrade,
  marches) pour le plaisir, sans compliquer la circulation.
- **Thème et plan : carte blanche** (original, pas la copie d'un autre jeu). Une idée qui marche : la « place
  d'entraînement » d'une arène, avec la grande arche de l'arène au nord. Fais beau et propre : c'est la vitrine du jeu.
- **Zones obligatoires** (nom de la zone = suffixe des marqueurs, entre parenthèses le texte que le pilote écrira) :
  | Zone | Texte | Ce qu'il y a |
  |---|---|---|
  | `Jouer` | PLAY | grand portail/arche (orange) face à l'apparition : on y entre pour jouer en mode normal |
  | `Classe` | RANKED | 2e portail à côté, plus prestigieux (violet profond + or) : mode classé |
  | `Caisses` | CRATES | un coin avec **plein de caisses** : 5 socles de présentation (un par caisse, voir §3) + des piles de caisses de décor |
  | `Inventaire` | INVENTORY | armurerie : râtelier d'armes, casiers ; un présentoir (socle) où le pilote posera l'arme équipée du joueur |
  | `Passe` | BATTLE PASS | grand panneau (écran) où le pilote affichera les paliers |
  | `Boutique` | SHOP | comptoir de magasin |
  | `Recompenses` | DAILY REWARDS | kiosque à cadeaux près de l'apparition |
  | `Classements` | LEADERBOARDS | un mur de **5 grands tableaux** (le pilote y écrit les top 10) |
  | `Reglages` | SETTINGS | petite borne |
  | `Titre` | SIXSHOT REVOLVERS | grand panneau du titre, bien visible de l'apparition |
- Ce qui est hors du sol jouable (au-delà de l'enceinte) : un peu de décor lointain si tu veux (silhouettes d'arène,
  gradins), très léger.

## 3. Marqueurs à livrer (petites pièces invisibles, noms EXACTS, en plus des 4 marqueurs d'orientation des maps)
Toutes les positions sont données dans `lobby_donnees.json` (repère du jeu : origine = centre du sol, Y = haut, en
studs, mêmes conventions que `gridlock_donnees.json`) **et** présentes dans le FBX comme petites pièces.
- `Marqueur_Spawn_1..12` : apparition, sur la place, regard vers les portails (donne aussi `regard` dans le JSON).
- `Marqueur_Zone_<Zone>` (une par zone du tableau, sauf `Titre`) : centre de l'endroit où le joueur se tient pour
  interagir (au sol, Y = dessus du sol). Le pilote y met l'invite (ProximityPrompt) et un anneau lumineux au sol.
  Pour `Jouer` et `Classe` : le centre du seuil du portail.
- `Enseigne_<Zone>` (une par zone + `Titre`) : **panneau plat** (pièce visible, famille au choix) où le pilote écrit
  le texte en SurfaceGui. Dans le JSON : centre, taille (largeur, hauteur) et **normale de la face avant** (vecteur
  unitaire vers le joueur). Hauteur conseillée 9-16 studs, grande taille (texte lisible de loin).
- `Tableau_Classe`, `Tableau_Kills`, `Tableau_Serie`, `Tableau_Victoires`, `Tableau_SuiteVictoires` : 5 panneaux plats
  ~12 x 16 studs (portrait), même convention (centre, taille, normale). Le pilote y écrit un top 10.
- `Tableau_Passe` : grand panneau ~24 x 12 (paysage), même convention.
- `Socle_Caisse_Starter`, `_Outlaw`, `_Bounty`, `_Vault`, `_Noel` : dessus de 5 socles de présentation (le pilote pose
  la caisse 3D dessus, ~4,5 x 3,5 x 3,5 studs, qui tourne lentement) ; dans le JSON : position du dessus + regard.
  Le socle `_Noel` est spécial (sapin, neige, guirlande, il doit se voir : c'est l'événement de Noël).
- `Deco_Caisse_1..N` (N = 12 à 30) : positions/rotations/échelle de caisses de décor empilées (le pilote y pose des
  copies des caisses ; donne dans le JSON position, rotation Y, et le type conseillé parmi Starter/Outlaw/Bounty/Vault).
- `Presentoir_Arme` : point où le pilote pose l'arme équipée du joueur (à hauteur d'yeux, regard).
- `Camera_Ouverture` + `Cible_Ouverture` : pas obligatoire (l'ouverture des caisses se fait dans une scène à part).

## 4. Chaîne et livrables (dans `blender/lobby/monde/`, et NULLE PART ailleurs)
1. `lobby.py` (+ `lobby_textures.py` si tu fais des textures) : construit la scène `Lobby` (collection `Lobby`) et
   exporte `Map_Lobby.fbx` + `lobby_donnees.json` (`collisions`, `spawns`, `zones`, `enseignes`, `tableaux`,
   `socles`, `deco_caisses`, `presentoir`, `demi`, `lumiere` = ta proposition au format `lumiere` des CARTES).
2. `lobby_installer_gen.py` -> `lobby_installer.lua` (copie et adapte celui de VERTEX/GRIDLOCK : redresse le modèle,
   SurfaceAppearance par famille, collisions invisibles exactes, range tout dans `ServerStorage.MapLobby` avec les
   dossiers `Visuel` / `Collisions` / `Marqueurs`). **Garde les marqueurs** (dossier `Marqueurs`, pièces invisibles,
   ancrées, sans collision), contrairement aux maps.
3. `rendus/` : `plan.png` (vue de dessus ortho avec les zones nommées), `aerien.png` (3/4 de haut), et 5 vues à
   hauteur d'yeux d'un perso (caméra à 5 studs du sol, FOV 70) : `oeil_apparition.png` (ce qu'on voit en
   apparaissant : il faut comprendre où aller), puis 4 autres de ton choix. Mets des panneaux de texte provisoires
   dans les rendus SEULEMENT (pas dans le FBX) pour juger la lisibilité.
4. `verifs.txt` (chevauchements 0, passages < 4 studs 0, triangles par pièce, nb de MeshParts, collisions) et
   `COMPTE_RENDU.md` (20 lignes max).
- Budget : <= 70 MeshParts, aucune pièce > 15 000 triangles, <= 120 000 triangles en tout, <= 300 collisions
  (c'est aussi joué sur mobile : sobre).

## 5. Règles
- Tout le §5 de `CONTRAT_MAPS.md` (verrou `blender/.verrou_blender` pour le Blender du user, scène à toi seulement,
  jamais `read_factory_settings`, jamais de sauvegarde du .blend ouvert, pas de Studio, pas d'upload, pas de git).
  **Leçon** : avant de vider une scène, détache (unlink) toute collection qui n'est pas à toi ; ne supprime que dans
  TA collection. Une autre session (« Wyrmfire ») peut utiliser le Blender en même temps : respecte le verrou.
- Le user aime **voir le travail se monter dans SON Blender** : quand tu as le verrou, construis en direct.
- Auto-critique (au moins 2 tours) sur `oeil_apparition.png` et `aerien.png` : un enfant comprend-il où aller ?
  est-ce la même DA que GRIDLOCK/VERTEX ? les zones se distinguent-elles ? rien de chargé ni de sombre ?
- Pas de texte ni de logo dans les textures (le pilote écrit tout en SurfaceGui), pas de marque, rien d'un autre jeu.
