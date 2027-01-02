--[[
	SIX SHOTS — LOBBY : BOUTIQUE (ModuleScript, enfant du LocalScript ClientLobby)
	v2 du 2026-12-12 (mission LOBBY v2, lot UI-B) : DA d'Arène, « juste milieu ».
	v5 du 2026-12-13 (mission LOBBY v5, agent BOUTIQUE ; contrat docs/lobby_v5/CONTRAT_BOUTIQUE.md, compte rendu
	docs/lobby_v5/boutique/COMPTE_RENDU.md) : le menu SHOP devient la VITRINE du jeu (demande du user : « beaucoup plus
	attractive »), dans la même grammaire que les autres menus (Style.lua) en plus riche :
	  - un RAIL d'onglets à gauche (icône + mot) : FEATURED (accueil), CRATES (SKIN SHOP en pays restreint), LUCK, VIP,
	    COLORS, PASS, COINS, OFFERS ; une rubrique sans rien à vendre ne s'affiche pas (ex. LUCK en pays restreint) ;
	  - dans l'en-tête du panneau : le solde de pièces et, s'il y en a une, la LUCK active avec son minuteur ;
	  - des cartes de tailles différentes selon l'importance, fonds dégradés teintés, liserés, reflets qui passent,
	    halos, étincelles, rayons, les vraies caisses et les vraies armes en 3D, apparition et survol animés
	    (briques : module BoutiqueDeco) ;
	  - les rubriques neuves FEATURED (bannière qui tourne entre les offres phares), LUCK (formules, minuteur, fiche
	    DETAILS avec les chances de chaque caisse sans / avec), VIP et COLORS (couleurs de skin à 10 R$) : module
	    BoutiquePages.
	Pages gardées (refaites au visuel) : COINS (5 packs, « +x% MORE », « BEST VALUE » calculés), PASS (PREMIUM PASS +
	paliers), CRATES (les caisses en Robux, prix + ODDS ; la CHRISTMAS CRATE en grand pendant Noël), OFFERS (STARTER
	PACK, 2X COINS, VIP), SKIN SHOP (pays où les caisses payantes sont interdites : skins en pièces, AcheterDirect).
	Prix Robux tous lus dans C.PRODUITS (aucun chiffre en dur), écrits avec l'icône Robux maison (secours « R$ 99 »).
	Un produit pas Et.produitVisible est caché (ou marqué OWNED s'il est déjà pris).
	RÈGLE ROBLOX : tout produit « aleatoire » (caisses, paliers, Starter Pack, LUCK...) passe par la FICHE D'ACHAT
	(M.ficheAchat ; la LUCK : sa fiche DETAILS) : ce qu'on reçoit + les chances en % AVANT le bouton BUY.
	Écrans partagés (utilisés aussi par le module Passe) :
	  - M.ecranGains(titre, sousTitre, lignes) : grand écran « THANK YOU! » / récompenses (lignes du serveur) ;
	  - M.ficheAchat(cle) : fiche d'achat d'un produit Robux.
	Arguments d'ouverture : ctx.ouvrir("boutique", { onglet = "vedette" | "caisses" | "luck" | "vip" | "couleurs" |
	"passe" | "pieces" | "offres" | "skins" }) ; les noms anglais (« COINS », « CRATES », « LUCK », « COLORS »...) marchent
	aussi.
]]

local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local TweenService = game:GetService("TweenService")

local M = {}

