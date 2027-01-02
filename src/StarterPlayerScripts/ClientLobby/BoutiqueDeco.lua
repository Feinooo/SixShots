--[[
	SIX SHOTS — LOBBY : BOUTIQUE DECO (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-13, LOBBY v5
	Agent BOUTIQUE (contrat : docs/lobby_v5/CONTRAT_BOUTIQUE.md ; compte rendu : docs/lobby_v5/boutique/COMPTE_RENDU.md).
	La « vitrine » du menu SHOP : les briques visuelles plus riches que les autres menus, dans la même grammaire
	(Style.lua : police, textes à contour, boutons 3D, panneaux sombres arrondis) :
	  - D.carte : carte à fond dégradé teinté, liseré de couleur (ou bord en dégradé qui tourne), lueur en haut, reflet
	    qui passe de temps en temps, étincelles, petit grossissement au survol ;
	  - D.apparaitre : apparition (petit rebond) décalée carte après carte ;
	  - D.halo / D.rayons / D.etincelles : halo de rareté qui respire, rayons qui tournent, scintillements ;
	  - D.boutonPrix / D.prix : prix en Robux avec l'icône Robux dessinée maison (secours : « R$ 99 ») ;
	  - D.caisse3D / D.arme3D : la vraie caisse (ReplicatedStorage.LobbyCaisses) et la vraie arme (ArenaModeles) dans un
	    ViewportFrame, qui se balancent doucement ;
	  - D.plaqueVIP, D.trefle, D.pastilleCouleurs : petits visuels (VIP, luck, couleurs) ;
	  - D.banniere : la bannière vedette qui tourne entre plusieurs offres (flèches, points, pause au survol).
	UN SEUL animateur (Heartbeat) pour tout le menu, actif seulement quand la boutique est ouverte, et seulement pour
	les groupes visibles (D.activer). Un élément détruit sort tout seul de la liste.
	Images maison (docs/lobby_v5/boutique/images/, envoyées par le pilote) : leurs IDs vont dans D.IMAGES ; ID vide =
	dessin de secours (rien ne casse).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local D = {}
local S, C

local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
D.FOND = Color3.fromRGB(30, 35, 52)          -- fond des cartes de la boutique (un peu plus clair que le panneau)
D.CHAMPAGNE = Color3.fromRGB(226, 196, 138)  -- liseré « laiton champagne » (DA du lobby v5)
D.OR = Color3.fromRGB(255, 196, 40)
D.VERT_LUCK = Color3.fromRGB(70, 215, 105)
D.VIP = { Color3.fromRGB(255, 241, 204), Color3.fromRGB(226, 192, 124), Color3.fromRGB(196, 156, 92) } -- (mêmes teintes que TitreVIP)

-- IDs des images maison (rbxassetid://...) ; "" = pas encore envoyée : dessin de secours
D.IMAGES = {
	robux = "rbxassetid://75535123390632",      -- robux.png : icône de prix, blanche (teintée)
	trefle = "rbxassetid://128669123986181",     -- trefle.png : trèfle à 4 feuilles (LUCK), en couleurs
	halo = "rbxassetid://113046848145778",       -- halo.png : lueur ronde, blanche (teintée)
	rayons = "rbxassetid://137534052133978",     -- rayons.png : 12 rayons doux, blancs (teintés)
	etincelle = "rbxassetid://131500567752612",  -- etincelle.png : étoile à 4 branches, blanche (teintée)
}

function D.init(style, commun)
	S, C = style, commun
end

function D.img(nom)
	local id = D.IMAGES[nom]
	return (type(id) == "string" and id ~= "") and id or nil
end

local function rond(o)
	local c = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	c.CornerRadius = UDim.new(1, 0)
	c.Parent = o
	return o
end

local function cadreVide(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundTransparency = 1
	S.appliquer(f, props)
	f.Parent = parent
	return f
end

local function degradeSeq(couleurs)
	local pts = {}
	local n = #couleurs
	if n == 1 then return ColorSequence.new(couleurs[1]) end
	for i, c in ipairs(couleurs) do
		table.insert(pts, ColorSequenceKeypoint.new((i - 1) / (n - 1), c))
	end
	return ColorSequence.new(pts)
end
D.degradeSeq = degradeSeq

---------------------------------------------------------------------------
-- ANIMATEUR UNIQUE
---------------------------------------------------------------------------
local anims = {}     -- { { groupe, racine, f } }
local actifs = {}    -- [groupe] = true
local demandes = {}  -- (2027-01-02, demande du user) la dernière liste donnée à D.activer (la boutique)
local gardes = {}    -- [groupe] = true : groupes d'un AUTRE menu (D.garder ; le panneau BUNDLE), que D.activer n'éteint pas
local connexion = nil
local t0 = os.clock()

-- f(t, dt) chaque image tant que le groupe est actif et que racine existe
function D.animer(groupe, racine, f)
	if not racine then return end
	table.insert(anims, { groupe = groupe, racine = racine, f = f })
end

-- oublie tous les animateurs d'un groupe (page refaite)
function D.oublier(groupe)
	for i = #anims, 1, -1 do
		if anims[i].groupe == groupe then table.remove(anims, i) end
	end
end

local function boucle(dt)
	local t = os.clock() - t0
	for i = #anims, 1, -1 do
		local a = anims[i]
		if not a or not a.racine.Parent then
			table.remove(anims, i)
		elseif actifs[a.groupe] then
			local ok, err = pcall(a.f, t, dt)
			if not ok then
				warn("[LOBBY] boutique (animation) : " .. tostring(err))
				table.remove(anims, i)
			end
		end
	end
end

-- groupes = { "entete", "page_vedette", ... } : seuls ceux-là bougent ; liste vide / nil = tout s'arrête
function D.activer(groupes)
	demandes = groupes or {}
	actifs = {}
	local n = 0
	for _, g in ipairs(demandes) do
		actifs[g] = true
		n += 1
	end
	for g in pairs(gardes) do
		actifs[g] = true
		n += 1
	end
	if n > 0 and not connexion then
		connexion = RunService.Heartbeat:Connect(boucle)
	elseif n == 0 and connexion then
		connexion:Disconnect()
		connexion = nil
	end
end

-- (2027-01-02, demande du user) un autre menu que la boutique anime ses propres groupes : D.garder("bundles", true) à son ouverture,
-- false à sa fermeture
function D.garder(groupe, oui)
	gardes[groupe] = oui and true or nil
	D.activer(demandes)
end

function D.temps() return os.clock() - t0 end

---------------------------------------------------------------------------
-- APPARITION (petit rebond) ET SURVOL
---------------------------------------------------------------------------
function D.apparaitre(o, delai)
	if not o then return end
	local e = o:FindFirstChild("Apparition")
	if not (e and e:IsA("UIScale")) then
		e = Instance.new("UIScale")
		e.Name = "Apparition"
		e.Parent = o
	end
	e.Scale = 0.86
	TweenService:Create(e, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, delai or 0), { Scale = 1 }):Play()
end

-- survol (souris) : la carte grossit un peu et son liseré s'allume ; rien au doigt
local function survolCarte(corps, bord, zoom)
	if S.tactile() then return end
	local e = Instance.new("UIScale")
	e.Name = "Survol"
	e.Parent = corps
	local ti = TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local base = bord and bord.Transparency or 0
	corps.MouseEnter:Connect(function()
		TweenService:Create(e, ti, { Scale = zoom or 1.025 }):Play()
		if bord then TweenService:Create(bord, ti, { Transparency = 0 }):Play() end
	end)
	corps.MouseLeave:Connect(function()
		TweenService:Create(e, ti, { Scale = 1 }):Play()
		if bord then TweenService:Create(bord, ti, { Transparency = base }):Play() end
	end)
end

---------------------------------------------------------------------------
-- REFLET QUI PASSE, ÉTINCELLES, HALO, RAYONS
---------------------------------------------------------------------------
-- reflet : une bande claire inclinée traverse l'objet toutes les ~periode secondes (UIGradient : suit les coins)
function D.reflet(parent, groupe, periode, force, rayon)
	local f = cadreVide(parent, { Name = "Reflet", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 0, ZIndex = 30, Visible = false })
	if rayon then
		local c = Instance.new("UICorner")
		c.CornerRadius = typeof(rayon) == "UDim" and rayon or UDim.new(0, rayon)
		c.Parent = f
	end
	local g = Instance.new("UIGradient")
	g.Rotation = 22
	local a = 1 - (force or 0.32)
	g.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.47, a + (1 - a) * 0.5),
		NumberSequenceKeypoint.new(0.5, a), NumberSequenceKeypoint.new(0.53, a + (1 - a) * 0.5), NumberSequenceKeypoint.new(0.6, 1),
		NumberSequenceKeypoint.new(1, 1),
	})
	g.Offset = Vector2.new(-1.2, 0)
	g.Parent = f
	periode = periode or 6
	local phase = math.random() * periode
	local duree = 0.9
	D.animer(groupe, f, function(t)
		local u = (t + phase) % periode
		if u < duree then
			f.Visible = true
			g.Offset = Vector2.new(-1.2 + 2.4 * (u / duree), 0)
		elseif f.Visible then
			f.Visible = false
		end
	end)
	return f
end

-- étincelles : n petites étoiles qui scintillent à des endroits au hasard de la zone (x0..x1, y0..y1 en échelle)
function D.etincelles(parent, groupe, n, couleur, zone)
	zone = zone or { 0.08, 0.92, 0.08, 0.6 }
	local img = D.img("etincelle")
	for i = 1, n or 3 do
		local e
		if img then
			e = Instance.new("ImageLabel")
			e.Image = img
			e.BackgroundTransparency = 1
			e.ImageColor3 = couleur or BLANC
		else
			e = Instance.new("Frame")
			e.BorderSizePixel = 0
			e.BackgroundColor3 = couleur or BLANC
			local c = Instance.new("UICorner")
			c.CornerRadius = UDim.new(0.2, 0)
			c.Parent = e
		end
		e.Name = "Etincelle"
		e.AnchorPoint = Vector2.new(0.5, 0.5)
		e.Size = UDim2.fromOffset(0, 0)
		e.ZIndex = 31
		e.Parent = parent
		local taille = math.random(14, 24)
		local periode = 2.2 + math.random() * 1.6
		local phase = math.random() * periode
		local cycle = -1
		D.animer(groupe, e, function(t)
			local x = (t + phase) / periode
			local k = math.floor(x)
			local u = x - k
			if k ~= cycle then
				cycle = k
				e.Position = UDim2.fromScale(zone[1] + math.random() * (zone[2] - zone[1]), zone[3] + math.random() * (zone[4] - zone[3]))
			end
			local v = u < 0.32 and math.sin(u / 0.32 * math.pi) or 0
			local s = taille * v
			e.Size = UDim2.fromOffset(img and s or s * 0.55, img and s or s * 0.55)
			e.Rotation = img and (u * 90) or 45
			if img then e.ImageTransparency = 1 - 0.95 * v else e.BackgroundTransparency = 1 - 0.9 * v end
		end)
	end
end

-- halo de rareté (lueur ronde teintée) qui respire doucement ; props : Size, Position, AnchorPoint, ZIndex
function D.halo(parent, couleur, props, groupe, force)
	local img = D.img("halo")
	local h
	local base = 1 - (force or 0.55)
	if img then
		h = Instance.new("ImageLabel")
		h.Image = img
		h.BackgroundTransparency = 1
		h.ImageColor3 = couleur or BLANC
		h.ImageTransparency = base
	else
		-- secours : un disque très transparent (et un plus petit dedans)
		h = Instance.new("Frame")
		h.BorderSizePixel = 0
		h.BackgroundColor3 = couleur or BLANC
		h.BackgroundTransparency = 0.82
		rond(h)
		local c = rond(cadreVide(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.55, 0.55),
			BackgroundTransparency = 0.8, BackgroundColor3 = couleur or BLANC }))
		c.ZIndex = h.ZIndex
	end
	h.Name = "Halo"
	h.AnchorPoint = Vector2.new(0.5, 0.5)
	h.Position = UDim2.fromScale(0.5, 0.5)
	h.Size = UDim2.fromScale(1, 1)
	h.SizeConstraint = Enum.SizeConstraint.RelativeYY
	S.appliquer(h, props)
	h.Parent = parent
	if groupe and img then
		local phase = math.random() * 6
		D.animer(groupe, h, function(t)
			h.ImageTransparency = math.clamp(base + 0.08 * math.sin(t * 1.6 + phase), 0, 1)
		end)
	end
	return h
