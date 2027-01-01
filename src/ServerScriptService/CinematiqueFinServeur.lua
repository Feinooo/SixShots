--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : LE SERVEUR (ModuleScript ServerScriptService.« CinematiqueFinServeur »).
	2026-12-18, mission FIN DE PARTIE (docs/fin_de_partie/cinematique/). Enfant : ModuleScript « CinematiqueLieu ».
	Chargé au démarrage par le Script ServerScriptService.« CinematiqueFinDemarrage » (il prépare les lieux en fond).

	Demande du user : à la fin d'une partie, la caméra sur les deux premiers, qui se font un check parfait, leurs stats
	au-dessus de la tête et celles des autres à côté, sur la map où ils viennent de jouer.

	Appelé par ServerScriptService.PartieAuto (agent « partie_auto », voir docs/fin_de_partie/partie_auto/INTERFACE_FIN.md),
	juste après finirMatch() et AVANT retourMenu() :
	    local duree = CinematiqueFinServeur.jouer(infos)   -- 0 = rien à jouer (l'écran de fin habituel s'affiche)
	    CinematiqueFinServeur.attendreFin(duree)           -- rend la main à la fin de la scène, ou quand tous ont passé
	infos = { carte = Folder de la map, nomCarte, idCarte, origine, demi, spawns,
	          classement = { { place, nom, estBot, joueur, userId, bot, modeleBase, kills, morts, meilleureSerie }... },
	          personnages = { [nom] = Model }, egalite = "morts" | "premier" | nil, duel }

	Ce que fait jouer() :
	  1. spectateurs = joueurs dans l'arène (attribut EnArene) ; attribut joueur « CinematiqueFin » = "prep" puis "oui"
	     (l'écran de fin d'ArenaJeu s'efface devant la cinématique, voir PATCH.md) ;
	  2. lieu = un des meilleurs endroits de la map (CinematiqueLieu, calculés au démarrage), revérifié par le moteur ;
	  3. acteurs = copies PROPRES des deux premiers : perso vivant cloné, sinon avatar refait depuis sa description
	     (mort, ragdoll, finisher), sinon depuis son userId (parti), bot = son modèle propre (modeleBase) ; sans arme,
	     sans script, sans effet ; rangées dans ReplicatedStorage.CinematiqueFin.Acteurs (chaque client les copie et les
	     anime chez lui : aucune physique, aucun réseau pendant la scène) ;
	  4. « debut » à chaque spectateur : heure serveur du début, lieu, acteurs, stats de tous.
	Durée : ~0,4 s de préparation (2,5 s au pire) + 7,2 s de scène + 0,45 s de fondu.
	Remotes (créés ici) : ReplicatedStorage.CinematiqueFin (Folder) > Evenement (RemoteEvent), Acteurs (Folder).
	  serveur -> client : ("intro", {carte}) ("debut", donnees) ("passes", {n, total}) ("fin", {id})
	  client -> serveur : ("passer")
	Attributs : ReplicatedStorage.CinematiqueFinActive = true (module installé) ; joueur.CinematiqueFin = "prep"/"oui".
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Lieu = require(script:WaitForChild("CinematiqueLieu"))
local Choreo = require(ReplicatedStorage:WaitForChild("CinematiqueChoregraphie"))

local C = {}

local REGLAGES = {
	PREPARATION_MAX = 2.5,  -- s au plus pour refaire un avatar depuis sa description (sinon avatar par défaut)
	MARGE_DEBUT = 0.35,     -- s entre l'envoi de « debut » et le début de la scène (le temps que le message arrive)
	FONDU_SORTIE = 0.45,    -- s du fondu au noir de la fin (client)
	SECURITE = 4,           -- attendreFin rend la main au plus tard à duree + SECURITE
	ATTENTE_CARTES = 12,    -- s après le démarrage avant de chercher les lieux des maps (en tâche de fond)
	ESSAIS_LIEU = 12,       -- lieux essayés au plus si le choisi est occupé au moment de la fin
}
C.REGLAGES = REGLAGES

---------------------------------------------------------------------------
-- REMOTES
---------------------------------------------------------------------------
local dossierRS = ReplicatedStorage:FindFirstChild("CinematiqueFin")
if not dossierRS then
	dossierRS = Instance.new("Folder")
	dossierRS.Name = "CinematiqueFin"
end
local evenement = dossierRS:FindFirstChild("Evenement") or Instance.new("RemoteEvent")
evenement.Name = "Evenement"
evenement.Parent = dossierRS
local acteursRS = dossierRS:FindFirstChild("Acteurs") or Instance.new("Folder")
acteursRS.Name = "Acteurs"
acteursRS.Parent = dossierRS
dossierRS.Parent = ReplicatedStorage
ReplicatedStorage:SetAttribute("CinematiqueFinActive", true)

---------------------------------------------------------------------------
-- LIEUX : calculés une fois par map (cache), en tâche de fond
---------------------------------------------------------------------------
local cache = {} -- [dossier de la map] = { pret, liste, idx, zone }

local function pauseDouce() task.wait() end

local function preparerCarte(dossier, pause)
	local c = cache[dossier]
	if c then
		local t0 = os.clock()
		while not c.pret and os.clock() - t0 < 10 do task.wait(0.1) end
		return c.pret and c or nil
	end
	c = { pret = false, liste = {} }
	cache[dossier] = c
	local t0 = os.clock()
	local ok, err = pcall(function()
		c.idx = Lieu.indexer(dossier)
		c.zone = Lieu.zone(dossier)
		c.liste = Lieu.chercher(c.idx, c.zone, pause)
	end)
	if not ok then
		warn("[CinematiqueFin] lieux de " .. dossier.Name .. " : " .. tostring(err))
		c.liste = {}
	end
	c.pret = true
	print(string.format("[CinematiqueFin] %s : %d lieux possibles (%.1f s)", dossier.Name, #c.liste, os.clock() - t0))
	return c
end

function C.demarrer()
	if C._demarre then return end
	C._demarre = true
	task.spawn(function()
		local racine = workspace:WaitForChild("ArenaCartes", 120)
		if not racine then return end
		task.wait(REGLAGES.ATTENTE_CARTES)
		for _, d in ipairs(racine:GetChildren()) do
			if (d:IsA("Folder") or d:IsA("Model")) and not cache[d] then
				preparerCarte(d, pauseDouce)
				task.wait(0.5)
			end
		end
	end)
end

-- le lieu est-il encore libre (barils, objets du match...) ? vérifié par le moteur, persos exclus
local function libreMaintenant(cf)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclus = {}
	for _, j in ipairs(Players:GetPlayers()) do
		if j.Character then table.insert(exclus, j.Character) end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then table.insert(exclus, bots) end
	params.FilterDescendantsInstances = exclus
	local S = Lieu.SCENE
	local ok, pieces = pcall(function()
		return workspace:GetPartBoundsInBox(cf * CFrame.new(0, S.PIED + S.HAUT / 2, 0),
			Vector3.new(S.DEMI_X * 2, S.HAUT, S.DEMI_Z * 2), params)
	end)
	if not ok then return true end
	for _, p in ipairs(pieces) do
		if p.Name ~= "MurInvisible" and (p.CanCollide or p.Transparency < 0.6) then return false end
	end
	return true
end

local function choisirLieu(dossier)
	if not dossier then return nil end
	local c = cache[dossier]
	if not (c and c.pret) then c = preparerCarte(dossier, pauseDouce) end
	if not c or #c.liste == 0 then return nil end
	local essais = { Lieu.choisir(c.liste) }
	for i = 1, math.min(#c.liste, REGLAGES.ESSAIS_LIEU) do table.insert(essais, c.liste[i]) end
	for _, l in ipairs(essais) do
		if l and l.cf and libreMaintenant(l.cf) then return l end
	end
	return nil
end

-- dossier de la map à partir des infos (Folder, Model, ou nom / id)
local function dossierDe(infos)
	local carte = infos.carte
	if typeof(carte) == "Instance" then return carte end
	if type(carte) == "table" and typeof(carte.dossier) == "Instance" then return carte.dossier end
	local racine = workspace:FindFirstChild("ArenaCartes")
	if not racine then return nil end
	for _, nom in ipairs({ infos.idCarte, infos.nomCarte, type(carte) == "string" and carte or nil }) do
		if type(nom) == "string" then
			local d = racine:FindFirstChild(nom)
			if d then return d end
			for _, x in ipairs(racine:GetChildren()) do
				if string.lower(x.Name) == string.lower(nom) then return x end
			end
		end
	end
	return nil
end

---------------------------------------------------------------------------
-- ACTEURS : copies propres des avatars
---------------------------------------------------------------------------
local EFFETS = { "ParticleEmitter", "Fire", "Smoke", "Sparkles", "Trail", "Beam", "Light" }

local function aDetruire(d)
	if d:IsA("LuaSourceContainer") or d:IsA("BackpackItem") or d:IsA("ForceField") or d:IsA("Sound")
		or d:IsA("LayerCollector") or d:IsA("Highlight") or d:IsA("ProximityPrompt") or d:IsA("ClickDetector")
		or d:IsA("BodyMover") or d:IsA("Animator") or d:IsA("NoCollisionConstraint") or d:IsA("Explosion") then
		return true
	end
	if d:IsA("Constraint") and not (d:IsA("AnimationConstraint") or d:IsA("RigidConstraint")) then return true end
	if d:IsA("Attachment") and d.Name == "ArenaVisee" then return true end
	if d:FindFirstAncestorWhichIsA("Accoutrement") == nil then
		for _, classe in ipairs(EFFETS) do
			if d:IsA(classe) then return true end
		end
	end
	return false
end

-- enlève tout ce qui n'est pas l'avatar ; parties sans collision ; racine ancrée ; articulations actives
local function nettoyer(m)
	for _, d in ipairs(m:GetDescendants()) do
		if d.Parent and aDetruire(d) then d:Destroy() end
	end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			d.Massless = true
		elseif d:IsA("AnimationConstraint") then
			d.Enabled = true
			pcall(function() d.IsKinematic = true end)
			d.Transform = CFrame.identity
		elseif d:IsA("Motor6D") then
			d.Enabled = true
			d.Transform = CFrame.identity
		end
	end
	local hrp = m:FindFirstChild("HumanoidRootPart")
	if hrp then
		hrp.Anchored = true
		hrp.Transparency = 1
		m.PrimaryPart = hrp
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.NameDisplayDistance = 0
		hum.HealthDisplayDistance = 0
		hum.BreakJointsOnDeath = false
		pcall(function() hum.Health = hum.MaxHealth end)
		pcall(function() hum.EvaluateStateMachine = false end)
	end
	m.Archivable = true
	return m
end

local function valide(m)
	if m and Choreo.rig(m) then return m end
	if m then m:Destroy() end
	return nil
end

-- perso VIVANT d'un joueur : copie directe (l'avatar exact, vêtements superposés compris)
local function copierPerso(perso)
	if typeof(perso) ~= "Instance" or not perso.Parent then return nil end
	local hum = perso:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 or hum.RigType ~= Enum.HumanoidRigType.R15 then return nil end
	local hrp = perso:FindFirstChild("HumanoidRootPart")
	if not hrp or hrp.Anchored then return nil end -- figé (finisher) : on refait l'avatar proprement
	local archi = perso.Archivable
	perso.Archivable = true
	local ok, copie = pcall(function() return perso:Clone() end)
	perso.Archivable = archi
	if not ok or not copie then return nil end
	return valide(nettoyer(copie))
end

local function depuisDescription(desc)
	if not desc then return nil end
	local ok, m = pcall(function()
		return Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R15)
	end)
	if not ok or not m then
		ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15) end)
	end
	if not ok or not m then return nil end
	return valide(nettoyer(m))
