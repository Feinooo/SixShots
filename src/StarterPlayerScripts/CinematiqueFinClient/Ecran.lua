--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : L'INTERFACE (ModuleScript « Ecran », enfant du LocalScript
	StarterPlayerScripts.CinematiqueFinClient). 2026-12-18, mission FIN DE PARTIE (docs/fin_de_partie/cinematique/).

	ScreenGui « CinematiqueFin » (DisplayOrder 40, ResetOnSpawn = false) :
	  - noir (fondus d'entrée / sortie), flash blanc du check, bandes noires haut / bas (format cinéma) ;
	  - bande du haut : « MATCH OVER », nom de la map, et (égalité en tête) comment elle a été tranchée ;
	  - au-dessus de la tête de chacun des deux premiers : petite étiquette (place + pseudo) pendant l'approche, puis
	    CARTE de stats (KILLS, DEATHS, BEST STREAK, chiffres qui défilent) quand la caméra recule ;
	  - à droite : « LEADERBOARD », le classement des autres (place, pseudo, kills, morts ; ta ligne en doré) ;
	  - bande du bas : ta place et tes gains (mêmes textes que l'ancien écran de fin, déjà traduits) et LEVEL UP ;
	    bouton SKIP (vote : « SKIP 1/3 » quand plusieurs joueurs regardent).
	Les bots ne sont JAMAIS montrés comme des bots (ils passent pour des joueurs, comme partout dans le jeu).
	Textes en anglais (ClientTraduction les traduit) ; nouveaux textes : TEXTES.md.
]]

local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local Ecran = {}
Ecran.__index = Ecran

-- couleurs et polices du jeu (THEME d'ArenaJeu)
local THEME = {
	fond = Color3.fromRGB(18, 22, 34), carte = Color3.fromRGB(27, 33, 50), carte2 = Color3.fromRGB(40, 48, 72),
	accent = Color3.fromRGB(255, 202, 24), cyan = Color3.fromRGB(56, 204, 255), texte = Color3.fromRGB(248, 250, 255),
	gris = Color3.fromRGB(164, 176, 202), moi = Color3.fromRGB(68, 54, 24),
}
local PLACE = { Color3.fromRGB(255, 202, 24), Color3.fromRGB(210, 218, 232), Color3.fromRGB(220, 140, 74) }
local F = { titre = Enum.Font.GothamBlack, gras = Enum.Font.GothamBold, moyen = Enum.Font.GothamMedium }
local COURONNE = "rbxassetid://72809835422975" -- couronne du classement (image faite maison, déjà dans le jeu)
local NOIR = Color3.new(0, 0, 0)

-- moments (temps de la chorégraphie) : voir Choregraphie.T
local MOMENTS = {
	ETIQUETTES = 0.40, ETIQUETTES_FIN = 1.42, -- petites étiquettes pendant l'approche (cachées pendant le gros plan)
	CARTES = 3.00, CLASSEMENT = 3.25, GAINS = 3.60, PASSER = 0.50,
}
Ecran.MOMENTS = MOMENTS

local LARGEUR_CARTE, HAUT_ETIQUETTE, HAUT_CARTE = 270, 50, 120

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function coin(o, r)
	nouveau("UICorner", { CornerRadius = UDim.new(0, r) }, o)
	return o
end

local function trait(o, ep, couleur, transp)
	return nouveau("UIStroke", { Thickness = ep, Color = couleur, Transparency = transp or 0,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border, LineJoinMode = Enum.LineJoinMode.Round }, o)
end

local function tw(o, t, props, style, dir, delai)
	local x = TweenService:Create(o, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out,
		0, false, delai or 0), props)
	x:Play()
	return x
end

local function texte(parent, props)
	local base = {
		BackgroundTransparency = 1, BorderSizePixel = 0, TextColor3 = THEME.texte, Font = F.gras, TextSize = 16,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center,
	}
	for k, v in pairs(props) do base[k] = v end
	return nouveau("TextLabel", base, parent)
end