local C, S, Et, P, ctx
local D, Pg -- BoutiqueDeco, BoutiquePages
local U = {}
local construit = false
local onglet = "vedette"
local occupe = false
local signatures = {}      -- [page] = état qui a servi à la construire (on ne la refait que s'il change)
local cartesSkins = {}     -- [id] = carte du SKIN SHOP (créées une seule fois)
local merciEnAttente = {}  -- achats reçus pendant un match (écran THANK YOU au retour dans le lobby)
local vus = {}             -- rubriques neuves déjà ouvertes (la pastille « NEW » s'en va)
local PREMIUM = { skins = {} }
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
local LARGEUR_RAIL = 184

-- rubriques du rail (dans l'ordre) ; neuve = pastille « NEW » tant qu'on ne l'a pas ouverte
local RUBRIQUES = {
	{ id = "vedette", texte = "FEATURED" },
	{ id = "bundles", texte = "BUNDLES", neuve = true }, -- (2027-01-02, demande du user) seulement quand il y en a (Et.bundles)
	{ id = "caisses", texte = "CRATES" },
	{ id = "luck", texte = "LUCK", neuve = true },
	{ id = "vip", texte = "VIP", neuve = true },
	{ id = "couleurs", texte = "COLORS", neuve = true },
	{ id = "passe", texte = "PASS" },
	{ id = "pieces", texte = "COINS" },
	{ id = "offres", texte = "OFFERS" },
}
local PAGES = { "vedette", "bundles", "caisses", "skins", "luck", "vip", "couleurs", "passe", "pieces", "offres" }
local ALIAS = {
	vedette = "vedette", featured = "vedette", home = "vedette", accueil = "vedette",
	pieces = "pieces", coins = "pieces", passe = "passe", pass = "passe", offres = "offres", offers = "offres",
	caisses = "caisses", crates = "caisses", skins = "skins", ["skin shop"] = "skins", skinshop = "skins",
	luck = "luck", chance = "luck", vip = "vip", couleurs = "couleurs", couleur = "couleurs", colors = "couleurs", colours = "couleurs",
	bundles = "bundles", bundle = "bundles", packs = "bundles",
}

local changerOnglet, majPage, majSkins, majAnim -- (déclarées plus bas)

---------------------------------------------------------------------------
-- STYLE (Style.lua : S.titre, S.panneauSombre, S.boutonVert... ; petit secours si une fonction manque)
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

-- bouton de prix en Robux (icône maison) dans un support ; renvoie le bouton
local function boutonPrixDans(parent, cle, propsSupport, sorte, prefixe, taille)
	local sup = S.cadre(parent, { BackgroundTransparency = 1 })
	S.appliquer(sup, propsSupport)
	local b = D.boutonPrix(sup, Et.prixRobux(cle), { Size = UDim2.fromScale(1, 1) }, sorte, prefixe, taille)
	return b, sup
end

-- (LOBBY v4) la vitrine du module VITRINE est-elle là ? (sinon : pas de « PREVIEW », rien ne casse)
local function vitrineDispo()
	local V = ctx and ctx.modules and ctx.modules.Vitrine
	return type(V) == "table" and type(V.ouvrir) == "function"
end
-- rend un cadre cliquable : un clic ouvre la vitrine du skin (retour à la boutique en la fermant)
local function clicVitrine(parent, id, props, genre)
	if not vitrineDispo() then return nil end
	local b = S.bouton(parent, { Name = "Vitrine", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", AutoButtonColor = false, ZIndex = 5 })
	S.appliquer(b, props)
	b.Activated:Connect(function()
		if S.vitrine then S.vitrine(ctx, id, "boutique", genre) end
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

local DEG_OR = { Color3.fromRGB(255, 226, 110), OR, Color3.fromRGB(230, 120, 30) }
local DEG_NOEL = { Color3.fromRGB(255, 70, 100), OR, Color3.fromRGB(46, 214, 120) }
local DEG_BLEU = { Color3.fromRGB(110, 190, 255), BLEU, Color3.fromRGB(40, 70, 200) }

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

-- « 2 » / « 1.5 » (multiplicateur de luck)
local function fmtMult(m)
	m = tonumber(m) or 1
	if math.abs(m - math.floor(m + 0.5)) < 0.001 then return tostring(math.floor(m + 0.5)) end
	return string.format("%.1f", m)
end
-- « 2X LUCK » (texte de l'agent ÉCONOMIE s'il est là)
local function texteLuck(m)
	if type(C.texteLuck) == "function" then
		local ok, t = pcall(C.texteLuck, m)
		if ok and type(t) == "string" then return t end
	end
	return fmtMult(m) .. "X LUCK"
end
-- luck active du joueur (1 = aucune), secondes restantes du temporaire, et la table publiée
local function luckActive()
	if type(Et.luckActive) == "function" then
		local ok, m = pcall(Et.luckActive)
		if ok and tonumber(m) then return tonumber(m) end
	end
	local l = type(Et.etat.luck) == "table" and Et.etat.luck or nil
	if l and l.bloque then return 1 end
	return l and tonumber(l.m) or 1
end
local function luckRestante()
	if type(Et.luckRestante) == "function" then
		local ok, s = pcall(Et.luckRestante)
		if ok and tonumber(s) then return math.max(0, tonumber(s)) end
	end
	local l = type(Et.etat.luck) == "table" and Et.etat.luck or nil
	local fin = l and tonumber(l.fin)
	if not fin then return 0 end
	return math.max(0, fin - workspace:GetServerTimeNow())
end
local function luckTable()
	if type(Et.luck) == "function" then
		local ok, l = pcall(Et.luck)
		if ok and type(l) == "table" then return l end
	end
	return type(Et.etat.luck) == "table" and Et.etat.luck or { m = 1 }
end
-- « 02:59:12 » (C.formaterDuree de l'agent ÉCONOMIE, sinon le même format ici)
local function formaterDuree(s)
	if type(C.formaterDuree) == "function" then
		local ok, t = pcall(C.formaterDuree, s)
		if ok and type(t) == "string" then return t end
	end
	s = math.max(0, math.floor(tonumber(s) or 0))
	return string.format("%02d:%02d:%02d", s // 3600, (s % 3600) // 60, s % 60)
end
-- durée d'une formule : « 3 HOURS », « 1 DAY », « 3 DAYS », « 30 MIN »
local function texteDuree(sec)
	sec = math.floor(tonumber(sec) or 0)
	if sec >= 86400 and sec % 86400 == 0 then
		local j = sec // 86400
		return j == 1 and "1 DAY" or (j .. " DAYS")
	end
	if sec >= 3600 and sec % 3600 == 0 then
		local h = sec // 3600
		return h == 1 and "1 HOUR" or (h .. " HOURS")
	end
	return math.max(1, math.floor(sec / 60 + 0.5)) .. " MIN"
end
-- le joueur local est-il VIP ?
local function estVIP()
	if type(Et.vip) == "function" then
		local ok, v = pcall(Et.vip)
		if ok then return v == true end
	end
	return Et.etat.vip == true or Players.LocalPlayer:GetAttribute("VIP") == true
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
	elseif r.t == "luck" then
		D.trefle(carre(parent, 0.9), {})
	elseif r.t == "vip" then
		D.plaqueVIP(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.86, 0.42) })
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
				-- (2027-01-02) le Sheriff et le couteau d'un bundle portent le même nom : THANK YOU dit lequel est lequel
				local nom = (not apercu and C.paireDe(o.id)) and C.nomPrecis(o.id) or string.upper(o.nom)
				local it = { r = { t = "objet", id = o.id }, texte = nom, couleur = S.couleurRarete(o.rarete), rarete = o.rarete }
				if apercu then
					it.sous = (C.RARETE[o.rarete] and C.RARETE[o.rarete].nom or o.rarete) .. (o.type == "couteau" and " KNIFE" or " SHERIFF")
					it.couleurSous = it.couleur
				elseif l.doublon and l.garde then
					-- (2026-12-19, DOUBLONS ET ÉCHANGES) doublon gardé (à échanger ou vendre) : pas de pièces
					it.sous = "DUPLICATE x" .. math.max(2, math.floor(tonumber(l.n) or 2))
					it.couleurSous = Color3.fromRGB(255, 132, 0)
				elseif l.doublon then
					it.sous = "DUPLICATE: +" .. C.formater(tonumber(l.pieces) or 0) .. " COINS"
					it.couleurSous = Color3.fromRGB(255, 132, 0)
				else
					it.sous = "NEW!"
					it.couleurSous = VERT
					it.nouveau = o.id
					-- (numéro : « WINTER 2026  #37 »)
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
			elseif l.t == "luck" then
				-- (LOBBY v5) luck : { t = "luck", m, duree (s ajoutées) | perm = true }
				local m = tonumber(l.m) or 1
				table.insert(autres, { r = l, texte = texteLuck(m), sous = (l.perm and "FOREVER!") or (tonumber(l.duree) and texteDuree(l.duree)) or "",
					couleurSous = D.VERT_LUCK, couleur = D.VERT_LUCK, luck = true })
			elseif l.t == "vip" then
				-- (2026-12-23) VIP de la saison (l.n)
				table.insert(autres, { r = l, texte = "VIP", sous = "SEASON " .. tostring(l.n or 1), couleurSous = D.CHAMPAGNE, couleur = D.CHAMPAGNE })
			elseif l.t == "streak" then
				-- (2026-12-22) série de kills restaurée
				table.insert(autres, { r = l, texte = math.floor(tonumber(l.n) or 0) .. " KILL STREAK", sous = "RESTORED!",
					couleurSous = VERT, couleur = Color3.fromRGB(255, 120, 30) })
			end
		end
	end
	-- ordre : premium / paliers / luck / VIP, objets, caisses, pièces, XP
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
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0.52, -8), BackgroundTransparency = 1 })
	iconeRecompense(zone, it.r)
	if it.rarete then
		local barre = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.52, 2), Size = UDim2.new(1, -24, 0, 4) })
		S.arrondi(barre, 2)
		S.peindreRarete(barre, it.rarete)
	end
	if it.couleur then anneau(f, it.couleur, 2) end
	-- (2026-12-23) place pour deux lignes : « 15x CAISSE HORS-LA-LOI » était coupé
	local nom = texte(f, { Position = UDim2.new(0, 6, 0.52, 8), Size = UDim2.new(1, -12, 0.26, -8), Text = it.texte or "", TextScaled = true, TextWrapped = true })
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
	-- boutons : une action utile (ouvrir la caisse / voir l'arme / les caisses après une luck) + AWESOME!
	local bas = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -32, 0, hB + 8), BackgroundTransparency = 1, ZIndex = 3 })
	local l = S.liste(bas, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local caisse, objet, luck
	for _, it in ipairs(items) do
		caisse = caisse or it.caisse
		objet = objet or it.nouveau
		luck = luck or it.luck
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
	elseif luck then
		local b2 = boutonDans("Bleu", bas, "SEE CRATES", { LayoutOrder = 1, Size = UDim2.fromOffset(220, hB + 8) }, 20)
		b2.Activated:Connect(function()
			fermer()
			ctx.ouvrir("caisses")
		end)
	end
	local ok = boutonDans("Vert", bas, "AWESOME!", { LayoutOrder = 2, Size = UDim2.fromOffset(220, hB + 8) }, 22)
	ok.Activated:Connect(fermer)
	S.clicDehors(fond, b, fermer)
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
	elseif p.type == "premium" then
		-- (2026-12-23) règle Roblox : le premium donne des caisses, donc TOUT ce qu'il contient (et chaque chance) avant de payer
		table.insert(lignes, { t = "premium" })
		for k = 1, C.PASSE.PALIERS_MAX do aplatir(C.recompensePasse("P", k, nil, Et.sansCaisses()), lignes) end
		sous = "Every Premium reward of the season. Claim each one when you reach its tier."
	elseif p.type == "paliers" or p.type == "premiumPlus" then
		local niv = Et.niveau()
		local n = tonumber(p.n) or 0
		local fin = math.min(C.PASSE.PALIERS_MAX, niv + n)
		local prem = Et.etat.prem == true or p.type == "premiumPlus"
		if p.type == "premiumPlus" then table.insert(lignes, { t = "premium" }) end
		table.insert(lignes, { t = "paliers", n = n, niv = fin })
		for k = niv + 1, fin do
			aplatir(C.PASSE.GRATUIT[k], lignes)
			if prem and p.type ~= "premiumPlus" then aplatir(C.recompensePasse("P", k, nil, Et.sansCaisses()), lignes) end
		end
		if p.type == "premiumPlus" then
			for k = 1, C.PASSE.PALIERS_MAX do aplatir(C.recompensePasse("P", k, nil, Et.sansCaisses()), lignes) end
		end
		local reste = n - (fin - niv)
		if reste > 0 then table.insert(lignes, { t = "pieces", n = reste * (tonumber(C.ECO.PIECES_PALIER_EN_TROP) or 0) }) end
		sous = "Tier " .. niv .. " -> " .. fin .. ". Then claim these rewards in the Battle Pass."
		if p.type == "premiumPlus" then sous = "Tier " .. niv .. " -> " .. fin .. " right away, and every Premium reward of the season." end
	elseif p.type == "caisse" then
		local cai = C.CAISSE[p.id]
		table.insert(lignes, { t = "caisse", id = p.id, n = 1 })
		sous = cai and (cai.accroche .. ". Here is the chance of each item:") or nil
	elseif p.type == "pieces" then
		table.insert(lignes, { t = "pieces", n = p.n })
	end
	return lignes, sous
end

-- liste compacte des chances d'une caisse (action Cotes : { { id, rarete, pct, possede, base }, ... })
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
			local nom = texte(f, { Position = UDim2.fromOffset(13, 0), Size = UDim2.new(1, -96, 1, 0), Text = nomE .. (e.possede and "  (OWNED)" or ""),
				TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = e.possede and GRIS or BLANC }, 1)
			tailleMax(nom, 14, 7)
			local pct = texte(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -8, 0, 0), Size = UDim2.new(0, 78, 1, 0), Text = C.formaterPct(tonumber(e.pct) or 0),
				TextSize = 14, TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = S.couleurRarete(e.rarete):Lerp(BLANC, 0.35) }, 1.2)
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
	D.oublier("fiche")
	if majAnim then majAnim() end
