--[[
	SIX SHOTS — CLIENT
	LocalScript à mettre dans StarterPlayer > StarterPlayerScripts.

	Vue FPS (arme + bras devant la caméra, recul, balancement, recharge animée),
	tirs et couteau, effets (traçantes, flash, impacts), HUD (viseur, munitions, vie,
	kill feed, chrono), écrans de mort et de fin, lobby (profil + boutique de skins).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local StarterGui = game:GetService("StarterGui")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() camera = workspace.CurrentCamera end)

local dossierRemotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local R = {}
for _, nom in ipairs({ "Tir", "Recharger", "Couteau", "Effet", "Touche", "Degat", "KillFeed", "Kill", "Mort", "Fin", "Message", "Niveau", "Boutique" }) do
	R[nom] = dossierRemotes:WaitForChild(nom)
end
local modeles = ReplicatedStorage:WaitForChild("ArenaModeles")

-- Réglages envoyés par le serveur (valeurs par défaut en attendant)
local CFG = { cadence = 0.38, recharge = 1.9, balles = 6, portee = 500, couteau = 0.6, killsVictoire = 20, reapparition = 3 }
local function lireConfig()
	local brut = ReplicatedStorage:GetAttribute("Config")
	if not brut then return end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if ok and type(t) == "table" then
		for k, v in pairs(t) do CFG[k] = v end
	end
end
lireConfig()
ReplicatedStorage:GetAttributeChangedSignal("Config"):Connect(lireConfig)

-- Sons : ceux de Roblox en attendant. Remplace les id par des sons de la Toolbox
-- (onglet Audio, cherche « revolver shot », « reload », « knife slash »…).
local SONS = {
	tir = { id = "rbxasset://sounds/Rocket shot.wav", volume = 0.55, vitesse = 1.7 },
	vide = { id = "rbxasset://sounds/button.wav", volume = 0.5, vitesse = 1.5 },
	recharge = { id = "rbxasset://sounds/clickfast.wav", volume = 0.6, vitesse = 0.9 },
	couteau = { id = "rbxasset://sounds/swordslash.wav", volume = 0.6, vitesse = 1.2 },
	sortir = { id = "rbxasset://sounds/unsheath.wav", volume = 0.35, vitesse = 1.3 },
	touche = { id = "rbxasset://sounds/electronicpingshort.wav", volume = 0.45, vitesse = 1.6 },
	tete = { id = "rbxasset://sounds/electronicpingshort.wav", volume = 0.8, vitesse = 2.3 },
	kill = { id = "rbxasset://sounds/electronicpingshort.wav", volume = 0.9, vitesse = 1.0 },
	niveau = { id = "rbxasset://sounds/electronicpingshort.wav", volume = 0.9, vitesse = 0.75 },
	clic = { id = "rbxasset://sounds/button.wav", volume = 0.5, vitesse = 1 },
}

local COUL = {
	dore = Color3.fromRGB(255, 196, 70), rouge = Color3.fromRGB(235, 64, 52), creme = Color3.fromRGB(252, 238, 214),
	sombre = Color3.fromRGB(28, 20, 15), panneau = Color3.fromRGB(46, 32, 22), vert = Color3.fromRGB(110, 210, 110),
	gris = Color3.fromRGB(160, 148, 136),
}
local POLICE = { titre = Enum.Font.LuckiestGuy, chiffre = Enum.Font.GothamBlack, texte = Enum.Font.GothamBold }
local TACTILE = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

-- État du joueur local
local S = {
	enArene = false, mort = false, outil = nil, connexionOutil = nil, partsOutil = {},
	balles = 6, dernierTir = 0, dernierCouteau = 0, rechargeDebut = nil, coupDebut = nil,
	recul = 0, kick = 0, ecart = 0, bobT = 0, swayX = 0, swayY = 0,
	vue = nil, scores = {},
}

local effetsLocaux = Instance.new("Folder")
effetsLocaux.Name = "ArenaEffetsLocaux"
effetsLocaux.Parent = workspace

local paramsTir = RaycastParams.new()
paramsTir.FilterType = Enum.RaycastFilterType.Exclude

---------------------------------------------------------------------------
-- PETITS OUTILS
---------------------------------------------------------------------------
local function jouerSon(nom, position, volumeMult)
	local s = SONS[nom]
	if not s or s.id == "" then return end
	local son = Instance.new("Sound")
	son.SoundId = s.id
	son.Volume = (s.volume or 0.5) * (volumeMult or 1)
	son.PlaybackSpeed = (s.vitesse or 1) * (0.95 + math.random() * 0.1)
	local hote = son
	if position then
		hote = Instance.new("Part")
		hote.Anchored = true
		hote.CanCollide = false
		hote.CanQuery = false
		hote.CanTouch = false
		hote.Transparency = 1
		hote.Size = Vector3.new(0.2, 0.2, 0.2)
		hote.CFrame = CFrame.new(position)
		hote.Parent = effetsLocaux
		son.RollOffMinDistance = 10
		son.RollOffMaxDistance = 350
		son.Parent = hote
	else
		son.Parent = SoundService
	end
	son:Play()
	Debris:AddItem(hote, 4)
end

local function formater(n)
	local s = tostring(math.floor(n or 0))
	local r = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if r:sub(1, 1) == "," then r = r:sub(2) end
	return r
end

local function echapper(t)
	return (tostring(t):gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

local function cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = COUL.sombre
	for k, v in pairs(props) do f[k] = v end
	f.Parent = parent
	return f
end

local function texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = COUL.creme
	t.Font = POLICE.texte
	t.TextSize = 18
	for k, v in pairs(props) do t[k] = v end
	t.Parent = parent
	return t
end

local function bouton(parent, props)
	local b = Instance.new("TextButton")
	b.BorderSizePixel = 0
	b.BackgroundColor3 = COUL.dore
	b.TextColor3 = COUL.sombre
	b.Font = POLICE.titre
	b.TextSize = 22
	b.AutoButtonColor = true
	for k, v in pairs(props) do b[k] = v end
	b.Parent = parent
	return b
end

local function arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r or 10)
	c.Parent = o
	return o
end

local function contour(o, ep, couleur, bordure)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 2
	s.Color = couleur or Color3.new(0, 0, 0)
	s.ApplyStrokeMode = bordure and Enum.ApplyStrokeMode.Border or Enum.ApplyStrokeMode.Contextual
	s.Parent = o
	return s
end

task.spawn(function()
	for _ = 1, 30 do
		local ok = pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
		end)
		if ok then break end
		task.wait(0.5)
	end
end)

---------------------------------------------------------------------------
-- INTERFACE
---------------------------------------------------------------------------
local UI = {}
local gui = Instance.new("ScreenGui")
gui.Name = "ArenaHUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = joueur:WaitForChild("PlayerGui")

