--[[
	SIX SHOTS — MENU
	LocalScript à mettre dans StarterPlayer > StarterPlayerScripts.

	- Menu principal (petite scène 3D avec ton avatar + ton Sheriff) : JOUER, LOADOUT,
	  LEADERBOARDS (top 100), SETTINGS.
	- Vote de la map (2 maps au hasard parmi 6).
	- Paramètres : sensibilité, FOV, réticule (style, couleur, taille...), musique,
	  volumes, aide des touches, et toutes les touches modifiables.
	- Menu pause en partie (touche Menu, M par défaut) : reprendre, paramètres, quitter le match.
	Les réglages sont envoyés au script du jeu par l'attribut local « ReglagesActifs ».
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() camera = workspace.CurrentCamera end)

local dossierRemotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local RE = {}
for _, nom in ipairs({ "Jouer", "Voter", "Reglages", "Boutique", "Classements" }) do
	RE[nom] = dossierRemotes:WaitForChild(nom)
end
local modeles = ReplicatedStorage:WaitForChild("ArenaModeles")

-- Musiques : mets ici des sons de la Toolbox (onglet Audio), par exemple "rbxassetid://1234567890".
-- Elles tournent l'une après l'autre. Le bouton Music des paramètres les coupe.
local MUSIQUES = {
}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local DEFAUTS = {
	sensi = 1, sensiVisee = 0.7, fov = 80, aides = true,
	viseurStyle = "Cross", viseurCouleur = "#FFFFFF", viseurTaille = 0.8, viseurEcart = 3, viseurEpaisseur = 2,
	viseurContour = true, viseurDynamique = true,
	musique = true, volMusique = 0.4, volEffets = 0.8,
	touches = {
		Tirer = "MouseButton1", Viser = "MouseButton2", Recharger = "R", Glisser = "LeftControl",
		Inspecter = "T", Arme1 = "One", Arme2 = "Two", ArmeRapide = "Q", Sauter = "Space",
		Avancer = "W", Reculer = "S", Gauche = "A", Droite = "D", Scores = "Tab", Menu = "M",
	},
}
local ACTIONS = {
	{ "Avancer", "Move forward" }, { "Reculer", "Move backward" }, { "Gauche", "Move left" }, { "Droite", "Move right" },
	{ "Sauter", "Jump" }, { "Glisser", "Slide" }, { "Tirer", "Shoot" }, { "Viser", "Aim" },
	{ "Recharger", "Reload" }, { "Inspecter", "Inspect weapon" }, { "Arme1", "Sheriff" }, { "Arme2", "Knife" }, { "ArmeRapide", "Quick switch" },
	{ "Scores", "Scoreboard" }, { "Menu", "Pause menu" },
}
local STYLES_VISEUR = { "Cross", "Cross + Dot", "Dot", "Circle", "T-Shape" }
local COULEURS_VISEUR = { "#FFFFFF", "#00FF7F", "#00E5FF", "#FFE600", "#FF3B3B", "#FF4FD8", "#FF9F1A", "#9B6BFF" }
local NOMS_TOUCHES = {
	MouseButton1 = "LMB", MouseButton2 = "RMB", MouseButton3 = "MMB", LeftControl = "CTRL", RightControl = "RCTRL",
	LeftShift = "SHIFT", RightShift = "RSHIFT", Space = "SPACE", LeftAlt = "ALT", RightAlt = "RALT", Tab = "TAB",
	Return = "ENTER", CapsLock = "CAPS", Backspace = "BKSP", One = "1", Two = "2", Three = "3", Four = "4", Five = "5",
	Six = "6", Seven = "7", Eight = "8", Nine = "9", Zero = "0", Escape = "ESC",
}
local function nomTouche(b) return NOMS_TOUCHES[b or ""] or string.upper(tostring(b or "?")) end

local function copie(t)
	local c = {}
	for k, v in pairs(t) do c[k] = type(v) == "table" and copie(v) or v end
	return c
end
local REG = copie(DEFAUTS)

local function fusionner(src)
	if type(src) ~= "table" then return end
	for k, v in pairs(src) do
		if k == "touches" and type(v) == "table" then
			for a, b in pairs(v) do
				if REG.touches[a] ~= nil and type(b) == "string" then REG.touches[a] = b end
			end
		elseif DEFAUTS[k] ~= nil and type(v) == type(DEFAUTS[k]) then
			REG[k] = v
		end
	end
end

-- musique
local musique = Instance.new("Sound")
musique.Name = "ArenaMusique"
musique.Parent = SoundService
local indexMusique = 0
local function majMusique()
	local v = REG.volMusique
	if joueur:GetAttribute("EnArene") then v *= 0.5 end
	musique.Volume = v
	if REG.musique and #MUSIQUES > 0 then
		if not musique.IsPlaying then
			indexMusique = indexMusique % #MUSIQUES + 1
			musique.SoundId = MUSIQUES[indexMusique]
			musique:Play()
		end
	else
		musique:Stop()
	end
end
musique.Ended:Connect(function()
	task.wait(1)
	majMusique()
end)

local sauvegardePrevue = false
local function publierReglages(sauver)
	joueur:SetAttribute("ReglagesActifs", HttpService:JSONEncode(REG))
	majMusique()
	if sauver and not sauvegardePrevue then
		sauvegardePrevue = true
		task.delay(1.5, function()
			sauvegardePrevue = false
			RE.Reglages:FireServer(HttpService:JSONEncode(REG))
		end)
	end
end

local reglagesCharges = false
local function chargerSauves()
	local brut = joueur:GetAttribute("ReglagesSauves")
	if type(brut) == "string" and brut ~= "" and not reglagesCharges then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok then
			fusionner(t)
			reglagesCharges = true
		end
	end
	publierReglages(false)
end
joueur:GetAttributeChangedSignal("ReglagesSauves"):Connect(chargerSauves)
chargerSauves()

---------------------------------------------------------------------------
-- STYLE + PETITS OUTILS D'INTERFACE
---------------------------------------------------------------------------
local THEME = {
	fond = Color3.fromRGB(14, 15, 18), carte = Color3.fromRGB(22, 24, 29), carte2 = Color3.fromRGB(32, 35, 42),
	-- (2026-12-07 : couleurs plus pétantes pour la DA « full saturée »)
	accent = Color3.fromRGB(255, 170, 0), texte = Color3.fromRGB(240, 242, 246), gris = Color3.fromRGB(150, 156, 168),
	vert = Color3.fromRGB(40, 225, 105), rouge = Color3.fromRGB(255, 48, 64),
}
local F = { titre = Enum.Font.GothamBlack, gras = Enum.Font.GothamBold, normal = Enum.Font.GothamMedium }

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
	b.TextSize = 18
	b.AutoButtonColor = true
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
	s.Color = couleur or Color3.fromRGB(255, 255, 255)
	s.Transparency = transparence or 0.9
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
local function liste(parent, padding, horizontal)
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, padding or 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	if horizontal then l.FillDirection = Enum.FillDirection.Horizontal end
	l.Parent = parent
	return l
end
local function marges(parent, px)
	local p = Instance.new("UIPadding")
	p.PaddingLeft = UDim.new(0, px)
	p.PaddingRight = UDim.new(0, px)
	p.PaddingTop = UDim.new(0, px)
	p.PaddingBottom = UDim.new(0, px)
	p.Parent = parent
end
local function formater(n)
	local s = tostring(math.floor(n or 0))
	local r = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if r:sub(1, 1) == "," then r = r:sub(2) end
	return r
end
local function sonClic()
	-- pas de son de clic pour l'instant (seul le son du kill est gardé dans le jeu)
end

-- réticule (même dessin que dans le jeu) — renvoie une fonction maj(ecart)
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
-- SCÈNE 3D DU MENU (visible seulement par toi)
---------------------------------------------------------------------------
local SCENE = Vector3.new(0, 800, -6000)
local scene = Instance.new("Model")
scene.Name = "ArenaMenuScene"
scene.Parent = workspace
local avatarMenu

local function partieScene(taille, cf, couleur, mat, forme)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = scene
	return p
end

do
	local O = CFrame.new(SCENE)
	local sol = partieScene(Vector3.new(60, 1, 40), O * CFrame.new(0, -0.5, 0), Color3.fromRGB(20, 21, 25))
	sol.Reflectance = 0.12
	partieScene(Vector3.new(60, 26, 1), O * CFrame.new(0, 12.5, -9), Color3.fromRGB(16, 17, 21))
	for _, x in ipairs({ -14, -7, 11, 18 }) do
		partieScene(Vector3.new(0.25, 18, 0.25), O * CFrame.new(x, 9, -8.4), THEME.accent, Enum.Material.Neon)
	end
	partieScene(Vector3.new(60, 0.2, 0.2), O * CFrame.new(0, 0.1, -8.4), THEME.accent, Enum.Material.Neon)
	-- socle
	partieScene(Vector3.new(0.8, 7, 7), O * CFrame.new(3, 0.4, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(32, 34, 40), Enum.Material.Metal, Enum.PartType.Cylinder)
	partieScene(Vector3.new(0.2, 7.3, 7.3), O * CFrame.new(3, 0.75, 0) * CFrame.Angles(0, 0, math.pi / 2), THEME.accent, Enum.Material.Neon, Enum.PartType.Cylinder)
	-- lumières
	local spot = partieScene(Vector3.new(1, 1, 1), O * CFrame.new(1, 12, 8), Color3.new(1, 1, 1))
	spot.Transparency = 1
	local s = Instance.new("SpotLight")
	s.Face = Enum.NormalId.Front
	s.Range = 30
	s.Angle = 50
	s.Brightness = 4
	spot.CFrame = CFrame.lookAt(spot.Position, (O * CFrame.new(3, 2, 0)).Position)
	s.Parent = spot
	local fondLum = partieScene(Vector3.new(1, 1, 1), O * CFrame.new(3, 6, -6), Color3.new(1, 1, 1))
	fondLum.Transparency = 1
	local pl = Instance.new("PointLight")
	pl.Color = THEME.accent
	pl.Range = 18
	pl.Brightness = 2
	pl.Parent = fondLum
end

local ANIM_IDLE = "rbxassetid://507766666"
local ANIM_ARME = "rbxassetid://507768375"

local function construireAvatarMenu()
	local perso = joueur.Character
	if not perso or not perso:FindFirstChild("HumanoidRootPart") then return end
	if avatarMenu then avatarMenu:Destroy() avatarMenu = nil end
	perso.Archivable = true
	local ok, clone = pcall(function() return perso:Clone() end)
	if not ok or not clone then return end
	for _, o in ipairs(clone:GetDescendants()) do
		if o:IsA("Script") or o:IsA("LocalScript") or o:IsA("Tool") or o:IsA("ForceField") then
			o:Destroy()
		elseif o:IsA("BasePart") then
			o.CanCollide = false
			o.CanQuery = false
			o.CanTouch = false
			o.Anchored = false
		end
	end
	local hum = clone:FindFirstChildOfClass("Humanoid")
	local hrp = clone:FindFirstChild("HumanoidRootPart")
	if not hum or not hrp then clone:Destroy() return end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hrp.Anchored = true
	local hauteur = hum.HipHeight + hrp.Size.Y / 2
	local pos = SCENE + Vector3.new(3, 0.85 + hauteur, 0)
	clone:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(-0.35, 0, 1)))
	clone.Parent = scene
	-- le Sheriff dans la main
	local main = clone:FindFirstChild("RightHand")
	local prise = main and main:FindFirstChild("RightGripAttachment")
	local modele = modeles:FindFirstChild("Sheriff_" .. tostring(joueur:GetAttribute("Skin"))) or modeles:FindFirstChild("Sheriff_Stock")
	if main and prise and modele then
		local arme = modele:Clone()
		local handle = arme:FindFirstChild("Handle")
		for _, p in ipairs(arme:GetDescendants()) do
			if p:IsA("BasePart") then p.Anchored = false end
		end
		local soudure = Instance.new("Weld")
		soudure.Part0 = main
		soudure.Part1 = handle
		soudure.C0 = prise.CFrame
		soudure.Parent = handle
		arme.Parent = clone
	end
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	for _, id in ipairs({ ANIM_IDLE, ANIM_ARME }) do
		local a = Instance.new("Animation")
		a.AnimationId = id
		local okA, piste = pcall(function() return animator:LoadAnimation(a) end)
		if okA and piste then
			piste.Looped = true
			if id == ANIM_ARME then piste.Priority = Enum.AnimationPriority.Action end
			piste:Play()
		end
	end
	avatarMenu = clone