end

function M.ficheAchat(cle)
	local p = C.PRODUIT[cle]
	if not p then return end
	if not Et.produitVisible(cle) then
		P.toast("Not available", false)
		return
	end
	-- (LOBBY v5) la LUCK a sa propre fiche : ce qu'elle change EN CHIFFRES pour chaque caisse, avant BUY
	if p.type == "luck" and Pg and Pg.ficheLuck then
		Pg.ficheLuck(cle)
		return
	end
	local hB = hBouton()
	fermerFiche()
	local fond = voile(84, 0.35)
	U.fiche = fond
	U.ficheCotes = { cle = cle, fond = fond, ep = Et.global.ep } -- (2026-12-31) refaite si les chances changent pendant qu'il la lit
	local b = boite(fond, 840, 640)
	local t = titre(b, string.upper(p.nom), { Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -220, 0, 38), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
	tailleMax(t, 32, 12)
	D.prix(b, Et.prixRobux(cle), { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, 16), ZIndex = 3 }, 28, VERT)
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
	-- les chances de chaque caisse du produit (avec la luck du joueur : le serveur les calcule)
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
			D.etatPrix(achat, nil)
		end
	end
	local m = luckActive()
	for _, id in ipairs(ids) do
		local cai = C.CAISSE[id]
		titreSection(zone, (cai and cai.nom or tostring(id)) .. "  -  ODDS", suivant())
		if m > 1 then
			-- (LOBBY v5) la luck active est déjà comptée dans ces chances : on le dit
			local nl = texte(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 20), Text = "With your " .. texteLuck(m) .. " (already counted)", TextSize = 15,
				TextColor3 = D.VERT_LUCK, TextXAlignment = Enum.TextXAlignment.Left }, 1.2)
			tailleMax(nl, 15, 8)
		end
		local gr = S.cadre(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
		local attente = texte(gr, { Size = UDim2.new(1, 0, 0, 26), Text = "Loading the odds...", TextSize = 16, TextColor3 = GRIS }, 1)
		task.spawn(function()
			local ok, res = Et.cotes(id)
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
		local note = texte(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 22), Text = "Duplicates are kept: trade or sell them.", TextSize = 15,
			TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
		tailleMax(note, 15, 8)
		-- (2026-12-23) règles Roblox des objets aléatoires payants : l'arrondi, et ce que reçoit un pays sans caisses
		local arrondi = texte(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 20), Text = "Probabilities are rounded and may not add up to exactly 100%.",
			TextSize = 13, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
		tailleMax(arrondi, 13, 8)
		if p.type == "premium" or p.type == "premiumPlus" then
			local pays = texte(zone, { LayoutOrder = suivant(), Size = UDim2.new(1, 0, 0, 20), Text = "In some countries, crates are replaced by coins.",
				TextSize = 13, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
			tailleMax(pays, 13, 8)
		end
	end
	-- boutons
	local bas = S.cadre(b, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), BackgroundTransparency = 1, ZIndex = 3 })
	local annuler = boutonDans("Gris", bas, "CANCEL", { Size = UDim2.new(0.4, -6, 1, 0) }, 20)
	annuler:SetAttribute("SonBouton", "Retour") -- (LOBBY v3) son « retour » (SonsBoutons)
	local sAchat
	achat, sAchat = boutonPrixDans(bas, cle, { Position = UDim2.new(0.4, 6, 0, 0), Size = UDim2.new(0.6, -6, 1, 0) }, "Vert", "BUY", 22)
	D.etatPrix(achat, aCharger > 0 and "LOADING ODDS..." or nil)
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
	S.clicDehors(fond, b, fermerFiche)
	if majAnim then majAnim() end
	return sAchat
end

-- achat d'un produit Robux : fiche si le produit a une part de hasard, sinon la fenêtre Roblox tout de suite
local function acheter(cle)
	local p = C.PRODUIT[cle]
	if not p then return end
	-- (2027-01-02, demande du user) un bundle : un seul chemin d'achat (il prévient d'abord celui qui en a déjà une moitié)
	if p.type == "bundle" and ctx.modules.Bundles then
		ctx.modules.Bundles.acheter(p.bundle)
		return
	end
	-- (2026-12-23) le VIP de la saison contient une luck : la fiche des chances avant de payer
	if p.type == "vip" and Pg and Pg.ficheLuck then
		Pg.ficheLuck(cle)
		return
	end
	if p.aleatoire or p.fiche then
		M.ficheAchat(cle)
		return
	end
	-- (2026-12-23) son VIP double déjà ses pièces : il doit le savoir avant de payer
	if cle == "X2_COINS" and Et.achatInutile(cle) == "vip" then
		P.confirmer("2X COINS", "Your VIP already doubles your coins until the season ends. This one keeps going forever, but it does not add up. Buy it now?", "BUY", function()
			local ok, msg = Et.acheter(cle)
			if not ok then P.toast(tostring(msg or "Error"), false) end
		end)
		return
	end
	local ok, msg = Et.acheter(cle)
	if not ok then P.toast(tostring(msg or "Error"), false) end
end

---------------------------------------------------------------------------
-- PAGE COINS : 5 cartes qui grandissent avec le pack (la plus grosse : BEST VALUE dorée, rayons, étincelles)
---------------------------------------------------------------------------
local POIDS_PIECES = { 0.86, 0.93, 1, 1.08, 1.2 }
local HAUTEURS_PIECES = { 0.8, 0.85, 0.9, 0.95, 1 }

local function cartePieces(page, groupe, i, p, bonus, nb, meilleur, totalPoids)
	local hB = hBouton()
	local poids = POIDS_PIECES[math.min(i, #POIDS_PIECES)]
	local haut = HAUTEURS_PIECES[math.min(i, #HAUTEURS_PIECES)]
	local k = D.carte(page, { Name = "Pack_" .. i, LayoutOrder = i, Size = UDim2.new(poids / totalPoids, -12 * (nb - 1) / nb, haut, -16),
		couleur = meilleur and OR or Color3.fromRGB(255, 186, 60):Lerp(Color3.fromRGB(120, 130, 160), 0.55 - 0.1 * i),
		degrade = meilleur and DEG_OR or nil, reflet = true, etincelles = meilleur and 4 or (i >= 4 and 2 or 0), groupe = groupe })
	local f = k.corps
	if meilleur then
		D.puce(k.cadre, "BEST VALUE", OR, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	elseif bonus > 0 then
		D.puce(k.cadre, "+" .. bonus .. "% MORE", VERT, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	end
	-- du bas vers le haut : le prix, « COINS », le montant ; l'image prend le reste
	local b = D.boutonPrix(f, p.robux, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -20, 0, hB + 8) }, "Vert", nil, 24)
	b.Activated:Connect(function() acheter(p.cle) end)
	local y = 12 + hB + 8 + 6
	texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 18), Text = "COINS", TextSize = 15, TextColor3 = GRIS }, 1)
	y += 18
	local montant = titre(f, C.formater(p.n), { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -y), Size = UDim2.new(1, -16, 0, 42), TextScaled = true,
		TextColor3 = PIECE })
	tailleMax(montant, 40, 14)
	y += 46
	local zone = S.cadre(f, { Position = UDim2.fromOffset(12, 22), Size = UDim2.new(1, -24, 1, -(22 + y)), BackgroundTransparency = 1 })
	if meilleur then D.rayons(zone, OR, { ZIndex = 1, Size = UDim2.fromScale(1.5, 1.5) }, groupe, 10, 0.45) end
	D.halo(zone, PIECE, { Size = UDim2.fromScale(1.1, 1.1), ZIndex = 1 }, groupe, 0.4)
	local c = carre(zone, 1)
	c.ZIndex = 2
	tasPieces(c, p.n, i)
	D.apparaitre(k.cadre, 0.04 * i)
end

local function pagePieces(page, groupe)
	local l = S.liste(page, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Bottom
	local packs = {}
	for _, p in ipairs(C.PRODUITS) do
		if p.type == "pieces" and Et.produitVisible(p.cle) then table.insert(packs, p) end
	end
	if #packs == 0 then return end
	local base = packs[1].n / math.max(1, packs[1].robux)
	local meilleur, ratioMax = nil, 0
	for _, p in ipairs(packs) do
		local r = p.n / math.max(1, p.robux)
		if r > ratioMax then ratioMax, meilleur = r, p.cle end
	end
	local total = 0
	for i = 1, #packs do total += POIDS_PIECES[math.min(i, #POIDS_PIECES)] end
	for i, p in ipairs(packs) do
		-- bonus par rapport au 1er pack, arrondi à 5 % EN DESSOUS (2026-12-22 : l'étiquette ne promet jamais trop)
		local bonus = math.floor(((p.n / math.max(1, p.robux)) / base - 1) * 20 + 0.001) * 5
		cartePieces(page, groupe, i, p, bonus, #packs, p.cle == meilleur and #packs > 1, total)
	end
end

---------------------------------------------------------------------------
-- PAGE PASS : la carte PREMIUM PASS (le WYRMFIRE en héros) + les paliers à acheter
---------------------------------------------------------------------------
local INFOS_PASSE = {
	PASS_PREMIUM_PLUS = { titre = "PREMIUM + 10 TIERS", sous = "The Premium Pass and 10 tiers right away!", image = { t = "premium" } },
	PALIER_1 = { titre = "+1 TIER", sous = "Jump to the next tier now.", image = { t = "paliers", n = 1 } },
	PALIER_10 = { titre = "+10 TIERS", sous = "Jump 10 tiers right away!", image = { t = "paliers", n = 10 } },
}

local function cartePremium(page, groupe)
	local hB = hBouton()
	local prem = Et.etat.prem == true
	local k = D.carte(page, { Name = "Premium", Size = UDim2.new(0.56, -8, 1, 0), couleur = OR, degrade = DEG_OR, reflet = 6, etincelles = 3, groupe = groupe })
	local c = k.corps
	local t = titre(c, "PREMIUM PASS", { Position = UDim2.fromOffset(18, 12), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
	tailleMax(t, 38, 14)
	local st = texte(c, { Position = UDim2.fromOffset(18, 52), Size = UDim2.new(1, -36, 0, 20), Text = C.PASSE.NOM .. "  -  a reward on every tier!", TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, 1.2)
	tailleMax(st, 17, 8)
	-- bas (du bas vers le haut) : achat, pièces en plus, les autres skins en petit ; le WYRMFIRE prend le reste
	local y = 14
	if prem then
		local tag = boutonDans("Gris", c, "PREMIUM ACTIVE", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, 20)
		desactiver(tag, true, "PREMIUM ACTIVE")
	elseif Et.produitVisible("PASS_PREMIUM") then
		local b = boutonPrixDans(c, "PASS_PREMIUM", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 },
			"Or", "GET PREMIUM", 22)
		b.Activated:Connect(function() acheter("PASS_PREMIUM") end)
	end
	y += hB + 8 + 8
	-- (LOBBY v4) ce qu'il y a EN PLUS sur la piste premium, lu dans C.PASSE
	-- (2026-12-23) les caisses et les pièces (sans le palier 1, offert à tous) ; pays sans caisses : que des pièces
	local plat, pieces, caisses = {}, 0, 0
	for n = 2, C.PASSE.PALIERS_MAX do aplatir(C.recompensePasse("P", n, nil, Et.sansCaisses()), plat) end
	for _, r in ipairs(plat) do
		if r.t == "pieces" then pieces += tonumber(r.n) or 0 elseif r.t == "caisse" then caisses += tonumber(r.n) or 1 end
	end
	local txtPlus = nil
	if caisses > 0 then
		txtPlus = "+ " .. caisses .. " crates and " .. C.formater(pieces) .. " coins!"
	elseif pieces > 0 then
		txtPlus = "+ " .. C.formater(pieces) .. " COINS"
	end
	if txtPlus then
		local plus = texte(c, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, 24),
			Text = txtPlus, TextScaled = true, TextColor3 = Color3.fromRGB(255, 226, 120), ZIndex = 3 }, 1.5)
		tailleMax(plus, 20, 9)
		y += 24 + 6
	end
	-- les autres skins de Sheriff de la piste premium (petits aperçus)
	local autres = {}
	for _, id in ipairs(PREMIUM.skins) do
		if id ~= OBJ_ID then table.insert(autres, id) end
	end
	if #autres > 0 then
		local rang = S.cadre(c, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, 64), BackgroundTransparency = 1, ZIndex = 3 })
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
			clicVitrine(cell, id)
		end
		y += 64 + 8
	end
	-- le héros : le WYRMFIRE (palier 50 premium), en 3D qui se balance, rayons de sa rareté derrière
	local o = C.OBJET[OBJ_ID]
	local heros = S.cadre(c, { Position = UDim2.fromOffset(14, 78), Size = UDim2.new(1, -28, 1, -(78 + y)), BackgroundTransparency = 1, ZIndex = 2 })
	if o then
		local coul = S.couleurRarete(o.rarete)
		D.rayons(heros, coul, { Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromScale(1.3, 1.3), ZIndex = 1 }, groupe, 9, 0.4)
		D.halo(heros, coul, { Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 }, groupe, 0.5)
		local vp = S.cadre(heros, { Size = UDim2.new(1, 0, 1, -28), BackgroundTransparency = 1, ZIndex = 2 })
		D.arme3D(vp, OBJ_ID, groupe, { angle = 16, amplitude = 26, recul = 1.0 })
		-- (LOBBY v4) un clic sur le WYRMFIRE : sa vitrine (ses animations, ses sons) ; « PREVIEW » le dit
		if clicVitrine(vp, OBJ_ID) then
			etiquette(heros, "PREVIEW", BLEU, { Position = UDim2.fromOffset(0, 0), ZIndex = 6 })
		end
		local ligne = S.cadre(heros, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, 26), BackgroundTransparency = 1, ZIndex = 3 })
		local l = S.liste(ligne, 8, true, Enum.HorizontalAlignment.Center)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		etiquette(ligne, "TIER " .. tostring(OBJ_PALIER), OR, { LayoutOrder = 1, ZIndex = 3 })
		texte(ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, Text = string.upper(o.nom), TextSize = 22, ZIndex = 3 }, 2)
		texte(ligne, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, Text = "ONLY IN THE BATTLE PASS", TextSize = 14,
			TextColor3 = Color3.fromRGB(255, 226, 120), ZIndex = 3 }, 1.2)
	end
	D.apparaitre(k.cadre, 0)