local function cadre(parent, props)
	local base = { BorderSizePixel = 0, BackgroundColor3 = THEME.carte }
	for k, v in pairs(props) do base[k] = v end
	return nouveau("Frame", base, parent)
end

---------------------------------------------------------------------------
-- CRÉATION
---------------------------------------------------------------------------
function Ecran.nouveau(joueur, camera)
	local self = setmetatable({}, Ecran)
	self.joueur = joueur
	local v = camera.ViewportSize
	self.s = math.clamp(v.Y / 820, 0.66, 1.3)
	self.hBande = math.floor(math.max(v.Y * 0.075, 44 * self.s + 6))
	local gui = nouveau("ScreenGui", {
		Name = "CinematiqueFin", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 40,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	self.gui = gui
	self.noirF = cadre(gui, { Name = "Noir", Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 1, ZIndex = 100 })
	self.flashF = cadre(gui, { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, ZIndex = 90 })
	self.haut = cadre(gui, { Name = "BandeHaut", Size = UDim2.new(1, 0, 0, 0), BackgroundColor3 = NOIR, ZIndex = 5, ClipsDescendants = true })
	self.bas = cadre(gui, { Name = "BandeBas", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 0), BackgroundColor3 = NOIR, ZIndex = 5, ClipsDescendants = true })
	-- (2027-01-01) pendant la charge, l'image se resserre (deux bandes de plus, derrière celles du haut et du bas)
	self.serreH = cadre(gui, { Name = "SerreHaut", Size = UDim2.new(1, 0, 0, 0), BackgroundColor3 = NOIR, ZIndex = 4 })
	self.serreB = cadre(gui, { Name = "SerreBas", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 0), BackgroundColor3 = NOIR, ZIndex = 4 })
	self.cartes = {}
	gui.Parent = joueur:WaitForChild("PlayerGui")
	return self
end

