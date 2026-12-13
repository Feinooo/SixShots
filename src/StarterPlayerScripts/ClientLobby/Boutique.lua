--[[
	SIX SHOTS — LOBBY : BOUTIQUE (ModuleScript, enfant du LocalScript ClientLobby)
	v2 du 2026-12-12 (mission LOBBY v2, lot UI-B) : DA d'Arène, « juste milieu ». Contrats : docs/lobby/CONTRAT_UI.md,
	docs/lobby_v2/CONTRAT_UI_V2.md. Compte rendu : docs/lobby_v2/UI_B.md.
	Panneau « boutique » (SHOP) : peu d'onglets, de grosses cartes, un prix, un bouton.
	  - COINS : les 5 packs de pièces (« +10% MORE », « BEST VALUE » calculés depuis C.PRODUITS) ;
	  - PASS : la carte PREMIUM PASS (le WYRMFIRE du palier 50 en grand + les autres skins en petit), à côté
	    PREMIUM + 10 TIERS, +1 TIER, +10 TIERS et OPEN BATTLE PASS ;
	  - CRATES : les caisses en Robux, prix + bouton ODDS côte à côte ; la CHRISTMAS CRATE (très rare) en premier, plus
	    large et dorée pendant Noël (VERY RARE, HOLLYQUILL LEFT x / 100) ;
	  - OFFERS : STARTER PACK (une seule fois) et le game pass 2X COINS ;
	  - SKIN SHOP (seulement si Et.restreint() : pays où les objets aléatoires payants sont interdits ; il prend la place
	    de CRATES) : achat direct en pièces des skins des caisses et de Noël (sauf le HOLLYQUILL), action AcheterDirect.
	Prix Robux écrits « R$ 99 », tous lus dans C.PRODUITS (aucun chiffre en dur). Un produit pas Et.produitVisible est
	caché (ou marqué OWNED s'il est déjà pris).
	RÈGLE ROBLOX : tout produit « aleatoire » (caisses, paliers, Starter Pack...) passe par la FICHE D'ACHAT
	(M.ficheAchat) : ce qu'on reçoit + les chances en % de chaque objet de chaque caisse (action Cotes) AVANT le bouton
	BUY (qui reste grisé tant que les chances ne sont pas affichées).
	Écrans partagés (utilisés aussi par le module Passe) :
	  - M.ecranGains(titre, sousTitre, lignes) : grand écran « THANK YOU! » / récompenses (lignes du serveur) ;
	  - M.ficheAchat(cle) : fiche d'achat d'un produit Robux.
	Écoute Et.surEvt("achat") (écran THANK YOU, gardé pour le retour au lobby si on est en match) et la fin d'achat
	du game pass 2X COINS. Arguments d'ouverture : ctx.ouvrir("boutique", { onglet = "pieces" | "passe" | "offres" |
	"caisses" | "skins" }) ; les noms des onglets (« COINS », « PASS », « OFFERS », « CRATES », « SKIN SHOP ») marchent
	aussi.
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
local synchro = false
local signatures = {}      -- [page] = état qui a servi à la construire (on ne la refait que s'il change)
local cartesSkins = {}     -- [id] = carte du SKIN SHOP (créées une seule fois)
local merciEnAttente = {}  -- achats reçus pendant un match (écran THANK YOU au retour dans le lobby)
local PREMIUM = { skins = {}, couteaux = 0, pieces = 0 }
local OBJ_ID = "Wyrmfire"  -- l'objectif du passe (C.PASSE.OBJECTIF.id)
local OBJ_PALIER = 50      -- son palier (C.PASSE.OBJECTIF.palier)
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local BLEU = Color3.fromRGB(60, 140, 255)
local VERT = Color3.fromRGB(110, 215, 45)
local ROUGE = Color3.fromRGB(255, 70, 80)
local GRIS = Color3.fromRGB(170, 180, 204)
local CARTE = Color3.fromRGB(40, 46, 66)
local PIECE = Color3.fromRGB(255, 200, 40)

-- onglets : CRATES (normal) ou SKIN SHOP (pays restreints) à la même place
local ONGLETS_N = {
	{ id = "pieces", texte = "COINS" },
	{ id = "passe", texte = "PASS" },
	{ id = "caisses", texte = "CRATES" },
	{ id = "offres", texte = "OFFERS" },
}
local ONGLETS_R = {
	{ id = "pieces", texte = "COINS" },
	{ id = "passe", texte = "PASS" },
	{ id = "skins", texte = "SKIN SHOP" },
	{ id = "offres", texte = "OFFERS" },
}
local PAGES = { "pieces", "passe", "caisses", "offres", "skins" }
local ALIAS = {
	pieces = "pieces", coins = "pieces", passe = "passe", pass = "passe", offres = "offres", offers = "offres",
	caisses = "caisses", crates = "caisses", skins = "skins", ["skin shop"] = "skins", skinshop = "skins",
}

local changerOnglet, majPage, majSkins -- (déclarées plus bas)

---------------------------------------------------------------------------
-- STYLE (Style.lua du lot UI-A : S.titre, S.panneauSombre, S.boutonVert... ; petit secours si une fonction manque)
---------------------------------------------------------------------------
local function encre() return S.ENCRE or Color3.fromRGB(22, 24, 38) end
local function police() return S.POLICE or Enum.Font.FredokaOne end
local function hBouton() return S.tactile() and 48 or 42 end

local function tailleMax(t, max, min)
	local c = t:FindFirstChildOfClass("UITextSizeConstraint") or Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = min or 8
	c.Parent = t
	return t
end

local function rond(o)
	local c = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = o
	return o
end

local function texte(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = police()
	if ep ~= 0 then S.contourTexte(t, ep or 1.5, encre(), 0) end
	return t
end

local function titre(parent, txt, props)
	if S.titre then return S.titre(parent, txt, props) end
	local t = texte(parent, { Text = txt, TextSize = 28 }, 2)
	for k, v in pairs(props or {}) do t[k] = v end
	return t
end

local function panneau(parent, props)
	if S.panneauSombre then return S.panneauSombre(parent, props) end
	local f = S.cadre(parent, { BackgroundColor3 = Color3.fromRGB(26, 30, 44), BackgroundTransparency = 0.1 })
	for k, v in pairs(props or {}) do f[k] = v end
	S.arrondi(f, 16)
	return f
end

local function bouton(sorte, parent, txt, props)
	local f = S["bouton" .. sorte]
	if f then return f(parent, txt, props) end
	local coul = ({ Vert = VERT, Bleu = BLEU, Or = OR, Gris = Color3.fromRGB(70, 76, 96) })[sorte]
	local b = S.boutonAction(parent, txt, coul, props)
	b.Font = police()
	return b
end

local function boutonDans(sorte, parent, txt, propsSupport, taille)
	local sup = S.cadre(parent, { BackgroundTransparency = 1 })
	for k, v in pairs(propsSupport or {}) do sup[k] = v end
	local b = bouton(sorte, sup, txt, { Size = UDim2.fromScale(1, 1), TextSize = taille or 20 })
	-- texte qui rétrécit s'il est trop long (prix, traductions), jamais plus grand que « taille »
	b.TextScaled = true
	tailleMax(b, taille or 20, 9)
	S.marge(b, 0, 8, 0, 8)
	-- (LOBBY v4) et reste sur UNE ligne (avant : « PASSER PREMIUM R$ / 399 » sur deux lignes)
	if S.uneLigne then S.uneLigne(b, taille or 20, 9) end
	return b, sup
end

-- (LOBBY v4) la vitrine du module VITRINE est-elle là ? (sinon : pas de « PREVIEW », rien ne casse)
local function vitrineDispo()
	local V = ctx and ctx.modules and ctx.modules.Vitrine
	return type(V) == "table" and type(V.ouvrir) == "function"
end
-- rend un cadre cliquable : un clic ouvre la vitrine du skin (retour à la boutique en la fermant)
local function clicVitrine(parent, id, props)
	if not vitrineDispo() then return nil end
	local b = S.bouton(parent, { Name = "Vitrine", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", AutoButtonColor = false, ZIndex = 5 })
	S.appliquer(b, props)
	b.Activated:Connect(function()
		if S.vitrine then S.vitrine(ctx, id, "boutique") end
	end)
	return b
end

local function desactiver(b, oui, txt)
	if S.desactiver then
		S.desactiver(b, oui, txt)
		return
	end
	if txt then b.Text = txt end
	b.AutoButtonColor = false
	b.BackgroundTransparency = oui and 0.45 or 0
	b.TextTransparency = oui and 0.35 or 0
end

local function badge(parent, txt, couleur, props)
	if S.badge then return S.badge(parent, txt, couleur, props) end
	local f = S.cadre(parent, { Size = UDim2.fromOffset(28, 28), BackgroundColor3 = couleur or ROUGE, ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 2, encre(), 0)
	texte(f, { Size = UDim2.fromScale(1, 1), Text = txt, TextSize = 14, ZIndex = f.ZIndex + 1 }, 1.2)
	return f
end

local function etiquette(parent, txt, couleur, props)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = couleur, ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 1.5, encre(), 0)
	S.marge(f, 0, 10, 0, 10)
	local t = texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = txt, TextSize = 14, ZIndex = f.ZIndex + 1 }, 1.2)
	return f, t
end

-- cadre à bord dégradé (cartes mises en valeur) : renvoie le bord et le panneau sombre dedans
local function carteBordee(parent, couleurs, props)
	local bord = S.cadre(parent, { BackgroundColor3 = BLANC })
	for k, v in pairs(props or {}) do bord[k] = v end
	S.arrondi(bord, 18)
	local pts = {}
	for i, c in ipairs(couleurs) do
		table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #couleurs - 1), c))
	end
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(pts)
	g.Parent = bord
	local dedans = panneau(bord, { Position = UDim2.fromOffset(3, 3), Size = UDim2.new(1, -6, 1, -6) })
	dedans.BackgroundTransparency = 0
	return bord, dedans
end
local DEG_OR = { Color3.fromRGB(255, 226, 110), OR, Color3.fromRGB(230, 120, 30) }
local DEG_NOEL = { Color3.fromRGB(255, 70, 100), OR, Color3.fromRGB(46, 214, 120) }

-- barre d'onglets (S.onglets ; secours : pilules simples) -> { cadre, choisir(i), badge(i, texte|nil) }
local function barreOnglets(parent, liste, surChoix, props)
	if S.onglets then return S.onglets(parent, liste, surChoix, props) end
	local hB = hBouton()
	local cadre = S.cadre(parent, { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, hB) })
	for k, v in pairs(props or {}) do cadre[k] = v end
	local l = S.liste(cadre, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local boutons = {}
	local api = { cadre = cadre }
	function api.choisir(i)
		for k, b in ipairs(boutons) do
			b.BackgroundColor3 = (k == i) and VERT or CARTE
		end
	end
	function api.badge() end
	for i, nom in ipairs(liste) do
		local b = S.bouton(cadre, { LayoutOrder = i, Size = UDim2.fromOffset(0, hB), AutomaticSize = Enum.AutomaticSize.X, Text = nom, TextSize = 18,
			AutoButtonColor = false, BackgroundColor3 = CARTE })
		b.Font = police()
		S.marge(b, 0, 20, 0, 20)
		rond(b)
		b.Activated:Connect(function()
			S.son("clic")
			api.choisir(i)
			surChoix(i, nom)
		end)
		boutons[i] = b
	end
	api.choisir(1)
	return api
end

-- carte d'objet standard (S.carteObjet ; secours simple)
local function carteObjet(parent, id, props)
	if S.carteObjet then return S.carteObjet(parent, id, props) end
	local o = C.OBJET[id]
	local f = panneau(parent, { Size = props.Size or UDim2.fromScale(1, 1), Position = props.Position or UDim2.new() })
	local vp = Instance.new("ViewportFrame")
	vp.Position = UDim2.fromOffset(6, 6)
	vp.Size = UDim2.new(1, -12, 1, -36)
	vp.BackgroundTransparency = 1
	vp.Parent = f
	S.apercuArme(vp, (o and o.type == "couteau") and "Knife" or "Sheriff", id)
	local n = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -8), Size = UDim2.new(1, -12, 0, 22), Text = o and string.upper(o.nom) or tostring(id),
		TextScaled = true })
	tailleMax(n, 16, 8)
	if o then
		local barre = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -3), Size = UDim2.new(1, -20, 0, 4) })
		S.arrondi(barre, 2)
		S.peindreRarete(barre, o.rarete)
	end
	return { cadre = f, maj = function() end }
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function robux(cle) return "R$ " .. tostring(Et.prixRobux(cle)) end