end

joueur.CharacterAppearanceLoaded:Connect(function()
	task.wait(0.3)
	if not joueur:GetAttribute("EnArene") then construireAvatarMenu() end
end)
joueur.CharacterAdded:Connect(function()
	task.wait(1.2)
	if not joueur:GetAttribute("EnArene") then construireAvatarMenu() end
end)
joueur:GetAttributeChangedSignal("Skin"):Connect(construireAvatarMenu)
if joueur.Character then task.delay(1, construireAvatarMenu) end

---------------------------------------------------------------------------
-- INTERFACE DU MENU
---------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "ArenaMenu"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 10
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = joueur:WaitForChild("PlayerGui")

local echelle = Instance.new("UIScale")
echelle.Parent = gui
local function majEchelle()
	local h = camera.ViewportSize.Y
	echelle.Scale = math.clamp(h / 900, 0.6, 1.1)
end
camera:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle)
majEchelle()

local U = {}
U.menu = cadre(gui, { Name = "Menu", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
-- dégradé sombre à gauche pour que le texte se lise bien
do
	local voile = cadre(U.menu, { Size = UDim2.new(0, 520, 1, 0), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.2 })
	local g = Instance.new("UIGradient")
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	g.Parent = voile
end

-- colonne de gauche
do
	U.colonne = cadre(U.menu, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 56, 0.5, 0), Size = UDim2.fromOffset(300, 470), BackgroundTransparency = 1 })
	texte(U.colonne, { Size = UDim2.new(1, 0, 0, 52), Text = ReplicatedStorage:GetAttribute("NomJeu") or "SIX SHOTS", Font = F.titre, TextSize = 50, TextXAlignment = Enum.TextXAlignment.Left })
	texte(U.colonne, { Position = UDim2.fromOffset(2, 52), Size = UDim2.new(1, 0, 0, 20), Text = "D E A T H M A T C H", Font = F.gras, TextSize = 13, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Left })
	U.jouer = bouton(U.colonne, { Position = UDim2.fromOffset(0, 100), Size = UDim2.new(1, 0, 0, 62), Text = "PLAY", TextSize = 28, BackgroundColor3 = THEME.accent, TextColor3 = THEME.fond })
	arrondi(U.jouer, 10)
	U.statut = texte(U.colonne, { Position = UDim2.fromOffset(2, 168), Size = UDim2.new(1, 0, 0, 36), Text = "", Font = F.normal, TextSize = 14, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextWrapped = true })
	U.boutonsMenu = {}
	for i, info in ipairs({ { "loadout", "LOADOUT" }, { "classements", "LEADERBOARDS" }, { "reglages", "SETTINGS" } }) do
		local b = bouton(U.colonne, { Position = UDim2.fromOffset(0, 214 + (i - 1) * 54), Size = UDim2.new(1, 0, 0, 46), Text = "", BackgroundColor3 = THEME.carte, BackgroundTransparency = 0.15 })
		arrondi(b, 8)
		contour(b)
		texte(b, { Position = UDim2.fromOffset(20, 0), Size = UDim2.new(1, -20, 1, 0), Text = info[2], Font = F.titre, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left })
		local barre = cadre(b, { Position = UDim2.fromOffset(0, 10), Size = UDim2.new(0, 3, 1, -20), BackgroundColor3 = THEME.accent, BackgroundTransparency = 1 })
		b.MouseEnter:Connect(function() barre.BackgroundTransparency = 0 end)
		b.MouseLeave:Connect(function() barre.BackgroundTransparency = 1 end)
		U.boutonsMenu[info[1]] = b
	end
