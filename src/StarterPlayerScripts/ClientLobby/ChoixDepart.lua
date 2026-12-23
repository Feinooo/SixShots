--[[
	SIXSHOT REVOLVERS — LOBBY : CHOIX DU SHERIFF DE DÉPART (ModuleScript, enfant de ClientLobby)
	2026-12-16. Dès que le joueur entre dans le jeu et que l'écran de chargement s'efface, s'il n'a pas encore choisi
	son revolver de départ (Et.etat.st == false), cet écran plein-écran lui présente les 5 Sheriffs basiques en 3D
	(Service, Frontier, Marshal, Ironclad, Tactical). Il en choisit 1 gratuitement (débloqué + équipé immédiatement via
	l'action serveur « ChoisirStarter ») ; les 4 autres se débloquent dans les QUÊTES (2026-12-23 ; avant : le passe).
	Pose l'attribut local « ChoixDepartOuvert » = true tant qu'il est ouvert pour que Daily Rewards attende son tour.
]]

local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}
local C, S, Et, P, ctx

local c3 = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local ENCRE = c3(16, 20, 32)
local OR = c3(255, 202, 44)
local OR_VIF = c3(255, 228, 120)
local CHAMPAGNE = c3(232, 208, 162)
local GRIS = c3(174, 186, 214)
local VERT = c3(110, 220, 52)