end

-- rayons qui tournent lentement (derrière une offre vedette) ; props : Size, Position, AnchorPoint, ZIndex
function D.rayons(parent, couleur, props, groupe, vitesse, force)
	local img = D.img("rayons")
	local r
	if img then
		r = Instance.new("ImageLabel")
		r.Image = img
		r.BackgroundTransparency = 1
		r.ImageColor3 = couleur or BLANC
		r.ImageTransparency = 1 - (force or 0.5)
	else
		-- secours : 6 barres en dégradé (comme l'écran THANK YOU)
		r = Instance.new("Frame")
		r.BackgroundTransparency = 1
		r.BorderSizePixel = 0
		for k = 1, 6 do
			local b = cadreVide(r, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0.09, 0, 1, 0),
				BackgroundTransparency = 1 - (force or 0.5) * 0.7, BackgroundColor3 = couleur or BLANC, Rotation = k * 30 })
			local g = Instance.new("UIGradient")
			g.Rotation = 90
			g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.2), NumberSequenceKeypoint.new(1, 1) })
			g.Parent = b
		end
	end
	r.Name = "Rayons"
	r.AnchorPoint = Vector2.new(0.5, 0.5)
	r.Position = UDim2.fromScale(0.5, 0.5)
	r.Size = UDim2.fromScale(1.6, 1.6)
	r.SizeConstraint = Enum.SizeConstraint.RelativeYY
	S.appliquer(r, props)
	r.Parent = parent
	local v = vitesse or 8
	D.animer(groupe, r, function(t) r.Rotation = (t * v) % 360 end)
	return r