end

-- profil en haut à droite
do
	U.profil = cadre(U.menu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -28, 0, 24), Size = UDim2.fromOffset(330, 112), BackgroundTransparency = 0.15 })
	arrondi(U.profil, 12)
	contour(U.profil)
	local photo = Instance.new("ImageLabel")
	photo.Position = UDim2.fromOffset(12, 12)
	photo.Size = UDim2.fromOffset(52, 52)
	photo.BackgroundColor3 = THEME.carte2
	photo.Parent = U.profil
	arrondi(photo, 26)
	task.spawn(function()
		local ok, img = pcall(function()
			return Players:GetUserThumbnailAsync(joueur.UserId, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size100x100)
		end)
		if ok then photo.Image = img end
	end)
	texte(U.profil, { Position = UDim2.fromOffset(76, 12), Size = UDim2.new(1, -170, 0, 20), Text = joueur.DisplayName, Font = F.titre, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	U.pNiveau = texte(U.profil, { Position = UDim2.fromOffset(76, 34), Size = UDim2.fromOffset(120, 16), Text = "LEVEL 1", TextSize = 13, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Left })
	U.pPieces = texte(U.profil, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 12), Size = UDim2.fromOffset(100, 20), Text = "0", Font = F.titre, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Right })
	texte(U.profil, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 32), Size = UDim2.fromOffset(100, 14), Text = "COINS", TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })
	local fondXp = arrondi(cadre(U.profil, { Position = UDim2.fromOffset(76, 54), Size = UDim2.new(1, -90, 0, 6), BackgroundColor3 = THEME.carte2 }), 3)
	U.pXp = arrondi(cadre(fondXp, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = THEME.accent }), 3)
	U.pStats = texte(U.profil, { Position = UDim2.fromOffset(14, 78), Size = UDim2.new(1, -28, 0, 22), Text = "", Font = F.normal, TextSize = 12, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
end

-- vote de la map
do
	U.vote = cadre(U.menu, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -28), Size = UDim2.fromOffset(540, 196), BackgroundTransparency = 0.1, Visible = false })
	arrondi(U.vote, 12)
	contour(U.vote)
	U.voteTitre = texte(U.vote, { Position = UDim2.fromOffset(18, 10), Size = UDim2.new(1, -36, 0, 24), Text = "VOTE FOR THE NEXT MAP", Font = F.titre, TextSize = 16, TextXAlignment = Enum.TextXAlignment.Left })
	U.voteChrono = texte(U.vote, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 10), Size = UDim2.fromOffset(80, 24), Text = "", Font = F.titre, TextSize = 16, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
	U.cartesVote = {}
	for i = 1, 2 do
		local b = bouton(U.vote, { Position = UDim2.new((i - 1) * 0.5, i == 1 and 18 or 6, 0, 44), Size = UDim2.new(0.5, -24, 0, 136), Text = "", BackgroundColor3 = Color3.new(1, 1, 1), AutoButtonColor = false })
		arrondi(b, 10)
		local grad = Instance.new("UIGradient")
		grad.Rotation = 90
		grad.Parent = b
		local trait = contour(b, 3, THEME.accent, 1)
		local nom = texte(b, { Position = UDim2.fromOffset(14, 0), Size = UDim2.new(1, -28, 0, 30), AnchorPoint = Vector2.new(0, 0), Text = "", Font = F.titre, TextSize = 24, TextXAlignment = Enum.TextXAlignment.Left })
		nom.Position = UDim2.new(0, 14, 1, -62)
		local desc = texte(b, { Position = UDim2.new(0, 14, 1, -34), Size = UDim2.new(1, -28, 0, 18), Text = "", Font = F.normal, TextSize = 13, TextColor3 = Color3.fromRGB(230, 230, 235), TextXAlignment = Enum.TextXAlignment.Left })
		local nbVotes = texte(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 10), Size = UDim2.fromOffset(90, 22), Text = "0 VOTES", Font = F.titre, TextSize = 13, TextXAlignment = Enum.TextXAlignment.Right })
		b.Activated:Connect(function()
			sonClic()
			RE.Voter:FireServer(i)
			U.monVote = i
		end)
		U.cartesVote[i] = { bouton = b, grad = grad, trait = trait, nom = nom, desc = desc, votes = nbVotes }
	end
