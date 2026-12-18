# PATCH — partie automatique + bots au lobby (agent partie_auto, 2026-12-18)

Ancres copiées de la copie de travail du 2026-12-18 (après le commit 87a04e4 « Caméra du lobby », avec le Requiem non
commité). Indentation = TABULATIONS, fins de ligne LF. Chaque ANCRE est unique dans son fichier (vérifié) ; on remplace
l'ancre entière par le bloc « NOUVEAU ». Aucune ancre ne touche aux morceaux Requiem d'ArenaServer (SKINS ~255,
construireArmeMesh ~886).

Ordre conseillé : installer d'abord les 2 modules (voir COMPTE_RENDU.md §2), puis A1..A14, H1..H4, Z1, M1..M2, C1, G1,
puis (facultatif) B1..B3.

Sans le module `PartieAuto` dans ServerScriptService, tous ces patchs laissent le jeu exactement comme avant
(`LOBBY.PA = {}`, attributs `PartieAuto` absent -> faux côté client).

---------------------------------------------------------------------------------------------------------------------

## ArenaServer (`src/ServerScriptService/ArenaServer.server.lua`, Studio : ServerScriptService.« Script »)

### A1 — charger le module (après LOBBY.P, ~l. 182)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
LOBBY.P = (function()
	local m = script.Parent:FindFirstChild("LobbyPodiumServeur")
	local ok, r = pcall(function() return m and require(m) end)
	return (ok and type(r) == "table") and r or {}
end)()
```
NOUVEAU :
```lua
LOBBY.P = (function()
	local m = script.Parent:FindFirstChild("LobbyPodiumServeur")
	local ok, r = pcall(function() return m and require(m) end)
	return (ok and type(r) == "table") and r or {}
end)()
-- (2026-12-18, FIN DE PARTIE, agent partie_auto) PARTIE AUTOMATIQUE + BOTS AU LOBBY + appel de la cinématique de fin
-- (module ServerScriptService.PartieAuto ; absent ou en erreur : LOBBY.PA = {} et tout marche comme avant). Pas de local ici.
LOBBY.PA = (function()
	local m = script.Parent:FindFirstChild("PartieAuto")
	local ok, r = pcall(function() return m and require(m) end)
	if not ok then warn("[SIX SHOTS] PartieAuto : " .. tostring(r)) end
	return (ok and type(r) == "table") and r or {}
end)()
```

### A2 — meilleure série du match (surMort, ~l. 4930)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
		if sk then sk.serie = tueur.serie end
```
NOUVEAU :
```lua
		if sk then
			sk.serie = tueur.serie
			sk.meilleure = math.max(sk.meilleure or 0, tueur.serie) -- (2026-12-18) meilleure série du match (cinématique de fin)
		end
```

### A3 — Espace (réapparaître) ignoré pendant la fin (~l. 5988)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
	if not joueur:GetAttribute("EnArene") or (hum and hum.Health > 0) then return end
```
NOUVEAU :
```lua
	if manche.etat == "Fin" then return end -- (2026-12-18, FIN DE PARTIE) pendant la fin (cinématique), personne ne réapparaît
	if not joueur:GetAttribute("EnArene") or (hum and hum.Health > 0) then return end
```

### A4 — AFK : seulement pendant le match, pas pendant la fin (~l. 6005)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
			if j:GetAttribute("EnArene") and j:GetAttribute("Pret") and now - (dernierActif[j] or now) > CONFIG.AFK then
```
NOUVEAU :
```lua
			-- (2026-12-18, FIN DE PARTIE) seulement en match : pendant la fin (cinématique) personne n'est renvoyé au lobby
			if manche.etat == "Match" and j:GetAttribute("EnArene") and j:GetAttribute("Pret") and now - (dernierActif[j] or now) > CONFIG.AFK then
```