-- Présentation dédiée des 5 Sheriffs basiques (dans l'ordre du catalogue)
local FICHES = {
	{
		id = "Service",
		tag = "STANDARD ISSUE",
		sous = "Balanced Steel",
		desc = "Classic brushed steel frame with a matte tactical grip. Reliable in every duel.",
		accent = c3(114, 158, 224),
	},
	{
		id = "Frontier",
		tag = "WESTERN CLASSIC",
		sous = "Walnut & Brass",
		desc = "Old West silhouette with warm walnut wood and solid brass accents.",
		accent = c3(222, 156, 74),
	},
	{
		id = "Marshal",
		tag = "GOLD TRIM",
		sous = "Gilded Lawman",
		desc = "Dark gunmetal finish paired with mahogany wood and golden details.",
		accent = c3(248, 198, 66),
	},
	{
		id = "Ironclad",
		tag = "HEAVY CHROME",
		sous = "Polished Silver",
		desc = "Bright chrome-plated barrel with a stark black grip built to stand out.",
		accent = c3(198, 212, 232),
	},
	{
		id = "Tactical",
		tag = "SPEC-OPS",
		sous = "Desert Tan",
		desc = "Matte charcoal body with a desert tan polymer grip for a modern look.",
		accent = c3(196, 160, 108),
	},
}

local etat = {
	ouvert = false,
	choisi = nil,
	valide = false,
	occupe = false,
	gui = nil,
	flou = nil,
	conn = nil,
	connVp = nil,
	cartes = {},
	hudAvant = nil,
	controles = nil,
	ui = {},
}

local function tw(o, duree, props, style, sens)
	local t = TweenService:Create(o, TweenInfo.new(duree, style or Enum.EasingStyle.Quad, sens or Enum.EasingDirection.Out), props)
	t:Play()
	return t
end

local function controlesDuJeu()
	if etat.controles ~= nil then return etat.controles or nil end
	local ok, c = pcall(function()
		local ps = joueur:FindFirstChild("PlayerScripts")
		local pm = ps and ps:FindFirstChild("PlayerModule")
		return pm and require(pm):GetControls()
	end)
	etat.controles = (ok and c) or false
	return etat.controles or nil
end

local function chargementTermine()
	if joueur:GetAttribute("ChargementFini") == true then return true end
	local pg = joueur:FindFirstChild("PlayerGui")
	if pg and pg:FindFirstChild("CouvertureLangue") == nil then return true end
	return false
end

local function doitChoisir()
	return Et and type(Et.etat) == "table" and Et.etat.st == false
end

local function ficheDe(id)
	for _, f in ipairs(FICHES) do
		if f.id == id then return f end
	end
	return nil
end

local function majSelection()
	local id = etat.choisi
	local f = id and ficheDe(id) or nil
	for _, c in ipairs(etat.cartes) do
		local sel = (c.id == id)
		c.sel = sel
		c.badgeSel.Visible = sel
		c.tagCadre.Visible = not sel
		c.trait.Color = sel and OR or (c.survol and c.accent or BLANC)
		c.trait.Thickness = sel and 3.5 or (c.survol and 2.5 or 1.5)
		c.trait.Transparency = sel and 0 or (c.survol and 0.25 or 0.82)
		c.halo.BackgroundTransparency = sel and 0.62 or (c.survol and 0.74 or 0.86)
		tw(c.ech, 0.16, { Scale = sel and 1.06 or (c.survol and 1.03 or 1) }, Enum.EasingStyle.Back)
		tw(c.boite, 0.16, { Position = UDim2.fromOffset(0, sel and -10 or (c.survol and -4 or 0)) })
	end

	local U = etat.ui
	if f then
		local o = C.OBJET[f.id]
		local nom = string.upper((o and o.nom) or f.id)
		U.infoNom.Text = nom
		U.infoNom.TextColor3 = BLANC
		U.infoDesc.Text = f.desc
		U.infoTag.Text = f.tag
		U.infoTagCadre.BackgroundColor3 = f.accent
		U.infoTagCadre.Visible = true
		U.pastille.Visible = true
		if not etat.occupe and not etat.valide then
			S.desactiver(U.bConfirmer, false, "EQUIP " .. nom)
			U.bConfirmer.BackgroundColor3 = S.THEME.vertHaut
		end
	else
		U.infoNom.Text = "PICK YOUR FIRST REVOLVER"
		U.infoNom.TextColor3 = CHAMPAGNE
		U.infoDesc.Text = "Choose any of the 5 Sheriffs above to inspect it in 3D, then confirm your free starter weapon."
		U.infoTagCadre.Visible = false
		U.pastille.Visible = false
		if not etat.occupe and not etat.valide then
			S.desactiver(U.bConfirmer, true, "SELECT A SHERIFF")
		end
	end
end

local function nettoyerUI()
	if etat.conn then etat.conn:Disconnect(); etat.conn = nil end
	if etat.connVp then etat.connVp:Disconnect(); etat.connVp = nil end
	if etat.flou then etat.flou:Destroy(); etat.flou = nil end
	if etat.gui then etat.gui:Destroy(); etat.gui = nil end
	table.clear(etat.cartes)
	table.clear(etat.ui)
end

function M.fermer(instantane)
	if not etat.ouvert then return end
	etat.ouvert = false
	etat.occupe = false
	joueur:SetAttribute("ChoixDepartOuvert", nil)

	-- Rend le HUD du lobby et les contrôles si on est bien au lobby
	if ctx.gui and etat.hudAvant ~= nil then
		ctx.gui.Enabled = etat.hudAvant
	end
	etat.hudAvant = nil
	if ctx.dansLobby() then
		local ctrl = controlesDuJeu()
		if ctrl then pcall(function() ctrl:Enable() end) end
	end
	joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)

	if instantane or not etat.gui then
		nettoyerUI()
		return
	end

	local g = etat.gui
	local flou = etat.flou
	local conn = etat.conn
	local connVp = etat.connVp
	etat.gui, etat.flou, etat.conn, etat.connVp = nil, nil, nil, nil
	table.clear(etat.cartes)
	table.clear(etat.ui)

	if connVp then connVp:Disconnect() end
	if flou then tw(flou, 0.32, { Size = 0 }) end
	for _, d in ipairs(g:GetDescendants()) do
		if d:IsA("TextLabel") or d:IsA("TextButton") then
			tw(d, 0.28, { TextTransparency = 1, BackgroundTransparency = 1 })
		elseif d:IsA("ImageLabel") or d:IsA("ViewportFrame") then
			tw(d, 0.28, { ImageTransparency = 1, BackgroundTransparency = 1 })
		elseif d:IsA("Frame") then
			tw(d, 0.28, { BackgroundTransparency = 1 })
		elseif d:IsA("UIStroke") then
			tw(d, 0.28, { Transparency = 1 })
		end
	end
	task.delay(0.32, function()
		if conn then conn:Disconnect() end
		if flou then flou:Destroy() end
		if g then g:Destroy() end
	end)
