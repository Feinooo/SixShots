--[[
	SIX SHOTS — LOBBY v5 : LA BOUTIQUE QUI VIT (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-13, agent BOUTIQUE 3D
	La vitrine 3D de la boutique (FBX de blender/lobby/v5_boutique/, pan Boutique du lobby) n'a que l'architecture ; ICI
	on la fait vivre, chez ce joueur seulement, d'après SES marqueurs Marqueur_Boutique_* (et rien d'autre) :
	  - l'ÉCRAN du fond (Marqueur_Boutique_Ecran) : les VRAIES offres défilent (C.PRODUITS / C.CAISSES, prix en Robux de
	    ces tables, filtrées par Etat.produitVisible : rien d'aléatoire payant dans les pays restreints, rien de déjà
	    pris) : caisse de Noël, VIP, LUCK, couleurs à 10 Robux, pièces, caisses, Premium Pass, Starter Pack, 2X Coins.
	    Les nouveaux produits (type "luck", "couleur", cle "VIP") apparaissent tout seuls dès qu'ils sont dans
	    C.PRODUITS. Clic / doigt sur l'écran : ouvre la boutique au bon onglet (si Monde passe outils.ouvrir) ;
	  - la VEDETTE (Marqueur_Boutique_Vedette) : la meilleure offre (caisse de Noël, sinon une autre caisse, sinon une
	    couleur de revolver, sinon une pièce d'or) flotte et tourne dans l'anneau champagne (Anim_Boutique_Halo, qui
	    tourne en toupie autour de Marqueur_Pivot_Boutique_Halo), une colonne de lumière douce dessous ;
	  - les ÉTAGÈRES (Marqueur_Boutique_Etagere_G1/G2 = caisses, D1/D2 = revolvers aux couleurs à vendre ; s'il y en a
	    plus de 2, elles changent de place) : copies ancrées, sans collision, sans script ;
	  - un reflet qui passe sur le verre du garde-corps (Marqueur_Boutique_Balayage), des étincelles discrètes (5
	    émetteurs), la lumière de l'écran prend la couleur de l'offre.
	Tout s'arrête en match (attribut joueur EnArene) et reprend au retour ; rien ne bouge quand la caméra est loin.
	Interface (docs/lobby_v5/INTERFACES.md §5) : M.demarrer(lobby, outils), M.arreter().
	Textes en anglais simple (traduits par ClientTraduction : le SurfaceGui est dans PlayerGui).
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local M = {}
local joueur = Players.LocalPlayer

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local NOM_DOSSIER = "LobbyBoutique3DClient"
local NOM_GUI = "Boutique3D_Ecran"
local DUREE_DIAPO = 5.5          -- secondes par offre à l'écran
local DUREE_TRANSITION = 0.55
local PX_STUD = 56               -- finesse de l'écran (10 x 5,6 studs -> 560 x 315 px)
local DISTANCE_MAX = 170         -- au-delà (caméra), plus rien ne bouge
local DISTANCE_CLIC_ECRAN = 60    -- (studs) portée du clic sur l'écran (caméra -> écran)
local IMAGES_PAR_S = 30
local VITESSE_VEDETTE = 24       -- degrés par seconde
local FLOTTE_VEDETTE = 0.16      -- studs (haut / bas)
local VITESSE_HALO = 40          -- degrés par seconde (l'anneau tourne en toupie)
local BALANCE_ETAGERE = 16       -- degrés (va-et-vient des objets des étagères)
local PERIODE_BALAYAGE = 6.5     -- secondes entre deux reflets sur le verre
local PERIODE_ARMES = 9          -- secondes : les revolvers changent de place (s'il y en a plus de 2)
local PERIODE_CONTROLE = 2       -- secondes : on regarde si les offres ont changé (achat, modèle arrivé tard)

local OR = Color3.fromRGB(255, 196, 80)          -- couleur de repère de la BOUTIQUE (DA)
local CHAMPAGNE = Color3.fromRGB(236, 198, 120)
local LETTRES = Color3.fromRGB(238, 214, 170)
local BLANC = Color3.new(1, 1, 1)
local NUIT = Color3.fromRGB(14, 17, 30)
local GRIS_TEXTE = Color3.fromRGB(210, 216, 236)
local VERT_LUCK = Color3.fromRGB(70, 215, 105)
local ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds"

-- ordre des caisses (la plus désirable d'abord)
local ORDRE_CAISSES = { Noel = 1, Vault = 2, Bounty = 3, Outlaw = 4, Starter = 5 }
local RARETES_VITRINE = { LIMITED = true, SEASON1 = true, MYTHIC = true, LEGENDARY = true }

local function police(poids)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/Montserrat.json", poids, Enum.FontStyle.Normal)
	if ok and typeof(f) == "Font" then return f end
	return Font.fromEnum(Enum.Font.GothamBold)
end
local POLICE_TITRE = police(Enum.FontWeight.Bold)
local POLICE_TEXTE = police(Enum.FontWeight.SemiBold)

local E = nil -- l'état de la boutique en cours (nil = arrêtée)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function connecter(sig, f)
	local c = sig:Connect(f)
	table.insert(E.connexions, c)
	return c
end

local function auDoigt()
	local ok, doigt = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end)
	return ok and doigt == true
end

local function marqueur(nom)
	local m = E.lobby:FindFirstChild(nom, true)
	if m and m:IsA("BasePart") then
		E.vus[nom] = true
		return m
	end
	return nil
end

local function visible(cle)
	local ok, oui = pcall(E.Et.produitVisible, cle)
	return ok and oui == true
end

local function produit(cle)
	local P = E.C.PRODUIT
	return P and P[cle] or nil
end

local function image(nom)
	local ok, id = pcall(E.S.img, nom)
	if ok and type(id) == "string" and id ~= "" then return id end
	return nil
end

local function milliers(n)
	local s = tostring(math.floor(tonumber(n) or 0))
	local r = string.reverse((string.gsub(string.reverse(s), "(%d%d%d)", "%1,")))
	if string.sub(r, 1, 1) == "," then r = string.sub(r, 2) end
	return r
end

local function texteMult(m)
	m = tonumber(m) or 2
	if m % 1 == 0 then return string.format("%dX", m) end
	return string.format("%sX", tostring(m))
end

local function invisible(p)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.CastShadow = false
	p.Transparency = 1
	return p
end

---------------------------------------------------------------------------
-- LES OFFRES (toujours lues dans C.PRODUITS : les nouveaux produits arrivent tout seuls)
---------------------------------------------------------------------------
local function produitsDeType(typ)
	local liste = {}
	for _, p in ipairs(E.C.PRODUITS or {}) do
		if p.type == typ and type(p.cle) == "string" and visible(p.cle) then table.insert(liste, p) end
	end
	return liste
end

local function caissesVisibles()
	local liste = {}
	for _, p in ipairs(produitsDeType("caisse")) do
		if type(p.id) == "string" then table.insert(liste, p) end
	end
	table.sort(liste, function(a, b) return (ORDRE_CAISSES[a.id] or 9) < (ORDRE_CAISSES[b.id] or 9) end)
	return liste
end

local function couleursVisibles()
	local liste = {}
	for _, p in ipairs(produitsDeType("couleur")) do
		if type(p.objet) == "string" then table.insert(liste, p) end
	end
	return liste
end

-- les beaux skins qu'on peut gagner dans les caisses à vendre (pour les étagères, s'il n'y a pas de couleurs)
local function skinsDesCaisses(caisses)
	local C, Et = E.C, E.Et
	local indispo = nil
	if type(Et.indispo) == "function" then
		local ok, f = pcall(Et.indispo)
		if ok and type(f) == "function" then indispo = f end
	end
	local res, vus = {}, {}
	for _, p in ipairs(caisses) do
		local c = C.CAISSE and C.CAISSE[p.id]
		for _, id in ipairs((c and c.objets) or {}) do
			local o = C.OBJET[id]
			if o and not vus[id] and o.type == "sheriff" and o.source ~= "couleur" and RARETES_VITRINE[o.rarete]
				and not (indispo and indispo(id)) then
				local okI, installe = pcall(Et.installe, id)
				if okI and installe then
					vus[id] = true
					table.insert(res, { genre = "arme", id = id })
				end
			end
		end
	end
	return res
end

-- la liste des diapositives de l'écran (une « famille » d'offres par diapositive)
local function listeDiapos()
	local C, liste = E.C, {}
	local caisses = caissesVisibles()
	local noel, autres = nil, {}
	for _, p in ipairs(caisses) do
		if p.id == "Noel" then noel = p else table.insert(autres, p) end
	end
	if noel then table.insert(liste, { famille = "caisse", caisses = { noel }, tag = (C.NOEL and C.NOEL.MARQUE) or "LIMITED" }) end
	local vip = produit("VIP")
	if vip and visible("VIP") then
		table.insert(liste, { cle = "VIP", onglet = "offres", accent = CHAMPAGNE, tag = "NEW!", titre = vip.nom or "VIP",
			sous = "2X luck, 2X coins, 2X XP and a golden title!", prix = vip.robux, visuel = { genre = "vip" } })
	end
	local lucks = produitsDeType("luck")
	if #lucks > 0 then
		local tete = lucks[1]
		for _, p in ipairs(lucks) do
			if p.cle == "LUCK_1D" then tete = p end
		end
		local lignes = {}
		for _, p in ipairs(lucks) do
			if p ~= tete and #lignes < 3 then table.insert(lignes, { texte = p.nom, prix = p.robux }) end
		end
		table.insert(liste, { cle = tete.cle, onglet = "offres", accent = VERT_LUCK, tag = "NEW!", titre = tete.nom,
			sous = "Better odds for LEGENDARY and MYTHIC", prix = tete.robux, lignes = lignes,
			visuel = { genre = "luck", texte = texteMult(tete.mult) } })
	end
	local couleurs = couleursVisibles()
	if #couleurs > 0 then table.insert(liste, { famille = "couleur", couleurs = couleurs }) end
	local plusGros = nil
	for _, p in ipairs(produitsDeType("pieces")) do
		if not plusGros or (tonumber(p.n) or 0) > (tonumber(plusGros.n) or 0) then plusGros = p end
	end
	if plusGros then
		local rang = string.match(plusGros.cle, "(%d+)$")
		table.insert(liste, { cle = plusGros.cle, onglet = "pieces", accent = OR, tag = "BEST VALUE", titre = plusGros.nom,
			sous = string.format("%s COINS", milliers(plusGros.n)), prix = plusGros.robux,
			visuel = { genre = "image", image = image("pieces_" .. tostring(rang or 5)) or image("piece") } })
	end
	if #autres > 0 then table.insert(liste, { famille = "caisse", caisses = autres }) end
	local pp = produit("PASS_PREMIUM")
	if pp and visible("PASS_PREMIUM") then
		table.insert(liste, { cle = pp.cle, onglet = "passe", accent = Color3.fromRGB(60, 220, 255), titre = pp.nom,
			sous = "All Premium rewards", prix = pp.robux, visuel = { genre = "image", image = image("passe_premium") } })
	end
	local sp = produit("STARTER_PACK")
	if sp and visible("STARTER_PACK") then
		table.insert(liste, { cle = sp.cle, onglet = "offres", accent = Color3.fromRGB(80, 230, 120), tag = "ONE TIME ONLY",
			titre = sp.nom, sous = "The best way to start!", prix = sp.robux, visuel = { genre = "image", image = image("starter_pack") } })
	end
	local x2 = produit("X2_COINS")
	if x2 and visible("X2_COINS") then
		table.insert(liste, { cle = x2.cle, onglet = "offres", accent = OR, titre = x2.nom,
			sous = "Win double coins in every match. Forever!", prix = x2.robux, visuel = { genre = "image", image = image("x2_pieces") } })
	end
	return liste
end

-- une famille qui tourne (plusieurs caisses, plusieurs couleurs) -> l'offre précise à montrer cette fois-ci
local function resoudre(d)
	local C = E.C
	if d.famille == "caisse" then
		d.i = ((d.i or 0) % #d.caisses) + 1
		local p = d.caisses[d.i]
		local c = (C.CAISSE and C.CAISSE[p.id]) or {}
		return { cle = p.cle, onglet = "caisses", accent = c.couleur or OR, tag = d.tag, titre = c.nom or p.nom,
			sous = c.accroche, prix = p.robux, visuel = { genre = "image", image = image("caisse_" .. p.id) } }
	elseif d.famille == "couleur" then
		d.i = ((d.i or 0) % #d.couleurs) + 1
		local p = d.couleurs[d.i]
		local o = C.OBJET[p.objet] or {}
		local sous = "Yours forever"
		local base = type(C.baseDe) == "function" and C.baseDe(p.objet) or nil
		if base and not C.possedeBase(E.Et.possede, o) then
			local ob = C.OBJET[base]
			sous = string.format("Get %s first", (ob and ob.nom) or base)
		end
		local teinte = typeof(o.teinte) == "Color3" and o.teinte or OR
		return { cle = p.cle, onglet = "skins", accent = teinte, tag = "NEW!", titre = p.nom or o.nom, sous = sous,
			prix = p.robux, visuel = { genre = "arme", id = p.objet } }
	end
	return d
end

---------------------------------------------------------------------------
-- L'ÉCRAN : une page par offre
---------------------------------------------------------------------------
local function texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = BLANC
	t.FontFace = POLICE_TEXTE
	t.TextScaled = true
	t.TextWrapped = true
	t.TextXAlignment = Enum.TextXAlignment.Left
	for k, v in pairs(props) do t[k] = v end
	t.Parent = parent
	return t
end

local function arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = r or UDim.new(0, 8)
	c.Parent = o
end

local function tailleMax(o, n)
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = n
	c.Parent = o
end

local function degrade(o, couleurs, rotation)
	local g = Instance.new("UIGradient")
	local pts = {}
	for i, c in ipairs(couleurs) do table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #couleurs - 1), c)) end
	g.Color = ColorSequence.new(pts)
	g.Rotation = rotation or 90
	g.Parent = o
	return g
end

local function cadre(parent, pos, taille, couleur, transp)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = pos
	f.Size = taille
	f.BackgroundColor3 = couleur or BLANC
	f.BackgroundTransparency = transp or 0
	f.BorderSizePixel = 0
	f.Parent = parent
	return f
end

-- dessins de secours (et visuels du VIP / de la LUCK, sans image envoyée)
local function dessinPiece(zone)
	local d = cadre(zone, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.62, 0.62))
	arrondi(d, UDim.new(1, 0))
	degrade(d, { Color3.fromRGB(255, 232, 140), Color3.fromRGB(214, 150, 40) }, 45)
	local s = Instance.new("UIStroke")
	s.Color = Color3.fromRGB(255, 240, 190)
	s.Thickness = 3
	s.Parent = d
	local i = cadre(d, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.66, 0.66), Color3.fromRGB(236, 176, 60))
	arrondi(i, UDim.new(1, 0))
end

local function dessinVIP(zone)
	local p = cadre(zone, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.9, 0.42))
	arrondi(p, UDim.new(0.22, 0))
	degrade(p, { Color3.fromRGB(255, 240, 196), Color3.fromRGB(236, 198, 120), Color3.fromRGB(168, 124, 58) }, 90)
	local s = Instance.new("UIStroke")
	s.Color = Color3.fromRGB(255, 246, 220)
	s.Thickness = 3
	s.Parent = p
	local t = texte(p, { Size = UDim2.fromScale(0.9, 0.8), Position = UDim2.fromScale(0.05, 0.1), Text = "VIP",
		TextXAlignment = Enum.TextXAlignment.Center, FontFace = POLICE_TITRE, TextColor3 = Color3.fromRGB(58, 40, 14) })
	tailleMax(t, 90)
end

local function dessinTrefle(zone, mult)
	local z = cadre(zone, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.86, 0.86), BLANC, 1)
	local tige = cadre(z, UDim2.fromScale(0.62, 0.76), UDim2.fromScale(0.07, 0.36), Color3.fromRGB(40, 150, 70))
	tige.Rotation = -28
	arrondi(tige, UDim.new(1, 0))
	for _, d in ipairs({ { 0.32, 0.32 }, { 0.68, 0.32 }, { 0.32, 0.68 }, { 0.68, 0.68 } }) do
		local f = cadre(z, UDim2.fromScale(d[1], d[2]), UDim2.fromScale(0.44, 0.44))
		arrondi(f, UDim.new(1, 0))
		degrade(f, { Color3.fromRGB(120, 235, 140), Color3.fromRGB(30, 150, 70) }, 60)
	end
	local t = texte(z, { Size = UDim2.fromScale(0.7, 0.36), Position = UDim2.fromScale(0.15, 0.32), Text = mult,
		TextXAlignment = Enum.TextXAlignment.Center, FontFace = POLICE_TITRE })
	tailleMax(t, 80)
	local s = Instance.new("UIStroke")
	s.Color = Color3.fromRGB(10, 70, 30)
	s.Thickness = 3
	s.Parent = t
end

local function visuel(zone, v, accent)
	local halo = cadre(zone, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.96, 0.96), accent, 0.82)
	arrondi(halo, UDim.new(1, 0))
	local s = Instance.new("UIStroke")
	s.Color = accent
	s.Transparency = 0.45
	s.Thickness = 2
	s.Parent = halo
	if v.genre == "image" and v.image then
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency = 1
		im.Size = UDim2.fromScale(1, 1)
		im.Image = v.image
		im.ScaleType = Enum.ScaleType.Fit
		im.Parent = zone
	elseif v.genre == "arme" then
		local vp = Instance.new("ViewportFrame")
		vp.BackgroundTransparency = 1
		vp.Size = UDim2.fromScale(1.15, 1.15)
		vp.Position = UDim2.fromScale(-0.075, -0.075)
		vp.Parent = zone
		local o = E.C.OBJET[v.id]
		local ok, etat = pcall(E.S.apercuArme, vp, o and o.type == "couteau" and "Knife" or "Sheriff", v.id, { recul = 1.05 })
		if ok and type(etat) == "table" and type(etat.placer) == "function" then return etat end
	elseif v.genre == "vip" then
		dessinVIP(zone)
	elseif v.genre == "luck" then
		dessinTrefle(zone, v.texte or "2X")
	else
		dessinPiece(zone)
	end
	return nil