UI.combat = cadre(gui, { Name = "Combat", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
UI.lobby = cadre(gui, { Name = "Lobby", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })

-- flash rouge quand on prend des dégâts (sous le reste du HUD)
UI.flash = cadre(UI.combat, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(200, 20, 20), BackgroundTransparency = 1 })

-- viseur
do
	UI.viseur = cadre(UI.combat, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(60, 60), BackgroundTransparency = 1 })
	UI.branches = {}
	for i, d in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
		local vertical = d.X == 0
		local b = cadre(UI.viseur, {
			AnchorPoint = Vector2.new(0.5, 0.5), BackgroundColor3 = Color3.new(1, 1, 1),
			Size = vertical and UDim2.fromOffset(2, 9) or UDim2.fromOffset(9, 2),
		})
		local s = contour(b, 1, Color3.new(0, 0, 0), true)
		s.Transparency = 0.4
		UI.branches[i] = { f = b, d = d }
	end
	local point = cadre(UI.viseur, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(3, 3), BackgroundColor3 = Color3.new(1, 1, 1) })
	contour(point, 1, Color3.new(0, 0, 0), true).Transparency = 0.4

	UI.hit = Instance.new("CanvasGroup")
	UI.hit.AnchorPoint = Vector2.new(0.5, 0.5)
	UI.hit.Position = UDim2.fromScale(0.5, 0.5)
	UI.hit.Size = UDim2.fromOffset(44, 44)
	UI.hit.BackgroundTransparency = 1
	UI.hit.GroupTransparency = 1
	UI.hit.Parent = UI.combat
	UI.hitBarres = {}
	for i = 0, 3 do
		local a = 45 + i * 90
		local r = math.rad(a)
		table.insert(UI.hitBarres, cadre(UI.hit, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, math.cos(r) * 11, 0.5, math.sin(r) * 11),
			Size = UDim2.fromOffset(12, 3), Rotation = a, BackgroundColor3 = Color3.new(1, 1, 1),
		}))
	end
end

-- munitions
do
	UI.mun = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(1, 0) or Vector2.new(1, 1),
		Position = TACTILE and UDim2.new(1, -20, 0, 60) or UDim2.new(1, -24, 1, -24),
		Size = UDim2.fromOffset(240, 100), BackgroundTransparency = 0.3,
	})
	arrondi(UI.mun, 12)
	UI.nomArme = texte(UI.mun, { Position = UDim2.fromOffset(16, 8), Size = UDim2.fromOffset(200, 22), Text = "REVOLVER", Font = POLICE.titre, TextSize = 20, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = COUL.dore })
	UI.balles = texte(UI.mun, { Position = UDim2.fromOffset(16, 30), Size = UDim2.fromOffset(60, 50), Text = "6", Font = POLICE.chiffre, TextSize = 46, TextXAlignment = Enum.TextXAlignment.Left })
	UI.ballesMax = texte(UI.mun, { Position = UDim2.fromOffset(70, 46), Size = UDim2.fromOffset(60, 30), Text = "/ 6", Font = POLICE.chiffre, TextSize = 22, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left })
	UI.icones = {}
	for i = 1, 6 do
		UI.icones[i] = arrondi(cadre(UI.mun, { Position = UDim2.fromOffset(128 + (i - 1) * 16, 40), Size = UDim2.fromOffset(10, 26), BackgroundColor3 = COUL.dore }), 4)
	end
	UI.indice = texte(UI.mun, { Position = UDim2.new(0, 16, 1, -26), Size = UDim2.new(1, -32, 0, 14), Text = "", TextSize = 12, TextColor3 = COUL.rouge, TextXAlignment = Enum.TextXAlignment.Left })
	UI.recharge = arrondi(cadre(UI.mun, { Position = UDim2.new(0, 16, 1, -10), Size = UDim2.new(1, -32, 0, 4), BackgroundColor3 = Color3.fromRGB(70, 55, 45), Visible = false }), 2)
	UI.rechargeBarre = arrondi(cadre(UI.recharge, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = COUL.dore }), 2)
end

-- vie
do
	UI.vie = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(0, 0) or Vector2.new(0, 1),
		Position = TACTILE and UDim2.new(0, 20, 0, 60) or UDim2.new(0, 24, 1, -24),
		Size = UDim2.fromOffset(280, 56), BackgroundTransparency = 0.3,
	})
	arrondi(UI.vie, 12)
	texte(UI.vie, { Position = UDim2.fromOffset(14, 6), Size = UDim2.fromOffset(100, 18), Text = "HEALTH", Font = POLICE.titre, TextSize = 16, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left })
	UI.vieFond = arrondi(cadre(UI.vie, { Position = UDim2.fromOffset(14, 30), Size = UDim2.new(1, -86, 0, 14), BackgroundColor3 = Color3.fromRGB(70, 40, 35) }), 7)
	UI.vieBarre = arrondi(cadre(UI.vieFond, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = COUL.vert }), 7)
	UI.vieTexte = texte(UI.vie, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 18), Size = UDim2.fromOffset(60, 32), Text = "100", Font = POLICE.chiffre, TextSize = 26, TextXAlignment = Enum.TextXAlignment.Right })
end

-- boutons tactiles
UI.btnTir = bouton(UI.combat, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -150, 1, -170), Size = UDim2.fromOffset(96, 96), Text = "FIRE", BackgroundColor3 = COUL.rouge, TextColor3 = COUL.creme, BackgroundTransparency = 0.2, Visible = TACTILE })
arrondi(UI.btnTir, 48)
UI.btnRecharge = bouton(UI.combat, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -40, 1, -220), Size = UDim2.fromOffset(70, 70), Text = "R", BackgroundTransparency = 0.2, Visible = TACTILE })
arrondi(UI.btnRecharge, 35)

-- haut de l'écran : chrono + info
do
	UI.haut = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 10), Size = UDim2.fromOffset(420, 70), BackgroundTransparency = 1 })
	UI.chrono = texte(UI.haut, { Size = UDim2.new(1, 0, 0, 40), Text = "", Font = POLICE.titre, TextSize = 34 })
	contour(UI.chrono, 3)
	UI.info = texte(UI.haut, { Position = UDim2.fromOffset(0, 40), Size = UDim2.new(1, 0, 0, 22), Text = "", TextSize = 15 })
	contour(UI.info, 2)
end

-- kill feed
do
	UI.feed = cadre(gui, {
		AnchorPoint = Vector2.new(1, 0), Position = TACTILE and UDim2.new(1, -20, 0, 170) or UDim2.new(1, -20, 0, 14),
		Size = UDim2.fromOffset(420, 220), BackgroundTransparency = 1,
	})
	local l = Instance.new("UIListLayout")
	l.HorizontalAlignment = Enum.HorizontalAlignment.Right
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0, 4)
	l.Parent = UI.feed
end

