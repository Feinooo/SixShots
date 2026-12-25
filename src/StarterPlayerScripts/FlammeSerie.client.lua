--[[
	SIX SHOTS — GROSSE FLAMME DE LA SÉRIE DE KILLS (LocalScript « FlammeSerie » dans StarterPlayerScripts) — 2026-12-22
	Demandes du user : « la streak que l'on a sur les kills, on la cumule de game en game », « une micro transaction pour
	reload la streak là où elle était avant », « une flamme de streak sur la gauche de l'écran, un peu gros ».

	CE QU'ELLE MONTRE
	  - la série de kills CUMULÉE (attribut KillStreakPersistant, posé par ArenaServer : LOBBY.SK) : une flamme qui bouge,
	    le nombre dedans, « KILL STREAK » dessous ; sa couleur change aux paliers de LobbyCommun.SERIE.PALIERS (orange,
	    rouge, or, bleu, violet, arc-en-ciel) ; un petit saut et des étincelles à chaque kill, une onde à chaque palier ;
	  - une série PERDUE (attribut SeriePerdue) : la flamme s'éteint (grise, fumée) et le bouton RESTORE (Robux) la remet là où
	    elle était (action serveur « RestaurerSerie » -> fenêtre d'achat Roblox -> produit RESTORE_STREAK). (2026-12-23)
	    pendant UNE MINUTE, avec le vrai temps qui reste (attribut SeriePerdueFin, heure du serveur) ; après, plus rien ;
	  - (2026-12-23) à la mort, un MESSAGE au milieu : la série perdue, le bouton, une croix. Il part tout seul à la
	    réapparition et ne revient pas pour la même série ; l'offre reste sous la flamme.
	QUAND
	  - en match, vivant : la flamme et, s'il y a une série à racheter, le bouton. La souris y est tenue par la visée et les
	    doigts sont sur les commandes : il faut MAINTENIR (touche B, ou la 1re libre de TOUCHES ; doigt sur le bouton ; croix
	    gauche de la manette) pendant MAINTIEN s, pour ne jamais ouvrir l'achat par erreur ;
	  - écran de mort et lobby : la même chose, un simple clic suffit ; (2026-12-25, demande du user) AU DOIGT il faut maintenir
	    là aussi, pour ne jamais ouvrir l'achat par erreur ;
	  - (2026-12-25) jamais à un nouveau : l'offre commence après LobbyCommun.SERIE.PARTIES_MIN matchs finis (ArenaServer) ;
	  - cachée : menus ouverts, vote, fin de partie, vitrine, ouverture de caisse, duel classé.
	OÙ : à gauche. En match PC : au-dessus des aides des touches ; au téléphone : au-dessus du joystick ; au lobby : juste
	sous la carte BATTLE PASS (ClientLobby.Hud, « Objectif »). Échelle : ReplicatedStorage.EchelleEcran.
	Images maison : images_ui/flamme/flamme.py (4 calques blancs teintés ici + un halo).
	TEST (Studio) : ReplicatedStorage.ArenaRemotes.Lobby:InvokeServer("Test", "serie", "12|30") -> série 12, perdue 30.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")
local MarketplaceService = game:GetService("MarketplaceService")
local UserInputService = game:GetService("UserInputService")

local joueur = Players.LocalPlayer
local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local Ecran = require(ReplicatedStorage:WaitForChild("EchelleEcran"))
local S = require(script.Parent:WaitForChild("ClientLobby"):WaitForChild("Style"))
local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local pgui = joueur:WaitForChild("PlayerGui")

local BLANC = Color3.new(1, 1, 1)
local c3 = Color3.fromRGB
local IMG = {
	bord = "rbxassetid://78520646763785", ext = "rbxassetid://92351774996103", mil = "rbxassetid://100859527871770",
	coeur = "rbxassetid://131877863502151", halo = "rbxassetid://99095344480327", robux = "rbxassetid://75535123390632",
}
-- une palette par palier de C.SERIE.PALIERS
local PALETTES = {
	{ bord = c3(52, 14, 12), ext = c3(255, 84, 24), mil = c3(255, 176, 40), coeur = c3(255, 246, 205) },  -- orange
	{ bord = c3(62, 6, 16), ext = c3(255, 38, 40), mil = c3(255, 136, 30), coeur = c3(255, 238, 180) },   -- rouge
	{ bord = c3(78, 38, 0), ext = c3(255, 158, 0), mil = c3(255, 222, 50), coeur = c3(255, 255, 235) },   -- or
	{ bord = c3(6, 20, 66), ext = c3(28, 108, 255), mil = c3(72, 206, 255), coeur = c3(232, 251, 255) },  -- bleu
	{ bord = c3(36, 8, 68), ext = c3(142, 50, 255), mil = c3(228, 112, 255), coeur = c3(255, 236, 255) }, -- violet
	{ bord = c3(30, 16, 40), ext = c3(255, 60, 120), mil = c3(255, 210, 60), coeur = BLANC, arc = true }, -- arc-en-ciel
}
local ETEINTE = { bord = c3(22, 26, 36), ext = c3(88, 96, 114), mil = c3(128, 137, 155), coeur = c3(186, 193, 206) }

local FL_L, FL_H = 112, 140          -- la flamme (unités du HUD ; image 256 x 320)
local LARG = 184                     -- largeur du bloc
local Y_NOM = FL_H + 2               -- « KILL STREAK »
local Y_BAS = Y_NOM + 25             -- bouton RESTORE
local H_BOUTON = Ecran.TACTILE and 54 or 46
local H_TEMPS = Ecran.TACTILE and 32 or 24                   -- sous le bouton : « HOLD B » et le temps qui reste
local TOUCHES = { "B", "N", "J", "K", "H" } -- en match : la première que le joueur n'utilise pas déjà
local MAINTIEN = 0.5                 -- en match : secondes à maintenir
local ORANGE, DORE = c3(255, 122, 40), c3(255, 202, 24)

---------------------------------------------------------------------------
-- L'INTERFACE
---------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "FlammeSerie"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 3 -- au-dessus du HUD du combat (1) et de son écran de mort, sous les menus du lobby (6) et du vote (10)

local racine = S.cadre(gui, { Name = "Racine", BackgroundTransparency = 1, Size = UDim2.fromOffset(LARG, Y_BAS + H_BOUTON + H_TEMPS), Visible = false })
local echelle = Instance.new("UIScale")
echelle.Parent = racine
local zone = S.cadre(racine, { Name = "Flamme", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(LARG / 2, FL_H),
	Size = UDim2.fromOffset(FL_L, FL_H), ZIndex = 2 })
local saut = Instance.new("UIScale")
saut.Parent = zone

local function image(nom, z, props, parent)
	local i = Instance.new("ImageLabel")
	i.Name = nom
	i.Image = IMG[nom]
	i.BackgroundTransparency = 1
	i.AnchorPoint = Vector2.new(0.5, 1)
	i.Position = UDim2.fromScale(0.5, 1)
	i.Size = UDim2.fromScale(1, 1)
	i.ZIndex = z
	for k, v in pairs(props or {}) do i[k] = v end
	i.Parent = parent or zone
	return i
end
local halo = image("halo", 1, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.6), Size = UDim2.fromOffset(230, 230), ImageTransparency = 0.5 })
local calques = { bord = image("bord", 2), ext = image("ext", 3), mil = image("mil", 4), coeur = image("coeur", 5) }
local nombre = S.texte(zone, { Name = "Nombre", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.7), Size = UDim2.fromOffset(104, 58),
	Text = "", TextScaled = true, TextColor3 = BLANC, ZIndex = 8 })