local function aplatir(r, dest)
	if type(r) ~= "table" then return end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do aplatir(x, dest) end
	else
		table.insert(dest, r)
	end
end

-- anneau (contour) posé sur une carte, sans toucher au style de la carte
local function anneau(parent, couleur, ep)
	local a = S.cadre(parent, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 25 })
	S.arrondi(a, 16)
	S.contour(a, ep or 3, couleur, 0)
	return a
end

---------------------------------------------------------------------------
-- DESSINS (images du lobby ; secours dessinés si une image n'est pas encore envoyée)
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
		o = rond(S.cadre(parent, { BackgroundColor3 = PIECE }))
		S.contour(o, 2, Color3.fromRGB(206, 104, 24), 0)
		rond(S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.62), BackgroundColor3 = Color3.fromRGB(255, 232, 120) }))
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
	niveau = niveau or (n < 200 and 1 or (n < 800 and 2 or (n < 2000 and 3 or (n < 6000 and 4 or 5))))
	niveau = math.clamp(niveau, 1, 5)
	local img = S.img("pieces_" .. niveau)
	if img then return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) end
	local c = carre(parent, 1)
	for _, p in ipairs(TAS[niveau]) do piece(c, p[1], p[2], p[3]) end
	return c
end

-- caisse : son image (celle de sa caisse « base » pour la X2) ou une caisse dessinée à sa couleur
local function dessinCaisse(parent, id)
	local cai = C.CAISSE[id]
	local base = (cai and cai.base) or id
	local img = S.img("caisse_" .. tostring(base))
	local o
	if img then
		o = S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) })
	else
		local caiB = C.CAISSE[base] or cai
		local coul = caiB and caiB.couleur or GRIS
		o = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.86, 0.66), BackgroundColor3 = coul:Lerp(NOIR, 0.4) })
		S.arrondi(o, 8)
		S.contour(o, 2, encre(), 0)
		local couv = S.cadre(o, { Size = UDim2.fromScale(1, 0.36), BackgroundColor3 = coul })
		S.arrondi(couv, 8)
		local sangle = (base == "Noel") and Color3.fromRGB(46, 214, 120) or coul:Lerp(NOIR, 0.62)
		for _, x in ipairs({ 0.22, 0.78 }) do
			S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(0.1, 1), BackgroundColor3 = sangle, ZIndex = 2 })
		end
	end
	if cai and cai.x2 then
		badge(parent, "X2", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), ZIndex = 8 })
	end
	return o
