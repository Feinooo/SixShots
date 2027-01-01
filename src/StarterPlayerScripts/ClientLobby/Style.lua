--[[
	SIX SHOTS — LOBBY : STYLE (ModuleScript, enfant du LocalScript ClientLobby)
	2026-12-11 (mission LOBBY) ; 2026-12-12 (LOBBY v2 « façon Arène », lot UI-A) : la DA d'« Arène des revolvers »
	pour TOUT le hors-combat (contrat : docs/lobby_v2/CONTRAT_UI_V2.md) :
	  - une seule police, Fredoka One (S.POLICE) ; textes blancs à contour sombre (S.ENCRE) ;
	  - panneaux bleu-gris très sombres arrondis, à peine transparents, au plus un liseré clair ;
	  - boutons « 3D » (dégradé haut -> bas + lèvre sombre en bas + contour foncé de la même teinte) qui
	    s'enfoncent au clic ; vert = action (PLAY, BUY, CLAIM, EQUIP), bleu = secondaire, or = premium, rouge = fermer ;
	  - raretés : exactement C.RARETES partout.
	Toutes les fonctions de la v1 gardent leur nom et leur signature (les menus s'en servent) ; les nouvelles
	(S.titre, S.panneauSombre, S.boutonVert/Bleu/Or/Gris, S.desactiver, S.pill, S.onglets, S.carteObjet, S.badge,
	S.compteARebours, S.dateOuvertureClasse, S.iconeMenu...) sont décrites dans docs/lobby_v2/UI_A.md.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local joueur = Players.LocalPlayer

local S = {}
local c3 = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)

---------------------------------------------------------------------------
-- DA
---------------------------------------------------------------------------
S.POLICE = Enum.Font.FredokaOne
S.ENCRE = c3(22, 24, 38) -- couleur des contours de texte (et de tout ce qui était « noir »)

S.THEME = {
	-- clés de la v1 (mêmes noms, nouvelles teintes)
	fond = c3(26, 30, 44),       -- fond des panneaux
	carte = c3(40, 46, 66),      -- carte dans un panneau
	carte2 = c3(58, 66, 94),     -- surface secondaire (case, bouton discret)
	accent = c3(255, 196, 40),   -- or
	cyan = c3(70, 190, 255),
	orange = c3(255, 140, 40),
	texte = c3(255, 255, 255),
	gris = c3(170, 180, 206),    -- texte secondaire
	vert = c3(105, 205, 40),
	rouge = c3(255, 70, 80),     -- fermer / danger
	noir = S.ENCRE,              -- texte sombre (sur un bouton clair)
	violet = c3(150, 90, 255),
	premium = c3(255, 196, 40),
	piece = c3(255, 200, 40),
	-- v2
	panneau = c3(26, 30, 44),
	bleu = c3(60, 140, 255),     -- bouton secondaire, onglet choisi
	dore = c3(255, 196, 40),     -- premium
	vertHaut = c3(140, 230, 50), -- bouton d'action (haut du dégradé)
	vertBas = c3(70, 185, 30),
	vertFonce = c3(32, 96, 20),  -- contour du bouton d'action
	grisBouton = c3(84, 94, 128),
	desactive = c3(72, 78, 98),
	pilule = c3(16, 18, 30),     -- fond des pilules (pièces, palier, statut)
}
S.F = { titre = S.POLICE, gras = S.POLICE, normal = S.POLICE }
S.RAYON = { panneau = 18, petitPanneau = 14, carte = 12, bouton = 12 }
S.TRANSPARENCE_PANNEAU = 0.1

-- (2026-12-21) tailles selon l'écran (téléphone, tablette, PC) + boutons ronds tactiles : communs au lobby et au match
S.Ecran = require(ReplicatedStorage:WaitForChild("EchelleEcran"))
-- (2026-12-23) voile derrière un panneau : S.clicDehors(voile, boite, fermer) ne ferme que si l'appui ET le relâché sont dehors
S.ClicDehors = require(game:GetService("ReplicatedStorage"):WaitForChild("ClicDehors"))
S.clicDehors = S.ClicDehors.brancher

-- écran tactile (téléphone / tablette) : boutons plus gros
function S.tactile()
	local ok, doigt = pcall(function() return UserInputService.PreferredInput.Name == "Touch" end)
	if ok then return doigt end
	return UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
end

-- applique des propriétés une par une (une propriété fausse ne casse pas tout le menu : simple avertissement)
local function appliquer(o, props)
	if type(props) ~= "table" then return o end
	for k, v in pairs(props) do
		local ok, err = pcall(function() o[k] = v end)
		if not ok then warn("[LOBBY] Style : " .. tostring(k) .. " : " .. tostring(err)) end
	end
	return o
end
S.appliquer = appliquer

-- « noir » de la v1 -> encre de la DA
local function encre(couleur)
	if couleur == nil or couleur == NOIR then return S.ENCRE end
	return couleur
end
-- même teinte, beaucoup plus sombre (contour d'un bouton, de son texte)
local function foncer(c, k)
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, math.min(1, s * 1.08), v * (k or 0.38))
end
S.foncer = foncer
local function clarte(c) return 0.299 * c.R + 0.587 * c.G + 0.114 * c.B end

---------------------------------------------------------------------------
-- CONSTRUCTION (v1)
---------------------------------------------------------------------------
function S.cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = S.THEME.carte
	appliquer(f, props)
	f.Parent = parent
	return f
end
function S.texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = S.THEME.texte
	t.Font = S.POLICE
	t.TextSize = 16
	appliquer(t, props)
	t.Parent = parent
	return t
end
function S.bouton(parent, props)
	local b = Instance.new("TextButton")
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.carte2
	b.TextColor3 = S.THEME.texte
	b.Font = S.POLICE
	b.TextSize = 18
	b.AutoButtonColor = true
	appliquer(b, props)
	b.Parent = parent
	return b
end
function S.image(parent, props)
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency = 1
	i.ScaleType = Enum.ScaleType.Fit
	appliquer(i, props)
	i.Parent = parent
	return i
end
function S.arrondi(o, r)
	local c = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r or 8)
	c.Parent = o
	return o
end
-- bordure (Border) ; noir -> encre
function S.contour(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 2
	s.Color = encre(couleur)
	s.Transparency = transparence or 0.15
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
-- contour du TEXTE (un seul par objet : un 2e appel règle le même) ; noir -> encre
function S.contourTexte(o, ep, couleur, transparence)
	local s = o:FindFirstChild("ContourTexte")
	if not (s and s:IsA("UIStroke")) then
		s = Instance.new("UIStroke")
		s.Name = "ContourTexte"
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = o
	end
	s.Thickness = ep or 2
	s.Color = encre(couleur)
	s.Transparency = transparence or 0
	return s
end
function S.marge(o, haut, droite, bas, gauche)
	local p = Instance.new("UIPadding")
	p.PaddingTop = UDim.new(0, haut or 0)
	p.PaddingRight = UDim.new(0, droite or haut or 0)
	p.PaddingBottom = UDim.new(0, bas or haut or 0)
	p.PaddingLeft = UDim.new(0, gauche or droite or haut or 0)
	p.Parent = o
	return p
end
function S.liste(parent, ecart, horizontal, alignement)
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, ecart or 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	if horizontal then l.FillDirection = Enum.FillDirection.Horizontal end
	if alignement then l.HorizontalAlignment = alignement end
	l.Parent = parent
	return l
end
function S.grille(parent, taille, ecart)
	local g = Instance.new("UIGridLayout")
	g.CellSize = taille
	g.CellPadding = ecart or UDim2.fromOffset(10, 10)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = parent
	return g
end
-- zone qui défile (verticale par défaut) ; le contenu se dimensionne tout seul (AutomaticCanvasSize)
function S.defilante(parent, props, horizontal)
	local s = Instance.new("ScrollingFrame")
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ScrollBarThickness = S.tactile() and 3 or 5
	s.ScrollBarImageColor3 = S.THEME.gris
	s.ScrollBarImageTransparency = 0.35
	s.CanvasSize = UDim2.new()
	s.AutomaticCanvasSize = horizontal and Enum.AutomaticSize.X or Enum.AutomaticSize.Y
	s.ScrollingDirection = horizontal and Enum.ScrollingDirection.X or Enum.ScrollingDirection.Y
	s.ElasticBehavior = Enum.ElasticBehavior.WhenScrollable
	appliquer(s, props)
	s.Parent = parent
	return s
end
-- petit grossissement au survol (souris) + enfoncement au clic (souris et doigt) ; un seul par bouton
function S.survol(b, zoom)
	local ech = b:FindFirstChild("Survol")
	if ech and ech:IsA("UIScale") then return ech end
	ech = Instance.new("UIScale")
	ech.Name = "Survol"
	ech.Parent = b
	local ti = TweenInfo.new(0.11, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local tactile = S.tactile()
	local dessus = false
	local function vers(x, duree)
		TweenService:Create(ech, duree and TweenInfo.new(duree) or ti, { Scale = x }):Play()
	end
	b.MouseEnter:Connect(function()
		dessus = true
		if not tactile then vers(zoom or 1.04) end
	end)
	b.MouseLeave:Connect(function()
		dessus = false
		vers(1)
	end)
	if b:IsA("GuiButton") then
		b.MouseButton1Down:Connect(function()
			if b:GetAttribute("Desactive") then return end
			vers(0.94, 0.06)
		end)
		b.MouseButton1Up:Connect(function()
			vers((dessus and not tactile) and (zoom or 1.04) or 1)
		end)
	end
	b.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch then vers(1) end
	end)
	return ech
end
function S.tween(o, duree, props, style, sens)
	local t = TweenService:Create(o, TweenInfo.new(duree, style or Enum.EasingStyle.Quad, sens or Enum.EasingDirection.Out), props)
	t:Play()
	return t
end
S.formater = C.formater

---------------------------------------------------------------------------
-- BOUTONS « 3D » façon Arène : couleur de base en haut, un peu plus sombre en bas, lèvre sombre (l'épaisseur du
-- bouton), contour foncé de la même teinte, texte blanc à contour foncé (texte encre sur un bouton très clair).
-- Changer BackgroundColor3 plus tard (ex. bouton grisé) recalcule contour et texte tout seul.
---------------------------------------------------------------------------
local RELIEF = ColorSequence.new({
	ColorSequenceKeypoint.new(0, BLANC),
	ColorSequenceKeypoint.new(0.5, c3(238, 238, 238)),
	ColorSequenceKeypoint.new(0.86, c3(206, 206, 206)),
	ColorSequenceKeypoint.new(0.875, c3(150, 150, 150)),
	ColorSequenceKeypoint.new(1, c3(138, 138, 138)),
})
local infos3D = setmetatable({}, { __mode = "k" })    -- [bouton] = { bord, trait, autoTexte, autoTrait }
local desactives = setmetatable({}, { __mode = "k" }) -- [bouton] = { couleur, texteCouleur, texte, texteChange }

local function peindre3D(b)
	local i = infos3D[b]
	if not i then return end
	local base = b.BackgroundColor3
	local bord = (base == S.THEME.vertHaut) and S.THEME.vertFonce or foncer(base)
	i.bord.Color = bord
	local texteSombre = clarte(base) > 0.82
	local auto = texteSombre and S.ENCRE or BLANC
	-- la couleur du texte ne suit que si personne ne l'a changée à la main
	if b.TextColor3 == i.autoTexte then b.TextColor3 = auto end
	i.autoTexte = auto
	local trait = texteSombre and S.ENCRE or bord
	if i.trait.Color == i.autoTrait then i.trait.Color = trait end
	i.autoTrait = trait
	i.trait.Transparency = texteSombre and 1 or 0
end

local function bouton3D(parent, texte, couleur, props)
	local b = Instance.new("TextButton")
	b.Name = "Bouton"
	b.BorderSizePixel = 0
	b.AutoButtonColor = false
	b.BackgroundColor3 = couleur or S.THEME.accent
	b.Font = S.POLICE
	b.Text = texte or ""
	b.TextSize = 20
	b.TextColor3 = BLANC
	b.Size = UDim2.fromOffset(200, S.tactile() and 52 or 48)
	local coin = Instance.new("UICorner")
	coin.Name = "Coin"
	coin.CornerRadius = UDim.new(0, S.RAYON.bouton)
	coin.Parent = b
	local relief = Instance.new("UIGradient")
	relief.Name = "Relief"
	relief.Rotation = 90
	relief.Color = RELIEF
	relief.Parent = b
	local bord = Instance.new("UIStroke")
	bord.Name = "Bord"
	bord.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	bord.LineJoinMode = Enum.LineJoinMode.Round
	bord.Thickness = 2
	bord.Parent = b
	local trait = Instance.new("UIStroke")
	trait.Name = "ContourTexte"
	trait.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	trait.LineJoinMode = Enum.LineJoinMode.Round
	trait.Thickness = 2
	trait.Color = S.ENCRE
	trait.Parent = b
	infos3D[b] = { bord = bord, trait = trait, autoTexte = BLANC, autoTrait = S.ENCRE }
	appliquer(b, props)
	trait.Thickness = (b.TextSize >= 20) and 2 or 1.5
	peindre3D(b)
	b:GetPropertyChangedSignal("BackgroundColor3"):Connect(function() peindre3D(b) end)
	S.survol(b, 1.04)
	b.Activated:Connect(function()
		if not b:GetAttribute("Desactive") and not b:GetAttribute("SansSon") then S.son("clic") end
	end)
	b.Parent = parent
	return b
end

-- gros bouton « d'action » de la v1 (même signature) : bouton 3D de la couleur donnée (or par défaut)
function S.boutonAction(parent, texte, couleur, props)
	if couleur == nil then couleur = S.THEME.accent end
	if couleur == S.THEME.vert then couleur = S.THEME.vertHaut end
	return bouton3D(parent, texte, couleur, props)
end
-- props : Size, Position, AnchorPoint, LayoutOrder, TextSize, Visible, ZIndex (et toute autre propriété)
function S.boutonVert(parent, texte, props) return bouton3D(parent, texte, S.THEME.vertHaut, props) end
function S.boutonBleu(parent, texte, props) return bouton3D(parent, texte, S.THEME.bleu, props) end
function S.boutonOr(parent, texte, props) return bouton3D(parent, texte, S.THEME.dore, props) end
function S.boutonGris(parent, texte, props) return bouton3D(parent, texte, S.THEME.grisBouton, props) end
-- bouton rond (croix, « + », flèches) : même bouton 3D, coins entièrement arrondis
function S.boutonRond(parent, texte, couleur, props)
	local b = bouton3D(parent, texte, couleur or S.THEME.grisBouton, props)
	local coin = b:FindFirstChild("Coin")
	if coin then coin.CornerRadius = UDim.new(1, 0) end
	return b
end

-- grise un bouton (oui = true) ou lui rend sa couleur (oui = false) ; texte = nouveau texte (facultatif).
-- Le clic reste reçu par le menu (c'est lui qui décide quoi faire) ; plus de son ni d'enfoncement.
function S.desactiver(b, oui, texte)
	if not b then return end
	local e = desactives[b]
	if oui then
		if not e then
			e = { couleur = b.BackgroundColor3, texteCouleur = b.TextColor3, texte = b.Text, texteChange = false }
			desactives[b] = e
		end
		b:SetAttribute("Desactive", true)
		b.BackgroundColor3 = S.THEME.desactive
		b.TextColor3 = c3(176, 184, 204)
		if texte ~= nil then
			b.Text = texte
			e.texteChange = true
		end
	else
		b:SetAttribute("Desactive", nil)
		if e then
			desactives[b] = nil
			b.BackgroundColor3 = e.couleur
			b.TextColor3 = e.texteCouleur
			if texte == nil and e.texteChange then b.Text = e.texte end
		end
		if texte ~= nil then b.Text = texte end
	end
end
function S.estDesactive(b) return b ~= nil and b:GetAttribute("Desactive") == true end

---------------------------------------------------------------------------
-- TEXTES, PANNEAUX, PILULES, PASTILLES, ONGLETS (v2)
---------------------------------------------------------------------------
-- gros texte blanc à contour (titre d'écran, gros chiffre) ; centré par défaut (TextXAlignment dans props)
function S.titre(parent, texte, props)
	local t = Instance.new("TextLabel")
	t.Name = "Titre"
	t.BackgroundTransparency = 1
	t.Font = S.POLICE
	t.TextColor3 = BLANC
	t.TextSize = 30
	t.Text = texte or ""
	t.Size = UDim2.new(1, 0, 0, 38)
	appliquer(t, props)
	S.contourTexte(t, (t.TextScaled or t.TextSize >= 20) and 2.2 or 1.5, S.ENCRE, 0)
	t.Parent = parent
	return t
end

-- petit panneau sombre arrondi façon Arène (panneau de côté, carte, encadré) : pas de gros cadre, un liseré clair
function S.panneauSombre(parent, props)
	local f = Instance.new("Frame")
	f.Name = "PanneauSombre"
	f.BorderSizePixel = 0
	f.BackgroundColor3 = S.THEME.panneau
	f.BackgroundTransparency = S.TRANSPARENCE_PANNEAU
	f.Size = UDim2.fromOffset(260, 120)
	appliquer(f, props)
	S.arrondi(f, S.RAYON.petitPanneau)
	local l = Instance.new("UIStroke")
	l.Name = "Lisere"
	l.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	l.Color = BLANC
	l.Transparency = 0.9
	l.Thickness = 1.5
	l.Parent = f
	f.Parent = parent
	return f
end

-- pilule : petit cadre très arrondi qui range ses enfants en ligne (icône, nombre, « + »...) et s'élargit tout seul
-- (Size.X = largeur minimale). Mettre LayoutOrder sur les enfants pour l'ordre.
function S.pill(parent, props)
	local f = Instance.new("Frame")
	f.Name = "Pilule"
	f.BorderSizePixel = 0
	f.BackgroundColor3 = S.THEME.pilule
	f.BackgroundTransparency = 0.2
	f.Size = UDim2.fromOffset(0, 38)
	f.AutomaticSize = Enum.AutomaticSize.X
	appliquer(f, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = f
	local l = Instance.new("UIStroke")
	l.Name = "Lisere"
	l.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	l.Color = BLANC
	l.Transparency = 0.88
	l.Thickness = 1.5
	l.Parent = f
	S.marge(f, 0, 12, 0, 12)
	local liste = S.liste(f, 6, true, Enum.HorizontalAlignment.Center)
	liste.VerticalAlignment = Enum.VerticalAlignment.Center
	f.Parent = parent
	return f
end

-- pastille ronde (« ! », « 3 », « NEW ») ; par défaut en haut à droite du parent, rouge
function S.badge(parent, texte, couleur, props)
	local t = Instance.new("TextLabel")
	t.Name = "Badge"
	t.BorderSizePixel = 0
	t.BackgroundColor3 = couleur or S.THEME.rouge
	t.BackgroundTransparency = 0
	t.Font = S.POLICE
	t.TextSize = 14
	t.TextColor3 = BLANC
	t.Text = texte or ""
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.new(1, -6, 0, 6)
	t.Size = UDim2.fromOffset(0, 22)
	t.AutomaticSize = Enum.AutomaticSize.X
	t.ZIndex = 8
	appliquer(t, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = t
	local mini = Instance.new("UISizeConstraint")
	mini.MinSize = Vector2.new(t.Size.Y.Offset > 0 and t.Size.Y.Offset or 22, 0)
	mini.Parent = t
	S.marge(t, 0, 6, 0, 6)
	S.contour(t, 2, S.ENCRE, 0)
	S.contourTexte(t, 1.2, S.ENCRE, 0)
	t.Parent = parent
	return t
end

-- barre d'onglets en pilules. liste = { "SHERIFF", "KNIFE", ... } ; surChoix(i, nom) à chaque choix.
-- Renvoie { cadre = Frame, choisir = function(i), badge = function(i, texte|nil), actif = function() -> i, boutons }.
-- props : propriétés du cadre (Size, Position, AnchorPoint, LayoutOrder, ZIndex...) + centre = true (onglets centrés).
local MARGE_ONGLET = 18
function S.onglets(parent, liste, surChoix, props)
	local tactile = S.tactile()
	local h = tactile and 46 or 40
	local cadre = Instance.new("Frame")
	cadre.Name = "Onglets"
	cadre.BackgroundTransparency = 1
	cadre.Size = UDim2.new(1, 0, 0, h)
	local centre = false
	local p2 = {}
	if type(props) == "table" then
		for k, v in pairs(props) do
			if k == "centre" then centre = v == true else p2[k] = v end
		end
	end
	appliquer(cadre, p2)
	local l = S.liste(cadre, 8, true, centre and Enum.HorizontalAlignment.Center or nil)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local boutons, badges = {}, {}
	local actif = nil
	local enRappel = nil
	local res = { cadre = cadre, boutons = boutons }
	local function peindre()
		for j, b in ipairs(boutons) do
			local on = (j == actif)
			b.BackgroundColor3 = on and S.THEME.bleu or S.THEME.carte
			b.TextColor3 = on and BLANC or S.THEME.gris
		end
	end
	function res.choisir(i)
		if not boutons[i] then return end
		actif = i
		peindre()
		-- surChoix n'est pas rappelé si c'est lui qui demande ce même onglet (pas de boucle)
		if surChoix and enRappel ~= i then
			local avant = enRappel
			enRappel = i
			local ok, err = pcall(surChoix, i, liste[i])
			enRappel = avant
			if not ok then warn("[LOBBY] onglet " .. tostring(liste[i]) .. " : " .. tostring(err)) end
		end
	end
	function res.badge(i, texte)
		local b = boutons[i]
		if not b then return end
		local bd = badges[i]
		if texte == nil then
			if bd then bd.Visible = false end
			return
		end
		if not bd then
			-- le bouton a une marge intérieure : on la compense pour coller la pastille au coin
			bd = S.badge(b, tostring(texte), S.THEME.rouge, { Position = UDim2.new(1, MARGE_ONGLET - 4, 0, 2), Size = UDim2.fromOffset(0, 20), TextSize = 12 })
			badges[i] = bd
		end
		bd.Text = tostring(texte)
		bd.Visible = true
	end
	function res.actif() return actif end
	for i, nom in ipairs(type(liste) == "table" and liste or {}) do
		local b = bouton3D(cadre, nom, S.THEME.carte, { Name = "Onglet_" .. i, LayoutOrder = i, Size = UDim2.fromOffset(0, h - 4),
			AutomaticSize = Enum.AutomaticSize.X, TextSize = tactile and 18 or 17, TextColor3 = S.THEME.gris })
		local coin = b:FindFirstChild("Coin")
		if coin then coin.CornerRadius = UDim.new(1, 0) end
		S.marge(b, 0, MARGE_ONGLET, 0, MARGE_ONGLET)
		b.Activated:Connect(function() res.choisir(i) end)
		boutons[i] = b
	end
	peindre()
	cadre.Parent = parent
	return res
end

-- compte à rebours court : « 9D 14H » (>= 1 jour), « 13H 05M » (>= 1 h), « 04:59 » (< 1 h), « 0:00 »
function S.compteARebours(secondes)
	local t = math.ceil(tonumber(secondes) or 0)
	if t <= 0 then return "0:00" end
	local j = t // 86400
	local h = (t % 86400) // 3600
	local m = (t % 3600) // 60
	local s = t % 60
	if j >= 1 then return string.format("%dD %02dH", j, h) end
	if t >= 3600 then return string.format("%dH %02dM", h, m) end
	return string.format("%02d:%02d", m, s)
end

-- état du joueur (module Etat, frère de Style), chargé à la demande (Style n'en a pas besoin pour se charger)
local etatMod = nil
local function etatJoueur()
	if etatMod == nil then
		local m = script.Parent and script.Parent:FindFirstChild("Etat")
		local ok, r = pcall(function() return m and require(m) end)
		etatMod = (ok and type(r) == "table") and r or false
	end
	return etatMod or nil
end
-- heure unix d'ouverture du classé (Et.global.classeOuverture, sinon le réglage de LobbyCommun) ; nil = inconnue
function S.dateOuvertureClasse()
	local Et = etatJoueur()
	local g = Et and type(Et.global) == "table" and tonumber(Et.global.classeOuverture)
	if g then return g end
	if type(C.classeOuverture) == "function" then
		local ok, d = pcall(C.classeOuverture)
		if ok and tonumber(d) then return tonumber(d) end
	end
	return nil
end
-- le classé est-il ouvert ? (heure du serveur)
function S.classeOuverte()
	local d = S.dateOuvertureClasse()
	return d == nil or workspace:GetServerTimeNow() >= d
end

---------------------------------------------------------------------------
-- RARETÉS (v1)
---------------------------------------------------------------------------
function S.couleurRarete(id)
	local r = C.RARETE[id or ""]
	return r and r.couleur or S.THEME.gris
end
-- dégradé qui défile (LIMITED) ou couleur unie ; renvoie l'UIGradient s'il y en a un
function S.peindreRarete(objet, id, propriete)
	local r = C.RARETE[id or ""]
	propriete = propriete or "BackgroundColor3"
	if r and r.degrade then
		objet[propriete] = BLANC
		local g = Instance.new("UIGradient")
		local n = #r.degrade
		local points = {}
		for i = 0, n do table.insert(points, ColorSequenceKeypoint.new(i / n, r.degrade[(i % n) + 1])) end
		g.Color = ColorSequence.new(points)
		g.Parent = objet
		task.spawn(function()
			while g.Parent do
				g.Offset = Vector2.new(((os.clock() * 0.25) % 2) - 1, 0)
				task.wait(1 / 30)
			end
		end)
		return g
	end
	objet[propriete] = r and r.couleur or S.THEME.gris
	return nil
end
-- pastille « EPIC » (texte de la rareté sur sa couleur)
function S.pastilleRarete(parent, id, props)
	local r = C.RARETE[id or ""] or C.RARETES[1]
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X })
	appliquer(f, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = f
	S.peindreRarete(f, r.id)
	S.marge(f, 0, 10, 0, 10)
	local t = S.texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = r.nom, TextSize = 13, TextColor3 = BLANC })
	S.contourTexte(t, 1.5, foncer(r.couleur, 0.3), 0)
	return f
end

---------------------------------------------------------------------------
-- IMAGES (envoyées sur Roblox par le pilote ; vide = pas encore : dessin de secours)
---------------------------------------------------------------------------
-- icônes du lobby (blender/lobby/icones, envoyées le 2026-12-11) ; caisse_* = icônes des caisses 3D v2
-- (blender/lobby/caisses_v2, envoyées le 2026-12-12)
-- menu_* : icônes de la rangée du HUD (blender/lobby/icones_v2, envoyées le 2026-12-12 ; "" = secours dessiné)
S.IMAGES = {
	piece = "rbxassetid://98898174432560", pieces_1 = "rbxassetid://80051302926316", pieces_2 = "rbxassetid://80441816546409", pieces_3 = "rbxassetid://94572158506145", pieces_4 = "rbxassetid://138655490534230", pieces_5 = "rbxassetid://135627676111691",
	-- (2026-12-12, LOBBY v4) icônes des caisses v4
	caisse_Starter = "rbxassetid://71366666056868", caisse_Outlaw = "rbxassetid://88500615683665",
	caisse_Bounty = "rbxassetid://128559207687674", caisse_Vault = "rbxassetid://86350704317655",
	caisse_Noel = "rbxassetid://87040500288405",
	-- (2026-12-23) la toute première caisse (blender/lobby/premiere_caisse), les amis (blender/lobby/stand_amis)
	caisse_Premiere = "rbxassetid://115441609576711", menu_amis = "rbxassetid://101414017438635",
	amis_pouce = "rbxassetid://119381929808969", amis_etoile = "rbxassetid://70971572561914",
	rang_IRON = "rbxassetid://118732757537544", rang_BRONZE = "rbxassetid://96141139942655", rang_SILVER = "rbxassetid://126136258905002", rang_GOLD = "rbxassetid://75171132172601", rang_PLATINUM = "rbxassetid://118809059487970", rang_DIAMOND = "rbxassetid://90571312914108", rang_SIXSHOOTER = "rbxassetid://132264967055524",
	passe_premium = "rbxassetid://139918989137217", passe_gratuit = "rbxassetid://139719736119500", saut_1 = "rbxassetid://118246844339861", saut_10 = "rbxassetid://122128579433672", starter_pack = "rbxassetid://114679042741693", x2_pieces = "rbxassetid://107489774976773",
	cadeau = "rbxassetid://136457847952410", cadeau_gros = "rbxassetid://79569198554932", mode_normal = "rbxassetid://97300830098782", mode_classe = "rbxassetid://133493233317171",
	menu_inventaire = "rbxassetid://86081016959862", menu_caisses = "rbxassetid://138506160660989",
	menu_connexion = "rbxassetid://125396747996751", menu_passe = "rbxassetid://78761315215422",
	menu_classe = "rbxassetid://119365820677620", menu_boutique = "rbxassetid://122615505532161",
	menu_quetes = "rbxassetid://110742324230202", -- (2026-12-23) blender/lobby/quetes
	menu_classements = "rbxassetid://140216116092776", menu_reglages = "rbxassetid://109730080796096",
}
function S.img(nom)
	local id = S.IMAGES[nom]
	return (id and id ~= "") and id or nil
end
-- pièce du jeu (image, ou rond doré de secours)
function S.icPiece(parent, taille, props)
	local id = S.img("piece")
	local o
	if id then
		o = S.image(parent, { Image = id, Size = UDim2.fromOffset(taille, taille) })
	else
		o = S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundColor3 = S.THEME.piece })
		S.arrondi(o, taille)
		S.contour(o, math.max(1, taille / 10), c3(206, 104, 24), 0)
	end
	appliquer(o, props)
	return o
end

-- petits dessins de secours (cadres seulement, à l'échelle de leur conteneur carré)
local function forme(parent, props, rayon)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	appliquer(f, props)
	if rayon then
		local c = Instance.new("UICorner")
		c.CornerRadius = rayon
		c.Parent = f
	end
	f.Parent = parent
	return f
end
local function trait(o, ep)
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Color = S.ENCRE
	s.Thickness = ep or 2
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = o
	return s
end
-- engrenage (SETTINGS)
local function dessinerEngrenage(f, couleur)
	for k = 0, 3 do
		local dent = forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.94, 0.2),
			Rotation = k * 45, BackgroundColor3 = couleur, ZIndex = 1 }, UDim.new(0.3, 0))
		trait(dent, 2)
	end
	local disque = forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7),
		BackgroundColor3 = couleur, ZIndex = 2 }, UDim.new(1, 0))
	trait(disque, 2)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(BLANC, c3(190, 196, 210))
	g.Parent = disque
	local trou = forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.3, 0.3),
		BackgroundColor3 = S.THEME.panneau, ZIndex = 3 }, UDim.new(1, 0))
	trait(trou, 2)
