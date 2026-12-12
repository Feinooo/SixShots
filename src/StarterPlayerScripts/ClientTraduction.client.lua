--[[
	SIXSHOT REVOLVERS — TRADUCTION DE L'INTERFACE (LocalScript : StarterPlayerScripts.ClientTraduction)
	2026-12-11. Traduit tout texte affiché (TextLabel, TextButton, PlaceholderText des TextBox) de PlayerGui et des
	SurfaceGui / BillboardGui du monde, dans la langue du réglage « Language » (SETTINGS > GAMEPLAY), avec le moteur
	ReplicatedStorage.Traduction. Les autres scripts écrivent leurs textes en anglais comme d'habitude : ce script
	les remplace dès qu'ils changent. Il garde le texte anglais d'origine de chaque label pour pouvoir changer de
	langue en direct.
	- Langue choisie : REG.langue de ArenaMenu (attribut local « ReglagesActifs »), "auto" = langue du compte Roblox.
	- Langue réelle publiée dans l'attribut local du joueur « Langue » (ex. "fr") pour les autres scripts.
	- Un label traduit passe en AutoLocalize = false (la traduction automatique de Roblox ne repasse pas dessus).
	- Si la traduction ne tient pas dans le label, le texte rétrécit (TextScaled + taille max = taille d'origine).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer
local T = require(ReplicatedStorage:WaitForChild("Traduction"))

local langue = "en"
local origine = setmetatable({}, { __mode = "k" })  -- label -> texte anglais d'origine
local pose = setmetatable({}, { __mode = "k" })     -- label -> dernier texte écrit par CE script
local origineIndice = setmetatable({}, { __mode = "k" })
local poseIndice = setmetatable({}, { __mode = "k" })
local ajuste = setmetatable({}, { __mode = "k" })   -- label -> réglages d'origine si on a dû rétrécir le texte
local suivis = setmetatable({}, { __mode = "k" })

local function reglageLangue()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.langue) == "string" then return t.langue end
	end
	return "auto"
end

-- le texte traduit ne tient pas : on le fait rétrécir (jamais grossir) ; remis comme avant en anglais
local function verifierPlace(label)
	task.defer(function()
		if not label.Parent or label.TextScaled or ajuste[label] then return end
		-- (2026-12-12, lobby v2) un label qui grandit tout seul (AutomaticSize) n'a pas encore sa nouvelle taille ici :
		-- le passer en TextScaled le ferait couper en deux lignes (« AUJ / OUR ») au lieu de s'élargir
		if label.AutomaticSize ~= Enum.AutomaticSize.None then return end
		if label.TextFits then return end
		ajuste[label] = { taille = label.TextSize }
		local c = Instance.new("UITextSizeConstraint")
		c.Name = "TraductionTaille"
		c.MaxTextSize = math.max(1, math.floor(label.TextSize))
		c.MinTextSize = math.min(c.MaxTextSize, 7)
		c.Parent = label
		label.TextScaled = true
	end)
end

local function retablirPlace(label)
	local a = ajuste[label]
	if not a then return end
	ajuste[label] = nil
	local c = label:FindFirstChild("TraductionTaille")
	if c then c:Destroy() end
	label.TextScaled = false
	label.TextSize = a.taille
end

local function ecrire(label, source)
	local tr = T.traduire(source, langue)
	if tr ~= source then
		pose[label] = tr
		label.AutoLocalize = false
		label.Text = tr
		verifierPlace(label)
	else
		pose[label] = nil
		if langue == "en" then label.AutoLocalize = false end
		if ajuste[label] and langue == "en" then retablirPlace(label) end
	end
end

local function surTexte(label)
	local txt = label.Text
	if pose[label] ~= nil and pose[label] == txt then return end -- c'est notre propre écriture
	origine[label] = txt
	ecrire(label, txt)
end

local function surIndice(boite)
	local txt = boite.PlaceholderText
	if poseIndice[boite] ~= nil and poseIndice[boite] == txt then return end
	origineIndice[boite] = txt
	local tr = T.traduire(txt, langue)
	if tr ~= txt then
		poseIndice[boite] = tr
		boite.AutoLocalize = false
		boite.PlaceholderText = tr
	else
		poseIndice[boite] = nil
	end
end

local function suivre(obj)
	if suivis[obj] then return end
	if obj:IsA("TextLabel") or obj:IsA("TextButton") then
		suivis[obj] = true
		obj:GetPropertyChangedSignal("Text"):Connect(function() surTexte(obj) end)
		surTexte(obj)
	elseif obj:IsA("TextBox") then
		-- le texte tapé par le joueur n'est jamais traduit, seulement l'indice gris
		suivis[obj] = true
		obj:GetPropertyChangedSignal("PlaceholderText"):Connect(function() surIndice(obj) end)
		surIndice(obj)
	end
end

local function toutRetraduire()
	for label in pairs(suivis) do
		if label.Parent then
			if label:IsA("TextBox") then
				local src = origineIndice[label] or label.PlaceholderText
				poseIndice[label] = nil
				local tr = T.traduire(src, langue)
				poseIndice[label] = tr
				label.PlaceholderText = tr
			else
				local src = origine[label] or label.Text
				origine[label] = src
				if langue == "en" then retablirPlace(label) end
				local tr = T.traduire(src, langue)
				pose[label] = tr
				label.Text = tr
				if tr ~= src then
					label.AutoLocalize = false
					verifierPlace(label)
				end
			end
		end
	end
end

local function majLangue()
	local nouvelle = T.resoudre(reglageLangue(), joueur.LocaleId)
	if nouvelle == langue and joueur:GetAttribute("Langue") == nouvelle then return end
	langue = nouvelle
	joueur:SetAttribute("Langue", langue)
	toutRetraduire()
end

majLangue()
joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(majLangue)
joueur:GetPropertyChangedSignal("LocaleId"):Connect(majLangue)

-- interface du joueur
local playerGui = joueur:WaitForChild("PlayerGui")
playerGui.DescendantAdded:Connect(suivre)
for _, o in ipairs(playerGui:GetDescendants()) do suivre(o) end

-- panneaux du monde (enseignes du lobby, tableaux...) : SurfaceGui / BillboardGui dans le workspace
local function dansUnGuiDuMonde(o)
	return o:FindFirstAncestorWhichIsA("SurfaceGui") ~= nil or o:FindFirstAncestorWhichIsA("BillboardGui") ~= nil
end
-- (2026-12-12, saccade au kill) on n'écoute plus TOUT le workspace : chaque kill y ajoute des centaines d'objets (corps
-- du ragdoll, pièces, effets, balles) et ce script se réveillait pour chacun, dans l'image du kill. On écoute chaque
-- dossier du workspace SAUF ceux des effets, des finishers, des bots et des persos (aucun panneau à traduire dedans).
local IGNORES = { ArenaEffetsLocaux = true, ArenaFinishers = true, ArenaBots = true, FinishersSons = true }
local function ecouterMonde(enfant)
	if IGNORES[enfant.Name] or enfant:IsA("Camera") or enfant:IsA("Terrain") or Players:GetPlayerFromCharacter(enfant) then return end
	enfant.DescendantAdded:Connect(function(o)
		if o:IsA("GuiObject") and dansUnGuiDuMonde(o) then suivre(o) end
	end)
	for _, o in ipairs(enfant:GetDescendants()) do
		if o:IsA("GuiObject") and dansUnGuiDuMonde(o) then suivre(o) end
	end
end
workspace.ChildAdded:Connect(ecouterMonde)
for _, c in ipairs(workspace:GetChildren()) do ecouterMonde(c) end