end

local function descriptionDuPerso(perso)
	local hum = typeof(perso) == "Instance" and perso:FindFirstChildOfClass("Humanoid")
	if not hum then return nil end
	local ok, d = pcall(function() return hum:GetAppliedDescription() end)
	return ok and d or nil
end

local function parDefaut()
	return depuisDescription(Instance.new("HumanoidDescription"))
end

-- fabrique les acteurs (1 ou 2) : rapide si possible, sinon en parallèle avec une limite de temps
local function fabriquerActeurs(liste, infos)
	local res, fini = {}, {}
	local ferme = false
	for i, e in ipairs(liste) do
		local perso = infos.personnages and infos.personnages[e.nom]
		if not perso and e.joueur then perso = e.joueur.Character end
		if not perso and typeof(e.bot) == "Instance" then perso = e.bot end
		local m
		if e.estBot and typeof(e.modeleBase) == "Instance" then
			local ok, c = pcall(function() return e.modeleBase:Clone() end)
			m = ok and c and valide(nettoyer(c)) or nil
		elseif not e.estBot then
			m = copierPerso(perso)
		end
		if m then
			res[i], fini[i] = m, true
		else
			-- mort, figé, parti, bot sans modèle : avatar refait (la description est lue TOUT DE SUITE, le perso peut
			-- disparaître ensuite)
			local desc = descriptionDuPerso(perso)
			task.spawn(function()
				if not desc and type(e.userId) == "number" and e.userId > 0 then
					local ok, d = pcall(function() return Players:GetHumanoidDescriptionFromUserIdAsync(e.userId) end)
					desc = ok and d or nil
				end
				local fait = depuisDescription(desc)
				if ferme then
					if fait then fait:Destroy() end
					return
				end
				res[i], fini[i] = fait, true
			end)
		end
	end
	local t0 = os.clock()
	while os.clock() - t0 < REGLAGES.PREPARATION_MAX do
		local tous = true
		for i = 1, #liste do
			if not fini[i] then tous = false end
		end
		if tous then break end
		task.wait(0.05)
	end
	ferme = true
	for i = 1, #liste do
		if not res[i] then res[i] = parDefaut() end
	end
	return res