end

local function creerPage(d)
	local page = Instance.new("Frame")
	page.Name = "Page"
	page.BackgroundTransparency = 1
	page.Size = UDim2.fromScale(1, 1)
	local zone = Instance.new("Frame")
	zone.BackgroundTransparency = 1
	zone.AnchorPoint = Vector2.new(0.5, 0.5)
	zone.Position = UDim2.fromScale(0.26, 0.5)
	zone.Size = UDim2.fromScale(0.42, 0.78)
	local ar = Instance.new("UIAspectRatioConstraint")
	ar.AspectRatio = 1
	ar.Parent = zone
	zone.Parent = page
	local rotation = visuel(zone, d.visuel or {}, d.accent or OR)

	local col = Instance.new("Frame")
	col.BackgroundTransparency = 1
	col.Position = UDim2.fromScale(0.52, 0.1)
	col.Size = UDim2.fromScale(0.44, 0.76)
	col.Parent = page
	local lst = Instance.new("UIListLayout")
	lst.FillDirection = Enum.FillDirection.Vertical
	lst.VerticalAlignment = Enum.VerticalAlignment.Center
	lst.SortOrder = Enum.SortOrder.LayoutOrder
	lst.Padding = UDim.new(0.035, 0)
	lst.Parent = col
	if d.tag then
		local pil = Instance.new("Frame")
		pil.LayoutOrder = 1
		pil.BackgroundColor3 = d.accent or OR
		pil.Size = UDim2.new(0, 0, 0.1, 0)
		pil.AutomaticSize = Enum.AutomaticSize.X
		arrondi(pil, UDim.new(1, 0))
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 9), UDim.new(0, 9)
		pad.Parent = pil
		pil.Parent = col
		texte(pil, { Size = UDim2.fromScale(0, 1), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false, TextSize = 14,
			TextWrapped = false, Text = d.tag, FontFace = POLICE_TITRE, TextColor3 = Color3.fromRGB(24, 20, 14) })
	end
	local t = texte(col, { LayoutOrder = 2, Size = UDim2.fromScale(1, 0.25), Text = d.titre or "", FontFace = POLICE_TITRE })
	tailleMax(t, 40)
	if d.sous then
		local s = texte(col, { LayoutOrder = 3, Size = UDim2.fromScale(1, 0.13), Text = d.sous, TextColor3 = GRIS_TEXTE })
		tailleMax(s, 19)
	end
	for i, l in ipairs(d.lignes or {}) do
		local r = Instance.new("Frame")
		r.LayoutOrder = 3 + i
		r.BackgroundTransparency = 1
		r.Size = UDim2.fromScale(1, 0.09)
		r.Parent = col
		local a = texte(r, { Size = UDim2.fromScale(0.68, 1), Text = l.texte or "", TextColor3 = GRIS_TEXTE })
		tailleMax(a, 15)
		local b = texte(r, { Size = UDim2.fromScale(0.3, 1), Position = UDim2.fromScale(0.7, 0), Text = string.format("R$ %d", l.prix or 0),
			TextXAlignment = Enum.TextXAlignment.Right, FontFace = POLICE_TITRE, TextColor3 = OR })
		tailleMax(b, 15)
	end
	if d.prix then
		local chip = Instance.new("Frame")
		chip.LayoutOrder = 10
		chip.BackgroundColor3 = BLANC
		chip.Size = UDim2.fromScale(0.44, 0.15)
		arrondi(chip, UDim.new(0.3, 0))
		degrade(chip, { Color3.fromRGB(255, 226, 130), OR, Color3.fromRGB(226, 150, 40) }, 90)
		chip.Parent = col
		local p = texte(chip, { Size = UDim2.fromScale(0.9, 0.78), Position = UDim2.fromScale(0.05, 0.11), Text = string.format("R$ %d", d.prix),
			TextXAlignment = Enum.TextXAlignment.Center, FontFace = POLICE_TITRE, TextColor3 = Color3.fromRGB(40, 28, 6) })
		tailleMax(p, 24)
	end
	return page, rotation