end

local function confirmerChoix()
	if not etat.ouvert or etat.occupe or etat.valide or not etat.choisi then return end
	local id = etat.choisi
	local o = C.OBJET[id]
	local nom = string.upper((o and o.nom) or id)

	etat.occupe = true
	S.desactiver(etat.ui.bConfirmer, true, "...")

	task.spawn(function()
		local ok, res = Et.action("ChoisirStarter", id)
		if not etat.ouvert then return end
		if not ok then
			etat.occupe = false
			S.son("Refus")
			etat.ui.infoDesc.Text = tostring(res or "Connection problem")
			etat.ui.infoDesc.TextColor3 = S.THEME.rouge
			majSelection()
			return
		end

		etat.valide = true
		S.son("Revele_Rare")

		-- Célébration visuelle sur la carte gagnée
		for _, c in ipairs(etat.cartes) do
			if c.id == id then
				c.trait.Color = VERT
				c.trait.Thickness = 4
				c.badgeSel.BackgroundColor3 = VERT
				c.badgeSelTxt.Text = "EQUIPPED"
				tw(c.ech, 0.28, { Scale = 1.1 }, Enum.EasingStyle.Back)
				c.flash.Visible = true
				c.flash.BackgroundTransparency = 0.25
				tw(c.flash, 0.55, { BackgroundTransparency = 1 })
			else
				tw(c.ech, 0.25, { Scale = 0.92 })
				c.voile.Visible = true
				c.voile.BackgroundTransparency = 1
				tw(c.voile, 0.25, { BackgroundTransparency = 0.55 })
			end
		end

		if etat.ui.bConfirmer then
			etat.ui.bConfirmer.BackgroundColor3 = S.THEME.vertHaut
			etat.ui.bConfirmer.Text = nom .. " EQUIPPED!"
		end
		if etat.ui.infoDesc then
			etat.ui.infoDesc.TextColor3 = VERT
			etat.ui.infoDesc.Text = nom .. " is now in your loadout. Good luck in the arena!"
		end

		task.wait(0.95)
		M.fermer(false)
		task.delay(0.35, function()
			if P and P.toast then P.toast("Starter equipped: " .. nom, true) end
		end)
	end)
end