### A5 — PLAY / LOBBY (remote Jouer) : partie automatique (~l. 6032)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
R.Jouer.OnServerEvent:Connect(function(joueur, pret)
	pret = pret == true
```
NOUVEAU :
```lua
R.Jouer.OnServerEvent:Connect(function(joueur, pret)
	pret = pret == true
	-- (2026-12-18, FIN DE PARTIE) partie automatique : au lobby PLAY = « PLAY NOW » (prêt à partir) ; pendant la fin, ni
	-- entrée ni retour au lobby (cinématique) ; en match : comme avant (JOIN MATCH, bouton LOBBY)
	if LOBBY.PA.surJouer and LOBBY.PA.surJouer(joueur, pret) then return end
```

### A6 — nombre de bots du match (demarrerMatch, ~l. 6073)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
	local nbBots = math.max(0, CONFIG.REMPLIR_AVEC_BOTS - #prets)
```
NOUVEAU :
```lua
	-- (2026-12-18, FIN DE PARTIE) les joueurs occupés au départ (ils suivent dès qu'ils ont fini) comptent déjà
	local nbBots = math.max(0, CONFIG.REMPLIR_AVEC_BOTS - #prets - ((LOBBY.PA.nbDifferes and LOBBY.PA.nbDifferes()) or 0))
```

### A7 — les MÊMES bots que ceux du lobby (demarrerMatch, ~l. 6080)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
		local id = creerIdentiteBot(i, pris, avatarsPris)
```
NOUVEAU :
```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique : les MÊMES bots que ceux qui se promenaient au lobby
		local okId, id = false, nil
		if LOBBY.PA.identiteBot then okId, id = pcall(LOBBY.PA.identiteBot, i, pris, avatarsPris) end
		if not okId or type(id) ~= "table" then id = creerIdentiteBot(i, pris, avatarsPris) end
```

### A8 — classement gardé pour la cinématique + podium sans bots (finirMatch, ~l. 6111)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
	if LOBBY.P.finMatch then task.spawn(LOBBY.P.finMatch, liste, scores, manche.carte and manche.carte.nom or "") end
```
NOUVEAU :
```lua
	-- (2026-12-18, FIN DE PARTIE) classement gardé pour la cinématique de fin (PartieAuto.finDeMatch) ; le podium du lobby ne
	-- montre plus que les VRAIS joueurs (les bots se promènent au lobby : on ne verrait pas deux fois le même)
	manche.classement = liste
	if LOBBY.P.finMatch then task.spawn(LOBBY.P.finMatch, (LOBBY.PA.sansBots and LOBBY.PA.sansBots(liste)) or liste, scores, manche.carte and manche.carte.nom or "") end
```

### A9 — boucle des parties : plus besoin de PLAY en partie automatique (~l. 6175)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
		-- attente : il faut des joueurs qui ont cliqué sur JOUER
		while #joueursPrets() < minimumPrets() do
			if manche.etat ~= "Attente" then definirEtat("Attente") end
			task.wait(0.5)
		end
```
NOUVEAU :
```lua
		-- (2026-12-18, FIN DE PARTIE) PARTIE AUTOMATIQUE (module PartieAuto) : plus de bouton PLAY à attendre, il suffit d'un
		-- joueur vraiment chargé (Player.Presence) ; serveur classé ou module absent : comme avant
		local auto = LOBBY.PA.actif ~= nil and LOBBY.PA.actif() == true
		-- attente : il faut des joueurs qui ont cliqué sur JOUER
		while not auto and #joueursPrets() < minimumPrets() do
			if manche.etat ~= "Attente" then definirEtat("Attente") end
			task.wait(0.5)
			auto = LOBBY.PA.actif ~= nil and LOBBY.PA.actif() == true
		end
		if auto then
			local okA, errA = pcall(LOBBY.PA.attendreJoueurs)
			if not okA then warn("[SIX SHOTS] PartieAuto.attendreJoueurs : " .. tostring(errA)) task.wait(1) end
		end
```

### A10 — boucle des parties : le temps au lobby (compte à rebours + vote) (~l. 6207)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
		publierVotes()
		definirEtat("Vote", CONFIG.DUREE_VOTE)
		local fin = os.clock() + CONFIG.DUREE_VOTE
		local assez = true
		while os.clock() < fin do
			task.wait(0.25)
			if #joueursPrets() < minimumPrets() then assez = false break end
			if manche.choixAdmin then break end -- (2026-12-10) un admin a choisi la map : on y va tout de suite
		end
```
NOUVEAU :
```lua
		publierVotes()
		local assez = true
		if auto then
			-- (2026-12-18, FIN DE PARTIE) compte à rebours au lobby + vote, PLAY NOW, joueurs occupés ; rend la main au départ
			-- (ceux qui partent ont Pret = true) ou false s'il n'y a plus personne
			local okL, r = pcall(LOBBY.PA.phaseLobby)
			if not okL then warn("[SIX SHOTS] PartieAuto.phaseLobby : " .. tostring(r)) task.wait(1) end
			assez = okL and r == true
		else
			definirEtat("Vote", CONFIG.DUREE_VOTE)
			local fin = os.clock() + CONFIG.DUREE_VOTE
			while os.clock() < fin do
				task.wait(0.25)
				if #joueursPrets() < minimumPrets() then assez = false break end
				if manche.choixAdmin then break end -- (2026-12-10) un admin a choisi la map : on y va tout de suite
			end
		end
```

### A11 — boucle des parties : cinématique de fin AVANT le retour au lobby (~l. 6237)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
			manche.verrou = nil
			task.wait(CONFIG.DUREE_FIN)
			retourMenu()
			LOBBY.CL.apresFin() -- (2026-12-11, mission LOBBY) duel classé fini : retour au jeu normal
```
NOUVEAU :
```lua
			manche.verrou = nil
			-- (2026-12-18, FIN DE PARTIE) cinématique de fin (ServerScriptService.CinematiqueFinServeur) AVANT le retour au lobby :
			-- les persos restent en place jusqu'à sa fin ; sans elle (ou sans PartieAuto) : l'écran de fin de DUREE_FIN s, comme avant
			local okF = LOBBY.PA.finDeMatch ~= nil and pcall(LOBBY.PA.finDeMatch, manche)
			if not okF then task.wait(CONFIG.DUREE_FIN) end
			retourMenu()
			if LOBBY.PA.retourLobby then pcall(LOBBY.PA.retourLobby) end -- (2026-12-18) plus personne d'inscrit, les bots reviennent
			LOBBY.CL.apresFin() -- (2026-12-11, mission LOBBY) duel classé fini : retour au jeu normal
```

### A12 — mort juste avant la fin : pas de réapparition pendant la cinématique (surJoueur, ~l. 6283)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
				if not joueur.Parent or joueur.Character ~= perso then return end
				if joueur:GetAttribute("EnArene") then
```
NOUVEAU :
```lua
				if not joueur.Parent or joueur.Character ~= perso then return end
				-- (2026-12-18, FIN DE PARTIE) mort juste avant la fin : il reste là pendant la cinématique ; retourMenu le ramène au lobby
				if manche.etat == "Fin" and joueur:GetAttribute("EnArene") then return end
				if joueur:GetAttribute("EnArene") then
```

### A13 — panneau admin « START NOW » pendant l'attente, en partie automatique (~l. 6336)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
				elseif manche.etat == "Attente" then
					if #joueursPrets() < minimumPrets() and joueur.Parent and not joueur:GetAttribute("Pret") then
```
NOUVEAU :
```lua
				elseif manche.etat == "Attente" and LOBBY.PA.actif and LOBBY.PA.actif() then
					-- (2026-12-18, FIN DE PARTIE) partie automatique : personne à inscrire, le prochain départ se fait tout de suite
					manche.sansVote = true
					return true, "Match starts now (no vote)"
				elseif manche.etat == "Attente" then
					if #joueursPrets() < minimumPrets() and joueur.Parent and not joueur:GetAttribute("Pret") then
```

### A14 — brancher le module (bloc des modules du lobby, après LobbyMonde.init et AdminLobby.init, ~l. 6363)
Fichier : `src/ServerScriptService/ArenaServer.server.lua`
ANCRE :
```lua
	-- l'ancien sol de la zone d'attente (sous le menu) n'a plus lieu d'être si le lobby est là (le SpawnLocation reste)
```
NOUVEAU :
```lua
	-- (2026-12-18, FIN DE PARTIE) partie automatique + bots au lobby (après LobbyMonde.init : le lobby est dans le monde).
	-- PartieAuto.init attrape ses propres erreurs (en erreur : l'ancien déroulé PLAY + vote). Pas de nouvelle locale.
	if LOBBY.PA.init then
		LOBBY.PA.init({
			CONFIG = CONFIG, R = R, dossierRemotes = dossierRemotes, manche = manche, dossierBots = dossierBots,
			classe = LOBBY.CL, monde = LOBBY.M,
			scores = function() return scores end, combattants = function() return combattants end,
			creerIdentiteBot = creerIdentiteBot, faireApparaitre = faireApparaitre, joueursPrets = joueursPrets,
			definirEtat = definirEtat, minimumPrets = minimumPrets,
		})
	end
	-- l'ancien sol de la zone d'attente (sous le menu) n'a plus lieu d'être si le lobby est là (le SpawnLocation reste)
```

---------------------------------------------------------------------------------------------------------------------

## HUD du lobby (`src/StarterPlayerScripts/ClientLobby/Hud.lua`, Studio : StarterPlayerScripts.ClientLobby.Hud)

### H1 — couleur « READY » grisé
Fichier : `src/StarterPlayerScripts/ClientLobby/Hud.lua`
ANCRE :
```lua
			U.jouer.BackgroundColor3 = (mode == "annuler") and T.rouge or (mode == "duel") and T.violet or T.vertHaut
```
NOUVEAU :
```lua
			-- (2026-12-18, FIN DE PARTIE) « pret » = READY grisé (partie automatique : on part tout seul)
			U.jouer.BackgroundColor3 = (mode == "annuler") and T.rouge or (mode == "duel") and T.violet or (mode == "pret") and T.grisBouton or T.vertHaut
```

### H2 — bouton PLAY + statut en partie automatique
Fichier : `src/StarterPlayerScripts/ClientLobby/Hud.lua`
ANCRE :
```lua
			if serveurClasse then
				majJouer("duel", "RANKED DUEL")
				statut = (etat == "Match") and "Duel live!" or "Waiting for your opponent..."
```
NOUVEAU :
```lua
			if serveurClasse then
				majJouer("duel", "RANKED DUEL")
				statut = (etat == "Match") and "Duel live!" or "Waiting for your opponent..."
			elseif ReplicatedStorage:GetAttribute("PartieAuto") == true and etat ~= "Match" then
				-- (2026-12-18, FIN DE PARTIE) PARTIE AUTOMATIQUE : le match part tout seul à la fin du compte à rebours.
				-- PLAY NOW = « je suis prêt » (tout le monde prêt : départ dans 5 s), puis READY grisé
				if etat == "Vote" and joueur:GetAttribute("PartirVite") ~= true then
					majJouer("jouer", "PLAY NOW")
				else
					majJouer("pret", "READY")
				end
				if etat == "Vote" then
					statut = (ReplicatedStorage:GetAttribute("DepartRetenu") == true) and "Waiting for players..." or ("Next match in " .. mmss)
				else
					statut = "Next match starts soon..."
				end
```

### H3 — le clic sur PLAY en partie automatique
Fichier : `src/StarterPlayerScripts/ClientLobby/Hud.lua`
ANCRE :
```lua
	function M.jouer(veut)
		if ReplicatedStorage:GetAttribute("ServeurClasse") then return end
```
NOUVEAU :
```lua
	function M.jouer(veut)
		if ReplicatedStorage:GetAttribute("ServeurClasse") then return end
		-- (2026-12-18, FIN DE PARTIE) partie automatique, hors match : seul PLAY NOW (pendant le compte à rebours) sert
		if ReplicatedStorage:GetAttribute("PartieAuto") == true and ReplicatedStorage:GetAttribute("Etat") ~= "Match" then
			if ReplicatedStorage:GetAttribute("Etat") == "Vote" and joueur:GetAttribute("PartirVite") ~= true then remJouer:FireServer(true) end
			return
		end
```

### H4 — portail fermé : le bon message en partie automatique
Fichier : `src/StarterPlayerScripts/ClientLobby/Hud.lua`
ANCRE :
```lua
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		if joueur:GetAttribute("Pret") == true then
```
NOUVEAU :
```lua
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		-- (2026-12-18, FIN DE PARTIE) partie automatique : le match part tout seul, le portail s'ouvre à ce moment-là
		if ReplicatedStorage:GetAttribute("PartieAuto") == true then
			ctx.toast(etat == "Vote" and "Vote for the map! The portal opens when the match starts." or "Next match starts soon...", true)
			return
		end
		if joueur:GetAttribute("Pret") == true then
```

---------------------------------------------------------------------------------------------------------------------

## Écran du portail (`src/StarterPlayerScripts/ClientLobby/Zones.lua`)

### Z1 — plus de « PRESS PLAY » sur l'écran du portail en partie automatique (majEcran, ~l. 1305)
Fichier : `src/StarterPlayerScripts/ClientLobby/Zones.lua`
ANCRE :
```lua
	local coul = THEMES[theme]
	if e.theme ~= nil and e.theme ~= theme then e.popT = os.clock() end
```
NOUVEAU :
```lua
	-- (2026-12-18, FIN DE PARTIE) partie automatique : plus de « PRESS PLAY » (le match part tout seul à la fin du compte à rebours)
	if ReplicatedStorage:GetAttribute("PartieAuto") == true and ReplicatedStorage:GetAttribute("ServeurClasse") ~= true and etat ~= "Match" then
		if etat == "Vote" then
			titre = "NEXT MATCH"
			if ReplicatedStorage:GetAttribute("DepartRetenu") == true then
				ligne, chrono = "Waiting for players...", ""
			else
				ligne = "Vote for the map!"
			end
		elseif etat == "Fin" then
			titre, ligne = "NEXT MATCH SOON", "Next match starts soon..."
		else
			titre, ligne, chrono = "GET READY!", "Next match starts soon...", ""
		end
	end
	local coul = THEMES[theme]
	if e.theme ~= nil and e.theme ~= theme then e.popT = os.clock() end
```

---------------------------------------------------------------------------------------------------------------------

## Vote des maps (`src/StarterPlayerScripts/ArenaMenu.client.lua`, Studio : StarterPlayerScripts.« ClientMenu »)

### M1 — le vote visible pour tout le monde au lobby en partie automatique (~l. 2170)
Fichier : `src/StarterPlayerScripts/ArenaMenu.client.lua`
ANCRE :
```lua
		U.vote.Visible = (etat == "Vote") and not enArene and (pret or not modeLobby())
```
NOUVEAU :
```lua
		-- (2026-12-18, FIN DE PARTIE) partie automatique : tout le monde au lobby vote (le match part tout seul)
		U.vote.Visible = (etat == "Vote") and not enArene and (pret or not modeLobby() or ReplicatedStorage:GetAttribute("PartieAuto") == true)
```

### M2 — chrono du vote pendant un départ retenu (~l. 2186)
Fichier : `src/StarterPlayerScripts/ArenaMenu.client.lua`
ANCRE :
```lua
			U.voteChrono.Text = mmss
```
NOUVEAU :
```lua
			U.voteChrono.Text = (ReplicatedStorage:GetAttribute("DepartRetenu") == true) and "..." or mmss -- (2026-12-18) départ retenu
```

---------------------------------------------------------------------------------------------------------------------

## Liste des modules du lobby (`src/StarterPlayerScripts/ClientLobby.client.lua`)

### C1 — charger ClientLobby/PartieAuto (en DERNIER : il lit Ouverture et ChoixDepart)
Fichier : `src/StarterPlayerScripts/ClientLobby.client.lua`
ANCRE :
```lua
"Glisse", "TitreVIP", "CameraLobby" }
```
NOUVEAU :
```lua
"Glisse", "TitreVIP", "CameraLobby", "PartieAuto" }
```
(Si la liste a encore changé : ajouter `"PartieAuto"` à la FIN de la table ORDRE. Le commentaire de la ligne peut recevoir
« ; (2026-12-18) PartieAuto (compte à rebours, joueur occupé) ».)

---------------------------------------------------------------------------------------------------------------------

## Glissade du lobby (`src/StarterPlayerScripts/ClientLobby/Glisse.lua`) — recommandé

### G1 — les rayons de la glissade ignorent aussi les bots du lobby (sinon « bonk » contre un bot qu'on traverse)
Fichier : `src/StarterPlayerScripts/ClientLobby/Glisse.lua`
ANCRE :
```lua
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then table.insert(liste, bots) end
```
NOUVEAU :
```lua
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then table.insert(liste, bots) end
	-- (2026-12-18, FIN DE PARTIE) les bots qui se promènent au lobby (on les traverse : pas de « bonk » contre eux)
	if workspace:FindFirstChild("LobbyBots") then table.insert(liste, workspace.LobbyBots) end
```

---------------------------------------------------------------------------------------------------------------------

## Chat des bots — FACULTATIF (les bots du lobby répondent aussi à « hi » / « gg », avec la bulle)

### B1 — ChatBots : suivre les bots du lobby
Fichier : `src/ServerScriptService/ChatBots.server.lua`
ANCRE :
```lua
	for _, m in ipairs(dossier:GetChildren()) do noterBot(m) end
end)
```
NOUVEAU :
```lua
	for _, m in ipairs(dossier:GetChildren()) do noterBot(m) end