do
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 54
	lim.Parent = nombre
end
local contourNombre = S.contourTexte(nombre, 4, PALETTES[1].bord, 0)
local nom = S.texte(racine, { Name = "Nom", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(LARG / 2, Y_NOM), Size = UDim2.fromOffset(LARG, 22),
	Text = "KILL STREAK", TextScaled = true, TextColor3 = BLANC, ZIndex = 3 })
do
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 18
	lim.Parent = nom
end
S.contourTexte(nom, 2, S.ENCRE, 0)

-- RESTORE [Robux] 25
local function boutonRachat(parent, props)
	local bouton = S.boutonVert(parent, "", props)
	bouton.Selectable = false -- (manette : la croix gauche, pas la sélection)
	local prix = (C.PRODUIT.RESTORE_STREAK or {}).robux or 0
	local t = S.texte(bouton, { Name = "Texte", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 10, 0.5, -1), Size = UDim2.new(1, -72, 0.62, 0), Text = "RESTORE",
		TextColor3 = BLANC, ZIndex = 5 })
	S.uneLigne(t, 20, 6)
	local vert = S.foncer and S.foncer(bouton.BackgroundColor3) or S.ENCRE
	S.contourTexte(t, 2, vert, 0)
	local ic = Instance.new("ImageLabel")
	ic.Name = "Robux"
	ic.Image = IMG.robux
	ic.BackgroundTransparency = 1
	ic.AnchorPoint = Vector2.new(1, 0.5)
	ic.Position = UDim2.new(1, -36, 0.5, -1)
	ic.Size = UDim2.fromOffset(20, 20)
	ic.ZIndex = 5
	ic.Parent = bouton
	local p = S.texte(bouton, { Name = "Prix", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0.5, -1), Size = UDim2.fromOffset(27, 24), Text = tostring(prix),
		TextSize = 20, TextColor3 = BLANC, ZIndex = 5 })
	S.contourTexte(p, 2, vert, 0)
	-- le maintien se remplit de gauche à droite
	local plein = S.cadre(bouton, { Name = "Plein", Size = UDim2.fromScale(0, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 0.55, ZIndex = 4 })
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0, S.RAYON.bouton)
	coin.Parent = plein
	return bouton