-- annonces (kill au centre, bandeau en haut)
do
	UI.annonce = texte(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.64), Size = UDim2.fromOffset(700, 40), Text = "", Font = POLICE.titre, TextSize = 34, TextTransparency = 1, TextStrokeTransparency = 1 })
	UI.annonceEchelle = Instance.new("UIScale")
	UI.annonceEchelle.Parent = UI.annonce
	UI.sousAnnonce = texte(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.69), Size = UDim2.fromOffset(700, 26), Text = "", Font = POLICE.titre, TextSize = 22, TextColor3 = COUL.dore, TextTransparency = 1, TextStrokeTransparency = 1 })
	UI.bandeau = texte(gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 92), Size = UDim2.fromOffset(800, 30), Text = "", Font = POLICE.titre, TextSize = 26, TextColor3 = COUL.dore, TextTransparency = 1, TextStrokeTransparency = 1 })
	UI.niveau = texte(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromOffset(600, 60), Text = "", Font = POLICE.titre, TextSize = 52, TextColor3 = COUL.dore, TextTransparency = 1, TextStrokeTransparency = 1 })
	UI.niveauSous = texte(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.3, 46), Size = UDim2.fromOffset(600, 30), Text = "", Font = POLICE.titre, TextSize = 24, TextTransparency = 1, TextStrokeTransparency = 1 })
	UI.toast = texte(gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -110), Size = UDim2.fromOffset(600, 30), Text = "", Font = POLICE.titre, TextSize = 24, TextTransparency = 1, TextStrokeTransparency = 1 })
end

-- tableau des scores (Tab)
do
	UI.tableau = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromOffset(480, 440), BackgroundColor3 = COUL.panneau, BackgroundTransparency = 0.08, Visible = false })
	arrondi(UI.tableau, 16)
	contour(UI.tableau, 3, COUL.dore, true)
	texte(UI.tableau, { Position = UDim2.fromOffset(0, 10), Size = UDim2.new(1, 0, 0, 36), Text = "SCOREBOARD", Font = POLICE.titre, TextSize = 32, TextColor3 = COUL.dore })
	local entete = cadre(UI.tableau, { Position = UDim2.fromOffset(20, 54), Size = UDim2.new(1, -40, 0, 20), BackgroundTransparency = 1 })
	texte(entete, { Size = UDim2.fromScale(0.6, 1), Text = "PLAYER", TextSize = 14, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left })
	texte(entete, { Position = UDim2.fromScale(0.6, 0), Size = UDim2.fromScale(0.2, 1), Text = "KILLS", TextSize = 14, TextColor3 = COUL.gris })
	texte(entete, { Position = UDim2.fromScale(0.8, 0), Size = UDim2.fromScale(0.2, 1), Text = "DEATHS", TextSize = 14, TextColor3 = COUL.gris })
	UI.lignes = cadre(UI.tableau, { Position = UDim2.fromOffset(20, 80), Size = UDim2.new(1, -40, 1, -96), BackgroundTransparency = 1 })
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, 4)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = UI.lignes
end

-- profil dans le lobby
do
	UI.profil = cadre(UI.lobby, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 24, 0.5, 0), Size = UDim2.fromOffset(270, 230), BackgroundColor3 = COUL.panneau, BackgroundTransparency = 0.1 })
	arrondi(UI.profil, 14)
	contour(UI.profil, 2, COUL.dore, true)
	UI.pNom = texte(UI.profil, { Position = UDim2.fromOffset(18, 12), Size = UDim2.new(1, -36, 0, 20), Text = string.upper(joueur.DisplayName), TextSize = 16, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	UI.pNiveau = texte(UI.profil, { Position = UDim2.fromOffset(18, 32), Size = UDim2.new(1, -36, 0, 34), Text = "LEVEL 1", Font = POLICE.titre, TextSize = 32, TextColor3 = COUL.dore, TextXAlignment = Enum.TextXAlignment.Left })
	UI.pXpFond = arrondi(cadre(UI.profil, { Position = UDim2.fromOffset(18, 72), Size = UDim2.new(1, -36, 0, 12), BackgroundColor3 = Color3.fromRGB(70, 55, 45) }), 6)
	UI.pXpBarre = arrondi(cadre(UI.pXpFond, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = COUL.dore }), 6)
	UI.pXp = texte(UI.profil, { Position = UDim2.fromOffset(18, 86), Size = UDim2.new(1, -36, 0, 16), Text = "0 / 100 XP", TextSize = 13, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left })
	UI.pPieces = texte(UI.profil, { Position = UDim2.fromOffset(18, 108), Size = UDim2.new(1, -36, 0, 28), Text = "0 COINS", Font = POLICE.chiffre, TextSize = 24, TextXAlignment = Enum.TextXAlignment.Left })
	UI.pStats = texte(UI.profil, { Position = UDim2.fromOffset(18, 138), Size = UDim2.new(1, -36, 0, 18), Text = "", TextSize = 14, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left })
	UI.btnSkins = bouton(UI.profil, { Position = UDim2.new(0, 18, 1, -58), Size = UDim2.new(1, -36, 0, 42), Text = "SKINS", TextSize = 26 })
	arrondi(UI.btnSkins, 10)
end

-- boutique de skins
do
	UI.boutique = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0.92, 0, 0.84, 0), BackgroundColor3 = COUL.panneau, Visible = false })
	local limite = Instance.new("UISizeConstraint")
	limite.MaxSize = Vector2.new(640, 460)
	limite.Parent = UI.boutique
	arrondi(UI.boutique, 16)
	contour(UI.boutique, 3, COUL.dore, true)
	texte(UI.boutique, { Position = UDim2.fromOffset(20, 12), Size = UDim2.new(1, -40, 0, 40), Text = "REVOLVER SKINS", Font = POLICE.titre, TextSize = 32, TextColor3 = COUL.dore, TextXAlignment = Enum.TextXAlignment.Left })
	UI.bPieces = texte(UI.boutique, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -70, 0, 18), Size = UDim2.fromOffset(220, 30), Text = "0 COINS", Font = POLICE.chiffre, TextSize = 20, TextXAlignment = Enum.TextXAlignment.Right })
	UI.bFermer = bouton(UI.boutique, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 14), Size = UDim2.fromOffset(40, 40), Text = "X", BackgroundColor3 = COUL.rouge, TextColor3 = COUL.creme })
	arrondi(UI.bFermer, 10)
	UI.grille = Instance.new("ScrollingFrame")
	UI.grille.Position = UDim2.fromOffset(16, 64)
	UI.grille.Size = UDim2.new(1, -32, 1, -80)
	UI.grille.BackgroundTransparency = 1
	UI.grille.BorderSizePixel = 0
	UI.grille.ScrollBarThickness = 6
	UI.grille.AutomaticCanvasSize = Enum.AutomaticSize.Y
	UI.grille.CanvasSize = UDim2.new()
	UI.grille.Parent = UI.boutique
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.fromOffset(180, 214)
	g.CellPadding = UDim2.fromOffset(12, 12)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = UI.grille
