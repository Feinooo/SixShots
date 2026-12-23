--[[
	SIX SHOTS — LOBBY : PANNEAUX (ModuleScript, enfant du LocalScript ClientLobby)
	2026-12-11 (mission LOBBY) ; 2026-12-12 (LOBBY v2 « façon Arène », lot UI-A) : nouvelle DA.
	Un seul panneau ouvert à la fois (INVENTORY, BATTLE PASS, CRATES, SHOP, REWARDS, LEADERBOARDS, RANKED...), même
	cadre pour tous : ~72 % x 78 % de l'écran (plus grand au doigt), centré, le lobby assombri derrière ; titre en haut à
	gauche avec l'icône du menu ; croix ronde rouge en haut à droite ; Échap / clic hors du panneau / croix = ferme.
	+ messages rapides (toast) et fenêtre de confirmation, dans la même DA.
	API inchangée (docs/lobby/CONTRAT_UI.md) ; nouvelle option de P.enregistrer : icone = nom d'image de Style.IMAGES
	(par défaut « menu_<nom du panneau> », avec un secours dessiné).
	2026-12-12 (LOBBY v4, agent MENUS) : fermeture douce aussi (croix / Échap / voile : le panneau rétrécit un peu et
	le voile s'éclaircit en 0,12-0,16 s) ; P.fermer(true) reste sec (un menu en remplace un autre) ; la fenêtre de
	confirmation sort en douceur.
]]

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local joueur = Players.LocalPlayer

local P = {}
local S -- Style (donné par init)
local panneaux = {}   -- [nom] = { cadre, contenu, def, ech, titre, construit }
local ouvert = nil
local abonnes = {}

P.gui = nil

local TRANSPARENCE_VOILE = 0.42
local Y_TOAST = -236 -- au-dessus du bouton PLAY du HUD
-- centre du panneau : au milieu de la bande libre entre les pièces (haut) et la rangée des menus (bas) sur PC
local function POSITION_PANNEAU(tactile)
	return tactile and UDim2.fromScale(0.5, 0.5) or UDim2.new(0.5, 0, 0.5, -20)
end

-- message rapide : une pilule sombre (point vert = ok, rouge = refus) qui apparaît puis s'efface
local function construireToast(gui)
	if S.Ecran.telephone() then Y_TOAST = -196 end -- (2026-12-21) PLAY est plus bas sur téléphone
	local g = Instance.new("CanvasGroup")
	g.Name = "Toast"
	g.AnchorPoint = Vector2.new(0.5, 1)
	g.Position = UDim2.new(0.5, 0, 1, Y_TOAST)
	g.Size = UDim2.fromOffset(0, 48)
	g.AutomaticSize = Enum.AutomaticSize.X
	g.BackgroundColor3 = Color3.fromRGB(16, 18, 30)
	g.BackgroundTransparency = 0.06
	g.BorderSizePixel = 0
	g.GroupTransparency = 1
	g.Visible = false
	g.ZIndex = 90
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = g
	S.marge(g, 0, 22, 0, 16)
	local l = S.liste(g, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local point = S.cadre(g, { Name = "Point", LayoutOrder = 1, Size = UDim2.fromOffset(16, 16), BackgroundColor3 = S.THEME.vertHaut })
	local c2 = Instance.new("UICorner")
	c2.CornerRadius = UDim.new(1, 0)
	c2.Parent = point
	S.contour(point, 2, S.ENCRE, 0)
	local lbl = S.texte(g, { Name = "Texte", LayoutOrder = 2, Size = UDim2.fromOffset(0, 32), AutomaticSize = Enum.AutomaticSize.X,
		Text = "", TextSize = 20 })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(820, 32)
	lim.Parent = lbl
	lbl.TextTruncate = Enum.TextTruncate.AtEnd
	P.toastCadre = g
	P.toastPoint = point
	P.toastLbl = lbl
	P.toastTrait = S.contourTexte(lbl, 1.5, S.ENCRE, 0)
	g.Parent = gui
end

function P.init(gui, style)
	P.gui = gui
	S = style
	-- voile derrière le panneau ouvert (clic dessus = fermer) : le lobby reste deviné
	P.voile = Instance.new("TextButton")
	P.voile.Name = "Voile"
	P.voile.Text = ""
	P.voile.AutoButtonColor = false
	P.voile.BorderSizePixel = 0
	P.voile.BackgroundColor3 = Color3.fromRGB(8, 10, 20)
	P.voile.BackgroundTransparency = 1
	P.voile.Size = UDim2.fromScale(1, 1)
	P.voile.Visible = false
	P.voile.ZIndex = 29 -- sous le HUD (30) : ses menus restent cliquables quand un panneau est ouvert
	P.voile.Parent = gui
	-- (2026-12-23) faire tourner l'arme ou défiler une liste, puis relâcher n'importe où, ne ferme plus rien (ClicDehors)
	S.clicDehors(P.voile, function()
		if ouvert then return panneaux[ouvert].cadre end
		return S.ClicDehors.zones.reglages
	end, function()
		-- (2026-12-12) les RÉGLAGES (dessinés par ArenaMenu) se servent aussi de ce voile dans le lobby
		if joueur:GetAttribute("ReglagesLobby") == true then joueur:SetAttribute("FermerReglages", os.clock()) end
		P.fermer()
	end)
	joueur:GetAttributeChangedSignal("ReglagesLobby"):Connect(function()
		if ouvert then return end -- un panneau du lobby est ouvert : il a déjà le voile
		local r = joueur:GetAttribute("ReglagesLobby") == true
		P.voile.Visible = r
		if r then S.tween(P.voile, 0.18, { BackgroundTransparency = TRANSPARENCE_VOILE }) else P.voile.BackgroundTransparency = 1 end
	end)
	construireToast(gui)
	UserInputService.InputBegan:Connect(function(input, traite)
		-- (Échap arrive toujours « déjà traité », à cause du menu de Roblox : on l'écoute quand même, sauf en train d'écrire)
		if traite and (input.KeyCode ~= Enum.KeyCode.Escape or UserInputService:GetFocusedTextBox()) then return end
		if input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB then
			if ouvert then P.fermer() end
		end
	end)
end

-- def = { titre = "INVENTORY", largeur = 1150, hauteur = 740, couleur = Color3 (couleur du secours de l'icône),
--         icone = "menu_inventaire" (facultatif), construire = function(contenu, cadre) end (une fois),
--         ouvrir = function(args) end, fermer = function() end }
-- Renvoie le cadre du contenu (sous le titre) et le cadre du panneau.
function P.enregistrer(nom, def)
	local tactile = S.tactile()
	-- PC : 72 % de large, et en hauteur tout l'écran moins la bande des pièces (haut) et la rangée des menus (bas), qui
	-- restent visibles et cliquables (sur grand écran : ~78 %, plafonné par largeur/hauteur). Doigt : 90 % x 90 %
	-- (la rangée du bas se cache alors pendant qu'un panneau est ouvert).
	local cadre = S.cadre(P.gui, { Name = "Panneau_" .. nom, AnchorPoint = Vector2.new(0.5, 0.5), Position = POSITION_PANNEAU(tactile),
		Size = tactile and UDim2.fromScale(0.9, 0.9) or UDim2.new(0.72, 0, 1, -164), BackgroundColor3 = S.THEME.panneau,
		BackgroundTransparency = 0.06, Visible = false, ZIndex = 31, Active = true })
	local limite = Instance.new("UISizeConstraint")
	limite.MaxSize = Vector2.new(def.largeur or 1150, def.hauteur or 740)
	limite.Parent = cadre
	S.arrondi(cadre, S.RAYON.panneau)
	local lisere = S.contour(cadre, 1.5, Color3.new(1, 1, 1), 0.88)
	lisere.Name = "Lisere"
	-- le haut un peu plus clair que le bas (n'agit que sur le fond du panneau)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(196, 198, 210))
	g.Parent = cadre
	local ech = Instance.new("UIScale")
	ech.Parent = cadre
	-- en-tête : icône + titre à gauche, croix ronde à droite
	S.iconeMenu(cadre, def.icone or ("menu_" .. nom), { Name = "Icone", Position = UDim2.fromOffset(18, 12), Size = UDim2.fromOffset(48, 48), ZIndex = 32 }, def.couleur)
	local titre = S.titre(cadre, def.titre or nom, { Name = "Titre", Position = UDim2.fromOffset(76, 14), Size = UDim2.new(1, -150, 0, 44),
		TextSize = 32, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 32 })
	local taille = tactile and 50 or 44
	local fermer = S.boutonRond(cadre, "X", S.THEME.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 14),
		Size = UDim2.fromOffset(taille, taille), TextSize = 24, ZIndex = 33 })
	fermer:SetAttribute("SansSon", true) -- P.fermer joue déjà « Fermer »
	fermer.Activated:Connect(function() P.fermer() end)
	local contenu = S.cadre(cadre, { Name = "Contenu", Position = UDim2.fromOffset(20, 72), Size = UDim2.new(1, -40, 1, -88), BackgroundTransparency = 1, ZIndex = 32 })
	panneaux[nom] = { cadre = cadre, contenu = contenu, def = def, ech = ech, titre = titre, construit = false, pos = POSITION_PANNEAU(tactile) }
	return contenu, cadre
end

function P.ouvert() return ouvert end
function P.existe(nom) return panneaux[nom] ~= nil end

-- (2026-12-12, LOBBY v4) un panneau qui se ferme en douceur reste visible ~0,12 s : on le rend inerte pendant ce temps
-- (Interactable) et un panneau rouvert tout de suite annule sa fermeture (jeton)
local function interactif(cadre, oui)
	pcall(function() cadre.Interactable = oui end)
end
local jetonVoile = 0

-- (2026-12-23) la fenêtre de discussion de Roblox (haut gauche, 475 x 235) passe PAR-DESSUS nos menus et mange leurs clics, même
-- estompée : les onglets du haut de la boutique ne répondaient pas. À la souris on la cache tant qu'un menu est ouvert (sauf
-- pendant un échange : on s'y parle), et elle revient ensuite. Au doigt elle est déjà repliée.
local TextChatService = game:GetService("TextChatService")
local chatCachePar = {}
local function majChat()
	local reglages = joueur:GetAttribute("ReglagesLobby") == true
	local cache = (ouvert ~= nil and ouvert ~= "echange") or reglages or next(chatCachePar) ~= nil
	for _, classe in ipairs({ "ChatWindowConfiguration", "ChatInputBarConfiguration" }) do
		local c = TextChatService:FindFirstChildOfClass(classe)
		if c and c.Enabled == cache then c.Enabled = not cache end
	end
end
-- un écran qui n'est pas un panneau (la vitrine) : P.cacherChat("vitrine", true) puis false
function P.cacherChat(raison, oui)
	if UserInputService.TouchEnabled and not UserInputService.MouseEnabled then return end
	chatCachePar[raison] = oui and true or nil
	task.defer(majChat)
end
if not (UserInputService.TouchEnabled and not UserInputService.MouseEnabled) then
	table.insert(abonnes, function() task.defer(majChat) end)
	joueur:GetAttributeChangedSignal("ReglagesLobby"):Connect(function() task.defer(majChat) end)
end

function P.ouvrir(nom, args)
	local p = panneaux[nom]
	if not p then return end
	-- (LOBBY v4) d'un menu à l'autre, le voile garde sa teinte (avant : il s'éclaircissait puis revenait, un petit flash)
	local voileAvant = P.voile.Visible and P.voile.BackgroundTransparency or 1
	if ouvert and ouvert ~= nom then P.fermer(true) end
	P.voile.BackgroundTransparency = voileAvant
	-- (2026-12-12) les réglages d'ArenaMenu sont ouverts : on les ferme, ce menu-ci prend la place
	if joueur:GetAttribute("ReglagesLobby") == true then joueur:SetAttribute("FermerReglages", os.clock()) end
	if not p.construit then
		p.construit = true
		if p.def.construire then
			local ok, err = pcall(p.def.construire, p.contenu, p.cadre)
			if not ok then warn("[LOBBY] panneau " .. nom .. " : " .. tostring(err)) end
		end
	end
	local dejaOuvert = (ouvert == nom)
	ouvert = nom
	p.jeton = (p.jeton or 0) + 1 -- annule une fermeture en cours
	jetonVoile += 1
	interactif(p.cadre, true)
	p.cadre.Visible = true
	P.voile.Visible = true
	if not dejaOuvert then
		-- apparition douce et rapide : le voile s'assombrit, le panneau monte un peu en grandissant
		S.tween(P.voile, S.DUREE and S.DUREE.voile or 0.16, { BackgroundTransparency = TRANSPARENCE_VOILE })
		p.cadre.Position = p.pos + UDim2.fromOffset(0, 16)
		S.tween(p.cadre, 0.2, { Position = p.pos })
		p.ech.Scale = 0.95
		S.tween(p.ech, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
		S.son("Ouvrir")
	end
	if p.def.ouvrir then
		local ok, err = pcall(p.def.ouvrir, args)
		if not ok then warn("[LOBBY] ouvrir " .. nom .. " : " .. tostring(err)) end
	end
	joueur:SetAttribute("UIOuverte", true)
	for _, f in ipairs(abonnes) do task.spawn(f, nom) end
end

-- silencieux = true : fermeture sèche et sans son (un autre menu prend la place, une ouverture de caisse...) ;
-- sinon (croix, Échap, voile, 2e clic sur le menu) : le panneau redescend un peu en rétrécissant et le voile s'éclaircit
function P.fermer(silencieux)
	local nom = ouvert
	if not nom then return end
	local p = panneaux[nom]
	ouvert = nil
	jetonVoile += 1
	if p then
		p.jeton = (p.jeton or 0) + 1
		if silencieux then
			p.cadre.Visible = false
		else
			local mon = p.jeton
			local duree = S.DUREE and S.DUREE.fermeture or 0.12
			interactif(p.cadre, false)
			S.tween(p.ech, duree, { Scale = 0.95 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			S.tween(p.cadre, duree, { Position = p.pos + UDim2.fromOffset(0, 10) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			task.delay(duree + 0.02, function()
				if p.jeton ~= mon then return end -- rouvert entre-temps
				p.cadre.Visible = false
				interactif(p.cadre, true)
				p.ech.Scale = 1
				p.cadre.Position = p.pos
			end)
		end
		if p.def.fermer then pcall(p.def.fermer) end
	end
	-- voile : les réglages d'ArenaMenu le gardent s'ils prennent la place (attribut ReglagesLobby)
	if silencieux then
		P.voile.Visible = false
		P.voile.BackgroundTransparency = 1
	else
		local monVoile = jetonVoile
		local t = S.tween(P.voile, S.DUREE and S.DUREE.voile or 0.16, { BackgroundTransparency = 1 })
		t.Completed:Connect(function()
			if monVoile ~= jetonVoile or ouvert or joueur:GetAttribute("ReglagesLobby") == true then return end
			P.voile.Visible = false
		end)
	end
	if not silencieux then S.son("Fermer") end
	joueur:SetAttribute("UIOuverte", false)
	for _, f in ipairs(abonnes) do task.spawn(f, nil) end
end

function P.basculer(nom, args)
	if ouvert == nom then P.fermer() else P.ouvrir(nom, args) end
end

-- f(nomOuvert ou nil) à chaque ouverture / fermeture
function P.surChange(f) table.insert(abonnes, f) end

-- message rapide au-dessus du bouton PLAY (ok = true : point vert ; false : point rouge + son de refus)
local jetonToast = 0
function P.toast(texte, ok)
	if not P.toastCadre then return end
	jetonToast += 1
	local mon = jetonToast
	local g = P.toastCadre
	P.toastLbl.Text = texte or ""
	P.toastLbl.TextColor3 = ok and Color3.new(1, 1, 1) or Color3.fromRGB(255, 150, 155)
	P.toastPoint.BackgroundColor3 = ok and S.THEME.vertHaut or S.THEME.rouge
	g.Visible = true
	g.GroupTransparency = 1
	g.Position = UDim2.new(0.5, 0, 1, Y_TOAST + 12)
	S.tween(g, 0.16, { GroupTransparency = 0, Position = UDim2.new(0.5, 0, 1, Y_TOAST) })
	if not ok then S.son("Refus") end
	task.delay(2.2, function()
		if mon ~= jetonToast then return end
		local t = S.tween(g, 0.35, { GroupTransparency = 1 })
		t.Completed:Connect(function()
			if mon == jetonToast then g.Visible = false end
		end)
	end)
end

-- fenêtre « Are you sure? » ; surOui() si confirmé
function P.confirmer(titre, texte, libelleOui, surOui)
	local tactile = S.tactile()
	local fond = Instance.new("TextButton")
	fond.Name = "Confirmation"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(8, 10, 20)
	fond.BackgroundTransparency = 0.4
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 80
	fond.Parent = P.gui
	local boite = S.panneauSombre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = tactile and UDim2.fromOffset(520, 272) or UDim2.fromOffset(470, 252), BackgroundTransparency = 0.03, ZIndex = 81, Active = true })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.92
	ech.Parent = boite
	S.tween(ech, 0.18, { Scale = 1 }, Enum.EasingStyle.Back)
	S.titre(boite, titre or "", { Position = UDim2.fromOffset(22, 16), Size = UDim2.new(1, -44, 0, 38), TextSize = 28, ZIndex = 82 })
	S.texte(boite, { Position = UDim2.fromOffset(22, 60), Size = UDim2.new(1, -44, 1, -142), Text = texte or "", TextSize = 18,
		TextWrapped = true, TextColor3 = S.THEME.gris, ZIndex = 82 })
	local hB = tactile and 56 or 52
	local non = S.boutonGris(boite, "CANCEL", { Position = UDim2.new(0, 22, 1, -(hB + 18)), Size = UDim2.new(0.5, -28, 0, hB), TextSize = 20, ZIndex = 82 })
	non:SetAttribute("SonBouton", "Retour") -- (LOBBY v3) son « retour » (SonsBoutons)
	local oui = S.boutonVert(boite, libelleOui or "YES", { Position = UDim2.new(0.5, 6, 1, -(hB + 18)), Size = UDim2.new(0.5, -28, 0, hB), TextSize = 22, ZIndex = 82 })
	local fini = false
	local function fermer()
		if fini then return end
		fini = true
		-- (LOBBY v4) sortie douce : le fond s'éclaircit, la boîte rétrécit un peu, puis tout disparaît
		S.tween(fond, S.DUREE and S.DUREE.fermeture or 0.12, { BackgroundTransparency = 1 })
		if S.animerSortie then
			S.animerSortie(boite, function() fond:Destroy() end)
		else
			fond:Destroy()
		end
	end
	S.clicDehors(fond, boite, fermer)
	non.Activated:Connect(fermer)
	oui.Activated:Connect(function()
		if fini then return end
		fermer()
		if surOui then surOui() end
	end)
	return fond
end

return P
