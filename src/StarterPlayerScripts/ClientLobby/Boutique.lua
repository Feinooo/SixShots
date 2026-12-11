--[[
	SIX SHOTS — LOBBY : BOUTIQUE (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY (E1)
	Panneau « boutique » (SHOP), onglets :
	  - COINS : les 5 packs de pièces (« +20% MORE », « BEST VALUE ») ;
	  - PASS : Premium Pass (aperçus des skins), PREMIUM + 10 TIERS, +1 TIER, +10 TIERS, lien vers le passe ;
	  - OFFERS : STARTER PACK (une seule fois) et le game pass 2X COINS ;
	  - CRATES : les caisses en Robux, avec un bouton ODDS à côté de chaque prix (panneau « caisses ») ;
	  - SKIN SHOP (seulement si Et.restreint() : pays où les objets aléatoires payants sont interdits ; CRATES est alors
	    caché) : achat direct en pièces des skins des caisses et de Noël (sauf le HOLLYQUILL), action AcheterDirect.
	Prix Robux écrits « R$ 99 ». Un produit pas Et.produitVisible est caché (ou marqué OWNED s'il est déjà pris).
	RÈGLE ROBLOX : tout produit « aleatoire » (caisses, paliers, Starter Pack...) passe par la FICHE D'ACHAT
	(M.ficheAchat) : ce qu'on reçoit + les chances en % de chaque objet de chaque caisse (action Cotes) AVANT le bouton
	BUY (qui reste grisé tant que les chances ne sont pas affichées).
	Écrans partagés (utilisés aussi par le module Passe) :
	  - M.ecranGains(titre, sousTitre, lignes) : grand écran « THANK YOU! » / récompenses (lignes du serveur) ;
	  - M.ficheAchat(cle) : fiche d'achat d'un produit Robux.
	Écoute Et.surEvt("achat") (écran THANK YOU, gardé pour le retour au lobby si on est en match) et la fin d'achat
	du game pass 2X COINS. Arguments d'ouverture : ctx.ouvrir("boutique", { onglet = "pieces" | "passe" | "offres" |
	"caisses" | "skins" }) ; les noms des onglets (« COINS », « PASS », « OFFERS », « CRATES », « SKIN SHOP ») marchent
	aussi. Contrat : docs/lobby/CONTRAT_UI.md.
]]

local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local TweenService = game:GetService("TweenService")

local M = {}

local C, S, Et, P, ctx
local U = {}
local construit = false
local onglet = "pieces"
local occupe = false
local signatures = {}      -- [page] = état qui a servi à la construire (on ne la refait que s'il change)
local cartesSkins = {}     -- [id] = carte du SKIN SHOP (créées une seule fois)
local merciEnAttente = {}  -- achats reçus pendant un match (écran THANK YOU au retour dans le lobby)
local PREMIUM = { skins = {}, couteaux = 0, pieces = 0 }
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)

local ONGLETS = {
	{ id = "pieces", texte = "COINS" },
	{ id = "passe", texte = "PASS" },
	{ id = "offres", texte = "OFFERS" },
	{ id = "caisses", texte = "CRATES" },
	{ id = "skins", texte = "SKIN SHOP" },
}
local ALIAS = {
	pieces = "pieces", coins = "pieces", passe = "passe", pass = "passe", offres = "offres", offers = "offres",
	caisses = "caisses", crates = "caisses", skins = "skins", ["skin shop"] = "skins", skinshop = "skins",
}

local changerOnglet, majPage, majSkins -- (déclarées plus bas)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function hBouton() return S.tactile() and 48 or 40 end

local function tailleMax(t, max, min)
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = min or 8
	c.Parent = t
	return t
end

local function rond(o)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = o
	return o
end

local function robux(cle) return "R$ " .. tostring(Et.prixRobux(cle)) end

local function aplatir(r, dest)
	if type(r) ~= "table" then return end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do aplatir(x, dest) end
	else
		table.insert(dest, r)
	end
end

-- dégradé fixe (fond des grandes cartes)
local function degrade(objet, couleurs, rotation)
	local pts = {}
	for i, c in ipairs(couleurs) do
		table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #couleurs - 1), c))
	end
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new(pts)
	g.Rotation = rotation or 90
	g.Parent = objet
	return g
end

-- ruban posé à cheval sur le haut d'une carte
local function ruban(parent, texte, couleur, largeur)
	local r = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), Size = UDim2.new(largeur or 0.86, 0, 0, 28),
		BackgroundColor3 = couleur, ZIndex = 4 })
	S.arrondi(r, 8)
	S.contour(r, 2, NOIR, 0)
	local t = S.texte(r, { Position = UDim2.fromOffset(6, 0), Size = UDim2.new(1, -12, 1, 0), Text = texte, Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	tailleMax(t, 15, 8)
	return r, t
end

-- tampon « OWNED » / « PREMIUM ACTIVE » à la place d'un bouton d'achat
local function tampon(parent, texte, props)
	local f = S.cadre(parent, { BackgroundColor3 = S.THEME.carte2 })
	for k, v in pairs(props or {}) do f[k] = v end
	S.arrondi(f, 10)
	S.contour(f, 2.5, S.THEME.vert, 0)
	local t = S.texte(f, { Size = UDim2.fromScale(1, 1), Text = texte, Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.vert })
	tailleMax(t, 20, 9)
	S.contourTexte(t, 1.5, NOIR, 0.2)
	return f
end

---------------------------------------------------------------------------
-- DESSINS (secours quand une image n'est pas encore envoyée)
---------------------------------------------------------------------------
local function carre(parent, s)
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(s or 1, s or 1), BackgroundTransparency = 1 })
	local a = Instance.new("UIAspectRatioConstraint")
	a.AspectRatio = 1
	a.Parent = f
	return f
end

local function piece(parent, x, y, taille)
	local id = S.img("piece")
	local o
	if id then
		o = S.image(parent, { Image = id })
	else
		o = rond(S.cadre(parent, { BackgroundColor3 = S.THEME.piece }))
		S.contour(o, 2, Color3.fromRGB(206, 104, 24), 0)
		local centre = rond(S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.62), BackgroundColor3 = Color3.fromRGB(255, 232, 120) }))
		S.contour(centre, 1.5, Color3.fromRGB(230, 150, 40), 0.1)
		rond(S.cadre(o, { Position = UDim2.fromScale(0.2, 0.16), Size = UDim2.fromScale(0.2, 0.14), BackgroundColor3 = BLANC, BackgroundTransparency = 0.35 }))
	end
	o.AnchorPoint = Vector2.new(0.5, 0.5)
	o.Position = UDim2.fromScale(x, y)
	o.Size = UDim2.fromScale(taille, taille)
	return o
end

local TAS = {
	{ { 0.5, 0.52, 0.66 } },
	{ { 0.38, 0.6, 0.54 }, { 0.62, 0.42, 0.54 } },
	{ { 0.3, 0.64, 0.48 }, { 0.7, 0.64, 0.48 }, { 0.5, 0.38, 0.48 } },
	{ { 0.25, 0.7, 0.4 }, { 0.5, 0.7, 0.4 }, { 0.75, 0.7, 0.4 }, { 0.375, 0.44, 0.4 }, { 0.625, 0.44, 0.4 } },
	{ { 0.25, 0.74, 0.36 }, { 0.5, 0.74, 0.36 }, { 0.75, 0.74, 0.36 }, { 0.375, 0.5, 0.36 }, { 0.625, 0.5, 0.36 }, { 0.5, 0.27, 0.36 } },
}
-- tas de pièces (niveau 1..5 : du petit tas à la montagne) ; images pieces_1..5 si elles sont envoyées
local function tasPieces(parent, n, niveau)
	niveau = niveau or (n < 200 and 1 or (n < 400 and 2 or (n < 700 and 3 or (n < 2000 and 4 or 5))))
	niveau = math.clamp(niveau, 1, 5)
	local img = S.img("pieces_" .. niveau)
	if img then return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) end
	local c = carre(parent, 1)
	for _, p in ipairs(TAS[niveau]) do piece(c, p[1], p[2], p[3]) end
	return c