end

local function majPoints()
	local ec = E.ecran
	for _, c in ipairs(ec.points:GetChildren()) do
		if c:IsA("Frame") then c:Destroy() end
	end
	local n = #E.liste
	if n < 2 then return end
	for i = 1, n do
		local p = Instance.new("Frame")
		p.LayoutOrder = i
		p.BorderSizePixel = 0
		local actif = i == E.index
		p.Size = UDim2.new(0, actif and 26 or 10, 1, 0)
		p.BackgroundColor3 = actif and OR or Color3.fromRGB(120, 130, 160)
		p.BackgroundTransparency = actif and 0 or 0.3
		arrondi(p, UDim.new(1, 0))
		p.Parent = ec.points
	end
end

local function suivante()
	local ec = E.ecran
	if not ec then return end
	if E.sale or not E.liste or #E.liste == 0 then
		E.liste = listeDiapos()
		E.sale = false
	end
	E.prochaineDiapo = os.clock() + DUREE_DIAPO
	if #E.liste == 0 then return end
	E.index = (E.index % #E.liste) + 1
	local d = resoudre(E.liste[E.index])
	E.diapo = d
	local page, rotation = creerPage(d)
	page.Position = UDim2.fromScale(1, 0)
	page.Parent = ec.pages
	local info = TweenInfo.new(DUREE_TRANSITION, Enum.EasingStyle.Quint, Enum.EasingDirection.Out)
	TweenService:Create(page, info, { Position = UDim2.fromScale(0, 0) }):Play()
	local ancienne = ec.page
	if ancienne then
		local tw = TweenService:Create(ancienne, info, { Position = UDim2.fromScale(-1, 0) })
		tw.Completed:Connect(function() ancienne:Destroy() end)
		tw:Play()
	end
	ec.page, ec.rotation = page, rotation
	local accent = d.accent or OR
	ec.grad.Color = ColorSequence.new(accent:Lerp(NUIT, 0.7), NUIT)
	ec.filet.BackgroundColor3 = accent
	ec.reflet0 = os.clock() + 0.35
	if E.lumEcran then
		TweenService:Create(E.lumEcran.l, TweenInfo.new(0.6), { Color = accent:Lerp(BLANC, 0.35) }):Play()
	end
	majPoints()
end

local function construireEcran()
	local mk = marqueur("Marqueur_Boutique_Ecran")
	if not mk then return end
	local gui = Instance.new("SurfaceGui")
	gui.Name = NOM_GUI
	gui.ResetOnSpawn = false
	gui.Face = Enum.NormalId.Front
	gui.Adornee = mk
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = PX_STUD
	gui.LightInfluence = 0
	gui.Brightness = 1.05 -- (2026-12-23) 1.4 -> 1.05, lobby moins éblouissant
	gui.MaxDistance = 260
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.ClipsDescendants = true
	local fond = Instance.new("Frame")
	fond.Size = UDim2.fromScale(1, 1)
	fond.BackgroundColor3 = BLANC
	fond.BorderSizePixel = 0
	fond.Parent = gui
	local grad = degrade(fond, { NUIT, NUIT }, 25)
	local filet = Instance.new("Frame")
	filet.Size = UDim2.new(1, 0, 0, 4)
	filet.BorderSizePixel = 0
	filet.BackgroundColor3 = OR
	filet.ZIndex = 3
	filet.Parent = gui
	local pages = Instance.new("Frame")
	pages.BackgroundTransparency = 1
	pages.Size = UDim2.fromScale(1, 1)
	pages.ClipsDescendants = true
	pages.ZIndex = 2
	pages.Parent = gui
	local reflet = cadre(gui, UDim2.fromScale(-0.5, 0.5), UDim2.fromScale(0.22, 1.7), BLANC, 0)
	reflet.Rotation = 18
	reflet.ZIndex = 4
	local tr = Instance.new("UIGradient")
	tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.86), NumberSequenceKeypoint.new(1, 1) })
	tr.Parent = reflet
	local points = Instance.new("Frame")
	points.BackgroundTransparency = 1
	points.AnchorPoint = Vector2.new(0.5, 0.5)
	points.Position = UDim2.fromScale(0.5, 0.93)
	points.Size = UDim2.new(0, 0, 0.028, 0)
	points.AutomaticSize = Enum.AutomaticSize.X
	points.ZIndex = 5
	points.Parent = gui
	local lp = Instance.new("UIListLayout")
	lp.FillDirection = Enum.FillDirection.Horizontal
	lp.SortOrder = Enum.SortOrder.LayoutOrder
	lp.Padding = UDim.new(0, 6)
	lp.Parent = points
	-- clic / doigt : la boutique s'ouvre au bon onglet (seulement si Monde nous donne de quoi l'ouvrir)
	-- (INSTALLATION 2026-12-18, vérifié en Play) un bouton DANS la SurfaceGui ne reçoit jamais le clic : le marqueur
	-- n'est pas « visable » (CanQuery = false) et la vitre invisible de la boutique (collision, donc toujours visable)
	-- arrête le rayon. On teste donc nous-mêmes le rayon caméra -> plan de l'écran ; seul un clic / toucher franc
	-- compte (pas un glissé de caméra), jamais un clic déjà pris par un menu.
	local ouvrir = E.outils and E.outils.ouvrir
	if type(ouvrir) == "function" then
		local monE = E
		local appuis = {}
		local function surEcran(pos)
			local cam = workspace.CurrentCamera
			if not (cam and mk.Parent) then return false end
			local r = cam:ScreenPointToRay(pos.X, pos.Y)
			local cf = mk.CFrame
			local n = cf.LookVector -- la face Front (celle de la SurfaceGui)
			local den = r.Direction:Dot(n)
			if den > -0.05 then return false end -- écran vu de dos ou par la tranche
			local d = (cf.Position - r.Origin):Dot(n) / den
			if d <= 0 or d > DISTANCE_CLIC_ECRAN then return false end
			local p = cf:PointToObjectSpace(r.Origin + r.Direction * d)
			if not (math.abs(p.X) <= mk.Size.X / 2 and math.abs(p.Y) <= mk.Size.Y / 2) then return false end
			-- rien de VISIBLE entre la caméra et l'écran (les vitres invisibles et le verre très clair ne comptent pas)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			local ignores = { mk }
			if joueur.Character then table.insert(ignores, joueur.Character) end
			local origine, reste = r.Origin, d - 0.3
			for _ = 1, 6 do
				params.FilterDescendantsInstances = ignores
				local h = workspace:Raycast(origine, r.Direction * reste, params)
				if not h then return true end
				local inst = h.Instance
				if inst.Transparency < 0.9 and inst.LocalTransparencyModifier < 0.9 then return false end
				table.insert(ignores, inst)
				local fait = (h.Position - origine).Magnitude
				origine, reste = h.Position, reste - fait
				if reste <= 0 then return true end
			end
			return false
		end
		local function cle(input)
			return input.UserInputType == Enum.UserInputType.Touch and input or "souris"
		end
		connecter(UserInputService.InputBegan, function(input, traite)
			local ty = input.UserInputType
			if ty ~= Enum.UserInputType.MouseButton1 and ty ~= Enum.UserInputType.Touch then return end
			if traite then
				appuis[cle(input)] = nil
				return
			end
			appuis[cle(input)] = { p = input.Position, t = os.clock() }
		end)
		connecter(UserInputService.InputEnded, function(input)
			local ty = input.UserInputType
			if ty ~= Enum.UserInputType.MouseButton1 and ty ~= Enum.UserInputType.Touch then return end
			local a = appuis[cle(input)]
			appuis[cle(input)] = nil
			if not a or E ~= monE or not E.actif then return end
			if os.clock() - a.t > 0.45 or (input.Position - a.p).Magnitude > 14 then return end
			if not surEcran(input.Position) then return end
			local onglet = (E.diapo and E.diapo.onglet) or "offres"
			local ok, err = pcall(ouvrir, "boutique", { onglet = onglet })
			if not ok then warn("[LOBBY] boutique 3D (ouvrir) : " .. tostring(err)) end
		end)
	end
	local l = mk:FindFirstChildWhichIsA("SurfaceLight")
	if l then E.lumEcran = { l = l, couleur0 = l.Color } end
	gui.Enabled = E.actif
	gui.Parent = joueur:WaitForChild("PlayerGui")
	E.ecran = { gui = gui, grad = grad, filet = filet, pages = pages, reflet = reflet, points = points, reflet0 = 0 }
	E.index, E.liste, E.sale = 0, nil, true
	suivante()
