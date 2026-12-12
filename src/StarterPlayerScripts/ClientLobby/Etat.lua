--[[
	SIX SHOTS — LOBBY : ÉTAT (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	Lit l'état du joueur publié par le serveur (attribut « Lobby » du joueur, JSON : voir docs/lobby/CONTRAT_UI.md)
	et l'état commun (attribut « LobbyGlobal » de ReplicatedStorage), prévient les menus quand ça change, envoie
	les actions au serveur (RemoteFunction ArenaRemotes.Lobby), reçoit ses événements (RemoteEvent LobbyEvt) et
	lance les achats Robux.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local MarketplaceService = game:GetService("MarketplaceService")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local joueur = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local rf = remotes:WaitForChild("Lobby")
local re = remotes:WaitForChild("LobbyEvt")

local Et = {}
Et.etat = {}    -- état du joueur (voir CONTRAT_UI.md)
Et.global = {}  -- état commun : noel { actif, fin, restants, limite }, manquants, ids, file, classeServeur

local abonnes = {}
local abonnesEvt = {}

local function lire()
	local ok, t = pcall(function() return HttpService:JSONDecode(joueur:GetAttribute("Lobby") or "{}") end)
	if ok and type(t) == "table" then Et.etat = t end
	local ok2, g = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("LobbyGlobal") or "{}") end)
	if ok2 and type(g) == "table" then
		Et.global = g
		-- ID des produits : ceux du serveur s'il les a (sinon ceux du module)
		if type(g.ids) == "table" then
			for cle, id in pairs(g.ids) do
				if tonumber(id) and tonumber(id) ~= 0 then C.ID_PRODUITS[cle] = tonumber(id) end
			end
		end
	end
end
lire()

local function prevenir()
	for _, f in ipairs(abonnes) do
		task.spawn(f, Et.etat, Et.global)
	end
end
joueur:GetAttributeChangedSignal("Lobby"):Connect(function() lire() prevenir() end)
ReplicatedStorage:GetAttributeChangedSignal("LobbyGlobal"):Connect(function() lire() prevenir() end)

-- f(etat, global) à chaque changement (et tout de suite une fois)
function Et.surChange(f)
	table.insert(abonnes, f)
	task.spawn(f, Et.etat, Et.global)
end

-- événements du serveur : t = "ouverture", "palier", "bonus", "achat", "annonce", "message", "classeTrouve",
-- "classeFin" (voir CONTRAT_UI.md). f(donnees)
function Et.surEvt(type, f)
	abonnesEvt[type] = abonnesEvt[type] or {}
	table.insert(abonnesEvt[type], f)
end
re.OnClientEvent:Connect(function(t)
	if type(t) ~= "table" then return end
	for _, f in ipairs(abonnesEvt[t.t] or {}) do task.spawn(f, t) end
end)

-- action serveur ; renvoie ok, resultat (resultat = message d'erreur si ok == false)
function Et.action(nom, ...)
	local args = table.pack(...)
	local ok, a, b = pcall(function() return rf:InvokeServer(nom, table.unpack(args, 1, args.n)) end)
	if not ok then return false, "Connection problem" end
	return a, b
end

---------------------------------------------------------------------------
-- RACCOURCIS
---------------------------------------------------------------------------
function Et.pieces() return tonumber(Et.etat.p) or 0 end
function Et.niveau() return tonumber(Et.etat.niv) or 1 end
function Et.possede(id)
	if id == C.COUTEAU_CLASSIC then return true end
	for _, x in ipairs(Et.etat.inv or {}) do
		if x == id then return true end
	end
	return false
end
-- peut-il l'équiper ? (possédé, ou mode testeur / admin « tout débloqué »)
function Et.equipable(id)
	return Et.possede(id) or Et.etat.tout == true
end
function Et.installe(id)
	for _, x in ipairs(Et.global.manquants or {}) do
		if x == id then return false end
	end
	return C.OBJET[id] ~= nil or id == C.COUTEAU_CLASSIC
end
function Et.exemplaire(id)
	local ex = Et.etat.ex
	return type(ex) == "table" and ex[id] or nil
end
function Et.caisses(id)
	local c = Et.etat.cai
	return type(c) == "table" and (tonumber(c[id]) or 0) or 0
end
function Et.reclame(piste, n)
	for _, x in ipairs((piste == "P" and Et.etat.rp or Et.etat.rf) or {}) do
		if tonumber(x) == n then return true end
	end
	return false
end
-- nombre de récompenses du passe à réclamer (pastille sur le bouton PASS)
function Et.aReclamer()
	local n = 0
	for i = 1, Et.niveau() do
		if not Et.reclame("F", i) then n += 1 end
		if (Et.etat.prem or i == 1) and not Et.reclame("P", i) then n += 1 end
	end
	return n
end
function Et.restreint() return Et.etat.restr == true end
function Et.noelActif() return type(Et.global.noel) == "table" and Et.global.noel.actif == true end

---------------------------------------------------------------------------
-- ACHATS ROBUX (cle = clé de LobbyCommun.PRODUITS)
---------------------------------------------------------------------------
function Et.prixRobux(cle)
	local p = C.PRODUIT[cle]
	return p and p.robux or 0
end
-- un produit est-il proposable à ce joueur ? (pas déjà pris si unique ; pas d'aléatoire payant s'il est interdit)
function Et.produitVisible(cle)
	local p = C.PRODUIT[cle]
	if not p then return false end
	if p.retire then return false end -- (2026-12-12, LOBBY v4) plus proposé (ex. : la STARTER, plus vendue)
	if p.aleatoire and Et.restreint() then return false end
	if p.unique and type(Et.etat.off) == "table" and Et.etat.off[cle] then return false end
	if (p.type == "premium" or p.type == "premiumPlus") and Et.etat.prem then return false end
	if p.type == "gamepass" and Et.etat.x2 then return false end
	if p.type == "caisse" and C.CAISSE[p.id] and C.CAISSE[p.id].evenement == "noel" and not Et.noelActif() then return false end
	if p.type == "paliers" and Et.niveau() >= C.PASSE.PALIERS_MAX then return false end
	return true
end
-- ouvre la fenêtre d'achat Roblox ; renvoie false, message si impossible
function Et.acheter(cle)
	local p = C.PRODUIT[cle]
	local id = C.ID_PRODUITS[cle]
	if not p or not id or id == 0 then return false, "Coming soon" end
	if not Et.produitVisible(cle) then return false, "Not available" end
	local ok, err = pcall(function()
		if p.type == "gamepass" then
			MarketplaceService:PromptGamePassPurchase(joueur, id)
		else
			MarketplaceService:PromptProductPurchase(joueur, id)
		end
	end)
	if not ok then return false, tostring(err) end
	return true
end

return Et