function Ecran:noir(cible, duree)
	if not self.noirF then return end
	if duree and duree > 0 then
		tw(self.noirF, duree, { BackgroundTransparency = 1 - cible }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	else
		self.noirF.BackgroundTransparency = 1 - cible
	end
end

function Ecran:bandes(ouvert)
	local h = ouvert and self.hBande or 0
	tw(self.haut, 0.45, { Size = UDim2.new(1, 0, 0, h) }, Enum.EasingStyle.Quart)
	tw(self.bas, 0.45, { Size = UDim2.new(1, 0, 0, h) }, Enum.EasingStyle.Quart)
end

-- force : 1 = le check parfait ; les contacts du long check, bien moins (jamais plus de 2 éclairs par seconde)
function Ecran:impact(force)
	self.flashF.BackgroundTransparency = 1 - 0.55 * (force or 1)
	tw(self.flashF, 0.5, { BackgroundTransparency = 1 }, Enum.EasingStyle.Quad)
end

-- l'image se resserre pendant la charge (u = 0..1)
function Ecran:serrer(u)
	if not self.serreH or self.serreU == u then return end
	self.serreU = u
	local h = math.floor(self.hBande * (1 + 0.9 * u) + 0.5)
	self.serreH.Size = UDim2.new(1, 0, 0, u > 0 and h or 0)
	self.serreB.Size = UDim2.new(1, 0, 0, u > 0 and h or 0)
end

-- lignes de vitesse qui jaillissent du contact (point = pixels à l'écran)
function Ecran:jaillir(point, viewport, force)
	if not self.gui then return end
	local grand = math.max(viewport.X, viewport.Y)
	local n = math.floor(14 + 14 * force)
	local hasard = Random.new()
	for k = 1, n do
		local a = (k + hasard:NextNumber(-0.35, 0.35)) / n * 2 * math.pi
		local dir = Vector2.new(math.cos(a), math.sin(a))
		local r0, long = grand * hasard:NextNumber(0.17, 0.26), grand * hasard:NextNumber(0.10, 0.24)
		local d = hasard:NextNumber(0.22, 0.38)
		local l = cadre(self.gui, {
			Name = "Ligne", AnchorPoint = Vector2.new(0.5, 0.5), Rotation = math.deg(a), ZIndex = 3,
			Size = UDim2.fromOffset(long, math.max(2, hasard:NextNumber(2, 5) * self.s)),
			Position = UDim2.fromOffset(point.X + dir.X * (r0 + long / 2), point.Y + dir.Y * (r0 + long / 2)),
			BackgroundColor3 = k % 3 == 0 and THEME.accent or THEME.texte, BackgroundTransparency = 0.25,
		})
		local r1 = r0 + grand * (0.18 + 0.16 * force)
		local x = tw(l, d, { Position = UDim2.fromOffset(point.X + dir.X * (r1 + long / 2), point.Y + dir.Y * (r1 + long / 2)),
			Size = UDim2.fromOffset(long * 0.5, 1), BackgroundTransparency = 1 }, Enum.EasingStyle.Quart)
		x.Completed:Once(function() l:Destroy() end)
	end
end

---------------------------------------------------------------------------
-- CARTE D'UN DES DEUX PREMIERS
---------------------------------------------------------------------------
local function creerCarte(self, a, moi)
	local s = self.s
	local coul = PLACE[a.place] or THEME.gris
	local c = { a = a, moi = moi }
	c.f = cadre(self.gui, {
		Name = "Carte" .. a.place, AnchorPoint = Vector2.new(0.5, 1), Size = UDim2.fromOffset(LARGEUR_CARTE, HAUT_ETIQUETTE),
		BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.08, Visible = false, ZIndex = 10,
	})
	coin(c.f, 12)
	c.trait = trait(c.f, 2.5, moi and THEME.accent or coul, 0.05)
	c.echelle = nouveau("UIScale", { Scale = s }, c.f)
	-- place
	c.badge = coin(cadre(c.f, { Position = UDim2.fromOffset(7, 6), Size = UDim2.fromOffset(38, 38), BackgroundColor3 = coul, ZIndex = 11 }), 9)
	texte(c.badge, { Size = UDim2.fromScale(1, 1), Text = "#" .. tostring(a.place), Font = F.titre, TextSize = 19,
		TextColor3 = THEME.fond, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 })
	if a.place == 1 then
		nouveau("ImageLabel", { Name = "Couronne", BackgroundTransparency = 1, Image = COURONNE, Size = UDim2.fromOffset(40, 30),
			AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(12, 10), Rotation = -16, ZIndex = 13,
			ScaleType = Enum.ScaleType.Fit }, c.f)
	end
	-- pseudo (+ « YOU »)
	local largeurVous = moi and 54 or 0
	texte(c.f, { Name = "Nom", Position = UDim2.fromOffset(53, 0), Size = UDim2.new(1, -61 - largeurVous, 0, HAUT_ETIQUETTE),
		Text = a.nom, Font = F.titre, TextSize = 21, TextColor3 = moi and THEME.accent or THEME.texte,
		TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 11 })
	if moi then
		local chip = coin(cadre(c.f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -9, 0, HAUT_ETIQUETTE / 2),
			Size = UDim2.fromOffset(46, 22), BackgroundColor3 = THEME.accent, ZIndex = 11 }), 6)
		texte(chip, { Size = UDim2.fromScale(1, 1), Text = "YOU", Font = F.titre, TextSize = 13, TextColor3 = THEME.fond,
			TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 })
	end
	-- stats (ouvertes à MOMENTS.CARTES)
	c.stats = cadre(c.f, { Name = "Stats", Position = UDim2.fromOffset(0, HAUT_ETIQUETTE), Size = UDim2.new(1, 0, 0, HAUT_CARTE - HAUT_ETIQUETTE),
		BackgroundTransparency = 1, Visible = false, ZIndex = 11 })
	cadre(c.stats, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(1, -24, 0, 1), BackgroundColor3 = THEME.gris, BackgroundTransparency = 0.7, ZIndex = 11 })
	c.valeurs = {}
	local colonnes = {
		{ "KILLS", a.kills, THEME.accent },
		{ "DEATHS", a.morts, THEME.texte },
		{ "BEST STREAK", a.serie, THEME.cyan },
	}
	for k, col in ipairs(colonnes) do
		local x0 = (k - 1) / 3
		local val = texte(c.stats, { Position = UDim2.new(x0, 0, 0, 6), Size = UDim2.new(1 / 3, 0, 0, 34), Text = "0",
			Font = F.titre, TextSize = 30, TextColor3 = col[3], TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 })
		texte(c.stats, { Position = UDim2.new(x0, 2, 0, 40), Size = UDim2.new(1 / 3, -4, 0, 18), Text = col[1],
			Font = F.gras, TextSize = 12, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12,
			TextScaled = false, TextTruncate = Enum.TextTruncate.AtEnd })
		c.valeurs[k] = { label = val, cible = tonumber(col[2]) or 0 }
	end
	c.etat = "cache"
	return c