end
local bouton = boutonRachat(racine, { Name = "Restaurer", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(LARG / 2, Y_BAS), Size = UDim2.fromOffset(LARG - 6, H_BOUTON),
	Visible = false, ZIndex = 4 })

-- sous le bouton : comment l'utiliser en match (« HOLD B ») et le temps qui reste
local ligneTemps = S.cadre(racine, { Name = "Temps", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(LARG / 2, Y_BAS + H_BOUTON + 3), Size = UDim2.fromOffset(LARG - 6, H_TEMPS - 4),
	BackgroundTransparency = 1, Visible = false, ZIndex = 3 })
do
	local l = Instance.new("UIListLayout")
	l.FillDirection = Enum.FillDirection.Horizontal
	l.HorizontalAlignment = Enum.HorizontalAlignment.Center
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.Padding = UDim.new(0, 8)
	l.Parent = ligneTemps
end
local aideMaintien = S.texte(ligneTemps, { Name = "Aide", LayoutOrder = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H_TEMPS - 4), Text = "HOLD", TextSize = Ecran.TACTILE and 20 or 15, TextColor3 = BLANC, ZIndex = 3 })
S.contourTexte(aideMaintien, 2, S.ENCRE, 0)
local croixManette = Instance.new("ImageLabel")
croixManette.Name = "Croix"
croixManette.BackgroundTransparency = 1
croixManette.LayoutOrder = 2
croixManette.Size = UDim2.fromOffset(H_TEMPS - 2, H_TEMPS - 2)
croixManette.ZIndex = 3
croixManette.Visible = false
croixManette.Parent = ligneTemps
local temps = S.texte(ligneTemps, { Name = "Reste", LayoutOrder = 3, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H_TEMPS - 4), Text = "", TextSize = Ecran.TACTILE and 25 or 17, TextColor3 = DORE, ZIndex = 3 })
S.contourTexte(temps, 2, S.ENCRE, 0)

---------------------------------------------------------------------------
-- LE MESSAGE DE LA MORT (2026-12-23) : entre « ELIMINATED » et le joueur regardé, il ne bloque rien
---------------------------------------------------------------------------
local msg = { L = 420, H = 148 }
msg.cadre = S.cadre(gui, { Name = "Message", AnchorPoint = Vector2.new(0.5, 0), Size = UDim2.fromOffset(msg.L, msg.H), BackgroundColor3 = BLANC, BackgroundTransparency = 0.04, Visible = false, Active = true, ZIndex = 20 })
do
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0, 16)
	coin.Parent = msg.cadre
	local fond = Instance.new("UIGradient")
	fond.Rotation = 100
	fond.Color = ColorSequence.new(c3(30, 20, 28), c3(74, 26, 14))
	fond.Parent = msg.cadre
	local bord = Instance.new("UIStroke")
	bord.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	bord.Color = ORANGE
	bord.Thickness = 2.5
	bord.Parent = msg.cadre
	msg.echelle = Instance.new("UIScale")
	msg.echelle.Parent = msg.cadre
	-- la flamme qui meurt, avec la série perdue
	msg.zone = S.cadre(msg.cadre, { Name = "Flamme", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0, 68, 1, -16), Size = UDim2.fromOffset(94, 118), ZIndex = 21 })
	msg.halo = image("halo", 21, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.6), Size = UDim2.fromOffset(150, 150), ImageTransparency = 0.5 }, msg.zone)
	msg.calques = { bord = image("bord", 22, nil, msg.zone), ext = image("ext", 23, nil, msg.zone), mil = image("mil", 24, nil, msg.zone), coeur = image("coeur", 25, nil, msg.zone) }
	msg.nombre = S.texte(msg.zone, { Name = "Nombre", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.7), Size = UDim2.fromOffset(88, 48), Text = "", TextScaled = true, TextColor3 = BLANC, ZIndex = 28 })
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 44
	lim.Parent = msg.nombre
	msg.contour = S.contourTexte(msg.nombre, 3.5, PALETTES[1].bord, 0)
	local x = 134
	local t = S.texte(msg.cadre, { Name = "Titre", Position = UDim2.fromOffset(x, 12), Size = UDim2.new(1, -x - 56, 0, 30), Text = "STREAK LOST", TextColor3 = c3(255, 150, 70), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 22 })
	S.uneLigne(t, 25, 10)
	S.contourTexte(t, 2.2, S.ENCRE, 0)
	local d = S.texte(msg.cadre, { Name = "Detail", Position = UDim2.fromOffset(x, 43), Size = UDim2.new(1, -x - 18, 0, 34), Text = "Bring it back right where it was.", TextSize = 15, TextWrapped = true, TextColor3 = c3(236, 226, 222),
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center, ZIndex = 22 })
	d.TextScaled = true
	local limD = Instance.new("UITextSizeConstraint")
	limD.MaxTextSize = 15
	limD.Parent = d
	msg.bouton = boutonRachat(msg.cadre, { Name = "Racheter", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, x, 1, -16), Size = UDim2.fromOffset(190, 48), ZIndex = 22 })
	msg.temps = S.texte(msg.cadre, { Name = "Reste", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, x + 200, 1, -26), Size = UDim2.new(1, -x - 214, 0, 28), Text = "", TextSize = 24, TextColor3 = DORE, ZIndex = 22 })
	S.contourTexte(msg.temps, 2, S.ENCRE, 0)
	-- au doigt : « HOLD » au-dessus du temps
	msg.aide = S.texte(msg.cadre, { Name = "Aide", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, x + 200, 1, -42), Size = UDim2.new(1, -x - 206, 0, 20), Text = "HOLD", TextColor3 = BLANC, Visible = false, ZIndex = 22 })
	S.uneLigne(msg.aide, 16, 7)
	S.contourTexte(msg.aide, 2, S.ENCRE, 0)
	local f = Ecran.TACTILE and 44 or 34
	msg.croix = S.boutonRond(msg.cadre, "X", S.THEME.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -9, 0, 9), Size = UDim2.fromOffset(f, f), TextSize = 17, ZIndex = 24 })
	msg.croix.Selectable = false
