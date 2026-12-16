# OUVERTURE (LOBBY v5) : compte rendu

**Ce qui change :** l'ouverture d'une caisse est une vraie scène 3D. La caisse tombe sur un socle éclairé, tremble 3 fois (pareil pour toutes les raretés), la serrure cède et prend la VRAIE couleur de la rareté (rien avant, jamais mieux que ce qui sort), puis le couvercle saute : flash, onde, étincelles, confettis, salle teintée, ralenti dès EPIC, l'objet jaillit en tournant. Fanfare LEGENDARY / MYTHIC ; HOLLYQUILL : rouge/or/vert, neige, carillons, tampon « WINTER 2026 #n / 100 » sur la cloche, puis le jingle. OPEN ALL : de 2 à 5 caisses tombent, s'ouvrent de plus en plus vite, la meilleure en dernier (EPIC+ : son grand moment), puis un récapitulatif (cartes, TOTAL, BEST!). 1er toucher = x3 ; 2e = le résultat. Bandeau « LUCK x2 ACTIVE » + temps restant (ou PERMANENT) pendant l'ouverture ET dans les chances ; chances rechargées quand la luck change.

**Fichiers (tous dans `src/StarterPlayerScripts/ClientLobby/`) :**
- `Ouverture.lua` (réécrit, même API) et `Caisses.lua` (bandeau luck, ancien % barré, rechargement).
- NOUVEAUX à installer comme **ModuleScripts enfants du LocalScript ClientLobby** (à côté d'Ouverture) : `OuvertureOutils`, `OuvertureScene`, `OuvertureSons`. Ouverture les charge lui-même : la liste ORDRE ne change pas.
- Patch : `docs/lobby_v5/ouverture/patchs/ArenaMenu.client.lua.json` (ArenaMenu laisse la caméra à l'ouverture, attribut `OuvertureCaisse`, comme la vitrine).

**Sons à envoyer (11, faits maison) :** `docs/lobby_v5/ouverture/sons/` : OV5_Arrivee, OV5_Charge, OV5_Eclat_1, OV5_Eclat_2, OV5_Eclat_3, OV5_Envol, OV5_Scintille, OV5_Victoire, OV5_Jingle_Limited, OV5_Pop, OV5_Recap. Mettre les ID dans la table `Son.IDS` en haut d'`OuvertureSons.lua` (« rbxassetid://… »). Tant qu'un ID manque, un son déjà en ligne le remplace (voir `SONS.md`).

**Textes nouveaux (anglais exact) :** `LUCK x{#1} ACTIVE` (ex. « LUCK x2 ACTIVE », « LUCK x1.5 ACTIVE ») ; `PERMANENT` ; `Your luck has ended`. Le temps restant s'écrit `71:59:12` (chiffres seuls). Tout le reste existe déjà dans les dictionnaires.

**Mes choix :** pas d'ouverture pendant la file du match ni dans la vitrine (elle attend son tour, rien n'est perdu) ; une partie qui démarre ferme tout de suite et ce qui n'a pas été vu se rejoue au retour au lobby ; salle privée loin de la carte (5200, 2600, 5200), Lighting jamais touché ; pas de patch Style.lua (IDs dans OuvertureSons) ni Admin.lua (le bouton admin reste sous l'écran d'ouverture, invisible) ; noms de sons « Revele_Standard / Uncommon » gardés (clés internes, jamais affichées). Vérification : outil Luau refusé, donc relecture + vérificateur maison (blocs, parenthèses, noms non déclarés, locales) : 0 erreur.

**À vérifier en Play (Studio, au lobby).** Console du client, puis ouvrir avec le menu CRATES :
```lua
local L = game.ReplicatedStorage.ArenaRemotes.Lobby
L:InvokeServer("Test", "pieces", 60000)                  -- de quoi acheter
L:InvokeServer("Test", "forcer", "Gaia")                 -- prochaine caisse = LEGENDARY (RGX_Green = MYTHIC)
L:InvokeServer("Test", "caisse", "Noel") ; L:InvokeServer("Test", "forcer", "Hollyquill") -- LIMITED
for i = 1, 5 do L:InvokeServer("Test", "caisse", "Outlaw") end                            -- OPEN ALL (5)
L:InvokeServer("Test", "luck", "2|60")   -- luck x2 60 s ; "1.5|perm" ; "0" = retirer
```
1. Une caisse COMMON, puis Gaia, RGX, Hollyquill : la couleur n'arrive qu'au déclic, et c'est la bonne ; tampon #n à la cloche.
2. OPEN ALL (5) : toutes posées avant la 1re secousse, la meilleure à droite, récap lisible, EQUIP sur les cartes, OPEN ALL relance.
3. Passer : 1 tap = plus vite ; 2 taps = résultat (+ sons de l'accord) ; Échap aussi ; les boutons viennent toujours.
4. Boutons : EQUIP / EQUIPPED, VIEW (vitrine puis retour aux caisses), OPEN ANOTHER (gratuit, puis pièces avec confirmation), ODDS, CLOSE, OPEN IT (caisse gagnée).
5. Luck x2 60 s : bandeau dans les chances (ancien % barré sur LEGENDARY+) et pendant l'ouverture ; à 0:00 « Your luck has ended » et chances rechargées.
6. Téléphone (Device Simulator, 800 x 400) : textes et boutons ne se chevauchent pas, boutons faciles à toucher.
7. Lancer une ouverture puis démarrer une partie (ou se mettre en file) : tout se ferme net (caméra, commandes, écran du lobby), dossier `workspace.OuvertureCaisses` et effets sous la caméra supprimés ; le résultat se rejoue au retour.
8. Caméra : orientation de l'arme présentée (canon à droite) et cadrage du bundle Hollyquill (Sheriff + couteau). Réglages : `REG` (Ouverture.lua) et `GEO` (OuvertureScene.lua).