local function construireUI()
	nettoyerUI()
	local g = Instance.new("ScreenGui")
	g.Name = "ChoixStarter"
	g.DisplayOrder = 45
	g.IgnoreGuiInset = true
	g.ResetOnSpawn = false
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.Parent = joueur:WaitForChild("PlayerGui")
	etat.gui = g

	-- Flou doux sur le lobby 3D en arrière-plan
	local flou = Instance.new("BlurEffect")
	flou.Name = "FlouChoixStarter"
	flou.Size = 0
	flou.Parent = Lighting
	etat.flou = flou
	tw(flou, 0.35, { Size = 14 })

	-- Voile nuit profond plein écran
	local fond = S.cadre(g, {
		Name = "Fond", Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = c3(10, 13, 24), BackgroundTransparency = 1, Active = true, ZIndex = 1,
	})
	tw(fond, 0.3, { BackgroundTransparency = 0.18 })

	local gFond = Instance.new("UIGradient")
	gFond.Rotation = 90
	gFond.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, c3(18, 24, 42)),
		ColorSequenceKeypoint.new(0.5, c3(12, 16, 30)),
		ColorSequenceKeypoint.new(1, c3(8, 10, 18)),
	})
	gFond.Parent = fond

	-- Filets fins champagne haut & bas
	for _, y in ipairs({ { 0, 22 }, { 1, -22 } }) do
		local f = S.cadre(fond, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, y[1], y[2]),
			Size = UDim2.new(0.78, 0, 0, 2), BackgroundColor3 = CHAMPAGNE, ZIndex = 3,
		})
		local gf = Instance.new("UIGradient")
		gf.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.35),
			NumberSequenceKeypoint.new(0.5, 0.1), NumberSequenceKeypoint.new(0.8, 0.35),
			NumberSequenceKeypoint.new(1, 1),
		})
		gf.Parent = f
	end

	-- Conteneur principal centré + UIScale adaptatif (PC, tablette, mobile)
	local racine = S.cadre(fond, {
		Name = "Racine", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(1220, 680), BackgroundTransparency = 1, ZIndex = 5,
	})
	local ech = Instance.new("UIScale")
	ech.Parent = racine
	local function majEchelle()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		ech.Scale = math.clamp(math.min((vs.X - 28) / 1220, (vs.Y - 28) / 680), 0.45, 1.08)
	end
	majEchelle()
	if workspace.CurrentCamera then
		etat.connVp = workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle)
	end

	-- EN-TÊTE
	local piluleHaut = S.cadre(racine, {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 6),
		Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = c3(28, 34, 56), BackgroundTransparency = 0.1, ZIndex = 6,
	})
	S.arrondi(piluleHaut, 99)
	S.contour(piluleHaut, 1.6, OR, 0.2)
	S.marge(piluleHaut, 0, 18, 0, 18)
	local lblPil = S.texte(piluleHaut, {
		Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X,
		Text = "STARTER ARSENAL", TextSize = 15, TextColor3 = OR_VIF, ZIndex = 7,
	})
	S.contourTexte(lblPil, 1.2, ENCRE, 0)

	local titre = S.titre(racine, "CHOOSE YOUR SHERIFF", {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 42),
		Size = UDim2.fromOffset(920, 58), TextSize = 52, TextColor3 = BLANC, ZIndex = 6,
	})
	local gT = Instance.new("UIGradient")
	gT.Rotation = 90
	gT.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, BLANC),
		ColorSequenceKeypoint.new(0.55, OR_VIF),
		ColorSequenceKeypoint.new(1, OR),
	})
	gT.Parent = titre

	local sousTitre = S.texte(racine, {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 102),
		Size = UDim2.fromOffset(920, 26),
		Text = "Pick 1 of the 5 starter revolvers for free. Unlock the other 4 by completing quests!",
		TextSize = 19, TextColor3 = GRIS, ZIndex = 6,
	})
	S.contourTexte(sousTitre, 1.3, ENCRE, 0.1)

	-- RANGÉE DES 5 CARTES 3D
	local rangee = S.cadre(racine, {
		Name = "Cartes", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 152),
		Size = UDim2.fromOffset(1188, 368), BackgroundTransparency = 1, ZIndex = 6,
	})
	local liste = S.liste(rangee, 18, true, Enum.HorizontalAlignment.Center)
	liste.VerticalAlignment = Enum.VerticalAlignment.Center

	for i, f in ipairs(FICHES) do
		local o = C.OBJET[f.id]
		local nom = string.upper((o and o.nom) or f.id)

		local slot = S.cadre(rangee, {
			Name = "Slot_" .. f.id, LayoutOrder = i,
			Size = UDim2.fromOffset(222, 348), BackgroundTransparency = 1, ZIndex = 6,
		})
		local boite = S.bouton(slot, {
			Name = "Carte_" .. f.id, Text = "", AutoButtonColor = false,
			Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 26),
			BackgroundColor3 = c3(30, 36, 56), BackgroundTransparency = 0.04, ZIndex = 7,
		})
		S.arrondi(boite, 18)
		local trait = S.contour(boite, 1.5, BLANC, 0.82)
		local gCard = Instance.new("UIGradient")
		gCard.Rotation = 90
		gCard.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, c3(48, 56, 84)),
			ColorSequenceKeypoint.new(0.55, c3(28, 34, 52)),
			ColorSequenceKeypoint.new(1, c3(19, 23, 38)),
		})
		gCard.Parent = boite

		local cEch = Instance.new("UIScale")
		cEch.Scale = 0.86
		cEch.Parent = boite

		-- Halo coloré derrière le modèle 3D
		local halo = S.cadre(boite, {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.44),
			Size = UDim2.fromOffset(166, 166), BackgroundColor3 = f.accent, BackgroundTransparency = 0.86, ZIndex = 8,
		})
		S.arrondi(halo, 999)

		-- Tag style en haut (remplacé par SELECTED quand choisi)
		local tagCadre = S.cadre(boite, {
			AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 14),
			Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X,
			BackgroundColor3 = c3(18, 22, 36), BackgroundTransparency = 0.2, ZIndex = 10,
		})
		S.arrondi(tagCadre, 99)
		S.contour(tagCadre, 1.3, f.accent, 0.35)
		S.marge(tagCadre, 0, 10, 0, 10)
		local tagTxt = S.texte(tagCadre, {
			Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X,
			Text = f.tag, TextSize = 12, TextColor3 = f.accent:Lerp(BLANC, 0.25), ZIndex = 11,
		})
		S.contourTexte(tagTxt, 1, ENCRE, 0.2)

		local badgeSel = S.cadre(boite, {
			AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 12),
			Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X,
			BackgroundColor3 = OR, Visible = false, ZIndex = 11,
		})
		S.arrondi(badgeSel, 99)
		S.contour(badgeSel, 1.5, ENCRE, 0)
		S.marge(badgeSel, 0, 12, 0, 12)
		local badgeSelTxt = S.texte(badgeSel, {
			Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X,
			Text = "SELECTED", TextSize = 13, TextColor3 = ENCRE, ZIndex = 12,
		})

		-- Modèle 3D interactif dans un ViewportFrame
		local vp = Instance.new("ViewportFrame")
		vp.Name = "Apercu3D"
		vp.BackgroundTransparency = 1
		vp.Position = UDim2.fromOffset(8, 44)
		vp.Size = UDim2.new(1, -16, 0, 198)
		vp.ZIndex = 9
		vp.Parent = boite
		local apercu = S.apercuArme(vp, "Sheriff", f.id, { angle = 18, recul = 1.04 })

		-- Barre d'accent au-dessus du nom
		local sep = S.cadre(boite, {
			AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 252),
			Size = UDim2.new(0.72, 0, 0, 3), BackgroundColor3 = f.accent, ZIndex = 10,
		})
		S.arrondi(sep, 99)

		-- Nom + sous-titre de la carte
		local lblNom = S.titre(boite, nom, {
			Position = UDim2.fromOffset(10, 264), Size = UDim2.new(1, -20, 0, 34),
			TextSize = 27, TextColor3 = BLANC, ZIndex = 10,
		})
		lblNom.TextScaled = true
		local limN = Instance.new("UITextSizeConstraint")
		limN.MaxTextSize = 27
		limN.MinTextSize = 14
		limN.Parent = lblNom

		local lblSous = S.texte(boite, {
			Position = UDim2.fromOffset(10, 300), Size = UDim2.new(1, -20, 0, 22),
			Text = f.sous, TextSize = 15, TextColor3 = GRIS, ZIndex = 10,
		})
		S.contourTexte(lblSous, 1.1, ENCRE, 0.15)

		-- Pastille FREE en bas
		local lblFree = S.texte(boite, {
			Position = UDim2.fromOffset(10, 322), Size = UDim2.new(1, -20, 0, 18),
			Text = "FREE", TextSize = 13, TextColor3 = VERT, ZIndex = 10,
		})
		S.contourTexte(lblFree, 1, ENCRE, 0.2)

		-- Voile + Flash pour la célébration finale
		local voile = S.cadre(boite, {
			Size = UDim2.fromScale(1, 1), BackgroundColor3 = ENCRE, BackgroundTransparency = 1, Visible = false, ZIndex = 15,
		})
		S.arrondi(voile, 18)
		local flash = S.cadre(boite, {
			Size = UDim2.fromScale(1, 1), BackgroundColor3 = OR_VIF, BackgroundTransparency = 1, Visible = false, ZIndex = 16,
		})
		S.arrondi(flash, 18)

		local entree = {
			id = f.id, accent = f.accent, boite = boite, ech = cEch, trait = trait, halo = halo,
			tagCadre = tagCadre, badgeSel = badgeSel, badgeSelTxt = badgeSelTxt,
			voile = voile, flash = flash, apercu = apercu,
			angle = 18 + (i - 3) * 4, sel = false, survol = false,
		}
		table.insert(etat.cartes, entree)

		boite.MouseEnter:Connect(function()
			if etat.valide or etat.occupe then return end
			entree.survol = true
			if not entree.sel then
				trait.Color = f.accent
				trait.Thickness = 2.5
				trait.Transparency = 0.25
				halo.BackgroundTransparency = 0.74
				tw(cEch, 0.14, { Scale = 1.03 })
				tw(boite, 0.14, { Position = UDim2.fromOffset(0, -4) })
			end
		end)
		boite.MouseLeave:Connect(function()
			if etat.valide or etat.occupe then return end
			entree.survol = false
			if not entree.sel then
				trait.Color = BLANC
				trait.Thickness = 1.5
				trait.Transparency = 0.82
				halo.BackgroundTransparency = 0.86
				tw(cEch, 0.14, { Scale = 1 })
				tw(boite, 0.14, { Position = UDim2.fromOffset(0, 0) })
			end
		end)
		boite.Activated:Connect(function()
			if etat.valide or etat.occupe then return end
			etat.choisi = f.id
			S.son("Texte_Pop", 1.02)
			majSelection()
		end)

		-- Entrée en cascade chorégraphiée
		task.delay(0.05 + (i - 1) * 0.065, function()
			if not boite.Parent then return end
			tw(cEch, 0.34, { Scale = 1 }, Enum.EasingStyle.Back)
			tw(boite, 0.34, { Position = UDim2.fromOffset(0, 0) }, Enum.EasingStyle.Back)
			S.son("Recap_Carte", 0.92 + i * 0.04, 0.28)
		end)
	end

	-- BANDEAU DE DÉTAIL + CONFIRMATION EN BAS
	local bas = S.panneauSombre(racine, {
		Name = "Bas", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12),
		Size = UDim2.fromOffset(1188, 118), BackgroundTransparency = 0.08, ZIndex = 7,
	})
	S.arrondi(bas, 18)
	S.contour(bas, 1.6, CHAMPAGNE, 0.65)

	local infos = S.cadre(bas, {
		Position = UDim2.fromOffset(26, 16), Size = UDim2.new(1, -350, 1, -32),
		BackgroundTransparency = 1, ZIndex = 8,
	})
	local ligneTitre = S.cadre(infos, { Size = UDim2.new(1, 0, 0, 34), BackgroundTransparency = 1, ZIndex = 8 })
	local lT = S.liste(ligneTitre, 10, true)
	lT.VerticalAlignment = Enum.VerticalAlignment.Center

	local infoNom = S.titre(ligneTitre, "PICK YOUR FIRST REVOLVER", {
		LayoutOrder = 1, Size = UDim2.fromOffset(0, 34), AutomaticSize = Enum.AutomaticSize.X,
		TextSize = 28, TextColor3 = CHAMPAGNE, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 9,
	})
	local pastille = S.pastilleRarete(ligneTitre, "COMMON", { LayoutOrder = 2, Size = UDim2.fromOffset(0, 24), Visible = false, ZIndex = 9 })
	local infoTagCadre = S.cadre(ligneTitre, {
		LayoutOrder = 3, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = OR, Visible = false, ZIndex = 9,
	})
	S.arrondi(infoTagCadre, 99)
	S.marge(infoTagCadre, 0, 10, 0, 10)
	local infoTag = S.texte(infoTagCadre, {
		Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X,
		Text = "", TextSize = 13, TextColor3 = ENCRE, ZIndex = 10,
	})

	local infoDesc = S.texte(infos, {
		Position = UDim2.fromOffset(0, 42), Size = UDim2.new(1, 0, 0, 44),
		Text = "Choose any of the 5 Sheriffs above to inspect it in 3D, then confirm your free starter weapon.",
		TextSize = 18, TextColor3 = GRIS, TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 9,
	})
	S.contourTexte(infoDesc, 1.2, ENCRE, 0.15)

	local bConfirmer = S.boutonVert(bas, "SELECT A SHERIFF", {
		Name = "Confirmer", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -24, 0.5, 0),
		Size = UDim2.fromOffset(296, 66), TextSize = 25, ZIndex = 9,
	})
	S.marge(bConfirmer, 0, 12, 0, 12)
	if S.uneLigne then S.uneLigne(bConfirmer, 25, 11) else bConfirmer.TextScaled = true end
	S.desactiver(bConfirmer, true, "SELECT A SHERIFF")
	bConfirmer.Activated:Connect(function()
		if S.estDesactive and S.estDesactive(bConfirmer) then return end
		confirmerChoix()
	end)

	etat.ui = {
		infoNom = infoNom, infoDesc = infoDesc, infoTag = infoTag, infoTagCadre = infoTagCadre,
		pastille = pastille, bConfirmer = bConfirmer,
	}

	-- Sons boutons sur nos boutons aussi
	local sb = ctx.modules.SonsBoutons
	if sb and type(sb.brancher) == "function" then pcall(sb.brancher, g) end

	-- Boucle de rotation 3D douce des 5 revolvers
	local t0 = os.clock()
	etat.conn = RunService.RenderStepped:Connect(function(dt)
		dt = math.min(dt, 0.05)
		local t = os.clock() - t0
		for i, c in ipairs(etat.cartes) do
			if c.apercu and c.apercu.placer then
				if c.sel then
					c.angle = (c.angle + dt * 42) % 360
				elseif c.survol then
					c.angle = (c.angle + dt * 28) % 360
				else
					local cible = 18 + math.sin(t * 1.1 + i * 0.9) * 8
					local diff = ((cible - c.angle + 180) % 360) - 180
					c.angle += diff * math.min(1, dt * 4)
				end
				c.apercu.placer(c.angle)
			end
		end
	end)