end

local function ligneOffre(parent, groupe, ordre, cle)
	local info = INFOS_PASSE[cle]
	local hB = hBouton()
	local k = D.carte(parent, { Name = "Ligne_" .. cle, LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, hB + 46), couleur = cle == "PASS_PREMIUM_PLUS" and OR or Color3.fromRGB(150, 90, 255),
		reflet = cle == "PASS_PREMIUM_PLUS" and 7 or nil, groupe = groupe, zoom = 1.015 })
	local f = k.corps
	local ic = S.cadre(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 10, 0.5, 0), Size = UDim2.fromOffset(hB + 24, hB + 24), BackgroundTransparency = 1, ZIndex = 2 })
	iconeRecompense(ic, info.image)
	local t = titre(f, info.titre, { Position = UDim2.new(0, hB + 44, 0, 10), Size = UDim2.new(1, -(hB + 44 + 176), 0, 28),
		TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
	tailleMax(t, 24, 10)
	local s = texte(f, { Position = UDim2.new(0, hB + 44, 0, 40), Size = UDim2.new(1, -(hB + 44 + 176), 0, 20), Text = info.sous, TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GRIS, ZIndex = 2 }, 1)
	tailleMax(s, 15, 8)
	local b = boutonPrixDans(f, cle, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(156, hB + 6), ZIndex = 2 }, "Vert", nil, 22)
	b.Activated:Connect(function() acheter(cle) end)
	D.apparaitre(k.cadre, 0.06 * ordre)
end

local function pagePasse(page, groupe)
	local hB = hBouton()
	cartePremium(page, groupe)
	local dr = S.cadre(page, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.44, -8, 1, 0), BackgroundTransparency = 1 })
	S.liste(dr, 12)
	local nb = 0
	for i, cle in ipairs({ "PASS_PREMIUM_PLUS", "PALIER_1", "PALIER_10" }) do
		if Et.produitVisible(cle) then
			ligneOffre(dr, groupe, i, cle)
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
-- PAGE OFFERS : STARTER PACK + 2X COINS + VIP
---------------------------------------------------------------------------
local function carteStarter(parent, groupe, p, pris, largeur)
	local hB = hBouton()
	local k = D.carte(parent, { Name = "Starter", LayoutOrder = 1, Size = UDim2.new(largeur, -12, 1, -20), couleur = BLEU, degrade = not pris and DEG_BLEU or nil,
		reflet = not pris, etincelles = pris and 0 or 3, groupe = groupe })
	local f = k.corps
	if not pris then D.puce(k.cadre, "ONE TIME ONLY", ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 }) end
	local t = titre(f, "STARTER PACK", { Position = UDim2.fromOffset(18, 18), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = OR, ZIndex = 3 })
	tailleMax(t, 38, 14)
	local st = texte(f, { Position = UDim2.fromOffset(18, 60), Size = UDim2.new(1, -36, 0, 20), Text = "The best way to start!", TextScaled = true, ZIndex = 3 }, 1.2)
	tailleMax(st, 18, 8)
	-- le contenu du pack (icônes + nom court)
	local liste = {}
	for _, r in ipairs(p.liste or {}) do aplatir(r, liste) end
	local rang = S.cadre(f, { Position = UDim2.fromOffset(14, 92), Size = UDim2.new(1, -28, 1, -(92 + hB + 30)), BackgroundTransparency = 1, ZIndex = 2 })
	local l = S.liste(rang, 10, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i, r in ipairs(liste) do
		local cell = S.cadre(rang, { LayoutOrder = i, Size = UDim2.new(1 / math.max(1, #liste), -10, 1, 0), BackgroundColor3 = CARTE, BackgroundTransparency = 0.25 })
		S.arrondi(cell, 12)
		local z = S.cadre(cell, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -50), BackgroundTransparency = 1 })
		D.halo(z, r.t == "caisse" and ((C.CAISSE[r.id] and C.CAISSE[r.id].couleur) or BLEU) or PIECE, { Size = UDim2.fromScale(1, 1), ZIndex = 1 }, groupe, 0.4)
		if r.t == "caisse" then
			D.caisse3D(carre(z, 1), r.id, groupe)
		else
			iconeRecompense(carre(z, 1), r)
		end
		local o = r.t == "objet" and C.OBJET[r.id] or nil
		local txt = C.texteRecompense(r) .. (o and (o.type == "couteau" and " KNIFE" or " SHERIFF") or "")
		local n = texte(cell, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -8), Size = UDim2.new(1, -12, 0, 36), Text = txt, TextScaled = true,
			TextWrapped = true }, 1.2)
		tailleMax(n, 16, 8)
	end
	if pris then
		local tag = boutonDans("Gris", f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, 20)
		desactiver(tag, true, "OWNED")
	else
		local b = boutonPrixDans(f, p.cle, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, "Vert", "BUY", 22)
		b.Activated:Connect(function() acheter(p.cle) end)
	end
	D.apparaitre(k.cadre, 0)
end

local function carteX2(parent, groupe, p, possede, largeur)
	local hB = hBouton()
	local k = D.carte(parent, { Name = "X2", LayoutOrder = 2, Size = UDim2.new(largeur, -12, 1, -20), couleur = OR, degrade = not possede and DEG_OR or nil, reflet = not possede,
		groupe = groupe })
	local f = k.corps
	local t = titre(f, "2X COINS", { Position = UDim2.fromOffset(18, 18), Size = UDim2.new(1, -36, 0, 40), TextScaled = true, TextColor3 = OR, ZIndex = 3 })
	tailleMax(t, 38, 14)
	local st = texte(f, { Position = UDim2.fromOffset(18, 60), Size = UDim2.new(1, -36, 0, 20), Text = Et.achatInutile(p.cle) == "vip" and "Your VIP gives it until the season ends. This one is forever!" or "Win double coins in every match. Forever!", TextScaled = true, ZIndex = 3 }, 1.2)
	tailleMax(st, 18, 8)
	local z = S.cadre(f, { Position = UDim2.fromOffset(16, 92), Size = UDim2.new(1, -32, 1, -(92 + hB + 30)), BackgroundTransparency = 1, ZIndex = 2 })
	if not possede then D.rayons(z, OR, { ZIndex = 1, Size = UDim2.fromScale(1.2, 1.2) }, groupe, 8, 0.35) end
	D.halo(z, PIECE, { Size = UDim2.fromScale(0.9, 0.9), ZIndex = 1 }, groupe, 0.45)
	local d = dessinX2(z)
	d.ZIndex = 2
	if possede then
		local tag = boutonDans("Gris", f, "OWNED", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, 20)
		desactiver(tag, true, "OWNED")
	else
		local b = boutonPrixDans(f, p.cle, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), ZIndex = 3 }, "Vert", "BUY", 22)
		b.Activated:Connect(function() acheter(p.cle) end)
	end
	D.apparaitre(k.cadre, 0.06)