end

---------------------------------------------------------------------------
-- LA VEDETTE ET LES ÉTAGÈRES : de vraies caisses, de vrais revolvers (copies ancrées, sans collision, sans script)
---------------------------------------------------------------------------
local function sourceCaisse(id)
	local d = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	return d and d:FindFirstChild(id) or nil
end

-- (2026-12-31) la couleur d'un couteau ou un camouflage du Classic : un couteau sur l'étagère
local function genreDe(id)
	local o = E.C.OBJET[id]
	return o and o.type == "couteau" and "Knife" or "Sheriff"
end
local function sourceArme(id)
	local ok, src = pcall(E.S.modeleArme, genreDe(id), id)
	if ok and typeof(src) == "Instance" then return src end
	local d = ReplicatedStorage:FindFirstChild("ArenaModeles")
	return d and d:FindFirstChild(genreDe(id) .. "_" .. tostring(id)) or nil
end

local function copieCaisse(src)
	if not src:IsA("Model") then return nil end
	local m = src:Clone()
	m.PrimaryPart = nil
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			if string.sub(p.Name, 1, 8) == "Marqueur" then p.Transparency = 1 end
		elseif p:IsA("LuaSourceContainer") or p:IsA("JointInstance") or p:IsA("WeldConstraint") or p:IsA("ProximityPrompt")
			or p:IsA("ClickDetector") or p:IsA("Sound") then
			p:Destroy()
		end
	end
	local cf = m:GetBoundingBox()
	m.WorldPivot = CFrame.new(cf.Position) * m:GetPivot().Rotation
	return m