end

-- badge rond avec un texte court (« XP », « +10 »)
local function rondTexte(parent, txt, couleur)
	local c = carre(parent, 0.8)
	c.BackgroundTransparency = 0
	c.BackgroundColor3 = couleur
	rond(c)
	S.contour(c, 2.5, encre(), 0)
	local t = titre(c, txt, { Position = UDim2.fromScale(0.12, 0.22), Size = UDim2.fromScale(0.76, 0.56), TextScaled = true })
	tailleMax(t, 60, 8)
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
	local t = titre(c, "2X", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.84), Size = UDim2.fromScale(0.8, 0.34), TextScaled = true,
		TextColor3 = OR, ZIndex = 3 })
	tailleMax(t, 80, 10)
	return c
end

-- aperçu 3D d'un objet (ou son nom en secours)
local function apercuObjet(parent, id)
	local o = C.OBJET[id]
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = parent
	local e = S.apercuArme(vp, (o and o.type == "couteau") and "Knife" or "Sheriff", id)
	if not e then
		local t = titre(parent, o and string.upper(o.nom) or "?", { Size = UDim2.fromScale(1, 1), TextScaled = true, TextColor3 = S.couleurRarete(o and o.rarete) })
		tailleMax(t, 20, 8)
	end
	return vp, e
end

-- icône d'une récompense ou d'une ligne reçue (parent a déjà sa taille)
local function iconeRecompense(parent, r)
	if type(r) ~= "table" then return end
	if r.t == "objet" then
		apercuObjet(parent, r.id)
	elseif r.t == "caisse" then
		dessinCaisse(parent, r.id)
	elseif r.t == "pieces" then
		tasPieces(parent, tonumber(r.n) or 0)
	elseif r.t == "xp" then
		rondTexte(parent, "XP", Color3.fromRGB(56, 204, 255))
	elseif r.t == "premium" then
		local img = S.img("passe_premium")
		if img then S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) else rondTexte(parent, "PREMIUM", OR) end
	elseif r.t == "paliers" then
		local n = tonumber(r.n) or 1
		local img = S.img(n >= 10 and "saut_10" or "saut_1")
		if img then S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) else rondTexte(parent, "+" .. n, BLEU) end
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
					it.couleurSous = Color3.fromRGB(255, 132, 0)
				else
					it.sous = "NEW!"
					it.couleurSous = VERT
					it.nouveau = o.id
					local num = o.limite and Et.exemplaire(o.limite)
					if num then
						it.sous = C.texteExemplaire(num)
						it.couleurSous = OR
					end
				end
				table.insert(items, it)
			elseif l.t == "premium" then
				table.insert(autres, { r = l, texte = "PREMIUM PASS", sous = apercu and "All Premium rewards" or "UNLOCKED!", couleurSous = OR, couleur = OR })
			elseif l.t == "paliers" then
				local n = tonumber(l.n) or 0
				table.insert(autres, { r = l, texte = (n == 1) and "+1 TIER" or ("+" .. n .. " TIERS"),
					sous = (apercu and "TO TIER " or "NOW TIER ") .. tostring(tonumber(l.niv) or Et.niveau()), couleurSous = BLEU, couleur = BLEU })
			elseif l.t == "x2" then
				table.insert(autres, { r = l, texte = "2X COINS", sous = "FOREVER!", couleurSous = VERT, couleur = OR })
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
			sous = apercu and "ODDS BELOW" or "READY TO OPEN", couleurSous = BLEU, couleur = cai.couleur })
	end
	if pieces > 0 then
		table.insert(res, { r = { t = "pieces", n = pieces }, texte = C.formater(pieces) .. " COINS", couleur = PIECE })
	end
	if xp > 0 then
		table.insert(res, { r = { t = "xp", n = xp }, texte = "+" .. C.formater(xp) .. " XP", couleur = Color3.fromRGB(56, 204, 255) })
	end
	return res
end