end)
-- (2026-12-18, FIN DE PARTIE) partie automatique : les bots qui se promènent au lobby (mêmes pseudos que ceux du match
-- suivant) répondent aussi à « hi » / « gg »
local function noterBotsLobby()
	local lb = workspace:FindFirstChild("LobbyBots")
	if lb then
		for _, m in ipairs(lb:GetChildren()) do noterBot(m) end
	end
end
task.spawn(function()
	local lb = workspace:WaitForChild("LobbyBots", 120)
	if not lb then return end
	lb.ChildAdded:Connect(function(m)
		task.defer(function() if m.Parent then noterBot(m) end end)
	end)
	noterBotsLobby()
end)
```

### B2 — ChatBots : ne pas les oublier entre deux parties
Fichier : `src/ServerScriptService/ChatBots.server.lua`
ANCRE :
```lua
		botsDuMatch = {}
		etatBots = {}
	elseif e == "Match" then
```
NOUVEAU :
```lua
		botsDuMatch = {}
		etatBots = {}
		noterBotsLobby() -- (2026-12-18) les bots du lobby
	elseif e == "Match" then
```

### B3 — ClientChatBots : la bulle au-dessus d'un bot du lobby
Fichier : `src/StarterPlayerScripts/ClientChatBots.client.lua`
ANCRE :
```lua
	local bots = workspace:FindFirstChild("ArenaBots")
	local modele = bots and bots:FindFirstChild(nom)
```
NOUVEAU :
```lua
	local bots = workspace:FindFirstChild("ArenaBots")
	local modele = bots and bots:FindFirstChild(nom)
	-- (2026-12-18, FIN DE PARTIE) ou au lobby (partie automatique : les bots s'y promènent)
	if not modele and workspace:FindFirstChild("LobbyBots") then modele = workspace.LobbyBots:FindFirstChild(nom) end
```