end

-- message rapide en bas
U.toast = texte(gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -240), Size = UDim2.fromOffset(500, 28), Text = "", Font = F.titre, TextSize = 18, TextTransparency = 1, TextStrokeTransparency = 1 })
local tweenToast
local function toast(msg, ok)
	U.toast.Text = msg or ""
	U.toast.TextColor3 = ok and THEME.vert or THEME.rouge
	U.toast.TextTransparency = 0
	U.toast.TextStrokeTransparency = 0.5
	if tweenToast then tweenToast:Cancel() end
	tweenToast = TweenService:Create(U.toast, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 1.4), { TextTransparency = 1, TextStrokeTransparency = 1 })
	tweenToast:Play()
end

-- fabrique d'un panneau (fenêtre) avec titre et bouton fermer
local function nouveauPanneau(titre, parent, largeur, hauteur)
	local p = cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0.94, 0, 0.86, 0), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.04, Visible = false })
	local limite = Instance.new("UISizeConstraint")
	limite.MaxSize = Vector2.new(largeur, hauteur)
	limite.Parent = p
	arrondi(p, 14)
	contour(p, 1, Color3.new(1, 1, 1), 0.85)
	texte(p, { Position = UDim2.fromOffset(24, 16), Size = UDim2.new(1, -100, 0, 30), Text = titre, Font = F.titre, TextSize = 24, TextXAlignment = Enum.TextXAlignment.Left })
	local fermer = bouton(p, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 14), Size = UDim2.fromOffset(34, 34), Text = "X", TextSize = 16 })
	arrondi(fermer, 8)
	return p, fermer
end

local function onglets(parent, noms, y, surChoix)
	local barre = cadre(parent, { Position = UDim2.fromOffset(24, y), Size = UDim2.new(1, -48, 0, 34), BackgroundTransparency = 1 })
	liste(barre, 8, true)
	local boutons = {}
	local function choisir(i)
		for j, b in ipairs(boutons) do
			b.BackgroundColor3 = (j == i) and THEME.accent or THEME.carte2
			b.TextColor3 = (j == i) and THEME.fond or THEME.texte
		end
		surChoix(i)
	end
	for i, nom in ipairs(noms) do
		local b = bouton(barre, { Size = UDim2.fromOffset(0, 34), AutomaticSize = Enum.AutomaticSize.X, Text = nom, TextSize = 13, LayoutOrder = i })
		arrondi(b, 8)
		local p = Instance.new("UIPadding")
		p.PaddingLeft = UDim.new(0, 14)
		p.PaddingRight = UDim.new(0, 14)
		p.Parent = b
		b.Activated:Connect(function()
			sonClic()
			choisir(i)
		end)
		boutons[i] = b
	end
	return choisir
end

local function zoneDefilante(parent, y)
	local s = Instance.new("ScrollingFrame")
	s.Position = UDim2.fromOffset(24, y)
	s.Size = UDim2.new(1, -48, 1, -y - 18)
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ScrollBarThickness = 4
	s.ScrollBarImageColor3 = THEME.gris
	s.AutomaticCanvasSize = Enum.AutomaticSize.Y
	s.CanvasSize = UDim2.new()
	s.Parent = parent
	return s
end

---------------------------------------------------------------------------
-- PANNEAU LOADOUT (skins)
---------------------------------------------------------------------------
local P = {}
local fermerPanneaux
P.loadout, U.fermerLoadout = nouveauPanneau("LOADOUT", gui, 720, 520)
U.lPieces = texte(P.loadout, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -66, 0, 20), Size = UDim2.fromOffset(200, 24), Text = "", Font = F.titre, TextSize = 16, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
U.grilleSkins = zoneDefilante(P.loadout, 64)
do
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.fromOffset(152, 196)
	g.CellPadding = UDim2.fromOffset(10, 10)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = U.grilleSkins
end
local cartesSkins = {}

local function apercuArme(vp, id)
	vp:ClearAllChildren()
	local modele = modeles:FindFirstChild("Sheriff_" .. id)
	if not modele then return end
	local m = Instance.new("Model")
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not ch:IsA("Attachment") then ch:Destroy() end
			end
			c.Anchored = true
			c.Parent = m
		end
	end
	m.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.CFrame = CFrame.lookAt(Vector3.new(6, 1, -0.6), Vector3.new(0, 0.08, -0.9))
	cam.Parent = vp
	vp.CurrentCamera = cam
end

local function majSkins()
	local possedes = {}
	pcall(function() possedes = HttpService:JSONDecode(joueur:GetAttribute("Skins") or "{}") end)
	local equipe = joueur:GetAttribute("Skin")
	local niv = joueur:GetAttribute("Niveau") or 1
	local pieces = joueur:GetAttribute("Pieces") or 0
	U.lPieces.Text = formater(pieces) .. " COINS"
	for id, c in pairs(cartesSkins) do
		local s = c.skin
		c.bouton.AutoButtonColor = true
		c.bouton.TextColor3 = THEME.fond
		if id == equipe then
			c.bouton.Text = "EQUIPPED"
			c.bouton.BackgroundColor3 = THEME.vert
			c.bouton.AutoButtonColor = false
			c.info.Text = "In use"
			c.trait.Transparency = 0
		elseif possedes[id] then
			c.bouton.Text = "EQUIP"
			c.bouton.BackgroundColor3 = THEME.texte
			c.info.Text = "Owned"
			c.trait.Transparency = 0.9
		elseif niv < s.niveau then
			c.bouton.Text = "LEVEL " .. s.niveau
			c.bouton.BackgroundColor3 = THEME.carte2
			c.bouton.TextColor3 = THEME.gris
			c.bouton.AutoButtonColor = false
			c.info.Text = formater(s.prix) .. " coins"
			c.trait.Transparency = 0.9
		else
			c.bouton.Text = formater(s.prix)
			c.bouton.BackgroundColor3 = pieces >= s.prix and THEME.accent or Color3.fromRGB(120, 90, 60)
			c.info.Text = "Buy"
			c.trait.Transparency = 0.9
		end
	end