end

---------------------------------------------------------------------------
-- LA FLAMME
---------------------------------------------------------------------------
local vu = { mode = nil, n = 0, eteinte = false, palier = 1 }
local palette = PALETTES[1]
local prochaineEtincelle = 0
local finMessage = 0 -- « RESTORED! » affiché jusqu'à cette heure

local function palierDe(n)
	local p = 1
	for i, seuil in ipairs(C.SERIE.PALIERS) do
		if n >= seuil then p = i end
	end
	return math.min(p, #PALETTES)
end

local function particule(props, duree, arrivee)
	local e = S.cadre(zone, { AnchorPoint = Vector2.new(0.5, 0.5), BackgroundColor3 = palette.mil, ZIndex = 7 })
	for k, v in pairs(props) do e[k] = v end
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = e
	local tw = TweenService:Create(e, TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), arrivee)
	tw.Completed:Once(function() e:Destroy() end)
	tw:Play()
end
local function etincelle(force)
	local t = math.random(4, 8)
	local x = 0.5 + (math.random() - 0.5) * 0.6
	particule({ Position = UDim2.fromScale(x, 0.3 + math.random() * 0.3), Size = UDim2.fromOffset(t, t),
		BackgroundColor3 = math.random() < 0.5 and palette.mil or palette.ext }, 0.7 + math.random() * 0.4, {
		Position = UDim2.fromScale(x + (math.random() - 0.5) * (0.5 + (force or 0)), -0.12 - math.random() * (0.2 + (force or 0))),
		Size = UDim2.fromOffset(1, 1), BackgroundTransparency = 1 })
end
local function fumee()
	local t = math.random(16, 26)
	local x = 0.5 + (math.random() - 0.5) * 0.35
	particule({ Position = UDim2.fromScale(x, 0.35), Size = UDim2.fromOffset(t * 0.5, t * 0.5), BackgroundColor3 = c3(150, 156, 170), BackgroundTransparency = 0.45, ZIndex = 1 }, 1.1, {
		Position = UDim2.fromScale(x + (math.random() - 0.5) * 0.4, -0.2), Size = UDim2.fromOffset(t * 1.7, t * 1.7), BackgroundTransparency = 1 })
end
local function onde()
	local o = S.cadre(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.62), Size = UDim2.fromOffset(50, 50), BackgroundTransparency = 1, ZIndex = 1 })
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = o
	local tr = Instance.new("UIStroke")
	tr.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	tr.Color = palette.mil
	tr.Thickness = 7
	tr.Parent = o
	local ti = TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(tr, ti, { Transparency = 1, Thickness = 1 }):Play()
	local tw = TweenService:Create(o, ti, { Size = UDim2.fromOffset(230, 230) })
	tw.Completed:Once(function() o:Destroy() end)
	tw:Play()