end

function M.ouvrir()
	if etat.ouvert then return true end
	if not ctx or not ctx.dansLobby() or joueur:GetAttribute("EnArene") == true then return false end
	etat.ouvert = true
	etat.choisi = nil
	etat.valide = false
	etat.occupe = false
	joueur:SetAttribute("ChoixDepartOuvert", true)
	joueur:SetAttribute("UIOuverte", true)

	P.fermer(true)
	if ctx.gui then
		etat.hudAvant = ctx.gui.Enabled
		ctx.gui.Enabled = false
	end
	local ctrl = controlesDuJeu()
	if ctrl then pcall(function() ctrl:Disable() end) end

	construireUI()
	majSelection()
	return true
end

local function essayerOuvrir()
	if etat.ouvert or not doitChoisir() then return end
	if not ctx.dansLobby() or joueur:GetAttribute("EnArene") == true or ctx.enAttente() then return end
	if not chargementTermine() then return end
	M.ouvrir()
end

function M.estOuvert() return etat.ouvert end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P

	Et.surChange(function()
		if etat.ouvert and not doitChoisir() and not etat.valide then
			M.fermer(false)
			return
		end
		essayerOuvrir()
	end)

	joueur:GetAttributeChangedSignal("ChargementFini"):Connect(essayerOuvrir)

	ctx.surMode(function(enLobby)
		if not enLobby then
			if etat.ouvert then M.fermer(true) end
		else
			essayerOuvrir()
		end
	end)

	-- Filet de sécurité si l'écran de chargement était absent ou déjà détruit
	task.delay(2, essayerOuvrir)
	task.delay(6, essayerOuvrir)
end

return M