-- une carte de gain (la cellule de la grille donne sa taille)
local function carteGain(parent, it, ordre, anime)
	local f = panneau(parent, { LayoutOrder = ordre })
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0.58, -8), BackgroundTransparency = 1 })
	iconeRecompense(zone, it.r)
	if it.rarete then
		local barre = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.58, 2), Size = UDim2.new(1, -24, 0, 4) })
		S.arrondi(barre, 2)
		S.peindreRarete(barre, it.rarete)
	end
	if it.couleur then anneau(f, it.couleur, 2) end
	local nom = texte(f, { Position = UDim2.new(0, 6, 0.58, 8), Size = UDim2.new(1, -12, 0.2, -6), Text = it.texte or "", TextScaled = true, TextWrapped = true })
	tailleMax(nom, 17, 8)
	local sous = texte(f, { Position = UDim2.new(0, 6, 0.78, 0), Size = UDim2.new(1, -12, 0.22, -8), Text = it.sous or "", TextScaled = true, TextWrapped = true,
		TextColor3 = it.couleurSous or GRIS }, 1.2)
	tailleMax(sous, 14, 7)
	if anime then
		local e = f:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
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
	fond.BackgroundTransparency = transparence or 0.35
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = z
	fond.Parent = ctx.gui
	return fond
end

-- boîte centrée (échelle, limitée en taille), petite animation d'entrée
local function boite(parent, maxL, maxH)
	local b = panneau(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.8, 0.86), ZIndex = 2 })
	b.Active = true
	b.BackgroundTransparency = 0.02
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(maxL, maxH)
	lim.Parent = b
	local e = b:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	e.Scale = 0.8
	e.Parent = b
	S.tween(e, 0.25, { Scale = 1 }, Enum.EasingStyle.Back)
	return b
end

---------------------------------------------------------------------------
-- ÉCRAN DES GAINS (« THANK YOU! », récompenses du passe...)
---------------------------------------------------------------------------
function M.ecranGains(titreEcran, sousTitre, lignes)
	local items = resumer(type(lignes) == "table" and lignes or {}, false)
	if #items == 0 then return end
	local hB = hBouton()
	if U.gains and U.gains.Parent then U.gains:Destroy() end
	local fond = voile(86, 0.25)
	U.gains = fond
	local function fermer()
		if fond.Parent then fond:Destroy() end
	end
	-- rayons dorés qui tournent derrière
	local centre = S.cadre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(2, 2), BackgroundTransparency = 1, ZIndex = 1 })
	local rayons = {}
	for k = 1, 6 do
		local r = S.cadre(centre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(90, 1500),
			BackgroundColor3 = OR, BackgroundTransparency = 0.6, Rotation = k * 30 })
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
	local b = boite(fond, 780, 560)
	-- titre qui rebondit
	local t = titre(b, titreEcran or "YOU GOT", { Position = UDim2.fromOffset(20, 16), Size = UDim2.new(1, -40, 0, 50), TextScaled = true, TextColor3 = OR, ZIndex = 3 })
	tailleMax(t, 46, 16)
	local te = Instance.new("UIScale")
	te.Scale = 1.5
	te.Parent = t
	TweenService:Create(te, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.1), { Scale = 1 }):Play()
	local st = texte(b, { Position = UDim2.fromOffset(20, 68), Size = UDim2.new(1, -40, 0, 22), Text = sousTitre or "", TextScaled = true, TextColor3 = GRIS, ZIndex = 3 }, 1)
	tailleMax(st, 17, 9)
	-- les gains
	local zone = S.defilante(b, { Position = UDim2.fromOffset(16, 98), Size = UDim2.new(1, -32, 1, -(98 + hB + 30)), ZIndex = 3 })
	S.marge(zone, 8, 4, 8, 4)
	local g = S.grille(zone, UDim2.fromOffset(156, 190), UDim2.fromOffset(12, 12))
	g.HorizontalAlignment = Enum.HorizontalAlignment.Center
	for i, it in ipairs(items) do carteGain(zone, it, i, true) end
	-- boutons : une action utile (ouvrir la caisse / voir l'arme) + AWESOME!
	local bas = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -32, 0, hB + 8), BackgroundTransparency = 1, ZIndex = 3 })
	local l = S.liste(bas, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local caisse, objet
	for _, it in ipairs(items) do
		caisse = caisse or it.caisse
		objet = objet or it.nouveau
	end
	if caisse then
		local b2 = boutonDans("Bleu", bas, "OPEN CRATE", { LayoutOrder = 1, Size = UDim2.fromOffset(220, hB + 8) }, 20)
		b2.Activated:Connect(function()
			fermer()
			ctx.ouvrir("caisses", { caisse = caisse })
		end)
	elseif objet then
		local b2 = boutonDans("Bleu", bas, "SEE IT", { LayoutOrder = 1, Size = UDim2.fromOffset(220, hB + 8) }, 20)
		b2.Activated:Connect(function()
			fermer()
			ctx.ouvrir("inventaire", { id = objet })
		end)
	end
	local ok = boutonDans("Vert", bas, "AWESOME!", { LayoutOrder = 2, Size = UDim2.fromOffset(220, hB + 8) }, 22)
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
		if reste > 0 then table.insert(lignes, { t = "pieces", n = reste * (tonumber(C.ECO.PIECES_PALIER_EN_TROP) or 0) }) end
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

-- liste compacte des chances d'une caisse (action Cotes : { { id, rarete, pct, possede }, ... })
local function afficherCotes(parent, liste)
	local g = S.grille(parent, UDim2.new(1 / 3, -8, 0, 32), UDim2.fromOffset(8, 6))
	g.SortOrder = Enum.SortOrder.LayoutOrder
	for i, e in ipairs(liste) do
		if type(e) == "table" then
			local o = C.OBJET[e.id]
			local f = S.cadre(parent, { LayoutOrder = i, BackgroundColor3 = CARTE })
			S.arrondi(f, 8)
			local barre = S.cadre(f, { Size = UDim2.new(0, 6, 1, 0) })
			S.arrondi(barre, 3)
			S.peindreRarete(barre, e.rarete)
			-- (LOBBY v4) un LOT (« L_COINS_100 ») a aussi son nom (« 100 COINS ») : S.nomObjet lit le catalogue
			local nomE = S.nomObjet and S.nomObjet(e.id) or (o and string.upper(o.nom) or tostring(e.id))
			local nom = texte(f, { Position = UDim2.fromOffset(13, 0), Size = UDim2.new(1, -84, 1, 0), Text = nomE .. (e.possede and "  (OWNED)" or ""),
				TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = e.possede and GRIS or BLANC }, 1)
			tailleMax(nom, 14, 7)
			local pct = texte(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -8, 0, 0), Size = UDim2.new(0, 66, 1, 0), Text = C.formaterPct(tonumber(e.pct) or 0),
				TextSize = 15, TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = S.couleurRarete(e.rarete):Lerp(BLANC, 0.35) }, 1.2)
			pct.TextScaled = false
		end
	end