end

local function construireSkins()
	for _, c in pairs(cartesSkins) do c.cadre:Destroy() end
	cartesSkins = {}
	local brut = ReplicatedStorage:GetAttribute("Skins")
	local ok, skins = pcall(function() return HttpService:JSONDecode(brut or "[]") end)
	if not ok then return end
	for i, s in ipairs(skins) do
		local carte = arrondi(cadre(U.grilleSkins, { LayoutOrder = i, BackgroundColor3 = THEME.carte }), 10)
		local trait = contour(carte, 2, THEME.accent, 0.9)
		local vp = Instance.new("ViewportFrame")
		vp.Position = UDim2.fromOffset(8, 8)
		vp.Size = UDim2.new(1, -16, 0, 92)
		vp.BackgroundColor3 = THEME.carte2
		vp.Ambient = Color3.fromRGB(170, 170, 180)
		vp.LightDirection = Vector3.new(-1, -1, -0.5)
		vp.Parent = carte
		arrondi(vp, 8)
		apercuArme(vp, s.id)
		texte(carte, { Position = UDim2.fromOffset(12, 104), Size = UDim2.new(1, -24, 0, 20), Text = string.upper(s.nom), Font = F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Left })
		local info = texte(carte, { Position = UDim2.fromOffset(12, 124), Size = UDim2.new(1, -24, 0, 16), Text = "", Font = F.normal, TextSize = 12, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
		local b = arrondi(bouton(carte, { Position = UDim2.new(0, 10, 1, -42), Size = UDim2.new(1, -20, 0, 32), Text = "", TextSize = 14 }), 8)
		b.Activated:Connect(function()
			if joueur:GetAttribute("Skin") == s.id then return end
			local possedes = {}
			pcall(function() possedes = HttpService:JSONDecode(joueur:GetAttribute("Skins") or "{}") end)
			sonClic()
			local okB, reussi, msg = pcall(function() return RE.Boutique:InvokeServer(possedes[s.id] and "Equiper" or "Acheter", s.id) end)
			if okB then toast(msg, reussi) end
			majSkins()
		end)
		cartesSkins[s.id] = { cadre = carte, info = info, bouton = b, skin = s, trait = trait }
	end
	majSkins()
end
ReplicatedStorage:GetAttributeChangedSignal("Skins"):Connect(construireSkins)
construireSkins()

---------------------------------------------------------------------------
-- PANNEAU LEADERBOARDS (top 100)
---------------------------------------------------------------------------
P.classements, U.fermerClassements = nouveauPanneau("LEADERBOARDS", gui, 620, 560)
U.cMoi = texte(P.classements, { Position = UDim2.fromOffset(24, 100), Size = UDim2.new(1, -48, 0, 20), Text = "", Font = F.normal, TextSize = 13, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
U.cListe = zoneDefilante(P.classements, 128)
liste(U.cListe, 4)
local TYPES_CLASSEMENT = { { "kills", "KILLS", "KillsTotal" }, { "serie", "BEST KILL STREAK", "MeilleureSerie" }, { "victoires", "BEST WIN STREAK", "MeilleureSuite" } }
local typeClassement = 1
local cacheClient = {}

local function afficherClassement()
	for _, c in ipairs(U.cListe:GetChildren()) do
		if c:IsA("Frame") or c:IsA("TextLabel") then c:Destroy() end
	end
	local t = TYPES_CLASSEMENT[typeClassement]
	U.cMoi.Text = "YOUR RECORD: " .. formater(joueur:GetAttribute(t[3]) or 0)
	local data = cacheClient[t[1]]
	if not data then
		texte(U.cListe, { Size = UDim2.new(1, 0, 0, 30), Text = "Loading...", Font = F.normal, TextColor3 = THEME.gris })
		return
	end
	if not data.dispo then
		texte(U.cListe, { Size = UDim2.new(1, 0, 0, 60), Text = "Leaderboards work once the game is published\n(and API access is turned on in Studio).", Font = F.normal, TextSize = 14, TextColor3 = THEME.gris, TextWrapped = true })
		return
	end
	if #data.liste == 0 then
		texte(U.cListe, { Size = UDim2.new(1, 0, 0, 30), Text = "No one yet. Be the first!", Font = F.normal, TextColor3 = THEME.gris })
		return
	end
	for i, e in ipairs(data.liste) do
		local moi = e.u == joueur.UserId
		local ligne = arrondi(cadre(U.cListe, { Size = UDim2.new(1, -6, 0, 34), BackgroundColor3 = moi and Color3.fromRGB(70, 52, 20) or THEME.carte, LayoutOrder = i }), 6)
		local couleurRang = (i == 1 and Color3.fromRGB(255, 200, 60)) or (i == 2 and Color3.fromRGB(200, 205, 215)) or (i == 3 and Color3.fromRGB(205, 130, 70)) or THEME.gris
		texte(ligne, { Position = UDim2.fromOffset(12, 0), Size = UDim2.fromOffset(44, 34), Text = "#" .. e.r, Font = F.titre, TextSize = 15, TextColor3 = couleurRang, TextXAlignment = Enum.TextXAlignment.Left })
		texte(ligne, { Position = UDim2.fromOffset(60, 0), Size = UDim2.new(1, -170, 1, 0), Text = tostring(e.n), TextSize = 15, TextColor3 = moi and THEME.accent or THEME.texte, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
		texte(ligne, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 0), Size = UDim2.fromOffset(100, 34), Text = formater(e.v), Font = F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Right })
	end
end

local function chargerClassement()
	local t = TYPES_CLASSEMENT[typeClassement]
	afficherClassement()
	task.spawn(function()
		local ok, data = pcall(function() return RE.Classements:InvokeServer(t[1]) end)
		if ok and type(data) == "table" then
			cacheClient[t[1]] = data
			if TYPES_CLASSEMENT[typeClassement] == t then afficherClassement() end
		end
	end)
end
U.choisirClassement = onglets(P.classements, { "KILLS", "BEST KILL STREAK", "BEST WIN STREAK" }, 58, function(i)
	typeClassement = i
	chargerClassement()
end)

---------------------------------------------------------------------------
-- PANNEAU SETTINGS
---------------------------------------------------------------------------
P.reglages, U.fermerReglages = nouveauPanneau("SETTINGS", gui, 680, 560)
local pages = {}
local rafraichir = {}
local rafraichirTouches = {}
local majApercu
local capture = nil

local function changement()
	for _, f in ipairs(rafraichir) do f() end
	if majApercu then majApercu() end
	publierReglages(true)
end

local ordreLigne = 0
local function ligne(parent, libelle, hauteur)
	ordreLigne += 1
	local f = arrondi(cadre(parent, { Size = UDim2.new(1, -8, 0, hauteur or 46), BackgroundColor3 = THEME.carte, LayoutOrder = ordreLigne }), 8)
	texte(f, { Position = UDim2.fromOffset(14, 0), Size = UDim2.new(0.45, -14, 1, 0), Text = libelle, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Left })
	return f
end

local function curseur(parent, libelle, cle, mini, maxi, pas, format)
	local f = ligne(parent, libelle)
	local valeur = texte(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(56, 20), Font = F.titre, TextSize = 14, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
	local piste = arrondi(cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -84, 0.5, 0), Size = UDim2.new(0.42, 0, 0, 6), BackgroundColor3 = THEME.carte2 }), 3)
	local plein = arrondi(cadre(piste, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = THEME.accent }), 3)
	local poignee = arrondi(cadre(piste, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromOffset(16, 16), BackgroundColor3 = Color3.new(1, 1, 1) }), 8)
	local function maj()
		local a = math.clamp((REG[cle] - mini) / (maxi - mini), 0, 1)
		plein.Size = UDim2.fromScale(a, 1)
		poignee.Position = UDim2.fromScale(a, 0.5)
		valeur.Text = format and format(REG[cle]) or tostring(REG[cle])
	end
	local tire = false
	local function regler(x)
		local a = math.clamp((x - piste.AbsolutePosition.X) / math.max(1, piste.AbsoluteSize.X), 0, 1)
		local v = mini + a * (maxi - mini)
		v = math.clamp(math.floor(v / pas + 0.5) * pas, mini, maxi)
		v = tonumber(string.format("%.2f", v))
		if v ~= REG[cle] then
			REG[cle] = v
			changement()
		end
	end
	local zone = Instance.new("TextButton")
	zone.AnchorPoint = Vector2.new(0, 0.5)
	zone.Position = UDim2.new(0, -8, 0.5, 0)
	zone.Size = UDim2.new(1, 16, 0, 30)
	zone.BackgroundTransparency = 1
	zone.Text = ""
	zone.Parent = piste
	zone.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			tire = true
			regler(input.Position.X)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if tire and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			regler(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then tire = false end
	end)
	table.insert(rafraichir, maj)
	maj()