end

---------------------------------------------------------------------------
-- LA SCÈNE
---------------------------------------------------------------------------
local courant = nil
local numero = 0

local function compter(e)
	local n, total = 0, 0
	for j in pairs(e.spect) do
		if j.Parent == Players then
			total += 1
			if e.passes[j] then n += 1 end
		end
	end
	return n, total
end

local function envoyer(e, ...)
	for j in pairs(e.spect) do
		if j.Parent == Players then evenement:FireClient(j, ...) end
	end
end

local function terminer(e)
	if not e or not e.actif then return end
	e.actif = false
	envoyer(e, "fin", { id = e.id })
	if courant == e then courant = nil end
	task.delay(3, function()
		for _, m in ipairs(e.modeles) do
			if m.Parent then m:Destroy() end
		end
		for j in pairs(e.spect) do
			if j.Parent == Players then j:SetAttribute("CinematiqueFin", nil) end
		end
	end)
end

local function ligne(e, i)
	return {
		nom = tostring(e.nom or "?"),
		place = tonumber(e.place) or i,
		kills = tonumber(e.kills) or 0,
		morts = tonumber(e.morts) or 0,
		serie = tonumber(e.meilleureSerie) or 0,
		bot = e.estBot == true,
		userId = (not e.estBot) and tonumber(e.userId) or nil,
	}
