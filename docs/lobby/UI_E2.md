# UI du lobby — lot E2 (caisses, ouverture, classements, classé)

Agent E2, 2026-12-11. Contrat : `docs/lobby/CONTRAT_UI.md` (+ ajout du pilote : stats du classé séparées).
Fichiers : `src/StarterPlayerScripts/ClientLobby/` `Caisses.lua`, `Ouverture.lua`, `Classements.lua`, `Classe.lua`.
Tous marchent avec un état vide (`Et.etat = {}`), sans modèles 3D, sans images, et avec un son qui plante (chaque
son passe par un `pcall`).

## CRATES — `Caisses.lua` (panneau « caisses », args `{ caisse = id, cotes = bool }`)
- À gauche, les caisses : CHRISTMAS CRATE en premier et plus haute pendant l'événement (bande rouge / or / vert :
  « HOLLYQUILL LEFT: 37 / 100 » ou « HOLLYQUILL: SOLD OUT », « ENDS IN 25d 4h » qui défile). Après l'événement elle
  ne reste que si on en a encore. Badge « x2 » = caisses gagnées à ouvrir.
- À droite, la caisse choisie : aperçu 3D qui tourne (`LobbyCaisses.<id>`), sinon `S.img("caisse_<id>")`, sinon une
  caisse dessinée à sa couleur ; nom, accroche, « YOU HAVE 2 » ; boutons OPEN FREE / OPEN - 800 COINS / OPEN - R$ 65
  / GET COINS ; message dessous (« Need 300 more coins », pays restreint, chargement...).
- Juste dessous, DANS LA MÊME VUE : « WHAT'S INSIDE - ODDS » : barre des raretés + chaque objet (aperçu, nom, rareté,
  %), « OWNED - duplicate gives X coins » en vert. Action `Cotes` rechargée à chaque ouverture du panneau et après
  chaque ouverture de caisse.
- Règles : boutons d'achat (pièces ET Robux) grisés tant que les chances ne sont pas affichées ; `Et.restreint()` :
  aucun bouton d'achat, message « Crates can't be bought in your country. Earn them in the Battle Pass and Daily
  Rewards! », OPEN FREE reste ; `P.confirmer` avant de dépenser des pièces.
- `args.cotes = true` : le cadre des chances clignote (bouton ODDS de l'écran d'ouverture).
- API : `M.apresOuverture(id)` (appelée par Ouverture à la fermeture).