end

local function titreSection(parent, txt, ordre)
	local t = texte(parent, { LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, 26), Text = txt, TextSize = 19, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left }, 1.5)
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
	local fond = voile(84, 0.35)
	U.fiche = fond
	local b = boite(fond, 840, 640)
	local t = titre(b, string.upper(p.nom), { Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -220, 0, 38), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
	tailleMax(t, 32, 12)
	local prix = titre(b, robux(cle), { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -20, 0, 14), Size = UDim2.fromOffset(180, 38), TextScaled = true,
		TextColor3 = VERT, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 3 })
	tailleMax(prix, 32, 12)
	local lignes, sous = contenuProduit(p)
	local st = texte(b, { Position = UDim2.fromOffset(20, 54), Size = UDim2.new(1, -40, 0, 22), Text = sous or "", TextScaled = true, TextColor3 = GRIS,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 1)
	tailleMax(st, 16, 8)
	-- contenu qui défile
	local zone = S.defilante(b, { Position = UDim2.fromOffset(14, 84), Size = UDim2.new(1, -28, 1, -(84 + hB + 30)), ZIndex = 3 })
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
		S.grille(gr, UDim2.fromOffset(128, 156), UDim2.fromOffset(10, 10))
		for i, it in ipairs(items) do carteGain(gr, it, i, false) end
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
			desactiver(achat, false, "BUY  " .. robux(cle))
		end
	end
	for _, id in ipairs(ids) do
		local cai = C.CAISSE[id]
		titreSection(zone, (cai and cai.nom or tostring(id)) .. "  -  ODDS", suivant())
		local gr = S.cadre(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
		local attente = texte(gr, { Size = UDim2.new(1, 0, 0, 26), Text = "Loading the odds...", TextSize = 16, TextColor3 = GRIS }, 1)
		task.spawn(function()
			local ok, res = Et.action("Cotes", id)
			if not fond.Parent then return end
			attente:Destroy()
			if ok and type(res) == "table" and #res > 0 then
				afficherCotes(gr, res)
				aCharger -= 1
				pret()
			else
				texte(gr, { Size = UDim2.new(1, 0, 0, 26), Text = "Could not load the odds. Close and try again.", TextSize = 16, TextColor3 = ROUGE }, 1)
			end
		end)
	end
	if #ids > 0 then
		local note = texte(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 22), Text = "A duplicate gives you coins back.", TextSize = 15,
			TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
		tailleMax(note, 15, 8)
	end
	-- boutons
	local bas = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), BackgroundTransparency = 1, ZIndex = 3 })
	local annuler = boutonDans("Gris", bas, "CANCEL", { Size = UDim2.new(0.4, -6, 1, 0) }, 20)
	annuler:SetAttribute("SonBouton", "Retour") -- (LOBBY v3) son « retour » (SonsBoutons)
	local sAchat
	achat, sAchat = boutonDans("Vert", bas, "LOADING ODDS...", { Position = UDim2.new(0.4, 6, 0, 0), Size = UDim2.new(0.6, -6, 1, 0) }, 22)
	desactiver(achat, true, "LOADING ODDS...")
	pret()
	annuler.Activated:Connect(fermerFiche)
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
	return sAchat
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
-- PAGE COINS : 5 grosses cartes (tas de pièces, montant, un prix)
---------------------------------------------------------------------------
local function cartePieces(parent, i, p, bonus, nb, meilleur)
	local hB = hBouton()
	local f = panneau(parent, { LayoutOrder = i, Size = UDim2.new(1 / nb, -14, 1, -26) })
	if meilleur then
		anneau(f, OR, 3)
		etiquette(f, "BEST VALUE", OR, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	elseif bonus > 0 then
		etiquette(f, "+" .. bonus .. "% MORE", VERT, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	end
	-- du bas vers le haut : le prix, « COINS », le montant ; l'image prend le reste
	local b = boutonDans("Vert", f, robux(p.cle), { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -20, 0, hB + 8) }, 22)
	b.Activated:Connect(function() acheter(p.cle) end)
	local y = 12 + hB + 8 + 6
	texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 18), Text = "COINS", TextSize = 15, TextColor3 = GRIS }, 1)
	y += 18
	local montant = titre(f, C.formater(p.n), { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 42), TextScaled = true,
		TextColor3 = PIECE })
	tailleMax(montant, 40, 14)
	y += 46
	local zone = S.cadre(f, { Position = UDim2.fromOffset(12, 22), Size = UDim2.new(1, -24, 1, -(22 + y)), BackgroundTransparency = 1 })
	local c = carre(zone, 1)
	tasPieces(c, p.n, i)
end

