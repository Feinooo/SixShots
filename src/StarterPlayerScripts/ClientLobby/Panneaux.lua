--[[
	SIX SHOTS — LOBBY : PANNEAUX (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	Un seul panneau ouvert à la fois (INVENTORY, BATTLE PASS, CRATES, SHOP, REWARDS, LEADERBOARDS, RANKED...),
	même cadre pour tous (titre, bouton X, animation, grand sur téléphone), + messages rapides (toast) et une
	fenêtre de confirmation. Les modules de menus enregistrent leur panneau ici (voir docs/lobby/CONTRAT_UI.md).
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local joueur = Players.LocalPlayer

local P = {}
local S -- Style (donné par init)
local panneaux = {}   -- [nom] = { cadre, contenu, def }
local ouvert = nil
local abonnes = {}

P.gui = nil

function P.init(gui, style)
	P.gui = gui
	S = style
	-- voile derrière le panneau ouvert (clic dessus = fermer)
	P.voile = Instance.new("TextButton")
	P.voile.Name = "Voile"
	P.voile.Text = ""
	P.voile.AutoButtonColor = false
	P.voile.BackgroundColor3 = Color3.fromRGB(6, 8, 14)
	P.voile.BackgroundTransparency = 1
	P.voile.Size = UDim2.fromScale(1, 1)
	P.voile.Visible = false
	P.voile.ZIndex = 29 -- sous le HUD (30) : ses menus restent cliquables quand un panneau est ouvert
	P.voile.Parent = gui
	P.voile.Activated:Connect(function() P.fermer() end)
	-- toast
	P.toastLbl = S.texte(gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -120), Size = UDim2.fromOffset(640, 34),
		Text = "", Font = S.F.titre, TextSize = 20, TextTransparency = 1, ZIndex = 90 })
	P.toastTrait = S.contourTexte(P.toastLbl, 2, Color3.new(0, 0, 0), 1)
	UserInputService.InputBegan:Connect(function(input, traite)
		if traite then return end
		if input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB then
			if ouvert then P.fermer() end
		end
	end)
end

-- def = { titre = "INVENTORY", largeur = 1100, hauteur = 720, couleur = Color3 (trait du haut),
--         construire = function(contenu, cadre) end (une fois), ouvrir = function(args) end, fermer = function() end }
-- Renvoie le cadre du contenu (sous le titre).
function P.enregistrer(nom, def)
	local tactile = S.tactile()
	local cadre = S.cadre(P.gui, { Name = "Panneau_" .. nom, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52),
		Size = tactile and UDim2.fromScale(0.98, 0.94) or UDim2.fromScale(0.92, 0.86), BackgroundColor3 = S.THEME.fond,
		BackgroundTransparency = 0.02, Visible = false, ZIndex = 31 })
	local limite = Instance.new("UISizeConstraint")
	limite.MaxSize = Vector2.new(def.largeur or 1100, def.hauteur or 720)
	limite.Parent = cadre
	S.arrondi(cadre, 14)
	S.contour(cadre, 2.5, Color3.new(0, 0, 0), 0.05)
	S.arrondi(S.cadre(cadre, { Position = UDim2.fromOffset(18, 0), Size = UDim2.new(1, -36, 0, 3), BackgroundColor3 = def.couleur or S.THEME.accent, ZIndex = 32 }), 2)
	local ech = Instance.new("UIScale")
	ech.Parent = cadre
	local titre = S.texte(cadre, { Name = "Titre", Position = UDim2.fromOffset(24, 14), Size = UDim2.new(1, -110, 0, 34), Text = def.titre or nom,
		Font = S.F.titre, TextSize = 26, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 32 })
	S.contourTexte(titre, 2, Color3.new(0, 0, 0), 0.2)
	local taille = tactile and 48 or 38
	local fermer = S.bouton(cadre, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 12), Size = UDim2.fromOffset(taille, taille),
		Text = "X", TextSize = 18, BackgroundColor3 = S.THEME.carte2, AutoButtonColor = false, ZIndex = 33 })
	S.arrondi(fermer, 9)
	S.contour(fermer, 1.5, Color3.new(0, 0, 0), 0.25)
	fermer.MouseEnter:Connect(function() S.tween(fermer, 0.1, { BackgroundColor3 = S.THEME.rouge }) end)
	fermer.MouseLeave:Connect(function() S.tween(fermer, 0.1, { BackgroundColor3 = S.THEME.carte2 }) end)
	fermer.Activated:Connect(function() P.fermer() end)
	local contenu = S.cadre(cadre, { Name = "Contenu", Position = UDim2.fromOffset(16, 58), Size = UDim2.new(1, -32, 1, -72), BackgroundTransparency = 1, ZIndex = 32 })
	panneaux[nom] = { cadre = cadre, contenu = contenu, def = def, ech = ech, titre = titre, construit = false }
	return contenu, cadre