end

---------------------------------------------------------------------------
-- CARTE RICHE
-- o = { Size, Position, AnchorPoint, LayoutOrder, Name, couleur (liseré + teinte), degrade = { Color3... } (bord en
--       dégradé qui tourne), fond (Color3), teinte (0..1 : force de la teinte en haut), halo = true, reflet = true |
--       periode, etincelles = n, survol = true (défaut), rayon, epaisseur, groupe }
-- Renvoie { cadre (Frame à placer), corps (où mettre le contenu ; coupe ce qui dépasse), bord (UIStroke) }
---------------------------------------------------------------------------
function D.carte(parent, o)
	o = o or {}
	local couleur = o.couleur or D.CHAMPAGNE
	local rayon = o.rayon or 16
	local cadre = cadreVide(parent, { Name = o.Name or "Carte", Size = o.Size or UDim2.fromScale(1, 1), Position = o.Position or UDim2.new(),
		AnchorPoint = o.AnchorPoint or Vector2.zero, LayoutOrder = o.LayoutOrder or 0 })
	local corps = cadreVide(cadre, { Name = "Corps", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 0, BackgroundColor3 = BLANC, ClipsDescendants = true })
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0, rayon)
	coin.Parent = corps
	local fond = o.fond or D.FOND
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, fond:Lerp(couleur, o.teinte or 0.16)),
		ColorSequenceKeypoint.new(0.55, fond),
		ColorSequenceKeypoint.new(1, fond:Lerp(NOIR, 0.22)),
	})
	g.Parent = corps
	-- liseré : couleur, ou dégradé qui tourne
	local bord = Instance.new("UIStroke")
	bord.Name = "Bord"
	bord.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	bord.LineJoinMode = Enum.LineJoinMode.Round
	bord.Thickness = o.epaisseur or 2
	bord.Color = couleur
	bord.Transparency = o.degrade and 0 or 0.3
	bord.Parent = corps
	if o.degrade then
		bord.Color = BLANC
		local gb = Instance.new("UIGradient")
		gb.Color = degradeSeq(o.degrade)
		gb.Parent = bord
		D.animer(o.groupe, gb, function(t) gb.Rotation = (t * 50) % 360 end)
	end
	-- lueur de la couleur en haut
	if o.halo ~= false then
		D.halo(corps, couleur, { Name = "Lueur", Position = UDim2.fromScale(0.5, 0.02), Size = UDim2.fromScale(1.3, 0.9), SizeConstraint = Enum.SizeConstraint.RelativeXY,
			ZIndex = 0 }, o.groupe, 0.22)
	end
	if o.reflet then D.reflet(corps, o.groupe, type(o.reflet) == "number" and o.reflet or (5 + math.random() * 3), 0.28, rayon) end
	if o.etincelles and o.etincelles > 0 then D.etincelles(corps, o.groupe, o.etincelles, BLANC) end
	if o.survol ~= false then survolCarte(corps, bord, o.zoom) end
	return { cadre = cadre, corps = corps, bord = bord }
