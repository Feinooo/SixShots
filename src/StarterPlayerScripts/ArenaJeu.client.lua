--[[
	SIX SHOTS — JEU
	LocalScript à mettre dans StarterPlayer > StarterPlayerScripts.

	En match : caméra FPS faite main (sensibilité réglable), visée (clic droit),
	sprint, glissade / accroupi (Ctrl), inspection (T), Sheriff (1) et couteau (2),
	recul + dispersion réalistes, effets (traçantes, flash, impacts, trous de balle),
	HUD moderne (réticule personnalisable, munitions, vie, armes, aides des touches,
	kill feed, indicateurs de dégâts), écran de mort, écran de fin, tableau des scores.
	Les réglages et les touches viennent du script ArenaMenu (attribut local « ReglagesActifs »).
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
local TextService = game:GetService("TextService")
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() camera = workspace.CurrentCamera end)

local dossierRemotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local RE = {}
for _, nom in ipairs({ "Tir", "Recharger", "Couteau", "Effet", "Touche", "Degat", "KillFeed", "Kill", "Mort", "Fin", "Message", "Niveau", "Reapparaitre" }) do
	RE[nom] = dossierRemotes:WaitForChild(nom)
end
local modeles = ReplicatedStorage:WaitForChild("ArenaModeles")

local CFG = { cadence = 0.42, recharge = 2, balles = 6, portee = 600, couteau = 0.55, killsVictoire = 25, reapparition = 3, vitesse = 16 }
local function lireConfig()
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Config") or "") end)
	if ok and type(t) == "table" then
		for k, v in pairs(t) do CFG[k] = v end
	end
end
lireConfig()
ReplicatedStorage:GetAttributeChangedSignal("Config"):Connect(lireConfig)

-- SONS : pour l'instant il n'y a QUE le son du kill. Tous les autres sons sont coupés.
-- Pour en remettre un, ajoute une ligne ici, par ex. : tir = { id = "rbxassetid://105921956799169", volume = 0.7, vitesse = 1 },
-- (anciens ID : tir 105921956799169, touche 72779866218488, tête 119784894042720)
local SONS = {
	-- fondu = secondes d'atténuation à la fin du son (il ne se coupe pas net)
	-- ids = plusieurs sons : un est tiré au hasard à chaque fois
	-- debut = secondes à sauter au début du son (si le fichier commence par un silence)
	kill = { ids = { "rbxassetid://126510074595652", "rbxassetid://92724668342418" }, volume = 0.8, vitesse = 1, fondu = 0.35, debut = 0 },
	-- anciens sons de kill : 6729922069, kill_son 99714359500650
}

-- Réglages (remplacés par ceux du menu dès qu'ils arrivent)
local REG = {
	sensi = 1, sensiVisee = 0.7, fov = 80, aides = true,
	viseurStyle = "Cross", viseurCouleur = "#FFFFFF", viseurTaille = 0.8, viseurEcart = 3, viseurEpaisseur = 2,
	viseurContour = true, viseurDynamique = true, volEffets = 0.8,
	touches = {
		Tirer = "MouseButton1", Viser = "MouseButton2", Recharger = "R", Glisser = "LeftControl",
		Inspecter = "T", Arme1 = "One", Arme2 = "Two", Sauter = "Space",
		Avancer = "W", Reculer = "S", Gauche = "A", Droite = "D", Scores = "Tab", Menu = "M",
	},
}
local NOMS_TOUCHES = {
	MouseButton1 = "LMB", MouseButton2 = "RMB", MouseButton3 = "MMB", LeftControl = "CTRL", RightControl = "RCTRL",
	LeftShift = "SHIFT", RightShift = "RSHIFT", Space = "SPACE", LeftAlt = "ALT", RightAlt = "RALT", Tab = "TAB",
	Return = "ENTER", CapsLock = "CAPS", Backspace = "BKSP", One = "1", Two = "2", Three = "3", Four = "4", Five = "5",
	Six = "6", Seven = "7", Eight = "8", Nine = "9", Zero = "0", Escape = "ESC",
}
local function nomTouche(b) return NOMS_TOUCHES[b or ""] or string.upper(tostring(b or "?")) end

local function estEnfonce(b)
	if type(b) ~= "string" then return false end
	if b:sub(1, 11) == "MouseButton" then
		local ok, t = pcall(function() return Enum.UserInputType[b] end)
		return ok and UserInputService:IsMouseButtonPressed(t) or false
	end
	local ok, kc = pcall(function() return Enum.KeyCode[b] end)
	return (ok and kc and UserInputService:IsKeyDown(kc)) or false
end

local function correspond(input, b)
	if type(b) ~= "string" then return false end
	if input.UserInputType == Enum.UserInputType.Keyboard then return input.KeyCode.Name == b end
	return input.UserInputType.Name == b
end

local CLAVIER = UserInputService.KeyboardEnabled
local TACTILE = UserInputService.TouchEnabled and not CLAVIER

local THEME = {
	fond = Color3.fromRGB(14, 15, 18), carte = Color3.fromRGB(22, 24, 29), carte2 = Color3.fromRGB(32, 35, 42),
	accent = Color3.fromRGB(255, 176, 32), texte = Color3.fromRGB(240, 242, 246), gris = Color3.fromRGB(150, 156, 168),
	vert = Color3.fromRGB(90, 210, 120), rouge = Color3.fromRGB(235, 72, 62),
}
local F = { titre = Enum.Font.GothamBlack, gras = Enum.Font.GothamBold, normal = Enum.Font.GothamMedium }

-- état du joueur local
local S = {
	enArene = false, mort = false, uiOuverte = false, attenteYaw = false,
	outil = nil, partsPerso = {},
	balles = 6, dernierTir = 0, dernierCouteau = 0, rechargeDebut = nil, coupDebut = nil, coteCoup = 1, inspectDebut = nil,
	viseMaintenu = false, viseMobile = false, vise = false, adsAlpha = 0,
	sprint = false, sprintMobile = false, sprintAlpha = 0, sprintBloque = 0,
	accroupi = false, accroupiMobile = false, glisse = nil, glisseRecharge = 0,
	yaw = 0, pitch = 0, recup = 0, bloom = 0, recul = 0, secousse = 0,
	bobT = 0, swayX = 0, swayY = 0, vue = nil, scores = {},
	hipBase = 2, hipActuel = 2, vitesseH = 0, auSol = true,
	toucheCamera = nil, toucheDelta = Vector2.zero, tueurPos = nil,
	strafe = 0, avance = 0, killPunch = 0, killCote = 1, pvAffiche = nil,
	rechargeDepart = nil, ballesAffichees = nil, murAlpha = 0,
	spec = nil, specIndex = 0, retourLobby = nil,
}

-- L'arme FPS est réduite ET rapprochée de la caméra dans la même proportion : à l'écran elle est
-- identique, mais elle ne dépasse plus dans les murs quand on est collé à un bord de la map.
local ECHELLE_VUE = 0.25

-- position de l'arme à la hanche (coordonnées caméra, avant ECHELLE_VUE)
local SHERIFF_HANCHE = CFrame.new(1.05, -1.25, -2.6) * CFrame.Angles(0.12, 0.24, 0.16)
-- COUTEAU : la main est en bas à droite, la lame part vers la gauche (vers le centre),
-- le plat de la lame face à toi et les dents du dos en bas (comme sur la capture)
-- (valeurs identiques à blender/couteau.py : COUTEAU_MAIN / COUTEAU_DIR)
local COUTEAU_MAIN = CFrame.new(0.98, -0.92, -2.65)
local COUTEAU_ROT
do
	local d = Vector3.new(-0.95, -0.22, -0.25).Unit -- direction de la lame vue de la caméra
	local z = -d
	local face = Vector3.new(0, 0, 1)
	local x = (face - d * face:Dot(d)).Unit
	COUTEAU_ROT = CFrame.fromMatrix(Vector3.zero, x, z:Cross(x), z)
end

-- GESTES (durées en secondes)
local DUREE_LANCER = 1.1      -- sortie du couteau : il part en l'air en tournant et on le rattrape
local LANCER_LACHE = 0.22     -- moment (0..1) où la main le lâche
local LANCER_ATTRAPE = 0.7    -- moment (0..1) où la main le rattrape
local DUREE_SORTIE_SHERIFF = 0.6
local DUREE_COUP = 0.45       -- coup de couteau : préparation, coup, accompagnement, retour

local function lancerEnCours()
	return S.vue ~= nil and S.vue.type == "Knife" and os.clock() - S.vue.debut < DUREE_LANCER * 0.78
end

local effetsLocaux = Instance.new("Folder")
effetsLocaux.Name = "ArenaEffetsLocaux"
effetsLocaux.Parent = workspace
local paramsTir = RaycastParams.new()
paramsTir.FilterType = Enum.RaycastFilterType.Exclude

-- contrôles de Roblox (coupés en match sur PC : on gère nous-mêmes les touches)
local controles
task.spawn(function()
	local ok, module = pcall(function()
		return require(joueur:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule"))
	end)
	if ok and module then controles = module:GetControls() end
end)
local function majControles()
	if not controles then return end
	if S.enArene and CLAVIER then controles:Disable() else controles:Enable() end
end

task.spawn(function()
	for _ = 1, 30 do
		local ok = pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.EmotesMenu, false)
		end)
		if ok then break end
		task.wait(0.5)
	end
end)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- sons préchargés au lancement : au moment du kill, on joue une copie déjà prête (pas de téléchargement)
local modelesSons = {}
local function modeleSon(id)
	local m = modelesSons[id]
	if not m then
		m = Instance.new("Sound")
		m.Name = "ArenaModeleSon"
		m.SoundId = id
		m.Parent = SoundService
		modelesSons[id] = m
	end
	return m
end
task.spawn(function()
	local aCharger = {}
	for _, s in pairs(SONS) do
		for _, id in ipairs(s.ids or { s.id }) do table.insert(aCharger, modeleSon(id)) end
	end
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(aCharger) end)
end)

-- PAS de son « ouhh » de Roblox à la mort (pour tous les persos) : on met le son « Died » à 0
local function couperSonMort(perso)
	local function verifier(o)
		if o:IsA("Sound") and o.Name == "Died" then o.Volume = 0 end
	end
	for _, o in ipairs(perso:GetDescendants()) do verifier(o) end
	perso.DescendantAdded:Connect(verifier)
end
local function brancherSonsJoueur(p)
	if p.Character then couperSonMort(p.Character) end
	p.CharacterAdded:Connect(couperSonMort)
end
for _, p in ipairs(Players:GetPlayers()) do brancherSonsJoueur(p) end
Players.PlayerAdded:Connect(brancherSonsJoueur)

local function jouerSon(nom, position, volumeMult)
	local s = SONS[nom]
	if not s then return end
	local id = s.ids and s.ids[math.random(1, #s.ids)] or s.id
	if not id or id == "" then return end
	local son = modeleSon(id):Clone() -- copie d'un son déjà chargé : il part tout de suite
	if s.debut and s.debut > 0 then son.TimePosition = s.debut end
	son.Volume = (s.volume or 0.5) * (volumeMult or 1) * (REG.volEffets or 0.8)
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
		son.RollOffMaxDistance = 300
		son.Parent = hote
	else
		son.Parent = SoundService
	end
	son:Play()
	Debris:AddItem(hote, 6)
	-- atténuation douce à la fin du son
	if s.fondu and s.fondu > 0 then
		task.spawn(function()
			if not son.IsLoaded then son.Loaded:Wait() end
			local duree = son.TimeLength / math.max(0.01, son.PlaybackSpeed)
			task.wait(math.max(0, duree - s.fondu))
			if son.Parent then
				TweenService:Create(son, TweenInfo.new(s.fondu, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play()
			end
		end)
	end
end

local function cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = THEME.carte
	for k, v in pairs(props) do f[k] = v end
	f.Parent = parent
	return f
end
local function texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = THEME.texte
	t.Font = F.gras
	t.TextSize = 16
	for k, v in pairs(props) do t[k] = v end
	t.Parent = parent
	return t
end
local function bouton(parent, props)
	local b = Instance.new("TextButton")
	b.BorderSizePixel = 0
	b.BackgroundColor3 = THEME.carte2
	b.TextColor3 = THEME.texte
	b.Font = F.titre
	b.TextSize = 16
	for k, v in pairs(props) do b[k] = v end
	b.Parent = parent
	return b
end
local function arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r or 8)
	c.Parent = o
	return o
end
local function contour(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 1
	s.Color = couleur or Color3.new(1, 1, 1)
	s.Transparency = transparence or 0.9
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
local function echapper(t)
	return (tostring(t):gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

-- réticule (même dessin que l'aperçu du menu)
local function construireViseur(parent, r)
	parent:ClearAllChildren()
	local ok, couleur = pcall(Color3.fromHex, r.viseurCouleur or "#00FF7F")
	if not ok then couleur = Color3.new(1, 1, 1) end
	local th = math.max(1, math.floor(r.viseurEpaisseur or 2))
	local L = math.max(2, math.floor(7 * (r.viseurTaille or 1)))
	local style = r.viseurStyle or "Cross"
	local elems = {}
	local function trait(w, h)
		local f = Instance.new("Frame")
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.BorderSizePixel = 0
		f.BackgroundColor3 = couleur
		f.Size = UDim2.fromOffset(w, h)
		f.Position = UDim2.fromScale(0.5, 0.5)
		f.Parent = parent
		if r.viseurContour then
			local s = Instance.new("UIStroke")
			s.Thickness = 1
			s.Color = Color3.new(0, 0, 0)
			s.Transparency = 0.3
			s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
			s.Parent = f
		end
		return f
	end
	if style == "Cross" or style == "Cross + Dot" or style == "T-Shape" then
		for _, d in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
			if not (style == "T-Shape" and d.Y == -1) then
				local f = (d.X == 0) and trait(th, L) or trait(L, th)
				table.insert(elems, { f = f, d = d })
			end
		end
	end
	if style == "Cross + Dot" or style == "Dot" or style == "Circle" then
		local taille = (style == "Dot") and th + 2 or th
		local f = trait(taille, taille)
		if style == "Dot" then arrondi(f, 99) end
	end
	local cercle
	if style == "Circle" then
		cercle = Instance.new("Frame")
		cercle.AnchorPoint = Vector2.new(0.5, 0.5)
		cercle.Position = UDim2.fromScale(0.5, 0.5)
		cercle.BackgroundTransparency = 1
		cercle.Parent = parent
		arrondi(cercle, 999)
		local s = Instance.new("UIStroke")
		s.Thickness = th
		s.Color = couleur
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Parent = cercle
	end
	return function(ecart)
		for _, e in ipairs(elems) do
			local off = ecart + L / 2
			e.f.Position = UDim2.new(0.5, e.d.X * off, 0.5, e.d.Y * off)
		end
		if cercle then
			local t = math.floor((ecart + L / 2) * 2)
			cercle.Size = UDim2.fromOffset(t, t)
		end
	end
end

---------------------------------------------------------------------------
-- HUD
---------------------------------------------------------------------------
local UI = {}
local gui = Instance.new("ScreenGui")
gui.Name = "ArenaHUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 1
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = joueur:WaitForChild("PlayerGui")

UI.combat = cadre(gui, { Name = "Combat", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
UI.flash = cadre(UI.combat, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(190, 20, 20), BackgroundTransparency = 1 })
UI.viseur = cadre(UI.combat, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(160, 160), BackgroundTransparency = 1 })
UI.viseurGroupe = Instance.new("CanvasGroup")
UI.viseurGroupe.Size = UDim2.fromScale(1, 1)
UI.viseurGroupe.BackgroundTransparency = 1
UI.viseurGroupe.Parent = UI.viseur
local majViseur = construireViseur(UI.viseurGroupe, REG)

-- hitmarker
do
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
			Size = UDim2.fromOffset(11, 2), Rotation = a, BackgroundColor3 = Color3.new(1, 1, 1),
		}))
	end
end

-- munitions (bas droite)
do
	UI.mun = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(1, 0) or Vector2.new(1, 1),
		Position = TACTILE and UDim2.new(1, -20, 0, 60) or UDim2.new(1, -32, 1, -76),
		Size = UDim2.fromOffset(210, 84), BackgroundTransparency = 1,
	})
	UI.nomArme = texte(UI.mun, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), Size = UDim2.fromOffset(200, 16), Text = "SHERIFF", Font = F.titre, TextSize = 13, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })
	UI.balles = texte(UI.mun, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -46, 0, 14), Size = UDim2.fromOffset(100, 48), Text = "6", Font = F.titre, TextSize = 46, TextXAlignment = Enum.TextXAlignment.Right })
	UI.ballesEchelle = Instance.new("UIScale")
	UI.ballesEchelle.Parent = UI.balles
	UI.ballesMax = texte(UI.mun, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 34), Size = UDim2.fromOffset(42, 24), Text = "/ 6", Font = F.titre, TextSize = 18, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })
	UI.pastilles = {}
	for i = 1, 6 do
		UI.pastilles[i] = arrondi(cadre(UI.mun, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -(i - 1) * 12, 0, 66), Size = UDim2.fromOffset(8, 4), BackgroundColor3 = THEME.texte }), 2)
	end
	UI.indice = texte(UI.mun, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 72), Size = UDim2.fromOffset(200, 14), Text = "", Font = F.titre, TextSize = 11, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
