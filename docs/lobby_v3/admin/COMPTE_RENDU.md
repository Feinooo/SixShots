# PANNEAU ADMIN — compte rendu (2026-12-12)

**Ce que fait le panneau** (bouton rouge **ADMIN** en haut à gauche, à droite des boutons Roblox ; admins seulement ; pas de raccourci clavier) :
- **Cible** : moi, EVERYONE, un joueur du serveur (avatar, nom, pièces, palier), ou un joueur **hors ligne** par son UserId (ses cadeaux attendent sa prochaine connexion).
- **PLAYER** : pièces (+/-), XP, palier 1-50, premium on/off, remise à zéro des récompenses du passe, récompense du jour (jour suivant / jour 1-10), RP du classé.
- **CRATES** : donner n'importe quelle caisse (1 ou 5) ; **OPEN FREE / OPEN 5 FREE** = l'ouvrir soi-même gratuitement avec la vraie animation.
- **ITEMS** : donner / retirer n'importe quel skin ou couteau (aperçu 3D, recherche). HOLLYQUILL = un VRAI exemplaire sur 100 (confirmation, numéro, annonce ; refus propre s'il n'en reste plus). WYRMFIRE = « Only from Battle Pass tier 50. Give anyway? ».
- **MATCH** : START NOW, END MATCH, map du prochain match, pause des bots (**PAUSED** rouge / **ACTIVE** vert, rappel « seulement le match en cours »), message à tout le serveur (bandeau « ANNOUNCEMENT », filtré par Roblox).
- **INFO** : HOLLYQUILL restants, Noël, MODE_TESTEUR (rappel : remettre à false), ouverture du classé, historique des actions (qui, quoi, à qui, quand).

**Fichiers** : `src/ServerScriptService/AdminLobby.lua` (ModuleScript « AdminLobby »), `src/StarterPlayerScripts/ClientLobby/Admin.lua` (ModuleScript « Admin » sous ClientLobby). Remotes créés par AdminLobby dans ArenaRemotes : RemoteFunction **`AdminPanneau`** et RemoteEvent **`AdminAnnonce`** (« Admin » existe déjà : jamais touché).

**À brancher par le pilote** — ArenaServer, sans nouvelle locale (code ci-dessous) : `A = require(...)` dans la table `LOBBY` ; `LOBBY.A.init({...})` dans le bloc `do` du lobby après `LOBBY.M.init(ctxLobby)` ; 6 lignes dans la boucle des manches ; `task.spawn(LOBBY.A.joueurCharge, joueur)` dans `surJoueur`. Client : ajouter `"Admin"` à la fin de `ORDRE` dans ClientLobby.client.lua. Facultatif : SonsBoutons pourrait aussi brancher le ScreenGui « ArenaAdminPanneau » (sinon les boutons du panneau sont muets au lobby).

**Ouverture** : je me sers de `M.jouer(res, { mode = "gratuite" })` (les 5 passent l'une après l'autre). Si l'agent Ouverture v3 ajoute une ouverture en lot, qu'il l'appelle `M.jouerLot(listeDeRes, opts)` : le panneau la prendra tout seul.