end

local function dessinCaisse(parent, id)
	local img = S.img("caisse_" .. tostring(id))
	if img then
		return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) })
	end
	local cai = C.CAISSE[id]
	local coul = cai and cai.couleur or S.THEME.gris
	local boite = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.86, 0.8), BackgroundColor3 = coul:Lerp(NOIR, 0.4) })
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 1.3
	ratio.Parent = boite
	S.arrondi(boite, 6)
	S.contour(boite, 2, NOIR, 0)
	local couv = S.cadre(boite, { Size = UDim2.fromScale(1, 0.36), BackgroundColor3 = coul, ZIndex = 1 })
	S.arrondi(couv, 6)
	S.contour(couv, 2, NOIR, 0)
	S.arrondi(S.cadre(couv, { Position = UDim2.fromScale(0.06, 0.18), Size = UDim2.fromScale(0.88, 0.14), BackgroundColor3 = BLANC, BackgroundTransparency = 0.65 }), 2)
	local sangle = (id == "Noel") and Color3.fromRGB(46, 214, 120) or coul:Lerp(NOIR, 0.62)
	for _, x in ipairs({ 0.22, 0.78 }) do
		S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(0.1, 1), BackgroundColor3 = sangle, ZIndex = 2 })
	end
	local serrure = S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.15, 0.26), BackgroundColor3 = S.THEME.accent, ZIndex = 3 })
	S.arrondi(serrure, 3)
	S.contour(serrure, 1.5, NOIR, 0)
	return boite
end

local function badgeTexte(parent, texte, couleur)
	local c = carre(parent, 0.8)
	c.BackgroundTransparency = 0
	c.BackgroundColor3 = couleur
	S.arrondi(c, 10)
	S.contour(c, 2.5, NOIR, 0)
	S.texte(c, { Position = UDim2.fromScale(0.08, 0.22), Size = UDim2.fromScale(0.84, 0.56), Text = texte, Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	return c
end

-- deux pièces + « 2X » (game pass 2X COINS)
local function dessinX2(parent)
	local c = carre(parent, 1)
	local img = S.img("x2_pieces")
	if img then
		S.image(c, { Image = img, Size = UDim2.fromScale(1, 1) })
	else
		piece(c, 0.4, 0.5, 0.6)
		piece(c, 0.6, 0.38, 0.6)
	end
	local t = S.texte(c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.84), Size = UDim2.fromScale(0.8, 0.34), Text = "2X",
		Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent, ZIndex = 3 })
	S.contourTexte(t, 3, NOIR, 0)
	return c
end

-- icône d'une récompense ou d'une ligne reçue (parent a déjà sa taille)
local function iconeRecompense(parent, r)
	if type(r) ~= "table" then return end
	if r.t == "objet" then
		local o = C.OBJET[r.id]
		local vp = Instance.new("ViewportFrame")
		vp.Size = UDim2.fromScale(1, 1)
		vp.BackgroundTransparency = 1
		vp.Parent = parent
		if not S.apercuArme(vp, (o and o.type == "couteau") and "Knife" or "Sheriff", r.id) then
			local t = S.texte(parent, { Size = UDim2.fromScale(1, 1), Text = o and string.upper(o.nom) or "?", Font = S.F.titre, TextScaled = true,
				TextWrapped = true, TextColor3 = S.couleurRarete(o and o.rarete) })
			tailleMax(t, 18, 8)
		end
	elseif r.t == "caisse" then
		dessinCaisse(parent, r.id)
	elseif r.t == "pieces" then
		tasPieces(parent, tonumber(r.n) or 0)
	elseif r.t == "xp" then
		badgeTexte(parent, "XP", S.THEME.cyan)
	elseif r.t == "premium" then
		local img = S.img("passe_premium")
		if img then S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) else badgeTexte(parent, "PREMIUM", S.THEME.premium) end
	elseif r.t == "paliers" then
		local n = tonumber(r.n) or 1
		local img = S.img(n >= 10 and "saut_10" or "saut_1")
		if img then S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) else badgeTexte(parent, "+" .. n, S.THEME.cyan) end
	elseif r.t == "x2" then
		dessinX2(parent)
	elseif r.t == "lot" then
		local liste = {}
		aplatir(r, liste)
		iconeRecompense(parent, liste[1])
	end
end

---------------------------------------------------------------------------
-- RÉSUMÉ DES GAINS (lignes du serveur -> cartes à montrer)
-- apercu = true : fiche d'achat (rien n'est encore reçu : pas de « NEW! »)
---------------------------------------------------------------------------
local function resumer(lignes, apercu)
	local items = {}
	local pieces, xp = 0, 0
	local caisses, ordreC = {}, {}
	local autres = {}
	for _, l in ipairs(lignes) do
		if type(l) == "table" then
			if l.t == "pieces" then
				pieces += tonumber(l.n) or 0
			elseif l.t == "xp" then
				xp += tonumber(l.n) or 0
			elseif l.t == "caisse" and C.CAISSE[l.id] then
				if not caisses[l.id] then
					caisses[l.id] = 0
					table.insert(ordreC, l.id)
				end
				caisses[l.id] += tonumber(l.n) or 1
			elseif l.t == "objet" and C.OBJET[l.id] then
				local o = C.OBJET[l.id]
				local it = { r = { t = "objet", id = o.id }, texte = string.upper(o.nom), couleur = S.couleurRarete(o.rarete), rarete = o.rarete }
				if apercu then
					it.sous = (C.RARETE[o.rarete] and C.RARETE[o.rarete].nom or o.rarete) .. (o.type == "couteau" and " KNIFE" or " SHERIFF")
					it.couleurSous = it.couleur
				elseif l.doublon then
					it.sous = "DUPLICATE: +" .. C.formater(tonumber(l.pieces) or 0) .. " COINS"
					it.couleurSous = S.THEME.orange
				else
					it.sous = "NEW!"
					it.couleurSous = S.THEME.vert
					it.nouveau = o.id
					local num = o.limite and Et.exemplaire(o.limite)
					if num then
						it.sous = C.texteExemplaire(num)
						it.couleurSous = S.THEME.accent
					end
				end
				table.insert(items, it)
			elseif l.t == "premium" then
				table.insert(autres, { r = l, texte = "PREMIUM PASS", sous = apercu and "All Premium rewards" or "UNLOCKED!", couleurSous = S.THEME.premium, couleur = S.THEME.premium })
			elseif l.t == "paliers" then
				table.insert(autres, { r = l, texte = "+" .. (tonumber(l.n) or 0) .. " TIERS", sous = (apercu and "TO TIER " or "NOW TIER ") .. tostring(tonumber(l.niv) or Et.niveau()),
					couleurSous = S.THEME.cyan, couleur = S.THEME.cyan })
			elseif l.t == "x2" then
				table.insert(autres, { r = l, texte = "2X COINS", sous = "FOREVER!", couleurSous = S.THEME.vert, couleur = S.THEME.accent })
			end
		end
	end
	-- ordre : premium / paliers, objets, caisses, pièces, XP
	local res = {}
	for _, it in ipairs(autres) do table.insert(res, it) end
	for _, it in ipairs(items) do table.insert(res, it) end
	for _, id in ipairs(ordreC) do
		local cai = C.CAISSE[id]
		local n = caisses[id]
		table.insert(res, { r = { t = "caisse", id = id, n = n }, texte = (n > 1 and (n .. "x ") or "") .. cai.nom, caisse = id,
			sous = apercu and "ODDS BELOW" or "READY TO OPEN", couleurSous = S.THEME.cyan, couleur = cai.couleur })
	end
	if pieces > 0 then
		table.insert(res, { r = { t = "pieces", n = pieces }, texte = C.formater(pieces) .. " COINS", couleur = S.THEME.piece })
	end
	if xp > 0 then
		table.insert(res, { r = { t = "xp", n = xp }, texte = "+" .. C.formater(xp) .. " XP", couleur = S.THEME.cyan })
	end
	return res