end

---------------------------------------------------------------------------
-- TEXTES (même grammaire que Style : Fredoka, blanc à contour encre)
---------------------------------------------------------------------------
-- texte sur une ligne qui rétrécit s'il est trop long (jamais plus grand que max)
function D.ligne(parent, txt, props, max, min, contour)
	local t = S.texte(parent, { Text = txt or "", TextSize = max or 18 })
	S.appliquer(t, props)
	S.uneLigne(t, max or 18, min or 8)
	if contour ~= 0 then S.contourTexte(t, contour or ((max or 18) >= 22 and 2 or 1.5), S.ENCRE, 0) end
	return t
end

-- pilule de couleur au texte court (« NEW », « BEST VALUE », « x2 ») qui s'élargit avec son texte
function D.puce(parent, txt, couleur, props, taille)
	local f, t = S.etiquette(parent, txt, couleur, props)
	if taille then t.TextSize = taille end
	return f, t
end

---------------------------------------------------------------------------
-- PRIX EN ROBUX (icône maison ; secours « R$ 99 »)
---------------------------------------------------------------------------
-- icône Robux seule (ImageLabel blanc) ; nil si l'image n'est pas envoyée
function D.iconeRobux(parent, taille, props)
	local img = D.img("robux")
	if not img then return nil end
	local i = Instance.new("ImageLabel")
	i.Name = "Robux"
	i.Image = img
	i.BackgroundTransparency = 1
	i.Size = UDim2.fromOffset(taille, taille)
	i.ScaleType = Enum.ScaleType.Fit
	S.appliquer(i, props)
	i.Parent = parent
	return i
end