end

local function pageOffres(page, groupe)
	local l = S.liste(page, 16, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local sp = C.PRODUIT.STARTER_PACK
	local pris = type(Et.etat.off) == "table" and Et.etat.off.STARTER_PACK == true
	local avecStarter = sp ~= nil and (pris or Et.produitVisible("STARTER_PACK"))
	local x2 = C.PRODUIT.X2_COINS
	local vip = C.PRODUIT.VIP and (Et.vip() or Et.produitVisible("VIP")) and C.PRODUIT.VIP or nil -- (2026-12-23) seulement pendant une saison
	local n = (avecStarter and 1 or 0) + (x2 and 1 or 0) + (vip and 1 or 0)
	if n == 0 then return end
	local largeur = 1 / n
	if avecStarter then carteStarter(page, groupe, sp, pris, n == 3 and 0.38 or largeur) end
	local reste = n == 3 and (0.62 / 2) or largeur
	if x2 then carteX2(page, groupe, x2, Et.etat.x2 == true, reste) end
	if vip and Pg and Pg.carteVIP then Pg.carteVIP(page, groupe, reste, 3) end
end

---------------------------------------------------------------------------
-- PAGE CRATES (Robux) : la vraie caisse en 3D, nom, accroche, gros lot, prix + ODDS (chances AVANT l'achat) ;
-- la CHRISTMAS CRATE en grand pendant Noël
---------------------------------------------------------------------------
-- la plus haute rareté qu'on peut gagner dans la caisse (« TOP PRIZE »)
local function meilleureRarete(cai)
	local best, rang = nil, 0
	for _, id in ipairs(cai.objets or {}) do
		local e = C.entree and C.entree(id) or C.OBJET[id]
		local r = e and C.RARETE[e.rarete]
		if r and r.rang > rang then best, rang = r.id, r.rang end
	end
	return best
end

local function carteCaisseShop(parent, groupe, i, cai, poids)
	local hB = hBouton()
	local noel = cai.evenement == "noel"
	local degNoel = (C.RARETE.LIMITED and C.RARETE.LIMITED.degrade) or DEG_NOEL
	local k = D.carte(parent, { Name = "Caisse_" .. cai.id, LayoutOrder = i, Size = UDim2.new(poids, -12, 1, -16), couleur = cai.couleur,
		degrade = noel and degNoel or nil, reflet = true, etincelles = noel and 5 or 1, groupe = groupe, teinte = 0.22 })
	local f = k.corps
	if noel then
		D.puce(k.cadre, C.NOEL.MARQUE or "WINTER 2026", ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), ZIndex = 26 })
	end
	-- du bas vers le haut : ODDS, prix, (Noël : HOLLYQUILL restants), accroche, nom ; la caisse 3D prend le reste
	local y = 12
	local odds = boutonDans("Bleu", f, "ODDS", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -20, 0, hB - 6), ZIndex = 3 }, 16)
	odds.Activated:Connect(function() ctx.ouvrir("caisses", { caisse = cai.id, cotes = true }) end)
	y += hB - 6 + 6
	local prix = boutonPrixDans(f, cai.produit, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -20, 0, hB + 4), ZIndex = 3 }, "Vert", nil, 22)
	prix.Activated:Connect(function() acheter(cai.produit) end)
	y += hB + 4 + 8
	if noel then
		local g = type(Et.global.noel) == "table" and Et.global.noel or {}
		local reste, lim = tonumber(g.restants), tonumber(g.limite) or C.NOEL.LIMITE
		local txt = (reste and reste <= 0) and "HOLLYQUILL: SOLD OUT" or ("HOLLYQUILL LEFT: " .. (reste and tostring(reste) or "?") .. " / " .. lim)
		local c = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 20), Text = txt, TextScaled = true,
			TextColor3 = OR, ZIndex = 3 }, 1.5)
		tailleMax(c, 17, 7)
		y += 24
	end
	local acc = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 18), Text = cai.accroche or "", TextScaled = true,
		TextColor3 = GRIS, ZIndex = 3 }, 1)
	tailleMax(acc, 15, 7)
	y += 20
	local nom = titre(f, cai.nom, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -y), Size = UDim2.new(1, -20, 0, 30), TextScaled = true, ZIndex = 3 })
	if not noel and Et.nouveau(cai.id) then -- (2026-12-31) un couteau vient d'y entrer (au-dessus du nom : le haut est pris par la rareté)
		D.puce(f, "NEW", ROUGE, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -(y + 32)), ZIndex = 4 })
	end
	tailleMax(nom, noel and 30 or 24, 9)
	y += 34
	-- en haut : le gros lot (pastille de rareté) et la luck active (déjà comptée dans les chances)
	local haut = S.cadre(f, { Position = UDim2.fromOffset(10, noel and 20 or 12), Size = UDim2.new(1, -20, 0, 24), BackgroundTransparency = 1, ZIndex = 4 })
	local lh = S.liste(haut, 6, true)
	lh.VerticalAlignment = Enum.VerticalAlignment.Center
	lh.Wraps = true
	local top = meilleureRarete(cai)
	if top and S.pastilleRarete then S.pastilleRarete(haut, top, { LayoutOrder = 1, ZIndex = 4 }) end
	local m = luckActive()
	if m > 1 then D.puce(haut, texteLuck(m), D.VERT_LUCK, { LayoutOrder = 2, ZIndex = 4 }) end
	local zh = (noel and 20 or 12) + 28
	local zone = S.cadre(f, { Position = UDim2.fromOffset(10, zh), Size = UDim2.new(1, -20, 1, -(zh + y)), BackgroundTransparency = 1, ZIndex = 2 })
	if noel then D.rayons(zone, OR, { ZIndex = 1, Size = UDim2.fromScale(1.45, 1.45) }, groupe, 7, 0.4) end
	D.halo(zone, cai.couleur, { Size = UDim2.fromScale(1.05, 1.05), ZIndex = 1 }, groupe, 0.5)
	local c3d = carre(zone, 1)
	c3d.ZIndex = 2
	D.caisse3D(c3d, cai.id, groupe, { recul = noel and 0.92 or 1.0 })
	D.apparaitre(k.cadre, 0.05 * i)