end
-- podium 1-2-3 (LEADERBOARDS)
local function dessinerPodium(f)
	local marches = {
		{ x = 0.06, h = 0.48, c = c3(205, 214, 232) },
		{ x = 0.36, h = 0.74, c = c3(255, 196, 40) },
		{ x = 0.66, h = 0.36, c = c3(220, 140, 80) },
	}
	for i, m in ipairs(marches) do
		local b = forme(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(m.x, 0.92), Size = UDim2.fromScale(0.28, m.h),
			BackgroundColor3 = m.c, ZIndex = i == 2 and 2 or 1 }, UDim.new(0.18, 0))
		trait(b, 2)
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Color = ColorSequence.new(BLANC, c3(200, 200, 200))
		g.Parent = b
	end
end
-- cadenas (verrouillé)
local function dessinerCadenas(f)
	local anse = forme(f, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.04), Size = UDim2.fromScale(0.56, 0.62),
		BackgroundTransparency = 1, ZIndex = 1 }, UDim.new(1, 0))
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Color = c3(214, 220, 234)
	s.Thickness = 3
	s.Parent = anse
	local corps = forme(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.82, 0.56),
		BackgroundColor3 = c3(255, 196, 40), ZIndex = 2 }, UDim.new(0.22, 0))
	trait(corps, 2)
	forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.72), Size = UDim2.fromScale(0.16, 0.2),
		BackgroundColor3 = S.ENCRE, ZIndex = 3 }, UDim.new(1, 0))