end

-- même repère que les aperçus de l'inventaire : canon vers la droite (Handle.LookVector), dessus en haut
local function copieArme(src)
	local m = Instance.new("Model")
	m.Name = "Arme"
	local plusGrande, vol = nil, 0
	for _, p in ipairs(src:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal") or ch:IsA("Texture")) then ch:Destroy() end
			end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
			c.Parent = m
			local v = c.Size.X * c.Size.Y * c.Size.Z
			if v > vol then plusGrande, vol = c, v end
		end
	end
	if not plusGrande then
		m:Destroy()
		return nil
	end
	local ref = src:FindFirstChild("Handle")
	local cf = (ref and ref:IsA("BasePart")) and ref.CFrame or plusGrande.CFrame
	m.WorldPivot = cf
	local boite = m:GetBoundingBox()
	m.WorldPivot = CFrame.fromMatrix(boite.Position, cf.LookVector, cf.UpVector)
	return m
end

-- une grosse pièce d'or (la vedette quand rien d'autre n'est à vendre ici)
local function copiePiece()
	local m = Instance.new("Model")
	m.Name = "Piece"
	for _, d in ipairs({ { 0.36, 2.6, Color3.fromRGB(236, 170, 50) }, { 0.42, 2.0, Color3.fromRGB(255, 208, 96) } }) do
		local p = Instance.new("Part")
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(d[1], d[2], d[2])
		p.Material = Enum.Material.Metal
		p.Color = d[3]
		p.Reflectance = 0.08
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.CFrame = CFrame.Angles(0, math.pi / 2, 0)
		p.Parent = m
	end
	m.WorldPivot = CFrame.new()
	return m
end

-- met le modèle à l'échelle de la place (tourne = il tourne sur lui-même : on tient compte de sa diagonale)
local function ajuster(m, limX, limY, limZ, tourne)
	local _, t = m:GetBoundingBox()
	local k
	if tourne then
		k = math.min(limX / math.max(0.01, math.sqrt(t.X * t.X + t.Z * t.Z)), limY / math.max(0.01, t.Y))
	else
		k = math.min(limX / math.max(0.01, t.X), limY / math.max(0.01, t.Y), limZ / math.max(0.01, t.Z))
	end
	if math.abs(k - 1) > 0.01 then m:ScaleTo(m:GetScale() * k) end
	local _, t2 = m:GetBoundingBox()
	return t2
end

local function fabriquer(voulu, s)
	local m
	if voulu.genre == "caisse" then
		local src = sourceCaisse(voulu.id)
		m = src and copieCaisse(src)
	elseif voulu.genre == "arme" then
		local src = sourceArme(voulu.id)
		m = src and copieArme(src)
	else
		m = copiePiece()
	end
	if not m then return nil end
	local mk = s.mk
	if s.nom == "Vedette" then
		local limX = mk.Size.X
		if E.halo and E.halo.taille then limX = math.max(limX, math.min(E.halo.taille.X, E.halo.taille.Z) - 0.5) end
		s.taille = ajuster(m, limX, mk.Size.Y * 1.05, mk.Size.Z, true)
	else
		s.taille = ajuster(m, mk.Size.X * 0.92, mk.Size.Y * 0.92, mk.Size.Z * 0.95, false)
	end
	return m
end

-- ce qui doit être exposé maintenant (d'après ce qui est à vendre à ce joueur)
local function choix()
	local caisses = caissesVisibles()
	local couleurs = couleursVisibles()
	local res = {}
	if caisses[1] then
		res.Vedette = { genre = "caisse", id = caisses[1].id }
	elseif couleurs[1] then
		res.Vedette = { genre = "arme", id = couleurs[1].objet }
	else
		res.Vedette = { genre = "piece" }
	end
	local pileG, pileD = {}, {}
	for i = 2, #caisses do table.insert(pileG, { genre = "caisse", id = caisses[i].id }) end
	for _, p in ipairs(couleurs) do
		if not (res.Vedette.genre == "arme" and res.Vedette.id == p.objet) then table.insert(pileD, { genre = "arme", id = p.objet }) end
	end
	if #pileD == 0 then pileD = skinsDesCaisses(caisses) end
	while #pileG < 2 and #pileD > 2 do table.insert(pileG, table.remove(pileD)) end
	res.G1, res.G2 = pileG[1], pileG[2]
	local n = #pileD
	if n > 2 then
		local o = math.floor(os.clock() / PERIODE_ARMES) % n
		res.D1, res.D2 = pileD[o + 1], pileD[(o + 1) % n + 1]
	else
		res.D1, res.D2 = pileD[1], pileD[2]
	end
	return res
end

local Pret = require(ReplicatedStorage:WaitForChild("PretChargement")) -- (2026-12-23, textures_v7) textures d'avance

local function majObjets()
	local voulus = choix()
	for nom, s in pairs(E.slots) do
		local v = voulus[nom]
		local cle = v and (v.genre .. ":" .. tostring(v.id)) or ""
		-- (2026-12-23, textures_v7) texture pas encore là, ou refusée par Roblox : l'arme d'avant reste sur l'étagère
		local attend = s.modele ~= nil and s.cle ~= cle and v ~= nil and v.genre == "arme" and not Pret.pret(genreDe(v.id), v.id)
		if attend then Pret.demander(genreDe(v.id), v.id, 3) end
		if s.cle ~= cle and not attend then
			local m = v and fabriquer(v, s) or nil
			if not v or m then -- (modèle pas encore chargé : on garde l'ancien, on réessaie au prochain contrôle)
				if s.modele then s.modele:Destroy() end
				s.modele, s.cle, s.genre = m, cle, v and v.genre or nil
				if m then
					m.Parent = E.dossier
					if s.eclat then s.eclat:Emit(8) end
				end
			end
		end
	end
end

local function poser(s, t)
	local m, mk = s.modele, s.mk
	if not m then return end
	local cf
	if s.nom == "Vedette" then
		cf = mk.CFrame * CFrame.new(0, math.sin(t * 1.4) * FLOTTE_VEDETTE, 0) * CFrame.Angles(0, math.rad((t * VITESSE_VEDETTE) % 360), 0)
	elseif s.genre == "caisse" then
		local cote = mk:GetAttribute("Cote") == "D" and -1 or 1
		local y = -mk.Size.Y / 2 + (s.taille and s.taille.Y or 0) / 2 + 0.03
		cf = mk.CFrame * CFrame.new(0, y, 0) * CFrame.Angles(0, math.rad(cote * 12 + BALANCE_ETAGERE * math.sin(t * 0.5 + s.phase)), 0)
	else
		cf = mk.CFrame * CFrame.new(0, math.sin(t * 1.1 + s.phase) * 0.08, 0)
			* CFrame.Angles(0, math.pi + math.rad(BALANCE_ETAGERE * math.sin(t * 0.45 + s.phase)), 0)
	end
	m:PivotTo(cf)
end

---------------------------------------------------------------------------
-- LA LUMIÈRE QUI VIT : anneau en toupie, colonne de lumière, étincelles, reflet sur le verre
---------------------------------------------------------------------------
local function emetteur(parent, rate, props)
	local e = Instance.new("ParticleEmitter")
	e.Texture = ETINCELLE
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Rate = rate * (E.leger and 0.5 or 1)
	e.Lifetime = NumberRange.new(0.7, 1.3)
	e.Speed = NumberRange.new(0)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.35, 0.32), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(BLANC, Color3.fromRGB(255, 220, 140))
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-90, 90)
	for k, v in pairs(props or {}) do e[k] = v end
	e.Parent = parent
	return e
end

local function ancre(nom, cf, taille)
	local p = invisible(Instance.new("Part"))
	p.Name = nom
	p.Size = taille
	p.CFrame = cf
	p.Parent = E.dossier
	return p
end

local function construireLumieres()
	-- l'anneau de la vedette (pièce du FBX) : il tourne en toupie autour de son pivot
	local halo = E.lobby:FindFirstChild("Anim_Boutique_Halo", true)
	local piv = marqueur("Marqueur_Pivot_Boutique_Halo")
	if halo and piv and (halo:IsA("BasePart") or halo:IsA("Model")) then
		E.vus.Anim_Boutique_Halo = true
		local estPart = halo:IsA("BasePart")
		local cf0 = estPart and halo.CFrame or halo:GetPivot()
		local taille = estPart and halo.Size or select(2, halo:GetBoundingBox())
		E.halo = { inst = halo, estPart = estPart, cf0 = cf0, P = piv.Position, taille = taille }
	end
	local ved = marqueur("Marqueur_Boutique_Vedette")
	if ved then
		E.centre = ved.Position
		-- colonne de lumière douce du dessus du socle jusqu'à la vedette
		local bas = ved.CFrame * CFrame.new(0, -ved.Size.Y / 2 - 0.15, 0)
		local p = ancre("Colonne", bas, Vector3.new(0.2, 0.2, 0.2))
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a1.Position = Vector3.new(0, ved.Size.Y * 0.95, 0)
		a0.Parent, a1.Parent = p, p
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.FaceCamera = true
		b.Width0, b.Width1 = 2.6, 3.2
		b.LightEmission = 1
		b.LightInfluence = 0
		b.Color = ColorSequence.new(OR)
		b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.62), NumberSequenceKeypoint.new(1, 1) })
		b.Segments = 1
		b.Parent = p
		E.colonne = b
		-- étincelles autour de la vedette, poussières de lumière qui montent du socle
		local zv = ancre("Etincelles_Vedette", ved.CFrame, ved.Size)
		emetteur(zv, 5, { Acceleration = Vector3.new(0, 0.5, 0), Lifetime = NumberRange.new(1, 1.6) })
		local zs = ancre("Poussieres_Socle", bas, Vector3.new(ved.Size.X, 0.2, ved.Size.Z))
		emetteur(zs, 3, { Speed = NumberRange.new(1.2, 2.2), EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(1.8, 2.6),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.16), NumberSequenceKeypoint.new(1, 0) }),
			Color = ColorSequence.new(CHAMPAGNE) })
		-- scintillements le long du haut du portail
		local sol = marqueur("Marqueur_Boutique_Sol")
		if sol then
			local zl = ancre("Scintillements_Portail", CFrame.new(sol.Position) * ved.CFrame.Rotation, Vector3.new(18, 0.2, 0.2))
			emetteur(zl, 1.5, { Lifetime = NumberRange.new(0.5, 0.9) })
		end
	end
	-- reflets sur les étagères (un par côté ; ils éclatent aussi quand un objet change)
	for _, cote in ipairs({ "G", "D" }) do
		local a, b = marqueur("Marqueur_Boutique_Etagere_" .. cote .. "1"), marqueur("Marqueur_Boutique_Etagere_" .. cote .. "2")
		if a and b then
			local h = (b.Position - a.Position).Magnitude + a.Size.Y
			local z = ancre("Reflets_" .. cote, CFrame.new((a.Position + b.Position) / 2) * a.CFrame.Rotation, Vector3.new(a.Size.X, h, a.Size.Z))
			local e = emetteur(z, 1.2)
			for _, s in pairs(E.slots) do
				if s.cote == cote then s.eclat = e end
			end
		end
	end
	-- reflet qui passe sur le verre du garde-corps
	local bal = marqueur("Marqueur_Boutique_Balayage")
	if bal then
		local p = Instance.new("Part")
		p.Name = "Reflet_Verre"
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.CastShadow = false
		p.Material = Enum.Material.Neon
		p.Color = BLANC
		p.Transparency = 1
		p.Size = Vector3.new(0.45, bal.Size.Y * 1.08, 0.04)
		p.CFrame = bal.CFrame
		p.Parent = E.dossier
		E.balayage = { mk = bal, part = p, prochain = os.clock() + 2 }
	end