end

local function pageCaisses(page, groupe)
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
	-- la CHRISTMAS CRATE compte pour 1,7 carte (la plus grande) ; sans elle, la LEGEND VAULT pour 1,25
	local function poidsDe(cai)
		if cai.evenement == "noel" then return 1.7 end
		if cai.id == "Vault" then return 1.25 end
		return 1
	end
	local total = 0
	for _, cai in ipairs(liste) do total += poidsDe(cai) end
	local l = S.liste(page, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Bottom
	for i, cai in ipairs(liste) do
		carteCaisseShop(page, groupe, i, cai, poidsDe(cai) / total)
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
	P.confirmer("BUY THIS SKIN?", "Buy " .. string.upper(C.nomPrecis(o.id)) .. " for " .. C.formater(prix) .. " coins?", "BUY", function()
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
	-- (2027-01-01) une moitié de bundle s'achète seule : sa carte dit SHERIFF ou KNIFE, jamais « BUNDLE »
	local paire = C.paireDe(o.id) ~= nil
	carteObjet(f, o.id, { Size = UDim2.new(1, 0, 1, -(hB + 30)), bundle = if paire then false else nil,
		surClic = vitrineDispo() and function() S.vitrine(ctx, o.id, "boutique") end or nil })
	if paire then
		local couteau = o.type == "couteau"
		S.etiquette(f, couteau and "KNIFE" or "SHERIFF", couteau and Color3.fromRGB(60, 140, 255) or Color3.fromRGB(84, 94, 128),
			{ Name = "Partie", Position = UDim2.fromOffset(6, 6), Size = UDim2.fromOffset(0, 20), ZIndex = 30 })
	end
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
		-- (LOBBY v5) jamais les couleurs à 10 Robux (elles ne s'achètent qu'en Robux, rubrique COLORS)
		if enVenteDirecte(o) and o.source ~= "couleur" then cartesSkins[o.id] = carteSkin(g, o) end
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
-- RUBRIQUES, RAIL, EN-TÊTE ET PAGES
---------------------------------------------------------------------------
-- la boîte à outils donnée au module BoutiquePages
local B = {}

local function constructeur(nom)
	if nom == "pieces" then return pagePieces end
	if nom == "passe" then return pagePasse end
	if nom == "offres" then return pageOffres end
	if nom == "caisses" then return pageCaisses end
	if Pg then
		if nom == "vedette" then return Pg.pageVedette end
		if nom == "luck" then return Pg.pageLuck end
		if nom == "vip" then return Pg.pageVip end
		if nom == "couleurs" then return Pg.pageCouleurs end
		if nom == "bundles" then return Pg.pageBundles end
	end
	return nil
end

-- une rubrique a-t-elle quelque chose à montrer pour ce joueur ?
local function rubriqueVisible(id)
	if id == "luck" then
		if Et.restreint() then return false end
		for _, p in ipairs(C.PRODUITS) do
			if p.type == "luck" and C.ID_PRODUITS[p.cle] ~= nil and (Et.produitVisible(p.cle) or luckActive() > 1) then return true end
		end
		return false
	end
	-- (2026-12-23) VIP de saison : pendant une saison, avant la prochaine (« STARTS SOON », rien à vendre), ou pour ses badges
	if id == "vip" then
		return C.PRODUIT.VIP ~= nil and (Et.saison() ~= nil or C.saisonProchaine(workspace:GetServerTimeNow()) ~= nil or Et.vip() or #Et.badges() > 0)
	end
	if id == "couleurs" then return Pg ~= nil and Pg.aDesCouleurs ~= nil and Pg.aDesCouleurs() end
	if id == "bundles" then return Pg ~= nil and Pg.pageBundles ~= nil and #Et.bundles() > 0 end
	if id == "vedette" then return Pg ~= nil end
	return true
end

local function listeRubriques()
	local res = {}
	local restr = Et.restreint()
	for _, r in ipairs(RUBRIQUES) do
		if r.id == "caisses" and restr then
			table.insert(res, { id = "skins", texte = "SKIN SHOP" })
		elseif rubriqueVisible(r.id) then
			table.insert(res, r)
		end
	end
	return res
end

-- icône d'une rubrique (cadre carré déjà placé)
local function iconeRubrique(z, id)
	if id == "vedette" then
		local img = D.img("etincelle")
		if img then
			S.image(z, { Image = img, Size = UDim2.fromScale(1, 1), ImageColor3 = OR })
		else
			S.dessin(z, "gemme", { Size = UDim2.fromScale(1, 1) }, OR)
		end
	elseif id == "bundles" then
		local b = Et.bundles()[1]
		if b then D.arme3D(z, b.sheriff, nil, { genre = "Sheriff", angle = 14, recul = 0.95, fixe = true }) end
	elseif id == "caisses" then
		local img = S.img("caisse_Outlaw")
		if img then S.image(z, { Image = img, Size = UDim2.fromScale(1, 1) }) else S.iconeMenu(z, "menu_caisses", { Size = UDim2.fromScale(1, 1) }) end
	elseif id == "skins" then
		S.iconeMenu(z, "menu_inventaire", { Size = UDim2.fromScale(1, 1) })
	elseif id == "luck" then
		D.trefle(z, { Size = UDim2.fromScale(1, 1) })
	elseif id == "vip" then
		D.plaqueVIP(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 8, 0.62, 0) })
	elseif id == "couleurs" then
		local couls = {}
		if Pg and Pg.teintesCouleurs then couls = Pg.teintesCouleurs() end
		D.pastilleCouleurs(z, couls, { Size = UDim2.fromScale(1, 1) })
	elseif id == "passe" then
		S.iconeMenu(z, "passe_premium", { Size = UDim2.fromScale(1, 1) })
	elseif id == "pieces" then
		S.iconeMenu(z, "pieces_3", { Size = UDim2.fromScale(1, 1) })
	elseif id == "offres" then
		S.iconeMenu(z, "starter_pack", { Size = UDim2.fromScale(1, 1) })
	end
end

local function peindreRail()
	for id, b in pairs(U.boutonsRail or {}) do
		local on = id == onglet or (id == "caisses" and onglet == "skins")
		b.BackgroundColor3 = on and S.THEME.bleu or S.THEME.carte
		b.TextColor3 = on and BLANC or S.THEME.gris
		local p = b:FindFirstChild("Pastille")
		if p then p.Visible = not vus[id] end
	end
end

-- le rail d'onglets (refait si les rubriques visibles changent : pays restreint, luck, couleurs...)
local function construireRail()
	local liste = listeRubriques()
	local ids = {}
	for _, r in ipairs(liste) do table.insert(ids, r.id) end
	local sig = table.concat(ids, ",")
	if U.railSig == sig then return end
	U.railSig = sig
	U.idsRail = ids
	if U.rail then U.rail:Destroy() end
	local tactile = S.tactile()
	local h = tactile and 48 or 46
	local rail = S.defilante(U.zoneRail, { Name = "Onglets", Size = UDim2.fromScale(1, 1), ScrollBarThickness = 0 })
	S.marge(rail, 2, 4, 2, 2)
	S.liste(rail, 6)
	U.rail = rail
	U.boutonsRail = {}
	for i, r in ipairs(liste) do
		local b = S.boutonAction(rail, r.texte, S.THEME.carte, { Name = "Onglet_" .. r.id, LayoutOrder = i, Size = UDim2.new(1, 0, 0, h), TextSize = 17,
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = S.THEME.gris })
		S.marge(b, 0, 10, 0, 50)
		S.uneLigne(b, 17, 9)
		local z = S.cadre(b, { Name = "Icone", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, -42, 0.5, 0), Size = UDim2.fromOffset(32, 32), BackgroundTransparency = 1 })
		iconeRubrique(z, r.id)
		if r.neuve then
			-- (retour du pilote 2026-12-13 : à droite au milieu, elle mangeait la fin de « COLORS ») : petite, centrée à 3 px
			-- du HAUT du bouton, au coin droit ; le mot est centré plus bas (zone de texte = milieu ± 13, S.uneLigne), il
			-- n'est jamais couvert, même traduit. Positions comptées dans la zone de texte (marges : droite 10, haut h/2 - 13).
			local p = D.puce(b, "NEW", ROUGE, { Name = "Pastille", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 6, 0, 16 - h / 2), Size = UDim2.fromOffset(0, 16),
				ZIndex = 8 }, 10)
			local pad = p:FindFirstChildOfClass("UIPadding")
			if pad then
				pad.PaddingLeft = UDim.new(0, 6)
				pad.PaddingRight = UDim.new(0, 6)
			end
			p.Visible = not vus[r.id]
		end
		b.Activated:Connect(function()
			if not construit then return end
			changerOnglet(r.id)
		end)
		U.boutonsRail[r.id] = b
	end
	peindreRail()
