# JOURNAL — chantier « stats_lobby » (fin de partie v2, 2026-12-19)

Demande du user : « lorsque je suis au lobby et que le match se termine fais une meilleure présentation des stats, une
meilleure interface, je te fais confiance ».

## Étapes
- [x] Lu CONTRAT.md (v2) + CONTRAT_COMMUN.md, partie_auto (COMPTE_RENDU, INTERFACE_FIN), cinematique (COMPTE_RENDU).
- [x] Ce que voit AUJOURD'HUI un joueur resté au lobby (voir § Constat).
- [x] Ce que voit un joueur revenu du match après la cinématique : rien (pas de récapitulatif au lobby).
- [x] R.Fin lu dans Studio (ServerScriptService.Script l. 6182-6189 ; Studio a en plus la ligne
      `niv = ..., xpActuel = ..., xpMax = ...` absente du dépôt).
- [x] Style.lua, BoutiqueDeco.lua, Hud.lua, Panneaux.lua, ClientLobby.client.lua, PartieAuto (client + serveur),
      ArenaMenu (vote), SonsBoutons, Admin (F2), portraits du HUD de match (ArenaJeu copieTeteBot / vueTeteBot).
- [x] Module `ResultatsMatch.lua` écrit (1414 lignes), relu : chaque fonction de Style utilisée vérifiée (signature,
      retour, parentage en fin de construction).
- [x] PATCH.md : C1 (ClientLobby ORDRE), J1 (ArenaJeu RE.Fin), S1 (ArenaServer publierScores) ; ancres uniques
      (`grep -c` = 1 dans la copie de travail du 2026-12-19) ; mêmes textes dans Studio (vérifiés plus tôt en Edit).
- [x] TEXTES.md (3 nouveaux textes), COMPTE_RENDU.md (constat, design, install, test Play).
- [x] Compilation dans Studio (Edit, `loadstring`, rien de parenté) : tout le module compile ; construction du panneau
      avec le vrai Style (copie de sa source où l'attente d'ArenaModeles, absent en Edit, devient un FindFirstChild) sur
      3 cas -> OK, 0 avertissement. NB : un 1er essai avec `require(Style)` est resté bloqué sur
      `WaitForChild("ArenaModeles")` (thread du plugin MCP en attente, sans effet sur la place).
- [ ] Test Play : au pilote (COMPTE_RENDU § 7).

## Constat (2026-12-19)
- R.Fin part à TOUS les joueurs (`for _, j in ipairs(Players:GetPlayers())`), `rang = nil` pour ceux qui n'ont pas joué.
  Données : gagnant, killsGagnant, top (5 premiers : n, k, m, u), rang, pieces, xp, duree (10), [Studio : niv, xpActuel,
  xpMax], suite, carte, departage, bonusJour, classe.
- Client : ArenaJeu (Studio « ClientJeu ») `RE.Fin.OnClientEvent` : CinematiqueFinActive -> attend 1,5 s l'attribut
  joueur « CinematiqueFin » ; un joueur du lobby ne l'a jamais (le serveur ne le pose qu'aux joueurs EnArene) -> il voit,
  1,5 s après la fin, l'ANCIEN écran de fin `UI.fin` (ArenaHUD, DisplayOrder 1, cadre 540 x 488 au centre) : « MATCH
  OVER », « WINNER: X - n KILLS - MAP », top 5 (#, pseudo, K / D, KD), « MATCH COMPLETE » (0 pièce), barre de niveau,
  « NEXT VOTE IN 10s » ; il disparaît au bout de 10 s. Il passe SOUS les menus du lobby (6) et sous le vote (10), qui
  arrive ~9-10 s après la fin (cinématique ~8,5 s + retour) : 1-2 s de chevauchement.
- Joueur du match : cinématique (cartes des 2 premiers + LEADERBOARD 8 lignes + gains) puis lobby : AUCUN récapitulatif.
- Données utiles déjà côté client : attribut ReplicatedStorage « Scores » (JSON, TOUS les combattants, même ordre que le
  classement final : n, k, m, u, s = série EN COURS) ; « Config ».dureeMatch ; attributs Etat / Fin / Carte.
  Manque : la MEILLEURE série de chacun (sk.meilleure existe au serveur, mise à jour avant publierScores) -> patch d'1
  ligne dans publierScores (b = ...). `scores` est recréé à chaque match (l.6095) : pas de reste du match précédent.
- Portraits : le HUD de match fait des bustes 3D (copie au repos du perso, ViewportFrame) pour les bots et les joueurs
  dont le perso est là, sinon la photo HeadShot (joueurs) ou l'initiale (bots). Un joueur du lobby n'a pas les bots du
  match (streaming, maps à 1200 studs) MAIS il a vu les MÊMES bots (mêmes pseudos, mêmes avatars) se promener dans
  workspace.LobbyBots avant le match -> cache de bustes pris au lobby ; + ReplicatedStorage.CinematiqueFin.Acteurs
  (copies propres des 2 premiers) ; + ArenaBots s'ils sont chargés.
- Rester au lobby pendant un match (test) : PartieAuto du 2026-12-19 (`VOTE_POUR_PARTIR = true`) n'envoie que les
  votants / PLAY NOW ; F2 > MATCH > LANCER MAINTENANT (pendant le vote) = départ 2 s après ; FINIR LE MATCH = fin
  normale (`finirMatch`). Le panneau admin (DisplayOrder 56) ne pose pas UIOuverte au lobby.

## Décisions
- Nouveau ModuleScript client `ClientLobby.ResultatsMatch` (ajouté à ORDRE) : écoute lui-même ArenaRemotes.Fin.
- Ancien écran `UI.fin` coupé pour les joueurs du lobby SEULEMENT si le module est là (attribut local
  « ResultatsLobby » posé par le module) : patch court dans ArenaJeu.
- Joueur du lobby : panneau « MATCH RESULTS » qui s'ouvre tout seul (16 s, pause sous la souris) ; joueur revenu du
  match : pas d'ouverture auto (il vient de voir la cinématique) mais la pilule « MATCH RESULTS » (à droite, avec sa
  place) rouvre le panneau jusqu'au match suivant.
- « Toi » en BLEU (convention du HUD de match : bleu = toi), or / argent / bronze = podium.
- ScreenGui à part, DisplayOrder 8 (au-dessus du lobby 6, sous le vote 10) ; aucun cadre Active, pas de voile.
- Sur PC : bande libre entre le vote (bas à 232) et la pastille / PLAY / menus (haut à 218 du bas) -> le panneau
  420 de haut y tient (écrans 16:9 : hauteur de référence 900-982). Petit écran : centré, rangé si le vote arrive dessus
  (seulement s'il s'est ouvert tout seul ; rouvert à la main, il reste).
- Pas d'animateur global de BoutiqueDeco (il est unique et sert à la boutique) : petit Heartbeat à moi, coupé à la
  fermeture ; images reprises (halo, rayons, étincelle, couronne du classement), sons du lobby déjà en ligne.
- Pas de barre de niveau (TIER) dans le panneau : les gains suffisent, la barre du passe est déjà au HUD.
- Pas de précision / headshots : le serveur ne les compte pas (pas « le plus petit ajout »).
- Vérification par un compilateur Luau téléchargé : refusée par le mode auto (exécutable externe) -> abandonnée,
  fichiers supprimés ; serveur HTTP local pour `loadstring` : Studio refuse les IP locales -> abandonné.