end
-- coche (possédé / réclamé) dans un rond vert
local function dessinerCoche(f)
	local rond = forme(f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = c3(80, 200, 60), ZIndex = 1 }, UDim.new(1, 0))
	trait(rond, 2)
	forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.37, 0.58), Size = UDim2.fromScale(0.3, 0.12),
		Rotation = 45, BackgroundColor3 = BLANC, ZIndex = 2 }, UDim.new(1, 0))
	forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.58, 0.48), Size = UDim2.fromScale(0.5, 0.12),
		Rotation = -50, BackgroundColor3 = BLANC, ZIndex = 2 }, UDim.new(1, 0))
end
-- petite gemme de couleur (secours générique)
local function dessinerGemme(f, couleur)
	local g = forme(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.66, 0.66),
		Rotation = 45, BackgroundColor3 = couleur, ZIndex = 1 }, UDim.new(0.22, 0))
	trait(g, 2.5)
	local d = Instance.new("UIGradient")
	d.Rotation = 45
	d.Color = ColorSequence.new(BLANC, c3(170, 170, 170))
	d.Parent = g
end
-- dessine un symbole dans un cadre transparent carré : "engrenage", "podium", "cadenas", "coche", "gemme"
function S.dessin(parent, nom, props, couleur)
	local f = forme(parent, { Name = "Dessin", BackgroundTransparency = 1, Size = UDim2.fromOffset(40, 40) })
	if nom == "engrenage" then dessinerEngrenage(f, couleur or c3(196, 206, 228))
	elseif nom == "podium" then dessinerPodium(f)
	elseif nom == "cadenas" then dessinerCadenas(f)
	elseif nom == "coche" then dessinerCoche(f)
	else dessinerGemme(f, couleur or S.THEME.accent) end
	appliquer(f, props)
	return f