end

local function interrupteur(parent, libelle, cle)
	local f = ligne(parent, libelle)
	local b = arrondi(bouton(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(56, 28), Text = "", AutoButtonColor = false }), 14)
	local rond = arrondi(cadre(b, { AnchorPoint = Vector2.new(0, 0.5), Size = UDim2.fromOffset(22, 22), BackgroundColor3 = Color3.new(1, 1, 1) }), 11)
	local function maj()
		b.BackgroundColor3 = REG[cle] and THEME.accent or THEME.carte2
		rond.Position = REG[cle] and UDim2.new(1, -25, 0.5, 0) or UDim2.new(0, 3, 0.5, 0)
	end
	b.Activated:Connect(function()
		sonClic()
		REG[cle] = not REG[cle]
		changement()
	end)
	table.insert(rafraichir, maj)
	maj()
end

local function choix(parent, libelle, cle, options)
	local f = ligne(parent, libelle)
	local boite = cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(200, 30), BackgroundTransparency = 1 })
	local g = arrondi(bouton(boite, { Size = UDim2.fromOffset(30, 30), Text = "<", TextSize = 16 }), 6)
	local d = arrondi(bouton(boite, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(30, 30), Text = ">", TextSize = 16 }), 6)
	local etiquette = texte(boite, { Position = UDim2.fromOffset(34, 0), Size = UDim2.new(1, -68, 1, 0), Font = F.titre, TextSize = 13 })
	local function maj() etiquette.Text = string.upper(tostring(REG[cle])) end
	local function decaler(n)
		sonClic()
		local i = table.find(options, REG[cle]) or 1
		REG[cle] = options[(i - 1 + n) % #options + 1]
		changement()
	end
	g.Activated:Connect(function() decaler(-1) end)
	d.Activated:Connect(function() decaler(1) end)
	table.insert(rafraichir, maj)
	maj()
end

local function couleurs(parent, libelle, cle, palette)
	local f = ligne(parent, libelle)
	local boite = cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(#palette * 30, 24), BackgroundTransparency = 1 })
	liste(boite, 6, true)
	local pastilles = {}
	for i, hex in ipairs(palette) do
		local b = arrondi(bouton(boite, { Size = UDim2.fromOffset(24, 24), Text = "", BackgroundColor3 = Color3.fromHex(hex), LayoutOrder = i, AutoButtonColor = false }), 6)
		local s = contour(b, 2, Color3.new(1, 1, 1), 1)
		b.Activated:Connect(function()
			sonClic()
			REG[cle] = hex
			changement()
		end)
		pastilles[hex] = s
	end
	local function maj()
		for hex, s in pairs(pastilles) do s.Transparency = (hex == REG[cle]) and 0 or 1 end
	end
	table.insert(rafraichir, maj)
	maj()
end

local function majTouches()
	for _, f in ipairs(rafraichirTouches) do f() end
end

local function ligneTouche(parent, action, libelle, ordre)
	local f = ligne(parent, libelle, 40)
	f.LayoutOrder = ordre
	local b = arrondi(bouton(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(140, 28), Font = F.gras, TextSize = 13 }), 6)
	local function maj()
		local enCapture = capture == action
		b.Text = enCapture and "PRESS A KEY..." or nomTouche(REG.touches[action])
		b.BackgroundColor3 = enCapture and THEME.accent or THEME.carte2
		b.TextColor3 = enCapture and THEME.fond or THEME.texte
	end
	b.Activated:Connect(function()
		sonClic()
		capture = action
		majTouches()
	end)
	table.insert(rafraichirTouches, maj)
	maj()
end

UserInputService.InputBegan:Connect(function(input)
	if not capture then return end
	local nom
	if input.UserInputType == Enum.UserInputType.Keyboard then
		if input.KeyCode == Enum.KeyCode.Escape then
			capture = nil
			majTouches()
			return
		end
		nom = input.KeyCode.Name
	elseif input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.MouseButton2 or input.UserInputType == Enum.UserInputType.MouseButton3 then
		nom = input.UserInputType.Name
	else
		return
	end
	local action = capture
	local ancien = REG.touches[action]
	for a, b in pairs(REG.touches) do
		if b == nom and a ~= action then REG.touches[a] = ancien end
	end
	REG.touches[action] = nom
	capture = nil
	majTouches()
	changement()
end)

do
	for i = 1, 4 do
		local page = zoneDefilante(P.reglages, 104)
		page.Visible = false
		liste(page, 6)
		pages[i] = page
	end
	U.choisirPage = onglets(P.reglages, { "GAMEPLAY", "CROSSHAIR", "AUDIO", "CONTROLS" }, 58, function(i)
		capture = nil
		majTouches()
		for j, page in ipairs(pages) do page.Visible = (j == i) end
	end)

	-- GAMEPLAY
	curseur(pages[1], "Mouse sensitivity", "sensi", 0.1, 3, 0.05, function(v) return string.format("%.2f", v) end)
	curseur(pages[1], "Aim sensitivity (multiplier)", "sensiVisee", 0.2, 1.5, 0.05, function(v) return string.format("%.2f", v) end)
	curseur(pages[1], "Field of view", "fov", 70, 100, 1, function(v) return tostring(math.floor(v)) end)
	interrupteur(pages[1], "Show key hints in game", "aides")

	-- CROSSHAIR : aperçu en haut
	local apercu = arrondi(cadre(pages[2], { Size = UDim2.new(1, -8, 0, 110), BackgroundColor3 = Color3.fromRGB(255, 255, 255), LayoutOrder = -1 }), 8)
	local grad = Instance.new("UIGradient")
	grad.Color = ColorSequence.new(Color3.fromRGB(120, 140, 160), Color3.fromRGB(70, 66, 60))
	grad.Rotation = 90
	grad.Parent = apercu
	local zoneViseur = cadre(apercu, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(100, 100), BackgroundTransparency = 1 })
	majApercu = function()
		local maj = construireViseur(zoneViseur, REG)
		maj(REG.viseurEcart)
	end
	majApercu()
	choix(pages[2], "Style", "viseurStyle", STYLES_VISEUR)
	couleurs(pages[2], "Color", "viseurCouleur", COULEURS_VISEUR)
	curseur(pages[2], "Size", "viseurTaille", 0.4, 2.5, 0.1, function(v) return string.format("%.1f", v) end)
	curseur(pages[2], "Gap", "viseurEcart", 0, 16, 1, function(v) return tostring(math.floor(v)) end)
	curseur(pages[2], "Thickness", "viseurEpaisseur", 1, 5, 1, function(v) return tostring(math.floor(v)) end)
	interrupteur(pages[2], "Outline", "viseurContour")
	interrupteur(pages[2], "Dynamic (opens when moving / shooting)", "viseurDynamique")

	-- AUDIO
	interrupteur(pages[3], "Music", "musique")
	curseur(pages[3], "Music volume", "volMusique", 0, 1, 0.05, function(v) return math.floor(v * 100) .. "%" end)
	curseur(pages[3], "Effects volume", "volEffets", 0, 1, 0.05, function(v) return math.floor(v * 100) .. "%" end)
	if #MUSIQUES == 0 then
		texte(pages[3], { Size = UDim2.new(1, -8, 0, 40), Text = "No music added yet (add sound IDs in the MUSIQUES list of ArenaMenu).", Font = F.normal, TextSize = 12, TextColor3 = THEME.gris, TextWrapped = true, LayoutOrder = 1000 })
	end

	-- CONTROLS
	for i, a in ipairs(ACTIONS) do ligneTouche(pages[4], a[1], a[2], i) end
	local reset = arrondi(bouton(pages[4], { Size = UDim2.new(1, -8, 0, 40), Text = "RESET TO DEFAULT", TextSize = 14, BackgroundColor3 = THEME.carte2, LayoutOrder = 1000 }), 8)
	reset.Activated:Connect(function()
		sonClic()
		REG.touches = copie(DEFAUTS.touches)
		capture = nil
		majTouches()
		changement()
	end)
	U.choisirPage(1)