end

-- une carte de gain (la cellule de la grille donne sa taille)
local function pastilleGain(parent, it, ordre, anime)
	local f = S.cadre(parent, { LayoutOrder = ordre, BackgroundColor3 = S.THEME.carte })
	S.arrondi(f, 12)
	S.contour(f, 2.5, it.couleur or NOIR, it.couleur and 0.05 or 0.1)
	local zone = S.cadre(f, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 0.56, -6), BackgroundColor3 = (it.couleur or S.THEME.carte2):Lerp(S.THEME.carte2, 0.7) })
	S.arrondi(zone, 9)
	iconeRecompense(S.cadre(zone, { Position = UDim2.fromOffset(4, 4), Size = UDim2.new(1, -8, 1, -8), BackgroundTransparency = 1 }), it.r)
	if it.rarete then
		local barre = S.cadre(zone, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -3), Size = UDim2.new(1, -12, 0, 3), ZIndex = 3 })
		S.arrondi(barre, 2)
		S.peindreRarete(barre, it.rarete)
	end
	local nom = S.texte(f, { Position = UDim2.new(0, 6, 0.56, 4), Size = UDim2.new(1, -12, 0.22, -4), Text = it.texte or "", Font = S.F.titre, TextScaled = true, TextWrapped = true })
	tailleMax(nom, 16, 8)
	S.contourTexte(nom, 1.5, NOIR, 0.1)
	local sous = S.texte(f, { Position = UDim2.new(0, 6, 0.78, 0), Size = UDim2.new(1, -12, 0.22, -6), Text = it.sous or "", Font = S.F.titre, TextScaled = true,
		TextWrapped = true, TextColor3 = it.couleurSous or S.THEME.gris })
	tailleMax(sous, 13, 7)
	if anime then
		local e = Instance.new("UIScale")
		e.Scale = 0
		e.Parent = f
		TweenService:Create(e, TweenInfo.new(0.38, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.18 + 0.07 * ordre), { Scale = 1 }):Play()
	end
	return f
end

-- voile plein écran (clic dessus = fermer, géré par l'appelant)
local function voile(z, transparence)
	local fond = Instance.new("TextButton")
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(6, 8, 14)
	fond.BackgroundTransparency = transparence or 0.3
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = z
	fond.Parent = ctx.gui
	return fond
end

-- boîte centrée (échelle, limitée en taille), avec liseré de couleur et petite animation d'entrée
local function boite(parent, couleur, maxL, maxH)
	local b = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.94, 0.9),
		BackgroundColor3 = S.THEME.fond, Active = true, ZIndex = 2 })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(maxL, maxH)
	lim.Parent = b
	S.arrondi(b, 16)
	S.contour(b, 3, NOIR, 0)
	S.arrondi(S.cadre(b, { Position = UDim2.fromOffset(18, 0), Size = UDim2.new(1, -36, 0, 4), BackgroundColor3 = couleur }), 2)
	local e = Instance.new("UIScale")
	e.Scale = 0.75
	e.Parent = b
	S.tween(e, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	return b
end

---------------------------------------------------------------------------
-- ÉCRAN DES GAINS (« THANK YOU! », récompenses du passe...)
---------------------------------------------------------------------------
function M.ecranGains(titre, sousTitre, lignes)
	local items = resumer(type(lignes) == "table" and lignes or {}, false)
	if #items == 0 then return end
	local hB = hBouton()
	if U.gains and U.gains.Parent then U.gains:Destroy() end
	local fond = voile(86, 0.2)
	U.gains = fond
	local function fermer()
		if fond.Parent then fond:Destroy() end
	end
	-- rayons dorés qui tournent derrière
	local centre = S.cadre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(2, 2), BackgroundTransparency = 1, ZIndex = 1 })
	local rayons = {}
	for k = 1, 6 do
		local r = S.cadre(centre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(90, 1500),
			BackgroundColor3 = S.THEME.accent, BackgroundTransparency = 0.55, Rotation = k * 30 })
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.25), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = r
		table.insert(rayons, r)
	end
	task.spawn(function()
		local t0 = os.clock()
		while fond.Parent do
			local a = (os.clock() - t0) * 10
			for k, r in ipairs(rayons) do r.Rotation = k * 30 + a end
			task.wait(1 / 30)
		end
	end)
	local b = boite(fond, S.THEME.accent, 780, 560)
	-- titre qui rebondit
	local t = S.texte(b, { Position = UDim2.fromOffset(20, 16), Size = UDim2.new(1, -40, 0, 50), Text = titre or "YOU GOT", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent })
	tailleMax(t, 46, 16)
	S.contourTexte(t, 3, NOIR, 0)
	local te = Instance.new("UIScale")
	te.Scale = 1.5
	te.Parent = t
	TweenService:Create(te, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.1), { Scale = 1 }):Play()
	local st = S.texte(b, { Position = UDim2.fromOffset(20, 68), Size = UDim2.new(1, -40, 0, 22), Text = sousTitre or "", Font = S.F.gras, TextScaled = true, TextColor3 = S.THEME.gris })
	tailleMax(st, 17, 9)
	-- les gains
	local zone = S.defilante(b, { Position = UDim2.fromOffset(16, 98), Size = UDim2.new(1, -32, 1, -(98 + hB + 30)) })
	S.marge(zone, 8, 4, 8, 4)
	local g = S.grille(zone, UDim2.fromOffset(156, 186), UDim2.fromOffset(12, 12))
	g.HorizontalAlignment = Enum.HorizontalAlignment.Center
	for i, it in ipairs(items) do pastilleGain(zone, it, i, true) end
	-- boutons : une action utile (ouvrir la caisse / voir l'arme) + AWESOME!
	local bas = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -32, 0, hB + 8), BackgroundTransparency = 1 })
	local l = S.liste(bas, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local caisse, objet
	for _, it in ipairs(items) do
		caisse = caisse or it.caisse
		objet = objet or it.nouveau
	end
	if caisse then
		local b2 = S.boutonAction(bas, "OPEN CRATE", S.THEME.texte, { LayoutOrder = 1, Size = UDim2.fromOffset(220, hB + 8), TextSize = 20 })
		b2.Activated:Connect(function()
			fermer()
			ctx.ouvrir("caisses", { caisse = caisse })
		end)
	elseif objet then
		local b2 = S.boutonAction(bas, "SEE IT", S.THEME.texte, { LayoutOrder = 1, Size = UDim2.fromOffset(220, hB + 8), TextSize = 20 })
		b2.Activated:Connect(function()
			fermer()
			ctx.ouvrir("inventaire", { id = objet })
		end)
	end
	local ok = S.boutonAction(bas, "AWESOME!", S.THEME.accent, { LayoutOrder = 2, Size = UDim2.fromOffset(220, hB + 8), TextSize = 22 })
	ok.Activated:Connect(fermer)
	fond.Activated:Connect(fermer)
end

---------------------------------------------------------------------------
-- FICHE D'ACHAT (produits avec une part de hasard : chances visibles AVANT le bouton BUY)
---------------------------------------------------------------------------
-- ce que donne un produit (lignes au format du serveur) + une phrase d'explication
local function contenuProduit(p)
	local lignes, sous = {}, nil
	if p.type == "pack" then
		for _, r in ipairs(p.liste or {}) do aplatir(r, lignes) end
		sous = "One time only!"
	elseif p.type == "paliers" or p.type == "premiumPlus" then
		local niv = Et.niveau()
		local n = tonumber(p.n) or 0
		local fin = math.min(C.PASSE.PALIERS_MAX, niv + n)
		local prem = Et.etat.prem == true or p.type == "premiumPlus"
		if p.type == "premiumPlus" then table.insert(lignes, { t = "premium" }) end
		table.insert(lignes, { t = "paliers", n = n, niv = fin })
		for k = niv + 1, fin do
			aplatir(C.PASSE.GRATUIT[k], lignes)
			if prem then aplatir(C.PASSE.PREMIUM[k], lignes) end
		end
		local reste = n - (fin - niv)
		if reste > 0 then table.insert(lignes, { t = "pieces", n = reste * 400 }) end
		sous = "Tier " .. niv .. " -> " .. fin .. ". Then claim these rewards in the Battle Pass."
		if p.type == "premiumPlus" then sous = sous .. " Premium rewards of your old tiers too!" end
	elseif p.type == "caisse" then
		local cai = C.CAISSE[p.id]
		table.insert(lignes, { t = "caisse", id = p.id, n = 1 })
		sous = cai and (cai.accroche .. ". Here is the chance of each item:") or nil
	elseif p.type == "pieces" then
		table.insert(lignes, { t = "pieces", n = p.n })
	end
	return lignes, sous
end

-- grille des chances d'une caisse (action Cotes : { { id, rarete, pct, possede }, ... })
local function afficherCotes(parent, liste)
	local g = S.grille(parent, UDim2.new(1 / 3, -8, 0, 32), UDim2.fromOffset(8, 6))
	g.SortOrder = Enum.SortOrder.LayoutOrder
	for i, e in ipairs(liste) do
		if type(e) == "table" then
			local o = C.OBJET[e.id]
			local f = S.cadre(parent, { LayoutOrder = i, BackgroundColor3 = S.THEME.carte2 })
			S.arrondi(f, 6)
			local barre = S.cadre(f, { Size = UDim2.new(0, 6, 1, 0) })
			S.arrondi(barre, 3)
			S.peindreRarete(barre, e.rarete)
			local nom = S.texte(f, { Position = UDim2.fromOffset(13, 0), Size = UDim2.new(1, -84, 1, 0), Text = (o and string.upper(o.nom) or tostring(e.id)) .. (e.possede and "  (OWNED)" or ""),
				Font = S.F.gras, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = e.possede and S.THEME.gris or S.THEME.texte })
			tailleMax(nom, 13, 7)
			local pct = S.texte(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -8, 0, 0), Size = UDim2.new(0, 66, 1, 0), Text = C.formaterPct(tonumber(e.pct) or 0),
				Font = S.F.titre, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = S.couleurRarete(e.rarete):Lerp(BLANC, 0.35) })
			S.contourTexte(pct, 1, NOIR, 0.3)
		end
	end