end

-- icône d'un menu (« inventaire » ou « menu_inventaire », ou tout nom de S.IMAGES) : l'image si elle est envoyée,
-- sinon une icône déjà en ligne qui va bien, sinon un dessin. Renvoie l'objet (ImageLabel ou Frame).
local SECOURS_ICONES = {
	inventaire = "mode_normal", caisses = "caisse_Starter", connexion = "cadeau", passe = "passe_premium",
	classe = "mode_classe", boutique = "pieces_3",
}
local DESSINS_ICONES = { classements = "podium", reglages = "engrenage" }
local COULEURS_MENUS = {
	inventaire = c3(70, 190, 255), caisses = c3(255, 196, 40), connexion = c3(255, 70, 80), passe = c3(150, 90, 255),
	classe = c3(150, 90, 255), boutique = c3(105, 205, 40), classements = c3(255, 196, 40), reglages = c3(196, 206, 228),
}
function S.iconeMenu(parent, nom, props, couleur)
	nom = tostring(nom or "")
	local court = string.match(nom, "^menu_(.+)$") or nom
	local id = S.img(nom) or S.img("menu_" .. court) or (SECOURS_ICONES[court] and S.img(SECOURS_ICONES[court])) or nil
	local o
	if id then
		o = S.image(parent, { Name = "Icone", Image = id, Size = UDim2.fromOffset(48, 48) })
		appliquer(o, props)
	else
		o = S.dessin(parent, DESSINS_ICONES[court] or "gemme", props, couleur or COULEURS_MENUS[court])
		if not (type(props) == "table" and props.Name) then o.Name = "Icone" end
	end
	return o
end

