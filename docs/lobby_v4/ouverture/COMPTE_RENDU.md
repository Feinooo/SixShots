# OUVERTURE v4 — compte rendu (agent OUVERTURE, 2026-12-12)
Fichiers : `src/StarterPlayerScripts/ClientLobby/Ouverture.lua`, `Caisses.lua` ; sons `audio/lobby_v4/ouverture/` ; patchs `docs/lobby_v4/ouverture/patchs/`.

**Avant -> après**
- Contenu : liste des chances = skins seulement -> skins ET lots (icône pièces / médaille XP / caisse, nom `C.nomEntree`, « Battle Pass XP », « A free crate to open »), barre des raretés en haut, ligne TOTAL 100% en bas, ordre du serveur. Un skin de la liste se touche -> vitrine (`Vitrine.ouvrir(id, {arme, retour="caisses"})`, pastille VIEW) ; jamais un lot ; sans module Vitrine : rien ne change.
- Menu : TOP PRIZE (la plus rare, skin d'abord ; pas pour Noël), prix sur chaque vignette, ombre sous la caisse 3D, message « Win it in the Battle Pass and Daily Rewards! » pour la STARTER (plus vendue).
- Suspense : RARE/EPIC -> la serrure CÈDE 0,30 s avant le CLAC (la caisse se fige, la tension se tait, la lumière déborde) ; LEGENDARY+ -> déclic au début de la tenue. Volumes dosés par rareté (table `REG.DOSAGE`). Tenue RARE/EPIC 0,24/0,26 -> 0,40/0,44 s.
- Révélation : socle de lumière sous l'objet, bords de l'écran colorés (EPIC+), reflet sur le nom (EPIC+), étincelles dès RARE, gerbes étalées sur plusieurs images (téléphone). Bouton VIEW (doré). « + MATCHING KNIFE » supprimé (plus de couteaux assortis).
- Lot révélé : pièces qui tournent comme une pièce lancée puis filent au compteur (« Added to your coins! »), médaille XP (« Battle Pass XP! »), caisse gagnée en 3D (« Added to your crates! » + OPEN IT = l'ouvrir tout de suite). Pas de NEW/DUPLICATE/EQUIP. Palier gagné : bandeau APRÈS la fermeture de l'écran (`Ouverture.differer`, patch Passe).
- OPEN ALL : halos durs -> lueurs douces, caisses effacées au récap, objets sur leur lumière, cartes claires (bande de rareté, statut, #n / 100, EQUIP seulement si pas équipé, BEST!), TOTAL gagné en haut (pièces, XP, caisses, sans mots).

**Sons à envoyer** (WAV maison, mesures dans `audio/lobby_v4/ouverture/SONS.md`) -> mettre l'id dans `S.SONS` (clés ajoutées vides par le patch Style) : `LB_Caisse_Declic.wav` -> `Caisse_Declic` ; `LB_Lot_Pieces.wav` -> `Lot_Pieces` ; `LB_Lot_XP.wav` -> `Lot_XP` ; `LB_Lot_Caisse.wav` -> `Lot_Caisse` ; `LB_Recap_Carte.wav` -> `Recap_Carte`. Avant l'envoi : secours déjà en ligne (Doublon, Reclamer, Caisse_Choc, Texte_Pop ; déclic muet).

**Patchs** : `Style.lua.json` (MENUS : AJOUT des 5 clés de sons, rien d'autre) ; `Passe.lua.json` (MENUS : le bandeau « TIER n UNLOCKED » passe par `Ouverture.differer`). Si MENUS a réécrit le gestionnaire `Et.surEvt("palier")`, l'envelopper à la main : `Ou.differer(function() ...annonce... end)`.

**Textes nouveaux** : VIEW ; OPEN IT ; Added to your coins! ; Battle Pass XP! ; Added to your crates! ; TOP PRIZE ; TOTAL ; Battle Pass XP ; A free crate to open ; Tap a skin to see it up close. ; Click a skin to see it up close. ; Win it in the Battle Pass and Daily Rewards!

**Contrôle en Play** (barre de commande, côté client : `local L = game.ReplicatedStorage.ArenaRemotes.Lobby`) :
1. `L:InvokeServer("Test","pieces",60000)` ; CRATES : chaque caisse -> barre + TOTAL 100% + icônes des lots, TOP PRIZE, toucher Gaia -> vitrine ; ouvrir Outlaw, Bounty, Vault, Noël une fois.
2. Lots : `L:InvokeServer("Test","forcer","L_COINS_2500")` puis OPEN ; idem `"L_XP_1500"` (avec `L:InvokeServer("Test","palier",9)` avant : le bandeau TIER vient après CLOSE) ; `"L_CRATE_Bounty"` (caisse 3D qui tourne, OPEN IT).
3. Skin : `"forcer","Gaia"` -> VIEW, EQUIP ; encore `"Gaia"` -> DUPLICATE +2,500 COINS. Un RARE/EPIC : la caisse se fige au déclic.
4. OPEN ALL : `L:InvokeServer("Test","caisse","Starter")` x5 (que des lots) puis OPEN ALL (5) ; récap, total en haut.
5. Noël X2 : `L:InvokeServer("Test","jourA",9)` (cadeau du 10e jour) ; chances de la X2 (0,4 %).
6. HOLLYQUILL : `"forcer","Hollyquill"` puis Noël -> moment LIMITED, « CHRISTMAS 2026 #n / 100 » ; puis dans un OPEN ALL de NoelX2 (`"caisse","NoelX2"` x5).
7. Téléphone 800x400 (émulateur) : boutons visibles, TAP TO SKIP ; aucune erreur rouge sans les sons v4.

**Choix faits seul** : bandeau de palier après la fermeture (pas par-dessus le résultat) ; OPEN IT sans confirmation (caisse gratuite, déjà gagnée) ; caisse gagnée en image dans OPEN ALL (perf) ; RELEVE.md absent à la fin : mes 2 fichiers relus, aucune trace de skin supprimé.