end

local function titreSection(parent, texte, ordre)
	local t = S.texte(parent, { LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, 26), Text = texte, Font = S.F.titre, TextSize = 18, TextColor3 = S.THEME.accent,
		TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(t, 1.5, NOIR, 0.1)
	return t
end

local function fermerFiche()
	if U.fiche and U.fiche.Parent then U.fiche:Destroy() end
	U.fiche = nil
end

function M.ficheAchat(cle)
	local p = C.PRODUIT[cle]
	if not p then return end
	if not Et.produitVisible(cle) then
		P.toast("Not available", false)
		return
	end
	local hB = hBouton()
	fermerFiche()
	local fond = voile(84, 0.3)
	U.fiche = fond
	local b = boite(fond, S.THEME.vert, 820, 640)
	local titre = S.texte(b, { Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -220, 0, 36), Text = string.upper(p.nom), Font = S.F.titre, TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(titre, 30, 12)
	S.contourTexte(titre, 2, NOIR, 0)
	local prix = S.texte(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -20, 0, 14), Size = UDim2.fromOffset(180, 36), Text = robux(cle), Font = S.F.titre,
		TextScaled = true, TextColor3 = S.THEME.vert, TextXAlignment = Enum.TextXAlignment.Right })
	tailleMax(prix, 30, 12)
	S.contourTexte(prix, 2, NOIR, 0)
	local lignes, sous = contenuProduit(p)
	local st = S.texte(b, { Position = UDim2.fromOffset(20, 52), Size = UDim2.new(1, -40, 0, 22), Text = sous or "", Font = S.F.gras, TextScaled = true,
		TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(st, 16, 8)
	-- contenu qui défile
	local zone = S.defilante(b, { Position = UDim2.fromOffset(14, 82), Size = UDim2.new(1, -28, 1, -(82 + hB + 30)) })
	S.liste(zone, 10)
	S.marge(zone, 4, 10, 6, 6)
	local ordre = 0
	local function suivant()
		ordre += 1
		return ordre
	end
	local items = resumer(lignes, true)
	if #items > 0 then
		titreSection(zone, "YOU GET", suivant())
		local gr = S.cadre(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
		S.grille(gr, UDim2.fromOffset(128, 152), UDim2.fromOffset(10, 10))
		for i, it in ipairs(items) do pastilleGain(gr, it, i, false) end
	end
	-- les chances de chaque caisse du produit
	local ids = {}
	if p.type == "caisse" then
		ids = { p.id }
	else
		for _, l in ipairs(lignes) do
			if l.t == "caisse" and not table.find(ids, l.id) then table.insert(ids, l.id) end
		end
	end
	local aCharger = #ids
	local achat
	local function pret()
		if achat and aCharger <= 0 and fond.Parent then
			achat.Text = "BUY  " .. robux(cle)
			achat.BackgroundColor3 = S.THEME.vert
			achat.TextColor3 = S.THEME.noir
		end
	end
	for _, id in ipairs(ids) do
		local cai = C.CAISSE[id]
		titreSection(zone, (cai and cai.nom or tostring(id)) .. "  -  ODDS", suivant())
		local gr = S.cadre(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
		local attente = S.texte(gr, { Size = UDim2.new(1, 0, 0, 26), Text = "Loading the odds...", Font = S.F.gras, TextSize = 15, TextColor3 = S.THEME.gris })
		task.spawn(function()
			local ok, res = Et.action("Cotes", id)
			if not fond.Parent then return end
			attente:Destroy()
			if ok and type(res) == "table" and #res > 0 then
				afficherCotes(gr, res)
				aCharger -= 1
				pret()
			else
				S.texte(gr, { Size = UDim2.new(1, 0, 0, 26), Text = "Could not load the odds. Close and try again.", Font = S.F.gras, TextSize = 15, TextColor3 = S.THEME.rouge })
			end
		end)
	end
	if #ids > 0 then
		local note = S.texte(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 22), Text = "A duplicate gives you coins back.", Font = S.F.gras, TextSize = 14,
			TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
		tailleMax(note, 14, 8)
	end
	-- boutons
	local bas = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), BackgroundTransparency = 1 })
	local annuler = S.bouton(bas, { Size = UDim2.new(0.4, -6, 1, 0), Text = "CANCEL", TextSize = 20, AutoButtonColor = false })
	S.arrondi(annuler, 10)
	S.contour(annuler, 2, NOIR, 0.1)
	S.survol(annuler)
	achat = S.boutonAction(bas, "LOADING ODDS...", S.THEME.carte2, { Position = UDim2.new(0.4, 6, 0, 0), Size = UDim2.new(0.6, -6, 1, 0), TextSize = 22, TextColor3 = S.THEME.gris })
	pret()
	annuler.Activated:Connect(function()
		S.son("clic")
		fermerFiche()
	end)
	achat.Activated:Connect(function()
		if aCharger > 0 then
			P.toast("Wait for the odds to load", false)
			return
		end
		local ok, msg = Et.acheter(cle)
		fermerFiche()
		if not ok then P.toast(tostring(msg or "Error"), false) end
	end)
	fond.Activated:Connect(fermerFiche)
end

-- achat d'un produit Robux : fiche si le produit a une part de hasard, sinon la fenêtre Roblox tout de suite
local function acheter(cle)
	local p = C.PRODUIT[cle]
	if not p then return end
	if p.aleatoire then
		M.ficheAchat(cle)
		return
	end
	local ok, msg = Et.acheter(cle)
	if not ok then P.toast(tostring(msg or "Error"), false) end
end

---------------------------------------------------------------------------
-- PAGE COINS
---------------------------------------------------------------------------
local function cartePieces(parent, i, p, bonus, nb, meilleur)
	local hB = hBouton()
	local f = S.cadre(parent, { LayoutOrder = i, Size = UDim2.new(1 / nb, -12, 1, -24), BackgroundColor3 = meilleur and Color3.fromRGB(62, 50, 20) or S.THEME.carte })
	S.arrondi(f, 14)
	S.contour(f, meilleur and 3 or 2, meilleur and S.THEME.accent or NOIR, meilleur and 0 or 0.1)
	degrade(f, { BLANC, Color3.fromRGB(170, 175, 190) }, 90)
	if meilleur then
		ruban(f, "BEST VALUE", S.THEME.accent)
	elseif bonus > 0 then
		ruban(f, "+" .. bonus .. "% MORE", S.THEME.vert)
	end
	-- bas de la carte (du bas vers le haut) : bouton, nom, « COINS », montant
	local b = S.boutonAction(f, robux(p.cle), S.THEME.vert, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -20, 0, hB + 8), TextSize = 22 })
	b.Activated:Connect(function() acheter(p.cle) end)
	local y = 12 + hB + 8 + 8
	local nom = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 18), Text = p.nom, Font = S.F.gras,
		TextScaled = true, TextColor3 = S.THEME.gris })
	tailleMax(nom, 14, 8)
	y += 20
	S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 16), Text = "COINS", Font = S.F.titre, TextSize = 13 })
	y += 16
	local montant = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 42), Text = C.formater(p.n), Font = S.F.titre,
		TextScaled = true, TextColor3 = S.THEME.piece })
	tailleMax(montant, 40, 14)
	S.contourTexte(montant, 2.5, NOIR, 0)
	y += 48
	-- image du tas de pièces (de plus en plus gros)
	local zone = S.cadre(f, { Position = UDim2.fromOffset(12, 26), Size = UDim2.new(1, -24, 1, -(26 + y)), BackgroundTransparency = 1 })
	tasPieces(zone, p.n, i)