end

-- les groupes d'animation actifs (seulement ce qu'on voit)
majAnim = function()
	local g = {}
	if construit and P.ouvert() == "boutique" then
		table.insert(g, "entete")
		table.insert(g, "page_" .. onglet)
	end
	if U.fiche and U.fiche.Parent then table.insert(g, "fiche") end
	D.activer(g)
end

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
	local l = luckTable()
	local inv = type(e.inv) == "table" and table.concat(e.inv, ",") or ""
	-- (2027-01-02) les bundles montrables, ce qu'il en a déjà, leur produit Roblox
	local bun = {}
	for _, b in ipairs(Et.bundles()) do
		local s, c = Et.moities(b)
		table.insert(bun, b.id .. tostring(s) .. tostring(c) .. tostring(C.ID_PRODUITS[b.cle]))
	end
	return table.concat({ nom, tostring(e.prem), tostring(e.x2), tostring(Et.restreint()), tostring(Et.sansCaisses()), tostring(Et.niveau()), tostring(Et.noelActif()),
		tostring(g.restants), table.concat(off, ","), tostring(l.m), tostring(l.perm), tostring(l.temp), tostring(l.fin), tostring(l.bloque),
		tostring(estVIP()), inv, tostring(e.eqS), tostring(C.ID_PRODUITS.VIP), tostring(l.vip), table.concat(Et.badges(), ","), tostring(e.badE),
		tostring(Et.saison() ~= nil), table.concat(bun, ",") }, "|")
end

local function appliquerOnglets()
	construireRail()
	local restr = Et.restreint()
	if onglet == "caisses" and restr then onglet = "skins" end
	if onglet == "skins" and not restr then onglet = "caisses" end
	-- une rubrique qui n'est plus là (ex. LUCK en pays restreint) : retour à l'accueil
	if not table.find(U.idsRail or {}, onglet) then onglet = (U.idsRail and U.idsRail[1]) or "pieces" end
	if not constructeur(onglet) and onglet ~= "skins" then onglet = "pieces" end
	vus[onglet] = true
	peindreRail()
	for k, p in pairs(U.pages) do p.Visible = k == onglet end
end

majPage = function()
	if not construit then return end
	U.solde.Text = C.formater(Et.pieces())
	appliquerOnglets()
	if onglet == "skins" then
		if not U.skinsConstruit then construireSkins(U.pages.skins) end
		majSkins()
		majAnim()
		return
	end
	local sig = signature(onglet)
	if signatures[onglet] ~= sig then
		signatures[onglet] = sig
		local page = U.pages[onglet]
		local groupe = "page_" .. onglet
		D.oublier(groupe)
		for _, ch in ipairs(page:GetChildren()) do ch:Destroy() end
		local f = constructeur(onglet)
		if f then
			local ok, err = pcall(f, page, groupe)
			if not ok then warn("[LOBBY] boutique (page " .. onglet .. ") : " .. tostring(err)) end
		end
	end
	majAnim()
end

changerOnglet = function(nom)
	onglet = ALIAS[string.lower(tostring(nom or ""))] or onglet
	majPage()
end