end

---------------------------------------------------------------------------
-- MENU PAUSE (en partie)
---------------------------------------------------------------------------
P.pause = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(320, 290), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.04, Visible = false })
arrondi(P.pause, 14)
contour(P.pause, 1, Color3.new(1, 1, 1), 0.85)
texte(P.pause, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 0, 30), Text = "PAUSED", Font = F.titre, TextSize = 26 })
U.reprendre = arrondi(bouton(P.pause, { Position = UDim2.new(0, 24, 0, 70), Size = UDim2.new(1, -48, 0, 50), Text = "RESUME", BackgroundColor3 = THEME.accent, TextColor3 = THEME.fond }), 10)
U.pauseReglages = arrondi(bouton(P.pause, { Position = UDim2.new(0, 24, 0, 130), Size = UDim2.new(1, -48, 0, 50), Text = "SETTINGS" }), 10)
U.quitter = arrondi(bouton(P.pause, { Position = UDim2.new(0, 24, 0, 190), Size = UDim2.new(1, -48, 0, 50), Text = "LEAVE MATCH", TextColor3 = THEME.rouge }), 10)
texte(P.pause, { Position = UDim2.new(0, 0, 1, -34), Size = UDim2.new(1, 0, 0, 20), Text = "", Font = F.normal, TextSize = 12, TextColor3 = THEME.gris, Name = "Aide" })

---------------------------------------------------------------------------
-- LOGIQUE DU MENU
---------------------------------------------------------------------------
local enArene = false

local function majUIOuverte()
	local ouvert = P.pause.Visible or P.reglages.Visible or P.loadout.Visible or P.classements.Visible
	joueur:SetAttribute("UIOuverte", enArene and ouvert)
end

fermerPanneaux = function()
	for nom, p in pairs(P) do
		if nom ~= "pause" then p.Visible = false end
	end
	capture = nil
	majTouches()
	majUIOuverte()