end

function C.jouer(infos)
	if courant then terminer(courant) end
	if type(infos) ~= "table" or type(infos.classement) ~= "table" or #infos.classement == 0 then return 0 end
	-- 1. spectateurs : les joueurs de la partie (ceux restés au lobby ne sont pas dérangés)
	local spect, nb = {}, 0
	for _, j in ipairs(Players:GetPlayers()) do
		if j:GetAttribute("EnArene") then
			spect[j] = true
			nb += 1
			j:SetAttribute("CinematiqueFin", "prep")
		end
	end
	if nb == 0 then return 0 end
	local function abandon(raison)
		warn("[CinematiqueFin] pas de cinématique : " .. raison)
		for j in pairs(spect) do
			if j.Parent == Players then j:SetAttribute("CinematiqueFin", nil) end
		end
		return 0
	end
	-- 2. le lieu
	local dossier = dossierDe(infos)
	local okL, lieu = pcall(choisirLieu, dossier)
	if not okL or not lieu then return abandon("aucun lieu libre sur " .. tostring(dossier and dossier.Name)) end
	numero += 1
	local e = { id = numero, actif = true, spect = spect, passes = {}, modeles = {} }
	courant = e
	for j in pairs(spect) do
		j:SetAttribute("CinematiqueFin", "oui")
		task.spawn(function()
			pcall(function() j:RequestStreamAroundAsync(lieu.cf.Position, 3) end)
		end)
	end
	envoyer(e, "intro", { carte = tostring(infos.nomCarte or (dossier and dossier.Name) or "") })
	-- 3. les acteurs (le 1er et le 2e)
	local deux = {}
	for i = 1, math.min(2, #infos.classement) do deux[i] = infos.classement[i] end
	local modeles = fabriquerActeurs(deux, infos)
	local acteurs = {}
	for i, e2 in ipairs(deux) do
		local m = modeles[i]
		if m then
			m.Name = "Acteur" .. i .. "_" .. e.id
			m.Parent = acteursRS
			table.insert(e.modeles, m)
			local l = ligne(e2, i)
			l.modele = m
			l.nomModele = m.Name
			table.insert(acteurs, l)
		end
	end
	if #acteurs == 0 then
		courant = nil
		e.actif = false
		envoyer(e, "fin", { id = e.id })
		return abandon("aucun avatar")
	end
	local autres = {}
	for i = 3, #infos.classement do
		table.insert(autres, ligne(infos.classement[i], i))
	end
	-- 4. c'est parti
	local maintenant = workspace:GetServerTimeNow()
	local t0 = maintenant + REGLAGES.MARGE_DEBUT
	e.fin = t0 + Choreo.duree(#acteurs) + REGLAGES.FONDU_SORTIE -- (2027-01-01 : à deux, le long check en plus)
	local _, total = compter(e)
	envoyer(e, "debut", {
		id = e.id,
		t0 = t0,
		fin = e.fin,
		lieu = lieu.cf,
		cam = lieu.mesures and lieu.mesures.cam or 15,
		carte = tostring(infos.nomCarte or (dossier and dossier.Name) or ""),
		egalite = infos.egalite,          -- "morts" | "premier" | nil : égalité de kills en tête
		acteurs = acteurs,
		autres = autres,
		spectateurs = total,
	})
	local duree = e.fin - workspace:GetServerTimeNow()
	-- garde-fou si attendreFin n'est jamais appelé
	task.delay(duree + REGLAGES.SECURITE + 2, function() terminer(e) end)
	return duree
end

function C.attendreFin(duree)
	local e = courant
	if not e or not e.actif then return end
	local limite = os.clock() + math.max(0, tonumber(duree) or 0) + REGLAGES.SECURITE
	local passe = false
	while e.actif and os.clock() < limite do
		if workspace:GetServerTimeNow() >= e.fin then break end
		local n, total = compter(e)
		if total == 0 or n >= total then
			passe = true
			break
		end
		task.wait(0.05)
	end
	terminer(e)
	if passe then task.wait(0.35) end -- le fondu au noir des clients avant le retour au lobby
end

-- SKIP : chaque spectateur vote ; la scène s'arrête quand tous ont passé
evenement.OnServerEvent:Connect(function(j, quoi)
	local e = courant
	if quoi ~= "passer" or not e or not e.actif or not e.spect[j] or e.passes[j] then return end
	e.passes[j] = true
	local n, total = compter(e)
	envoyer(e, "passes", { n = n, total = total })
end)

Players.PlayerRemoving:Connect(function(j)
	local e = courant
	if e and e.actif and e.spect[j] then
		e.spect[j] = nil
		local n, total = compter(e)
		envoyer(e, "passes", { n = n, total = total })
	end
end)

return C