end

local function construireSlots()
	E.slots = {}
	local ved = marqueur("Marqueur_Boutique_Vedette")
	if ved then E.slots.Vedette = { nom = "Vedette", mk = ved, phase = 0 } end
	for i, nom in ipairs({ "G1", "G2", "D1", "D2" }) do
		local mk = marqueur("Marqueur_Boutique_Etagere_" .. nom)
		if mk then E.slots[nom] = { nom = nom, mk = mk, phase = i * 1.7, cote = string.sub(nom, 1, 1) } end
	end
end

---------------------------------------------------------------------------
-- À CHAQUE IMAGE (au plus 30 fois par seconde, seulement près de la boutique)
---------------------------------------------------------------------------
local function chaqueImage(dt)
	E.acc += dt
	if E.acc < 1 / IMAGES_PAR_S then return end
	E.acc = 0
	local t = os.clock()
	local cam = workspace.CurrentCamera
	if cam and E.centre and (cam.CFrame.Position - E.centre).Magnitude > DISTANCE_MAX then return end
	if t >= E.prochainControle then
		E.prochainControle = t + PERIODE_CONTROLE
		majObjets()
	end
	local ec = E.ecran
	if ec then
		if t >= E.prochaineDiapo then suivante() end
		local k = (t - ec.reflet0) / 0.9
		ec.reflet.Position = UDim2.fromScale((k >= 0 and k <= 1) and (-0.4 + 1.8 * k) or -0.6, 0.5)
		if ec.rotation then pcall(ec.rotation.placer, (t * 40) % 360) end
	end
	for _, s in pairs(E.slots) do poser(s, t) end
	local h = E.halo
	if h and h.inst.Parent then
		local cf = CFrame.new(h.P) * CFrame.Angles(0, math.rad((t * VITESSE_HALO) % 360), 0) * CFrame.new(-h.P) * h.cf0
		if h.estPart then h.inst.CFrame = cf else h.inst:PivotTo(cf) end
	end
	if E.colonne then
		E.colonne.Brightness = 0.8 + 0.25 * math.sin(t * 1.6)
	end
	local b = E.balayage
	if b then
		local k = (t - b.prochain) / 1.4
		if k > 1 then
			b.prochain = t + PERIODE_BALAYAGE
			b.part.Transparency = 1
		elseif k >= 0 then
			local L = b.mk.Size.X
			b.part.CFrame = b.mk.CFrame * CFrame.new(L / 2 - k * L, 0, 0.03) * CFrame.Angles(0, 0, math.rad(22))
			b.part.Transparency = 0.8 + 0.15 * math.abs(k * 2 - 1)
		end
	end