end

-- écran de mort
do
	UI.mort = cadre(gui, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(60, 0, 0), BackgroundTransparency = 0.55, Visible = false })
	UI.mortTitre = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromOffset(700, 64), Text = "ELIMINATED", Font = POLICE.titre, TextSize = 60, TextColor3 = COUL.rouge })
	contour(UI.mortTitre, 3)
	UI.mortPar = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(700, 34), Text = "", Font = POLICE.titre, TextSize = 28 })
	contour(UI.mortPar, 2)
	UI.mortChrono = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.57), Size = UDim2.fromOffset(700, 26), Text = "", TextSize = 18, TextColor3 = COUL.gris })
end

-- écran de fin de manche
do
	UI.fin = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(460, 400), BackgroundColor3 = COUL.panneau, BackgroundTransparency = 0.05, Visible = false })
	arrondi(UI.fin, 16)
	contour(UI.fin, 3, COUL.dore, true)
	texte(UI.fin, { Position = UDim2.fromOffset(0, 14), Size = UDim2.new(1, 0, 0, 44), Text = "ROUND OVER", Font = POLICE.titre, TextSize = 42, TextColor3 = COUL.dore })
	UI.finGagnant = texte(UI.fin, { Position = UDim2.fromOffset(20, 62), Size = UDim2.new(1, -40, 0, 28), Text = "", Font = POLICE.titre, TextSize = 24 })
	UI.finListe = cadre(UI.fin, { Position = UDim2.fromOffset(30, 104), Size = UDim2.new(1, -60, 0, 200), BackgroundTransparency = 1 })
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = UI.finListe
	UI.finGains = texte(UI.fin, { Position = UDim2.new(0, 20, 1, -78), Size = UDim2.new(1, -40, 0, 30), Text = "", Font = POLICE.titre, TextSize = 26, TextColor3 = COUL.dore })
	UI.finRang = texte(UI.fin, { Position = UDim2.new(0, 20, 1, -46), Size = UDim2.new(1, -40, 0, 22), Text = "", TextSize = 16, TextColor3 = COUL.gris })
end

---------------------------------------------------------------------------
-- AFFICHAGES
---------------------------------------------------------------------------
local tweensTexte = {}
local function apparaitreTexte(label, texteAffiche, duree, couleur)
	label.Text = texteAffiche
	if couleur then label.TextColor3 = couleur end
	if tweensTexte[label] then tweensTexte[label]:Cancel() end
	label.TextTransparency = 0
	label.TextStrokeTransparency = 0.3
	local tw = TweenService:Create(label, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, duree or 1.5), { TextTransparency = 1, TextStrokeTransparency = 1 })
	tweensTexte[label] = tw
	tw:Play()
end

local function annoncer(t1, t2, couleur)
	apparaitreTexte(UI.annonce, t1, 1.4, couleur or COUL.creme)
	apparaitreTexte(UI.sousAnnonce, t2 or "", 1.4)
	UI.annonceEchelle.Scale = 1.35
	TweenService:Create(UI.annonceEchelle, TweenInfo.new(0.18, Enum.EasingStyle.Back), { Scale = 1 }):Play()
end

local function toast(msg, ok)
	apparaitreTexte(UI.toast, msg, 1.6, ok and COUL.vert or COUL.rouge)
end

local tweenHit
local function hitmarker(tete, tue)
	local c = tue and COUL.rouge or (tete and COUL.dore or Color3.new(1, 1, 1))
	for _, b in ipairs(UI.hitBarres) do b.BackgroundColor3 = c end
	UI.hit.GroupTransparency = 0
	local t = tue and 60 or 46
	UI.hit.Size = UDim2.fromOffset(t, t)
	if tweenHit then tweenHit:Cancel() end
	tweenHit = TweenService:Create(UI.hit, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { GroupTransparency = 1, Size = UDim2.fromOffset(36, 36) })
	tweenHit:Play()
end

local function majMunitions()
	local couteau = S.outil and S.outil.Name == "Knife"
	UI.nomArme.Text = couteau and "KNIFE" or "REVOLVER"
	UI.balles.Text = couteau and "-" or tostring(S.balles)
	UI.ballesMax.Visible = not couteau
	UI.balles.TextColor3 = (not couteau and S.balles <= 1) and COUL.rouge or COUL.creme
	for i, f in ipairs(UI.icones) do
		f.Visible = not couteau
		f.BackgroundTransparency = (i <= S.balles) and 0 or 0.8
	end
	UI.recharge.Visible = S.rechargeDebut ~= nil and not couteau
	if couteau then
		UI.indice.Text = ""
	elseif S.rechargeDebut then
		UI.indice.Text = "RELOADING..."
	elseif S.balles == 0 then
		UI.indice.Text = TACTILE and "TAP R TO RELOAD" or "PRESS R TO RELOAD"
	else
		UI.indice.Text = ""
	end
end

local function majVie()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local p = math.clamp(hum.Health / math.max(1, hum.MaxHealth), 0, 1)
	UI.vieTexte.Text = tostring(math.ceil(hum.Health))
	TweenService:Create(UI.vieBarre, TweenInfo.new(0.15), { Size = UDim2.fromScale(p, 1) }):Play()
	UI.vieBarre.BackgroundColor3 = p > 0.5 and COUL.vert or (p > 0.25 and COUL.dore or COUL.rouge)
end