---------------------------------------------------------------------------
-- SONS : faits maison (audio/lobby, envoyés par le pilote) ; vide = petit clic de secours
---------------------------------------------------------------------------
S.SONS = {
	clic = "rbxassetid://9114770858", achat = "rbxassetid://138309872562566",
	-- 26 sons faits maison (audio/lobby_sons.py, envoyés le 2026-12-11). Leur force relative est DANS les fichiers :
	-- tous se jouent au même volume (0,6 x volume des effets). Instants à caler : audio/lobby/SONS.md
	Achat = "rbxassetid://124459017765415", Caisse_Secousse = "rbxassetid://85809407228370",
	Caisse_Ouverture = "rbxassetid://127673792760827", Revele_Standard = "rbxassetid://77658621419797",
	Revele_Uncommon = "rbxassetid://129836422395883", Revele_Rare = "rbxassetid://89331348324647",
	Revele_Epic = "rbxassetid://74564886798744", Revele_Legendary = "rbxassetid://101382256939928",
	Revele_Mythic = "rbxassetid://140084106261968", Revele_Limited = "rbxassetid://84237513404078",
	Doublon = "rbxassetid://97247162088853", Refus = "rbxassetid://103384293678957",
	Reclamer = "rbxassetid://86920374040496", Palier = "rbxassetid://132522902649702",
	Jour = "rbxassetid://117361437078614", Jour10 = "rbxassetid://130414999813729",
	Classe_Trouve = "rbxassetid://128537420605432", Classe_Monte = "rbxassetid://136457768249783",
	Classe_Descend = "rbxassetid://107813572451081", Classe_Victoire = "rbxassetid://118104823324268",
	Classe_Defaite = "rbxassetid://130696286973294", Manche = "rbxassetid://122418215710571",
	Portail = "rbxassetid://98192184202553", Ouvrir = "rbxassetid://114158328105858",
	Fermer = "rbxassetid://79450548307240", Roulette_Tic = "rbxassetid://121126265116304",
	-- (2026-12-12, LOBBY v3) 5 sons maison de l'ouverture v3 (audio/lobby_v3/ouverture_sons.py)
	Caisse_Choc = "rbxassetid://119933386617840", Caisse_Tension = "rbxassetid://121607437688370",
	Fente_Note = "rbxassetid://108811725820040", Caisse_Pop = "rbxassetid://72074344466788",
	Texte_Pop = "rbxassetid://92449861183856",
	-- (2026-12-12, LOBBY v4, agent OUVERTURE) 5 sons maison de l'ouverture v4 (audio/lobby_v4/ouverture/ouverture_v4_sons.py) :
	-- (vide = Ouverture joue un son déjà en ligne à la place : rien ne casse)
	Caisse_Declic = "rbxassetid://94319933817791", Lot_Pieces = "rbxassetid://106451440878731", Lot_XP = "rbxassetid://99248927814989",
	Lot_Caisse = "rbxassetid://129242378947417", Recap_Carte = "rbxassetid://97402250167689",
}
-- volumes à part (les 2 sons de secours) ; les autres : 0,6
local VOLUMES = { clic = 0.2, achat = 0.34 }
local modeles = {}
local function volumeEffets()
	local ok, reg = pcall(function()
		return game:GetService("HttpService"):JSONDecode(joueur:GetAttribute("ReglagesActifs") or "{}")
	end)
	return (ok and type(reg) == "table" and tonumber(reg.volEffets)) or 0.8
end
S.volumeEffets = volumeEffets
-- joue un son du lobby ; renvoie le Sound (ou nil)
function S.son(nom, vitesse, volume)
	-- (2026-12-12, LOBBY v3) au lobby, le clic des boutons est joué par SonsBoutons (sinon on entendrait deux clics)
	if nom == "clic" and joueur:GetAttribute("SonsBoutonsLobby") == true and not joueur:GetAttribute("EnArene") then return nil end
	local id = S.SONS[nom]
	if not id or id == "" then
		if nom == "clic" or nom == "achat" then return nil end
		-- secours : un clic ou le son d'achat
		id = (nom == "Achat" or nom == "Reclamer" or string.sub(nom, 1, 6) == "Revele") and S.SONS.achat or S.SONS.clic
	end
	local vol = volumeEffets() * (volume or VOLUMES[nom] or 0.6)
	if vol <= 0.005 then return nil end
	local m = modeles[id]
	if not m then
		m = Instance.new("Sound")
		m.SoundId = id
		modeles[id] = m
	end
	local s = m:Clone()
	s.Volume = vol
	s.PlaybackSpeed = vitesse or 1
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 8)
	return s
end
function S.precharger()
	local liste = {}
	for _, id in pairs(S.SONS) do
		if id ~= "" then
			local s = Instance.new("Sound")
			s.SoundId = id
			modeles[id] = s
			table.insert(liste, s)
		end
	end
	for _, id in pairs(S.IMAGES) do
		if id ~= "" then
			local i = Instance.new("ImageLabel")
			i.Image = id
			table.insert(liste, i)
		end
	end
	task.spawn(function() pcall(function() ContentProvider:PreloadAsync(liste) end) end)
end

---------------------------------------------------------------------------
-- APERÇU 3D d'une arme dans un ViewportFrame (le même modèle que dans la main : ArenaModeles)
-- genre = "Sheriff" ou "Knife" ; id = id du skin (couteau : id de skin de Sheriff, ex. le Classic = C.COUTEAU_CLASSIC)
-- angle = rotation en degrés autour de l'axe vertical (pour faire tourner : rappeler etat.placer(angle))
---------------------------------------------------------------------------
local dossierModeles = ReplicatedStorage:WaitForChild("ArenaModeles")
local METALLIQUES = { [Enum.Material.Metal] = true, [Enum.Material.Foil] = true, [Enum.Material.DiamondPlate] = true, [Enum.Material.CorrodedMetal] = true }
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
function S.modeleArme(genre, id)
	return Couleurs.modele(genre, tostring(id)) -- (2026-12-23) une couleur à 10 Robux est montée à la demande
end
function S.apercuArme(vp, genre, id, opts)
	opts = opts or {}
	vp:ClearAllChildren()
	vp.BackgroundTransparency = opts.fond and 0 or 1
	vp.Ambient = c3(170, 170, 180)
	vp.LightColor = c3(255, 255, 255)
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local source = S.modeleArme(genre, id)
	if not source then return nil end
	local m = Instance.new("Model")
	local plusGrande, volMax = nil, 0
	for _, p in ipairs(source:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal")) then ch:Destroy() end
			end
			-- une ViewportFrame n'a pas de reflets : la texture MÉTALLIQUE du RGX y sort presque noire (les couleurs du RGX
			-- se ressemblaient toutes). Pour le Sheriff, on montre alors la couleur de la pièce (celle du camo).
			local sa = genre == "Sheriff" and METALLIQUES[c.Material] and c:FindFirstChildOfClass("SurfaceAppearance")
			if sa then
				local ok, carte = pcall(function() return sa.MetalnessMap end)
				if not ok or carte ~= "" then
					sa:Destroy()
					c.Material = Enum.Material.SmoothPlastic
				end
			end
			c.Anchored = true
			c.Parent = m
			local vol = c.Size.X * c.Size.Y * c.Size.Z
			if vol > volMax then plusGrande, volMax = c, vol end
		end
	end
	if not plusGrande then return nil end
	local poignee = source:FindFirstChild("Handle")
	m.WorldPivot = (poignee and poignee:IsA("BasePart")) and poignee.CFrame or plusGrande.CFrame
	-- repère : canon / lame à DROITE, dessus en HAUT, vu de profil
	local cf, taille = m:GetBoundingBox()
	local droite, haut = cf.LookVector, cf.UpVector
	local regard = haut:Cross(droite)
	m.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 26
	cam.Parent = vp
	vp.CurrentCamera = cam
	local inc = math.rad(genre == "Knife" and 20 or 8)
	local rayon = math.max(taille.X, taille.Y, taille.Z) * 0.5
	local d = rayon / math.tan(math.rad(cam.FieldOfView / 2)) * (opts.recul or 1.12)
	local centre = cf.Position
	local base = CFrame.fromMatrix(centre, droite, haut) * CFrame.Angles(0, 0, -inc)
	local etat = { modele = m, cam = cam, centre = centre, base = base, regard = regard, d = d, haut = haut, taille = taille }
	function etat.placer(angleDeg)
		local d = etat.d -- (l'inventaire du téléphone rapproche l'arme dans sa vue basse et large)
		local rot = CFrame.fromAxisAngle(haut, math.rad(angleDeg or 0))
		local dir = rot:VectorToWorldSpace(-regard)
		cam.CFrame = CFrame.lookAt(centre + dir * d, centre, haut)
	end
	etat.placer(opts.angle or 0)
	return etat
end