end

local function pagePieces(page)
	local l = S.liste(page, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local packs = {}
	for i = 1, 5 do
		local p = C.PRODUIT["COINS_" .. i]
		if p then table.insert(packs, p) end
	end
	if #packs == 0 then return end
	local base = packs[1].n / math.max(1, packs[1].robux)
	local meilleur, ratioMax = nil, 0
	for _, p in ipairs(packs) do
		local r = p.n / math.max(1, p.robux)
		if r > ratioMax then ratioMax, meilleur = r, p.cle end
	end
	for i, p in ipairs(packs) do
		-- bonus par rapport au 1er pack, arrondi à 5 %
		local bonus = math.floor(((p.n / math.max(1, p.robux)) / base - 1) * 20 + 0.5) * 5
		cartePieces(page, i, p, bonus, #packs, p.cle == meilleur and #packs > 1)
	end
end

---------------------------------------------------------------------------
-- PAGE PASS
---------------------------------------------------------------------------
local INFOS_PASSE = {
	PASS_PREMIUM_PLUS = { titre = "PREMIUM + 10 TIERS", texte = "The Premium Pass and 10 tiers right away!", saut = 10 },
	PALIER_1 = { titre = "+1 TIER", texte = "Jump to the next tier now.", saut = 1 },
	PALIER_10 = { titre = "+10 TIERS", texte = "Jump 10 tiers right away!", saut = 10 },
}

local function cartePremium(page)
	local hB = hBouton()
	local prem = Et.etat.prem == true
	local f = S.cadre(page, { Size = UDim2.new(0.5, -8, 1, 0), BackgroundColor3 = BLANC })
	S.arrondi(f, 14)
	S.contour(f, 3, S.THEME.premium, 0)
	degrade(f, { Color3.fromRGB(104, 44, 176), Color3.fromRGB(62, 24, 112), Color3.fromRGB(36, 16, 64) }, 60)
	local t = S.texte(f, { Position = UDim2.fromOffset(18, 14), Size = UDim2.new(1, -36, 0, 40), Text = "PREMIUM PASS", Font = S.F.titre, TextScaled = true,
		TextColor3 = S.THEME.premium, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(t, 38, 14)
	S.contourTexte(t, 3, NOIR, 0)
	local st = S.texte(f, { Position = UDim2.fromOffset(18, 56), Size = UDim2.new(1, -36, 0, 20), Text = C.PASSE.NOM .. "  -  a reward on every tier!", Font = S.F.titre,
		TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(st, 16, 8)
	S.contourTexte(st, 1.5, NOIR, 0.2)
	-- les skins de Sheriff de la piste premium (2 x 2)
	local grille = S.cadre(f, { Position = UDim2.fromOffset(16, 86), Size = UDim2.new(1, -32, 1, -(86 + 40 + hB + 26)), BackgroundTransparency = 1 })
	local gl = Instance.new("UIGridLayout")
	gl.CellSize = UDim2.new(0.5, -6, 0.5, -6)
	gl.CellPadding = UDim2.fromOffset(12, 12)
	gl.SortOrder = Enum.SortOrder.LayoutOrder
	gl.Parent = grille
	for i, id in ipairs(PREMIUM.skins) do
		local o = C.OBJET[id]
		local cell = S.cadre(grille, { LayoutOrder = i, BackgroundColor3 = NOIR, BackgroundTransparency = 0.5 })
		S.arrondi(cell, 10)
		local vp = Instance.new("ViewportFrame")
		vp.Position = UDim2.fromOffset(4, 4)
		vp.Size = UDim2.new(1, -8, 1, -28)
		vp.BackgroundTransparency = 1
		vp.Parent = cell
		S.apercuArme(vp, "Sheriff", id)
		local n = S.texte(cell, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -6), Size = UDim2.new(1, -16, 0, 18), Text = o and string.upper(o.nom) or id,
			Font = S.F.titre, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = S.couleurRarete(o and o.rarete):Lerp(BLANC, 0.4) })
		tailleMax(n, 15, 8)
		S.contourTexte(n, 1.5, NOIR, 0.1)
	end
	local plus = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 18, 1, -(hB + 26)), Size = UDim2.new(1, -36, 0, 32),
		Text = "+ " .. PREMIUM.couteaux .. " knives and " .. C.formater(PREMIUM.pieces) .. " coins!", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent })
	tailleMax(plus, 20, 9)
	S.contourTexte(plus, 2, NOIR, 0)
	if prem then
		tampon(f, "PREMIUM ACTIVE", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 10) })
	elseif Et.produitVisible("PASS_PREMIUM") then
		local b = S.boutonAction(f, "GET PREMIUM  " .. robux("PASS_PREMIUM"), S.THEME.premium, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14),
			Size = UDim2.new(1, -28, 0, hB + 10), TextSize = 22 })
		b.Activated:Connect(function() acheter("PASS_PREMIUM") end)
	end
end

local function ligneOffre(parent, ordre, cle)
	local info = INFOS_PASSE[cle]
	local hB = hBouton()
	local f = S.cadre(parent, { LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, 110), BackgroundColor3 = S.THEME.carte })
	S.arrondi(f, 12)
	S.contour(f, 2, NOIR, 0.1)
	local ic = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.fromOffset(94, 94), BackgroundColor3 = S.THEME.carte2 })
	S.arrondi(ic, 10)
	if cle == "PASS_PREMIUM_PLUS" and S.img("passe_premium") then
		iconeRecompense(ic, { t = "premium" })
	else
		iconeRecompense(ic, { t = "paliers", n = info.saut })
	end
	local t = S.texte(f, { Position = UDim2.fromOffset(114, 14), Size = UDim2.new(1, -(114 + 166), 0, 30), Text = info.titre, Font = S.F.titre, TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(t, 24, 10)
	S.contourTexte(t, 2, NOIR, 0.1)
	local d = S.texte(f, { Position = UDim2.fromOffset(114, 48), Size = UDim2.new(1, -(114 + 166), 0, 48), Text = info.texte, Font = S.F.gras, TextScaled = true,
		TextWrapped = true, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top })
	tailleMax(d, 16, 8)
	local b = S.boutonAction(f, robux(cle), S.THEME.vert, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(148, hB + 8), TextSize = 20 })
	b.Activated:Connect(function() acheter(cle) end)
end

local function pagePasse(page)
	local hB = hBouton()
	cartePremium(page)
	local dr = S.cadre(page, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.5, -8, 1, 0), BackgroundTransparency = 1 })
	S.liste(dr, 10)
	local nb = 0
	for i, cle in ipairs({ "PASS_PREMIUM_PLUS", "PALIER_1", "PALIER_10" }) do
		if Et.produitVisible(cle) then
			ligneOffre(dr, i, cle)
			nb += 1
		end
	end
	if nb == 0 then
		local t = S.texte(dr, { LayoutOrder = 5, Size = UDim2.new(1, 0, 0, 60), Text = (Et.niveau() >= C.PASSE.PALIERS_MAX) and "You reached the MAX TIER. Well done!"
			or "Play matches to earn XP and climb tiers!", Font = S.F.titre, TextScaled = true, TextWrapped = true, TextColor3 = S.THEME.gris })
		tailleMax(t, 20, 10)
	end
	local voir = S.boutonAction(dr, "OPEN BATTLE PASS", S.THEME.premium, { LayoutOrder = 10, Size = UDim2.new(1, 0, 0, hB + 10), TextSize = 20 })
	voir.Activated:Connect(function() ctx.ouvrir("passe") end)
