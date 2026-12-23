--[[
	SIX SHOTS — ENTRÉE DANS UN MATCH (ModuleScript « EntreeMatch » dans ServerScriptService) — 2026-12-23
	Demande du user : « quand on rejoint une game, que la map soit bien chargée avant et que les bots ne saccadent pas ».

	POURQUOI : les maps sont à plus de 3 000 studs du lobby (streaming) : au lobby, le joueur n'en a RIEN. Avant, il était placé
	dans l'arène tout de suite et tout arrivait pendant ses 3 premières secondes de jeu (pièces, fichiers, bots) : images
	figées jusqu'à 0,1 s et bots 3 fois plus saccadés (mesuré : docs/entree_match/MESURES.md).

	CE QUE FAIT CE MODULE (branché dans ArenaServer.faireApparaitre ; ArenaServer garde la main) :
	  1. PENDANT LE VOTE : dans les dernières secondes, la map en tête commence à charger chez ceux qui vont partir
	     (Player:AddReplicationFocus sur une pièce invisible au centre de la map).
	  2. À L'ENTRÉE : le joueur reste au lobby derrière l'écran de chargement (ArenaJeu, « ArenaTransition ») tant que son client
	     n'a pas dit « tout est là » (ReplicatedStorage.ChargementMap) ; seulement après, il est placé dans l'arène. Il ne peut
	     donc ni être tué ni tomber pendant le chargement. ATTENTE_MAX secondes au plus : jamais bloqué.
	  3. Le client ne peut que raccourcir ou allonger SA propre attente, jamais au-delà d'ATTENTE_MAX : rien à tricher.

	Attributs : ReplicatedStorage « CarteId » (posé par ArenaServer), dossier de la map « NbPieces » (pièces à recevoir),
	joueur « CartePrevue » (map qui charge chez lui) et « EntreeNo » (numéro de l'entrée, renvoyé par le client). Remote : ArenaRemotes.EntreePrete (client -> serveur : numéro).
	Module absent ou en erreur : LOBBY.EM = {} dans ArenaServer et l'entrée se fait comme avant.
]]

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local EM = {}

-- RÉGLAGES
EM.REGLAGES = {
	ATTENTE_MAX = 8,      -- (s) au plus derrière l'écran de chargement, même si la map n'est pas complète (petit téléphone)
	AVANCE_VOTE = 10,     -- (s) avant la fin du vote : la map en tête commence à charger
	GARDE_FOYER = 4,      -- (s) après l'entrée, on enlève le point de chargement (le perso est sur place, il suffit)
	PROTECTION_PLUS = 1.5, -- (s) de protection en plus à l'entrée : l'écran s'ouvre jusqu'à ~1,5 s après l'arrivée
}
local REG = EM.REGLAGES

local ctx = nil
local foyers = {}   -- [joueur] = map qui charge chez lui en plus de l'endroit où il est
local passages = {} -- [joueur] = { no, pret } : sa dernière apparition demandée
local numero = 0
local debutMatch = 0

-- nombre de pièces que le client doit recevoir (recompté à chaque fois : des barils ont pu sauter)
local function compter(carte)
	local n = 0
	for _, o in ipairs(carte.dossier:GetDescendants()) do
		if o:IsA("BasePart") then n += 1 end
	end
	carte.dossier:SetAttribute("NbPieces", n)
end

---------------------------------------------------------------------------
-- CHARGER UNE MAP CHEZ UN JOUEUR (carte = nil : plus aucune)
---------------------------------------------------------------------------
function EM.precharger(joueur, carte)
	local avant = foyers[joueur]
	if avant == carte then return end
	foyers[joueur] = carte
	if carte then compter(carte) end
	joueur:SetAttribute("CartePrevue", carte and carte.id or nil) -- (son client charge aussi les images : ChargementMap)
	if carte and carte.foyer then pcall(function() joueur:AddReplicationFocus(carte.foyer) end) end
	if avant and avant.foyer then pcall(function() joueur:RemoveReplicationFocus(avant.foyer) end) end
end

---------------------------------------------------------------------------
-- ENTRÉE (appelé par ArenaServer.faireApparaitre)
---------------------------------------------------------------------------
-- à CHAQUE apparition (match ou lobby) : une attente plus ancienne du même joueur est abandonnée
function EM.nouveau(joueur, carte)
	numero += 1
	local p = { no = numero, pret = false }
	passages[joueur] = p
	if carte then
		compter(carte)
		EM.precharger(joueur, carte)
		joueur:SetAttribute("EntreeNo", p.no) -- (avant EntreeArene : le client le lit en ouvrant l'écran)
	end
	return p
end
-- attend le client ; false = une autre apparition a été demandée entre-temps (celle-ci ne doit plus rien faire)
function EM.attendre(joueur, p)
	local t0 = os.clock()
	while passages[joueur] == p and joueur.Parent and not p.pret and os.clock() - t0 < REG.ATTENTE_MAX and ctx.manche.etat == "Match" do
		task.wait(0.05)
	end
	return passages[joueur] == p and joueur.Parent ~= nil
end
-- le perso est placé : le point de chargement ne sert bientôt plus
function EM.place(joueur, p)
	task.delay(REG.GARDE_FOYER, function()
		if passages[joueur] == p then EM.precharger(joueur, nil) end
	end)
end

---------------------------------------------------------------------------
-- PENDANT LE VOTE : la map en tête
---------------------------------------------------------------------------
local function lire(nom)
	local ok, v = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute(nom)) end)
	return ok and type(v) == "table" and v or {}