-- en-tête : la LUCK active (trèfle, x2, minuteur) et le solde de pièces, à gauche de la croix
local function construireEntete(cadre)
	local tactile = S.tactile()
	local h = tactile and 46 or 42
	local droite = tactile and 76 or 70
	local zone = S.cadre(cadre, { Name = "EnteteBoutique", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -droite, 0, 15), Size = UDim2.fromOffset(0, h),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, ZIndex = 33 })
	local l = S.liste(zone, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	-- une pilule cliquable : un bouton transparent qui prend la taille de la pilule posée dedans
	local function pilule(nom, ordre, props)
		local b = S.bouton(zone, { Name = nom, LayoutOrder = ordre, Size = UDim2.fromOffset(0, h - 4), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1,
			Text = "", AutoButtonColor = false, ZIndex = 33 })
		local p = S.pill(b, { Size = UDim2.fromOffset(0, h - 4), ZIndex = 33 })
		S.appliquer(p, props)
		return b, p
	end
	-- luck active : trèfle, « 2X », minuteur (un clic : la rubrique LUCK)
	local bl, pl = pilule("Luck", 1, { BackgroundColor3 = Color3.fromRGB(16, 52, 34), BackgroundTransparency = 0.05 })
	bl.Visible = false
	bl:SetAttribute("SonBouton", "Onglet")
	local lis = pl:FindFirstChild("Lisere")
	if lis then
		lis.Color = D.VERT_LUCK
		lis.Transparency = 0.2
	end
	D.trefle(pl, { LayoutOrder = 1, Size = UDim2.fromOffset(h - 14, h - 14), ZIndex = 34 })
	local tl = texte(pl, { LayoutOrder = 2, Size = UDim2.fromOffset(0, h - 12), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 20,
		TextColor3 = Color3.fromRGB(170, 255, 170), ZIndex = 34 }, 2)
	local tt = texte(pl, { LayoutOrder = 3, Size = UDim2.fromOffset(0, h - 12), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 18, ZIndex = 34 }, 1.5)
	bl.Activated:Connect(function()
		if rubriqueVisible("luck") then changerOnglet("luck") end
	end)
	-- solde de pièces (un clic : la rubrique COINS)
	local bs, solde = pilule("Solde", 2, nil)
	bs:SetAttribute("SonBouton", "Onglet")
	S.icPiece(solde, h - 16, { LayoutOrder = 1, ZIndex = 34 })
	U.solde = titre(solde, "0", { LayoutOrder = 2, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, TextColor3 = PIECE, ZIndex = 34 })
	U.solde.TextScaled = false
	U.solde.TextSize = 24
	bs.Activated:Connect(function() changerOnglet("pieces") end)
	-- minuteur (chaque image ; le texte ne change que s'il bouge)
	local dernier = ""
	D.animer("entete", zone, function()
		local m = luckActive()
		local actif = m > 1
		if bl.Visible ~= actif then bl.Visible = actif end
		if not actif then return end
		local reste = luckRestante()
		local lt = luckTable()
		-- le minuteur ne compte que si c'est la luck temporaire qui donne le multiplicateur actuel
		local temp = reste > 0 and (tonumber(lt.temp) or m) >= m
		local s = fmtMult(m) .. "|" .. (temp and formaterDuree(reste) or "")
		if s ~= dernier then
			dernier = s
			tl.Text = fmtMult(m) .. "X"
			tt.Text = temp and formaterDuree(reste) or ""
			tt.Visible = temp
		end
	end)
end

local function construire(contenu, cadre)
	U.zoneRail = S.cadre(contenu, { Name = "Rail", Size = UDim2.new(0, LARGEUR_RAIL, 1, 0), BackgroundTransparency = 1 })
	local x = LARGEUR_RAIL + 16
	local zp = S.cadre(contenu, { Name = "Pages", Position = UDim2.fromOffset(x, 0), Size = UDim2.new(1, -x, 1, 0), BackgroundTransparency = 1 })
	U.pages = {}
	for _, id in ipairs(PAGES) do
		U.pages[id] = S.cadre(zp, { Name = "Page_" .. id, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	end
	construireEntete(cadre or contenu)
	construit = true
	construireRail()
end

---------------------------------------------------------------------------
-- MERCI (achats reçus)
---------------------------------------------------------------------------
local function merci(cle, lignes)
	local p = C.PRODUIT[cle or ""]
	S.son("Achat")
	local b = p and p.type == "bundle" and C.BUNDLE[p.bundle] -- (2027-01-02) « ANDROMEDA BUNDLE » (traduit), ses deux armes dessous
	M.ecranGains("THANK YOU!", (b and (b.nom .. " BUNDLE")) or (p and ("You got: " .. p.nom)) or nil, lignes)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	D = require(script.Parent:WaitForChild("BoutiqueDeco"))
	D.init(S, C)
	local mp = script.Parent:FindFirstChild("BoutiquePages")
	if mp then
		local ok, r = pcall(require, mp)
		if ok and type(r) == "table" then Pg = r else warn("[LOBBY] BoutiquePages : " .. tostring(r)) end
	end
	if type(C.PASSE.OBJECTIF) == "table" then
		OBJ_ID = C.PASSE.OBJECTIF.id or OBJ_ID
		OBJ_PALIER = tonumber(C.PASSE.OBJECTIF.palier) or C.PASSE.PALIERS_MAX
	end
	-- ce que débloque la piste premium (carte PREMIUM PASS)
	local plat = {}
	for _, r in ipairs(C.PASSE.PREMIUM) do aplatir(r, plat) end
	for _, r in ipairs(plat) do
		local o = r.t == "objet" and C.OBJET[r.id]
		if o and o.type == "sheriff" then table.insert(PREMIUM.skins, o.id) end
	end
	-- la boîte à outils de BoutiquePages
	B.ctx, B.C, B.S, B.Et, B.P, B.D = ctx, C, S, Et, P, D
	B.texte, B.titre, B.tailleMax, B.carre, B.rond = texte, titre, tailleMax, carre, rond
	B.boutonDans, B.boutonPrixDans, B.desactiver, B.etiquette = boutonDans, boutonPrixDans, desactiver, etiquette
	B.acheter, B.hBouton, B.voile, B.boite, B.titreSection = acheter, hBouton, voile, boite, titreSection
	B.luckActive, B.luckRestante, B.luckTable, B.texteLuck, B.fmtMult = luckActive, luckRestante, luckTable, texteLuck, fmtMult
	B.formaterDuree, B.texteDuree, B.estVIP, B.tasPieces, B.dessinX2 = formaterDuree, texteDuree, estVIP, tasPieces, dessinX2
	B.clicVitrine, B.vitrineDispo, B.iconeRecompense = clicVitrine, vitrineDispo, iconeRecompense
	B.changerOnglet = function(nom) changerOnglet(nom) end
	B.ficheAchat = function(cle) return M.ficheAchat(cle) end
	B.fermerFiche = fermerFiche
	B.ouvrirFiche = function(fond)
		-- une fiche de BoutiquePages s'ouvre : elle prend la place de l'ancienne et anime le groupe « fiche »
		fermerFiche()
		U.fiche = fond
		majAnim()
	end
	B.rubriqueVisible = rubriqueVisible
	B.OR, B.BLEU, B.VERT, B.ROUGE, B.GRIS, B.CARTE, B.PIECE, B.BLANC = OR, BLEU, VERT, ROUGE, GRIS, CARTE, PIECE, BLANC
	B.DEG_OR, B.DEG_NOEL, B.DEG_BLEU = DEG_OR, DEG_NOEL, DEG_BLEU
	B.meilleureRarete = meilleureRarete
	if Pg and Pg.init then
		local ok, err = pcall(Pg.init, B)
		if not ok then
			warn("[LOBBY] BoutiquePages init : " .. tostring(err))
			Pg = nil
		end
	end

	P.enregistrer("boutique", {
		titre = "SHOP", icone = "menu_boutique", largeur = 1180, hauteur = 720, couleur = VERT,
		construire = function(contenu, cadre) construire(contenu, cadre) end,
		ouvrir = function(args)
			if not construit then return end
			if type(args) == "table" and args.onglet then
				-- (2026-12-23) base = un skin : la page COLORS s'ouvre sur ses couleurs
				if args.base and Pg and Pg.choisirFamille then
					Pg.choisirFamille(args.base)
					signatures.couleurs = nil
				end
				changerOnglet(args.onglet)
			else
				majPage()
			end
		end,
		fermer = function() end,
	})
	-- les animations : seulement quand la boutique (ou une de ses fiches) se voit
	if P.surChange then P.surChange(function() majAnim() end) end
	Et.surChange(function()
		local fc = U.ficheCotes
		if fc and fc.ep ~= Et.global.ep then
			U.ficheCotes = nil
			if fc.fond == U.fiche and fc.fond.Parent then task.defer(M.ficheAchat, fc.cle) end
		end
		if construit and P.ouvert() == "boutique" then majPage() end
	end)
	-- achat Robux reçu : écran THANK YOU (une caisse achetée : c'est l'écran d'ouverture qui s'en occupe)
	Et.surEvt("achat", function(t)
		local lignes = type(t.lignes) == "table" and t.lignes or {}
		if #lignes == 0 then return end
		-- (2026-12-22) série de kills restaurée : la grosse flamme à gauche se rallume (FlammeSerie), pas d'écran par-dessus
		if #lignes == 1 and lignes[1].t == "streak" then return end
		if ctx.dansLobby() then
			merci(t.cle, lignes)
		else
			table.insert(merciEnAttente, { cle = t.cle, lignes = lignes })
		end
	end)
	-- (LOBBY v5) la luck temporaire vient de finir (événement de l'agent ÉCONOMIE)
	Et.surEvt("luck", function(t)
		-- (2026-12-31) la fiche ouverte montre des chances avec l'ancienne luck : elle est refaite
		local fc = U.ficheCotes
		if fc then
			U.ficheCotes = nil
			if fc.fond == U.fiche and fc.fond.Parent then task.defer(M.ficheAchat, fc.cle) end
		end
		if type(t) == "table" and t.raison == "fin" and ctx.dansLobby() then P.toast("Your luck has ended", true) end
	end)
	-- game pass 2X COINS acheté (le VIP, lui, a son événement « achat » envoyé par le serveur)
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