end

---------------------------------------------------------------------------
-- PAGE OFFERS
---------------------------------------------------------------------------
local function carteStarter(parent, p, pris)
	local hB = hBouton()
	local f = S.cadre(parent, { LayoutOrder = 1, Size = UDim2.new(0.5, -8, 1, -16), BackgroundColor3 = BLANC })
	S.arrondi(f, 14)
	S.contour(f, 3, S.THEME.accent, 0)
	degrade(f, { Color3.fromRGB(44, 120, 214), Color3.fromRGB(26, 50, 108), Color3.fromRGB(18, 26, 54) }, 90)
	if not pris then ruban(f, "ONE TIME ONLY", S.THEME.rouge, 0.6) end
	local t = S.texte(f, { Position = UDim2.fromOffset(18, 22), Size = UDim2.new(1, -36, 0, 40), Text = "STARTER PACK", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent })
	tailleMax(t, 38, 14)
	S.contourTexte(t, 3, NOIR, 0)
	local st = S.texte(f, { Position = UDim2.fromOffset(18, 64), Size = UDim2.new(1, -36, 0, 20), Text = "The best way to start!", Font = S.F.titre, TextScaled = true })
	tailleMax(st, 17, 8)
	S.contourTexte(st, 1.5, NOIR, 0.2)
	-- le contenu du pack
	local liste = {}
	for _, r in ipairs(p.liste or {}) do aplatir(r, liste) end
	local rang = S.cadre(f, { Position = UDim2.fromOffset(16, 96), Size = UDim2.new(1, -32, 1, -(96 + hB + 36)), BackgroundTransparency = 1 })
	local l = S.liste(rang, 10, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i, r in ipairs(liste) do
		local cell = S.cadre(rang, { LayoutOrder = i, Size = UDim2.new(1 / math.max(1, #liste), -8, 1, 0), BackgroundColor3 = NOIR, BackgroundTransparency = 0.5 })
		S.arrondi(cell, 10)
		local z = S.cadre(cell, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -54), BackgroundTransparency = 1 })
		iconeRecompense(z, r)
		local o = r.t == "objet" and C.OBJET[r.id] or nil
		local txt = C.texteRecompense(r) .. (o and (o.type == "couteau" and " KNIFE" or " SHERIFF") or "")
		local n = S.texte(cell, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -8), Size = UDim2.new(1, -12, 0, 38), Text = txt, Font = S.F.titre,
			TextScaled = true, TextWrapped = true })
		tailleMax(n, 16, 8)
		S.contourTexte(n, 1.5, NOIR, 0.1)
		if o then
			local barre = S.cadre(cell, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -48), Size = UDim2.new(1, -16, 0, 3) })
			S.arrondi(barre, 2)
			S.peindreRarete(barre, o.rarete)
		end
	end
	if pris then
		tampon(f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 10) })
	else
		local b = S.boutonAction(f, "BUY  " .. robux(p.cle), S.THEME.vert, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 10), TextSize = 22 })
		b.Activated:Connect(function() acheter(p.cle) end)
	end
end

local function carteX2(parent, p, possede)
	local hB = hBouton()
	local f = S.cadre(parent, { LayoutOrder = 2, Size = UDim2.new(0.5, -8, 1, -16), BackgroundColor3 = BLANC })
	S.arrondi(f, 14)
	S.contour(f, 3, S.THEME.accent, 0)
	degrade(f, { Color3.fromRGB(150, 96, 14), Color3.fromRGB(84, 50, 10), Color3.fromRGB(40, 26, 10) }, 90)
	local t = S.texte(f, { Position = UDim2.fromOffset(18, 22), Size = UDim2.new(1, -36, 0, 40), Text = "2X COINS", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent })
	tailleMax(t, 38, 14)
	S.contourTexte(t, 3, NOIR, 0)
	local st = S.texte(f, { Position = UDim2.fromOffset(18, 64), Size = UDim2.new(1, -36, 0, 20), Text = "Win double coins in every match. Forever!", Font = S.F.titre, TextScaled = true })
	tailleMax(st, 17, 8)
	S.contourTexte(st, 1.5, NOIR, 0.2)
	local z = S.cadre(f, { Position = UDim2.fromOffset(16, 96), Size = UDim2.new(1, -32, 1, -(96 + hB + 64)), BackgroundTransparency = 1 })
	dessinX2(z)
	local note = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 18, 1, -(hB + 32)), Size = UDim2.new(1, -36, 0, 20),
		Text = "Doubles the coins you win by playing.", Font = S.F.gras, TextScaled = true, TextColor3 = S.THEME.gris })
	tailleMax(note, 14, 8)
	if possede then
		tampon(f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 10) })
	else
		local b = S.boutonAction(f, "BUY  " .. robux(p.cle), S.THEME.vert, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 10), TextSize = 22 })
		b.Activated:Connect(function() acheter(p.cle) end)
	end
end