end

---------------------------------------------------------------------------
-- EN MATCH / AU LOBBY
---------------------------------------------------------------------------
local function activer(oui)
	if not E or E.actif == oui then return end
	E.actif = oui
	E.dossier.Parent = oui and workspace or nil
	if E.ecran then E.ecran.gui.Enabled = oui end
	if E.boucle then
		E.boucle:Disconnect()
		E.boucle = nil
	end
	if oui then
		local monE = E
		E.boucle = RunService.Heartbeat:Connect(function(dt)
			if E ~= monE then return end
			local ok, err = pcall(chaqueImage, dt)
			if not ok and not E.erreurVue then
				E.erreurVue = true
				warn("[LOBBY] boutique 3D : " .. tostring(err))
			end
		end)
	end
end

local function enLobby()
	return not joueur:GetAttribute("EnArene")
end

-- ce qui a été construit (pas les connexions) : pour reconstruire quand un marqueur arrive tard (streaming)
local function defaire()
	if E.boucle then
		E.boucle:Disconnect()
		E.boucle = nil
	end
	E.actif = false
	if E.halo and E.halo.inst.Parent then
		if E.halo.estPart then E.halo.inst.CFrame = E.halo.cf0 else E.halo.inst:PivotTo(E.halo.cf0) end
	end
	if E.lumEcran and E.lumEcran.l.Parent then E.lumEcran.l.Color = E.lumEcran.couleur0 end
	if E.ecran then E.ecran.gui:Destroy() end
	if E.dossier then E.dossier:Destroy() end
	E.halo, E.lumEcran, E.ecran, E.colonne, E.balayage, E.slots = nil, nil, nil, nil, nil, {}