end
local function sauter(force)
	saut.Scale = 1 + force
	TweenService:Create(saut, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

local function peindre(p, duree)
	palette = p
	local ti = TweenInfo.new(duree or 0.3)
	for cle, i in pairs(calques) do TweenService:Create(i, ti, { ImageColor3 = p[cle] }):Play() end
	TweenService:Create(halo, ti, { ImageColor3 = p.ext, ImageTransparency = p == ETEINTE and 1 or 0.45 }):Play()
	contourNombre.Color = p.bord
	nombre.TextColor3 = p == ETEINTE and c3(214, 219, 230) or BLANC
end

-- mouvement : chaque calque respire et penche à son rythme (les pieds restent en place)
local function bouger(calques, t, vie, v)
	local function poser(i, vitesse, phase, ampH, ampX, ampR)
		local a, b = math.sin(t * vitesse * v + phase), math.sin(t * vitesse * 1.7 * v + phase * 2.3)
		i.Size = UDim2.fromScale(1 - (a * 0.6 + b * 0.4) * ampH * 0.45 * vie, 1 + (a * 0.6 + b * 0.4) * ampH * vie)
		i.Position = UDim2.new(0.5, b * ampX * vie, 1, 0)
		i.Rotation = (a * 0.5 + b * 0.5) * ampR * vie
	end
	poser(calques.ext, 7.4, 0, 0.035, 1, 1.6)
	calques.bord.Size, calques.bord.Position, calques.bord.Rotation = calques.ext.Size, calques.ext.Position, calques.ext.Rotation
	poser(calques.mil, 9.6, 1.9, 0.06, 1.8, 2.4)
	poser(calques.coeur, 12.3, 4.1, 0.08, 1.6, 2)
end
local function animer(t)
	bouger(calques, t, vu.eteinte and 0.22 or (1 + 0.12 * (vu.palier - 1)), vu.eteinte and 0.4 or 1)
	if msg.cadre.Visible then bouger(msg.calques, t, 0.7, 0.8) end
	if palette.arc then
		local h = (t * 0.16) % 1
		calques.ext.ImageColor3 = Color3.fromHSV(h, 0.78, 1)
		calques.mil.ImageColor3 = Color3.fromHSV((h + 0.13) % 1, 0.6, 1)
		halo.ImageColor3 = calques.ext.ImageColor3
	end
	if not vu.eteinte then
		halo.Size = UDim2.fromOffset(230 + 14 * math.sin(t * 5.1), 230 + 14 * math.sin(t * 5.1))
		if t >= prochaineEtincelle then
			prochaineEtincelle = t + math.max(0.12, 0.42 - 0.05 * vu.palier) * (0.6 + math.random() * 0.8)
			etincelle()
		end
	end
end
local lien = nil
local function demarrer(oui)
	if oui and not lien then
		lien = RunService.RenderStepped:Connect(function() animer(os.clock()) end)
	elseif not oui and lien then
		lien:Disconnect()
		lien = nil
	end
end

---------------------------------------------------------------------------
-- OÙ ET QUAND
---------------------------------------------------------------------------
local function visibleVraiment(o)
	while o and o ~= pgui do
		if o:IsA("GuiObject") and not o.Visible then return false end
		if o:IsA("ScreenGui") and not o.Enabled then return false end
		o = o.Parent
	end
	return o ~= nil
end
local carteLobby = nil
local function objectif()
	if not (carteLobby and carteLobby:IsDescendantOf(pgui)) then
		local g = pgui:FindFirstChild("ArenaLobby")
		carteLobby = g and g:FindFirstChild("Objectif", true)
	end
	return carteLobby
end
local fenetre = nil -- fenêtre d'achat Roblox ouverte pendant un match (voir ouvrirFenetre)
local CACHE_LOBBY = { "UIOuverte", "VitrineOuverte", "OuvertureCaisse", "ChoixDepartOuvert", "ReglagesLobby" }
-- "match" (vivant), "mort" (écran de mort), "lobby", ou nil (cachée)
local function modeActuel()
	if ReplicatedStorage:GetAttribute("ServeurClasse") == true then return nil end
	if joueur:GetAttribute("EnArene") == true then
		if ReplicatedStorage:GetAttribute("Etat") ~= "Match" or (joueur:GetAttribute("UIOuverte") == true and not fenetre) or joueur:GetAttribute("EntreeArene") then return nil end
		local hud = pgui:FindFirstChild("ArenaHUD")
		local combat = hud and hud:FindFirstChild("Combat")
		if combat and combat.Visible then return "match" end
		local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
		return (not hum or hum.Health <= 0) and "mort" or nil
	end
	for _, a in ipairs(CACHE_LOBBY) do
		if joueur:GetAttribute(a) == true then return nil end
	end
	local o = objectif()
	return (o and visibleVraiment(o)) and "lobby" or nil
end

local touche = TOUCHES[1] -- (en match) maintenir pour racheter
local aides = true -- réglage « aides des touches » (PC) : la flamme se met au-dessus
local function lireReglages()
	local ok, t = pcall(function() return HttpService:JSONDecode(joueur:GetAttribute("ReglagesActifs")) end)
	if not ok or type(t) ~= "table" then return end
	if type(t.aides) == "boolean" then aides = t.aides end
	local prises = {}
	for _, nom in pairs(type(t.touches) == "table" and t.touches or {}) do prises[tostring(nom)] = true end
	for _, nom in ipairs(TOUCHES) do
		if not prises[nom] then
			touche = nom
			break
		end
	end
end

local function placer(mode, offre)
	local haut = Y_BAS + (offre and H_BOUTON + H_TEMPS or 0) -- hauteur du bloc : il monte quand le bouton est là
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize
	if not vs or vs.X < 50 then return end
	local s = Ecran.hud(vs)
	local x, y
	if mode == "lobby" then
		local o = objectif()
		if not o then return end
		s *= Ecran.telephone(vs) and 0.95 or 1
		local p, t = o.AbsolutePosition - gui.AbsolutePosition, o.AbsoluteSize
		x, y = p.X + 2, p.Y + t.Y + 10 * s
	elseif Ecran.TACTILE then
		-- au-dessus du joystick
		s *= Ecran.telephone(vs) and 0.86 or 0.95
		x, y = 10 * s, math.max(offre and 80 or 56, vs.Y * 0.5 - (haut + 6) * s) -- (80 : sous le bouton ADMIN)
	else
		-- au-dessus des aides des touches (leur haut est à 306 unités du bas), même place à l'écran de mort
		local bas = aides and 316 or 250
		x, y = 14 * s, math.max(50, vs.Y - (bas + haut) * s)
	end
	echelle.Scale = s
	racine.Position = UDim2.fromOffset(math.floor(x + 0.5), math.floor(y + 0.5))
end

---------------------------------------------------------------------------
-- MISE À JOUR
---------------------------------------------------------------------------
-- en match, ou au doigt où qu'on soit : maintenir ; sinon un simple clic
local function auDoigt() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end
local function doitMaintenir() return vu.mode == "match" or auDoigt() end
local enAchat = false
local payeJusqua = 0 -- payé, la série arrive : plus de bouton en attendant
-- la série qui se rachète encore et ses secondes restantes (0, 0 : rien)
local function offreEnCours()
	local perdue = tonumber(joueur:GetAttribute("SeriePerdue")) or 0
	local reste = (tonumber(joueur:GetAttribute("SeriePerdueFin")) or 0) - workspace:GetServerTimeNow()
	if perdue < C.SERIE.MIN_RESTAURER or reste <= 0 or os.clock() < payeJusqua then return 0, 0 end
	return perdue, reste
end
-- le message : montré à la mort, une seule fois par série perdue
msg.vu = 0
function msg.fermer(vite)
	if not msg.ouvert then return end
	msg.ouvert = false
	local tw = TweenService:Create(msg.echelle, TweenInfo.new(vite and 0.12 or 0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.05 })
	tw.Completed:Once(function() if not msg.ouvert then msg.cadre.Visible = false end end)
	tw:Play()
end
function msg.montrer(mode, perdue)
	local fin = tonumber(joueur:GetAttribute("SeriePerdueFin")) or 0
	if mode ~= "mort" or perdue <= 0 then return msg.fermer(mode ~= "mort") end
	if fin == msg.vu then return end
	msg.vu, msg.ouvert = fin, true
	local vs = workspace.CurrentCamera.ViewportSize
	local s = Ecran.hud(vs) * (Ecran.telephone(vs) and 0.86 or 1)
	msg.nombre.Text = tostring(perdue)
	msg.aide.Visible = auDoigt()
	msg.temps.Position = UDim2.new(0, 334, 1, msg.aide.Visible and -14 or -26)
	local p = PALETTES[palierDe(perdue)]
	msg.contour.Color = p.bord
	for cle, i in pairs(msg.calques) do i.ImageColor3 = p[cle] end
	msg.halo.ImageColor3 = p.ext
	-- sous « ELIMINATED / BY ... / HP LEFT » (il finit à 244 unités) ; petit écran : juste au-dessus du joueur regardé
	msg.cadre.Position = UDim2.new(0.5, 0, 0, math.floor(math.min(262 * Ecran.hud(vs), vs.Y - 176 * Ecran.hud(vs) - msg.H * s)))
	msg.cadre.Visible = true
	msg.echelle.Scale = s * 0.6
	TweenService:Create(msg.echelle, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = s }):Play()