local function pageOffres(page)
	local l = S.liste(page, 16, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local sp = C.PRODUIT.STARTER_PACK
	local pris = type(Et.etat.off) == "table" and Et.etat.off.STARTER_PACK == true
	if sp and (pris or Et.produitVisible("STARTER_PACK")) then carteStarter(page, sp, pris) end
	local x2 = C.PRODUIT.X2_COINS
	if x2 then carteX2(page, x2, Et.etat.x2 == true) end
end

---------------------------------------------------------------------------
-- PAGE CRATES (Robux) : prix + bouton ODDS obligatoire à côté de chaque prix
---------------------------------------------------------------------------
local function carteCaisseShop(parent, i, cai, nb)
	local hB = hBouton()
	local noel = cai.evenement == "noel"
	local f = S.cadre(parent, { LayoutOrder = i, Size = UDim2.new(1 / nb, -12, 1, -24), BackgroundColor3 = noel and Color3.fromRGB(70, 22, 36) or S.THEME.carte })
	S.arrondi(f, 14)
	S.contour(f, noel and 3 or 2.5, noel and S.THEME.accent or cai.couleur, 0)
	if noel then
		local r = ruban(f, "CHRISTMAS EVENT", BLANC)
		S.peindreRarete(r, "LIMITED")
	end
	-- du bas vers le haut : ouvrir avec des pièces, prix Robux + ODDS, compteur de Noël, accroche, nom, image
	local y = 12
	local pieces = S.boutonAction(f, "OPEN: " .. C.formater(cai.prix) .. " COINS", S.THEME.texte, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y),
		Size = UDim2.new(1, -20, 0, hB), TextSize = 14 })
	pieces.Activated:Connect(function() ctx.ouvrir("caisses", { caisse = cai.id }) end)
	y += hB + 8
	local rangee = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -20, 0, hB + 4), BackgroundTransparency = 1 })
	local prix = S.boutonAction(rangee, robux(cai.produit), S.THEME.vert, { Size = UDim2.new(0.6, -4, 1, 0), TextSize = 18 })
	prix.Activated:Connect(function() acheter(cai.produit) end)
	local odds = S.boutonAction(rangee, "ODDS", S.THEME.cyan, { Position = UDim2.new(0.6, 4, 0, 0), Size = UDim2.new(0.4, -4, 1, 0), TextSize = 15 })
	odds.Activated:Connect(function() ctx.ouvrir("caisses", { caisse = cai.id, cotes = true }) end)
	y += hB + 4 + 8
	if noel then
		local g = type(Et.global.noel) == "table" and Et.global.noel or {}
		local reste, lim = tonumber(g.restants), tonumber(g.limite) or C.NOEL.LIMITE
		local txt = (reste and reste <= 0) and "HOLLYQUILL: SOLD OUT" or ("HOLLYQUILL LEFT: " .. (reste and tostring(reste) or "?") .. " / " .. lim)
		local c = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 18), Text = txt, Font = S.F.titre,
			TextScaled = true, TextColor3 = S.THEME.accent })
		tailleMax(c, 14, 7)
		S.contourTexte(c, 1.5, NOIR, 0)
		y += 22
	end
	local acc = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 32), Text = cai.accroche or "", Font = S.F.gras,
		TextScaled = true, TextWrapped = true, TextColor3 = S.THEME.gris })
	tailleMax(acc, 14, 7)
	y += 34
	local nom = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 26), Text = cai.nom, Font = S.F.titre,
		TextScaled = true })
	tailleMax(nom, 20, 9)
	S.contourTexte(nom, 2, NOIR, 0)
	y += 30
	local haut = noel and 24 or 14
	local zone = S.cadre(f, { Position = UDim2.fromOffset(10, haut), Size = UDim2.new(1, -20, 1, -(haut + y)), BackgroundColor3 = cai.couleur:Lerp(S.THEME.carte2, 0.7) })
	S.arrondi(zone, 10)
	dessinCaisse(zone, cai.id)
end