end

local function construire()
	E.vus = {}
	E.dossier = Instance.new("Folder")
	E.dossier.Name = NOM_DOSSIER
	E.acc, E.prochainControle, E.prochaineDiapo = 0, 0, 0
	construireSlots()
	construireLumieres()
	construireEcran()
	majObjets()
	E.construit = true
	activer(enLobby())
end

function M.arreter()
	if not E then return end
	local etat = E
	defaire()
	for _, c in ipairs(etat.connexions or {}) do c:Disconnect() end
	E = nil
end

local abonneEtat = false

function M.demarrer(lobby, outils)
	M.arreter()
	if typeof(lobby) ~= "Instance" or type(outils) ~= "table" then return end
	local C, S, Et = outils.C, outils.Style, outils.Etat
	if type(C) ~= "table" or type(S) ~= "table" or type(Et) ~= "table" then return end
	E = { lobby = lobby, outils = outils, C = C, S = S, Et = Et, connexions = {}, actif = false, leger = auDoigt(), slots = {}, vus = {} }
	local monE = E
	-- un achat, un changement de pays restreint, la fin de Noël... : l'écran et les étagères suivent
	if not abonneEtat and type(Et.surChange) == "function" then
		abonneEtat = true
		Et.surChange(function()
			if E and E.construit then
				E.sale = true
				E.prochainControle = 0
			end
		end)
	end
	local function essayer()
		if E ~= monE or monE.construit then return true end
		if not lobby:FindFirstChild("Marqueur_Boutique_Ecran", true) and not lobby:FindFirstChild("Marqueur_Boutique_Vedette", true) then
			return false
		end
		local ok, err = pcall(construire)
		if not ok then warn("[LOBBY] boutique 3D (construction) : " .. tostring(err)) end
		monE.construit = true
		return true
	end
	-- les marqueurs peuvent arriver après (streaming) : on (re)construit quand une pièce de la boutique arrive
	task.defer(function()
		if E ~= monE then return end
		essayer()
		if E ~= monE then return end
		local prevu = false
		connecter(lobby.DescendantAdded, function(d)
			if prevu or E ~= monE then return end
			local nom = d.Name
			if string.sub(nom, 1, 18) ~= "Marqueur_Boutique_" and nom ~= "Marqueur_Pivot_Boutique_Halo" and nom ~= "Anim_Boutique_Halo" then return end
			if monE.construit and monE.vus[nom] then return end
			prevu = true
			task.delay(0.5, function()
				prevu = false
				if E ~= monE then return end
				if monE.construit then
					defaire()
					monE.construit = false
				end
				essayer()
			end)
		end)
	end)
	connecter(joueur:GetAttributeChangedSignal("EnArene"), function()
		if E == monE and monE.construit then activer(enLobby()) end
	end)
end

return M