local function pagePieces(page)
	local l = S.liste(page, 14, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local packs = {}
	for _, p in ipairs(C.PRODUITS) do
		if p.type == "pieces" then table.insert(packs, p) end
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
-- PAGE PASS : la carte PREMIUM PASS (le WYRMFIRE en héros) + les paliers à acheter
---------------------------------------------------------------------------
local INFOS_PASSE = {
	PASS_PREMIUM_PLUS = { titre = "PREMIUM + 10 TIERS", image = { t = "premium" } },
	PALIER_1 = { titre = "+1 TIER", image = { t = "paliers", n = 1 } },
	PALIER_10 = { titre = "+10 TIERS", image = { t = "paliers", n = 10 } },
}

local function cartePremium(page)
	local hB = hBouton()
	local prem = Et.etat.prem == true
	local _, c = carteBordee(page, DEG_OR, { Size = UDim2.new(0.56, -8, 1, 0) })
	local t = titre(c, "PREMIUM PASS", { Position = UDim2.fromOffset(18, 12), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(t, 38, 14)
	local st = texte(c, { Position = UDim2.fromOffset(18, 52), Size = UDim2.new(1, -36, 0, 20), Text = C.PASSE.NOM .. "  -  a reward on every tier!", TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left }, 1.2)
	tailleMax(st, 17, 8)
	-- bas (du bas vers le haut) : achat, couteaux et pièces, les autres skins en petit ; le WYRMFIRE prend le reste
	local y = 14
	if prem then
		local tag = boutonDans("Gris", c, "PREMIUM ACTIVE", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, hB + 8) }, 20)
		desactiver(tag, true, "PREMIUM ACTIVE")
	elseif Et.produitVisible("PASS_PREMIUM") then
		local b = boutonDans("Or", c, "GET PREMIUM  " .. robux("PASS_PREMIUM"), { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y),
			Size = UDim2.new(1, -28, 0, hB + 8) }, 22)
		b.Activated:Connect(function() acheter("PASS_PREMIUM") end)
	end
	y += hB + 8 + 8
	-- (LOBBY v4) ce qu'il y a EN PLUS sur la piste premium, lu dans C.PASSE (ménage des skins : plus de couteaux
	-- au passe -> on ne parle que des pièces ; rien si la piste n'en a pas)
	local txtPlus = nil
	if PREMIUM.couteaux > 0 then
		txtPlus = "+ " .. PREMIUM.couteaux .. " knives and " .. C.formater(PREMIUM.pieces) .. " coins!"
	elseif PREMIUM.pieces > 0 then
		txtPlus = "+ " .. C.formater(PREMIUM.pieces) .. " COINS"
	end
	if txtPlus then
		local plus = texte(c, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, 24),
			Text = txtPlus, TextScaled = true, TextColor3 = Color3.fromRGB(255, 226, 120) }, 1.5)
		tailleMax(plus, 20, 9)
		y += 24 + 6
	end
	-- les autres skins de Sheriff de la piste premium (petits aperçus)
	local autres = {}
	for _, id in ipairs(PREMIUM.skins) do
		if id ~= OBJ_ID then table.insert(autres, id) end
	end
	if #autres > 0 then
		local rang = S.cadre(c, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, 64), BackgroundTransparency = 1 })
		local l = S.liste(rang, 8, true, Enum.HorizontalAlignment.Center)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		for i, id in ipairs(autres) do
			local o = C.OBJET[id]
			local cell = S.cadre(rang, { LayoutOrder = i, Size = UDim2.new(1 / #autres, -8, 1, 0), BackgroundColor3 = CARTE, BackgroundTransparency = 0.2 })
			S.arrondi(cell, 10)
			if o then
				local barre = S.cadre(cell, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -3), Size = UDim2.new(1, -14, 0, 3), ZIndex = 2 })
				S.arrondi(barre, 2)
				S.peindreRarete(barre, o.rarete)
			end
			apercuObjet(cell, id)
			clicVitrine(cell, id) -- (LOBBY v4) un clic : sa vitrine
		end
		y += 64 + 8
	end
	-- le héros : le WYRMFIRE (palier 50 premium), avec TIER 50 et ONLY IN THE BATTLE PASS
	local o = C.OBJET[OBJ_ID]
	local heros = S.cadre(c, { Position = UDim2.fromOffset(14, 78), Size = UDim2.new(1, -28, 1, -(78 + y)), BackgroundTransparency = 1 })
	if o then
		local halo = rond(S.cadre(heros, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromScale(0.7, 0.7),
			SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = S.couleurRarete(o.rarete), BackgroundTransparency = 0.8 }))
		halo.ZIndex = 1
		local vp = S.cadre(heros, { Size = UDim2.new(1, 0, 1, -28), BackgroundTransparency = 1 })
		apercuObjet(vp, OBJ_ID)
		-- (LOBBY v4) un clic sur le WYRMFIRE : sa vitrine (ses animations, ses sons) ; « PREVIEW » le dit
		if clicVitrine(vp, OBJ_ID) then
			etiquette(heros, "PREVIEW", BLEU, { Position = UDim2.fromOffset(0, 0), ZIndex = 6 })
		end
		local ligne = S.cadre(heros, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, 26), BackgroundTransparency = 1 })
		local l = S.liste(ligne, 8, true, Enum.HorizontalAlignment.Center)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		etiquette(ligne, "TIER " .. tostring(OBJ_PALIER), OR, { LayoutOrder = 1, ZIndex = 3 })
		texte(ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, Text = string.upper(o.nom), TextSize = 22 }, 2)
		texte(ligne, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, Text = "ONLY IN THE BATTLE PASS", TextSize = 14,
			TextColor3 = Color3.fromRGB(255, 226, 120) }, 1.2)
	end
end

local function ligneOffre(parent, ordre, cle)
	local info = INFOS_PASSE[cle]
	local hB = hBouton()
	local f = panneau(parent, { LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, hB + 30) })
	local ic = S.cadre(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 10, 0.5, 0), Size = UDim2.fromOffset(hB + 16, hB + 16), BackgroundTransparency = 1 })
	iconeRecompense(ic, info.image)
	local t = titre(f, info.titre, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, hB + 36, 0.5, 0), Size = UDim2.new(1, -(hB + 36 + 170), 0, 30),
		TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(t, 24, 10)
	local b = boutonDans("Vert", f, robux(cle), { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(150, hB + 6) }, 20)
	b.Activated:Connect(function() acheter(cle) end)
end

local function pagePasse(page)
	local hB = hBouton()
	cartePremium(page)
	local dr = S.cadre(page, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.44, -8, 1, 0), BackgroundTransparency = 1 })
	S.liste(dr, 12)
	local nb = 0
	for i, cle in ipairs({ "PASS_PREMIUM_PLUS", "PALIER_1", "PALIER_10" }) do
		if Et.produitVisible(cle) then
			ligneOffre(dr, i, cle)
			nb += 1
		end
	end
	if nb == 0 then
		local t = texte(dr, { LayoutOrder = 5, Size = UDim2.new(1, 0, 0, 60), Text = (Et.niveau() >= C.PASSE.PALIERS_MAX) and "You reached the MAX TIER. Well done!"
			or "Play matches to earn XP and climb tiers!", TextScaled = true, TextWrapped = true, TextColor3 = GRIS }, 1)
		tailleMax(t, 20, 10)
	end
	local voir = boutonDans("Bleu", dr, "OPEN BATTLE PASS", { LayoutOrder = 10, Size = UDim2.new(1, 0, 0, hB + 8) }, 20)
	voir.Activated:Connect(function() ctx.ouvrir("passe") end)
end