-- prix posé (pas un bouton) : icône + nombre, ou « R$ 99 » ; renvoie le cadre (AutomaticSize X)
function D.prix(parent, n, props, taille, couleur)
	taille = taille or 20
	local f = cadreVide(parent, { Name = "PrixRobux", Size = UDim2.fromOffset(0, taille + 6), AutomaticSize = Enum.AutomaticSize.X })
	S.appliquer(f, props)
	local l = S.liste(f, 4, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local ic = D.iconeRobux(f, math.floor(taille * 0.95), { LayoutOrder = 1, ImageColor3 = couleur or BLANC })
	local t = S.texte(f, { LayoutOrder = 2, Size = UDim2.fromOffset(0, taille + 4), AutomaticSize = Enum.AutomaticSize.X, TextSize = taille,
		Text = (ic and "" or "R$ ") .. C.formater(n or 0), TextColor3 = couleur or BLANC })
	S.contourTexte(t, taille >= 20 and 2 or 1.5, S.ENCRE, 0)
	return f
end

-- bouton d'achat en Robux : [prefixe] [icône] [nombre] centrés, qui rétrécissent ensemble si le bouton est étroit.
-- sorte = "Vert" (défaut) | "Or" | "Bleu" ; prefixe = "BUY" (traduit à l'écran) ou nil. Renvoie le bouton.
-- États (OWNED...) : D.etatPrix(b, "OWNED") ; D.etatPrix(b, nil) rend le prix.
function D.boutonPrix(parent, n, props, sorte, prefixe, taille)
	taille = taille or 22
	local fabrique = S["bouton" .. (sorte or "Vert")] or S.boutonVert
	local img = D.img("robux")
	local texteSecours = (prefixe and (prefixe .. "  ") or "") .. "R$ " .. C.formater(n or 0)
	local b = fabrique(parent, img and "" or texteSecours, props)
	b.TextSize = taille
	S.marge(b, 0, 8, 0, 8)
	if not img then
		-- secours : un texte sur une ligne
		S.uneLigne(b, taille, 9)
		return b
	end
	local contourCouleur = S.foncer(b.BackgroundColor3)
	local contenu = cadreVide(b, { Name = "Prix", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(0, taille + 6),
		AutomaticSize = Enum.AutomaticSize.X })
	local l = S.liste(contenu, 6, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	if prefixe then
		local p = S.texte(contenu, { Name = "Prefixe", LayoutOrder = 1, Size = UDim2.fromOffset(0, taille + 4), AutomaticSize = Enum.AutomaticSize.X, TextSize = taille,
			Text = prefixe })
		S.contourTexte(p, 2, contourCouleur, 0)
	end
	D.iconeRobux(contenu, math.floor(taille * 0.92), { LayoutOrder = 2 })
	local nb = S.texte(contenu, { Name = "Nombre", LayoutOrder = 3, Size = UDim2.fromOffset(0, taille + 4), AutomaticSize = Enum.AutomaticSize.X, TextSize = taille,
		Text = C.formater(n or 0) })
	S.contourTexte(nb, 2, contourCouleur, 0)
	-- le tout rétrécit si le bouton est trop étroit (traductions longues, petites cartes)
	local ech = Instance.new("UIScale")
	ech.Parent = contenu
	-- Sous un UIScale, la police est arrondie au pixel : la largeur ne suit pas l'échelle en ligne droite (ex. 63 px puis
	-- 66 px pour « ACHETER » entre 0,71 et 0,73). Avant, on en déduisait une largeur « naturelle » qui changeait à chaque
	-- retouche : l'échelle et la taille se relançaient sans fin (erreur « Maximum event re-entrancy depth exceeded »,
	-- 2026-12-19). Maintenant on regarde la largeur RÉELLE : on rétrécit si ça déborde, on regrandit seulement s'il reste
	-- nettement de la place (bande morte), et jamais plus de 6 retouches d'affilée.
	local retouches, debutSerie = 0, 0
	local function ajuster()
		local dispo = b.AbsoluteSize.X * 0.86
		local large = contenu.AbsoluteSize.X
		if dispo <= 0 or large <= 0 then return end
		local actuel = ech.Scale
		local s
		if large > dispo + 1 then
			s = actuel * dispo / large -- déborde : on rétrécit
		elseif actuel < 1 and large < dispo * 0.85 then
			s = actuel * dispo * 0.95 / large -- nettement de la place : on regrandit, sans viser le bord
		else
			return
		end
		s = math.clamp(s, 0.45, 1)
		if math.abs(s - actuel) <= 0.01 then return end
		local maintenant = os.clock()
		if maintenant - debutSerie > 0.5 then retouches, debutSerie = 0, maintenant end
		retouches += 1
		if retouches > 6 then return end
		ech.Scale = s
	end
	b:GetPropertyChangedSignal("AbsoluteSize"):Connect(ajuster)
	contenu:GetPropertyChangedSignal("AbsoluteSize"):Connect(ajuster)
	task.defer(ajuster)
	return b
end

-- texte d'état à la place du prix (« OWNED », « VIP ACTIVE »...) ; nil = le prix revient
function D.etatPrix(b, texte)
	if not b then return end
	local contenu = b:FindFirstChild("Prix")
	if texte then
		S.desactiver(b, true, texte)
		S.uneLigne(b, b.TextSize, 9)
		if contenu then contenu.Visible = false end
	else
		S.desactiver(b, false)
		if contenu then
			b.Text = ""
			contenu.Visible = true
		end
	end
end

---------------------------------------------------------------------------
-- 3D : CAISSE ET ARME DANS UN VIEWPORTFRAME
---------------------------------------------------------------------------
local function lumiereVP(vp)
	vp.Ambient = Color3.fromRGB(176, 178, 192)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
end

local function copieCaisse(src)
	local m = src:Clone()
	local marqueurs = {}
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored = true
			if string.sub(p.Name, 1, 8) == "Marqueur" then
				-- (lu puis retiré : un marqueur invisible agrandirait la boîte qui sert à cadrer la caisse)
				marqueurs[p.Name] = p.Position
				p:Destroy()
			end
		elseif p:IsA("LuaSourceContainer") or p:IsA("Sound") or p:IsA("ParticleEmitter") or p:IsA("Light") or p:IsA("Beam") or p:IsA("Trail")
			or p:IsA("ProximityPrompt") or p:IsA("BillboardGui") or p:IsA("SurfaceGui") then
			p:Destroy()
		end
	end
	return m, marqueurs
end

-- la caisse id (sa « base » pour la X2) en 3D, vue de 3/4 face, qui se balance ; secours : son image, puis une caisse
-- dessinée à sa couleur. zone : cadre (carré conseillé). Renvoie l'objet créé.
function D.caisse3D(zone, id, groupe, opts)
	opts = opts or {}
	local c = C.CAISSE[id]
	local base = (c and c.base) or id
	local dossier = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	local src = dossier and dossier:FindFirstChild(base)
	local res
	if src and opts.image ~= true then
		local vp = Instance.new("ViewportFrame")
		vp.Name = "Caisse3D"
		vp.BackgroundTransparency = 1
		vp.Size = UDim2.fromScale(1, 1)
		vp.ZIndex = opts.ZIndex or 2
		lumiereVP(vp)
		local m, mk = copieCaisse(src)
		local cf, taille = m:GetBoundingBox()
		local centre = mk.Marqueur_Centre or cf.Position
		local haut = Vector3.yAxis
		if mk.Marqueur_Dessous and (centre - mk.Marqueur_Dessous).Magnitude > 0.05 then haut = (centre - mk.Marqueur_Dessous).Unit end
		local avant = Vector3.zAxis -- (l'avant des caisses regarde +Z dans Roblox)
		if mk.Marqueur_Avant then
			local v = mk.Marqueur_Avant - centre
			v -= haut * v:Dot(haut)
			if v.Magnitude > 0.05 then avant = v.Unit end
		end
		local lateral = haut:Cross(avant)
		m.Parent = vp
		local cam = Instance.new("Camera")
		cam.FieldOfView = 30
		cam.Parent = vp
		vp.CurrentCamera = cam
		local d = (taille.Magnitude / 2) / math.tan(math.rad(15)) * (opts.recul or 1.0)
		local phase = math.random() * 6
		local function placer(t)
			local a = 0.45 + math.sin(t * 0.7 + phase) * 0.32
			local dir = (avant * math.cos(a) + lateral * math.sin(a) + haut * 0.42).Unit
			local cible = centre + haut * (math.sin(t * 1.3 + phase) * 0.04 * taille.Y)
			cam.CFrame = CFrame.lookAt(cible + dir * d, cible, haut)
		end
		placer(0)
		vp.Parent = zone
		if groupe and opts.fixe ~= true then D.animer(groupe, vp, placer) end
		res = vp
	else
		local img = S.img("caisse_" .. tostring(base))
		if img then
			res = S.image(zone, { Name = "Caisse", Image = img, Size = UDim2.fromScale(1, 1), ZIndex = opts.ZIndex or 2 })
		else
			local coul = (C.CAISSE[base] and C.CAISSE[base].couleur) or (c and c.couleur) or D.OR
			res = cadreVide(zone, { Name = "Caisse", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.8, 0.6),
				BackgroundTransparency = 0, BackgroundColor3 = coul:Lerp(NOIR, 0.35), ZIndex = opts.ZIndex or 2 })
			S.arrondi(res, 8)
			S.contour(res, 2, S.ENCRE, 0)
			local couv = cadreVide(res, { Size = UDim2.fromScale(1, 0.36), BackgroundTransparency = 0, BackgroundColor3 = coul, ZIndex = res.ZIndex })
			S.arrondi(couv, 8)
		end
	end
	if c and c.x2 then
		local x2 = S.badge(zone, "X2", D.OR, { Position = UDim2.new(1, -14, 0, 14), TextSize = 16, Size = UDim2.fromOffset(0, 26), TextColor3 = S.ENCRE, ZIndex = 8 })
		local tr = x2:FindFirstChild("ContourTexte")
		if tr then tr.Transparency = 1 end
	end
	return res
end

-- une arme (skin de Sheriff, ou genre = "Knife") en 3D qui se balance doucement ; secours : son nom
function D.arme3D(zone, id, groupe, opts)
	opts = opts or {}
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Arme3D"
	vp.BackgroundTransparency = 1
	vp.Size = UDim2.fromScale(1, 1)
	vp.ZIndex = opts.ZIndex or 2
	vp.Parent = zone
	local o = C.OBJET[id] -- (2026-12-31) un couteau seul se montre en couteau
	local e = S.apercuArme(vp, opts.genre or (o and o.type == "couteau" and "Knife") or "Sheriff", id, { angle = opts.angle or 18, recul = opts.recul or 1.05 })
	if not e then
		vp:Destroy()
		local o = C.OBJET[id]
		local t = S.titre(zone, o and string.upper(o.nom) or tostring(id), { Size = UDim2.fromScale(1, 1), TextScaled = true,
			TextColor3 = S.couleurRarete(o and o.rarete), ZIndex = opts.ZIndex or 2 })
		local lim = Instance.new("UITextSizeConstraint")
		lim.MaxTextSize = 22
		lim.Parent = t
		return nil
	end
	-- (S.apercuArme règle Ambient / lumière ; on garde les siennes)
	-- Cadrage (retour du pilote 2026-12-13 : canon du RGX coupé à droite dans les cartes COLORS) : S.apercuArme fait
	-- tenir l'arme dans la HAUTEUR du cadre (champ vertical) ; dans un cadre plus haut que large, la largeur visible est
	-- plus petite et le canon sortait. On recule la caméra du rapport hauteur / largeur (+ 12 % de marge pour le
	-- balancement et la perspective), recalculé à chaque image et quand le cadre change de taille.
	local angle = opts.angle or 18
	local function placer(a)
		angle = a
		local k = 1
		local sz = vp.AbsoluteSize
		if sz.X > 1 and sz.Y > 1 then k = math.max(1, 1.12 * sz.Y / sz.X) end
		local rot = CFrame.fromAxisAngle(e.haut, math.rad(a))
		local dir = rot:VectorToWorldSpace(-e.regard)
		e.cam.CFrame = CFrame.lookAt(e.centre + dir * e.d * k, e.centre, e.haut)
	end
	e.placer = placer
	placer(angle)
	vp:GetPropertyChangedSignal("AbsoluteSize"):Connect(function() placer(angle) end)
	if groupe and opts.fixe ~= true then
		local base = opts.angle or 18
		local amp = opts.amplitude or 22
		local phase = math.random() * 6
		D.animer(groupe, vp, function(t) placer(base + math.sin(t * 0.6 + phase) * amp) end)
	end
	return vp, e
end

---------------------------------------------------------------------------
-- PETITS VISUELS : PLAQUE VIP, TRÈFLE, PASTILLE DE COULEURS
---------------------------------------------------------------------------
-- plaque « VIP » champagne / or (le titre du lobby en petit) ; props : Size, Position, AnchorPoint, ZIndex
function D.plaqueVIP(parent, props, groupe, texte)
	local p = cadreVide(parent, { Name = "PlaqueVIP", BackgroundTransparency = 0, BackgroundColor3 = BLANC, Size = UDim2.fromOffset(96, 40), ClipsDescendants = true })
	S.appliquer(p, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0.3, 0)
	coin.Parent = p
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = degradeSeq(D.VIP)
	g.Parent = p
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Thickness = 2
	s.Color = Color3.fromRGB(96, 66, 24)
	s.Parent = p
	-- liseré clair à l'intérieur
	local l = cadreVide(p, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -6, 1, -6), ZIndex = p.ZIndex })
	local cl = Instance.new("UICorner")
	cl.CornerRadius = UDim.new(0.3, 0)
	cl.Parent = l
	local sl = Instance.new("UIStroke")
	sl.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	sl.Thickness = 1
	sl.Color = BLANC
	sl.Transparency = 0.35
	sl.Parent = l
	-- texte « gravé » brun très foncé avec un fin liseré clair (comme le titre VIP du lobby, module TitreVIP)
	local t = S.texte(p, { Name = "Texte", Size = UDim2.fromScale(1, 1), Text = texte or "VIP", TextScaled = true, TextColor3 = Color3.fromRGB(56, 37, 12), ZIndex = p.ZIndex + 1 })
	t.AutoLocalize = false
	S.marge(t, 4, 8, 4, 8)
	S.contourTexte(t, 1, Color3.fromRGB(255, 246, 226), 0.45)
	if groupe then D.reflet(p, groupe, 3.2, 0.55, UDim.new(0.3, 0)) end
	return p