## OUVERTURE — `Ouverture.lua` (plein écran, ZIndex 70 : au-dessus des panneaux, sous `P.confirmer` et le toast)
- `M.jouer(res, opts)` (`opts.cotesVues = true` quand l'achat vient du panneau CRATES) ; écoute l'événement
  `ouverture` (achat Robux). En match ou si une ouverture est déjà à l'écran, elle attend son tour.
- Déroulé (s) : la caisse arrive (0) ; 3 secousses calées sur `Caisse_Secousse` (0,45 / 0,90 / 1,30) ; à 1,7 les néons
  montent l'échelle des raretés une par une (`Roulette_Tic`, de plus en plus lent) et s'arrêtent sur la vraie ;
  le couvercle saute (`Caisse_Ouverture`, la serrure s'envole, colonne de lumière) ; l'objet jaillit en tournant,
  éclair + halo + rayons + particules + tremblement qui grandissent avec la rareté ; rareté, nom, « NEW! » ou
  « DUPLICATE +220 COINS » (`Doublon`, pièces qui filent vers le compteur). Révélation vers 2,2 s (STANDARD) à 4,3 s
  (LIMITED) ; boutons 1 à 2,3 s après.
- Sons `Revele_*` calés sur `audio/lobby/SONS.md` : STANDARD à EPIC lancés à l'apparition ; LEGENDARY 0,23 s avant ;
  MYTHIC 0,61 s avant (l'objet sort sur l'explosion de cloches) ; LIMITED 0,80 s avant (sur l'accord).
- HOLLYQUILL (LIMITED) : fond rouge / or / vert qui tourne, néons qui défilent dans le dégradé, la caisse vibre
  pendant la montée, 14 rayons, neige, une gerbe d'étincelles sur chaque carillon (1,09 à 2,06 s du son), titre
  « LIMITED EDITION », nom en dégradé, et sur la GROSSE CLOCHE (2,45 s) « CHRISTMAS 2026  #37 / 100 » tombe en
  grand + « Only 100 in the whole game! » + éclair doré + tremblement.
- Toucher l'écran (ou Échap) après 1 s = SKIP (le son saute sa montée). Boutons EQUIP (bundle : Sheriff + couteau),
  OPEN ANOTHER (gratuit si on en a ; en pièces avec confirmation, ou passage par le panneau CRATES si les chances
  n'ont pas été vues), ODDS, CLOSE. Sécurité : boutons forcés à 14 s.
- Modèle 3D : pièces `Corps` / `Couvercle` / `Serrure` / `Neon_*` / `Marqueur_*`. Suivent le couvercle : enfants
  de `Couvercle`, `Neon_Gemme`, `Neon_Bandes_C`, ou attribut `Suit = "Couvercle"`. Charnière A -> B ; le sens est
  vérifié tout seul (le bord avant doit monter). Ouverture à 106°.
- Bandeau doré pour tout le serveur (événement `annonce`) : « maya2093 unboxed HOLLYQUILL #37 / 100! » (pas pour
  celui qui l'a ouvert). Position : `Y_ANNONCE_LOBBY` / `Y_ANNONCE_MATCH` en haut du fichier.

## LEADERBOARDS — `Classements.lua` (panneau « classements », args `{ onglet, mode }`)
- Onglets RANKED, KILLS, BEST STREAK, WINS, WIN STREAK. Sur les 4 derniers, gros sélecteur NORMAL | RANKED
  (46-52 px) : kills <-> classeKills, serie <-> classeSerie, victoiresTotal <-> classeVictoires,
  victoires <-> classeSuite. RANKED = type `classe` (RP + rang).
- Top 100 : place (1-2-3 or / argent / bronze), tête (`rbxthumb://type=AvatarHeadShot`, aucune attente), nom,
  valeur (RANKED : emblème + « GOLD II » + RP). Ma ligne en évidence dans la liste.
- En bas, toujours visible : « #57 » si je suis dans la liste (`e.u == UserId`), sinon « 100+ » avec ma valeur
  (« - » si je n'ai rien). Valeurs : `cl.rp / k / sm / v / sum` ; attributs `KillsTotal / MeilleureSerie /
  Victoires / MeilleureSuite`.
- Cache 45 s par type ; états : Loading..., « Leaderboards are taking a break » (dispo = false),
  « No one yet. Be the first! », erreur + TRY AGAIN.

## RANKED — `Classe.lua` (panneau « classe » + affichages hors panneau)
- Panneau : emblème (`rang_<ID>`, sinon écusson dessiné), « GOLD II », RP, barre vers la division suivante, duels
  de placement, WINS / LOSSES / DRAWS / BEST RP ; HOW IT WORKS (3 lignes) ; FIND A DUEL / LEAVE QUEUE (verrouillé
  avant le palier 5 : « Reach tier 5 to unlock Ranked (you are tier 3) ») ; liste des 7 rangs (le mien marqué
  YOU) ; bouton LEADERBOARD -> onglet RANKED.
- Bandeau de file (ZIndex 72, visible aussi en match) : lobby = centré sous le Hud (Y 134, 600 px) ; un panneau
  ouvert = compact tout en haut (Y 4) ; match = compact en haut à gauche (16, 110). « SEARCHING FOR AN OPPONENT
  1:23 », « 3 players in queue - You can keep playing, we'll pull you in », X (44 px) pour quitter.
- `classeTrouve` : « OPPONENT FOUND! » qui tombe sur l'IMPACT de `Classe_Trouve` (0,33 s) + « Joining the duel
  in 4... ». Disparaît si la téléportation rate (le serveur nous sort de la file).
- `classeFin` : VICTORY / DEFEAT / DRAW (`Classe_Victoire` / `Classe_Defaite`), RP qui défilent, pastille +23 / -18,
  rang avant -> après avec `Classe_Monte` / `Classe_Descend` et « RANK UP! » / « RANK DOWN » (sinon « Next: GOLD I
  at 1,400 RP »), `bloque` -> « No RP: too many duels against the same player », `abandon` -> « Your opponent
  left: you win ». CONTINUE, ou seul au bout de 14 s.
- Serveur de duel : bandeau « RANKED DUEL - first to 7 kills » (emblème du rang), mêmes positions.

## À vérifier à l'écran en premier
1. Ouverture d'une caisse avec le vrai modèle 3D : cadrage (taille à l'écran), sens du couvercle, néons qui
   changent de couleur, serrure qui s'envole. Puis la même sans modèle (caisse dessinée).
2. HOLLYQUILL (action Test « caisse » / « limiteTest ») : synchro avec `Revele_Limited`, la marque #NN / 100 sur
   la grosse cloche, lisibilité sur le fond dégradé.
3. Panneau CRATES sur un petit écran / téléphone : les 4 boutons tiennent sur une ligne, la liste des chances
   reste lisible ; puis en pays restreint (Test « restreint »).
4. Bandeau de file : en lobby, avec un panneau ouvert, en match (pas sur le classement du haut ni le texte admin).
5. Écran de fin de duel (Test « classeResultat ») : victoire avec montée de rang, défaite, nul, `bloque`.
