--[[
	SIX SHOTS — ÉCHELLE DE L'ÉCRAN + BOUTONS TACTILES (ModuleScript, ReplicatedStorage) — 2026-12-21
	Le user : « l'interface téléphone est beaucoup trop grosse et pas très belle ». Avant, chaque écran avait sa formule
	avec un minimum pensé pour le PC (0,85 en match, 0,62 au lobby) : sur un téléphone (~390 px de haut) tout sortait 40 à
	50 % trop gros. Ici, UNE seule règle pour tous :
	  - téléphone : l'échelle suit la hauteur de l'écran (tailles relevées sur Arène des revolvers, clips iPhone du user) ;
	  - tablette : un peu plus petit qu'avant ;
	  - PC : formules d'origine, RIEN ne change.
	Les boutons ronds (tir, échange, glissade, recharge, menu) : même look que le bouton saut de Roblox (rond sombre
	transparent, anneau blanc) avec une ICÔNE au lieu d'un mot, placés AUTOUR de ce bouton saut (tailles en vrais pixels :
	le pouce les trouve pareil sur tous les écrans).
	Icônes : images_ui/tactile/icones_tactiles.py.
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local E = {}

E.ICONES = {
	tir = "rbxassetid://91154019807120",
	echange = "rbxassetid://127044574086026",
	glisse = "rbxassetid://80334271251849",
	recharge = "rbxassetid://137855569493216",
	menu = "rbxassetid://123889780140772",
	inspecte = "rbxassetid://87276914571935", -- (2026-12-22) un oeil : inspecter son arme
}

---------------------------------------------------------------------------
-- QUEL ÉCRAN ?
---------------------------------------------------------------------------
-- même règle qu'ArenaJeu (TACTILE) : un écran tactile sans clavier
E.TACTILE = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

-- petit écran tenu dans les mains (Roblox prend la même limite de 500 px pour son petit bouton saut)
-- sans vs : la taille de l'écran du moment. Au tout début du jeu elle n'est pas encore connue (1 x 1) : on attend la
-- vraie (3 s au plus), sinon une tablette passait pour un téléphone.
function E.telephone(vs)
	if not E.TACTILE then return false end
	if not vs then
		local fin = os.clock() + 3
		repeat
			local cam = workspace.CurrentCamera
			vs = cam and cam.ViewportSize or Vector2.zero
			if vs.X >= 50 and vs.Y >= 50 then break end
			task.wait()
		until os.clock() > fin
	end
	return math.min(vs.X, vs.Y) <= 500
end

-- échelle du HUD du combat
function E.hud(vs)
	if E.telephone(vs) then return math.clamp(math.min(vs.Y / 620, vs.X / 1080), 0.5, 0.72) end
	if E.TACTILE then return math.clamp(math.min(vs.Y / 900, vs.X / 1300), 0.7, 1.05) end
	return math.clamp(math.min(vs.Y / 740, vs.X / 1240), 0.85, 1.28)
end

-- échelle des menus (lobby, vote, réglages, résultats...) ; mini = le minimum d'origine de cet écran sur PC
function E.menus(vs, mini)
	if E.telephone(vs) then return math.clamp(math.min(vs.Y / 650, vs.X / 1200), 0.52, 0.62) end
	return math.clamp(math.min(vs.Y / 900, vs.X / 1450), mini or 0.62, 1.1)
end

---------------------------------------------------------------------------
-- BOUTONS RONDS
---------------------------------------------------------------------------
local BLANC = Color3.new(1, 1, 1)
local FOND = Color3.fromRGB(10, 12, 18)
local JAUNE = Color3.fromRGB(255, 205, 40)
local REPOS = { fond = 0.6, anneau = 0.42, icone = 0.08 }
local APPUI = { fond = 0.3, anneau = 0, icone = 0 }

local function animer(o, duree, props)
	TweenService:Create(o, TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
end

-- rond sombre transparent + anneau blanc + icône ; il s'éclaire et rétrécit un peu sous le doigt
function E.boutonRond(parent, icone, taille, props)
	local b = Instance.new("TextButton")
	b.Name = "Tactile_" .. icone
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Size = UDim2.fromOffset(taille, taille)
	b.BackgroundColor3 = FOND
	b.BackgroundTransparency = REPOS.fond
	b:SetAttribute("BoutonTactile", true) -- (la barre du passe lit la place des vrais boutons : BarrePasse)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0.5, 0)
	coin.Parent = b
	local anneau = Instance.new("UIStroke")
	anneau.Name = "Anneau"
	anneau.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	anneau.Color = BLANC
	anneau.Thickness = 2
	anneau.Transparency = REPOS.anneau
	anneau.Parent = b
	local img = Instance.new("ImageLabel")
	img.Name = "Icone"
	img.BackgroundTransparency = 1
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.Size = UDim2.fromScale(0.54, 0.54)
	img.ScaleType = Enum.ScaleType.Fit
	img.Image = E.ICONES[icone] or ""
	img.ImageTransparency = REPOS.icone
	img.Parent = b
	local ech = Instance.new("UIScale")
	ech.Name = "Appui"
	ech.Parent = b
	local function etat(e, echelle)
		animer(b, 0.08, { BackgroundTransparency = e.fond })
		animer(anneau, 0.08, { Transparency = e.anneau })
		animer(img, 0.08, { ImageTransparency = e.icone })
		animer(ech, 0.08, { Scale = echelle })
	end
	local doigt = nil
	b.InputBegan:Connect(function(input)
		if input.UserInputType ~= Enum.UserInputType.Touch and input.UserInputType ~= Enum.UserInputType.MouseButton1 then return end
		doigt = input
		etat(APPUI, 0.93)
	end)
	-- (le doigt peut se lever à côté du bouton : on suit le doigt, pas le bouton)
	UserInputService.InputEnded:Connect(function(input)
		if doigt and input == doigt then
			doigt = nil
			etat(REPOS, 1)
		end
	end)
	for k, v in pairs(props or {}) do b[k] = v end
	b.Parent = parent
	return b
end

-- attire l'œil sur un bouton (plus de balles -> RECHARGER) : anneau et icône jaunes qui battent ; actif = false : normal
local alertes = {}
function E.alerte(b, actif)
	if not b or (alertes[b] ~= nil) == (actif == true) then return end
	local anneau, img = b:FindFirstChild("Anneau"), b:FindFirstChild("Icone")
	if not (anneau and img) then return end
	if actif then
		anneau.Color, img.ImageColor3 = JAUNE, JAUNE
		anneau.Transparency = 0
		local t = TweenService:Create(anneau, TweenInfo.new(0.35, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Thickness = 4.5 })
		alertes[b] = t
		t:Play()
	else
		alertes[b]:Cancel()
		alertes[b] = nil
		anneau.Color, img.ImageColor3 = BLANC, BLANC
		anneau.Thickness = 2
		anneau.Transparency = REPOS.anneau
	end
end

---------------------------------------------------------------------------
-- PLACE DES BOUTONS : autour du bouton saut de Roblox
---------------------------------------------------------------------------
-- centre par rapport au centre du saut (px, pour un saut de 70 px) et diamètre
E.PLACES = {
	glisse = { x = -82, y = 8, d = 56 },
	tir = { x = -94, y = -86, d = 86 },
	echange = { x = -1, y = -86, d = 50 },
	recharge = { x = -28, y = -148, d = 46 },
	inspecte = { x = -92, y = -160, d = 44 }, -- (2026-12-22) au-dessus du tir, à gauche de la recharge
}

-- boutons = { tir = bouton, ... } posés dans gui (ScreenGui plein écran) sous un UIScale « echelle ».
-- suite(s, taille, haut) : appelé après chaque placement (pour placer le reste en vrais pixels).
function E.placerAutourDuSaut(gui, echelle, boutons, suite)
	local saut, liens = nil, {}
	local prevu = false
	local function placer()
		prevu = false
		local T = gui.AbsoluteSize
		local s = echelle.Scale
		if T.X < 50 or s <= 0 then return end
		local petit = math.min(T.X, T.Y) <= 500
		local centre, f = T - (petit and Vector2.new(60, 55) or Vector2.new(110, 150)), petit and 1 or 1.3
		if saut and saut.Parent and saut.AbsoluteSize.X > 0 then
			centre = saut.AbsolutePosition + saut.AbsoluteSize / 2 - gui.AbsolutePosition
			f = math.clamp(saut.AbsoluteSize.X / 70, 1, 1.3)
		end
		for nom, b in pairs(boutons) do
			local p = E.PLACES[nom]
			if p then
				b.Position = UDim2.new(1, (centre.X + p.x * f - T.X) / s, 1, (centre.Y + p.y * f - T.Y) / s)
				b.Size = UDim2.fromOffset(p.d * f / s, p.d * f / s)
			end
		end
		if suite then suite(s, T, f) end
	end
	-- (juste après chaque changement : les positions à l'écran sont alors toutes à jour)
	local function bientot()
		if prevu then return end
		prevu = true
		task.defer(placer)
	end
	local function suivre(o)
		if o == saut then return end
		saut = o
		for _, c in ipairs(liens) do c:Disconnect() end
		liens = {}
		for _, prop in ipairs({ "AbsolutePosition", "AbsoluteSize" }) do
			table.insert(liens, o:GetPropertyChangedSignal(prop):Connect(bientot))
		end
		bientot()
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(bientot)
	echelle:GetPropertyChangedSignal("Scale"):Connect(bientot)
	placer()
	task.spawn(function() -- le bouton saut n'arrive qu'avec le personnage (et Roblox peut le refaire)
		local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
		local function chercher()
			local tg = pg:FindFirstChild("TouchGui")
			local o = tg and tg:FindFirstChild("JumpButton", true)
			if o then suivre(o) end
			return o
		end
		while gui.Parent do
			task.wait(chercher() and 3 or 0.5)
		end
	end)
	return bientot
end

---------------------------------------------------------------------------
-- JOYSTICK ET BOUTON SAUT DE ROBLOX : cachés quand un menu est ouvert (ils traversaient les panneaux et la vitrine)
---------------------------------------------------------------------------
if E.TACTILE and Players.LocalPlayer then
	local joueur = Players.LocalPlayer
	local GuiService = game:GetService("GuiService")
	local MENUS = { "UIOuverte", "ReglagesLobby", "VitrineOuverte", "OuvertureCaisse" }
	local function maj()
		local ouvert = false
		for _, a in ipairs(MENUS) do ouvert = ouvert or joueur:GetAttribute(a) == true end
		if GuiService.TouchControlsEnabled == ouvert then GuiService.TouchControlsEnabled = not ouvert end
	end
	for _, a in ipairs(MENUS) do joueur:GetAttributeChangedSignal(a):Connect(maj) end
	maj()
end

return E