end

-- (2026-12-23) badge « VIP SEASON n » (image faite maison, C.BADGES_VIP[n]) ; pas encore d'image : un médaillon doré avec n
function D.badgeVIP(parent, n, props)
	local id = type(C.BADGES_VIP) == "table" and C.BADGES_VIP[n] or nil
	if id then
		local i = Instance.new("ImageLabel")
		i.Name = "BadgeVIP"
		i.BackgroundTransparency = 1
		i.ScaleType = Enum.ScaleType.Fit
		i.Image = type(id) == "number" and ("rbxassetid://" .. id) or id
		S.appliquer(i, props)
		i.Parent = parent
		return i
	end
	local f = cadreVide(parent, { Name = "BadgeVIP", BackgroundTransparency = 0, BackgroundColor3 = Color3.fromRGB(226, 192, 124) })
	S.appliquer(f, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0.5, 0)
	coin.Parent = f
	local t = S.texte(f, { Size = UDim2.fromScale(1, 1), Text = "S" .. tostring(n), TextScaled = true, TextColor3 = Color3.fromRGB(56, 37, 12), ZIndex = f.ZIndex + 1 })
	t.AutoLocalize = false
	S.marge(t, 6, 6, 6, 6)
	return f
end

-- trèfle à 4 feuilles (la LUCK) : image maison, ou 4 ronds verts
function D.trefle(parent, props)
	local img = D.img("trefle")
	local o
	if img then
		o = Instance.new("ImageLabel")
		o.Image = img
		o.BackgroundTransparency = 1
		o.ScaleType = Enum.ScaleType.Fit
		o.Size = UDim2.fromScale(1, 1)
	else
		o = Instance.new("Frame")
		o.BackgroundTransparency = 1
		o.Size = UDim2.fromScale(1, 1)
		for k = 0, 3 do
			local a = math.rad(45 + k * 90)
			local f = rond(cadreVide(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + math.cos(a) * 0.2, 0.5 - math.sin(a) * 0.2),
				Size = UDim2.fromScale(0.46, 0.46), BackgroundTransparency = 0, BackgroundColor3 = D.VERT_LUCK }))
			S.contour(f, 2, S.ENCRE, 0)
		end
		rond(cadreVide(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.14, 0.14), BackgroundTransparency = 0,
			BackgroundColor3 = Color3.fromRGB(22, 128, 62), ZIndex = 2 }))
	end
	o.Name = "Trefle"
	local a = Instance.new("UIAspectRatioConstraint")
	a.Parent = o
	S.appliquer(o, props)
	o.Parent = parent
	return o