---------------------------------------------------------------------------
-- PAGE OFFERS : STARTER PACK + 2X COINS
---------------------------------------------------------------------------
local function carteStarter(parent, p, pris)
	local hB = hBouton()
	local bord, f = carteBordee(parent, { Color3.fromRGB(110, 190, 255), BLEU, Color3.fromRGB(40, 70, 200) }, { LayoutOrder = 1, Size = UDim2.new(0.5, -10, 1, -20) })
	if not pris then etiquette(bord, "ONE TIME ONLY", ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 }) end
	local t = titre(f, "STARTER PACK", { Position = UDim2.fromOffset(18, 18), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = OR })
	tailleMax(t, 38, 14)
	local st = texte(f, { Position = UDim2.fromOffset(18, 60), Size = UDim2.new(1, -36, 0, 20), Text = "The best way to start!", TextScaled = true }, 1.2)
	tailleMax(st, 18, 8)
	-- le contenu du pack (icônes + nom court)
	local liste = {}
	for _, r in ipairs(p.liste or {}) do aplatir(r, liste) end
	local rang = S.cadre(f, { Position = UDim2.fromOffset(14, 92), Size = UDim2.new(1, -28, 1, -(92 + hB + 30)), BackgroundTransparency = 1 })
	local l = S.liste(rang, 10, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i, r in ipairs(liste) do
		local cell = S.cadre(rang, { LayoutOrder = i, Size = UDim2.new(1 / math.max(1, #liste), -10, 1, 0), BackgroundColor3 = CARTE, BackgroundTransparency = 0.2 })
		S.arrondi(cell, 12)
		local z = S.cadre(cell, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -50), BackgroundTransparency = 1 })
		iconeRecompense(carre(z, 1), r)
		local o = r.t == "objet" and C.OBJET[r.id] or nil
		local txt = C.texteRecompense(r) .. (o and (o.type == "couteau" and " KNIFE" or " SHERIFF") or "")
		local n = texte(cell, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -8), Size = UDim2.new(1, -12, 0, 36), Text = txt, TextScaled = true,
			TextWrapped = true }, 1.2)
		tailleMax(n, 16, 8)
		if o then
			local barre = S.cadre(cell, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -46), Size = UDim2.new(1, -16, 0, 3) })
			S.arrondi(barre, 2)
			S.peindreRarete(barre, o.rarete)
		end
	end
	if pris then
		local tag = boutonDans("Gris", f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8) }, 20)
		desactiver(tag, true, "OWNED")
	else
		local b = boutonDans("Vert", f, "BUY  " .. robux(p.cle), { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8) }, 22)
		b.Activated:Connect(function() acheter(p.cle) end)
	end
end

local function carteX2(parent, p, possede)
	local hB = hBouton()
	local _, f = carteBordee(parent, DEG_OR, { LayoutOrder = 2, Size = UDim2.new(0.5, -10, 1, -20) })
	local t = titre(f, "2X COINS", { Position = UDim2.fromOffset(18, 18), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = OR })
	tailleMax(t, 38, 14)
	local st = texte(f, { Position = UDim2.fromOffset(18, 60), Size = UDim2.new(1, -36, 0, 20), Text = "Win double coins in every match. Forever!", TextScaled = true }, 1.2)
	tailleMax(st, 18, 8)
	local z = S.cadre(f, { Position = UDim2.fromOffset(16, 92), Size = UDim2.new(1, -32, 1, -(92 + hB + 30)), BackgroundTransparency = 1 })
	dessinX2(z)
	if possede then
		local tag = boutonDans("Gris", f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8) }, 20)
		desactiver(tag, true, "OWNED")
	else
		local b = boutonDans("Vert", f, "BUY  " .. robux(p.cle), { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8) }, 22)
		b.Activated:Connect(function() acheter(p.cle) end)
	end
end

local function pageOffres(page)
	local l = S.liste(page, 20, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local sp = C.PRODUIT.STARTER_PACK
	local pris = type(Et.etat.off) == "table" and Et.etat.off.STARTER_PACK == true
	if sp and (pris or Et.produitVisible("STARTER_PACK")) then carteStarter(page, sp, pris) end
	local x2 = C.PRODUIT.X2_COINS
	if x2 then carteX2(page, x2, Et.etat.x2 == true) end
end

---------------------------------------------------------------------------
-- PAGE CRATES (Robux) : image, nom, un prix + ODDS (chances AVANT l'achat) ; la CHRISTMAS CRATE mise en valeur
---------------------------------------------------------------------------
local function carteCaisseShop(parent, i, cai, poids)
	local hB = hBouton()
	local noel = cai.evenement == "noel"
	local bord, f
	if noel then
		bord, f = carteBordee(parent, DEG_NOEL, { LayoutOrder = i, Size = UDim2.new(poids, -14, 1, -26) })
		etiquette(bord, "WINTER 2026", ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	else
		f = panneau(parent, { LayoutOrder = i, Size = UDim2.new(poids, -14, 1, -26) })
	end
	-- du bas vers le haut : prix + ODDS, (Noël : HOLLYQUILL restants), accroche, nom ; l'image prend le reste
	local y = 12
	local rangee = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -20, 0, hB + 6), BackgroundTransparency = 1 })
	local prix = boutonDans("Vert", rangee, robux(cai.produit), { Size = UDim2.new(0.6, -4, 1, 0) }, 19)
	prix.Activated:Connect(function() acheter(cai.produit) end)
	local odds = boutonDans("Bleu", rangee, "ODDS", { Position = UDim2.new(0.6, 4, 0, 0), Size = UDim2.new(0.4, -4, 1, 0) }, 16)
	odds.Activated:Connect(function() ctx.ouvrir("caisses", { caisse = cai.id, cotes = true }) end)
	y += hB + 6 + 8
	if noel then
		local g = type(Et.global.noel) == "table" and Et.global.noel or {}
		local reste, lim = tonumber(g.restants), tonumber(g.limite) or C.NOEL.LIMITE
		local txt = (reste and reste <= 0) and "HOLLYQUILL: SOLD OUT" or ("HOLLYQUILL LEFT: " .. (reste and tostring(reste) or "?") .. " / " .. lim)
		local c = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 20), Text = txt, TextScaled = true,
			TextColor3 = OR }, 1.5)
		tailleMax(c, 16, 7)
		y += 24
	end
	local acc = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 18), Text = cai.accroche or "", TextScaled = true,
		TextColor3 = GRIS }, 1)
	tailleMax(acc, 15, 7)
	y += 20
	local nom = titre(f, cai.nom, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 30), TextScaled = true })
	tailleMax(nom, 24, 9)
	y += 34
	local haut = noel and 18 or 12
	local zone = S.cadre(f, { Position = UDim2.fromOffset(10, haut), Size = UDim2.new(1, -20, 1, -(haut + y)), BackgroundTransparency = 1 })
	-- halo de la couleur de la caisse derrière l'image
	local halo = rond(S.cadre(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.85, 0.85),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = cai.couleur, BackgroundTransparency = 0.8 }))
	halo.ZIndex = 1
	dessinCaisse(carre(zone, 1), cai.id)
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
		local t = texte(page, { Size = UDim2.fromScale(1, 1), Text = "No crates for sale right now.", TextSize = 22, TextColor3 = GRIS }, 1.5)
		t.TextScaled = false
		return
	end
	-- la CHRISTMAS CRATE compte pour 1,4 carte (plus large)
	local total = 0
	for _, cai in ipairs(liste) do total += (cai.evenement == "noel") and 1.4 or 1 end
	local l = S.liste(page, 14, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i, cai in ipairs(liste) do
		local poids = ((cai.evenement == "noel") and 1.4 or 1) / total
		carteCaisseShop(page, i, cai, poids)
	end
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
	local c = { o = o }
	local f = S.cadre(parent, { BackgroundTransparency = 1, Visible = false })
	c.cadre = f
	-- (LOBBY v4) un clic sur la carte : la vitrine du skin (s'il n'y a pas de vitrine, rien ne se passe, comme avant)
	carteObjet(f, o.id, { Size = UDim2.new(1, 0, 1, -(hB + 30)), surClic = vitrineDispo() and function() S.vitrine(ctx, o.id, "boutique") end or nil })
	-- prix (pièce + nombre) puis le bouton
	local ligne = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -(hB + 4)), Size = UDim2.new(1, 0, 0, 24), BackgroundTransparency = 1 })
	local l = S.liste(ligne, 4, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.icPiece(ligne, 20, { LayoutOrder = 1 })
	local prix = C.RARETE[o.rarete] and C.RARETE[o.rarete].direct or 0
	texte(ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, Text = C.formater(prix), TextSize = 18, TextColor3 = PIECE }, 1.5)
	c.prix = prix
	c.bAcheter, c.sAcheter = boutonDans("Vert", f, "BUY", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, hB) }, 18)
	c.bAcheter.Activated:Connect(function() acheterSkin(o) end)
	c.anneau = anneau(f, VERT, 2)
	c.anneau.Size = UDim2.new(1, 0, 1, -(hB + 30))
	c.anneau.Visible = false
	return c