end
local function enTete()
	if ctx.manche.choixAdmin then return ctx.manche.choixAdmin end
	local choix, votes = lire("VoteChoix"), lire("Votes")
	local a, b = tonumber(votes[1]) or 0, tonumber(votes[2]) or 0
	if a == b then return nil end -- égalité : tirée au sort au départ, on ne charge pas pour rien
	local c = choix[a > b and 1 or 2]
	return c and ctx.parId[c.id] or nil
end
local function surveiller()
	local etat = ctx.manche.etat
	if etat == "Match" then
		if debutMatch == 0 then debutMatch = os.clock() end
	else
		debutMatch = 0
	end
	local reste = (tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0) - workspace:GetServerTimeNow()
	local proche = etat == "Vote" and reste <= REG.AVANCE_VOTE -- (jusqu'au départ compris : l'état reste « Vote » un instant à 0)
	local tete = proche and enTete() or nil
	for _, j in ipairs(Players:GetPlayers()) do
		if j:GetAttribute("EnArene") ~= true then
			if proche and ctx.partira(j) then
				if tete then EM.precharger(j, tete) end
			elseif etat ~= "Match" or (os.clock() - debutMatch > REG.GARDE_FOYER and not j:GetAttribute("DepartDiffere")) then
				EM.precharger(j, nil) -- resté au lobby : on libère sa mémoire
			end
		end
	end
end

---------------------------------------------------------------------------
-- BRANCHEMENT : c = { cartes, parId, manche, dossierRemotes, partira = function(joueur) -> bool }
---------------------------------------------------------------------------
function EM.init(c)
	ctx = c
	local dossier = Instance.new("Folder")
	dossier.Name = "ArenaFoyers"
	for _, carte in ipairs(c.cartes) do
		local p = Instance.new("Part")
		p.Name = "Foyer_" .. carte.id
		p.Anchored = true
		p.Size = Vector3.one
		p.Transparency = 1
		p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
		p.CFrame = CFrame.new(carte.origine + Vector3.new(0, 6, 0))
		p.Parent = dossier
		carte.foyer = p
	end
	dossier.Parent = workspace
	local r = Instance.new("RemoteEvent")
	r.Name = "EntreePrete"
	r.OnServerEvent:Connect(function(joueur, no)
		local p = passages[joueur]
		if p and no == p.no then p.pret = true end
	end)
	r.Parent = c.dossierRemotes
	Players.PlayerRemoving:Connect(function(joueur)
		foyers[joueur], passages[joueur] = nil, nil
	end)
	task.spawn(function()
		while true do
			task.wait(0.5)
			local ok, err = pcall(surveiller)
			if not ok then
				warn("[SIX SHOTS] EntreeMatch : " .. tostring(err))
				task.wait(5)
			end
		end
	end)
	EM.actif = true
end

return EM