end
-- le temps qui reste (jamais un faux compte à rebours : heure du serveur)
local function majTemps()
	local perdue, reste = offreEnCours()
	local s = math.max(0, math.ceil(reste))
	local txt = string.format("%d:%02d", s // 60, s % 60)
	local col = s <= 10 and c3(255, 96, 80) or DORE
	temps.Text, temps.TextColor3 = txt, col
	msg.temps.Text, msg.temps.TextColor3 = txt, col
	return perdue
end
local function maj()
	local mode = modeActuel()
	local n = tonumber(joueur:GetAttribute("KillStreakPersistant")) or 0
	local perdue = majTemps()
	msg.montrer(mode, perdue)
	local eteinte = n <= 0
	local montre = mode ~= nil and (n > 0 or perdue > 0)
	local avant = vu
	if not montre then
		if avant.mode then
			racine.Visible = false
			demarrer(false)
		end
		vu = { mode = nil, n = n, eteinte = eteinte, palier = 1, perdue = perdue }
		return
	end
	local valeur = eteinte and perdue or n
	local palier = palierDe(valeur)
	vu = { mode = mode, n = n, eteinte = eteinte, palier = palier, valeur = valeur, perdue = perdue }
	placer(mode, perdue > 0)
	nombre.Text = tostring(valeur)
	local message = os.clock() < finMessage
	nom.Text = message and "RESTORED!" or (eteinte and "STREAK LOST" or "KILL STREAK")
	nom.TextColor3 = message and c3(120, 240, 110) or (eteinte and c3(255, 112, 112) or BLANC)
	-- (au lobby, une série en cours ET une plus longue perdue : le bouton dit laquelle il remet)
	bouton.Visible = perdue > 0
	ligneTemps.Visible = perdue > 0
	-- en match il faut maintenir ; la touche n'est écrite que là où on s'en sert
	local entree = UserInputService.PreferredInput
	aideMaintien.Visible = doitMaintenir()
	aideMaintien.Text = (mode == "match" and entree == Enum.PreferredInput.KeyboardAndMouse) and "HOLD " .. touche or "HOLD"
	croixManette.Visible = mode == "match" and entree == Enum.PreferredInput.Gamepad
	if croixManette.Visible then croixManette.Image = UserInputService:GetImageForKeyCode(Enum.KeyCode.DPadLeft) end
	bouton.Texte.Text = eteinte and "RESTORE" or ("RESTORE " .. perdue)
	S.uneLigne(bouton.Texte, eteinte and 20 or 14, 6) -- (plus petit avec le nombre : sinon « RÉCUPÉRER 32 » passe sur 2 lignes)
	local nouvelle = eteinte and ETEINTE or PALETTES[palier]
	local premiere = avant.mode == nil
	if premiere then
		peindre(nouvelle, 0.01)
		racine.Visible = true
		demarrer(true)
		sauter(-0.35)
	elseif nouvelle ~= palette then
		peindre(nouvelle, 0.35)
	end
	if eteinte and not avant.eteinte then
		-- elle vient de s'éteindre
		if premiere then
			peindre(PALETTES[palier], 0.01)
			task.delay(0.25, function()
				if vu.eteinte and vu.mode then peindre(ETEINTE, 0.6) end
			end)
		end
		for i = 1, 9 do task.delay(0.2 + i * 0.09, function() if vu.mode and vu.eteinte then fumee() end end) end
	elseif n > avant.n and not eteinte then
		-- un kill de plus, ou la série restaurée
		local gros = avant.eteinte and n > 1
		sauter(gros and 0.45 or 0.22)
		for _ = 1, gros and 22 or 6 do etincelle(gros and 0.7 or 0.25) end
		if gros or palier > palierDe(math.max(1, avant.n)) then onde() end
	end
end

local prevu = false
local function bientot()
	if prevu then return end
	prevu = true
	task.defer(function()
		prevu = false
		maj()
	end)
end

-- Fenêtre d'achat ouverte depuis l'écran de mort : on peut RÉAPPARAÎTRE pendant ce temps (10 s) et ArenaJeu bloquerait la
-- souris au centre (impossible de payer ou de fermer). UIOuverte = true la garde libre, comme le panneau admin ; rendue dès
-- que la fenêtre se ferme.
local function voileMenu()
	local g = pgui:FindFirstChild("ArenaMenu")
	local v = g and g:FindFirstChild("VoileModal")
	return v ~= nil and v.Visible == true
end
local function garderSouris()
	if not fenetre then return end
	if joueur:GetAttribute("EnArene") ~= true then fenetre = nil return end
	if joueur:GetAttribute("UIOuverte") ~= true then joueur:SetAttribute("UIOuverte", true) end
end
local function fermerFenetre()
	if not fenetre then return end
	fenetre = nil
	if joueur:GetAttribute("EnArene") == true then joueur:SetAttribute("UIOuverte", voileMenu()) end
	bientot()
end
local function ouvrirFenetre()
	if joueur:GetAttribute("EnArene") ~= true then return end
	local jeton = {}
	fenetre = jeton
	garderSouris()
	task.delay(90, function() -- (secours : le signal de fermeture n'est jamais venu)
		if fenetre == jeton then fermerFenetre() end
	end)
end
MarketplaceService.PromptProductPurchaseFinished:Connect(function(_, produit, achete)
	if produit ~= C.ID_PRODUITS.RESTORE_STREAK then return end
	if achete then
		payeJusqua = os.clock() + 12 -- (payé : le bouton s'en va, la série arrive)
		task.delay(12.1, bientot)
	end
	fermerFenetre()
	bientot()
end)
joueur:GetAttributeChangedSignal("UIOuverte"):Connect(function()
	if fenetre then task.defer(garderSouris) end
end)

local function acheter()
	if enAchat or fenetre or offreEnCours() <= 0 then return end
	enAchat = true
	local ok, a, b = pcall(function() return remotes.Lobby:InvokeServer("RestaurerSerie") end)
	if ok and a then ouvrirFenetre() else warn("[SERIE] " .. tostring(ok and b or a)) end
	task.wait(1)
	enAchat = false
end
msg.croix.Activated:Connect(function() msg.fermer() end)
msg.bouton.Activated:Connect(function()
	if not auDoigt() then acheter() end
end)
bouton.Activated:Connect(function()
	if not doitMaintenir() then acheter() end -- (en match ou au doigt : maintenir, voir dessous)
end)

-- MAINTENIR la touche (en match), le doigt ou la croix gauche ; relâcher avant la fin annule. b = le bouton tenu
local maintien = nil -- { entree = InputObject, depuis = os.clock() }
local function lacher()
	maintien = nil
	bouton.Plein.Size = UDim2.fromScale(0, 1)
	msg.bouton.Plein.Size = UDim2.fromScale(0, 1)
end
local function tenable(b)
	if not doitMaintenir() or offreEnCours() <= 0 then return false end
	if b == msg.bouton then return msg.ouvert == true end
	return bouton.Visible and racine.Visible
end
local function maintenir(entree, b)
	if maintien or fenetre or not tenable(b) then return end
	local m = { entree = entree, depuis = os.clock() }
	maintien = m
	task.spawn(function()
		while maintien == m do
			local k = (os.clock() - m.depuis) / MAINTIEN
			if not tenable(b) then return lacher() end
			b.Plein.Size = UDim2.fromScale(math.clamp(k, 0, 1), 1)
			if k >= 1 then
				lacher()
				return acheter()
			end
			RunService.RenderStepped:Wait()
		end
	end)
end
UserInputService.InputBegan:Connect(function(i, pris)
	if pris then return end
	if vu.mode == "match" and (i.KeyCode == Enum.KeyCode[touche] or i.KeyCode == Enum.KeyCode.DPadLeft) then maintenir(i, bouton) end
end)
for _, b in ipairs({ bouton, msg.bouton }) do
	b.InputBegan:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.Touch or i.UserInputType == Enum.UserInputType.MouseButton1 then maintenir(i, b) end
	end)
end
local function finMaintien(i)
	if maintien and (maintien.entree == i or (i.KeyCode ~= Enum.KeyCode.Unknown and i.KeyCode == maintien.entree.KeyCode)) then lacher() end
end
UserInputService.InputEnded:Connect(finMaintien)
bouton.InputEnded:Connect(finMaintien)
msg.bouton.InputEnded:Connect(finMaintien)
-- achat reçu : elle se rallume
remotes:WaitForChild("LobbyEvt").OnClientEvent:Connect(function(t)
	if type(t) ~= "table" or t.t ~= "achat" or type(t.lignes) ~= "table" then return end
	for _, l in ipairs(t.lignes) do
		if type(l) == "table" and l.t == "streak" then
			finMessage = os.clock() + 2.5
			payeJusqua = 0
			S.son("Reclamer")
			bientot()
			task.delay(2.6, bientot)
		end
	end
end)

lireReglages()
gui.Parent = pgui
for _, a in ipairs({ "KillStreakPersistant", "SeriePerdue", "SeriePerdueFin", "EnArene", "EntreeArene", "UIOuverte", "VitrineOuverte", "OuvertureCaisse", "ChoixDepartOuvert", "ReglagesLobby" }) do
	joueur:GetAttributeChangedSignal(a):Connect(bientot)
end
joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(function()
	lireReglages()
	bientot()
end)
ReplicatedStorage:GetAttributeChangedSignal("Etat"):Connect(bientot)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(bientot)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(bientot)
-- le reste (HUD du combat caché à la mort, carte du lobby cachée par un menu) n'a pas de signal : regardé 5 fois par seconde
while gui.Parent do
	task.wait(0.2)
	if modeActuel() ~= vu.mode or vu.mode == "lobby" then
		maj()
	elseif (majTemps() > 0) ~= ((vu.perdue or 0) > 0) then
		maj() -- la minute est finie
	end
end