---------------------------------------------------------------------------
-- CARTE D'OBJET standard (inventaire, passe, caisses, ouverture...)
-- id : id d'objet de C.OBJETS (« Gaia », « RGX_Gold »...), id de LOT de caisse (« L_COINS_100 », LOBBY v4),
--      ou { t = "caisse", id = "Starter", n = 2 },
--      { t = "pieces", n = 250 }, { t = "xp", n = 300 }, { t = "objet", id = ... }, { t = "couteau", id = ... },
--      { t = "lot", liste = {...} }, { t = "premium" }, { t = "paliers", n = 10 }.
-- props : Size, Position, AnchorPoint, LayoutOrder, ZIndex, Visible ; petit = true (sans nom) ;
--         etat = "verrouille" | "avenir" (2026-12-23, passe : pas encore gagné, mais montré en pleine lumière ; petit cadenas
--         sur les armes) | "possede" | "reclame" | "areclamer" | nil ; surClic = function() ;
--         genre = "Knife" (le COUTEAU d'un skin de Sheriff, même id) ; selection = true (contour blanc).
-- Renvoie { cadre = TextButton, maj = function(props) } (maj accepte les mêmes clés, et id pour changer d'objet).
---------------------------------------------------------------------------
-- (2026-12-19, échanges) quantite = nombre d'exemplaires (« x2 » en bas à droite) ; marque = texte d'exemplaire imposé
-- (profil / échange d'un AUTRE joueur : son numéro, pas le mien), false = aucune marque ; bundle = false : pas de
-- pastille BUNDLE (le Sheriff seul d'un bundle, dans un échange)
local CLES_CARTE = { petit = true, etat = true, surClic = true, genre = true, couteau = true, selection = true, id = true, quantite = true, marque = true,
	bundle = true }

local function imagePieces(n)
	n = tonumber(n) or 0
	if n < 200 then return "pieces_1" elseif n < 500 then return "pieces_2" elseif n < 1500 then return "pieces_3"
	elseif n < 5000 then return "pieces_4" end
	return "pieces_5"
end

-- ce que montre la carte : { genre, id, objet, nom, rarete, couleur, image, x2, quantite, marque, bundle, xp, pieces }
local function decrireCarte(id, opts)
	local d = {}
	local cible = id
	local couteau = opts.genre == "Knife" or opts.genre == "knife" or opts.genre == "couteau" or opts.couteau == true
	if type(cible) == "table" and (cible.t == "objet" or cible.t == "couteau") then
		if cible.t == "couteau" or cible.genre == "Knife" or cible.genre == "couteau" then couteau = true end
		cible = cible.id
	end
	-- (2026-12-12, LOBBY v4) un LOT de caisse (« L_COINS_100 » : pièces / XP / caisse, docs/lobby_v4/menage/FORMAT_LOTS.md
	-- §5) : dessiné comme sa récompense, mais au nom et à la couleur de SA rareté (contour, teinte, barre)
	if type(cible) == "string" and type(C.LOT) == "table" and C.LOT[cible] then
		local lot = C.LOT[cible]
		local d1 = (type(lot.r) == "table" and lot.r.t ~= "lot") and decrireCarte(lot.r, opts) or { nom = "" }
		d1.lot = cible
		local ok, n = false, nil
		if type(C.nomEntree) == "function" then ok, n = pcall(C.nomEntree, cible) end
		d1.nom = (ok and type(n) == "string" and n ~= "") and string.upper(n) or (lot.nom and string.upper(lot.nom)) or d1.nom
		if lot.rarete and C.RARETE[lot.rarete] then
			d1.rarete = lot.rarete
			d1.couleur = S.couleurRarete(lot.rarete)
		end
		return d1
	end
	if type(cible) == "string" then
		local o = C.OBJET[cible]
		couteau = couteau or (o ~= nil and o.type == "couteau")
		d.objet = o
		d.id = cible
		d.genre = couteau and "Knife" or "Sheriff"
		if couteau then
			d.nom = string.upper(C.nomCouteau(cible))
		else
			d.nom = o and string.upper(o.nom) or string.upper(tostring(cible))
		end
		d.rarete = o and o.rarete or "COMMON"
		d.couleur = S.couleurRarete(d.rarete)
		-- (2027-01-01, mission BUNDLES) et sur les deux moitiés d'un bundle en deux objets (Sheriff et couteau assortis)
		local autre = o and C.paireDe(cible)
		local EtB = autre and etatJoueur()
		if EtB and EtB.installe and not EtB.installe(autre) then autre = nil end -- (l'autre moitié n'est pas là : pas un bundle)
		d.bundle = o ~= nil and ((o.bundle == true and not couteau) or autre ~= nil)
		-- HOLLYQUILL possédé : toujours avec sa marque d'exemplaire
		if opts.marque ~= nil then
			d.marque = opts.marque or nil -- (2026-12-19) imposée (carte d'un autre joueur) ; false = aucune
		elseif o and o.limite then
			local Et = etatJoueur()
			local n = Et and Et.exemplaire and Et.exemplaire(o.id)
			if n and Et.possede and Et.possede(o.id) then d.marque = C.texteNumero(n) end -- (2026-12-22) juste « #37 »
		end
		local q = tonumber(opts.quantite)
		if q and q > 1 then d.quantite = q end
		if opts.bundle == false then d.bundle = false end
		return d
	end
	if type(cible) ~= "table" then
		d.nom = ""
		d.couleur = S.THEME.gris
		return d
	end
	if cible.t == "caisse" then
		local c = C.CAISSE[cible.id]
		d.caisse = c
		d.nom = c and c.nom or tostring(cible.id)
		d.couleur = c and c.couleur or S.THEME.accent
		d.image = S.img("caisse_" .. tostring(c and c.base or cible.id))
		d.x2 = c ~= nil and c.x2 == true
		local n = tonumber(cible.n) or 1
		if n > 1 then d.quantite = n end
	elseif cible.t == "pieces" then
		d.nom = C.texteRecompense(cible)
		d.couleur = S.THEME.piece
		d.image = S.img(imagePieces(cible.n))
		d.pieces = true
	elseif cible.t == "xp" then
		d.nom = C.texteRecompense(cible)
		d.couleur = S.THEME.cyan
		d.xp = true
	elseif cible.t == "lot" and type(cible.liste) == "table" and cible.liste[1] then
		local d1 = decrireCarte(cible.liste[1], opts)
		d1.nom = C.texteRecompense(cible)
		return d1
	elseif cible.t == "premium" then
		d.nom = ""
		d.couleur = S.THEME.dore
		d.image = S.img("passe_premium")
	elseif cible.t == "paliers" then
		d.nom = ""
		d.couleur = S.THEME.violet
		d.image = S.img((tonumber(cible.n) or 1) >= 10 and "saut_10" or "saut_1")
		local n = tonumber(cible.n) or 1
		if n > 1 then d.quantite = n end
	else
		d.nom = C.texteRecompense(cible)
		d.couleur = S.THEME.gris
	end
	return d
end

function S.carteObjet(parent, id, props)
	props = type(props) == "table" and props or {}
	local opts = {}         -- options de la carte (clés de CLES_CARTE)
	local idCourant = id
	local carte = Instance.new("TextButton")
	carte.Name = "CarteObjet"
	carte.Text = ""
	carte.AutoButtonColor = false
	carte.BorderSizePixel = 0
	carte.BackgroundColor3 = S.THEME.carte
	carte.Size = props.petit and UDim2.fromOffset(110, 110) or UDim2.fromOffset(150, 190)
	S.arrondi(carte, S.RAYON.carte)
	local bord = Instance.new("UIStroke")
	bord.Name = "Bord"
	bord.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	bord.LineJoinMode = Enum.LineJoinMode.Round
	bord.Thickness = 1.5
	bord.Parent = carte
	S.survol(carte, 1.03)

	-- couches (ZIndex entre frères) : teinte 1, visuel 2, textes 3, voile 5, marques 6
	local teinte, visuel, nom, marque, fondBarre, voile, marques
	local tweenBrille = nil
	local d = nil

	local function viderEnfants()
		for _, ch in ipairs(carte:GetChildren()) do
			if ch:IsA("GuiObject") then ch:Destroy() end
		end
	end

	local function construireVisuel()
		local zone = visuel
		if d.genre then
			local vp = Instance.new("ViewportFrame")
			vp.Name = "Apercu"
			vp.BackgroundTransparency = 1
			vp.Size = UDim2.fromScale(1, 1)
			vp.ZIndex = 2
			-- (2026-12-23) carrée : dans une carte étroite (passe), l'arme était coupée à droite et à gauche (le champ de la caméra se
			-- règle sur la hauteur) ; dans une carte large, rien ne change
			vp.AnchorPoint, vp.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
			Instance.new("UIAspectRatioConstraint").Parent = vp
			vp.Parent = zone
			if not S.apercuArme(vp, d.genre, d.id, { angle = d.genre == "Knife" and 12 or 18 }) then
				vp:Destroy()
				S.texte(zone, { Size = UDim2.fromScale(1, 1), Text = d.genre == "Knife" and "KNIFE" or "SHERIFF", TextSize = 16,
					TextColor3 = S.THEME.gris, ZIndex = 2 })
			end
		elseif d.image then
			S.image(zone, { Name = "Apercu", Image = d.image, Size = UDim2.fromScale(1, 1), ZIndex = 2 })
		elseif d.pieces then
			local p = S.icPiece(zone, 48, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 2 })
			p.Name = "Apercu"
		elseif d.xp then
			local rond = forme(zone, { Name = "Apercu", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
				Size = UDim2.fromScale(0.62, 0.62), BackgroundColor3 = S.THEME.cyan, ZIndex = 2 }, UDim.new(1, 0))
			local ar = Instance.new("UIAspectRatioConstraint")
			ar.Parent = rond
			trait(rond, 2.5)
			local t = S.texte(rond, { Size = UDim2.fromScale(1, 1), Text = "XP", TextScaled = true, ZIndex = 3 })
			S.contourTexte(t, 2, S.ENCRE, 0)
			S.marge(t, 6, 6, 6, 6)
		elseif d.caisse then
			-- caisse sans image : un bloc de sa couleur avec un couvercle
			local bloc = forme(zone, { Name = "Apercu", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55),
				Size = UDim2.fromScale(0.7, 0.55), BackgroundColor3 = d.couleur, ZIndex = 2 }, UDim.new(0, 8))
			trait(bloc, 2.5)
			forme(bloc, { Size = UDim2.new(1, 0, 0.3, 0), BackgroundColor3 = foncer(d.couleur, 0.7), ZIndex = 3 }, UDim.new(0, 8))
		end
		if d.x2 then
			local x2 = S.badge(zone, "X2", S.THEME.dore, { Position = UDim2.new(1, -16, 0, 14), TextSize = 16, Size = UDim2.fromOffset(0, 26),
				TextColor3 = S.ENCRE, ZIndex = 6 })
			local tr = x2:FindFirstChild("ContourTexte")
			if tr then tr.Transparency = 1 end
		end
		if d.quantite then
			local q = S.texte(zone, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -2, 1, -2), Size = UDim2.fromOffset(60, 22),
				Text = "x" .. tostring(d.quantite), TextSize = 20, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 6 })
			S.contourTexte(q, 2, S.ENCRE, 0)
		end
		if d.bundle and not opts.petit then
			S.badge(zone, "BUNDLE", S.couleurRarete(d.rarete), { AnchorPoint = Vector2.new(0, 0), Position = UDim2.fromOffset(0, 0),
				TextSize = 11, Size = UDim2.fromOffset(0, 18), ZIndex = 6 })
		end
	end

	local function construire()
		viderEnfants()
		if tweenBrille then tweenBrille:Cancel() tweenBrille = nil end
		d = decrireCarte(idCourant, opts)
		local petit = opts.petit == true
		-- teinte de rareté qui monte du bas
		teinte = forme(carte, { Name = "Teinte", Size = UDim2.fromScale(1, 1), ZIndex = 1 }, UDim.new(0, S.RAYON.carte))
		if d.rarete and C.RARETE[d.rarete] and C.RARETE[d.rarete].degrade then
			teinte.BackgroundTransparency = 0.78
			S.peindreRarete(teinte, d.rarete)
		else
			teinte.BackgroundColor3 = d.couleur
			local g = Instance.new("UIGradient")
			g.Rotation = 90
			g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.45, 0.9), NumberSequenceKeypoint.new(1, 0.55) })
			g.Parent = teinte
		end
		-- visuel
		local bas = petit and 16 or (d.marque and 62 or 48)
		visuel = forme(carte, { Name = "Visuel", BackgroundTransparency = 1, Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 1, -(8 + bas)), ZIndex = 2 })
		construireVisuel()
		-- nom (+ marque d'exemplaire)
		nom, marque = nil, nil
		if not petit then
			-- (2026-12-23) nom long en plusieurs mots (« CURSED TREASURE ») : deux lignes, sur une seule il était minuscule
			local long = #(d.nom or "") > 11 and string.find(d.nom, " ", 1, true) ~= nil
			nom = S.texte(carte, { Name = "Nom", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, d.marque and -30 or -16),
				Size = UDim2.new(1, -16, 0, long and 32 or 22), Text = d.nom or "", TextScaled = true, ZIndex = 3,
				TextYAlignment = long and Enum.TextYAlignment.Bottom or Enum.TextYAlignment.Center })
			local lim = Instance.new("UITextSizeConstraint")
			lim.MaxTextSize = 17
			lim.Parent = nom
			S.contourTexte(nom, 1.5, S.ENCRE, 0)
			if d.marque then
				marque = S.texte(carte, { Name = "Marque", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -15),
					Size = UDim2.new(1, -16, 0, 14), Text = d.marque, TextScaled = true, TextColor3 = S.THEME.dore, ZIndex = 3 })
				local lim2 = Instance.new("UITextSizeConstraint")
				lim2.MaxTextSize = 12
				lim2.Parent = marque
				S.contourTexte(marque, 1.2, S.ENCRE, 0)
			end
		end
		-- barre de rareté (en retrait des coins arrondis)
		fondBarre = forme(carte, { Name = "Barre", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -6), Size = UDim2.new(1, -20, 0, 5),
			BackgroundColor3 = d.couleur, ZIndex = 3 }, UDim.new(1, 0))
		if d.rarete and C.RARETE[d.rarete] and C.RARETE[d.rarete].degrade then S.peindreRarete(fondBarre, d.rarete) end
		-- voile (verrouillé / réclamé) et marques
		voile = forme(carte, { Name = "Voile", Size = UDim2.fromScale(1, 1), BackgroundColor3 = c3(8, 10, 18), BackgroundTransparency = 1,
			Visible = false, ZIndex = 5 }, UDim.new(0, S.RAYON.carte))
		marques = forme(carte, { Name = "Marques", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 6 })
	end

	local function appliquerEtat()
		local etat = opts.etat
		for _, ch in ipairs(marques:GetChildren()) do ch:Destroy() end
		if tweenBrille then tweenBrille:Cancel() tweenBrille = nil end
		local petit = opts.petit == true
		local tm = petit and 22 or 28
		-- couleur de l'aperçu (grisé si verrouillé)
		local gris = etat == "verrouille"
		for _, o in ipairs(visuel:GetDescendants()) do
			if o:IsA("ViewportFrame") or o:IsA("ImageLabel") then
				o.ImageColor3 = gris and c3(96, 100, 116) or BLANC
			end
		end
		if nom then nom.TextColor3 = gris and S.THEME.gris or BLANC end
		voile.Visible = etat == "reclame" or etat == "verrouille"
		voile.BackgroundTransparency = (etat == "reclame") and 0.4 or 0.55
		-- contour : sélection > à réclamer > rareté
		bord.Color = d.couleur
		bord.Thickness = 1.5
		bord.Transparency = 0.45
		if etat == "verrouille" then
			S.dessin(marques, "cadenas", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 6), Size = UDim2.fromOffset(tm, tm), ZIndex = 6 })
		elseif etat == "avenir" then
			if d.genre then
				S.dessin(marques, "cadenas", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 6), Size = UDim2.fromOffset(tm - 6, tm - 6), ZIndex = 6 })
			end
		elseif etat == "possede" then
			S.dessin(marques, "coche", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 6), Size = UDim2.fromOffset(tm - 4, tm - 4), ZIndex = 6 })
		elseif etat == "reclame" then
			local t = petit and 34 or 46
			S.dessin(marques, "coche", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromOffset(t, t), ZIndex = 6 })
		elseif etat == "areclamer" then
			bord.Color = S.THEME.dore
			bord.Thickness = 3
			bord.Transparency = 0
			tweenBrille = TweenService:Create(bord, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Transparency = 0.55 })
			tweenBrille:Play()
		end
		if opts.selection then
			if tweenBrille then tweenBrille:Cancel() tweenBrille = nil end
			bord.Color = BLANC
			bord.Thickness = 3
			bord.Transparency = 0
		end
	end

	local connClic = nil
	local function majClic()
		if connClic then connClic:Disconnect() connClic = nil end
		if type(opts.surClic) == "function" then
			local f = opts.surClic
			connClic = carte.Activated:Connect(function()
				S.son("clic")
				f()
			end)
		end
	end

	local function lire(p)
		local reconstruire = false
		local props2 = {}
		for k, v in pairs(p) do
			if CLES_CARTE[k] then
				if k == "id" then
					idCourant = v
					reconstruire = true
				else
					if (k == "petit" or k == "genre" or k == "couteau" or k == "quantite" or k == "marque") and opts[k] ~= v then reconstruire = true end
					opts[k] = v
				end
			else
				props2[k] = v
			end
		end
		-- « etat = nil » se passe en n'écrivant pas la clé : maj({ etat = false }) l'efface aussi
		if p.etat == false then opts.etat = nil end
		if p.selection == false then opts.selection = nil end
		appliquer(carte, props2)
		return reconstruire
	end

	lire(props)
	construire()
	appliquerEtat()
	majClic()
	carte.Destroying:Connect(function()
		if tweenBrille then tweenBrille:Cancel() tweenBrille = nil end
	end)
	carte.Parent = parent

	local res = { cadre = carte }
	-- maj(props) : etat et selection prennent la valeur donnée (clé absente = aucun état) ; le reste est gardé
	function res.maj(p)
		if type(p) ~= "table" then return end
		local avantClic = opts.surClic
		opts.etat, opts.selection = nil, nil
		if lire(p) then construire() end
		appliquerEtat()
		if opts.surClic ~= avantClic then majClic() end
	end
	return res
