# PODIUM (LOBBY v5) : compte rendu (2026-12-13)
**Dessin** : dalle-portail ivoire percée d'une ARCHE (filet de lumière chaude + liseré champagne), ALCÔVE creusée dans le mur
(niche 3,2) tapissée de lattes de chêne, grand HALO champagne lumineux derrière le n°1, enseigne graphite « CHAMPIONS »,
3 marches ivoire « flottantes » (socle graphite + LED, coiffe et chiffres champagne), estrade en pierre. 7 MeshParts,
7 480 triangles, 4 lumières, 2 émetteurs (côté code), 28 collisions. Rendus : `blender/lobby/v5_podium/rendus/`
(face, trois_quarts, avec_joueurs, detail, joueur_proche). Emprise PLAN v2 respectée (pan 130, u -10..8,3, w -4..11, z 0..19).
**Vit** : les 3 meilleurs du DERNIER MATCH de ce serveur (vrais avatars, pose de victoire, respiration ; étiquette rang +
pseudo + kills, « YOU » pour toi ; étincelles d'or quand ils changent). Avant tout match : top 3 du classement KILLS ;
sinon statues or / argent / bronze. Choix : avatars construits côté SERVEUR (une fois par fin de match, API *Async*,
pcall, 2 essais) = le plus fiable ; le client n'en fait que des copies locales (ancrées, sans collision ni script).
## Fichiers
- `blender/lobby/v5_podium/` : `podium.py`, `LV5_Podium.fbx`, `podium_donnees.json`, `LV5_Podium.blend`, `rendus/`.
- `src/StarterPlayerScripts/ClientLobby/LobbyPodium.lua` (NEUF, démarré par Monde.lua, INTERFACES §5).
- `docs/lobby_v5/podium/serveur/LobbyPodiumServeur.lua` : à COPIER en `src/ServerScriptService/LobbyPodiumServeur.lua`.
## Patch `patchs/ArenaServer.server.lua.json` (4 blocs, aucun `local` au niveau du script, compile)
1. après `LOBBY.CL.configurer(CONFIG)` : `LOBBY.P` = le module serveur (absent ou en erreur = `{}`, rien ne change) ;
2. boucle des classements : `LOBBY.P.classement(cacheClassements)` (top 3 KILLS avant tout match) ;
3. `enregistrer` : `idBot = infos.bot` dans `scores[cle]` (l'avatar de départ du bot) ;
4. `finirMatch`, après le tri : `task.spawn(LOBBY.P.finMatch, liste, scores, carte)`.
## Ce que le pilote envoie / fait
- Le modèle `blender/lobby/v5_podium/LV5_Podium.fbx` + `podium_donnees.json` (familles, collisions, marqueurs, lumières ;
  la SurfaceLight Voute sort par la face **Bottom**) ; clé `niche` pour le LOBBY 3D : u0 -8,176, u1 6,424, z 0..17,9, prof 3,2.
- Les 2 ModuleScripts ci-dessus dans Studio ; le patch ArenaServer.
- Supprimer `Anim_Coupe_Podium` / `Marqueur_Pivot_Coupe_Podium` (plus de pièce qui tourne ; `LobbyPodium.PIECES_ANIMEES` la liste au cas où).
- **Textes anglais NOUVEAUX** (15 langues) : `CHAMPIONS`, `LAST MATCH`, `TOP KILLS`, `PLAY A MATCH TO BE HERE`
  (déjà connus : `KILLS`, `YOU` ; pseudos, nombres et nom de map : `SansTraduction`).
## À vérifier en Play
- Attribut `ReplicatedStorage.Podium` (JSON) : `vide` au départ, `kills` après les classements (Studio : attribut
  ServerStorage `TestClassements` = statues « TestPlayer1..3 »), `match` après une partie avec des kills (bots compris).
- Forcer une fin de match (barre de commande, côté serveur) :
  `local P = require(game.ServerScriptService.LobbyPodiumServeur) local j = game.Players:GetPlayers()[1]
  P.finMatch({{cle="J"..j.UserId, nom=j.DisplayName, kills=12, userId=j.UserId}, {cle="A", nom="Kestrel", kills=9, userId=1},
  {cle="B", nom="Bramble", kills=4, userId=0}}, {}, "GRIDLOCK")` -> ton avatar sur le 1 (YOU), un avatar sur le 2, une statue bronze sur le 3.
- Pieds posés sur les marches (ni flottants ni enfoncés), bras levés (si les bras pendent : articulations non
  cinématiques), regard vers la place, étiquettes lisibles, enseigne « LAST MATCH • GRIDLOCK », étincelles, halo qui respire.
- Monter sur une marche : le champion devient transparent ; du dessus du 1 (2,9) rien d'atteignable (arche, voûte, piliers).
- Entrer en match : copies, étiquettes, lumières coupées ; revenir : mise à jour appliquée. Lumières Roblox à doser (spot 3,2).