end

-- vie (bas gauche) : gros chiffre + barre moderne (dégâts = traînée blanche, soin = vert) + aides des touches au-dessus
do
	UI.vie = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(0, 0) or Vector2.new(0, 1),
		Position = TACTILE and UDim2.new(0, 20, 0, 60) or UDim2.new(0, 32, 1, -26),
		Size = UDim2.fromOffset(300, 44), BackgroundTransparency = 1,
	})
	UI.vieTexte = texte(UI.vie, { Position = UDim2.fromOffset(0, 2), Size = UDim2.fromOffset(68, 40), Text = "100", Font = F.titre, TextSize = 38, TextXAlignment = Enum.TextXAlignment.Left, TextStrokeTransparency = 0.75 })
	UI.vieEchelle = Instance.new("UIScale")
	UI.vieEchelle.Parent = UI.vieTexte
	texte(UI.vie, { Position = UDim2.fromOffset(76, 6), Size = UDim2.fromOffset(80, 12), Text = "HEALTH", Font = F.titre, TextSize = 10, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	UI.vieGain = texte(UI.vie, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 4), Size = UDim2.fromOffset(90, 16), Text = "", Font = F.titre, TextSize = 14, TextColor3 = THEME.vert, TextXAlignment = Enum.TextXAlignment.Right, TextTransparency = 1, TextStrokeTransparency = 1 })
	-- la barre (CanvasGroup = les coins arrondis coupent aussi le remplissage)
	UI.vieFond = Instance.new("CanvasGroup")
	UI.vieFond.Position = UDim2.fromOffset(76, 22)
	UI.vieFond.Size = UDim2.new(1, -76, 0, 14)
	UI.vieFond.BackgroundColor3 = Color3.fromRGB(12, 12, 16)
	UI.vieFond.BackgroundTransparency = 0.35
	UI.vieFond.BorderSizePixel = 0
	UI.vieFond.Parent = UI.vie
	arrondi(UI.vieFond, 4)
	contour(UI.vieFond, 1, Color3.new(1, 1, 1), 0.82)
	UI.vieTrace = cadre(UI.vieFond, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.45, ZIndex = 1 })
	UI.vieSoin = cadre(UI.vieFond, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = THEME.vert, BackgroundTransparency = 1, ZIndex = 2 })
	UI.vieBarre = cadre(UI.vieFond, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = THEME.texte, ZIndex = 3 })
	local g = Instance.new("UIGradient") -- reflet : haut clair, bas plus sombre
	g.Rotation = 90
	g.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(175, 178, 185))
	g.Parent = UI.vieBarre
	-- crans tous les 25 PV
	for i = 1, 3 do
		cadre(UI.vieFond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(i / 4, 0), Size = UDim2.new(0, 2, 1, 0), BackgroundColor3 = Color3.fromRGB(12, 12, 16), BackgroundTransparency = 0.25, ZIndex = 4 })
	end
	UI.aides = cadre(UI.combat, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 32, 1, -84), Size = UDim2.fromOffset(220, 200), BackgroundTransparency = 1, Visible = not TACTILE })
	local l = Instance.new("UIListLayout")
	l.VerticalAlignment = Enum.VerticalAlignment.Bottom
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0, 2)
	l.Parent = UI.aides
end

-- emplacements des armes (bas centre)
do
	UI.slots = cadre(UI.combat, {
		AnchorPoint = TACTILE and Vector2.new(0.5, 1) or Vector2.new(1, 1),
		Position = TACTILE and UDim2.new(0.5, 0, 1, -20) or UDim2.new(1, -32, 1, -24),
		Size = UDim2.fromOffset(236, 42), BackgroundTransparency = 1,
	})
	UI.slot = {}
	for i, info in ipairs({ { "Sheriff", "SHERIFF", "Arme1" }, { "Knife", "KNIFE", "Arme2" } }) do
		local f = arrondi(cadre(UI.slots, { Position = UDim2.fromOffset((i - 1) * 124, 0), Size = UDim2.fromOffset(112, 42), BackgroundTransparency = 0.35 }), 8)
		local trait = contour(f, 1, THEME.accent, 1)
		local cle = texte(f, { Position = UDim2.fromOffset(8, 4), Size = UDim2.fromOffset(40, 12), Text = "", Font = F.titre, TextSize = 10, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
		local nom = texte(f, { Position = UDim2.fromOffset(8, 16), Size = UDim2.new(1, -16, 0, 20), Text = info[2], Font = F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Left })
		if TACTILE then
			local b = bouton(f, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "" })
			UI["boutonSlot" .. i] = b
		end
		UI.slot[info[1]] = { cadre = f, trait = trait, cle = cle, nom = nom, action = info[3] }
	end
end

-- haut : classement en portraits (top 5 + toi) puis chrono
do
	UI.haut = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8), Size = UDim2.fromOffset(520, 100), BackgroundTransparency = 1, Visible = false })
	UI.portraits = cadre(UI.haut, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromOffset(0, 56), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local l = Instance.new("UIListLayout")
	l.FillDirection = Enum.FillDirection.Horizontal
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0, 6)
	l.Parent = UI.portraits
	UI.chrono = texte(UI.haut, { Position = UDim2.fromOffset(0, 60), Size = UDim2.new(1, 0, 0, 20), Text = "", Font = F.titre, TextSize = 18 })
	UI.carte = texte(UI.haut, { Position = UDim2.fromOffset(0, 80), Size = UDim2.new(1, 0, 0, 14), Text = "", Font = F.gras, TextSize = 11, TextColor3 = THEME.gris })
	for _, lab in ipairs({ UI.chrono, UI.carte }) do
		lab.TextStrokeTransparency = 0.6
	end
end

-- kill feed
do
	UI.feed = cadre(gui, { AnchorPoint = Vector2.new(1, 0), Position = TACTILE and UDim2.new(1, -20, 0, 160) or UDim2.new(1, -24, 0, 16), Size = UDim2.fromOffset(420, 200), BackgroundTransparency = 1 })
	local l = Instance.new("UIListLayout")
	l.HorizontalAlignment = Enum.HorizontalAlignment.Right
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0, 4)
	l.Parent = UI.feed
end

-- annonces
do
	local function etiquette(props)
		props.TextTransparency = 1
		props.TextStrokeTransparency = 1
		return texte(gui, props)
	end
	UI.annonce = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 90), Size = UDim2.fromOffset(600, 26), Text = "", Font = F.titre, TextSize = 22 })
	UI.annonceEchelle = Instance.new("UIScale")
	UI.annonceEchelle.Parent = UI.annonce
	UI.sousAnnonce = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 114), Size = UDim2.fromOffset(600, 18), Text = "", Font = F.titre, TextSize = 14, TextColor3 = THEME.accent })
	UI.bandeau = etiquette({ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 96), Size = UDim2.fromOffset(800, 24), Text = "", Font = F.titre, TextSize = 18, TextColor3 = THEME.accent })
	UI.niveau = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.28), Size = UDim2.fromOffset(600, 50), Text = "", Font = F.titre, TextSize = 42, TextColor3 = THEME.accent })
	UI.niveauSous = etiquette({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.28, 38), Size = UDim2.fromOffset(600, 24), Text = "", Font = F.titre, TextSize = 18 })
end

-- tableau des scores
do
	UI.tableau = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromOffset(500, 440), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.08, Visible = false })
	arrondi(UI.tableau, 14)
	contour(UI.tableau, 1, Color3.new(1, 1, 1), 0.85)
	texte(UI.tableau, { Position = UDim2.fromOffset(24, 16), Size = UDim2.new(1, -48, 0, 28), Text = "SCOREBOARD", Font = F.titre, TextSize = 22, TextXAlignment = Enum.TextXAlignment.Left })
	UI.tableauCarte = texte(UI.tableau, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 20), Size = UDim2.fromOffset(200, 20), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
	local entete = cadre(UI.tableau, { Position = UDim2.fromOffset(24, 56), Size = UDim2.new(1, -48, 0, 18), BackgroundTransparency = 1 })
	texte(entete, { Size = UDim2.fromScale(0.6, 1), Text = "PLAYER", TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	texte(entete, { Position = UDim2.fromScale(0.6, 0), Size = UDim2.fromScale(0.2, 1), Text = "KILLS", TextSize = 11, TextColor3 = THEME.gris })
	texte(entete, { Position = UDim2.fromScale(0.8, 0), Size = UDim2.fromScale(0.2, 1), Text = "DEATHS", TextSize = 11, TextColor3 = THEME.gris })
	UI.lignes = cadre(UI.tableau, { Position = UDim2.fromOffset(24, 80), Size = UDim2.new(1, -48, 1, -96), BackgroundTransparency = 1 })
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, 4)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = UI.lignes
end

-- écran de mort
do
	-- MODE SPECTATEUR : on voit le jeu (pas de voile rouge), infos en haut, joueur regardé en bas
	UI.mort = cadre(gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	-- bandeau sombre dégradé en bas pour lire les textes
	local bas = cadre(UI.mort, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 190), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0 })
	local g = Instance.new("UIGradient")
	g.Rotation = -90
	g.Transparency = NumberSequence.new(0.35, 1)
	g.Parent = bas
	UI.mortTitre = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 128), Size = UDim2.fromOffset(700, 40), Text = "ELIMINATED", Font = F.titre, TextSize = 36, TextColor3 = THEME.rouge, TextStrokeTransparency = 0.6 })
	UI.mortPar = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 166), Size = UDim2.fromOffset(700, 22), Text = "", Font = F.titre, TextSize = 18, TextStrokeTransparency = 0.6 })
	UI.mortPv = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 190), Size = UDim2.fromOffset(700, 16), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.gris, TextStrokeTransparency = 0.7 })
	-- bas : qui on regarde
	UI.specTag = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -134), Size = UDim2.fromOffset(700, 14), Text = "YOUR KILLER", Font = F.titre, TextSize = 12, TextColor3 = THEME.rouge, Visible = false })
	UI.specNom = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -100), Size = UDim2.fromOffset(700, 34), Text = "", Font = F.titre, TextSize = 30 })
	UI.specAide = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -80), Size = UDim2.fromOffset(700, 16), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.gris, RichText = true })
	UI.mortChrono = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -48), Size = UDim2.fromOffset(700, 20), Text = "", Font = F.titre, TextSize = 16, TextColor3 = THEME.accent })
	UI.mortAide = texte(UI.mort, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -26), Size = UDim2.fromOffset(700, 16), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.texte, RichText = true })
	-- sur mobile : toucher l'écran = joueur suivant, bouton RESPAWN = réapparaître dans le match
	UI.mortBouton = bouton(UI.mort, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", Visible = TACTILE })
	UI.mortLobby = arrondi(bouton(UI.mort, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -20, 1, -20), Size = UDim2.fromOffset(120, 44), Text = "RESPAWN", TextSize = 15, ZIndex = 2, Visible = TACTILE }), 10)
end

-- écran de fin de match
do
	UI.fin = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(480, 430), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.04, Visible = false })
	arrondi(UI.fin, 14)
	contour(UI.fin, 1, Color3.new(1, 1, 1), 0.85)
	UI.finTitre = texte(UI.fin, { Position = UDim2.fromOffset(0, 20), Size = UDim2.new(1, 0, 0, 40), Text = "MATCH OVER", Font = F.titre, TextSize = 36 })
	UI.finGagnant = texte(UI.fin, { Position = UDim2.fromOffset(20, 64), Size = UDim2.new(1, -40, 0, 22), Text = "", Font = F.gras, TextSize = 15, TextColor3 = THEME.gris })
	UI.finListe = cadre(UI.fin, { Position = UDim2.fromOffset(28, 100), Size = UDim2.new(1, -56, 0, 200), BackgroundTransparency = 1 })
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Parent = UI.finListe
	UI.finGains = texte(UI.fin, { Position = UDim2.new(0, 20, 1, -86), Size = UDim2.new(1, -40, 0, 26), Text = "", Font = F.titre, TextSize = 20, TextColor3 = THEME.accent })
	UI.finSuite = texte(UI.fin, { Position = UDim2.new(0, 20, 1, -54), Size = UDim2.new(1, -40, 0, 20), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.gris })
end

-- lignes de vitesse (glissade) : traits blancs qui filent du centre vers les bords
do
	UI.vitesseGroupe = Instance.new("CanvasGroup")
	UI.vitesseGroupe.Size = UDim2.fromScale(1, 1)
	UI.vitesseGroupe.BackgroundTransparency = 1
	UI.vitesseGroupe.GroupTransparency = 1
	UI.vitesseGroupe.Parent = UI.combat
	UI.lignesVitesse = {}
	for i = 1, 8 do
		local a = (i / 8) * math.pi * 2 + math.random() * 0.3
		local dx, dy = math.cos(a), math.sin(a)
		local f = cadre(UI.vitesseGroupe, {
			AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(3, 70 + math.random(0, 50)),
			Rotation = math.deg(a) + 90, BackgroundColor3 = Color3.new(1, 1, 1),
		})
		table.insert(UI.lignesVitesse, { f = f, dx = dx, dy = dy, r = 0.55 + math.random() * 0.45, v = 1.4 + math.random() * 1.2 })
	end