end

local function montrerCarte(self, c, etat)
	if c.etat == etat then return end
	c.etat = etat
	local s = self.s
	if etat == "cache" then
		tw(c.echelle, 0.16, { Scale = s * 0.6 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.16, function() if c.etat == "cache" then c.f.Visible = false end end)
	elseif etat == "etiquette" then
		c.f.Visible = true
		c.stats.Visible = false
		c.f.Size = UDim2.fromOffset(LARGEUR_CARTE, HAUT_ETIQUETTE)
		c.echelle.Scale = s * 0.4
		tw(c.echelle, 0.32, { Scale = s }, Enum.EasingStyle.Back)
	elseif etat == "carte" then
		c.f.Visible = true
		c.echelle.Scale = s * 0.55
		tw(c.echelle, 0.38, { Scale = s }, Enum.EasingStyle.Back)
		c.f.Size = UDim2.fromOffset(LARGEUR_CARTE, HAUT_ETIQUETTE)
		tw(c.f, 0.3, { Size = UDim2.fromOffset(LARGEUR_CARTE, HAUT_CARTE) }, Enum.EasingStyle.Quart, nil, 0.08)
		task.delay(0.12, function()
			if c.etat ~= "carte" then return end
			c.stats.Visible = true
			-- les chiffres défilent jusqu'à leur valeur
			local t0 = os.clock()
			while c.etat == "carte" and c.f.Parent do
				local u = math.clamp((os.clock() - t0) / 0.7, 0, 1)
				u = 1 - (1 - u) ^ 3
				for _, v in ipairs(c.valeurs) do v.label.Text = tostring(math.floor(v.cible * u + 0.5)) end
				if u >= 1 then break end
				task.wait()
			end
		end)
	end
end

---------------------------------------------------------------------------
-- CONFIGURATION (au message « debut »)
---------------------------------------------------------------------------
-- d = données du serveur ; estMoi(ligne) -> bool
function Ecran:configurer(d, estMoi)
	local s = self.s
	-- bande du haut : MATCH OVER  |  MAP  |  égalité
	local titre = cadre(self.haut, { Name = "Titre", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 22 * s, 0.5, 0),
		Size = UDim2.new(1, -44 * s, 0, 30), BackgroundTransparency = 1, ZIndex = 6 })
	nouveau("UIScale", { Scale = s }, titre)
	nouveau("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 14), SortOrder = Enum.SortOrder.LayoutOrder }, titre)
	texte(titre, { Text = "MATCH OVER", Font = F.titre, TextSize = 24, TextColor3 = THEME.accent, AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 30), LayoutOrder = 1, ZIndex = 7 })
	cadre(titre, { Size = UDim2.fromOffset(2, 20), BackgroundColor3 = THEME.gris, BackgroundTransparency = 0.4, LayoutOrder = 2, ZIndex = 7 })
	texte(titre, { Text = tostring(d.carte or ""), Font = F.gras, TextSize = 19, TextColor3 = THEME.texte, AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 30), LayoutOrder = 3, ZIndex = 7 })
	local departage = (d.egalite == "morts" and "TIE-BREAK: FEWER DEATHS") or (d.egalite == "premier" and "TIE-BREAK: REACHED IT FIRST") or nil
	if departage then
		cadre(titre, { Size = UDim2.fromOffset(2, 20), BackgroundColor3 = THEME.gris, BackgroundTransparency = 0.4, LayoutOrder = 4, ZIndex = 7 })
		texte(titre, { Text = departage, Font = F.gras, TextSize = 16, TextColor3 = THEME.cyan, AutomaticSize = Enum.AutomaticSize.X,
			Size = UDim2.fromOffset(0, 30), LayoutOrder = 5, ZIndex = 7 })
	end
	-- cartes des deux premiers
	for i, a in ipairs(d.acteurs or {}) do
		self.cartes[i] = creerCarte(self, a, estMoi(a))
	end
	-- classement des autres
	local autres = d.autres or {}
	if #autres > 0 then
		local MAX = 8
		local montres = {}
		for i = 1, math.min(#autres, MAX) do montres[i] = autres[i] end
		if #autres > MAX then
			for i = MAX + 1, #autres do
				if estMoi(autres[i]) then montres[MAX] = autres[i] end
			end
		end
		local p = cadre(self.gui, { Name = "Classement", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1.35, 0, 0.5, 0),
			Size = UDim2.fromOffset(310, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = THEME.fond,
			BackgroundTransparency = 0.1, Visible = false, ZIndex = 10 })
		coin(p, 12)
		trait(p, 1.5, THEME.gris, 0.65)
		nouveau("UIScale", { Scale = s }, p)
		nouveau("UIPadding", { PaddingTop = UDim.new(0, 10), PaddingBottom = UDim.new(0, 10), PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 10) }, p)
		nouveau("UIListLayout", { Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, p)
		local tete = cadre(p, { Size = UDim2.new(1, 0, 0, 26), BackgroundTransparency = 1, LayoutOrder = 0, ZIndex = 11 })
		texte(tete, { Size = UDim2.new(1, -112, 1, 0), Position = UDim2.fromOffset(4, 0), Text = "LEADERBOARD", Font = F.titre, TextSize = 15,
			TextColor3 = THEME.gris, ZIndex = 12 })
		texte(tete, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -58, 0, 0), Size = UDim2.fromOffset(54, 26), Text = "KILLS",
			Font = F.gras, TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 })
		texte(tete, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -2, 0, 0), Size = UDim2.fromOffset(54, 26), Text = "DEATHS",
			Font = F.gras, TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 })
		self.lignes = {}
		for k, l in ipairs(montres) do
			local moi = estMoi(l)
			local slot = cadre(p, { Size = UDim2.new(1, 0, 0, 30), BackgroundTransparency = 1, LayoutOrder = k, ZIndex = 11 })
			local contenu = coin(cadre(slot, { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(40, 0),
				BackgroundColor3 = moi and THEME.moi or THEME.carte, BackgroundTransparency = 1, ZIndex = 11 }), 8)
			local bord = moi and trait(contenu, 1.5, THEME.accent, 1) or nil
			local coulPlace = PLACE[l.place] or THEME.gris
			local labels = {
				texte(contenu, { Position = UDim2.fromOffset(8, 0), Size = UDim2.new(0, 36, 1, 0), Text = "#" .. tostring(l.place),
					Font = F.titre, TextSize = 15, TextColor3 = coulPlace, ZIndex = 12 }),
				texte(contenu, { Position = UDim2.fromOffset(44, 0), Size = UDim2.new(1, -160, 1, 0), Text = tostring(l.nom),
					Font = moi and F.titre or F.gras, TextSize = 15, TextColor3 = moi and THEME.accent or THEME.texte,
					TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 12 }),
				texte(contenu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -58, 0, 0), Size = UDim2.new(0, 54, 1, 0),
					Text = tostring(l.kills), Font = F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 }),
				texte(contenu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -2, 0, 0), Size = UDim2.new(0, 54, 1, 0),
					Text = tostring(l.morts), Font = F.gras, TextSize = 15, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Center, ZIndex = 12 }),
			}
			for _, lab in ipairs(labels) do lab.TextTransparency = 1 end
			self.lignes[k] = { contenu = contenu, labels = labels, moi = moi, bord = bord }
		end
		self.panneau = p
	end
	-- bande du bas : gains (à gauche), SKIP (à droite)
	local gains = cadre(self.bas, { Name = "Gains", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 22 * s, 0.5, 0),
		Size = UDim2.new(0.7, 0, 0, 30), BackgroundTransparency = 1, Visible = false, ZIndex = 6 })
	nouveau("UIScale", { Scale = s }, gains)
	nouveau("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 16), SortOrder = Enum.SortOrder.LayoutOrder }, gains)
	self.gainsF = gains
	self.gainsPlace = texte(gains, { Text = "", Font = F.gras, TextSize = 17, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 30), LayoutOrder = 1, ZIndex = 7 })
	self.gainsPieces = texte(gains, { Text = "", Font = F.titre, TextSize = 17, TextColor3 = THEME.accent, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 30), LayoutOrder = 2, ZIndex = 7 })
	self.niveauChip = coin(cadre(gains, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = THEME.cyan, LayoutOrder = 3, Visible = false, ZIndex = 7 }), 6)
	nouveau("UIPadding", { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 8) }, self.niveauChip)
	texte(self.niveauChip, { Text = "LEVEL UP", Font = F.titre, TextSize = 14, TextColor3 = THEME.fond, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 24), ZIndex = 8 })
	self.niveauTexte = texte(gains, { Text = "", Font = F.gras, TextSize = 16, TextColor3 = THEME.cyan, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 30), LayoutOrder = 4, Visible = false, ZIndex = 7 })

	local b = nouveau("TextButton", { Name = "Passer", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -22 * s, 0.5, 0),
		Size = UDim2.fromOffset(120, 38), BackgroundColor3 = THEME.carte2, BorderSizePixel = 0, AutoButtonColor = true,
		Text = "SKIP", Font = F.titre, TextSize = 17, TextColor3 = THEME.texte, Visible = false, ZIndex = 7, Selectable = true }, self.bas)
	coin(b, 10)
	trait(b, 1.5, THEME.gris, 0.4)
	nouveau("UIScale", { Scale = s }, b)
	nouveau("UIPadding", { PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 10) }, b)
	b.AutomaticSize = Enum.AutomaticSize.X
	b.Activated:Connect(function()
		if self.passe then return end
		self.passe = true
		b.AutoButtonColor = false
		b.BackgroundColor3 = THEME.carte
		b.TextColor3 = THEME.gris
		if self.surPasser then self.surPasser() end
	end)
	self.bouton = b
	self.total = tonumber(d.spectateurs) or 1