end

local function construireSkins(page)
	local hB = hBouton()
	local note = texte(page, { Size = UDim2.new(1, 0, 0, 24), Text = "Crates can't be bought in your country, so you can buy skins here with coins!",
		TextScaled = true, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
	tailleMax(note, 16, 8)
	local g = S.defilante(page, { Position = UDim2.fromOffset(0, 32), Size = UDim2.new(1, 0, 1, -32) })
	S.marge(g, 6, 8, 10, 8)
	local gl = S.grille(g, UDim2.fromOffset(150, 178 + hB + 30), UDim2.fromOffset(12, 14))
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
		if aMoi then
			desactiver(c.bAcheter, true, "OWNED")
		elseif pieces < c.prix then
			desactiver(c.bAcheter, true, "NEED " .. C.formater(c.prix - pieces))
		else
			desactiver(c.bAcheter, false, "BUY")
		end
		c.anneau.Visible = aMoi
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

-- barre d'onglets : refaite si le joueur passe en « pays restreint » (CRATES <-> SKIN SHOP)
local function construireBarre()
	local restr = Et.restreint()
	if U.barre and U.barreRestr == restr then return end
	if U.barre and U.barre.cadre then U.barre.cadre:Destroy() end
	U.barreRestr = restr
	U.listeOnglets = restr and ONGLETS_R or ONGLETS_N
	local noms = {}
	for i, def in ipairs(U.listeOnglets) do noms[i] = def.texte end
	U.barre = barreOnglets(U.haut, noms, function(i)
		if synchro or not construit then return end
		local def = U.listeOnglets[i]
		if def then changerOnglet(def.id, true) end
	end, { Position = UDim2.new(), Size = UDim2.new(1, -250, 1, 0) })
	U.ongletBarre = nil
end

local function appliquerOnglets()
	construireBarre()
	local restr = Et.restreint()
	if onglet == "caisses" and restr then onglet = "skins" end
	if onglet == "skins" and not restr then onglet = "caisses" end
	local idx = 1
	for i, def in ipairs(U.listeOnglets) do
		if def.id == onglet then idx = i end
	end
	if U.ongletBarre ~= idx then
		U.ongletBarre = idx
		synchro = true
		U.barre.choisir(idx)
		synchro = false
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

changerOnglet = function(nom, depuisBarre)
	onglet = ALIAS[string.lower(tostring(nom or ""))] or onglet
	if depuisBarre then
		for i, def in ipairs(U.listeOnglets or {}) do
			if def.id == onglet then U.ongletBarre = i end
		end
	end
	majPage()
end

local function construire(contenu)
	local hB = hBouton()
	local hHaut = hB + 8
	U.haut = S.cadre(contenu, { Size = UDim2.new(1, 0, 0, hHaut), BackgroundTransparency = 1 })
	-- solde de pièces (haut droite)
	local solde = S.cadre(U.haut, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 0, 0.5, 0), Size = UDim2.fromOffset(0, hB - 4),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = Color3.fromRGB(26, 30, 44), BackgroundTransparency = 0.1 })
	rond(solde)
	S.marge(solde, 0, 18, 0, 8)
	local ls = S.liste(solde, 8, true)
	ls.VerticalAlignment = Enum.VerticalAlignment.Center
	S.icPiece(solde, hB - 14, { LayoutOrder = 1 })
	U.solde = titre(solde, "0", { LayoutOrder = 2, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, TextColor3 = PIECE })
	U.solde.TextScaled = false
	U.solde.TextSize = 24
	-- pages
	local y = hHaut + 18
	local zp = S.cadre(contenu, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -y), BackgroundTransparency = 1 })
	U.pages = {}
	for _, id in ipairs(PAGES) do
		U.pages[id] = S.cadre(zp, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	end
	construit = true
	construireBarre()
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
	if type(C.PASSE.OBJECTIF) == "table" then
		OBJ_ID = C.PASSE.OBJECTIF.id or OBJ_ID
		OBJ_PALIER = tonumber(C.PASSE.OBJECTIF.palier) or C.PASSE.PALIERS_MAX
	end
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
		titre = "SHOP", icone = "menu_boutique", largeur = 1180, hauteur = 720, couleur = VERT,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function(args)
			if not construit then return end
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