end

-- boutons tactiles
do
	local function rond(texteB, x, y, taille, couleur)
		local b = arrondi(bouton(UI.combat, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, x, 1, y), Size = UDim2.fromOffset(taille, taille), Text = texteB, TextSize = 13, BackgroundColor3 = couleur or THEME.carte2, BackgroundTransparency = 0.25, Visible = TACTILE }), taille / 2)
		return b
	end
	UI.mTir = rond("FIRE", -150, -150, 90, THEME.rouge)
	UI.mVise = rond("AIM", -40, -260, 64)
	UI.mRecharge = rond("R", -120, -260, 56)
	UI.mAccroupi = rond("SLIDE", -40, -40, 64)
end

---------------------------------------------------------------------------
-- AFFICHAGES
---------------------------------------------------------------------------
local tweens = {}
local function apparaitre(label, msg, duree, couleur)
	label.Text = msg
	if couleur then label.TextColor3 = couleur end
	if tweens[label] then tweens[label]:Cancel() end
	label.TextTransparency = 0
	label.TextStrokeTransparency = 0.5
	local tw = TweenService:Create(label, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, duree or 1.4), { TextTransparency = 1, TextStrokeTransparency = 1 })
	tweens[label] = tw
	tw:Play()
end

local tweenHit
local function hitmarker(tete, tue)
	local c = tue and THEME.rouge or (tete and THEME.accent or Color3.new(1, 1, 1))
	for _, b in ipairs(UI.hitBarres) do b.BackgroundColor3 = c end
	UI.hit.GroupTransparency = 0
	local t = tue and 56 or 44
	UI.hit.Size = UDim2.fromOffset(t, t)
	if tweenHit then tweenHit:Cancel() end
	tweenHit = TweenService:Create(UI.hit, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { GroupTransparency = 1, Size = UDim2.fromOffset(36, 36) })
	tweenHit:Play()
end

local function indicateurDegat(position)
	if not position then return end
	local versAtt = position - camera.CFrame.Position
	versAtt = Vector3.new(versAtt.X, 0, versAtt.Z)
	if versAtt.Magnitude < 0.1 then return end
	local look = camera.CFrame.LookVector
	local right = camera.CFrame.RightVector
	local a = math.atan2(versAtt.Unit:Dot(Vector3.new(right.X, 0, right.Z).Unit), versAtt.Unit:Dot(Vector3.new(look.X, 0, look.Z).Unit))
	local f = arrondi(cadre(UI.combat, {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, math.sin(a) * 120, 0.5, -math.cos(a) * 120),
		Size = UDim2.fromOffset(46, 6), Rotation = math.deg(a), BackgroundColor3 = THEME.rouge,
	}), 3)
	TweenService:Create(f, TweenInfo.new(1.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { BackgroundTransparency = 1 }):Play()
	Debris:AddItem(f, 1.3)
end

local function majMunitions()
	local couteau = S.outil and S.outil.Name == "Knife"
	UI.nomArme.Text = couteau and "KNIFE" or "SHERIFF"
	-- pendant la recharge, on affiche les balles qui reviennent une par une
	local n = (S.rechargeDebut and S.ballesAffichees) or S.balles
	UI.balles.Text = couteau and "" or tostring(n)
	UI.ballesMax.Visible = not couteau
	UI.balles.TextColor3 = (not couteau and n <= 1) and THEME.rouge or THEME.texte
	for i, f in ipairs(UI.pastilles) do
		f.Visible = not couteau
		f.BackgroundTransparency = (i <= n) and 0 or 0.75
	end
	if couteau then
		UI.indice.Text = ""
	elseif S.rechargeDebut then
		UI.indice.Text = "RELOADING"
	elseif S.balles == 0 then
		UI.indice.Text = TACTILE and "TAP R TO RELOAD" or ("PRESS " .. nomTouche(REG.touches.Recharger) .. " TO RELOAD")
	else
		UI.indice.Text = ""
	end
	for nom, s in pairs(UI.slot) do
		local actif = S.outil and S.outil.Name == nom
		s.trait.Transparency = actif and 0 or 1
		s.cadre.BackgroundTransparency = actif and 0.15 or 0.5
		s.nom.TextColor3 = actif and THEME.texte or THEME.gris
	end
end

local function majVie()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local pv = math.max(0, hum.Health)
	local p = math.clamp(pv / math.max(1, hum.MaxHealth), 0, 1)
	local avant = S.pvAffiche
	S.pvAffiche = pv
	UI.vieTexte.Text = tostring(math.ceil(pv))
	local couleur = p > 0.5 and THEME.texte or (p > 0.3 and THEME.accent or THEME.rouge)
	UI.vieBarre.BackgroundColor3 = couleur
	for _, tw in ipairs(UI.vieTweens or {}) do tw:Cancel() end
	local function tw(obj, info, props)
		local t = TweenService:Create(obj, info, props)
		table.insert(UI.vieTweens, t)
		t:Play()
	end
	UI.vieTweens = {}
	if avant and pv >= avant + 5 then
		-- SOIN (vol de vie sur un kill) : la partie gagnée s'allume en vert, la barre monte la rejoindre
		local gain = math.floor(pv - avant + 0.5)
		UI.vieSoin.Size = UDim2.fromScale(p, 1)
		UI.vieSoin.BackgroundTransparency = 0.1
		UI.vieTrace.Size = UDim2.fromScale(p, 1)
		tw(UI.vieBarre, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.08), { Size = UDim2.fromScale(p, 1) })
		tw(UI.vieSoin, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.5), { BackgroundTransparency = 1 })
		UI.vieTexte.TextColor3 = THEME.vert
		tw(UI.vieTexte, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.3), { TextColor3 = (p <= 0.3) and THEME.rouge or THEME.texte })
		UI.vieEchelle.Scale = 1.3
		tw(UI.vieEchelle, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
		UI.vieGain.Text = "+" .. gain .. " HP"
		UI.vieGain.TextTransparency = 0
		UI.vieGain.TextStrokeTransparency = 0.6
		UI.vieGain.Position = UDim2.new(1, 0, 0, 8)
		tw(UI.vieGain, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.new(1, 0, 0, 2) })
		tw(UI.vieGain, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.9), { TextTransparency = 1, TextStrokeTransparency = 1 })
	else
		-- DÉGÂTS : la barre tombe tout de suite, la traînée blanche suit un peu après
		UI.vieBarre.Size = UDim2.fromScale(p, 1)
		UI.vieSoin.BackgroundTransparency = 1
		UI.vieTexte.TextColor3 = (p <= 0.3) and THEME.rouge or THEME.texte
		if avant and pv < avant then
			tw(UI.vieTrace, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, 0.3), { Size = UDim2.fromScale(p, 1) })
			UI.vieEchelle.Scale = 1.15
			tw(UI.vieEchelle, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 })
		else
			UI.vieTrace.Size = UDim2.fromScale(p, 1)
		end
	end
end

-- une balle revient dans le barillet pendant la recharge : la pastille s'allume et le chiffre « saute »
local function popBalle(i)
	local f = UI.pastilles[i]
	if f then
		f.BackgroundColor3 = THEME.accent
		f.Size = UDim2.fromOffset(8, 9)
		TweenService:Create(f, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(8, 4), BackgroundColor3 = THEME.texte }):Play()
	end
	UI.ballesEchelle.Scale = 1.28
	TweenService:Create(UI.ballesEchelle, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

local function construireAides()
	for _, c in ipairs(UI.aides:GetChildren()) do
		if c:IsA("TextLabel") then c:Destroy() end
	end
	local T = REG.touches
	for i, a in ipairs({
		{ T.Tirer, "Shoot" }, { T.Viser, "Aim" }, { T.Recharger, "Reload" },
		{ T.Glisser, "Slide" }, { T.Inspecter, "Inspect" }, { T.Arme1, "Sheriff" }, { T.Arme2, "Knife" },
		{ T.Scores, "Scoreboard" }, { T.Menu, "Menu" },
	}) do
		texte(UI.aides, {
			Size = UDim2.new(1, 0, 0, 15), LayoutOrder = i, RichText = true, TextSize = 12, Font = F.gras,
			TextColor3 = Color3.fromRGB(215, 218, 225), TextTransparency = 0.15, TextStrokeTransparency = 0.7,
			TextXAlignment = Enum.TextXAlignment.Left,
			Text = '<font color="#FFB020">' .. echapper(nomTouche(a[1])) .. "</font>   " .. a[2],
		})
	end
	UI.aides.Visible = REG.aides and not TACTILE
	for _, s in pairs(UI.slot) do s.cle.Text = TACTILE and "" or nomTouche(T[s.action]) end
end

local function lireReglages()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) ~= "string" then return end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return end
	for k, v in pairs(t) do
		if k == "touches" and type(v) == "table" then
			for a, b in pairs(v) do REG.touches[a] = b end
		else
			REG[k] = v
		end
	end
	majViseur = construireViseur(UI.viseurGroupe, REG)
	construireAides()
	majMunitions()
end
joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(lireReglages)
lireReglages()
construireAides()

local ordreFeed = 0
local function ajouterKillFeed(tueur, victime, arme, tete)
	ordreFeed += 1
	local moi = joueur.DisplayName
	local function nomColore(n, defaut)
		return string.format('<font color="%s">%s</font>', n == moi and "#FFB020" or defaut, echapper(n))
	end
	local txt
	if tueur then
		txt = nomColore(tueur, "#FFFFFF") .. '  <font color="#8C92A0">' .. (arme == "Knife" and "KNIFE" or "SHERIFF") .. "</font>"
			.. (tete and '  <font color="#FF5544">HEADSHOT</font>' or "") .. "  " .. nomColore(victime, "#FF8C78")
	else
		txt = nomColore(victime, "#FF8C78") .. '  <font color="#8C92A0">died</font>'
	end
	local f = arrondi(cadre(UI.feed, { Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.35, LayoutOrder = -ordreFeed }), 6)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = f
	texte(f, { Size = UDim2.fromScale(0, 1), AutomaticSize = Enum.AutomaticSize.X, RichText = true, Text = txt, TextSize = 13 })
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
	UI.tableauCarte.Text = ReplicatedStorage:GetAttribute("Carte") or ""
	for i, s in ipairs(S.scores) do
		if i > 12 then break end
		local moi = (s.u == joueur.UserId)
		local ligne = arrondi(cadre(UI.lignes, { Size = UDim2.new(1, 0, 0, 26), BackgroundColor3 = moi and Color3.fromRGB(70, 52, 20) or THEME.carte, LayoutOrder = i }), 6)
		texte(ligne, { Position = UDim2.fromOffset(10, 0), Size = UDim2.new(0.6, -10, 1, 0), Text = i .. ".  " .. tostring(s.n) .. (s.b and "  (bot)" or ""), TextSize = 13, TextColor3 = moi and THEME.accent or THEME.texte, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
		texte(ligne, { Position = UDim2.fromScale(0.6, 0), Size = UDim2.fromScale(0.2, 1), Text = tostring(s.k), Font = F.titre, TextSize = 14 })
		texte(ligne, { Position = UDim2.fromScale(0.8, 0), Size = UDim2.fromScale(0.2, 1), Text = tostring(s.m), Font = F.titre, TextSize = 14, TextColor3 = THEME.gris })
	end
end

-- portraits du haut
local photos = {}
local function tuilePortrait(rang, s, estMoi, ordre)
	local f = arrondi(cadre(UI.portraits, { Size = UDim2.fromOffset(estMoi and 54 or 48, estMoi and 54 or 48), BackgroundColor3 = THEME.carte2, BackgroundTransparency = 0.1, LayoutOrder = ordre }), 6)
	contour(f, estMoi and 2 or 1, estMoi and THEME.accent or Color3.new(1, 1, 1), estMoi and 0 or 0.75)
	if s.u then
		local img = Instance.new("ImageLabel")
		img.Size = UDim2.fromScale(1, 1)
		img.BackgroundTransparency = 1
		img.Parent = f
		arrondi(img, 6)
		if photos[s.u] then
			img.Image = photos[s.u]
		else
			task.spawn(function()
				local ok, image = pcall(function()
					return Players:GetUserThumbnailAsync(s.u, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size100x100)
				end)
				if ok then
					photos[s.u] = image
					if img.Parent then img.Image = image end
				end
			end)
		end
	else
		texte(f, { Size = UDim2.fromScale(1, 1), Text = string.upper(string.sub(tostring(s.n), 1, 1)), Font = F.titre, TextSize = 22, TextColor3 = THEME.gris })
	end
	local r = texte(f, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -2, 1, 0), Size = UDim2.fromOffset(40, 16), Text = "#" .. rang, Font = F.titre, TextSize = 13, TextXAlignment = Enum.TextXAlignment.Right })
	r.TextStrokeTransparency = 0.2
	local k = texte(f, { Position = UDim2.fromOffset(3, 1), Size = UDim2.fromOffset(30, 14), Text = tostring(s.k), Font = F.titre, TextSize = 12, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Left })
	k.TextStrokeTransparency = 0.2
end

