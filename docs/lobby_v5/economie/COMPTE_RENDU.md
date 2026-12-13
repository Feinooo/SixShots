# Compte rendu — agent ÉCONOMIE (LOBBY v5) : couleurs à 10 Robux, luck, VIP

**Fait** : couleurs de skin génériques (10 R$, il faut la base), luck des caisses (x2 3 h / 1 j / 3 j + x1,5 pour toujours,
la plus forte seule, max x2, temps réel), game pass VIP (plaque champagne au-dessus du pseudo au lobby + « [VIP] » au
chat), 9 produits (ID à 0), ECONOMIE.md v5. `API.md` à jour (INVENTAIRE : `Lobby.ca` = liste d'ids et « Get {1} first »,
conformes à son code). Chaque patch : old_string trouvé 1 fois, `apply_patch.py --dry` OK, blocs Lua équilibrés, compatible
avec les patchs ADMIN (essai combiné). Aucune locale ajoutée au niveau du script ArenaServer.
**Fichiers à moi** : `src/StarterPlayerScripts/ClientLobby/TitreVIP.lua` (nouveau), `docs/lobby/ECONOMIE.md` (section v5 en
haut, tableaux des chances de chaque caisse sans luck / 1.5X / 2X), `docs/lobby_v5/economie/` (API, PRODUITS, JOURNAL, `gen/`).

**Patchs** (`docs/lobby_v5/economie/patchs/`) :
- `LobbyCommun.lua` (13) : `C.ECO.PIECES_PAR_ROBUX` ; 4 couleurs RGX (`source = "couleur"`, `base`, `produit`, `teinte`) ;
  aides couleurs + `C.familleKills` ; `C.LUCK`, `luckActive`, `texteLuck`, `formaterDuree` ; `C.chances(..., luck)` +
  `chancesParRarete` ; 9 produits + ID 0 ; `produitParId` ignore les game pass ; `texteRecompense` luck / vip.
- `Economie.lua` (20) : couleur équipable seulement avec la base + `E.verifierEquipement` ; migration (couleurs gardées,
  `d.luck`) ; publier `luck`, `vip`, `ca` ; cotes / tirage / ouverture avec la luck ; fonctions LUCK (`luckDe`, `ajouterLuck`,
  `donnerLuck`, `retirerLuck`) et VIP (`estVIP`, `majVIP`, `basculerVIPTest`, vérif arrivée + achat) ; reçus luck (pays
  restreint -> pièces) et couleur ; action `AcheterCouleur` ; Test `luck` / `vip` ; fin des lucks ; contrôle des caisses.
- `ArenaServer.server.lua` (2) : `familleSkin` -> `LOBBY.C.familleKills` ; bots jamais en couleur.
- `Etat.lua` (4) : `Et.equipable` (base), `Et.luck/luckActive/luckRestante/vip/estVIP/indispo/chances/etatCouleur/
  peutAcheterCouleur` ; `produitVisible` (corrige : 2X COINS cachait tous les game pass) ; `acheter` (couleur -> serveur).
- `ClientChatBots` (1) tag « [VIP] » · `ClientLobby.client` (1) charge TitreVIP · `AnimsSkins` (1) familleSkin générique.
**À envoyer par le pilote** : créer les 8 developer products + le game pass VIP de `PRODUITS.md`, ID dans `C.ID_PRODUITS`.

**Textes nouveaux** : `2X Luck - 3 Hours` · `2X Luck - 1 Day` · `2X Luck - 3 Days` · `1.5X Luck - Forever` · `2X LUCK` /
`1.5X LUCK` · `Get {1} first` ({1} = skin de base) · `the base skin` · `You already have the most luck time (30 days)` ·
les descriptions de `PRODUITS.md` si la boutique les affiche. `VIP` / `[VIP]` jamais traduits. Suggéré : `Your luck has ended`.
**Choix à la place du user** : luck max x2 (au-delà, une caisse manque de part commune) ; prix 25 / 49 / 99 / 299 R$ ;
durées qui s'ajoutent jusqu'à 30 jours ; luck sur LEGENDARY et plus, payée par la rareté la plus commune ; bloquée en pays
restreint ; VIP 199 R$, visuel seul (autres idées en v5.4, non activées) ; couleur d'avant la v5 gardée sans la base ;
reçu de couleur déjà à lui = 150 pièces.

**À vérifier en Play** (barre de commande Client, `L = game.ReplicatedStorage.ArenaRemotes.Lobby`) :
1. `L:InvokeServer("Test","retirer","RGX_Green")` puis `L:InvokeServer("AcheterCouleur","RGX_Crimson")` -> « Get RGX Cyber
   first » ; RGX Cyber donné (F2) -> fenêtre d'achat ; `("Test","recu","COULEUR_RGX_Crimson|t1")` -> à lui (t1 encore : rien).
2. Équiper sans la base (ADMIN « joueur normal » ou MODE_TESTEUR = false) : refus ; avec la base : OK.
3. `("Test","luck","2|60")` -> BOUNTY : RGX Cyber 0.71% -> 1.43%, retour seul après 60 s ; `"1.5|perm"` -> 1.07% ;
   `("Test","restreint")` -> luck cachée, chances de base. `("Test","recu","LUCK_3H|a1")` puis `a2` -> 6 h restantes.
4. `game.ServerStorage:SetAttribute("TestVIP", -1)` avant un test à 2 joueurs : Player2 voit la plaque de Player1,
   cachée en match, « [VIP] » au chat. Sortie serveur : aucun warn « luck x2 ».