**Textes nouveaux vus par les joueurs** (15 dictionnaires + `textes_source.lua`) : `"ANNOUNCEMENT"` (fr « ANNONCE »), `"Admin gift: {1}"` (fr « Cadeau d'un admin : {1} »). Tout le reste est en anglais, réservé aux admins, pas besoin de traduire.

**Tester en Play** (dans Studio tout le monde est admin) : ADMIN -> +1,000 / XP / TIER 50 / PREMIUM / NEXT DAY (puis DAILY REWARDS) ; CRATES -> GIVE 5 puis OPEN 5 FREE ; ITEMS -> HOLLYQUILL (INFO passe 100 -> 99, bandeau pour tous, 2e fois « Already owned ») et WYRMFIRE (question) ; MATCH -> START NOW sans personne prêt (on entre, pas de vote), PAUSE BOTS (PAUSED, puis ACTIVE au match suivant), NEXT MAP, END MATCH, message. Test > 2 joueurs : EVERYONE et le toast « Admin gift » chez l'autre. Hors ligne (il faut « Enable Studio Access to API Services ») : OFFLINE PLAYER = son propre UserId -> SET -> +1,000 -> Stop -> Play : pièces + toast après 6 s.

**Sécurité vérifiée** : `ctx.estAdmin` côté serveur à CHAQUE appel (sinon « Not allowed » + warn, rien fait) ; liste blanche des actions ; 8 appels/s max, 1,5 s entre deux EVERYONE, 5 s entre deux messages, 1 accès/s à la boîte ; nombres entiers stricts (pas de NaN/infini) avec plafonds (1 000 000 pièces/fois, solde max 1e9, 100 000 XP, 50 caisses, 10 000 RP, 150 lettres) ; ids vérifiés dans le catalogue et installés ; cible présente ; rien lu dans un attribut écrit par le client ; jamais d'écriture si `chargeOk` n'est pas vrai ; mêmes fonctions qu'Economie (format `d` inchangé, + champ `d.adminRecus`) ; cadeau hors ligne donné une seule fois (id gardé dans `d.adminRecus`, boîte vidée seulement après une sauvegarde réussie) ; HOLLYQUILL jamais pour EVERYONE ni hors ligne, jamais retiré ; message filtré par TextService.
**À vérifier en jeu** : place du bouton ADMIN par rapport aux pilules du HUD ; en match sur PC, touche M (menu) pour libérer la souris puis ADMIN ; le panneau en 800x400. Déjà là, pas à moi : `E.ouvrir` (HOLLYQUILL) écrit la sauvegarde sans regarder `chargeOk`.

## Code pour le pilote (ArenaServer.server.lua)

1. Table `LOBBY` (vers la ligne 170), après `M = ...` :
```lua
	A = require(script.Parent:WaitForChild("AdminLobby")), -- (2026-12-12, LOBBY v3) panneau admin
```

2. Bloc `do` du lobby (vers la ligne 6201), juste après `LOBBY.M.init(ctxLobby)` :
```lua
	-- (2026-12-12, LOBBY v3) panneau admin (docs/lobby_v3/admin)
	LOBBY.A.init({
		E = LOBBY.E, C = LOBBY.C, CONFIG = CONFIG, estAdmin = estAdmin, donnees = donnees, chargeOk = chargeOk,
		publier = publier, sauvegarderAsync = sauvegarderAsync, dossierRemotes = dossierRemotes, evt = ctxLobby.evt,
		serveur = {
			etat = function()
				return { prochaine = manche.prochaineCarte and manche.prochaineCarte.id or nil,
					choix = manche.choixAdmin and manche.choixAdmin.id or nil }
			end,
			lancerMaintenant = function(joueur)
				if manche.etat == "Vote" then
					if not manche.choixAdmin then
						local c = publierVotes()
						manche.choixAdmin = choixVote[(c[1] > c[2] and 1) or (c[2] > c[1] and 2) or math.random(1, 2)]
					end
					return true, "Match starts now"
				elseif manche.etat == "Attente" then
					if #joueursPrets() < minimumPrets() and joueur.Parent and not joueur:GetAttribute("Pret") then
						joueur:SetAttribute("Pret", true) -- comme le bouton PLAY
					end
					local n, mini = #joueursPrets(), minimumPrets()
					if n < mini then return false, "Not enough players ready (" .. n .. " / " .. mini .. ")" end
					manche.sansVote = true
					return true, "Match starts now (no vote)"
				end
				return false, "A match is already running"
			end,
			finirMatch = function()
				if manche.etat ~= "Match" then return false, "No match running" end
				finirMatch()
				return true, "Match ended"
			end,
			choisirCarte = function(id)
				if id == nil then manche.prochaineCarte = nil return true, "Next map: vote" end
				local c = CARTE_PAR_ID[id]
				if not c or c.indisponible then return false, "Unknown map" end
				if manche.etat == "Vote" then manche.choixAdmin = c return true, c.nom .. " starts now" end
				manche.prochaineCarte = c
				return true, "Next match: " .. c.nom
			end,
			pauseBots = function(oui) ReplicatedStorage:SetAttribute("BotsEnPause", oui == true or nil) end,
		},
	})
```

3. Boucle des manches, juste après `manche.choixAdmin = nil` (vers la ligne 6087) :
```lua
		-- (2026-12-12, LOBBY v3) panneau admin : map choisie d'avance, ou START NOW pendant l'attente (pas de vote)
		if manche.prochaineCarte and not manche.prochaineCarte.indisponible then
			manche.choixAdmin = manche.prochaineCarte
		elseif manche.sansVote then
			manche.choixAdmin = choixVote[1]
		end
		manche.prochaineCarte, manche.sansVote = nil, nil
```

4. `surJoueur`, juste après `LOBBY.CL.surArrivee(joueur)` :
```lua
	task.spawn(LOBBY.A.joueurCharge, joueur) -- (2026-12-12, LOBBY v3) cadeaux admin reçus hors ligne
```

## Décision du user (2026-12-12) : HOLLYQUILL donné par l'admin = hors des 100
- Donner un HOLLYQUILL (ou en tirer un avec OPEN FREE) ne prend PLUS un des 100 exemplaires : pas de numéro, rien
  dans le registre, pas d'annonce, le compteur « HOLLYQUILL RESTANTS » ne bouge pas.
- Il peut donc aller à TOUS, à un joueur hors ligne, et être retiré. Un VRAI exemplaire numéroté (sorti d'une vraie
  caisse) reste impossible à retirer.
- WYRMFIRE : pas de limite de 100 ; le donner demande toujours une confirmation.
- Vérifié en Play : don -> possédé, sans numéro, 100/100 ; retrait OK ; OPEN FREE forcé -> sans numéro, 100/100 ;
  caisse normale -> #1, 99 restants ; retrait du #1 refusé.
