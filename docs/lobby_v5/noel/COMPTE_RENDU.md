# Compte rendu de l'agent NOËL (LOBBY v5) — 2026-12-13

**Fait.** Un Noël moderne, dans les emprises du PLAN v2 : grand sapin « origami » (11 étages plissés, pointes givrées,
coeur vert, socle rond graphite qui flotte sur un filet de lumière, étoile Neon or à 14 branches qui tourne), ~300 petites
lumières blanc chaud (sapin + festons + rideaux + couronnes), 28 boules velours rouge / or / verre, 9 cadeaux sous le sapin
+ 4 autour du socle de la CHRISTMAS CRATE (sur les côtés, avant dégagé) avec de la neige, festons lumineux sous la gorge
de part et d'autre des enseignes, rideau lumineux + couronne à gauche du portail PLAY et dans le coin derrière le sapin,
7 couronnes modernes (cerceau champagne, branchage asymétrique, noeud velours). 13 MeshParts, 19 486 triangles, 3 lumières,
4 émetteurs. `LobbyNoel.lua` : lumières qui respirent et pétillent, cascade 1-2-3 toutes les ~30 s, étoile qui pulse avec
des éclats, éclats fugaces sur le sapin, carillon doux près du sapin (45 à 90 s, à moins de 60 studs).

**Fichiers.** `blender/lobby/v5_noel/` : `noel.py` (source : direct `construire("LV5_Noel", …, "LV5_Noel_")`, headless
`-- export`), `noel_rendus.py`, `LV5_Noel.fbx`, `noel_donnees.json`, `textures/Noel_Sapin_couleur.png`, `textures/Noel_Eclat.png`,
`sons/noel_sons.py` + `sons/Noel_Clochettes.wav`, `LV5_Noel.blend`, `rendus/` (sapin, ambiance_1..3, nuit).
`src/StarterPlayerScripts/ClientLobby/LobbyNoel.lua` (nouveau). `docs/lobby_v5/noel/EMPRISE.md`, `JOURNAL.md`.

**Patchs : aucun.** Retrait du secteur Noel après `C.NOEL.FIN` et neige qui tombe dehors = agent MONDE (patch LobbyMonde,
Lumiere.lua) : pas doublés. Monde.lua démarre déjà `LobbyNoel`. **Textes nouveaux affichés : aucun.**

**À envoyer (pilote).** 1) `LV5_Noel.fbx` -> `ServerStorage.Import_Noel`, installeur commun (LOBBY 3D) avec
`noel_donnees.json`. 2) `textures/Noel_Sapin_couleur.png` (Image) -> ColorMap du SurfaceAppearance de `Noel_Sapin`.
3) `textures/Noel_Eclat.png` (Image) -> `IMAGES.eclat` de LobbyNoel.lua (sinon éclat Roblox par défaut).
4) `sons/Noel_Clochettes.wav` (Audio, fait maison) -> `SONS.clochettes` (ou attribut `SonId` de `Marqueur_Noel_Sapin`).

**Pour l'installeur.** Familles nouvelles : `neige` (242, 246, 252, Snow, la même que le DÔME), `led_or` (255, 196, 110,
Neon). Mes collisions portent `nom`, `famille`, `zone` / `secteur` = « Noel » et `attributs` : à poser sur les Parts, sinon
le retrait d'après les fêtes laisse un mur invisible à la place du sapin. Étoile : `Anim_Etoile_Sapin` +
`Marqueur_Pivot_Etoile_Sapin` (Axe 0,1,0, 360° en 26 s), tournée par Monde.lua (pas par mon module).

**Choix faits pour le user.** Sapin facetté (ni cône lisse ni dessin) ; coeur Neon ambre essayé puis rejeté (cône orange) ;
`noel_rouge` en SmoothPlastic (PLAN §7) ; rien au-dessus de la FONTAINE et du PODIUM (ils montent à 19), ni sur les
5 tableaux, ni sur les pilastres ; couronnes par paires autour de RANKED, du passe et de la vitrine ; tout s'arrête en
match et après Noël (pièces cachées chez le joueur).

**À vérifier en Play (lobby).** [ ] sapin dans son coin, rien ne traverse murs / pilastres ; festons ni devant les
enseignes ni devant les écrans (recaler `TROUS_*` de noel.py avec les rectangles de `lobby_donnees.json`) ; [ ] on ne
monte ni sur le sapin ni sur les cadeaux, pas de mur invisible ; [ ] lumières qui pétillent sans clignoter, cascade,
étoile qui tourne une seule fois ; [ ] éclats bien sur le cône (axe Cylinder = Y de la Part), rien en match ;
[ ] carillon près du sapin, muet loin et en match, au volume des effets. Test (console client, Play, lobby) :
`local l=workspace:FindFirstChild("Lobby") for _,n in {"Anim_Noel_Lumieres_1","Anim_Noel_Lumieres_2","Anim_Noel_Lumieres_3","Anim_Etoile_Sapin","Marqueur_Noel_Sapin","Marqueur_Noel_Etoile"} do print(n, l and l:FindFirstChild(n,true)~=nil) end local f=workspace:FindFirstChild("LobbyNoelClient") print("LobbyNoel :", f and #f:GetChildren() or "absent")`