end

---------------------------------------------------------------------------
-- GRAMMAIRE COMMUNE DES MENUS (2026-12-12, LOBBY v4, agent MENUS ; docs/lobby_v4/menus/COMPTE_RENDU.md)
-- Un seul rythme d'espacements, une taille de texte par rôle, des briques prêtes (titre de section, petit texte gris,
-- étiquette, encart, bouton sur UNE ligne), une entrée / sortie douce et vive, la vitrine. Pour TOUS les menus du
-- lobby (Inventaire, Caisses, Ouverture, Vitrine compris). Rien d'ancien n'a changé de nom ni de signature.
---------------------------------------------------------------------------
-- espacements (unités du lobby, avant l'UIScale) : xs entre une icône et son texte, s entre petits éléments, m entre
-- cartes, l entre blocs, xl autour des gros blocs
S.ESPACE = { xs = 4, s = 8, m = 12, l = 16, xl = 24 }
S.MARGE_PANNEAU = 20 -- marge intérieure du contenu d'un panneau (Panneaux.lua)
-- tailles de texte par rôle (le même rôle a la même taille dans tous les menus)
S.TEXTE = { titrePanneau = 32, grosTitre = 28, section = 20, normal = 17, petit = 14, mini = 12 }
-- durées (s) : apparition d'un panneau / d'une fenêtre, disparition, voile
S.DUREE = { ouverture = 0.2, fermeture = 0.12, voile = 0.16 }
-- cible minimale au doigt (px)
S.TAILLE_DOIGT = 44

-- hauteur standard d'un bouton : normal (dans une carte, une liste) ou gros = true (l'action principale d'un écran)
function S.hauteurBouton(gros)
	if S.tactile() then return gros and 56 or 48 end
	return gros and 52 or 44
end

-- texte (bouton ou label) qui reste sur UNE ligne : il rétrécit s'il est trop long (prix, traductions) et ne dépasse
-- jamais tailleMax. TextScaled seul coupe un texte long en deux lignes dans un bouton haut (« TOUT RÉCUPÉRER / (2) ») :
-- la zone du texte est ramenée à ~1,5 x tailleMax de haut (centrée), où deux lignes ne tiendraient qu'en tout petit.
-- Garde la marge gauche / droite déjà posée (UIPadding : celle d'un bouton), sinon aucune (un label reste aligné).
function S.uneLigne(o, tailleMax, tailleMin)
	if not o then return o end
	tailleMax = math.max(1, math.floor(tonumber(tailleMax) or o.TextSize))
	o.TextScaled = true
	local c = o:FindFirstChildOfClass("UITextSizeConstraint") or Instance.new("UITextSizeConstraint")
	c.MaxTextSize = tailleMax
	c.MinTextSize = math.min(tailleMax, tailleMin or 9)
	c.Parent = o
	local p = o:FindFirstChildOfClass("UIPadding") or S.marge(o, 0, 0, 0, 0)
	local demi = math.floor(tailleMax * 0.78 + 0.5)
	p.PaddingTop = UDim.new(0.5, -demi)
	p.PaddingBottom = UDim.new(0.5, -demi)
	return o
end

-- titre de section dans un panneau (« YOU GET », « RANKS », « HOW IT WORKS ») : doré, à gauche
function S.titreSection(parent, texte, props)
	local t = S.texte(parent, { Name = "TitreSection", Size = UDim2.new(1, 0, 0, 26), Text = texte or "", TextSize = S.TEXTE.section,
		TextColor3 = S.THEME.dore, TextXAlignment = Enum.TextXAlignment.Left })
	appliquer(t, props)
	S.contourTexte(t, 1.6, S.ENCRE, 0)
	return t
end

-- petit texte gris d'explication (une ligne sous un titre, une note en bas d'un écran)
function S.sousTexte(parent, texte, props)
	local t = S.texte(parent, { Name = "SousTexte", Size = UDim2.new(1, 0, 0, 20), Text = texte or "", TextSize = 15,
		TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	appliquer(t, props)
	S.contourTexte(t, 1.2, S.ENCRE, 0)
	return t
end

-- étiquette : pilule de couleur avec un texte court (« PREMIUM », « TODAY », « BEST VALUE ») ; elle s'élargit avec son
-- texte (jamais coupé en deux : le traducteur laisse grandir les textes AutomaticSize). Renvoie le cadre et le texte.
function S.etiquette(parent, texte, couleur, props)
	local f = Instance.new("Frame")
	f.Name = "Etiquette"
	f.BorderSizePixel = 0
	f.BackgroundColor3 = couleur or S.THEME.dore
	f.Size = UDim2.fromOffset(0, 24)
	f.AutomaticSize = Enum.AutomaticSize.X
	f.ZIndex = 20
	appliquer(f, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = f
	S.contour(f, 1.5, S.ENCRE, 0)
	S.marge(f, 0, 10, 0, 10)
	local h = f.Size.Y.Offset > 0 and f.Size.Y.Offset or 24
	local t = S.texte(f, { Name = "Texte", Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = texte or "",
		TextSize = math.clamp(h - 10, 11, 16), ZIndex = f.ZIndex + 1 })
	S.contourTexte(t, 1.2, S.ENCRE, 0)
	f.Parent = parent
	return f, t
end

-- encart : carte sombre arrondie posée dans un panneau (bloc d'infos, ligne de liste), liseré clair discret
function S.encart(parent, props)
	local f = Instance.new("Frame")
	f.Name = "Encart"
	f.BorderSizePixel = 0
	f.BackgroundColor3 = S.THEME.carte
	f.BackgroundTransparency = 0.15
	f.Size = UDim2.fromOffset(200, 80)
	appliquer(f, props)
	S.arrondi(f, S.RAYON.carte)
	local l = Instance.new("UIStroke")
	l.Name = "Lisere"
	l.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	l.Color = BLANC
	l.Transparency = 0.9
	l.Thickness = 1.5
	l.Parent = f
	f.Parent = parent
	return f
end

-- l'UIScale qui sert aux entrées / sorties (celui déjà posé sur l'objet s'il y en a un : un seul compte)
local function echelleDe(o)
	local e = o:FindFirstChildOfClass("UIScale")
	if not e then
		e = Instance.new("UIScale")
		e.Name = "Entree"
		e.Parent = o
	end
	return e
end
-- apparition d'une fenêtre (fiche, écran de gains, confirmation) : petit grossissement avec rebond ; renvoie l'UIScale
function S.animerEntree(o, depart)
	if not o then return nil end
	local e = echelleDe(o)
	e.Scale = depart or 0.92
	S.tween(e, S.DUREE.ouverture, { Scale = 1 }, Enum.EasingStyle.Back)
	return e
end
-- disparition rapide (rétrécit un peu) puis fin() une seule fois (ex. détruire la fenêtre)
function S.animerSortie(o, fin)
	local fait = false
	local function finir()
		if fait then return end
		fait = true
		if fin then fin() end
	end
	if not (o and o.Parent) then
		finir()
		return nil
	end
	local t = S.tween(echelleDe(o), S.DUREE.fermeture, { Scale = 0.94 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	t.Completed:Connect(finir)
	task.delay(S.DUREE.fermeture + 0.1, finir) -- si le tween est remplacé par un autre
	return t
end

-- nom affiché d'une entrée (skin, couteau, lot de caisse), en MAJUSCULES ; genre = "Knife" pour le couteau d'un skin
function S.nomObjet(id, genre)
	if type(id) ~= "string" then return "" end
	if genre == "Knife" or genre == "knife" or genre == "couteau" then return string.upper(C.nomCouteau(id)) end
	if type(C.nomEntree) == "function" then
		local ok, n = pcall(C.nomEntree, id)
		if ok and type(n) == "string" and n ~= "" then return string.upper(n) end
	end
	local e = C.OBJET[id] or (type(C.LOT) == "table" and C.LOT[id]) or nil
	return string.upper(tostring(e and e.nom or id))
end

-- ouvre la VITRINE d'un skin (agent VITRINE : ctx.modules.Vitrine.ouvrir(id, { arme, retour })) ; rien si le module
-- manque ou si ce n'est pas un skin (lot, caisse...). retour = menu à rouvrir en fermant la vitrine ("passe"...) ;
-- genre = "Knife" pour un couteau. Renvoie true si la vitrine s'est ouverte.
function S.vitrine(ctx, id, retour, genre)
	local V = type(ctx) == "table" and type(ctx.modules) == "table" and ctx.modules.Vitrine or nil
	if not (type(V) == "table" and type(V.ouvrir) == "function") or type(id) ~= "string" then return false end
	if type(C.estLot) == "function" and C.estLot(id) then return false end
	local o = C.OBJET[id]
	if not o then return false end
	local couteau = genre == "Knife" or genre == "knife" or genre == "couteau" or o.type == "couteau"
	local ok, err = pcall(V.ouvrir, id, { arme = couteau and "couteau" or "sheriff", retour = retour })
	if not ok then warn("[LOBBY] vitrine " .. tostring(id) .. " : " .. tostring(err)) end
	return ok
end

return S
