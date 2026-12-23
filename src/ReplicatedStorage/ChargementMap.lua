--[[
	SIX SHOTS — CHARGEMENT DE LA MAP (ModuleScript « ChargementMap » dans ReplicatedStorage, lu par les CLIENTS) — 2026-12-23
	Demande du user : « quand on rejoint une game, que la map soit bien chargée avant et que les bots ne saccadent pas ».

	Utilisé par ArenaJeu, derrière l'écran d'entrée (« ArenaTransition ») ; l'autre moitié est ServerScriptService.EntreeMatch.
	  M.attendre(valide, progres)  AVANT d'être placé dans l'arène : les pièces de la map sont arrivées, ses fichiers (maillages,
	                               images) sont chargés, les bots sont là depuis un moment. progres(0 à 1) remplit la barre.
	  M.stable(valide)             APRÈS : quelques images fluides d'affilée (les premières images d'une map sont lentes : tout
	                               est envoyé à la carte graphique), puis l'écran peut s'ouvrir.
	valide() = false : on arrête tout de suite (retour au lobby, autre entrée).
	Et tout seul, PENDANT LE VOTE : les images de la map en tête (attribut « CartePrevue » du joueur, EntreeMatch).

	POURQUOI L'ÂGE DES BOTS : Roblox lisse mal un perso qui vient d'arriver chez le joueur ; ses à-coups sont 2 à 3 fois plus
	forts pendant la première seconde (docs/entree_match/MESURES.md).
	TOUT A UN TEMPS MAXIMUM : un petit téléphone qui ne reçoit pas toute la map entre quand même.
]]

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local M = {}

-- RÉGLAGES
M.CFG = {
	PART_PIECES = 0.97,  -- part des pièces de la map à avoir reçue
	STAGNE = 1.5,        -- (s) plus rien n'arrive depuis ce temps, et plus de la moitié est là (téléphone plein) : on entre
	MAX = 7,             -- (s) attente au plus avant d'être placé (le serveur, lui, n'attend jamais plus de 8 s)
	FICHIERS_MAX = 3.5,  -- (s) au plus pour les maillages et les images, une fois les pièces là
	AGE_BOTS = 1.8,      -- (s) la moitié des bots doit être là depuis ce temps
	SANS_BOTS = 0.6,     -- (s) aucun bot au bout de ce temps : il n'y en a pas (duel), on n'attend pas
	IMAGES = 12,         -- images fluides d'affilée avant d'ouvrir l'écran
	IMAGE_LENTE = 0.034, -- (s) au-delà, l'image est lente et le compte repart de zéro
	STABLE_MIN = 0.3, STABLE_MAX = 1.5, -- (s) attente après le placement
	FILE = 6,            -- fichiers encore en route tolérés
}
local CFG = M.CFG

-- depuis quand chaque bot est là, chez ce joueur
local vus = setmetatable({}, { __mode = "k" }) -- [modèle] = os.clock()
task.spawn(function()
	local bots = workspace:WaitForChild("ArenaBots", 60)
	if not bots then return end
	bots.ChildAdded:Connect(function(m) vus[m] = os.clock() end)
	for _, m in ipairs(bots:GetChildren()) do vus[m] = vus[m] or os.clock() end
end)
local function botsPrets()
	local bots = workspace:FindFirstChild("ArenaBots")
	local n, prets, now = 0, 0, os.clock()
	for _, m in ipairs(bots and bots:GetChildren() or {}) do
		n += 1
		if m:FindFirstChild("HumanoidRootPart") and now - (vus[m] or now) >= CFG.AGE_BOTS then prets += 1 end
	end
	return n, prets
end

local function piecesRecues(dossier)
	local n = 0
	for _, o in ipairs(dossier:GetDescendants()) do
		if o:IsA("BasePart") then n += 1 end
	end
	return n
end

-- pendant le vote : dès que les pièces de la map en tête sont là, ses fichiers aussi (à l'entrée : déjà fait)
local joueur = Players.LocalPlayer
local function preparer()
	local id, t0 = joueur:GetAttribute("CartePrevue"), os.clock()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	local dossier = cartes and type(id) == "string" and cartes:FindFirstChild(id)
	if not dossier then return end
	while joueur:GetAttribute("CartePrevue") == id and os.clock() - t0 < 10 do
		if piecesRecues(dossier) >= CFG.PART_PIECES * (tonumber(dossier:GetAttribute("NbPieces")) or math.huge) then
			pcall(function() ContentProvider:PreloadAsync({ dossier }) end)
			return
		end
		task.wait(0.25)
	end
end
joueur:GetAttributeChangedSignal("CartePrevue"):Connect(preparer)
task.spawn(preparer)

function M.attendre(valide, progres)
	local t0 = os.clock()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	local id = ReplicatedStorage:GetAttribute("CarteId")
	local dossier = cartes and type(id) == "string" and cartes:FindFirstChild(id)
	if not dossier then return end
	local function reste() return valide() and os.clock() - t0 < CFG.MAX end
	-- 1) les pièces (0 à 60 % de la barre)
	local recues, derniere = 0, t0
	while reste() do
		local total, n = tonumber(dossier:GetAttribute("NbPieces")) or 0, piecesRecues(dossier)
		if n > recues then recues, derniere = n, os.clock() end
		local part = total > 0 and n / total or 1
		progres(0.6 * math.min(part, 1))
		if part >= CFG.PART_PIECES or (part > 0.5 and os.clock() - derniere > CFG.STAGNE) then break end
		task.wait(0.05)
	end
	-- 2) leurs fichiers (60 à 85 %)
	local fini, tf = false, os.clock()
	task.spawn(function()
		pcall(function() ContentProvider:PreloadAsync({ dossier }) end)
		fini = true
	end)
	while reste() and not fini and os.clock() - tf < CFG.FICHIERS_MAX do
		progres(0.6 + 0.25 * math.min((os.clock() - tf) / 1.5, 1))
		task.wait(0.05)
	end
	-- 3) les bots (85 à 100 %)
	while reste() do
		local n, prets = botsPrets()
		if n == 0 and os.clock() - t0 >= CFG.SANS_BOTS then break end
		if n > 0 and prets >= n * 0.5 then break end
		progres(0.85 + 0.12 * (n > 0 and prets / n or 0))
		task.wait(0.05)
	end
	if valide() then progres(1) end
end

function M.stable(valide)
	local t0, bonnes = os.clock(), 0
	while valide() and os.clock() - t0 < CFG.STABLE_MAX do
		local dt = RunService.PreRender:Wait()
		bonnes = dt < CFG.IMAGE_LENTE and bonnes + 1 or 0
		if bonnes >= CFG.IMAGES and os.clock() - t0 >= CFG.STABLE_MIN and ContentProvider.RequestQueueSize <= CFG.FILE then break end
	end
end

return M