local function majPortraits()
	for _, c in ipairs(UI.portraits:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	local monRang
	for i, s in ipairs(S.scores) do
		if s.u == joueur.UserId then monRang = i end
	end
	for i = 1, math.min(5, #S.scores) do
		tuilePortrait(i, S.scores[i], i == monRang, i)
	end
	if monRang and monRang > 5 then
		cadre(UI.portraits, { Size = UDim2.fromOffset(2, 36), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.6, LayoutOrder = 6 })
		tuilePortrait(monRang, S.scores[monRang], true, 7)
	end
end

local function lireScores()
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Scores") or "[]") end)
	S.scores = (ok and type(t) == "table") and t or {}
	if UI.tableau.Visible then majTableau() end
	majPortraits()
end
ReplicatedStorage:GetAttributeChangedSignal("Scores"):Connect(lireScores)
lireScores()

---------------------------------------------------------------------------
-- VUE FPS (arme + bras)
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
	local bout, poignee
	local reflets, brillants = {}, {}
	-- le couteau est tourné dans la main (voir COUTEAU_ROT) ; le Sheriff garde son orientation
	local rotModele = (outil.Name == "Knife") and COUTEAU_ROT or CFrame.new()
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				-- on garde les repères et la texture de la lame (SurfaceAppearance)
				if not (ch:IsA("Attachment") or ch:IsA("SurfaceAppearance")) then ch:Destroy() end
			end
			c.Anchored = true
			c.CanCollide = false
			c.CanQuery = false
			c.CanTouch = false
			c.CastShadow = false
			c.Size = c.Size * ECHELLE_VUE
			for _, att in ipairs(c:GetChildren()) do
				if att:IsA("Attachment") then att.Position = att.Position * ECHELLE_VUE end
			end
			c.Parent = m
			table.insert(parts, { p = c, o = rotModele * handle.CFrame:ToObjectSpace(p.CFrame), nom = p.Name })
			if p == handle then
				bout = c:FindFirstChild("Bout")
				poignee = c
			end
			-- reflets du soleil (bandes « Reflet_1..6 ») et acier poli qui s'éclaire quand le soleil tape
			local n = tonumber(string.match(p.Name, "Reflet_(%d+)"))
			if n then
				c.Transparency = 1
				c.Material = Enum.Material.Neon
				c.Color = Color3.new(1, 1, 1)
				table.insert(reflets, { p = c, n = n })
			elseif string.find(p.Name, "Poli", 1, true) or string.find(p.Name, "Clair", 1, true) then
				table.insert(brillants, { p = c, couleur = c.Color, reflet = c.Reflectance })
			end
		end
	end
	local function piece(classe, taille, couleur, offset, nom)
		local p = Instance.new(classe)
		p.Size = taille * ECHELLE_VUE
		p.Color = couleur
		p.Material = Enum.Material.SmoothPlastic
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Parent = m
		table.insert(parts, { p = p, o = offset, nom = nom })
	end
	-- couleur de ton avatar (Body Colors)
	local perso = joueur.Character
	local peau = Color3.fromRGB(234, 184, 146)
	local couleurs = perso and perso:FindFirstChildOfClass("BodyColors")
	if couleurs then
		peau = couleurs.RightArmColor3
	else
		local mainReelle = perso and (perso:FindFirstChild("RightHand") or perso:FindFirstChild("Right Arm"))
		if mainReelle then peau = mainReelle.Color end
	end
	local couleurPoing = peau:Lerp(Color3.new(0, 0, 0), 0.18)
	-- BRAS façon low-poly (comme la capture) : gros avant-bras qui s'élargit vers le coude, poing qui tient l'arme.
	-- grip / versCoude sont en coordonnées CAMÉRA ; ref = position de base de l'arme (pour les convertir)
	-- BrasMesh (fait dans Blender, blender/couteau.py) : repère pris sur ses marqueurs Main / Coude / Haut
	local brasMesh = ReplicatedStorage:FindFirstChild("BrasMesh")
	local brasRepere, brasEchelle
	if brasMesh then
		local function trouver(n)
			for _, o in ipairs(brasMesh:GetDescendants()) do
				if o:IsA("BasePart") and string.find(o.Name, n, 1, true) then return o end
			end
		end
		local mMain, mCoude, mHaut = trouver("Marqueur_Main"), trouver("Marqueur_Coude"), trouver("Marqueur_Haut")
		if mMain and mCoude and mHaut then
			local z = (mCoude.Position - mMain.Position).Unit
			local y = mHaut.Position - mMain.Position
			y = (y - z * y:Dot(z)).Unit
			brasRepere = CFrame.fromMatrix(mMain.Position, y:Cross(z), y, z)
			brasEchelle = 4.8 / math.max(0.01, (mCoude.Position - mMain.Position).Magnitude)
		else
			brasMesh = nil
		end
	end
	local function bras(ref, grip, versCoude, nom, avecPoing)
		local W, H, E, L = 0.96, 0.93, 0.02, 4.6 -- bloc carré façon bras Roblox
		local e = versCoude.Unit
		if brasMesh then
			-- le poing (marqueur Main) est sur la prise, l'avant-bras part vers le coude
			local cadre = ref:Inverse() * CFrame.lookAt(grip, grip - e, Vector3.new(0, 1, 0))
			for _, src in ipairs(brasMesh:GetDescendants()) do
				if src:IsA("BasePart") and not string.find(src.Name, "Marqueur", 1, true)
					and (avecPoing or not string.find(src.Name, "Poing", 1, true)) then
					local p = src:Clone()
					for _, ch in ipairs(p:GetChildren()) do ch:Destroy() end
					local loc = brasRepere:ToObjectSpace(src.CFrame)
					p.Size = src.Size * brasEchelle * ECHELLE_VUE
					p.Color = peau
					p.Material = Enum.Material.SmoothPlastic
					if p:IsA("MeshPart") then p.TextureID = "" end
					p.Anchored = true
					p.CanCollide = false
					p.CanQuery = false
					p.CanTouch = false
					p.CastShadow = false
					p.Parent = m
					table.insert(parts, { p = p, o = cadre * CFrame.new(loc.Position * brasEchelle) * loc.Rotation, nom = nom })
				end
			end
			return
		end
		local debut = grip + e * (avecPoing and 0.26 or 0)
		local centre = debut + e * (L / 2)
		local o = ref:Inverse() * CFrame.lookAt(centre, centre - e, Vector3.new(0, 1, 0))
		piece("Part", Vector3.new(W, H, L), peau, o, nom)
		-- 4 biseaux : rien côté main, de plus en plus épais vers le coude
		piece("WedgePart", Vector3.new(W, E, L), peau, o * CFrame.new(0, H / 2 + E / 2, 0), nom)
		piece("WedgePart", Vector3.new(W, E, L), peau, o * CFrame.new(0, -(H / 2 + E / 2), 0) * CFrame.Angles(0, 0, math.pi), nom)
		piece("WedgePart", Vector3.new(H, E, L), peau, o * CFrame.new(W / 2 + E / 2, 0, 0) * CFrame.Angles(0, 0, -math.pi / 2), nom)
		piece("WedgePart", Vector3.new(H, E, L), peau, o * CFrame.new(-(W / 2 + E / 2), 0, 0) * CFrame.Angles(0, 0, math.pi / 2), nom)
		if avecPoing then
			piece("Part", Vector3.new(W * 0.92, H * 1.02, 0.5), couleurPoing, o * CFrame.new(0, 0, -L / 2 - 0.25), nom)
		end
	end
	if outil.Name == "Sheriff" then
		-- un seul bras (le droit), qui arrive d'en bas à droite et tient la crosse
		bras(SHERIFF_HANCHE, SHERIFF_HANCHE * Vector3.new(0, -0.12, 0.14), Vector3.new(0.9, -1.05, 1.5), "Bras", true)
	else
		-- bras droit qui tient le manche + bout du bras gauche dans le coin en bas à gauche
		-- (mêmes valeurs que blender/couteau.py, réglées sur la capture avec le rendu couteau_jeu.png)
		bras(COUTEAU_MAIN, COUTEAU_MAIN.Position + Vector3.new(0.24, 0.14, 0.05), Vector3.new(0.6, -0.75, 1.2), "Bras", true)
		bras(COUTEAU_MAIN, Vector3.new(-1.45, -1.35, -1.85), Vector3.new(-0.8, -0.9, 1.2), "BrasFixe", false)
	end
	S.ligneVisee = modele:GetAttribute("LigneVisee") or 0.87
	S.centreBarillet = modele:GetAttribute("CentreBarillet") or Vector3.new(0, 0.5, -0.42)
	m.Parent = camera
	table.sort(reflets, function(a, b) return a.n < b.n end)
	-- centre du couteau (point autour duquel il tourne quand on le lance en l'air), repère de la main
	local pivot = Vector3.new(-0.9, 0, 0)
	if outil.Name == "Knife" and bout then
		pivot = rotModele * (bout.Position / ECHELLE_VUE * 0.4)
	end
	S.vue = {
		modele = m, parts = parts, type = outil.Name, bout = bout, debut = os.clock(),
		poignee = poignee, reflets = reflets, brillants = brillants, pivot = pivot,
	}
end

local connexionsOutil = {}
local function desequiper()
	S.outil = nil
	S.inspectDebut = nil
	detruireVue()
	majMunitions()
end

local function equiper(outil)
	desequiper()
	S.outil = outil
	S.coupDebut = nil
	construireVue(outil)
	jouerSon("sortir")
	majMunitions()
end

local function equiperNom(nom)
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if not hum or S.mort then return end
	if S.outil and S.outil.Name == nom then return end
	local sac = joueur:FindFirstChildOfClass("Backpack")
	local outil = sac and sac:FindFirstChild(nom)
	if outil then hum:EquipTool(outil) end
end

---------------------------------------------------------------------------
-- EFFETS
---------------------------------------------------------------------------
local function partieEffet(taille, cf, couleur, mat, forme)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = mat or Enum.Material.Neon
	p.Parent = effetsLocaux
	return p
end

local function traceur(a, b)
	local d = (b - a).Magnitude
	if d < 1 then return end
	local p = partieEffet(Vector3.new(0.05, 0.05, d), CFrame.lookAt(a, b) * CFrame.new(0, 0, -d / 2), Color3.fromRGB(255, 225, 160))
	TweenService:Create(p, TweenInfo.new(0.09), { Transparency = 1, Size = Vector3.new(0.01, 0.01, d) }):Play()
	Debris:AddItem(p, 0.12)
end

local function flash(position, petit, echelle)
	local t = (petit and 0.25 or 0.5) * (echelle or 1)
	local p = partieEffet(Vector3.new(t, t, t), CFrame.new(position), Color3.fromRGB(255, 205, 110), Enum.Material.Neon, Enum.PartType.Ball)
	local l = Instance.new("PointLight")
	l.Range = 14
	l.Brightness = 3
	l.Color = Color3.fromRGB(255, 190, 110)
	l.Parent = p
	TweenService:Create(p, TweenInfo.new(0.06), { Transparency = 1, Size = Vector3.new(t * 2, t * 2, t * 2) }):Play()
	Debris:AddItem(p, 0.07)
	if petit then return end
	local fumee = partieEffet(Vector3.new(0.4, 0.4, 0.4), CFrame.new(position), Color3.fromRGB(200, 200, 200), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	fumee.Transparency = 0.6
	TweenService:Create(fumee, TweenInfo.new(0.5), { Transparency = 1, Size = Vector3.new(1.6, 1.6, 1.6), CFrame = CFrame.new(position + Vector3.new(0, 0.6, 0)) }):Play()
	Debris:AddItem(fumee, 0.55)
end

local function impact(point, normale, inst, chair)
	if chair then
		local p = partieEffet(Vector3.new(0.4, 0.4, 0.4), CFrame.new(point), Color3.fromRGB(170, 20, 20), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
		TweenService:Create(p, TweenInfo.new(0.3), { Size = Vector3.new(1.4, 1.4, 1.4), Transparency = 1 }):Play()
		Debris:AddItem(p, 0.35)
		return
	end
	local couleur = (inst and inst:IsA("BasePart")) and inst.Color or Color3.fromRGB(200, 180, 140)
	local poussiere = partieEffet(Vector3.new(0.3, 0.3, 0.3), CFrame.new(point), couleur, Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	TweenService:Create(poussiere, TweenInfo.new(0.4), { Size = Vector3.new(1.6, 1.6, 1.6), Transparency = 1 }):Play()
	Debris:AddItem(poussiere, 0.45)
	for _ = 1, 3 do
		local dir = (normale or Vector3.new(0, 1, 0)) + Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
		local e = partieEffet(Vector3.new(0.08, 0.08, 0.08), CFrame.new(point), Color3.fromRGB(255, 200, 100))
		TweenService:Create(e, TweenInfo.new(0.2), { CFrame = CFrame.new(point + dir.Unit * 1.5), Transparency = 1 }):Play()
		Debris:AddItem(e, 0.25)
	end
	if normale and inst and inst.Anchored then
		local trou = partieEffet(Vector3.new(0.22, 0.22, 0.04), CFrame.lookAt(point + normale * 0.02, point + normale * 1), Color3.fromRGB(20, 20, 20), Enum.Material.SmoothPlastic, Enum.PartType.Cylinder)
		trou.Size = Vector3.new(0.04, 0.22, 0.22)
		trou.CFrame = CFrame.lookAt(point + normale * 0.02, point + normale) * CFrame.Angles(0, math.pi / 2, 0)
		Debris:AddItem(trou, 10)
	end
end

---------------------------------------------------------------------------
-- TIR / COUTEAU / RECHARGE / INSPECTION
---------------------------------------------------------------------------
local function devier(dir, angle)
	if angle <= 0 then return dir end
	local cf = CFrame.lookAt(Vector3.zero, dir)
	local r = math.sqrt(math.random()) * angle
	local t = math.random() * math.pi * 2
	return (cf * CFrame.Angles(math.sin(t) * r, math.cos(t) * r, 0)).LookVector
end

-- précision parfaite : les balles partent toujours droit (saut, glissade, marche, hanche)
local function ecartActuel()
	return 0
end

local function enMatch()
	return ReplicatedStorage:GetAttribute("Etat") == "Match"
end

local function demanderRecharge()
	if not S.enArene or S.mort or S.rechargeDebut or S.balles >= CFG.balles then return end
	if not S.outil or S.outil.Name ~= "Sheriff" then return end
	S.inspectDebut = nil
	RE.Recharger:FireServer()
end

local function tirer()
	if not S.outil or S.outil.Name ~= "Sheriff" or not enMatch() then return end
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
	S.inspectDebut = nil
	if S.vue then S.vue.tourFini = true end -- tirer coupe le tour de l'arme
	S.sprintBloque = t + 0.45
	S.sprint = false
	majMunitions()
	local origine = camera.CFrame.Position
	local dir = devier(camera.CFrame.LookVector, ecartActuel())
	paramsTir.FilterDescendantsInstances = { joueur.Character, camera, effetsLocaux }
	local res = workspace:Raycast(origine, dir * CFG.portee, paramsTir)
	local point = res and res.Position or (origine + dir * CFG.portee)
	RE.Tir:FireServer(origine, dir, res and res.Instance or nil, point)
	local kick = S.vise and 0.03 or 0.045
	S.pitch += kick
	S.recup += kick * 0.7
	S.yaw += (math.random() - 0.5) * 0.016
	S.recul = 1
	S.bloom = math.min(S.bloom + 0.02, 0.06)
	S.secousse = 0.5
	jouerSon("tir")
	local depart = (S.vue and S.vue.bout) and S.vue.bout.WorldPosition or origine
	traceur(depart, point)
	flash(depart, true, (S.vue and S.vue.bout) and ECHELLE_VUE or 1) -- flamme à l'échelle de l'arme FPS
	if res then
		local o = res.Instance
		local chair = o and (o.Parent and o.Parent:FindFirstChildOfClass("Humanoid") or (o.Parent and o.Parent.Parent and o.Parent.Parent:FindFirstChildOfClass("Humanoid")))
		impact(res.Position, res.Normal, o, chair ~= nil)
	end
end

local function couteau()
	if not S.outil or S.outil.Name ~= "Knife" or not enMatch() then return end
	if lancerEnCours() then return end -- le couteau est encore en l'air
	local t = os.clock()
	if t - S.dernierCouteau < CFG.couteau then return end
	S.dernierCouteau = t
	S.coupDebut = t
	S.coteCoup = -S.coteCoup
	S.inspectDebut = nil
	jouerSon("couteau")
	RE.Couteau:FireServer(camera.CFrame.LookVector)
end

local function action()
	if S.mort or S.uiOuverte or not S.outil then return end
	if S.outil.Name == "Sheriff" then tirer() else couteau() end
end

local function inspecter()
	if not S.outil or S.mort or S.rechargeDebut or S.vise or lancerEnCours() then return end
	S.inspectDebut = os.clock()
end

local function appuiGlisser()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if not hum or not hrp or S.mort then return end
	if S.glisse then
		S.glisse = nil -- réappuyer pendant la glissade l'annule
		return
	end
	local vitesse = S.vitesseH
	if vitesse > 12 and S.auSol then -- pas de temps d'attente : on peut reglisser aussitôt
		local v = hrp.AssemblyLinearVelocity
		local plat = Vector3.new(v.X, 0, v.Z)
		if plat.Magnitude > 1 then
			-- vitesse de départ : 42, ou plus si on enchaîne juste après un slide-jump (on garde l'élan)
			local depart = 42
			if S.elan and os.clock() - S.elan.atterri < 0.35 then depart = math.max(depart, S.elan.vitesse) end
			S.glisse = { debut = os.clock(), dir = plat.Unit, vDepart = math.min(depart, 60) }
			S.elan = nil
			S.glisseRecharge = os.clock() + 1.2
			S.sprint = false
			jouerSon("glisse")
		end
	end
	-- pas d'accroupi : à l'arrêt, la touche ne fait rien
end

local function relacheGlisser() end

---------------------------------------------------------------------------
-- TOUCHES
---------------------------------------------------------------------------
-- JUMP PADS : quand ton perso touche un pad, il est propulsé vers la plateforme visée
local function brancherPad(pad)
	pad.Touched:Connect(function(touche)
		local perso = joueur.Character
		if not perso or not touche:IsDescendantOf(perso) or S.mort then return end
		if os.clock() < (S.padRecharge or 0) then return end
		local hrp = perso:FindFirstChild("HumanoidRootPart")
		if not hrp then return end
		S.padRecharge = os.clock() + 0.4
		S.padPoussee = pad:GetAttribute("Poussee") or Vector3.zero
		S.padFin = os.clock() + (pad:GetAttribute("Duree") or 0.8)
		S.glisse = nil
		hrp.AssemblyLinearVelocity = Vector3.new(S.padPoussee.X, pad:GetAttribute("Hauteur") or 80, S.padPoussee.Z)
	end)
end
for _, pad in ipairs(CollectionService:GetTagged("ArenaPad")) do brancherPad(pad) end
CollectionService:GetInstanceAddedSignal("ArenaPad"):Connect(brancherPad)

-- réapparaître dans le match (pendant le mode spectateur) ; sinon retour au lobby au bout de 10 s
local function demanderReapparition()
	if not S.mort or S.reapDemandee then return end
	S.reapDemandee = true
	UI.mortChrono.Text = "RESPAWNING..."
	RE.Reapparaitre:FireServer()
end

---------------------------------------------------------------------------
-- MODE SPECTATEUR (après la mort) : on suit ton tueur, clic gauche = joueur suivant
---------------------------------------------------------------------------
local function combattantsVivants()
	local liste = {}
	for _, p in ipairs(Players:GetPlayers()) do
		if p ~= joueur and p:GetAttribute("EnArene") and p.Character then table.insert(liste, p.Character) end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then
		for _, m in ipairs(bots:GetChildren()) do table.insert(liste, m) end
	end
	local vivants = {}
	for _, m in ipairs(liste) do
		local h = m:FindFirstChildOfClass("Humanoid")
		if h and h.Health > 0 and m:FindFirstChild("HumanoidRootPart") then table.insert(vivants, m) end
	end
	table.sort(vivants, function(a, b) return a.Name < b.Name end)
	return vivants
end

local function regarder(m)
	S.spec = m
	S.specPerdu = nil
	S.specSnap = true
	if m then
		local p = Players:GetPlayerFromCharacter(m)
		UI.specNom.Text = string.upper(p and p.DisplayName or m.Name)
		UI.specTag.Visible = (m == S.specTueur)
	else
		UI.specNom.Text = "NO ONE TO SPECTATE"
		UI.specTag.Visible = false
	end
end

local function specSuivant(sens)
	local l = combattantsVivants()
	if #l == 0 then regarder(nil) return end
	local i = table.find(l, S.spec) or 0
	i = (i - 1 + (sens or 1)) % #l + 1
	regarder(l[i])
end

-- caméra à la 3e personne derrière l'épaule du joueur regardé, sans passer à travers les murs
local function cameraSpectateur(dt)
	local m = S.spec
	local h = m and m.Parent and m:FindFirstChildOfClass("Humanoid")
	local r = m and m.Parent and m:FindFirstChild("HumanoidRootPart")
	if not (h and r and h.Health > 0) then
		-- il est mort / parti : on reste 1 seconde puis on passe au suivant
		S.specPerdu = S.specPerdu or os.clock()
		if os.clock() - S.specPerdu > 1 then specSuivant(1) end
		return
	end
	local look = r.CFrame.LookVector
	look = Vector3.new(look.X, 0, look.Z)
	look = look.Magnitude > 0.01 and look.Unit or Vector3.new(0, 0, -1)
	local droite = look:Cross(Vector3.yAxis)
	local tete = r.Position + Vector3.new(0, 1.6, 0)
	local voulu = tete - look * 7.5 + droite * 1.8 + Vector3.new(0, 1.4, 0)
	paramsTir.FilterDescendantsInstances = { m, joueur.Character, camera, effetsLocaux }
	local res = workspace:Raycast(tete, voulu - tete, paramsTir)
	if res then
		local d = (res.Position - tete).Magnitude
		voulu = tete + (voulu - tete).Unit * math.max(0.5, d - 0.6)
	end
	local cfV = CFrame.lookAt(voulu, tete + look * 8)
	if S.specSnap then
		camera.CFrame = cfV
		S.specSnap = false
	else
		camera.CFrame = camera.CFrame:Lerp(cfV, math.min(1, dt * 10))
	end
end

UserInputService.InputBegan:Connect(function(input, gpe)
	if not S.enArene then return end
	local T = REG.touches
	if S.mort and not gpe then
		if correspond(input, T.Sauter) then demanderReapparition() return end
		if correspond(input, T.Tirer) then specSuivant(1) return end
		if correspond(input, T.Viser) then specSuivant(-1) return end
	end
	if correspond(input, T.Menu) and not gpe then
		joueur:SetAttribute("DemandePause", os.clock())
		return
	end
	if correspond(input, T.Scores) and not gpe then
		UI.tableau.Visible = true
		majTableau()
		return
	end
	if gpe or S.uiOuverte then return end
	if correspond(input, T.Tirer) then action() end
	if correspond(input, T.Viser) then S.viseMaintenu = true end
	if correspond(input, T.Recharger) then demanderRecharge() end
	if correspond(input, T.Glisser) then appuiGlisser() end
	if correspond(input, T.Inspecter) then inspecter() end
	if correspond(input, T.Arme1) then equiperNom("Sheriff") end
	if correspond(input, T.Arme2) then equiperNom("Knife") end
end)

UserInputService.InputEnded:Connect(function(input)
	local T = REG.touches
	if correspond(input, T.Scores) then UI.tableau.Visible = false end
	if correspond(input, T.Viser) then S.viseMaintenu = false end
	if correspond(input, T.Glisser) then relacheGlisser() end
end)

UserInputService.InputChanged:Connect(function(input, gpe)
	if not S.enArene or gpe or S.uiOuverte then return end
	if input.UserInputType == Enum.UserInputType.MouseWheel then
		equiperNom((S.outil and S.outil.Name == "Sheriff") and "Knife" or "Sheriff")
	end
end)

-- caméra au doigt (moitié droite de l'écran)
UserInputService.TouchStarted:Connect(function(touch, gpe)
	if gpe or not S.enArene then return end
	if touch.Position.X > camera.ViewportSize.X * 0.35 then S.toucheCamera = touch end
end)
UserInputService.TouchMoved:Connect(function(touch)
	if touch == S.toucheCamera then
		S.toucheDelta += Vector2.new(touch.Delta.X, touch.Delta.Y)
	end
end)
UserInputService.TouchEnded:Connect(function(touch)
	if touch == S.toucheCamera then S.toucheCamera = nil end
end)

UI.mTir.Activated:Connect(action)
UI.mRecharge.Activated:Connect(demanderRecharge)
UI.mVise.Activated:Connect(function() S.viseMobile = not S.viseMobile end)
UI.mAccroupi.Activated:Connect(appuiGlisser)
UI.mortBouton.Activated:Connect(function() if S.mort then specSuivant(1) end end)
UI.mortLobby.Activated:Connect(demanderReapparition)
if UI.boutonSlot1 then UI.boutonSlot1.Activated:Connect(function() equiperNom("Sheriff") end) end
if UI.boutonSlot2 then UI.boutonSlot2.Activated:Connect(function() equiperNom("Knife") end) end

joueur:GetAttributeChangedSignal("Balles"):Connect(function()
	S.balles = joueur:GetAttribute("Balles") or S.balles
	majMunitions()
end)
joueur:GetAttributeChangedSignal("Recharge"):Connect(function()
	if joueur:GetAttribute("Recharge") then
		S.rechargeDebut = os.clock()
		S.rechargeDepart = S.balles
		S.ballesAffichees = S.balles
		S.douillesEjectees = false
		S.ejecterMaintenant = false
		S.inspectDebut = nil
		jouerSon("recharge")
		task.delay(CFG.recharge * 0.75, function()
			if S.rechargeDebut then jouerSon("recharge") end
		end)
	else
		S.rechargeDebut = nil
		local avant = S.ballesAffichees
		S.ballesAffichees = nil
		S.balles = joueur:GetAttribute("Balles") or S.balles
		-- si le serveur finit avant l'affichage, les dernières balles « arrivent » quand même
		if avant and S.balles > avant and not (S.outil and S.outil.Name == "Knife") then
			for i = avant + 1, S.balles do popBalle(i) end
		end
	end
	majMunitions()
end)
joueur:GetAttributeChangedSignal("UIOuverte"):Connect(function()
	S.uiOuverte = joueur:GetAttribute("UIOuverte") == true
	if S.uiOuverte then
		S.viseMaintenu = false
		UI.tableau.Visible = false
	end
end)

---------------------------------------------------------------------------
-- MODE ARÈNE / MENU + PERSONNAGE
---------------------------------------------------------------------------
local function appliquerMode()
	S.enArene = joueur:GetAttribute("EnArene") == true
	UI.combat.Visible = S.enArene and not S.mort
	UI.haut.Visible = S.enArene
	majControles()
	if S.enArene then
		if S.outil and not S.vue then construireVue(S.outil) end
	else
		detruireVue()
		UI.mort.Visible = false
		UI.tableau.Visible = false
	end
end
joueur:GetAttributeChangedSignal("EnArene"):Connect(appliquerMode)

local function surPerso(perso)
	S.mort = false
	S.glisse = nil
	S.accroupi = false
	S.accroupiMobile = false
	S.viseMobile = false
	S.rechargeDebut = nil
	S.ballesAffichees = nil
	S.pvAffiche = nil
	S.killPunch = 0
	S.murAlpha = 0
	S.spec = nil
	S.specTueur = nil
	S.mortId = nil
	S.tueurPos = nil
	S.recup = 0
	UI.mort.Visible = false
	desequiper()
	S.balles = joueur:GetAttribute("Balles") or CFG.balles
	S.partsPerso = {}
	local function ajouter(o)
		if o:IsA("BasePart") then table.insert(S.partsPerso, o) end
	end
	for _, o in ipairs(perso:GetDescendants()) do ajouter(o) end
	perso.DescendantAdded:Connect(ajouter)
	local hum = perso:WaitForChild("Humanoid", 10)
	if not hum then return end
	hum.HealthChanged:Connect(majVie)
	majVie()
	-- slide-jump aussi sur mobile (bouton saut de Roblox) : si on saute pendant une glissade, on garde l'élan
	hum.StateChanged:Connect(function(_, etat)
		if etat == Enum.HumanoidStateType.Jumping and S.glisse then
			S.elan = { dir = S.glisse.dir, vitesse = math.max(26, (S.glisse.vitesse or 30) * 1.1), debut = os.clock(), atterri = math.huge }
			S.glisse = nil
		end
	end)
	hum.Died:Connect(function()
		S.mort = true
		UI.combat.Visible = false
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
	-- on attend que le serveur ait placé le perso avant de prendre son orientation
	S.attenteYaw = true
	task.delay(0.25, function()
		local hrp = perso:FindFirstChild("HumanoidRootPart")
		if hrp then
			local look = hrp.CFrame.LookVector
			S.yaw = math.atan2(-look.X, -look.Z)
			S.pitch = 0
		end
		S.hipBase = hum.HipHeight
		S.hipActuel = hum.HipHeight
		S.attenteYaw = false
		-- poussière qui jaillit du sol devant toi pendant une glissade
		if hrp then
			local att = Instance.new("Attachment")
			att.Name = "ArenaGlisse"
			att.Position = Vector3.new(0, -(hum.HipHeight + hrp.Size.Y / 2) + 0.2, -1.2)
			att.Parent = hrp
			local pe = Instance.new("ParticleEmitter")
			pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
			pe.Color = ColorSequence.new(Color3.fromRGB(205, 195, 175))
			pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 2.4) })
			pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) })
			pe.Lifetime = NumberRange.new(0.3, 0.55)
			pe.Rate = 80
			pe.Speed = NumberRange.new(3, 7)
			pe.SpreadAngle = Vector2.new(55, 55)
			pe.EmissionDirection = Enum.NormalId.Top
			pe.Drag = 4
			pe.Enabled = false
			pe.Parent = att
			S.poussiere = pe
		end
	end)
	appliquerMode()
end
joueur.CharacterAdded:Connect(surPerso)
if joueur.Character then task.spawn(surPerso, joueur.Character) end
appliquerMode()

---------------------------------------------------------------------------
-- ÉVÉNEMENTS DU SERVEUR
---------------------------------------------------------------------------
RE.Effet.OnClientEvent:Connect(function(type, modele, point, touche, normale)
	if modele == joueur.Character then return end
	if type == "Tir" then
		local outil = modele and modele:FindFirstChild("Sheriff")
		local h = outil and outil:FindFirstChild("Handle")
		local bout = h and h:FindFirstChild("Bout")
		local tete = modele and modele:FindFirstChild("Head")
		local depart = (bout and bout.WorldPosition) or (tete and tete.Position) or point
		traceur(depart, point)
		flash(depart)
		jouerSon("tir", depart)
		local res
		if not touche and normale then
			paramsTir.FilterDescendantsInstances = { camera, effetsLocaux }
			res = workspace:Raycast(point + normale * 0.5, -normale, paramsTir)
		end
		impact(point, normale, res and res.Instance or nil, touche)
	elseif type == "Recharge" or type == "Couteau" then
		local r = modele and modele:FindFirstChild("HumanoidRootPart")
		if r then jouerSon(type == "Recharge" and "recharge" or "couteau", r.Position, 0.7) end
	end
end)

-- chiffre de dégâts à l'endroit touché : il apparaît, puis se CASSE en 2 moitiés qui s'écartent
-- 100 (tête) = doré et plus gros, 50 = rouge sang
local function nombreDegat(point, degats, tete)
	local ancre = partieEffet(Vector3.new(0.1, 0.1, 0.1), CFrame.new(point), Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	ancre.Transparency = 1
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(180, 80)
	bb.AlwaysOnTop = true
	bb.LightInfluence = 0
	local decalage = Vector3.new((math.random() - 0.5) * 1.2, 0.6, 0)
	bb.StudsOffsetWorldSpace = decalage
	bb.Adornee = ancre
	bb.Parent = ancre
	local boite = Instance.new("Frame")
	boite.Size = UDim2.fromScale(1, 1)
	boite.BackgroundTransparency = 1
	boite.Parent = bb
	local echelle = Instance.new("UIScale")
	echelle.Scale = 1.5
	echelle.Parent = boite
	local couleur = tete and Color3.fromRGB(255, 196, 40) or Color3.fromRGB(150, 8, 14)
	local contourCouleur = tete and Color3.fromRGB(90, 50, 0) or Color3.fromRGB(20, 0, 0)
	local taille = tete and 33 or 25 -- un peu plus petit qu'avant (40 / 30)
	-- le chiffre est coupé entre le 1er caractère et le reste : « 5 | 0 », « 1 | 00 »
	local texteComplet = tostring(degats)
	local morceaux = { string.sub(texteComplet, 1, 1), string.sub(texteComplet, 2) }
	local largeurs = {}
	for i, m in ipairs(morceaux) do
		largeurs[i] = TextService:GetTextSize(m, taille, F.titre, Vector2.new(400, 100)).X
	end
	local total = largeurs[1] + largeurs[2]
	local etiquettes = {}
	local x = -total / 2
	for i, m in ipairs(morceaux) do
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.AnchorPoint = Vector2.new(0, 0.5)
		t.Size = UDim2.fromOffset(largeurs[i] + 2, taille + 6)
		t.Position = UDim2.new(0.5, x, 0.5, 0)
		t.Text = m
		t.Font = F.titre
		t.TextSize = taille
		t.TextColor3 = couleur
		t.TextStrokeColor3 = contourCouleur
		t.TextStrokeTransparency = 0
		t.Parent = boite
		etiquettes[i] = { label = t, x = x }
		x += largeurs[i]
	end
	TweenService:Create(echelle, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TweenService:Create(bb, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { StudsOffsetWorldSpace = decalage + Vector3.new(0, 1.2, 0) }):Play()
	task.delay(0.3, function()
		if not boite.Parent then return end
		-- le 1er morceau tombe à gauche en tournant, le reste tombe à droite
		local chute = TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		for i, e in ipairs(etiquettes) do
			local sens = (i == 1) and -1 or 1
			TweenService:Create(e.label, chute, { Position = UDim2.new(0.5, e.x + sens * 20, 0.5, 46), Rotation = sens * 35 }):Play()
			TweenService:Create(e.label, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.15), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
		end
	end)
	Debris:AddItem(ancre, 1)
end

-- douilles qui tombent quand le barillet s'ouvre
local function ejecterDouilles(cfBarillet)
	for i = 0, 5 do
		local a = math.rad(i * 60)
		local pos = (cfBarillet * CFrame.new(math.sin(a) * 0.15, math.cos(a) * 0.15, 0.2)).Position
		local d = Instance.new("Part")
		d.Shape = Enum.PartType.Cylinder
		d.Size = Vector3.new(0.22, 0.08, 0.08)
		d.CFrame = CFrame.new(pos) * CFrame.Angles(0, math.pi / 2, 0)
		d.Color = Color3.fromRGB(205, 160, 60)
		d.Material = Enum.Material.Metal
		d.CanCollide = false
		d.CanQuery = false
		d.CanTouch = false
		d.CastShadow = false
		d.Massless = true
		d.Parent = effetsLocaux
		d.AssemblyLinearVelocity = camera.CFrame.LookVector * -1.5 + camera.CFrame.RightVector * (math.random() * 1.5 - 2.5) + Vector3.new(0, -3 - math.random() * 2, 0)
		d.AssemblyAngularVelocity = Vector3.new(math.random() * 20 - 10, math.random() * 20 - 10, math.random() * 20 - 10)
		Debris:AddItem(d, 1.2)
	end
end

RE.Touche.OnClientEvent:Connect(function(tete, tue, degats, point)
	hitmarker(tete, tue)
	-- headshot = « ding », sinon « tock » ; si ça tue, le carillon du kill s'ajoute par-dessus
	jouerSon(tete and "tete" or "touche")
	if tue then
		jouerSon("kill")
		-- KILL : coup de recul satisfaisant (caméra qui claque vers le haut, petit zoom, l'arme rue)
		S.killPunch = 1
		S.killCote = (math.random() < 0.5) and -1 or 1
		S.recul = math.max(S.recul, 1.5)
	end
	if point and degats then nombreDegat(point, degats, tete) end
end)

RE.Degat.OnClientEvent:Connect(function(position, degats)
	UI.flash.BackgroundTransparency = math.clamp(0.8 - (degats or 0) / 300, 0.45, 0.85)
	TweenService:Create(UI.flash, TweenInfo.new(0.4), { BackgroundTransparency = 1 }):Play()
	S.secousse = math.max(S.secousse, 0.8)
	indicateurDegat(position)
end)

RE.Kill.OnClientEvent:Connect(function(victime, tete, gain, serie)
	local sous = (tete and "HEADSHOT   " or "") .. "+" .. tostring(gain) .. " COINS"
	if serie and serie >= 2 then sous ..= "   STREAK " .. serie end
	apparaitre(UI.annonce, "ELIMINATED " .. string.upper(tostring(victime)), 1.3, tete and THEME.accent or THEME.texte)
	apparaitre(UI.sousAnnonce, sous, 1.3)
	UI.annonceEchelle.Scale = 1.3
	TweenService:Create(UI.annonceEchelle, TweenInfo.new(0.15, Enum.EasingStyle.Back), { Scale = 1 }):Play()
end)

RE.KillFeed.OnClientEvent:Connect(ajouterKillFeed)

RE.Message.OnClientEvent:Connect(function(msg)
	apparaitre(UI.bandeau, msg, 2.5, THEME.accent)
end)

RE.Niveau.OnClientEvent:Connect(function(niveau, bonus)
	apparaitre(UI.niveau, "LEVEL UP", 2, THEME.accent)
	apparaitre(UI.niveauSous, "LEVEL " .. niveau .. "   +" .. tostring(bonus) .. " COINS", 2, THEME.texte)
	jouerSon("niveau")
end)

RE.Mort.OnClientEvent:Connect(function(tueur, delai, positionTueur, pvTueur, modeleTueur)
	S.mort = true
	S.tueurPos = positionTueur
	S.specTueur = modeleTueur
	UI.combat.Visible = false
	UI.mort.Visible = true
	UI.mortPar.Text = tueur and ("BY " .. string.upper(tueur)) or ""
	UI.mortPv.Text = (tueur and pvTueur) and (string.upper(tueur) .. " HAD " .. pvTueur .. " HP LEFT") or ""
	S.reapDemandee = false
	local orange = '<font color="#FFB020">'
	UI.specAide.Text = TACTILE and "TAP THE SCREEN  -  NEXT PLAYER"
		or (orange .. nomTouche(REG.touches.Tirer) .. "</font>  NEXT PLAYER     " .. orange .. nomTouche(REG.touches.Viser) .. "</font>  PREVIOUS")
	UI.mortAide.Text = TACTILE and "" or (orange .. nomTouche(REG.touches.Sauter) .. "</font>  RESPAWN")
	-- on commence par regarder celui qui t'a tué
	if modeleTueur and modeleTueur.Parent and modeleTueur ~= joueur.Character then
		regarder(modeleTueur)
	else
		S.spec = nil
		specSuivant(1)
	end
	local id = {}
	S.mortId = id
	task.spawn(function()
		for i = math.ceil(delai or CFG.reapparition), 1, -1 do
			if not UI.mort.Visible or S.reapDemandee or S.mortId ~= id then return end
			UI.mortChrono.Text = "BACK TO LOBBY IN " .. i
			task.wait(1)
		end
		if UI.mort.Visible and S.mortId == id then UI.mortChrono.Text = "BACK TO LOBBY..." end
	end)
end)

RE.Fin.OnClientEvent:Connect(function(data)
	UI.mort.Visible = false
	for _, c in ipairs(UI.finListe:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	local gagne = data.rang == 1 and data.gagnant ~= nil
	UI.finTitre.Text = gagne and "VICTORY" or "MATCH OVER"
	UI.finTitre.TextColor3 = gagne and THEME.accent or THEME.texte
	UI.finGagnant.Text = data.gagnant and ("WINNER: " .. string.upper(data.gagnant) .. "  -  " .. tostring(data.killsGagnant) .. " KILLS  -  " .. tostring(data.carte)) or "NO WINNER"
	for i, s in ipairs(data.top or {}) do
		local ligne = arrondi(cadre(UI.finListe, { Size = UDim2.new(1, 0, 0, 32), BackgroundColor3 = THEME.carte, LayoutOrder = i }), 8)
		texte(ligne, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(0.7, -12, 1, 0), Text = i .. ".  " .. tostring(s.n) .. (s.b and "  (bot)" or ""), Font = F.titre, TextSize = 15, TextColor3 = i == 1 and THEME.accent or THEME.texte, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
		texte(ligne, { Position = UDim2.fromScale(0.7, 0), Size = UDim2.new(0.3, -12, 1, 0), Text = tostring(s.k) .. " / " .. tostring(s.m), Font = F.titre, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Right })
	end
	UI.finGains.Text = (data.pieces or 0) > 0 and ("+" .. data.pieces .. " COINS     +" .. tostring(data.xp) .. " XP") or ""
	local suite = data.suite or 0
	UI.finSuite.Text = (data.rang and ("You finished #" .. data.rang) or "") .. (suite > 0 and ("   -   WIN STREAK " .. suite) or "")
	UI.fin.Visible = true
	task.delay(data.duree or 10, function() UI.fin.Visible = false end)
end)

-- chrono + score en haut
task.spawn(function()
	while true do
		if S.enArene then
			local fin = ReplicatedStorage:GetAttribute("Fin") or 0
			local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
			UI.chrono.Text = string.format("%d:%02d", reste // 60, reste % 60)
			UI.carte.Text = string.upper(ReplicatedStorage:GetAttribute("Carte") or "") .. "  -  FIRST TO " .. CFG.killsVictoire
		end
		task.wait(0.2)
	end
end)

---------------------------------------------------------------------------
-- BOUCLE PRINCIPALE : caméra, déplacements, vue FPS, réticule
---------------------------------------------------------------------------
local function deplacer(dt, hum, hrp, fige)
	local T = REG.touches
	local x, z = 0, 0
	local actif = not S.uiOuverte and not fige and not S.mort
	if actif and CLAVIER then
		if estEnfonce(T.Avancer) then z += 1 end
		if estEnfonce(T.Reculer) then z -= 1 end
		if estEnfonce(T.Droite) then x += 1 end
		if estEnfonce(T.Gauche) then x -= 1 end
	end
	local avant = Vector3.new(-math.sin(S.yaw), 0, -math.cos(S.yaw))
	local droite = Vector3.new(math.cos(S.yaw), 0, -math.sin(S.yaw))
	local dir = avant * z + droite * x
	if dir.Magnitude > 1 then dir = dir.Unit end

	S.sprint = false -- pas de course : seulement la glissade

	local vitesse = CFG.vitesse
	if S.glisse then
		local p = (os.clock() - S.glisse.debut) / 0.9
		if p >= 1 or (not S.auSol and p > 0.3) then
			S.glisse = nil
			S.accroupi = false
		else
			-- la vitesse part de vDepart et redescend vers 20 (bien plus vite qu'en marchant)
			local v0 = S.glisse.vDepart or 42
			vitesse = v0 - (v0 - 20) * p
			S.glisse.vitesse = vitesse
			dir = S.glisse.dir
		end
	end
	if not S.glisse then
		if S.accroupi then
			vitesse = 8
		elseif S.vise then
			vitesse = 10.5
		elseif S.sprint then
			vitesse = 24
		end
	end
	if fige or S.uiOuverte then vitesse = fige and 0 or vitesse end
	hum.WalkSpeed = vitesse
	if CLAVIER or S.glisse then
		hum:Move(S.uiOuverte and Vector3.zero or dir, false)
	end
	if actif and CLAVIER and estEnfonce(T.Sauter) then
		-- SLIDE-JUMP : sauter pendant une glissade garde sa vitesse en l'air (+10 %)
		if S.glisse and S.auSol then
			S.elan = { dir = S.glisse.dir, vitesse = math.max(26, (S.glisse.vitesse or 30) * 1.1), debut = os.clock(), atterri = math.huge }
		end
		S.accroupi = false
		S.glisse = nil
		hum.Jump = true
	end
	local cibleHip = S.hipBase - ((S.accroupi or S.glisse) and 1.3 or 0)
	S.hipActuel += (cibleHip - S.hipActuel) * math.min(1, dt * 12)
	hum.HipHeight = S.hipActuel
end

---------------------------------------------------------------------------
-- GESTES HUMAINS : poses clés reliées par une courbe fluide (Catmull-Rom), pas d'arrêt sec.
-- pose = { moment 0..1, x, y, z, tangage, lacet, roulis } (repère de la main, vue caméra).
-- Pour le couteau (lame vers la gauche) : roulis négatif = la pointe monte.
---------------------------------------------------------------------------
local function poseCles(cles, p, cote)
	cote = cote or 1
	p = math.clamp(p, 0, 1)
	local i = 1
	while i < #cles - 1 and p > cles[i + 1][1] do i += 1 end
	local a, b = cles[i], cles[i + 1]
	local avant, apres = cles[math.max(1, i - 1)], cles[math.min(#cles, i + 2)]
	local u = math.clamp((p - a[1]) / math.max(1e-4, b[1] - a[1]), 0, 1)
	local v = {}
	for k = 2, 7 do
		local p0, p1, p2, p3 = avant[k], a[k], b[k], apres[k]
		v[k] = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)
	end
	-- cote = -1 : geste en miroir (gauche/droite)
	return CFrame.new(v[2] * cote, v[3], v[4]) * CFrame.Angles(v[5], v[6] * cote, v[7] * cote)
end

-- SORTIE DU COUTEAU : la main monte, donne un petit coup de poignet vers le haut et lâche le couteau,
-- se détend pendant qu'il tourne en l'air, remonte pour le cueillir, encaisse le choc puis se pose.
local CLES_LANCER = {
	{ 0.00, 0.2, -1.3, 0.3, -0.9, 0.2, 0.35 },     -- sous l'écran
	{ 0.13, 0.03, -0.14, 0.05, 0.08, 0, 0.1 },      -- elle monte vite
	{ 0.22, -0.05, 0.14, -0.05, 0.3, 0, -0.32 },    -- coup de poignet : on lâche
	{ 0.36, 0.07, -0.12, 0.06, -0.12, 0.05, 0.08 }, -- la main se détend, un peu plus bas
	{ 0.54, 0.02, -0.02, 0.02, 0, 0, 0 },
	{ 0.66, -0.03, 0.11, -0.02, 0.06, 0, -0.05 },   -- elle remonte pour cueillir le couteau
	{ 0.70, -0.03, 0.1, -0.02, 0.05, 0, -0.04 },    -- attrapé
	{ 0.80, 0.03, -0.14, 0.06, -0.14, 0, 0.14 },    -- le poids du couteau fait plonger la main
	{ 0.91, -0.01, 0.03, 0, 0.04, 0, -0.03 },       -- petit rebond
	{ 1.00, 0, 0, 0, 0, 0, 0 },
}
-- SORTIE DU SHERIFF : la main remonte du holster en tournant le poignet, dépasse un peu et se cale
local CLES_SORTIE_SHERIFF = {
	{ 0.00, 0.3, -1.25, 0.45, -1.05, 0.35, 0.55 },
	{ 0.32, 0.06, -0.18, 0.12, 0.28, 0.12, 0.16 },
	{ 0.58, -0.02, 0.04, -0.03, -0.07, -0.03, -0.05 },
	{ 0.80, 0.005, -0.012, 0.005, 0.02, 0.005, 0.012 },
	{ 1.00, 0, 0, 0, 0, 0, 0 },
}
-- COUP DE COUTEAU : on arme (main tirée en arrière, poignet cassé), coup rapide en travers,
-- accompagnement au bout du geste, retour en place
local CLES_COUP = {
	{ 0.00, 0, 0, 0, 0, 0, 0 },
	{ 0.2, 0.25, 0.12, 0.18, 0.1, -0.35, 0.35 },
	{ 0.42, -0.78, 0.18, -0.65, -0.2, 1.2, -0.95 },
	{ 0.58, -0.92, 0.04, -0.5, -0.26, 1.36, -1.05 },
	{ 0.8, -0.25, -0.05, -0.1, -0.05, 0.4, -0.3 },
	{ 1.00, 0, 0, 0, 0, 0, 0 },
}

RunService:BindToRenderStep("ArenaJeu", Enum.RenderPriority.Camera.Value + 1, function(dt)
	if not S.enArene then return end
	dt = math.min(dt, 0.1)
	S.recul *= math.exp(-dt * 14)
	S.bloom *= math.exp(-dt * 5)
	S.secousse *= math.exp(-dt * 9)
	S.killPunch *= math.exp(-dt * 6)
	-- courbe du kill : monte très vite puis redescend en douceur (0 -> 1 -> 0)
	local kick = 4 * S.killPunch * (1 - S.killPunch)

	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	local fige = ReplicatedStorage:GetAttribute("Etat") == "Fin"

	if S.uiOuverte then
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
	else
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		UserInputService.MouseIconEnabled = false
	end
	camera.CameraType = Enum.CameraType.Scriptable

	-- vise / états
	S.vise = (S.viseMaintenu or S.viseMobile) and S.outil ~= nil and S.outil.Name == "Sheriff" and not S.mort and not S.uiOuverte and not S.glisse and not fige
	if S.vise then S.inspectDebut = nil end
	S.adsAlpha += ((S.vise and 1 or 0) - S.adsAlpha) * math.min(1, dt * 14)
	local enElan = S.glisse ~= nil or (S.elan ~= nil and S.elan.atterri == math.huge)
	S.glisseAlpha = (S.glisseAlpha or 0) + (((enElan and 1) or 0) - (S.glisseAlpha or 0)) * math.min(1, dt * 12)
	if S.poussiere and S.poussiere.Parent then S.poussiere.Enabled = S.glisse ~= nil end
	-- lignes de vitesse sur les bords de l'écran pendant la glissade
	UI.vitesseGroupe.GroupTransparency = 1 - 0.75 * S.glisseAlpha
	if S.glisseAlpha > 0.02 then
		for _, l in ipairs(UI.lignesVitesse) do
			l.r += dt * l.v
			if l.r > 1 then l.r = 0.55 + math.random() * 0.1 end
			l.f.Position = UDim2.fromScale(0.5 + l.dx * l.r * 0.55, 0.5 + l.dy * l.r * 0.55)
			l.f.BackgroundTransparency = 0.2 + (1 - l.r) * 0.6
		end
	end
	S.sprintAlpha += ((S.sprint and 1 or 0) - S.sprintAlpha) * math.min(1, dt * 10)
	if hrp then
		local v = hrp.AssemblyLinearVelocity
		S.vitesseH = Vector3.new(v.X, 0, v.Z).Magnitude
	end
	-- déplacement gauche/droite et avant/arrière par rapport à là où on regarde (lissé)
	do
		local lat, av = 0, 0
		if hrp and not S.mort then
			local v = hrp.AssemblyLinearVelocity
			lat = v:Dot(Vector3.new(math.cos(S.yaw), 0, -math.sin(S.yaw))) / CFG.vitesse
			av = v:Dot(Vector3.new(-math.sin(S.yaw), 0, -math.cos(S.yaw))) / CFG.vitesse
		end
		local l = math.min(1, dt * 7)
		S.strafe += (math.clamp(lat, -1.2, 1.2) - S.strafe) * l
		S.avance += (math.clamp(av, -1.2, 1.2) - S.avance) * l
	end
	local etaitAuSol = S.auSol
	S.auSol = hum ~= nil and hum.FloorMaterial ~= Enum.Material.Air
	-- atterrissage : plus on est resté longtemps en l'air, plus les bras encaissent
	if not S.auSol and etaitAuSol then
		S.decollage = os.clock()
	elseif S.auSol and not etaitAuSol and S.decollage then
		local enAir = os.clock() - S.decollage
		if enAir > 0.2 then
			S.atterrissage = 1
			S.atterrissageForce = math.clamp(enAir / 0.9, 0.35, 1)
		end
		S.decollage = nil
	end
	S.atterrissage = (S.atterrissage or 0) * math.exp(-dt * 5)
	S.enAirAlpha = (S.enAirAlpha or 0) + (((S.auSol or S.mort) and 0 or 1) - (S.enAirAlpha or 0)) * math.min(1, dt * 6)

	-- rotation de la caméra
	local delta = Vector2.zero
	if not S.uiOuverte and not S.mort then
		delta = UserInputService:GetMouseDelta() + S.toucheDelta
		local facteur = 0.0022 * (REG.sensi or 1) * (S.vise and (REG.sensiVisee or 0.7) or 1)
		S.yaw -= delta.X * facteur
		S.pitch = math.clamp(S.pitch - delta.Y * facteur, -1.45, 1.45)
	end
	S.toucheDelta = Vector2.zero
	if S.recup > 0 then
		local r = math.min(S.recup, dt * 0.3)
		S.pitch -= r
		S.recup -= r
	end

	if hum and hrp and not S.mort then
		deplacer(dt, hum, hrp, fige)
		-- ÉLAN du slide-jump : en l'air on garde la vitesse de la glissade (on peut un peu tourner avec la souris)
		if S.elan then
			local en = S.elan
			local t0 = os.clock() - en.debut
			if S.auSol and t0 > 0.15 then
				if en.atterri == math.huge then en.atterri = os.clock() end
				-- un court instant après l'atterrissage pour enchaîner une glissade, puis l'élan s'arrête
				if os.clock() - en.atterri > 0.35 then S.elan = nil end
			else
				local avant = Vector3.new(-math.sin(S.yaw), 0, -math.cos(S.yaw))
				en.dir = (en.dir + (avant - en.dir) * math.min(1, dt * 1.5)).Unit
				local vit = en.vitesse * math.exp(-t0 * 0.25)
				local v = hrp.AssemblyLinearVelocity
				hrp.AssemblyLinearVelocity = Vector3.new(en.dir.X * vit, v.Y, en.dir.Z * vit)
			end
		end
		-- en vol après un jump pad : on garde la poussée horizontale (sinon Roblox la freine en l'air)
		if os.clock() < (S.padFin or 0) and S.padPoussee then
			local v = hrp.AssemblyLinearVelocity
			hrp.AssemblyLinearVelocity = Vector3.new(S.padPoussee.X, v.Y, S.padPoussee.Z)
		end
		if not S.attenteYaw then
			hum.AutoRotate = false
			hrp.CFrame = CFrame.new(hrp.Position) * CFrame.Angles(0, S.yaw, 0)
		end
		local pos = hrp.Position + Vector3.new(0, 1.55, 0)
		local t = os.clock()
		local secousse = CFrame.Angles(math.sin(t * 60) * 0.004 * S.secousse, math.cos(t * 55) * 0.004 * S.secousse, 0)
		local inclinaison = CFrame.Angles(0, 0, 0.09 * (S.glisseAlpha or 0))
		-- la caméra penche du côté où on se déplace (moins en visée)
		local penche = CFrame.Angles(0, 0, -0.03 * S.strafe * (1 - 0.6 * S.adsAlpha))
		-- coup de recul du kill : la caméra claque vers le haut et tourne un peu sur le côté
		local coupKill = CFrame.Angles(0.03 * kick, 0, 0.022 * kick * S.killCote)
		camera.CFrame = CFrame.new(pos) * CFrame.Angles(0, S.yaw, 0) * CFrame.Angles(S.pitch, 0, 0) * secousse * inclinaison * penche * coupKill
	elseif S.mort and UI.mort.Visible then
		cameraSpectateur(dt)
	end
	local enVol = os.clock() < (S.padFin or 0)
	local fovCible = (REG.fov or 80) * (1 - 0.28 * S.adsAlpha) * (1 + 0.1 * (S.glisseAlpha or 0)) * (enVol and 1.08 or 1)
	S.fovBase = S.fovBase or camera.FieldOfView
	S.fovBase += (fovCible - S.fovBase) * math.min(1, dt * 14)
	-- petit zoom « punch » sur un kill (appliqué par-dessus, sans fausser le lissage)
	camera.FieldOfView = S.fovBase * (1 - 0.07 * kick)

	for _, p in ipairs(S.partsPerso) do p.LocalTransparencyModifier = 1 end

	-- réticule
	local vs = camera.ViewportSize
	local pixels = 0
	if REG.viseurDynamique then
		pixels = math.tan(ecartActuel()) / math.tan(math.rad(camera.FieldOfView / 2)) * (vs.Y / 2)
	end
	majViseur((REG.viseurEcart or 4) + pixels)
	UI.viseurGroupe.GroupTransparency = math.clamp(S.adsAlpha * 1.6 + S.sprintAlpha * 0.7, 0, 1)
	-- RECHARGE : les balles reviennent une par une à droite, la dernière tombe pile à la fin
	if S.rechargeDebut and S.ballesAffichees and S.rechargeDepart then
		local p = (os.clock() - S.rechargeDebut) / CFG.recharge
		local manque = CFG.balles - S.rechargeDepart
		local n = S.rechargeDepart + math.floor(math.clamp((p - 0.25) / 0.75, 0, 1) * manque + 1e-6)
		if n > S.ballesAffichees then
			local couteau = S.outil and S.outil.Name == "Knife"
			for i = S.ballesAffichees + 1, n do
				if not couteau then popBalle(i) end
			end
			S.ballesAffichees = n
			majMunitions()
		end
	end
	-- vie basse : la barre clignote doucement
	if S.pvAffiche and S.pvAffiche > 0 and S.pvAffiche <= 30 then
		UI.vieBarre.BackgroundTransparency = 0.35 - 0.35 * math.cos(os.clock() * 7)
	elseif UI.vieBarre.BackgroundTransparency ~= 0 then
		UI.vieBarre.BackgroundTransparency = 0
	end

	-- vue FPS
	local vue = S.vue
	if not vue then return end
	local t = os.clock()
	local ads = S.adsAlpha
	-- INERTIE des bras : un ressort (et pas un simple lissage) -> quand on tourne vite, les bras
	-- traînent derrière, dépassent un peu quand on s'arrête, puis se recalent
	do
		local cibleX = math.clamp(-delta.X * 0.005, -0.12, 0.12)
		local cibleY = math.clamp(-delta.Y * 0.005, -0.1, 0.1)
		S.swayVX = (S.swayVX or 0) + ((cibleX - S.swayX) * 150 - (S.swayVX or 0) * 15) * dt
		S.swayVY = (S.swayVY or 0) + ((cibleY - S.swayY) * 150 - (S.swayVY or 0) * 15) * dt
		S.swayX = math.clamp(S.swayX + S.swayVX * dt, -0.2, 0.2)
		S.swayY = math.clamp(S.swayY + S.swayVY * dt, -0.18, 0.18)
	end
	local m = math.clamp(S.vitesseH / 16, 0, 1.5) * (S.auSol and 1 or 0.2)
	S.bobT += dt * (5 + 6 * m)
	local bobForce = (1 - ads * 0.85) * (1 + S.sprintAlpha * 0.8)
	-- balancement de la marche en « 8 » : les bras montent et descendent à chaque pas et roulent un peu
	local bob = CFrame.new(math.sin(S.bobT) * 0.04 * m * bobForce, -math.abs(math.cos(S.bobT)) * 0.045 * m * bobForce, 0)
		* CFrame.Angles(math.abs(math.cos(S.bobT)) * 0.025 * m * bobForce, math.sin(S.bobT) * 0.015 * m * bobForce, math.sin(S.bobT) * 0.035 * m * bobForce)
	local swayForce = 1 - ads * 0.8
	local sway = CFrame.Angles(S.swayY * 0.6 * swayForce, S.swayX * swayForce, S.swayX * 0.8 * swayForce)
	-- RESPIRATION à l'arrêt : les bras ne sont jamais parfaitement immobiles
	local repos = (1 - math.clamp(m, 0, 1)) * (1 - ads * 0.85)
	local respiration = CFrame.new(math.sin(t * 0.9) * 0.008 * repos, math.sin(t * 1.8) * 0.013 * repos, 0)
		* CFrame.Angles(math.sin(t * 1.8 + 0.6) * 0.012 * repos, math.sin(t * 0.7) * 0.006 * repos, math.sin(t * 0.9) * 0.01 * repos)
	-- saut / atterrissage : en l'air les bras flottent un peu, à l'atterrissage ils plongent puis remontent
	local air = S.enAirAlpha or 0
	local atr = S.atterrissage or 0
	local choc = 4 * atr * (1 - atr) * (S.atterrissageForce or 0) * (1 - ads * 0.6)
	local saut = CFrame.new(0, 0.04 * air - 0.16 * choc, 0.04 * choc) * CFrame.Angles(0.05 * air - 0.12 * choc, 0, 0.03 * choc)

	-- sortie du bras gauche (couteau) : il remonte du bas de l'écran
	local e = math.clamp((t - vue.debut - (vue.type == "Knife" and 0.1 or 0)) / 0.35, 0, 1)
	local inv = (1 - e) ^ 3
	local sortie = CFrame.new(0, -1.1 * inv, 0.3 * inv) * CFrame.Angles(-0.9 * inv, 0, 0)
	-- sortie de la main droite : vrais gestes (lancer du couteau / Sheriff tiré du holster)
	local sortieMain = CFrame.new()
	local vol -- position du couteau pendant qu'il vole (repère de la main au repos)
	if vue.type == "Knife" then
		local p = (t - vue.debut) / DUREE_LANCER
		if p < 1 then
			sortieMain = poseCles(CLES_LANCER, p)
			if p > LANCER_LACHE and p < LANCER_ATTRAPE then
				if not vue.lache then
					vue.lache = true
					jouerSon("couteau", nil, 0.35) -- petit « fouit » du couteau qui part
				end
				local u = (p - LANCER_LACHE) / (LANCER_ATTRAPE - LANCER_LACHE)
				local A, B = poseCles(CLES_LANCER, LANCER_LACHE), poseCles(CLES_LANCER, LANCER_ATTRAPE)
				local arc = CFrame.new(-0.22 * math.sin(math.pi * u), 0.85 * 4 * u * (1 - u), -0.12 * math.sin(math.pi * u))
				local piv = vue.pivot
				-- 2 tours complets (il revient pile dans le bon sens), un peu de flottement sur le côté
				local tourne = CFrame.new(piv) * CFrame.Angles(0, 0.35 * math.sin(math.pi * u), -math.pi * 4 * u) * CFrame.new(-piv)
				vol = arc * A:Lerp(B, u) * tourne
			elseif p >= LANCER_ATTRAPE and not vue.attrape then
				vue.attrape = true
				jouerSon("sortir", nil, 0.8) -- clac dans la main
			end
		end
	elseif vue.type == "Sheriff" then
		local p = (t - vue.debut) / DUREE_SORTIE_SHERIFF
		if p < 1 then sortieMain = poseCles(CLES_SORTIE_SHERIFF, p) end
	end
	-- tour façon Far West quand on sort le Sheriff : l'arme tourne autour du doigt sur la détente
	local tour
	if vue.type == "Sheriff" and not vue.tourFini then
		local p = (t - vue.debut - 0.08) / 0.62
		if p >= 1 then
			vue.tourFini = true
		elseif p > 0 then
			local ease = 1 - (1 - p) ^ 3
			local angle = (1 - ease) * math.pi * 2
			local doigt = Vector3.new(0, 0.24, -0.33)
			tour = CFrame.new(doigt) * CFrame.Angles(angle, 0, 0) * CFrame.new(-doigt)
		else
			tour = CFrame.new()
		end
	end
	local r = S.recul
	-- recul visuel léger : l'arme recule vers toi au lieu de monter devant la cible
	local recul = CFrame.new(0, 0.015 * r, 0.22 * r) * CFrame.Angles(0.18 * r * (1 - 0.6 * ads), 0, 0)

	local special, spin, sortieBarillet = CFrame.new(), 0, 0
	local function seg(p, a, b) return math.clamp((p - a) / (b - a), 0, 1) end
	local function sortieDos(x) -- dépasse un peu puis revient (effet « clac »)
		local c1, c3 = 2.2, 3.2
		return 1 + c3 * (x - 1) ^ 3 + c1 * (x - 1) ^ 2
	end
	local function doux(x) return x * x * (3 - 2 * x) end
	if S.rechargeDebut and vue.type == "Sheriff" then
		-- RECHARGE : coup de poignet sec à gauche -> le barillet jaillit sur le côté,
		-- canon vers le ciel -> les douilles tombent, on revient, coup sec à droite -> il claque et se referme
		local p = math.clamp((t - S.rechargeDebut) / CFG.recharge, 0, 1)
		local penche = sortieDos(seg(p, 0, 0.1)) * (1 - doux(seg(p, 0.82, 1)))
		local leve = doux(seg(p, 0.14, 0.26)) * (1 - doux(seg(p, 0.34, 0.5)))
		local coupFerme = math.sin(seg(p, 0.68, 0.76) * math.pi)
		special = CFrame.new(-0.2 * penche, 0.12 * penche + 0.15 * leve, 0.1 * penche)
			* CFrame.Angles(0.25 * penche + 0.75 * leve + 0.15 * coupFerme, 0.15 * penche, 0.95 * penche - 0.55 * coupFerme)
		sortieBarillet = math.max(0, sortieDos(seg(p, 0.04, 0.13))) * (1 - seg(p, 0.68, 0.73))
		spin = seg(p, 0.68, 0.9) * math.pi * 3
		if p >= 0.18 and not S.douillesEjectees then
			S.douillesEjectees = true
			S.ejecterMaintenant = true
		end
	elseif S.inspectDebut then
		local p = (t - S.inspectDebut) / 3
		if p >= 1 then
			S.inspectDebut = nil
		else
			-- INSPECTION NATURELLE : toute la main bouge et passe par des poses clés reliées par une
			-- courbe fluide (pas d'arrêt sec entre deux poses), avec un petit tremblement de main.
			-- pose = { temps, x, y, z, tangage, lacet, roulis }
			local cles = (vue.type == "Sheriff") and {
				{ 0.00, 0, 0, 0, 0, 0, 0 },
				{ 0.14, -0.3, 0.22, 0.4, 0.12, -0.55, 0.2 },    -- on rapproche, on regarde le flanc
				{ 0.34, -0.36, 0.26, 0.46, 0.08, -0.7, 0.32 },  -- on tient la pose (léger glissement)
				{ 0.52, -0.33, 0.3, 0.42, 0.3, -0.5, 0.26 },    -- on lève un peu le canon pour le regarder
				{ 0.68, -0.3, 0.26, 0.44, 0.14, -0.62, 0.3 },
				{ 0.82, -0.15, 0.12, 0.22, 0.2, -0.2, 0.15 },   -- on revient
				{ 1.00, 0, 0, 0, 0, 0, 0 },
			} or {
				{ 0.00, 0, 0, 0, 0, 0, 0 },
				{ 0.16, -0.3, 0.2, 0.3, 0.1, -0.7, 0.15 },      -- on regarde le côté de la lame
				{ 0.36, -0.32, 0.22, 0.32, 0.05, -0.8, 0.25 },
				{ 0.54, -0.34, 0.24, 0.3, 0.0, -0.5, 3.0 },     -- on retourne la lame dans la paume
				{ 0.72, -0.3, 0.22, 0.3, 0.2, -0.3, 3.1 },
				{ 0.86, -0.12, 0.08, 0.12, 0.1, -0.1, 0.4 },
				{ 1.00, 0, 0, 0, 0, 0, 0 },
			}
			local i = 1
			while i < #cles - 1 and p > cles[i + 1][1] do i += 1 end
			local a, b = cles[i], cles[i + 1]
			local avant, apres = cles[math.max(1, i - 1)], cles[math.min(#cles, i + 2)]
			local u = math.clamp((p - a[1]) / (b[1] - a[1]), 0, 1)
			local v = {}
			for k = 2, 7 do
				-- spline de Catmull-Rom : vitesse continue d'une pose à l'autre
				local p0, p1, p2, p3 = avant[k], a[k], b[k], apres[k]
				v[k] = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)
			end
			local main = math.sin(p * math.pi) -- tremblement de main, plus fort au milieu de l'inspection
			local tremble = CFrame.Angles(math.sin(t * 7.3) * 0.012 * main, math.sin(t * 5.1) * 0.015 * main, math.sin(t * 6.2) * 0.01 * main)
			special = CFrame.new(v[2], v[3], v[4]) * CFrame.Angles(v[5], v[6], v[7]) * tremble
			if vue.type == "Sheriff" then
				-- le pouce fait rouler le barillet pendant qu'on regarde
				spin = (1 - (1 - seg(p, 0.2, 0.42)) ^ 2) * math.pi * 2
				-- un seul tour sur le doigt pour finir, en revenant
				local twirl = seg(p, 0.82, 0.98)
				if twirl > 0 and twirl < 1 then
					local doigt = Vector3.new(0, 0.24, -0.33)
					tour = CFrame.new(doigt) * CFrame.Angles((1 - (1 - twirl) ^ 3) * math.pi * 2, 0, 0) * CFrame.new(-doigt)
				end
			end
		end
	end
	local coup, coupGauche = CFrame.new(), CFrame.new()
	if S.coupDebut and vue.type == "Knife" then
		local p = (t - S.coupDebut) / DUREE_COUP
		if p < 1 then
			local c = S.coteCoup
			coup = poseCles(CLES_COUP, p, c)
			-- le bras gauche part un peu à l'opposé (le corps tourne avec le coup)
			local s = math.sin(p * math.pi)
			coupGauche = CFrame.new(0.1 * s * c, -0.05 * s, 0.06 * s) * CFrame.Angles(0, -0.1 * s * c, 0.05 * s * c)
		else
			S.coupDebut = nil
		end
	end

	-- hanche : en bas à droite, tourné vers le réticule / visée : au centre, vu de derrière
	local base
	if vue.type == "Sheriff" then
		-- petit et bas à droite : le haut de l'arme reste sous la ligne du réticule
		local hanche = SHERIFF_HANCHE
		-- en visée : au centre, assez loin pour rester petit, guidon pile sur le réticule
		local visee = CFrame.new(0, -(S.ligneVisee or 0.87), -2.7)
		base = hanche:Lerp(visee, ads)
	else
		base = COUTEAU_MAIN -- la main ; l'orientation du couteau est déjà dans ses pièces (COUTEAU_ROT)
	end
	local sprintPose = CFrame.new():Lerp(CFrame.new(-0.1, -0.35, 0.2) * CFrame.Angles(-0.5, 0.75, 0.25), S.sprintAlpha)
	local accroupiPose = (S.accroupi or S.glisse) and CFrame.new(-0.05, 0.03, 0) * CFrame.Angles(0, 0, 0.08) or CFrame.new()
	-- l'arme traîne un peu derrière le mouvement : elle glisse à l'opposé et penche du côté où on va ;
	-- en avançant elle recule un peu vers toi, en reculant elle part un peu en avant
	local fm = 1 - ads * 0.75
	local mouvement = CFrame.new(-0.07 * S.strafe * fm, -0.02 * math.abs(S.strafe) * fm, 0.06 * S.avance * fm)
		* CFrame.Angles(0.03 * S.avance * fm, 0.07 * S.strafe * fm, -0.16 * S.strafe * fm)
	-- kill : l'arme rue vers le haut un peu plus longtemps que le recul normal
	local rueKill = CFrame.new(0, 0.03 * kick, 0.08 * kick) * CFrame.Angles(0.22 * kick * (1 - 0.6 * ads), 0, 0.08 * kick * S.killCote)
	-- MUR TOUT PRÈS : l'arme se replie (reculée vers toi, canon relevé) au lieu de rentrer dans le mur
	do
		paramsTir.FilterDescendantsInstances = { joueur.Character, camera, effetsLocaux }
		local o = camera.CFrame.Position
		local dMin = math.huge
		for _, d in ipairs({ camera.CFrame.LookVector, (camera.CFrame * CFrame.new(0.45, -0.4, -1)).Position - o }) do
			local res = workspace:Raycast(o, d.Unit * 2, paramsTir)
			if res then dMin = math.min(dMin, (res.Position - o).Magnitude) end
		end
		local cible = math.clamp((1.3 - dMin) / 0.8, 0, 1)
		S.murAlpha += (cible - S.murAlpha) * math.min(1, dt * 12)
	end
	local mur = S.murAlpha
	local repli = CFrame.new(-0.1 * mur, 0.15 * mur, 1.4 * mur) * CFrame.Angles(0.85 * mur, -0.15 * mur, 0.2 * mur)
	-- le bras gauche (couteau) suit les mouvements mais pas les coups / inspections
	local Lbase = base * sprintPose * accroupiPose * mouvement * repli * saut * bob * sway * respiration
	local Lfixe = Lbase * sortie * coupGauche
	local L = Lbase * sortieMain * recul * rueKill * special * coup
	local Lvol = vol and (Lbase * vol) -- le couteau en l'air ne suit plus la main
	local cf = camera.CFrame * L
	-- tout ce qui s'appelle « Barillet... » tourne autour de l'axe du barillet
	local pivot
	local centre = S.centreBarillet or Vector3.new(0, 0.5, -0.42)
	if spin ~= 0 then
		pivot = CFrame.new(centre) * CFrame.Angles(0, 0, spin) * CFrame.new(-centre)
	end
	-- barillet qui bascule à gauche autour d'un axe sous lui (parallèle au canon)
	if sortieBarillet > 0 then
		local axe = centre + Vector3.new(-0.04, -0.26, 0)
		local bascule = CFrame.new(axe) * CFrame.Angles(0, 0, sortieBarillet * math.rad(80)) * CFrame.new(-axe)
		pivot = bascule * (pivot or CFrame.new())
		if S.ejecterMaintenant then
			S.ejecterMaintenant = false
			ejecterDouilles(cf * bascule * CFrame.new(centre))
		end
	end
	local camCF = camera.CFrame
	for _, piece in ipairs(vue.parts) do
		local estBras = piece.nom == "Bras" or piece.nom == "BrasFixe"
		local rel = (piece.nom == "BrasFixe") and Lfixe or ((Lvol and not estBras) and Lvol or L)
		if tour and not estBras then rel = rel * tour end
		if pivot and string.sub(piece.nom, 1, 8) == "Barillet" then
			rel = rel * pivot * piece.o
		else
			rel = rel * piece.o
		end
		-- même place à l'écran, mais réduite et rapprochée (voir ECHELLE_VUE)
		piece.p.CFrame = camCF * CFrame.new(rel.Position * ECHELLE_VUE) * rel.Rotation
	end

	-- REFLET DU SOLEIL sur la lame : on calcule où part la lumière du soleil qui rebondit sur le plat
	-- de la lame. Si elle arrive dans l'œil, l'acier poli s'éclaire et une bande de lumière apparaît ;
	-- quand la lame tourne (coups, inspection, lancer), le reflet glisse le long de la lame.
	if vue.poignee and vue.bout and (#vue.reflets > 0 or #vue.brillants > 0) then
		local cfP = vue.poignee.CFrame
		local normale = cfP.RightVector -- le plat de la lame
		local pointe = vue.bout.WorldPosition
		local axe = pointe - cfP.Position
		if axe.Magnitude > 1e-3 then
			axe = axe.Unit
			local milieu = (pointe + cfP.Position) / 2
			local regard = (milieu - camCF.Position).Unit
			local rebond = regard - 2 * regard:Dot(normale) * normale -- direction réfléchie par la lame
			local soleil = Lighting:GetSunDirection()
			local eclat = math.clamp((rebond:Dot(soleil) - 0.3) / 0.7, 0, 1) ^ 2
			-- petit scintillement permanent de l'acier, même quand le soleil n'est pas pile dans l'axe
			local miroite = 0.08 + 0.06 * math.sin(t * 1.3 + rebond.X * 6)
			local force = math.max(eclat, miroite * (1 - eclat))
			local n = #vue.reflets
			if n > 0 then
				-- position du reflet le long de la lame (1 = près de la garde, n = vers la pointe)
				local position = 1 + (math.clamp(rebond:Dot(axe) * 1.6, -1, 1) * 0.5 + 0.5) * (n - 1)
				for _, r in ipairs(vue.reflets) do
					local poids = math.max(0, 1 - math.abs(r.n - position) / 1.1)
					r.p.Transparency = 1 - math.clamp(eclat * poids * 0.8, 0, 0.8)
				end
			end
			local blanc = Color3.new(1, 1, 1)
			for _, b in ipairs(vue.brillants) do
				b.p.Color = b.couleur:Lerp(blanc, force * 0.75)
				b.p.Reflectance = math.clamp(b.reflet + force * 0.3, 0, 1)
			end
		end
	end
end)

print("[SIX SHOTS] Jeu prêt.")
