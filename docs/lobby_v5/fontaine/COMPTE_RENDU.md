# FONTAINE : compte rendu (agent FONTAINE, 2026-12-13)
**« La Source des six coups »** (pan 230, apothème 48, centrée en u = 0,88) : un MUR D'EAU (dalle graphite cannelée entre deux lames ivoire galbées, halo de LED chaude sur le mur, bec champagne d'où tombe une lame de 7,2 x 13,4), un BASSIN À DÉBORDEMENT (eau aux mollets, fil de laiton, nappe sur une face graphite, rigole éclairée), des bancs en lattes de chêne sur les côtés et, au fond, un MÉDAILLON EN BARILLET dont les 6 chambres lancent 6 jets en spirale ; toutes les ~14 s une SALVE (coupure, les jets repartent un par un, bouquet plus haut + éclat de lumière). Rendus : `blender/lobby/v5_fontaine/rendus/` (face, trois_quarts, detail_eau, nuit).

## Livrables
- `blender/lobby/v5_fontaine/` : `fontaine.py` (direct + `-b ... -- tout` / `-- rendre ...`), `LV5_Fontaine.fbx` (7 MeshParts `Fontaine_Ivoire/_Graphite/_Champagne/_Pierre/_Led_Chaud/_Led_Glace/_Bois`, 5 268 triangles, + les 4 cubes d'orientation v4), `fontaine_donnees.json` (INTERFACES §5 + `emprise_plan_v2` + `rendu_roblox` par famille), `LV5_Fontaine.blend`, `textures/` (7 PNG faits maison, `textures_eau.py`), `son/fontaine_eau.wav` (fait maison, `son_eau.py`).
- `src/StarterPlayerScripts/ClientLobby/LobbyFontaine.lua` (NEUF) : `M.demarrer(lobby, outils)` / `M.arreter()`, déjà appelé par Monde.lua. Il ne lit que les 10 `Marqueur_Fontaine_*` et crée chez le joueur toute l'eau qui bouge.
- Emprise PLAN v2 respectée : u -8,02..9,78 (permis -8,3..10), w 0..10,7 (11), z 0..17,33 (19) ; pas de niche, pas de trou au sol.

## Ce que le pilote doit envoyer / poser
1. Les 7 PNG de `textures/` en **Image** -> coller les `rbxassetid://` dans la table `IMAGES` en haut du module (ondes, caustiques, lame, jet, goutte, ecume, brume). Sans elles : pas d'ondes ni de filets, particules par défaut.
2. `son/fontaine_eau.wav` en **Audio** -> `SONS.eau` (ou attribut `SonId` du marqueur `Marqueur_Fontaine_Son`). Son synthétisé, **jamais écouté** : à valider à l'oreille (bruit d'eau doux, boucle de 16 s).
3. Le FBX (`Import_Fontaine`), les 14 collisions (boîtes du JSON) et les 10 marqueurs (Parts invisibles + leurs attributs, surtout `Regard`/`Taille` ; secours dans le code si absents). Familles : voir `rendu_roblox` (Graphite Reflectance 0,08 ; Bois = SurfaceAppearance `LV5_bois_couleur` de LOBBY 3D). Lumières : 4 (le module les fait onduler ; s'il n'en trouve pas sous les marqueurs, il crée les siennes).

## Choix faits (sans le user)
- On peut ENTRER dans le bassin (fond à 0,25, eau à 1,15 : éclaboussures sous les pieds, « plouf » quand on y saute). Lobby fermé (PLAN §4) : tous les dessus <= 1,42 sauf la stèle (colonne jusqu'à 16,4, hors d'atteinte, jamais au-dessus du visuel) ; pieds des lames : 7,0 ; on ne passe pas derrière l'eau.
- Pas de Glass sur l'eau (il cache ce qui est derrière) : SmoothPlastic transparent + Reflectance + 2 couches de Texture qui défilent. Jets = Beam face caméra (+ halo léger, coupé au doigt), arcs = vraies paraboles.
- Aucun texte affiché nouveau. 7 émetteurs max, 4 lumières, tout coupé en match (`EnArene`), rien ne bouge au-delà de 170 studs ; au doigt (`PreferredInput` Touch) : moitié moins de particules, pas de halo.

## À vérifier en Play (au lobby, près de la fontaine)
- Les filets de la lame d'eau et de la nappe **descendent** (s'ils montent : `SENS_CHUTE = -1` en haut du module) ; ondes de la surface et caustiques au fond qui glissent lentement.
- 6 jets en arc qui retombent sur le cercle de laiton, gerbes aux points de chute ; ~14 s : coupure, tirs un par un (chambre qui s'allume), bouquet + brume, retour au calme.
- Écume + brume au pied de la lame, gouttes qui brillent dedans ; lumières qui ondulent ; son entendu près (fort à < 7 studs, nul à 70).
- Partir en match puis revenir : tout s'arrête (dossier `LobbyFontaineClient` retiré de workspace, son coupé) et repart. Côté Client, dans la barre de commande :
  `local f = workspace:FindFirstChild("LobbyFontaineClient") print(f and #f:GetDescendants(), f and f:FindFirstChild("Jet1", true) ~= nil)` (attendu : plus de 40 et true au lobby ; nil en match).
- Pas de `[LOBBY] fontaine` dans la sortie.