end

local function ouvrirPanneau(nom)
	local dejaOuvert = P[nom].Visible
	fermerPanneaux()
	if dejaOuvert then return end
	P[nom].Visible = true
	if nom == "classements" then U.choisirClassement(typeClassement) end
	if nom == "loadout" then majSkins() end
	majUIOuverte()
end

for nom, b in pairs(U.boutonsMenu) do
	b.Activated:Connect(function()
		sonClic()
		ouvrirPanneau(nom)
	end)
end
U.fermerLoadout.Activated:Connect(fermerPanneaux)
U.fermerClassements.Activated:Connect(fermerPanneaux)
U.fermerReglages.Activated:Connect(function()
	fermerPanneaux()
	if enArene then P.pause.Visible = true end
	majUIOuverte()
end)

U.jouer.Activated:Connect(function()
	sonClic()
	RE.Jouer:FireServer(not joueur:GetAttribute("Pret"))
end)

U.reprendre.Activated:Connect(function()
	P.pause.Visible = false
	majUIOuverte()
end)
U.pauseReglages.Activated:Connect(function()
	P.pause.Visible = false
	P.reglages.Visible = true
	majUIOuverte()
end)
U.quitter.Activated:Connect(function()
	P.pause.Visible = false
	fermerPanneaux()
	RE.Jouer:FireServer(false)
end)

joueur:GetAttributeChangedSignal("DemandePause"):Connect(function()
	if not enArene then return end
	if P.reglages.Visible then
		fermerPanneaux()
		P.pause.Visible = true
	else
		P.pause.Visible = not P.pause.Visible
	end
	local aide = P.pause:FindFirstChild("Aide")
	if aide then aide.Text = "Press " .. nomTouche(REG.touches.Menu) .. " to resume" end
	majUIOuverte()
end)

local function majProfil()
	U.pNiveau.Text = "LEVEL " .. (joueur:GetAttribute("Niveau") or 1)
	U.pPieces.Text = formater(joueur:GetAttribute("Pieces") or 0)
	local xp, xpMax = joueur:GetAttribute("Xp") or 0, joueur:GetAttribute("XpMax") or 100
	U.pXp.Size = UDim2.fromScale(math.clamp(xp / math.max(1, xpMax), 0, 1), 1)
	U.pStats.Text = "KILLS " .. formater(joueur:GetAttribute("KillsTotal") or 0)
		.. "    BEST STREAK " .. formater(joueur:GetAttribute("MeilleureSerie") or 0)
		.. "    WINS " .. formater(joueur:GetAttribute("Victoires") or 0)
end
for _, nom in ipairs({ "Pieces", "Niveau", "Xp", "XpMax", "Skins", "Skin", "Victoires", "KillsTotal", "MeilleureSerie", "MeilleureSuite" }) do
	joueur:GetAttributeChangedSignal(nom):Connect(function()
		majProfil()
		majSkins()
	end)
end
majProfil()

local function appliquerMode()
	enArene = joueur:GetAttribute("EnArene") == true
	U.menu.Visible = not enArene
	P.pause.Visible = false
	fermerPanneaux()
	if not enArene then
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
		task.delay(0.5, construireAvatarMenu)
	end
	majMusique()
	majUIOuverte()
end
joueur:GetAttributeChangedSignal("EnArene"):Connect(appliquerMode)
appliquerMode()

-- statut, vote, bouton JOUER
local function lireJSON(attribut, defaut)
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute(attribut) or "") end)
	return (ok and type(t) == "table") and t or defaut
end

task.spawn(function()
	while true do
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		local fin = ReplicatedStorage:GetAttribute("Fin") or 0
		local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
		local mmss = string.format("%d:%02d", reste // 60, reste % 60)
		local pret = joueur:GetAttribute("Pret") == true
		local carte = ReplicatedStorage:GetAttribute("Carte") or ""

		U.jouer.Text = pret and "CANCEL" or "PLAY"
		U.jouer.BackgroundColor3 = pret and THEME.carte2 or THEME.accent
		U.jouer.TextColor3 = pret and THEME.texte or THEME.fond

		if etat == "Vote" then
			U.statut.Text = pret and "You're in! Vote for the map below." or "Map vote in progress. Press PLAY to join."
		elseif etat == "Match" then
			-- plus de chrono en match (Fin = 0) : la game finit au 1er à 40 kills
			U.statut.Text = "Match live on " .. carte .. (fin > 0 and ("  -  " .. mmss) or "") .. (pret and "" or "\nPress PLAY to jump in.")
		elseif etat == "Fin" then
			U.statut.Text = "Match ending..."
		else
			U.statut.Text = pret and "Searching for players..." or "Press PLAY to join the next match."
		end

		U.vote.Visible = (etat == "Vote") and not enArene
		if etat == "Vote" then
			U.voteChrono.Text = mmss
			local choixMaps = lireJSON("VoteChoix", {})
			local nb = lireJSON("Votes", { 0, 0 })
			for i, c in ipairs(U.cartesVote) do
				local info = choixMaps[i]
				if info then
					c.nom.Text = info.nom
					c.desc.Text = info.desc
					local ok, couleur = pcall(Color3.fromHex, info.couleur)
					if not ok then couleur = THEME.carte2 end
					c.grad.Color = ColorSequence.new(couleur, couleur:Lerp(Color3.new(0, 0, 0), 0.65))
				end
				c.votes.Text = tostring(nb[i] or 0) .. ((nb[i] == 1) and " VOTE" or " VOTES")
				c.trait.Transparency = (U.monVote == i) and 0 or 1
			end
		else
			U.monVote = nil
		end
		task.wait(0.2)
	end
end)

-- caméra du menu (petit mouvement avec la souris)
RunService:BindToRenderStep("ArenaMenuCamera", Enum.RenderPriority.Camera.Value + 2, function()
	if enArene then return end
	camera.CameraType = Enum.CameraType.Scriptable
	local vs = camera.ViewportSize
	local m = UserInputService:GetMouseLocation()
	local ox, oy = (m.X / math.max(1, vs.X)) - 0.5, (m.Y / math.max(1, vs.Y)) - 0.5
	local base = SCENE + Vector3.new(0.2, 4.2, 13)
	camera.CFrame = CFrame.lookAt(base + Vector3.new(-ox * 0.8, oy * 0.4, 0), SCENE + Vector3.new(0.8, 3, 0))
	camera.FieldOfView = 40
end)

print("[SIX SHOTS] Menu prêt.")