end

-- votes SKIP de tous les spectateurs
function Ecran:passes(n, total)
	if not self.bouton then return end
	self.total = total
	if total > 1 and n > 0 then
		self.bouton.Text = "SKIP " .. tostring(n) .. "/" .. tostring(total)
	end
end

-- gains du joueur (données de l'ancien écran de fin : ArenaRemotes.Fin) ; mêmes textes, déjà traduits
function Ecran:recompenses(data)
	if not self.gainsPlace or type(data) ~= "table" then return end
	local suite = tonumber(data.suite) or 0
	self.gainsPlace.Text = (data.rang and ("You finished #" .. data.rang) or "") .. (suite > 0 and ("   -   WIN STREAK " .. suite) or "")
	self.gainsPieces.Text = (tonumber(data.pieces) or 0) > 0 and ("+" .. data.pieces .. " COINS     +" .. tostring(data.xp) .. " XP") or "MATCH COMPLETE"
	self.aDesGains = true
end

function Ecran:niveau(n)
	if not self.niveauChip then return end
	self.niveauChip.Visible = true
	self.niveauTexte.Visible = true
	self.niveauTexte.Text = "LEVEL " .. tostring(n)
	self.aDesGains = true
end

---------------------------------------------------------------------------
-- À CHAQUE IMAGE
---------------------------------------------------------------------------
-- positions = { [i] = Vector2 (pixels, haut de la tête à l'écran) ou nil } ; tau = temps de la chorégraphie
function Ecran:maj(tau, positions, viewport)
	local s = self.s
	-- étiquettes puis cartes
	for i, c in pairs(self.cartes) do
		local etat = "cache"
		if tau >= MOMENTS.CARTES then etat = "carte"
		elseif tau >= MOMENTS.ETIQUETTES and tau < MOMENTS.ETIQUETTES_FIN then etat = "etiquette" end
		local p = positions[i]
		if not p then etat = "cache" end
		montrerCarte(self, c, etat)
		if p and c.f.Visible then
			local w = LARGEUR_CARTE * s
			local h = c.f.AbsoluteSize.Y
			local x = math.clamp(p.X, w / 2 + 8, viewport.X - w / 2 - 8)
			local y = math.clamp(p.Y - 14 * s, self.hBande + h + 8, viewport.Y - self.hBande - 8)
			c.f.Position = UDim2.fromOffset(x, y)
		end
	end
	-- les deux cartes ne se chevauchent pas
	local c1, c2 = self.cartes[1], self.cartes[2]
	if c1 and c2 and c1.f.Visible and c2.f.Visible then
		local x1, x2 = c1.f.Position.X.Offset, c2.f.Position.X.Offset
		local w = LARGEUR_CARTE * s + 12
		if math.abs(x1 - x2) < w then
			local m = (x1 + x2) / 2
			local sens = x1 <= x2 and 1 or -1
			c1.f.Position = UDim2.fromOffset(m - sens * w / 2, c1.f.Position.Y.Offset)
			c2.f.Position = UDim2.fromOffset(m + sens * w / 2, c2.f.Position.Y.Offset)
		end
	end
	-- classement des autres
	if self.panneau and tau >= MOMENTS.CLASSEMENT and not self.panneauMontre then
		self.panneauMontre = true
		self.panneau.Visible = true
		tw(self.panneau, 0.45, { Position = UDim2.new(1, -22 * s, 0.5, 0) }, Enum.EasingStyle.Quart)
		for k, l in ipairs(self.lignes) do
			local delai = 0.15 + 0.06 * k
			tw(l.contenu, 0.3, { Position = UDim2.fromOffset(0, 0), BackgroundTransparency = l.moi and 0 or 0.25 }, Enum.EasingStyle.Quart, nil, delai)
			for _, lab in ipairs(l.labels) do tw(lab, 0.3, { TextTransparency = 0 }, nil, nil, delai) end
			if l.bord then tw(l.bord, 0.3, { Transparency = 0.2 }, nil, nil, delai) end
		end
	end
	-- gains
	if self.gainsF and tau >= MOMENTS.GAINS and self.aDesGains and not self.gainsMontres then
		self.gainsMontres = true
		self.gainsF.Visible = true
		self.gainsF.Position = UDim2.new(0, 22 * s, 1.5, 0)
		tw(self.gainsF, 0.4, { Position = UDim2.new(0, 22 * s, 0.5, 0) }, Enum.EasingStyle.Back)
	end
	-- SKIP
	if self.bouton and tau >= MOMENTS.PASSER and not self.bouton.Visible then
		self.bouton.Visible = true
		local ok, manette = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad end)
		if ok and manette then pcall(function() GuiService.SelectedObject = self.bouton end) end
	end
end

-- au moment du fondu de fin : on range tout
function Ecran:fermer()
	for _, c in pairs(self.cartes) do montrerCarte(self, c, "cache") end
	if self.bouton then self.bouton.Visible = false end
	if GuiService.SelectedObject and self.gui and GuiService.SelectedObject:IsDescendantOf(self.gui) then
		pcall(function() GuiService.SelectedObject = nil end)
	end
end

function Ecran:detruire()
	if GuiService.SelectedObject and self.gui and GuiService.SelectedObject:IsDescendantOf(self.gui) then
		pcall(function() GuiService.SelectedObject = nil end)
	end
	if self.gui then self.gui:Destroy() end
	self.gui = nil
	self.noirF = nil
end

return Ecran