local ordreFeed = 0
local function ajouterKillFeed(tueur, victime, arme, tete)
	ordreFeed += 1
	local moi = joueur.DisplayName
	local function nomColore(n, defaut)
		return string.format('<font color="%s">%s</font>', n == moi and "#FFC446" or defaut, echapper(n))
	end
	local txt
	if tueur then
		txt = nomColore(tueur, "#FFFFFF")
			.. '  <font color="#B4A08C">[' .. (arme == "Knife" and "KNIFE" or "REVOLVER") .. "]</font>"
			.. (tete and '  <font color="#FF5544">[HEADSHOT]</font>' or "")
			.. "  " .. nomColore(victime, "#FF8C78")
	else
		txt = nomColore(victime, "#FF8C78") .. '  <font color="#B4A08C">died</font>'
	end
	local f = cadre(UI.feed, { Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 0.35, LayoutOrder = -ordreFeed })
	arrondi(f, 6)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = f
	texte(f, { Size = UDim2.fromScale(0, 1), AutomaticSize = Enum.AutomaticSize.X, RichText = true, Text = txt, TextSize = 15 })
	local entrees = {}
	for _, c in ipairs(UI.feed:GetChildren()) do
		if c:IsA("Frame") then table.insert(entrees, c) end
	end
	if #entrees > 6 then
		table.sort(entrees, function(a, b) return a.LayoutOrder < b.LayoutOrder end)
		entrees[#entrees]:Destroy()
	end
	task.delay(6, function()
		if f.Parent then f:Destroy() end
	end)
end

local function majTableau()
	for _, c in ipairs(UI.lignes:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	for i, s in ipairs(S.scores) do
		if i > 12 then break end
		local moi = (s.u == joueur.UserId)
		local ligne = cadre(UI.lignes, { Size = UDim2.new(1, 0, 0, 26), BackgroundColor3 = moi and Color3.fromRGB(90, 66, 30) or COUL.sombre, BackgroundTransparency = 0.3, LayoutOrder = i })
		arrondi(ligne, 6)
		texte(ligne, { Position = UDim2.fromOffset(10, 0), Size = UDim2.new(0.6, -10, 1, 0), Text = i .. ".  " .. tostring(s.n) .. (s.b and "  (bot)" or ""), TextSize = 15, TextColor3 = moi and COUL.dore or COUL.creme, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
		texte(ligne, { Position = UDim2.fromScale(0.6, 0), Size = UDim2.fromScale(0.2, 1), Text = tostring(s.k), Font = POLICE.chiffre, TextSize = 16 })
		texte(ligne, { Position = UDim2.fromScale(0.8, 0), Size = UDim2.fromScale(0.2, 1), Text = tostring(s.m), Font = POLICE.chiffre, TextSize = 16, TextColor3 = COUL.gris })
	end
end

local function lireScores()
	local brut = ReplicatedStorage:GetAttribute("Scores") or "[]"
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	S.scores = (ok and type(t) == "table") and t or {}
	if UI.tableau.Visible then majTableau() end
end
ReplicatedStorage:GetAttributeChangedSignal("Scores"):Connect(lireScores)
lireScores()

local function majProfil()
	local niv = joueur:GetAttribute("Niveau") or 1
	local xp = joueur:GetAttribute("Xp") or 0
	local xpMax = joueur:GetAttribute("XpMax") or 100
	UI.pNiveau.Text = "LEVEL " .. niv
	UI.pXp.Text = formater(xp) .. " / " .. formater(xpMax) .. " XP"
	UI.pXpBarre.Size = UDim2.fromScale(math.clamp(xp / math.max(1, xpMax), 0, 1), 1)
	UI.pPieces.Text = formater(joueur:GetAttribute("Pieces") or 0) .. " COINS"
	UI.pStats.Text = "WINS " .. formater(joueur:GetAttribute("Victoires") or 0) .. "   •   KILLS " .. formater(joueur:GetAttribute("KillsTotal") or 0)
end

---------------------------------------------------------------------------
-- BOUTIQUE
---------------------------------------------------------------------------
local skinsListe = {}
local cartes = {}

local function apercu(vp, id)
	vp:ClearAllChildren()
	local modele = modeles:FindFirstChild("Revolver_" .. id)
	if not modele then return end
	local m = Instance.new("Model")
	for _, p in ipairs(modele:GetChildren()) do
		if p:IsA("BasePart") then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if ch:IsA("WeldConstraint") then ch:Destroy() end
			end
			c.Anchored = true
			c.Parent = m
		end
	end
	m.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.CFrame = CFrame.lookAt(Vector3.new(6.2, 1.4, -0.4), Vector3.new(0, 0.25, -1.0))
	cam.Parent = vp
	vp.CurrentCamera = cam
end

local function majBoutique()
	local possedes = {}
	pcall(function() possedes = HttpService:JSONDecode(joueur:GetAttribute("Skins") or "{}") end)
	local equipe = joueur:GetAttribute("Skin")
	local niv = joueur:GetAttribute("Niveau") or 1
	local pieces = joueur:GetAttribute("Pieces") or 0
	UI.bPieces.Text = formater(pieces) .. " COINS"
	for id, c in pairs(cartes) do
		local s = c.skin
		c.bouton.AutoButtonColor = true
		if id == equipe then
			c.bouton.Text = "EQUIPPED"
			c.bouton.BackgroundColor3 = COUL.vert
			c.bouton.AutoButtonColor = false
			c.info.Text = "In use"
		elseif possedes[id] then
			c.bouton.Text = "EQUIP"
			c.bouton.BackgroundColor3 = COUL.creme
			c.info.Text = "Owned"
		elseif niv < s.niveau then
			c.bouton.Text = "LOCKED"
			c.bouton.BackgroundColor3 = COUL.gris
			c.bouton.AutoButtonColor = false
			c.info.Text = "Requires level " .. s.niveau
		else
			c.bouton.Text = "BUY  " .. formater(s.prix)
			c.bouton.BackgroundColor3 = pieces >= s.prix and COUL.dore or Color3.fromRGB(170, 110, 90)
			c.info.Text = formater(s.prix) .. " coins"
		end
	end
end

local function construireBoutique()
	for _, c in pairs(cartes) do c.cadre:Destroy() end
	cartes = {}
	for i, s in ipairs(skinsListe) do
		local carte = arrondi(cadre(UI.grille, { LayoutOrder = i, BackgroundTransparency = 0.2 }), 12)
		local vp = Instance.new("ViewportFrame")
		vp.Position = UDim2.fromOffset(8, 8)
		vp.Size = UDim2.new(1, -16, 0, 104)
		vp.BackgroundColor3 = Color3.fromRGB(64, 46, 32)
		vp.Ambient = Color3.fromRGB(170, 160, 150)
		vp.LightDirection = Vector3.new(-1, -1, -0.5)
		vp.Parent = carte
		arrondi(vp, 10)
		apercu(vp, s.id)
		texte(carte, { Position = UDim2.fromOffset(10, 116), Size = UDim2.new(1, -20, 0, 26), Text = string.upper(s.nom), Font = POLICE.titre, TextSize = 22, TextXAlignment = Enum.TextXAlignment.Left })
		local info = texte(carte, { Position = UDim2.fromOffset(10, 142), Size = UDim2.new(1, -20, 0, 18), Text = "", TextSize = 13, TextColor3 = COUL.gris, TextXAlignment = Enum.TextXAlignment.Left })
		local b = arrondi(bouton(carte, { Position = UDim2.new(0, 10, 1, -44), Size = UDim2.new(1, -20, 0, 34), Text = "", TextSize = 18 }), 8)
		b.Activated:Connect(function()
			local possedes = {}
			pcall(function() possedes = HttpService:JSONDecode(joueur:GetAttribute("Skins") or "{}") end)
			if joueur:GetAttribute("Skin") == s.id then return end
			jouerSon("clic")
			local ok, msg = R.Boutique:InvokeServer(possedes[s.id] and "Equiper" or "Acheter", s.id)
			toast(msg or "", ok)
			majBoutique()
		end)
		cartes[s.id] = { cadre = carte, info = info, bouton = b, skin = s }
	end
	majBoutique()
end

local function lireSkins()
	local brut = ReplicatedStorage:GetAttribute("Skins")
	if not brut then return end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if ok and type(t) == "table" then
		skinsListe = t
		construireBoutique()
	end
end
ReplicatedStorage:GetAttributeChangedSignal("Skins"):Connect(lireSkins)
lireSkins()

local function fermerBoutique() UI.boutique.Visible = false end
UI.btnSkins.Activated:Connect(function()
	jouerSon("clic")
	UI.boutique.Visible = not UI.boutique.Visible
	majBoutique()
end)
UI.bFermer.Activated:Connect(fermerBoutique)

for _, nom in ipairs({ "Pieces", "Niveau", "Xp", "XpMax", "Skins", "Skin", "Victoires", "KillsTotal" }) do
	joueur:GetAttributeChangedSignal(nom):Connect(function()
		majProfil()
		majBoutique()
	end)
end
majProfil()

---------------------------------------------------------------------------
-- VUE FPS (arme et bras dessinés devant la caméra)
---------------------------------------------------------------------------
local function detruireVue()
	if S.vue then
		S.vue.modele:Destroy()
		S.vue = nil
	end
end

local function construireVue(outil)
	detruireVue()
	if not S.enArene then return end
	local modele = modeles:FindFirstChild(outil.Name .. "_" .. tostring(outil:GetAttribute("Skin"))) or outil
	local handle = modele:FindFirstChild("Handle")
	if not handle then return end
	local m = Instance.new("Model")
	m.Name = "ArenaVueArme"
	local parts = {}
	local bout
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not ch:IsA("Attachment") then ch:Destroy() end
			end
			c.Anchored = true
			c.CanCollide = false
			c.CanQuery = false
			c.CanTouch = false
			c.CastShadow = false
			c.Parent = m
			table.insert(parts, { p = c, o = handle.CFrame:ToObjectSpace(p.CFrame), nom = p.Name })
			if p == handle then bout = c:FindFirstChild("Bout") end
		end
	end
	-- bras
	local perso = joueur.Character
	local peau = Color3.fromRGB(234, 184, 146)
	local main = perso and perso:FindFirstChild("RightHand")
	if main then peau = main.Color end
	local manche = Color3.fromRGB(78, 54, 38)
	local function membre(taille, couleur, mat, offset)
		local p = Instance.new("Part")
		p.Size = taille
		p.Color = couleur
		p.Material = mat
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Parent = m
		table.insert(parts, { p = p, o = offset, nom = "Bras" })
	end
	membre(Vector3.new(0.44, 0.44, 0.5), peau, Enum.Material.SmoothPlastic, CFrame.new(0, -0.05, 0.12))
	membre(Vector3.new(0.5, 0.5, 2.3), manche, Enum.Material.Fabric, CFrame.new(0.06, -0.12, 1.5))
	if outil.Name == "Revolver" then
		membre(Vector3.new(0.42, 0.42, 0.5), peau, Enum.Material.SmoothPlastic, CFrame.new(-0.24, -0.2, 0.1) * CFrame.Angles(0, 0.5, 0))
		membre(Vector3.new(0.5, 0.5, 2.3), manche, Enum.Material.Fabric, CFrame.new(-0.85, -0.38, 1.15) * CFrame.Angles(0, 0.55, 0))
	end
	m.Parent = camera
	S.vue = { modele = m, parts = parts, type = outil.Name, bout = bout, debut = os.clock() }
end

local function desequiper()
	if S.connexionOutil then
		S.connexionOutil:Disconnect()
		S.connexionOutil = nil
	end
	S.outil = nil
	S.partsOutil = {}
	detruireVue()
	majMunitions()
end

---------------------------------------------------------------------------
-- EFFETS
---------------------------------------------------------------------------
local function traceur(a, b)
	local d = (b - a).Magnitude
	if d < 0.5 then return end
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = Color3.fromRGB(255, 220, 140)
	p.Size = Vector3.new(0.07, 0.07, d)
	p.CFrame = CFrame.lookAt(a, b) * CFrame.new(0, 0, -d / 2)
	p.Parent = effetsLocaux
	TweenService:Create(p, TweenInfo.new(0.12), { Transparency = 1, Size = Vector3.new(0.02, 0.02, d) }):Play()
	Debris:AddItem(p, 0.15)
end

local function flash(position)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = Color3.fromRGB(255, 200, 90)
	p.Size = Vector3.new(0.6, 0.6, 0.6)
	p.CFrame = CFrame.new(position)
	p.Parent = effetsLocaux
	local l = Instance.new("PointLight")
	l.Range = 14
	l.Brightness = 3
	l.Color = Color3.fromRGB(255, 190, 100)
	l.Parent = p
	TweenService:Create(p, TweenInfo.new(0.07), { Transparency = 1, Size = Vector3.new(1.1, 1.1, 1.1) }):Play()
	Debris:AddItem(p, 0.08)
end

local function impact(point, inst, chair)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = chair and Enum.Material.Neon or Enum.Material.SmoothPlastic
	p.Color = chair and Color3.fromRGB(190, 25, 25) or ((inst and inst:IsA("BasePart")) and inst.Color or Color3.fromRGB(205, 175, 125))
	p.Size = Vector3.new(0.35, 0.35, 0.35)
	p.CFrame = CFrame.new(point)
	p.Parent = effetsLocaux
	TweenService:Create(p, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.new(1.5, 1.5, 1.5), Transparency = 1 }):Play()
	Debris:AddItem(p, 0.4)
end

---------------------------------------------------------------------------
-- TIR / COUTEAU / RECHARGE
---------------------------------------------------------------------------
local function demanderRecharge()
	if not S.enArene or S.mort or S.rechargeDebut or S.balles >= CFG.balles then return end
	if not S.outil or S.outil.Name ~= "Revolver" then return end
	R.Recharger:FireServer()
end

local function tirer()
	if not S.enArene or S.mort or not S.outil or S.outil.Name ~= "Revolver" then return end
	local t = os.clock()
	if t - S.dernierTir < CFG.cadence or S.rechargeDebut then return end
	if S.balles <= 0 then
		S.dernierTir = t
		jouerSon("vide")
		demanderRecharge()
		return
	end
	S.dernierTir = t
	S.balles -= 1
	majMunitions()
	local origine = camera.CFrame.Position
	local dir = camera.CFrame.LookVector
	paramsTir.FilterDescendantsInstances = { joueur.Character, camera, effetsLocaux }
	local res = workspace:Raycast(origine, dir * CFG.portee, paramsTir)
	local point = res and res.Position or (origine + dir * CFG.portee)
	R.Tir:FireServer(origine, dir, res and res.Instance or nil, point)
	S.recul = 1
	S.kick = math.rad(2.6)
	S.ecart = math.min(S.ecart + 14, 30)
	jouerSon("tir")
	local depart = (S.vue and S.vue.bout) and S.vue.bout.WorldPosition or origine
	traceur(depart, point)
	flash(depart)
	if res then impact(res.Position, res.Instance, false) end
end

local function couteau()
	if not S.enArene or S.mort or not S.outil or S.outil.Name ~= "Knife" then return end
	local t = os.clock()
	if t - S.dernierCouteau < CFG.couteau then return end
	S.dernierCouteau = t
	S.coupDebut = t
	jouerSon("couteau")
	R.Couteau:FireServer(camera.CFrame.LookVector)
end

local function action()
	if not S.outil then return end
	if S.outil.Name == "Revolver" then tirer() else couteau() end
end

local function equiper(outil)
	desequiper()
	S.outil = outil
	S.partsOutil = {}
	for _, p in ipairs(outil:GetDescendants()) do
		if p:IsA("BasePart") then table.insert(S.partsOutil, p) end
	end
	S.connexionOutil = outil.Activated:Connect(function()
		if not TACTILE then action() end
	end)
	construireVue(outil)
	jouerSon("sortir")
	majMunitions()
end

UI.btnTir.Activated:Connect(action)
UI.btnRecharge.Activated:Connect(demanderRecharge)

UserInputService.InputBegan:Connect(function(input, gpe)
	if input.KeyCode == Enum.KeyCode.Tab then
		UI.tableau.Visible = true
		majTableau()
		return
	end
	if gpe then return end
	if input.KeyCode == Enum.KeyCode.R then demanderRecharge() end
end)
UserInputService.InputEnded:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.Tab then UI.tableau.Visible = false end
end)

joueur:GetAttributeChangedSignal("Balles"):Connect(function()
	S.balles = joueur:GetAttribute("Balles") or S.balles
	majMunitions()
end)
joueur:GetAttributeChangedSignal("Recharge"):Connect(function()
	if joueur:GetAttribute("Recharge") then
		S.rechargeDebut = os.clock()
		jouerSon("recharge")
		task.delay(CFG.recharge * 0.75, function()
			if S.rechargeDebut then jouerSon("recharge") end
		end)
	else
		S.rechargeDebut = nil
		S.balles = joueur:GetAttribute("Balles") or S.balles
	end
	majMunitions()
end)

---------------------------------------------------------------------------
-- MODE ARÈNE / LOBBY
---------------------------------------------------------------------------
local function appliquerMode()
	S.enArene = joueur:GetAttribute("EnArene") == true
	UI.combat.Visible = S.enArene
	UI.lobby.Visible = not S.enArene
	if S.enArene then
		fermerBoutique()
		joueur.CameraMode = Enum.CameraMode.LockFirstPerson
		UserInputService.MouseIconEnabled = false
		camera.FieldOfView = 80
		if S.outil and not S.vue then construireVue(S.outil) end
	else
		detruireVue()
		joueur.CameraMode = Enum.CameraMode.Classic
		UserInputService.MouseIconEnabled = true
		camera.FieldOfView = 70
		-- on ressort la caméra de la tête
		joueur.CameraMinZoomDistance = 12
		task.delay(0.2, function() joueur.CameraMinZoomDistance = 0.5 end)
	end
end
joueur:GetAttributeChangedSignal("EnArene"):Connect(appliquerMode)
appliquerMode()

local function surPerso(perso)
	S.mort = false
	UI.mort.Visible = false
	desequiper()
	S.balles = joueur:GetAttribute("Balles") or CFG.balles
	S.rechargeDebut = nil
	local hum = perso:WaitForChild("Humanoid", 10)
	if not hum then return end
	hum.HealthChanged:Connect(majVie)
	majVie()
	hum.Died:Connect(function()
		S.mort = true
		detruireVue()
	end)
	perso.ChildAdded:Connect(function(o)
		if o:IsA("Tool") then equiper(o) end
	end)
	perso.ChildRemoved:Connect(function(o)
		if o == S.outil then desequiper() end
	end)
	for _, o in ipairs(perso:GetChildren()) do
		if o:IsA("Tool") then equiper(o) end
	end
	appliquerMode()
end
joueur.CharacterAdded:Connect(surPerso)
if joueur.Character then task.spawn(surPerso, joueur.Character) end

---------------------------------------------------------------------------
-- ÉVÉNEMENTS DU SERVEUR
---------------------------------------------------------------------------
R.Effet.OnClientEvent:Connect(function(type, modele, point, touche)
	if modele == joueur.Character then return end
	if type == "Tir" then
		local outil = modele and modele:FindFirstChild("Revolver")
		local h = outil and outil:FindFirstChild("Handle")
		local bout = h and h:FindFirstChild("Bout")
		local tete = modele and modele:FindFirstChild("Head")
		local depart = (bout and bout.WorldPosition) or (tete and tete.Position) or point
		traceur(depart, point)
		flash(depart)
		jouerSon("tir", depart)
		impact(point, nil, touche)
	elseif type == "Recharge" or type == "Couteau" then
		local r = modele and modele:FindFirstChild("HumanoidRootPart")
		if r then jouerSon(type == "Recharge" and "recharge" or "couteau", r.Position, 0.7) end
	end
end)

R.Touche.OnClientEvent:Connect(function(tete, tue)
	hitmarker(tete, tue)
	jouerSon(tue and "kill" or (tete and "tete" or "touche"))
end)

R.Degat.OnClientEvent:Connect(function(_, degats)
	UI.flash.BackgroundTransparency = math.clamp(0.75 - (degats or 0) / 250, 0.35, 0.8)
	TweenService:Create(UI.flash, TweenInfo.new(0.45), { BackgroundTransparency = 1 }):Play()
	S.kick -= math.rad(1.5)
end)

R.Kill.OnClientEvent:Connect(function(victime, tete, gain, serie)
	local sous = (tete and "HEADSHOT   " or "") .. "+" .. tostring(gain) .. " COINS"
	if serie and serie >= 2 then sous ..= "   x" .. serie end
	annoncer("ELIMINATED " .. string.upper(tostring(victime)), sous, tete and COUL.dore or COUL.creme)
end)

R.KillFeed.OnClientEvent:Connect(ajouterKillFeed)

R.Message.OnClientEvent:Connect(function(msg)
	apparaitreTexte(UI.bandeau, msg, 2.5, COUL.dore)
end)

R.Niveau.OnClientEvent:Connect(function(niveau, bonus)
	apparaitreTexte(UI.niveau, "LEVEL UP!", 2, COUL.dore)
	apparaitreTexte(UI.niveauSous, "LEVEL " .. niveau .. "   +" .. tostring(bonus) .. " COINS", 2, COUL.creme)
	jouerSon("niveau")
end)

R.Mort.OnClientEvent:Connect(function(tueur, delai)
	S.mort = true
	UI.mort.Visible = true
	UI.mortPar.Text = tueur and ("BY " .. string.upper(tueur)) or ""
	task.spawn(function()
		for i = math.ceil(delai or CFG.reapparition), 1, -1 do
			if not UI.mort.Visible then return end
			UI.mortChrono.Text = "RESPAWN IN " .. i
			task.wait(1)
		end
	end)
end)

R.Fin.OnClientEvent:Connect(function(data)
	UI.mort.Visible = false
	for _, c in ipairs(UI.finListe:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	if data.gagnant then
		UI.finGagnant.Text = "WINNER: " .. string.upper(data.gagnant) .. "  (" .. tostring(data.killsGagnant) .. " KILLS)"
	else
		UI.finGagnant.Text = "NO WINNER"
	end
	for i, s in ipairs(data.top or {}) do
		local ligne = arrondi(cadre(UI.finListe, { Size = UDim2.new(1, 0, 0, 32), BackgroundTransparency = 0.3, LayoutOrder = i }), 8)
		texte(ligne, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(0.7, -12, 1, 0), Text = i .. ".  " .. tostring(s.n) .. (s.b and "  (bot)" or ""), Font = POLICE.titre, TextSize = 20, TextColor3 = i == 1 and COUL.dore or COUL.creme, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
		texte(ligne, { Position = UDim2.fromScale(0.7, 0), Size = UDim2.new(0.3, -12, 1, 0), Text = tostring(s.k) .. " / " .. tostring(s.m), Font = POLICE.chiffre, TextSize = 18, TextXAlignment = Enum.TextXAlignment.Right })
	end
	UI.finGains.Text = (data.pieces or 0) > 0 and ("+" .. data.pieces .. " COINS     +" .. tostring(data.xp) .. " XP") or ""
	UI.finRang.Text = data.rang and ("You finished #" .. data.rang) or ""
	UI.fin.Visible = true
	task.delay(data.duree or 8, function() UI.fin.Visible = false end)
end)

---------------------------------------------------------------------------
-- CHRONO ET INFOS DU HAUT
---------------------------------------------------------------------------
task.spawn(function()
	while true do
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		local fin = ReplicatedStorage:GetAttribute("Fin") or 0
		local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
		local mmss = string.format("%d:%02d", reste // 60, reste % 60)
		if etat == "Manche" then
			UI.chrono.Text = mmss
			local premier = S.scores[1]
			if premier and premier.k > 0 then
				UI.info.Text = "FIRST TO " .. CFG.killsVictoire .. " KILLS   •   LEADER: " .. string.upper(tostring(premier.n)) .. " (" .. premier.k .. ")"
			else
				UI.info.Text = "FIRST TO " .. CFG.killsVictoire .. " KILLS"
			end
		elseif etat == "Pause" then
			UI.chrono.Text = "NEXT ROUND IN " .. mmss
			UI.info.Text = "FREE FOR ALL   •   REVOLVER & KNIFE"
		elseif etat == "Fin" then
			UI.chrono.Text = "ROUND OVER"
			UI.info.Text = ""
		else
			UI.chrono.Text = "WAITING FOR PLAYERS..."
			UI.info.Text = ""
		end
		task.wait(0.2)
	end
end)

---------------------------------------------------------------------------
-- BOUCLE DE RENDU : vue FPS, recul, viseur
---------------------------------------------------------------------------
RunService:BindToRenderStep("ArenaVue", Enum.RenderPriority.Camera.Value + 1, function(dt)
	S.recul *= math.exp(-dt * 14)
	S.kick *= math.exp(-dt * 11)
	S.ecart *= math.exp(-dt * 8)
	if S.enArene and math.abs(S.kick) > 0.0005 then
		camera.CFrame = camera.CFrame * CFrame.Angles(S.kick, 0, 0)
	end

	-- vitesse du perso (balancement + viseur)
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	local vitesse = 0
	if hrp then
		local v = hrp.AssemblyLinearVelocity
		vitesse = Vector3.new(v.X, 0, v.Z).Magnitude
	end

	-- viseur qui s'écarte quand on tire / bouge
	local gap = 7 + S.ecart + math.min(vitesse, 20) * 0.25
	for _, b in ipairs(UI.branches) do
		b.f.Position = UDim2.new(0.5, b.d.X * gap, 0.5, b.d.Y * gap)
	end
	if S.rechargeDebut then
		UI.rechargeBarre.Size = UDim2.fromScale(math.clamp((os.clock() - S.rechargeDebut) / CFG.recharge, 0, 1), 1)
	end

	local vue = S.vue
	if not vue then return end
	for _, p in ipairs(S.partsOutil) do p.LocalTransparencyModifier = 1 end

	local t = os.clock()
	local delta = UserInputService:GetMouseDelta()
	local lissage = math.min(1, dt * 10)
	S.swayX += (math.clamp(-delta.X * 0.006, -0.15, 0.15) - S.swayX) * lissage
	S.swayY += (math.clamp(-delta.Y * 0.006, -0.12, 0.12) - S.swayY) * lissage
	local m = math.clamp(vitesse / 18, 0, 1.2)
	S.bobT += dt * (4 + 7 * m)
	local bob = CFrame.new(math.sin(S.bobT) * 0.045 * m, -math.abs(math.cos(S.bobT)) * 0.05 * m, 0)
	local sway = CFrame.Angles(S.swayY * 0.6, S.swayX, S.swayX * 0.8)

	local e = math.clamp((t - vue.debut) / 0.3, 0, 1)
	local inv = (1 - e) ^ 2
	local sortie = CFrame.new(0, -1.1 * inv, 0.3 * inv) * CFrame.Angles(-0.9 * inv, 0, 0)
	local recul = CFrame.new(0, 0.05 * S.recul, 0.32 * S.recul) * CFrame.Angles(0.5 * S.recul, 0, 0)

	local rech, spin = CFrame.new(), 0
	if S.rechargeDebut and vue.type == "Revolver" then
		local p = math.clamp((t - S.rechargeDebut) / CFG.recharge, 0, 1)
		local s = math.sin(p * math.pi)
		rech = CFrame.new(-0.25 * s, -0.2 * s, 0) * CFrame.Angles(0.35 * s, 0.25 * s, 1.0 * s)
		spin = p * math.pi * 6
	end
	local coup = CFrame.new()
	if S.coupDebut and vue.type == "Knife" then
		local p = (t - S.coupDebut) / 0.3
		if p < 1 then
			local s = math.sin(p * math.pi)
			coup = CFrame.new(-0.7 * s, 0.25 * s, -0.6 * s) * CFrame.Angles(-0.2 * s, 1.1 * s, -0.9 * s)
		else
			S.coupDebut = nil
		end
	end

	local base = vue.type == "Revolver" and CFrame.new(0.85, -0.95, -2.1) or (CFrame.new(1.0, -1.05, -1.9) * CFrame.Angles(0.15, 0.25, 0))
	local cf = camera.CFrame * base * bob * sway * sortie * recul * rech * coup
	for _, piece in ipairs(vue.parts) do
		local c = cf * piece.o
		if spin ~= 0 and piece.nom == "Barillet" then c = c * CFrame.Angles(spin, 0, 0) end
		piece.p.CFrame = c
	end
end)

print("[SIX SHOTS] Client prêt.")