end

function P.ouvert() return ouvert end
function P.existe(nom) return panneaux[nom] ~= nil end

function P.ouvrir(nom, args)
	local p = panneaux[nom]
	if not p then return end
	if ouvert and ouvert ~= nom then P.fermer(true) end
	if not p.construit then
		p.construit = true
		if p.def.construire then
			local ok, err = pcall(p.def.construire, p.contenu, p.cadre)
			if not ok then warn("[LOBBY] panneau " .. nom .. " : " .. tostring(err)) end
		end
	end
	ouvert = nom
	p.cadre.Visible = true
	P.voile.Visible = true
	S.tween(P.voile, 0.15, { BackgroundTransparency = 0.45 })
	p.ech.Scale = 0.93
	S.tween(p.ech, 0.16, { Scale = 1 }, Enum.EasingStyle.Back)
	S.son("Ouvrir")
	if p.def.ouvrir then
		local ok, err = pcall(p.def.ouvrir, args)
		if not ok then warn("[LOBBY] ouvrir " .. nom .. " : " .. tostring(err)) end
	end
	joueur:SetAttribute("UIOuverte", true)
	for _, f in ipairs(abonnes) do task.spawn(f, nom) end
end

function P.fermer(silencieux)
	local nom = ouvert
	if not nom then return end
	local p = panneaux[nom]
	ouvert = nil
	if p then
		p.cadre.Visible = false
		if p.def.fermer then pcall(p.def.fermer) end
	end
	P.voile.Visible = false
	P.voile.BackgroundTransparency = 1
	if not silencieux then S.son("Fermer") end
	joueur:SetAttribute("UIOuverte", false)
	for _, f in ipairs(abonnes) do task.spawn(f, nil) end
end

function P.basculer(nom, args)
	if ouvert == nom then P.fermer() else P.ouvrir(nom, args) end
end

-- f(nomOuvert ou nil) à chaque ouverture / fermeture
function P.surChange(f) table.insert(abonnes, f) end

-- message rapide en bas de l'écran (vert = ok, rouge = refus)
local tw1, tw2
function P.toast(texte, ok)
	P.toastLbl.Text = texte or ""
	P.toastLbl.TextColor3 = ok and S.THEME.vert or S.THEME.rouge
	P.toastLbl.TextTransparency = 0
	P.toastTrait.Transparency = 0
	if tw1 then tw1:Cancel() end
	if tw2 then tw2:Cancel() end
	local ti = TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 1.8)
	tw1 = TweenService:Create(P.toastLbl, ti, { TextTransparency = 1 })
	tw2 = TweenService:Create(P.toastTrait, ti, { Transparency = 1 })
	tw1:Play()
	tw2:Play()
	if not ok then S.son("Refus") end
end

-- fenêtre « Are you sure? » ; surOui() si confirmé
function P.confirmer(titre, texte, libelleOui, surOui)
	local fond = Instance.new("TextButton")
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BackgroundColor3 = Color3.new(0, 0, 0)
	fond.BackgroundTransparency = 0.45
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 80
	fond.Parent = P.gui
	local boite = S.cadre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(440, 230),
		BackgroundColor3 = S.THEME.fond, ZIndex = 81, Active = true })
	S.arrondi(boite, 14)
	S.contour(boite, 2.5, Color3.new(0, 0, 0), 0)
	local t = S.texte(boite, { Position = UDim2.fromOffset(20, 16), Size = UDim2.new(1, -40, 0, 30), Text = titre, Font = S.F.titre, TextSize = 24, ZIndex = 82 })
	S.contourTexte(t, 2, Color3.new(0, 0, 0), 0.2)
	S.texte(boite, { Position = UDim2.fromOffset(20, 54), Size = UDim2.new(1, -40, 0, 90), Text = texte, Font = S.F.gras, TextSize = 17,
		TextWrapped = true, TextColor3 = S.THEME.gris, ZIndex = 82 })
	local non = S.bouton(boite, { Position = UDim2.new(0, 20, 1, -68), Size = UDim2.new(0.5, -26, 0, 50), Text = "CANCEL", ZIndex = 82, AutoButtonColor = false })
	S.arrondi(non, 10)
	S.contour(non, 2, Color3.new(0, 0, 0), 0.1)
	local oui = S.boutonAction(boite, libelleOui or "YES", S.THEME.accent, { Position = UDim2.new(0.5, 6, 1, -68), Size = UDim2.new(0.5, -26, 0, 50), ZIndex = 82 })
	local function fermer() fond:Destroy() end
	fond.Activated:Connect(fermer)
	non.Activated:Connect(function() S.son("clic") fermer() end)
	oui.Activated:Connect(function()
		fermer()
		surOui()
	end)
	S.survol(non)
	return fond
end

return P