end

-- 3 ronds de couleur qui se chevauchent (l'onglet COLORS) ; couleurs = { Color3, ... }
function D.pastilleCouleurs(parent, couleurs, props)
	local f = cadreVide(parent, { Name = "Couleurs", Size = UDim2.fromOffset(30, 30) })
	S.appliquer(f, props)
	local a = Instance.new("UIAspectRatioConstraint")
	a.Parent = f
	local pos = { { 0.34, 0.36 }, { 0.66, 0.36 }, { 0.5, 0.66 } }
	for i = 1, 3 do
		local c = couleurs[i] or couleurs[1] or D.OR
		local r = rond(cadreVide(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos[i][1], pos[i][2]), Size = UDim2.fromScale(0.56, 0.56),
			BackgroundTransparency = 0, BackgroundColor3 = c, ZIndex = (f.ZIndex or 1) + i }))
		S.contour(r, 1.5, S.ENCRE, 0)
	end
	return f
end

---------------------------------------------------------------------------
-- BANNIÈRE VEDETTE : plusieurs offres qui défilent (6,5 s), flèches et points, pause au survol
-- diapos = { { fond = { Color3, Color3 }, accent = Color3, construire = function(cadre) end }, ... }
-- Renvoie { cadre, aller = function(i) }
---------------------------------------------------------------------------
function D.banniere(parent, props, diapos, groupe)
	local cadre = cadreVide(parent, { Name = "Banniere", BackgroundTransparency = 0, BackgroundColor3 = D.FOND, ClipsDescendants = true })
	S.appliquer(cadre, props)
	S.arrondi(cadre, 18)
	local bord = Instance.new("UIStroke")
	bord.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	bord.Thickness = 2
	bord.Color = BLANC
	bord.Transparency = 0.1
	bord.Parent = cadre
	local gBord = Instance.new("UIGradient")
	gBord.Parent = bord
	local cadres = {}
	for i, d in ipairs(diapos) do
		local f = cadreVide(cadre, { Name = "Diapo_" .. i, Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(i == 1 and 0 or 1, 0), BackgroundTransparency = 0,
			BackgroundColor3 = BLANC, Visible = i == 1 })
		local g = Instance.new("UIGradient")
		g.Rotation = 20
		g.Color = degradeSeq(d.fond or { D.FOND, D.FOND:Lerp(NOIR, 0.3) })
		g.Parent = f
		local ok, err = pcall(d.construire, f)
		if not ok then warn("[LOBBY] boutique (bannière " .. i .. ") : " .. tostring(err)) end
		cadres[i] = f
	end
	D.reflet(cadre, groupe, 7, 0.22, 18)
	local n = #cadres
	local courant = 1
	local dernierChoix = -100
	local dessus = false
	local points = {}
	local function peindre()
		local d = diapos[courant]
		local a = (d and d.accent) or D.CHAMPAGNE
		gBord.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, a), ColorSequenceKeypoint.new(0.5, a:Lerp(BLANC, 0.5)), ColorSequenceKeypoint.new(1, a) })
		for i, p in ipairs(points) do
			local on = i == courant
			TweenService:Create(p.visuel, TweenInfo.new(0.2), { Size = UDim2.fromOffset(on and 26 or 10, 10), BackgroundTransparency = on and 0 or 0.45 }):Play()
		end
	end
	local enCours = false
	local voulu, sensVoulu = nil, 1 -- (2026-12-23) cliquer vite : la diapo demandée pendant un glissement, jouée juste après
	local function aller(i, sens)
		if n < 2 then return end
		i = ((i - 1) % n) + 1
		if enCours then
			voulu, sensVoulu = i, sens or 1
			return
		end
		if i == courant then return end
		enCours = true
		sens = sens or 1
		local avant, apres = cadres[courant], cadres[i]
		apres.Position = UDim2.fromScale(sens, 0)
		apres.Visible = true
		local ti = TweenInfo.new(0.45, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
		TweenService:Create(avant, ti, { Position = UDim2.fromScale(-sens, 0) }):Play()
		local tw = TweenService:Create(apres, ti, { Position = UDim2.fromScale(0, 0) })
		tw:Play()
		courant = i
		peindre()
		task.delay(0.47, function()
			if avant ~= cadres[courant] then avant.Visible = false end
			enCours = false
			local v = voulu
			voulu = nil
			if v and v ~= courant and cadre.Parent then aller(v, sensVoulu) end
		end)
	end
	-- flèches + points EN HAUT À DROITE (retour du pilote 2026-12-13 : en bas au centre, ils couvraient le 2e bouton de
	-- l'offre). Les boutons des diapos sont en bas à gauche et leur visuel commence sous cette rangée (BoutiquePages).
	if n > 1 then
		local tactile = S.tactile()
		local h = tactile and 40 or 34
		local nav = cadreVide(cadre, { Name = "Nav", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 10), Size = UDim2.fromOffset(0, h),
			AutomaticSize = Enum.AutomaticSize.X, ZIndex = 40 })
		local l = S.liste(nav, 4, true)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		local function fleche(txt, ordre, sens)
			local b = S.boutonRond(nav, txt, S.THEME.grisBouton, { Name = "Fleche", LayoutOrder = ordre, Size = UDim2.fromOffset(h, h), TextSize = 20, ZIndex = 41 })
			b.Activated:Connect(function()
				dernierChoix = os.clock()
				aller((voulu or courant) + sens, sens) -- (trois clics rapides = trois diapos plus loin)
			end)
		end
		fleche("<", 0, -1)
		for i = 1, n do
			local b = Instance.new("TextButton")
			b.Name = "Point_" .. i
			b.Text = ""
			b.AutoButtonColor = false
			b.BackgroundTransparency = 1
			b.Size = UDim2.fromOffset(30, h)
			b.LayoutOrder = i
			b.ZIndex = 41
			b.Parent = nav
			local v = rond(cadreVide(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(10, 10),
				BackgroundTransparency = 0.45, BackgroundColor3 = BLANC, ZIndex = 42 }))
			S.contour(v, 1.5, S.ENCRE, 0.3)
			b.Activated:Connect(function()
				dernierChoix = os.clock()
				aller(i, i > courant and 1 or -1)
			end)
			points[i] = { bouton = b, visuel = v }
		end
		fleche(">", n + 1, 1)
		cadre.MouseEnter:Connect(function() dessus = true end)
		cadre.MouseLeave:Connect(function() dessus = false end)
		-- défilement tout seul (pas pendant le survol, ni juste après un choix à la main)
		local prochain = nil
		D.animer(groupe, cadre, function(t)
			if not prochain then prochain = t + 6.5 end
			if dessus or os.clock() - dernierChoix < 9 then
				prochain = t + 6.5
				return
			end
			if t >= prochain then
				prochain = t + 6.5
				aller(courant + 1, 1)
			end
		end)
	end
	peindre()
	return { cadre = cadre, aller = function(i) aller(i, 1) end }
end

return D