local function pageCaisses(page)
	local liste = {}
	for _, cai in ipairs(C.CAISSES) do
		if cai.evenement == "noel" and cai.produit and Et.produitVisible(cai.produit) then table.insert(liste, cai) end
	end
	for _, cai in ipairs(C.CAISSES) do
		if cai.evenement ~= "noel" and cai.produit and Et.produitVisible(cai.produit) then table.insert(liste, cai) end
	end
	if #liste == 0 then
		local t = S.texte(page, { Size = UDim2.fromScale(1, 1), Text = "No crates for sale right now.", Font = S.F.titre, TextSize = 22, TextColor3 = S.THEME.gris })
		S.contourTexte(t, 1.5, NOIR, 0.2)
		return
	end
	local l = S.liste(page, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i, cai in ipairs(liste) do carteCaisseShop(page, i, cai, #liste) end
end

---------------------------------------------------------------------------
-- PAGE SKIN SHOP (seulement dans les pays où les caisses payantes sont interdites)
---------------------------------------------------------------------------
local function enVenteDirecte(o)
	if o.source == "caisse" then return true end
	return o.source == "noel" and not o.limite
end

local function acheterSkin(o)
	if occupe then return end
	if Et.possede(o.id) then
		P.toast("You already own it!", true)
		return
	end
	local prix = C.RARETE[o.rarete] and C.RARETE[o.rarete].direct
	if not prix then return end
	if Et.pieces() < prix then
		P.toast("Need " .. C.formater(prix - Et.pieces()) .. " more coins", false)
		return
	end
	P.confirmer("BUY THIS SKIN?", "Buy " .. string.upper(o.nom) .. " for " .. C.formater(prix) .. " coins?", "BUY", function()
		task.spawn(function()
			if occupe then return end
			occupe = true
			local ok, res = Et.action("AcheterDirect", o.id)
			occupe = false
			if ok then
				S.son("Achat")
				M.ecranGains("NEW SKIN!", nil, { type(res) == "table" and res or { t = "objet", id = o.id } })
			else
				P.toast(tostring(res or "Error"), false)
			end
			majSkins()
		end)
	end)
end

local function carteSkin(parent, o)
	local hB = hBouton()
	local couleur = S.couleurRarete(o.rarete)
	local c = { o = o }
	local f = S.cadre(parent, { BackgroundColor3 = S.THEME.carte, Visible = false })
	S.arrondi(f, 10)
	c.trait = S.contour(f, 2, NOIR, 0.2)
	c.cadre = f
	local fondVp = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0, 100), BackgroundColor3 = couleur:Lerp(S.THEME.carte2, 0.7) })
	S.arrondi(fondVp, 8)
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = fondVp
	if not S.apercuArme(vp, o.type == "couteau" and "Knife" or "Sheriff", o.id) then
		tailleMax(S.texte(fondVp, { Size = UDim2.fromScale(1, 1), Text = string.upper(o.nom), Font = S.F.titre, TextScaled = true, TextColor3 = couleur }), 16, 8)
	end
	local genre = S.cadre(f, { Position = UDim2.fromOffset(12, 12), Size = UDim2.fromOffset(0, 16), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = NOIR,
		BackgroundTransparency = 0.35, ZIndex = 2 })
	S.arrondi(genre, 4)
	S.marge(genre, 0, 6, 0, 6)
	S.texte(genre, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = o.type == "couteau" and "KNIFE" or "SHERIFF", Font = S.F.titre, TextSize = 10,
		TextColor3 = S.THEME.gris })
	local nom = S.texte(f, { Position = UDim2.fromOffset(10, 114), Size = UDim2.new(1, -20, 0, 20), Text = string.upper(o.nom), Font = S.F.titre, TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(nom, 16, 9)
	S.contourTexte(nom, 1.5, NOIR, 0.2)
	S.pastilleRarete(f, o.rarete, { Position = UDim2.fromOffset(10, 138) })
	S.icPiece(f, 18, { Position = UDim2.fromOffset(10, 163) })
	local prix = C.RARETE[o.rarete] and C.RARETE[o.rarete].direct or 0
	local p = S.texte(f, { Position = UDim2.fromOffset(34, 162), Size = UDim2.new(1, -44, 0, 20), Text = C.formater(prix), Font = S.F.titre, TextSize = 17,
		TextColor3 = S.THEME.piece, TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(p, 1.5, NOIR, 0)
	c.prix = prix
	c.bouton = S.boutonAction(f, "BUY", S.THEME.accent, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -8), Size = UDim2.new(1, -16, 0, hB), TextSize = 17 })
	c.bouton.Activated:Connect(function() acheterSkin(o) end)
	return c
end

local function construireSkins(page)
	local note = S.texte(page, { Size = UDim2.new(1, 0, 0, 26), Text = "Crates can't be bought in your country, so you can buy skins here with coins!",
		Font = S.F.gras, TextScaled = true, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(note, 16, 8)
	local g = S.defilante(page, { Position = UDim2.fromOffset(0, 34), Size = UDim2.new(1, 0, 1, -34), BackgroundColor3 = S.THEME.noir, BackgroundTransparency = 0.45 })
	S.arrondi(g, 12)
	S.marge(g, 10, 10, 10, 10)
	local gl = S.grille(g, UDim2.fromOffset(156, 196 + hBouton()), UDim2.fromOffset(10, 10))
	gl.HorizontalAlignment = Enum.HorizontalAlignment.Center
	for _, o in ipairs(C.OBJETS) do
		if enVenteDirecte(o) then cartesSkins[o.id] = carteSkin(g, o) end
	end
	U.skinsConstruit = true
end

majSkins = function()
	if not construit or not U.skinsConstruit then return end
	local pieces = Et.pieces()
	for id, c in pairs(cartesSkins) do
		local o = c.o
		c.cadre.Visible = Et.installe(id) and (o.source ~= "noel" or Et.noelActif())
		local aMoi = Et.possede(id)
		local b = c.bouton
		if aMoi then
			b.Text, b.BackgroundColor3, b.TextColor3 = "OWNED", S.THEME.carte2, S.THEME.vert
			c.trait.Color, c.trait.Transparency = S.THEME.vert, 0.3
		elseif pieces < c.prix then
			b.Text, b.BackgroundColor3, b.TextColor3 = "NEED " .. C.formater(c.prix - pieces), S.THEME.carte2, S.THEME.gris
			c.trait.Color, c.trait.Transparency = NOIR, 0.2
		else
			b.Text, b.BackgroundColor3, b.TextColor3 = "BUY", S.THEME.accent, S.THEME.noir
			c.trait.Color, c.trait.Transparency = NOIR, 0.2
		end
		-- les possédés à la fin ; puis du moins cher au plus cher
		local r = C.RARETE[o.rarete] or C.RARETES[1]
		c.cadre.LayoutOrder = (aMoi and 100000 or 0) + r.rang * 1000 + o.ordre
	end
end

---------------------------------------------------------------------------
-- ONGLETS ET PAGES
---------------------------------------------------------------------------
local CONSTRUCTEURS = { pieces = pagePieces, passe = pagePasse, offres = pageOffres, caisses = pageCaisses }

-- l'état qui compte pour une page (elle n'est refaite que s'il change)
local function signature(nom)
	local e = Et.etat
	local off = {}
	if type(e.off) == "table" then
		for k, v in pairs(e.off) do
			if v then table.insert(off, tostring(k)) end
		end
	end
	table.sort(off)
	local g = type(Et.global.noel) == "table" and Et.global.noel or {}
	return table.concat({ nom, tostring(e.prem), tostring(e.x2), tostring(Et.restreint()), tostring(Et.niveau()), tostring(Et.noelActif()),
		tostring(g.restants), table.concat(off, ",") }, "|")
end

local function appliquerOnglets()
	local restr = Et.restreint()
	if onglet == "caisses" and restr then onglet = "skins" end
	if onglet == "skins" and not restr then onglet = "caisses" end
	U.onglets.caisses.Visible = not restr
	U.onglets.skins.Visible = restr
	for k, b in pairs(U.onglets) do
		local actif = k == onglet
		b.BackgroundColor3 = actif and S.THEME.vert or S.THEME.carte2
		b.TextColor3 = actif and S.THEME.noir or S.THEME.texte
	end
	for k, p in pairs(U.pages) do p.Visible = k == onglet end
end

majPage = function()
	if not construit then return end
	U.solde.Text = C.formater(Et.pieces())
	appliquerOnglets()
	if onglet == "skins" then
		if not U.skinsConstruit then construireSkins(U.pages.skins) end
		majSkins()
		return
	end
	local sig = signature(onglet)
	if signatures[onglet] ~= sig then
		signatures[onglet] = sig
		local page = U.pages[onglet]
		for _, ch in ipairs(page:GetChildren()) do ch:Destroy() end
		local f = CONSTRUCTEURS[onglet]
		if f then f(page) end
	end
end

changerOnglet = function(nom)
	onglet = ALIAS[string.lower(tostring(nom or ""))] or onglet
	majPage()
end

local function construire(contenu)
	local hB = hBouton()
	local hHaut = hB + 8
	local haut = S.cadre(contenu, { Size = UDim2.new(1, 0, 0, hHaut), BackgroundTransparency = 1 })
	local ong = S.cadre(haut, { Size = UDim2.new(1, -230, 1, 0), BackgroundTransparency = 1 })
	local l = S.liste(ong, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.onglets = {}
	for i, def in ipairs(ONGLETS) do
		local b = S.bouton(ong, { LayoutOrder = i, Size = UDim2.fromOffset(def.id == "skins" and 150 or 124, hB), Text = def.texte, TextSize = 17, AutoButtonColor = false })
		S.arrondi(b, 10)
		S.contour(b, 2, NOIR, 0.1)
		S.survol(b)
		b.Activated:Connect(function()
			S.son("clic")
			changerOnglet(def.id)
		end)
		U.onglets[def.id] = b
	end
	-- solde de pièces
	local solde = S.cadre(haut, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 0, 0.5, 0), Size = UDim2.fromOffset(210, hB), BackgroundColor3 = S.THEME.carte })
	S.arrondi(solde, 10)
	S.contour(solde, 2, NOIR, 0.1)
	S.icPiece(solde, 24, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 12, 0.5, 0) })
	U.solde = S.texte(solde, { Position = UDim2.fromOffset(44, 0), Size = UDim2.new(1, -56, 1, 0), Text = "0", Font = S.F.titre, TextScaled = true,
		TextColor3 = S.THEME.piece, TextXAlignment = Enum.TextXAlignment.Right })
	tailleMax(U.solde, 24, 10)
	S.contourTexte(U.solde, 2, NOIR, 0)
	-- pages
	local y = hHaut + 12
	local zp = S.cadre(contenu, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -y), BackgroundTransparency = 1 })
	U.pages = {}
	for _, def in ipairs(ONGLETS) do
		U.pages[def.id] = S.cadre(zp, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	end
	construit = true
end

---------------------------------------------------------------------------
-- MERCI (achats reçus)
---------------------------------------------------------------------------
local function merci(cle, lignes)
	local p = C.PRODUIT[cle or ""]
	S.son("Achat")
	M.ecranGains("THANK YOU!", p and ("You got: " .. p.nom) or nil, lignes)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	-- ce que débloque la piste premium (carte PREMIUM PASS)
	local plat = {}
	for _, r in ipairs(C.PASSE.PREMIUM) do aplatir(r, plat) end
	for _, r in ipairs(plat) do
		if r.t == "pieces" then
			PREMIUM.pieces += tonumber(r.n) or 0
		elseif r.t == "objet" then
			local o = C.OBJET[r.id]
			if o and o.type == "sheriff" then table.insert(PREMIUM.skins, o.id) end
			if o and o.type == "couteau" then PREMIUM.couteaux += 1 end
		end
	end

	P.enregistrer("boutique", {
		titre = "SHOP", largeur = 1150, hauteur = 740, couleur = S.THEME.vert,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function(args)
			if type(args) == "table" and args.onglet then
				changerOnglet(args.onglet)
			else
				majPage()
			end
		end,
		fermer = function() end,
	})
	Et.surChange(function()
		if construit and P.ouvert() == "boutique" then majPage() end
	end)
	-- achat Robux reçu : écran THANK YOU (une caisse achetée : c'est l'écran d'ouverture qui s'en occupe)
	Et.surEvt("achat", function(t)
		local lignes = type(t.lignes) == "table" and t.lignes or {}
		if #lignes == 0 then return end
		if ctx.dansLobby() then
			merci(t.cle, lignes)
		else
			table.insert(merciEnAttente, { cle = t.cle, lignes = lignes })
		end
	end)
	-- game pass 2X COINS acheté
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(qui, id, achete)
		if qui ~= Players.LocalPlayer or not achete then return end
		local idX2 = C.ID_PRODUITS.X2_COINS
		if not idX2 or idX2 == 0 or id ~= idX2 then return end
		if ctx.dansLobby() then
			merci("X2_COINS", { { t = "x2" } })
		else
			table.insert(merciEnAttente, { cle = "X2_COINS", lignes = { { t = "x2" } } })
		end
	end)
	ctx.surMode(function(enLobby)
		if not enLobby then
			-- en match : on ferme les fenêtres de la boutique
			fermerFiche()
			if U.gains and U.gains.Parent then U.gains:Destroy() end
			return
		end
		if #merciEnAttente > 0 then
			local toutes, cles = {}, {}
			for _, a in ipairs(merciEnAttente) do
				table.insert(cles, a.cle)
				for _, l in ipairs(a.lignes) do table.insert(toutes, l) end
			end
			merciEnAttente = {}
			task.delay(1.5, function()
				if ctx.dansLobby() then merci(#cles == 1 and cles[1] or nil, toutes) end
			end)
		end
	end)
end

return M
