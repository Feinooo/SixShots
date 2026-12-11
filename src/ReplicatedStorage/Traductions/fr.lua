--[[ SIXSHOT REVOLVERS — FRANÇAIS (ModuleScript : ReplicatedStorage.Traductions.fr) ; généré le 2026-12-11 depuis docs/traduction/textes_source.lua ]]
return {
	textes = {
		---------------------------------------------------------------------------
		-- MENU PRINCIPAL (ArenaMenu : colonne de gauche, statut, profil en haut à droite)
		---------------------------------------------------------------------------
		["D E A T H M A T C H"] = "M A T C H  À  M O R T",
		["PLAY"] = "JOUER",
		["CANCEL QUEUE"] = "ANNULER",
		["You're in! Vote for the map below."] = "C'est bon ! Vote pour la map ci-dessous.",
		["Map vote in progress. Press PLAY to join."] = "Vote en cours. Appuie sur JOUER pour rejoindre.",
		["Match live on {1}"] = "Match en cours sur {1}",
		["Match live on {1}  -  {2}"] = "Match en cours sur {1}  -  {2}",
		["Press PLAY to jump in."] = "Appuie sur JOUER pour rejoindre.",
		["Match ending..."] = "Fin du match...",
		["Searching for players..."] = "Recherche de joueurs...",
		["Press PLAY to join the next match."] = "Appuie sur JOUER pour le prochain match.",
		["LOADOUT"] = "ÉQUIPEMENT",
		["LEADERBOARDS"] = "CLASSEMENTS",
		["SETTINGS"] = "PARAMÈTRES",
		["LEVEL {1}"] = "NIVEAU {1}",
		["{1} / {2} XP"] = "{1} / {2} XP",
		["COINS"] = "PIÈCES",
		["KILLS"] = "KILLS",
		["BEST STREAK"] = "MEILLEURE SÉRIE",
		["WINS"] = "VICTOIRES",

		---------------------------------------------------------------------------
		-- VOTE DE LA MAP (ArenaMenu) + descriptions des maps (envoyées par ArenaServer)
		---------------------------------------------------------------------------
		["VOTE FOR THE NEXT MAP"] = "VOTE POUR LA PROCHAINE MAP",
		["VOTED"] = "VOTÉ",
		["{1} VOTES"] = "{1} VOTES",
		["{1} VOTE"] = "{1} VOTE",
		["Retro brick fortress"] = "Forteresse de briques rétro",
		["Stylized shipping port"] = "Port de cargos stylisé",
		["Bright grid arena"] = "Arène quadrillée colorée",
		["Sunny beach cove"] = "Crique ensoleillée",
		["Grid arena around a sunken pit"] = "Arène autour d'une fosse",
		["Christmas village square"] = "Place du village de Noël",
		["ADMIN  -  PICK THE MAP (STARTS NOW)"] = "ADMIN  -  CHOISIS LA MAP (DÉPART IMMÉDIAT)",
		["TEST MODE  -  PICK THE MAP (STARTS NOW)"] = "MODE TEST  -  CHOISIS LA MAP (DÉPART IMMÉDIAT)",
		["{1} - starting"] = "{1} - c'est parti",

		---------------------------------------------------------------------------
		-- PANNEAU LOADOUT (ArenaMenu) + réponses de la boutique (ArenaServer -> toast du menu)
		---------------------------------------------------------------------------
		["Select a skin to preview it on your avatar. Click twice to confirm a purchase."] = "Choisis un skin pour le voir sur ton avatar. Clique deux fois pour confirmer un achat.",
		["{1} COINS"] = "{1} PIÈCES",
		["EQUIPPED"] = "ÉQUIPÉ",
		["EQUIP"] = "ÉQUIPER",
		["EXCLUSIVE"] = "EXCLUSIF",
		["CONFIRM BUY?"] = "CONFIRMER ?",
		["{1}  -  In use"] = "{1}  -  Équipé",
		["{1}  -  Owned"] = "{1}  -  Possédé",
		["{1} BUNDLE"] = "PACK {1}",
		["{1} coins"] = "{1} pièces",
		["Need {1} more"] = "Il manque {1}",
		["Click again ({1})"] = "Clique encore ({1})",
		["STANDARD"] = "STANDARD",
		["UNCOMMON"] = "PEU COMMUN",
		["RARE"] = "RARE",
		["EPIC"] = "ÉPIQUE",
		["LEGENDARY"] = "LÉGENDAIRE",
		["MYTHIC"] = "MYTHIQUE",
		["Exclusive bundle"] = "Pack exclusif",
		["Level {1} required"] = "Niveau {1} requis",
		["Need {1} more coins"] = "Il te manque {1} pièces",
		["Loading..."] = "Chargement...",
		["Unknown skin"] = "Skin inconnu",
		["Open crates in the lobby to get skins"] = "Ouvre des caisses au lobby pour des skins",
		["Already owned"] = "Déjà possédé",
		["Not available"] = "Indisponible",
		["Not enough coins"] = "Pas assez de pièces",
		["{1} unlocked!"] = "{1} débloqué !",
		["Not owned"] = "Non possédé",
		["{1} equipped"] = "{1} équipé",

		---------------------------------------------------------------------------
		-- PANNEAU LEADERBOARDS (ArenaMenu)
		---------------------------------------------------------------------------
		["BEST KILL STREAK"] = "SÉRIE DE KILLS",
		["BEST WIN STREAK"] = "SÉRIE DE VICTOIRES",
		["YOUR RECORD: {1}"] = "TON RECORD : {1}",
		["Leaderboards work once the game is published\n(and API access is turned on in Studio)."] = "Les classements marchent une fois le jeu publié\n(et l'accès API activé dans Studio).",
		["No one yet. Be the first!"] = "Personne encore. Sois le premier !",

		---------------------------------------------------------------------------
		-- PANNEAU SETTINGS (ArenaMenu) : onglets, GAMEPLAY, CROSSHAIR, AUDIO, CONTROLS
		-- libellés de ligne : 45 % de la ligne (~276 px), TextSize 14, pas de retour à la ligne
		---------------------------------------------------------------------------
		["GAMEPLAY"] = "JEU",
		["CROSSHAIR"] = "RÉTICULE",
		["AUDIO"] = "AUDIO",
		["CONTROLS"] = "COMMANDES",
		["Language"] = "Langue",
		["Mouse sensitivity"] = "Sensibilité de la souris",
		["Aim sensitivity (multiplier)"] = "Sensibilité en visée (facteur)",
		["Field of view"] = "Champ de vision",
		["Show key hints in game"] = "Afficher les touches en jeu",
		["Style"] = "Style",
		["Color"] = "Couleur",
		["Size"] = "Taille",
		["Gap"] = "Écart",
		["Thickness"] = "Épaisseur",
		["Outline"] = "Contour",
		["Dynamic (opens when moving / shooting)"] = "Dynamique (mouvement / tir)",
		["CROSS"] = "CROIX",
		["CROSS + DOT"] = "CROIX + POINT",
		["DOT"] = "POINT",
		["CIRCLE"] = "CERCLE",
		["T-SHAPE"] = "EN FORME DE T",
		["SKY"] = "CIEL",
		["CREAM"] = "CRÈME",
		["ORANGE"] = "ORANGE",
		["DARK"] = "SOMBRE",
		["RESET CROSSHAIR"] = "RÉTICULE PAR DÉFAUT",
		["Crosshair reset"] = "Réticule réinitialisé",
		["Music"] = "Musique",
		["Music volume"] = "Volume de la musique",
		["Effects volume"] = "Volume des effets",
		["Music tracks coming soon."] = "Les musiques arrivent bientôt.",
		["PRESET: QWERTY (WASD)"] = "PRÉRÉGLAGE : QWERTY (WASD)",
		["PRESET: AZERTY (ZQSD)"] = "PRÉRÉGLAGE : AZERTY (ZQSD)",
		["QWERTY controls applied"] = "Touches QWERTY appliquées",
		["AZERTY controls applied"] = "Touches AZERTY appliquées",
		["Move forward"] = "Avancer",
		["Move backward"] = "Reculer",
		["Move left"] = "Aller à gauche",
		["Move right"] = "Aller à droite",
		["Jump"] = "Sauter",
		["Slide"] = "Glisser",
		["Shoot"] = "Tirer",
		["Aim"] = "Viser",
		["Reload"] = "Recharger",
		["Inspect weapon"] = "Inspecter l'arme",
		["Sheriff"] = "Sheriff",
		["Knife"] = "Couteau",
		["Quick switch"] = "Changement rapide",
		["Scoreboard"] = "Scores",
		["Pause menu"] = "Menu pause",
		["PRESS A KEY (ESC CANCEL)"] = "TOUCHE ? (ESC = ANNULER)",
		["Swapped with {1}"] = "Échangé avec {1}",
		["RESET TO DEFAULT"] = "RÉINITIALISER",
		["Controls reset"] = "Touches réinitialisées",

		---------------------------------------------------------------------------
		-- MENU PAUSE (ArenaMenu, en partie)
		---------------------------------------------------------------------------
		["PAUSED"] = "PAUSE",
		["RESUME"] = "REPRENDRE",
		["LEAVE MATCH"] = "QUITTER LE MATCH",
		["{1}  -  #{2}   {3} K / {4} D"] = "{1}  -  #{2}   {3} K / {4} D",
		["Press {1} to resume"] = "Appuie sur {1} pour reprendre",

		---------------------------------------------------------------------------
		-- HUD EN JEU (ArenaJeu) : munitions, vie, cartes d'armes, aides des touches, boutons tactiles, passage de niveau
		---------------------------------------------------------------------------
		["SHIELD"] = "BOUCLIER",
		["HEALTH"] = "VIE",
		["SHERIFF"] = "SHERIFF",
		["KNIFE"] = "COUTEAU",
		["RELOADING"] = "RECHARGEMENT",
		["TAP R TO RELOAD"] = "TOUCHE R POUR RECHARGER",
		["PRESS {1} TO RELOAD"] = "{1} POUR RECHARGER",
		["+{1} HP"] = "+{1} PV",
		["Inspect"] = "Inspecter",
		["Menu"] = "Menu",
		["FIRE"] = "TIRER",
		["AIM"] = "VISER",
		["SLIDE"] = "GLISSER",
		["SWAP"] = "CHANGE",
		["LEVEL UP"] = "LEVEL UP",

		---------------------------------------------------------------------------
		-- CLASSEMENT DU HAUT (ArenaJeu, bloc TOP_HUD) : sous-titre et événements sous le chrono
		---------------------------------------------------------------------------
		["Free For All  ·  Most kills wins"] = "Chacun pour soi  ·  Le plus de kills gagne",
		["YOU TOOK THE LEAD"] = "TU PRENDS LA TÊTE",
		["LEAD LOST"] = "TÊTE PERDUE",
		["FIRST BLOOD"] = "PREMIER SANG",
		["NEW LEADER"] = "NOUVEAU LEADER",
		["30 SECONDS LEFT"] = "30 SECONDES RESTANTES",
		["1 MINUTE LEFT"] = "1 MINUTE RESTANTE",
		["TIED"] = "ÉGAL",

		---------------------------------------------------------------------------
		-- FIL DES KILLS (haut droite) ET TES KILLS (bas milieu) (ArenaJeu)
		---------------------------------------------------------------------------
		["died"] = "K.O.",
		["HEADSHOT"] = "HEADSHOT",
		["Eliminated"] = "Éliminé",

		---------------------------------------------------------------------------
		-- TABLEAU DES SCORES (touche Tab, ArenaJeu)
		---------------------------------------------------------------------------
		["SCOREBOARD"] = "SCORES",
		["PLAYER"] = "JOUEUR",
		["STREAK"] = "SÉRIE",
		["DEATHS"] = "MORTS",
		["K/D"] = "K/D",
		["LEADER {1} KILLS"] = "EN TÊTE : {1} KILLS",
		["LEADER {1} KILLS  -  {2} LEFT"] = "EN TÊTE : {1} KILLS  -  RESTE {2}",

		---------------------------------------------------------------------------
		-- ÉCRAN DE MORT ET SPECTATEUR (ArenaJeu)
		---------------------------------------------------------------------------
		["ELIMINATED"] = "ÉLIMINÉ",
		["BY {1}"] = "PAR {1}",
		["{1} HAD {2} HP LEFT"] = "IL RESTAIT {2} PV À {1}",
		["YOUR KILLER"] = "QUI T'A ÉLIMINÉ",
		["NO ONE TO SPECTATE"] = "PERSONNE À REGARDER",
		['<font color="#FFCA18">{1}</font>  NEXT PLAYER     <font color="#FFCA18">{2}</font>  PREVIOUS'] = '<font color="#FFCA18">{1}</font>  JOUEUR SUIVANT     <font color="#FFCA18">{2}</font>  PRÉCÉDENT',
		["NEXT PLAYER"] = "JOUEUR SUIVANT",
		["PREVIOUS"] = "PRÉCÉDENT",
		["TAP THE SCREEN  -  NEXT PLAYER"] = "TOUCHE L'ÉCRAN  -  JOUEUR SUIVANT",
		['PRESS  <font color="#FFCA18">{1}</font>  TO RESPAWN'] = 'APPUIE SUR  <font color="#FFCA18">{1}</font>  POUR REVENIR',
		["PRESS"] = "APPUIE SUR",
		["TO RESPAWN"] = "POUR REVENIR",
		["RESPAWN IN {1}s"] = "RÉAPPARITION DANS {1}s",
		["RESPAWNING..."] = "RÉAPPARITION...",
		["BACK TO LOBBY..."] = "RETOUR AU LOBBY...",
		["RESPAWN"] = "REVENIR",
		["BACK TO LOBBY"] = "RETOUR AU LOBBY",

		---------------------------------------------------------------------------
		-- FIN DE PARTIE (ArenaJeu, données envoyées par ArenaServer)
		---------------------------------------------------------------------------
		["MATCH OVER"] = "FIN DU MATCH",
		["VICTORY"] = "VICTOIRE",
		["WINNER: {1}  -  {2} KILLS  -  {3}"] = "GAGNANT : {1}  -  {2} KILLS  -  {3}",
		["WINNER: {1}  -  {2} KILL  -  {3}"] = "GAGNANT : {1}  -  {2} KILL  -  {3}",
		["TIE-BREAK: FEWER DEATHS"] = "ÉGALITÉ : MOINS DE MORTS",
		["TIE-BREAK: REACHED IT FIRST"] = "ÉGALITÉ : ARRIVÉ EN PREMIER",
		["NO WINNER"] = "AUCUN GAGNANT",
		["{1} KD"] = "{1} KD",
		["+{1} COINS     +{2} XP"] = "+{1} PIÈCES     +{2} XP",
		["MATCH COMPLETE"] = "MATCH TERMINÉ",
		["LEVEL {1}   -   {2} / {3} XP"] = "NIVEAU {1}   -   {2} / {3} XP",
		["You finished #{1}"] = "Tu finis #{1}",
		["You finished #{1}   -   WIN STREAK {2}"] = "Tu finis #{1}   -   SÉRIE GAGNANTE {2}",
		["-   WIN STREAK {1}"] = "-   SÉRIE GAGNANTE {1}",
		["NEXT VOTE IN {1}s"] = "PROCHAIN VOTE DANS {1}s",

		---------------------------------------------------------------------------
		-- ADMIN / MANNEQUINS (visible seulement par les admins)
		---------------------------------------------------------------------------
		["ADMIN - GOD MODE ON (F2)"] = "ADMIN - MODE DIEU ACTIVÉ (F2)",
		["ADMIN - GOD MODE OFF (F2)"] = "ADMIN - MODE DIEU DÉSACTIVÉ (F2)",
		["F3 DUMMY  -  SHIFT+F3 SHIELDED DUMMY  -  F4 REMOVE DUMMIES  -  F5 BOTS {1}"] = "F3 MANNEQUIN  -  SHIFT+F3 MANNEQUIN PROTÉGÉ  -  F4 RETIRER MANNEQUINS  -  F5 BOTS {1}",
		["F6 BULLET DEBUG {1}  -  F8 SLOW BULLETS {2}"] = "F6 DEBUG BALLES {1}  -  F8 BALLES LENTES {2}",
		["ACTIVE"] = "ACTIFS",
		["ON"] = "ON",
		["OFF"] = "OFF",
		["Dummy"] = "Mannequin",
		["Shielded Dummy"] = "Mannequin protégé",
		["DUMMY"] = "MANNEQUIN",

		---------------------------------------------------------------------------
		-- LOBBY (EN COURS) : HUD du lobby (ClientLobby/Hud)
		---------------------------------------------------------------------------
		["TIER {1}"] = "PALIER {1}",
		["TIER 50  -  MAX"] = "PALIER 50  -  MAX",
		["{1} / {2} XP to tier {3}"] = "{1} / {2} XP pour le palier {3}",
		["{1} / {2} XP to +{3} coins"] = "{1} / {2} XP pour +{3} pièces",
		["RANKED"] = "CLASSÉ",
		["RANKED DUEL"] = "DUEL CLASSÉ",
		["CANCEL"] = "ANNULER",
		["Duel live!"] = "Duel en cours !",
		["Waiting for your opponent..."] = "En attente de ton adversaire...",
		["Vote for the map below!  {1}"] = "Vote pour la map ci-dessous !  {1}",
		["Joining the match..."] = "Connexion au match...",
		["Next match starts soon..."] = "Le prochain match arrive...",
		["Finding a match..."] = "Recherche d'un match...",
		["Map vote in progress"] = "Vote de la map en cours",
		["INVENTORY"] = "INVENTAIRE",
		["CRATES"] = "CAISSES",
		["BATTLE PASS"] = "PASSE DE COMBAT",
		["SHOP"] = "BOUTIQUE",
		["REWARDS"] = "RÉCOMPENSES",

		---------------------------------------------------------------------------
		-- LOBBY (EN COURS) : panneaux, messages rapides, tableau du passe dans le monde
		---------------------------------------------------------------------------
		["YES"] = "OUI",
		["Connection problem"] = "Problème de connexion",
		["Coming soon"] = "Bientôt disponible",
		["Joining the next match!"] = "Direction le prochain match !",
		["BATTLE PASS  -  {1}"] = "PASSE DE COMBAT  -  {1}",
		["SEASON 1"] = "SAISON 1",
		["TIER {1} / {2}"] = "PALIER {1} / {2}",
		["NEXT: {1}"] = "APRÈS : {1}",
		["MAX TIER REACHED!"] = "PALIER MAX ATTEINT !",

		---------------------------------------------------------------------------
		-- LOBBY (EN COURS) : enseignes et tableaux du monde (LobbyMonde, SurfaceGui du serveur, TextScaled)
		---------------------------------------------------------------------------
		["DAILY REWARDS"] = "CADEAUX DU JOUR",
		["NORMAL MATCH"] = "MATCH NORMAL",
		["1 VS 1 DUELS"] = "DUELS 1 VS 1",
		["OPEN CRATES, WIN SKINS"] = "OUVRE ET GAGNE DES SKINS",
		["PICK YOUR SHERIFF AND KNIFE"] = "CHOISIS TON SHERIFF ET TON COUTEAU",
		["PLAY TO UNLOCK REWARDS"] = "JOUE ET GAGNE DES RÉCOMPENSES",
		["COINS, PREMIUM PASS, OFFERS"] = "PIÈCES, PASSE PREMIUM, OFFRES",
		["A GIFT EVERY DAY"] = "UN CADEAU PAR JOUR",
		["THE BEST PLAYERS"] = "LES MEILLEURS JOUEURS",
		["CONTROLS, SENSITIVITY, SOUND"] = "COMMANDES, SENSIBILITÉ, SON",
		["WIN STREAK"] = "SÉRIE GAGNANTE",
		["TOP 10  -  ALL SERVERS"] = "TOP 10  -  TOUS LES SERVEURS",
		["Open"] = "Ouvrir",

		---------------------------------------------------------------------------
		-- LOBBY (EN COURS) : réponses du serveur (Economie, Classe) affichées en message rapide
		---------------------------------------------------------------------------
		["Equipped"] = "Équipé",
		["Finish your match first"] = "Termine d'abord ton match",
		["Crates can't be bought in your country"] = "Les caisses ne sont pas en vente dans ton pays",
		["This crate is no longer available"] = "Cette caisse n'est plus disponible",
		["You don't have this crate"] = "Tu n'as pas cette caisse",
		["No crate"] = "Aucune caisse",
		["Try again"] = "Réessaie",
		["Reach tier {1} first"] = "Il faut le palier {1}",
		["Premium Pass needed"] = "Passe Premium requis",
		["Already claimed"] = "Déjà récupéré",
		["Open crates to get skins"] = "Ouvre des caisses pour des skins",
		["Not for sale"] = "Pas en vente",
		["Ranked unavailable"] = "Mode classé indisponible",
		["Slow down"] = "Pas si vite !",
		["Error"] = "Erreur",
		["Already in ranked"] = "Déjà en classé",
		["Ranked unlocks at tier {1}"] = "Classé débloqué au palier {1}",
		["Ranked is unavailable right now"] = "Mode classé indisponible pour l'instant",
		["Match found!"] = "Match trouvé !",
		["Couldn't join the duel. Try again."] = "Impossible de rejoindre le duel. Réessaie.",
		["This duel is private."] = "Ce duel est privé.",
		["RANKED DUEL - first to {1} kills"] = "DUEL CLASSÉ - le premier à {1} kills",
		["Your opponent didn't show up. No points lost."] = "Ton adversaire n'est pas venu. Aucun point perdu.",
		["Ranked duel over. Rejoin SixShot Revolvers to keep playing!"] = "Duel classé terminé. Relance SixShot Revolvers pour continuer !",

		---------------------------------------------------------------------------
		-- LOBBY (EN COURS) : catalogue (LobbyCommun) — caisses, produits, rangs, récompenses (menus pas encore écrits)
		---------------------------------------------------------------------------
		["LIMITED"] = "LIMITÉ",
		["STARTER CRATE"] = "CAISSE DE DÉPART",
		["OUTLAW CRATE"] = "CAISSE HORS-LA-LOI",
		["BOUNTY CRATE"] = "CAISSE DE PRIME",
		["LEGEND VAULT"] = "COFFRE LÉGENDAIRE",
		["CHRISTMAS CRATE"] = "CAISSE DE NOËL",
		["A great first crate"] = "Parfaite pour commencer",
		["Rare and Epic skins"] = "Skins rares et épiques",
		["Chance of a Mythic"] = "Peut contenir un Mythique",
		["Epic or better, every time"] = "Épique ou mieux, à chaque fois",
		["Only 100 HOLLYQUILL in the whole game"] = "Seulement 100 HOLLYQUILL dans tout le jeu",
		["Pocket of Coins"] = "Poignée de pièces",
		["Bag of Coins"] = "Bourse de pièces",
		["Sack of Coins"] = "Sac de pièces",
		["Chest of Coins"] = "Trésor de pièces",
		["Mountain of Coins"] = "Montagne de pièces",
		["Premium Pass"] = "Passe Premium",
		["Premium Pass + 10 Tiers"] = "Passe Premium + 10 paliers",
		["+1 Tier"] = "+1 palier",
		["+10 Tiers"] = "+10 paliers",
		["Starter Crate"] = "Caisse de départ",
		["Outlaw Crate"] = "Caisse hors-la-loi",
		["Bounty Crate"] = "Caisse de prime",
		["Legend Vault"] = "Coffre légendaire",
		["Christmas Crate"] = "Caisse de Noël",
		["Starter Pack"] = "Pack de départ",
		["2X Coins"] = "Pièces x2",
		["IRON"] = "FER",
		["BRONZE"] = "BRONZE",
		["SILVER"] = "ARGENT",
		["GOLD"] = "OR",
		["PLATINUM"] = "PLATINE",
		["DIAMOND"] = "DIAMANT",
		["SIXSHOOTER"] = "SIXSHOOTER",
		["IRON III"] = "FER III",
		["IRON II"] = "FER II",
		["IRON I"] = "FER I",
		["BRONZE III"] = "BRONZE III",
		["BRONZE II"] = "BRONZE II",
		["BRONZE I"] = "BRONZE I",
		["SILVER III"] = "ARGENT III",
		["SILVER II"] = "ARGENT II",
		["SILVER I"] = "ARGENT I",
		["GOLD III"] = "OR III",
		["GOLD II"] = "OR II",
		["GOLD I"] = "OR I",
		["PLATINUM III"] = "PLATINE III",
		["PLATINUM II"] = "PLATINE II",
		["PLATINUM I"] = "PLATINE I",
		["DIAMOND III"] = "DIAMANT III",
		["DIAMOND II"] = "DIAMANT II",
		["DIAMOND I"] = "DIAMANT I",
		["+{1} XP"] = "+{1} XP",
		["{#1}x {2}"] = "{#1}x {2}",
		["{1} + {2} COINS"] = "{1} + {2} PIÈCES",
		["{1} COINS + {2} + {3}"] = "{1} PIÈCES + {2} + {3}",
		["CHRISTMAS 2026  #{1} / {2}"] = "NOËL 2026  #{1} / {2}",
	},
	bots = {
		-- début de partie
		debut = { "gl", "glhf", "bonne chance à tous", "c'est parti", "salut", "yo", "slt tlm", "encore cette map mdr", "j'adore cette map", "go go go" },
		-- fin de partie (un autre a gagné)
		fin = { "gg", "ggs", "gg wp", "gg !", "bien joué", "gg à tous", "c'était serré gg", "une autre ?", "revanche ?", "gg c'était cool" },
		-- fin de partie : ce bot a gagné
		victoire = { "let's gooo", "gg j'ai gagné mdr", "ouiii", "gg wp à tous", "premier let's go", "gg c'était serré" },
		-- ce bot vient d'être tué par un joueur
		mort_joueur = { "bien vu", "bruh", "comment ??", "nan c'est pas vrai", "wow", "je rechargeais", "rip", "c'était serré", "ok propre", "nooon" },
		mort_tete = { "headshot ?? wow", "headshot propre", "belle visée", "quelle visée", "comment t'as touché ça", "ma tête mdr" },
		mort_couteau = { "le couteau ??", "au couteau mdr", "nooon pas le couteau", "trop stylé ce coup de couteau", "comment tu m'as eu au couteau", "discret" },
		mort_finisher = { "ce finisher est fou", "c'était quoi ça mdr", "l'animation de ouf", "wow ce finisher", "il me faut ce skin" },
		mort_baril = { "le baril mdr", "boum", "j'avais oublié les barils", "les barils c'est abusé", "qui a tiré sur le baril" },
		mort_chute = { "oups", "je suis tombé mdr", "bruh je suis tombé", "il est où le sol", "mdr oups" },
		-- ce bot vient de tuer un joueur ({1} = son pseudo)
		kill_joueur = { "eu", "je t'ai eu", "bien essayé", "dsl mdr", "hehe", "t'y étais presque", "c'était serré", "mdr", "pas loin", "je t'ai eu {1}" },
		-- ce bot tue le joueur qui l'avait tué juste avant
		vengeance = { "vengeance", "1 partout", "revanche prise", "on est quittes maintenant", "vengeance mdr" },
		-- ce bot enchaîne les kills
		serie_bot = { "jsuis en feu", "5 d'affilée let's go", "arrêtez-moi mdr", "série !!", "je rate rien aujourd'hui" },
		-- un joueur enchaîne les kills ({1} = son pseudo)
		serie_joueur = { "{1} est en feu", "quelqu'un arrête {1}", "{1} t'es trop fort", "comment {1} est aussi fort", "grosse série {1}", "tout le monde sur {1} mdr" },
		-- réponses quand un joueur écrit « gg » ou dit bonjour
		rep_gg = { "gg", "ggs", "gg wp", "gg !" },
		rep_salut = { "salut", "slt", "yo", "coucou", "hey" },
	},
}
