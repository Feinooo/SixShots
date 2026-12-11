--[[
	SIX SHOTS — LOBBY : PASSE DE COMBAT (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY (E1)
	Panneau « passe » (BATTLE PASS) :
	  - en haut : le palier actuel en grand, « SEASON 1 », « Tier 12 -> 13 », la barre d'XP (au palier 50 : la barre du
	    bonus « +150 COINS »), les parties restantes du jour avec DOUBLE XP (bj), CLAIM ALL, +1 TIER / +10 TIERS ;
	  - si pas premium : la bannière PREMIUM PASS (ce qu'elle débloque, aperçus 3D des skins, achat Robux) ;
	  - la frise des 50 paliers qui défile (s'ouvre centrée sur le palier actuel) : case PREMIUM (en haut, dorée) et
	    case GRATUITE (en bas) par palier ; états : verrouillé (voile + cadenas), à réclamer (contour qui brille +
	    CLAIM), réclamé (assombri + coche). Une caisse en récompense a son lien ODDS (panneau « caisses »).
	  - hors panneau : bandeau « TIER 13 UNLOCKED - claim your reward! » à chaque palier (Et.surEvt « palier »), montré
	    dans le lobby (gardé pour le retour au lobby si on était en match) ; petit message du bonus du palier 50.
	Les achats aléatoires (+1 / +10 TIERS, PREMIUM + 10 TIERS : il y a des caisses dans les paliers) passent par la
	fiche d'achat de la boutique (ctx.modules.Boutique.ficheAchat : contenu + chances AVANT le bouton BUY).
	Contrat : docs/lobby/CONTRAT_UI.md.
]]

local RunService = game:GetService("RunService")

local M = {}

local C, S, Et, P, ctx
local U = {}
local colonnes = {}      -- [n] = colonne du palier n
local brillants = {}     -- cases à réclamer (animation)
local construit = false
local occupe = false
local connAnim = nil
local palierEnAttente = nil
local PREMIUM = { skins = {}, couteaux = 0, pieces = 0 } -- ce que débloque la piste premium (calculé à l'init)
local COL_L, COL_E, PAD = 124, 8, 8                         -- largeur d'une colonne, écart, marge de la frise
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)

local rafraichir -- (déclarée plus bas)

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

-- id de la caisse d'une récompense (ou d'un lot), sinon nil
local function caisseDe(r)
	if type(r) ~= "table" then return nil end
	if r.t == "caisse" then return r.id end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if x.t == "caisse" then return x.id end
		end
	end
	return nil
end

-- rareté de l'objet d'une récompense (ou d'un lot), sinon nil
local function rareteRecompense(r)
	if type(r) ~= "table" then return nil end
	local o
	if r.t == "objet" then o = C.OBJET[r.id] end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if x.t == "objet" then o = C.OBJET[x.id] break end
		end
	end
	return o and o.rarete or nil
end

-- « 150 COINS + FRONTIER » (pour un message court)
local function resumeTexte(lignes)
	local morceaux = {}
	for _, l in ipairs(lignes) do
		if type(l) == "table" then
			if l.t == "objet" then
				local o = C.OBJET[l.id]
				local t = o and string.upper(o.nom) or tostring(l.id)
				if l.doublon then t = t .. " (duplicate: +" .. C.formater(l.pieces or 0) .. " COINS)" end
				table.insert(morceaux, t)
			elseif l.t == "pieces" or l.t == "xp" or l.t == "caisse" then
				table.insert(morceaux, C.texteRecompense(l))
			end
		end
	end
	return table.concat(morceaux, " + ")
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

-- une pièce (image « piece » ou pièce dessinée), placée en échelle dans un carré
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
-- tas de pièces : plus il y en a, plus le tas est gros (images pieces_1..5 si envoyées)
local function tasPieces(parent, n)
	local niveau = n < 200 and 1 or (n < 400 and 2 or (n < 700 and 3 or (n < 2000 and 4 or 5)))
	local img = S.img("pieces_" .. niveau)
	if img then return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) end
	local c = carre(parent, 1)
	for _, p in ipairs(TAS[niveau]) do piece(c, p[1], p[2], p[3]) end
	return c
end

-- caisse : son image ou une caisse dessinée à sa couleur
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
	S.arrondi(boite, 5)
	S.contour(boite, 2, NOIR, 0)
	local couv = S.cadre(boite, { Size = UDim2.fromScale(1, 0.36), BackgroundColor3 = coul, ZIndex = 1 })
	S.arrondi(couv, 5)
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

-- badge carré avec un texte court (« XP », « +10 »)
local function badgeTexte(parent, texte, couleur)
	local c = carre(parent, 0.78)
	c.BackgroundTransparency = 0
	c.BackgroundColor3 = couleur
	S.arrondi(c, 10)
	S.contour(c, 2.5, NOIR, 0)
	local t = S.texte(c, { Position = UDim2.fromScale(0.1, 0.2), Size = UDim2.fromScale(0.8, 0.6), Text = texte, Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	return c, t
end

-- petit cadenas dessiné (taille en pixels)
local function cadenas(parent, taille, couleur, props)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1 })
	local anse = rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.02), Size = UDim2.fromScale(0.58, 0.66), BackgroundTransparency = 1 }))
	local trait = Instance.new("UIStroke")
	trait.Thickness = math.max(2, math.floor(taille * 0.14))
	trait.Color = couleur
	trait.Parent = anse
	local corps = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.9, 0.58), BackgroundColor3 = couleur, ZIndex = 2 })
	S.arrondi(corps, math.max(2, math.floor(taille * 0.14)))
	S.contour(corps, 1.5, NOIR, 0.1)
	local trou = S.cadre(corps, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.18, 0.42), BackgroundColor3 = Color3.fromRGB(24, 26, 36) })
	S.arrondi(trou, 2)
	for k, v in pairs(props or {}) do f[k] = v end
	return f
end

-- trait droit de (x1, y1) à (x2, y2) en pixels (pour la coche ; toujours tracé de gauche à droite : x2 > x1)
local function trait(parent, x1, y1, x2, y2, ep, couleur)
	local dx, dy = x2 - x1, y2 - y1
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset((x1 + x2) / 2, (y1 + y2) / 2),
		Size = UDim2.fromOffset(math.sqrt(dx * dx + dy * dy) + ep * 0.6, ep), Rotation = math.deg(math.atan(dy / math.max(dx, 0.001))), BackgroundColor3 = couleur })
	S.arrondi(f, math.floor(ep / 2))
	return f
end

-- coche blanche dans un rond vert (taille en pixels)
local function coche(parent, taille, props)
	local f = rond(S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundColor3 = S.THEME.vert }))
	S.contour(f, 2.5, NOIR, 0)
	local ep = math.max(3, math.floor(taille * 0.14))
	trait(f, taille * 0.26, taille * 0.52, taille * 0.43, taille * 0.69, ep, BLANC)
	trait(f, taille * 0.43, taille * 0.69, taille * 0.75, taille * 0.33, ep, BLANC)
	for k, v in pairs(props or {}) do f[k] = v end
	return f
end

-- icône d'une récompense dans parent (qui a déjà sa taille) : aperçu 3D, caisse, pièces, XP...
local function iconeRecompense(parent, r)
	if type(r) ~= "table" then return end
	if r.t == "lot" then
		local liste = r.liste or {}
		local principal
		for _, x in ipairs(liste) do
			if x.t == "objet" then principal = x break end
		end
		if not principal then
			for _, x in ipairs(liste) do
				if x.t == "caisse" then principal = x break end
			end
		end
		principal = principal or liste[1]
		iconeRecompense(parent, principal)
		-- le lot contient aussi des pièces : petit tas dans le coin
		for _, x in ipairs(liste) do
			if x ~= principal and x.t == "pieces" then
				local coin = S.cadre(parent, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1), Size = UDim2.fromScale(0.46, 0.46),
					SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, ZIndex = 3 })
				piece(coin, 0.5, 0.5, 1)
				break
			end
		end
		return
	end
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
	end
end

---------------------------------------------------------------------------
-- MESSAGES (gains, bandeau du palier)
---------------------------------------------------------------------------
-- montre ce qu'on vient de réclamer : grand écran de la boutique pour un objet / une caisse / plusieurs gains,
-- sinon un message court
local function montrerGains(lignes, titre, force)
	lignes = type(lignes) == "table" and lignes or {}
	if #lignes == 0 then return end
	local gros = force == true or #lignes > 1
	for _, l in ipairs(lignes) do
		if type(l) == "table" and (l.t == "objet" or l.t == "caisse") then gros = true end
	end
	local B = ctx.modules.Boutique
	if gros and B and B.ecranGains then
		B.ecranGains(titre, nil, lignes)
	else
		P.toast("YOU GOT: " .. resumeTexte(lignes), true)
	end
end

-- petit « +150 COINS » qui monte au-dessus de la case réclamée
local function flotter(c, lignes)
	local t = S.texte(c.bouton, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.35), Size = UDim2.new(1, 20, 0, 24),
		Text = resumeTexte(type(lignes) == "table" and lignes or {}), Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent, ZIndex = 8 })
	tailleMax(t, 18, 9)
	local tr = S.contourTexte(t, 2, NOIR, 0)
	S.tween(t, 0.9, { Position = UDim2.fromScale(0.5, 0.05), TextTransparency = 1 })
	S.tween(tr, 0.9, { Transparency = 1 })
	task.delay(1, function() t:Destroy() end)
end

-- bandeau « TIER 13 UNLOCKED - claim your reward! » (clic = ouvrir le passe)
local function bandeauPalier(niv)
	if U.bandeau and U.bandeau.Parent then U.bandeau:Destroy() end
	local b = Instance.new("TextButton")
	b.Name = "BandeauPalier"
	b.Text = ""
	b.AutoButtonColor = false
	b.AnchorPoint = Vector2.new(0.5, 0)
	b.Position = UDim2.new(0.5, 0, 0, -90)
	b.Size = UDim2.fromOffset(580, 60)
	b.BackgroundColor3 = S.THEME.accent
	b.BorderSizePixel = 0
	b.ZIndex = 83
	b.Parent = ctx.gui
	U.bandeau = b
	S.arrondi(b, 14)
	S.contour(b, 3, NOIR, 0)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(BLANC, Color3.fromRGB(235, 190, 150))
	g.Parent = b
	local t = S.texte(b, { Position = UDim2.fromOffset(16, 0), Size = UDim2.new(1, -32, 1, 0), Text = "TIER " .. tostring(niv) .. " UNLOCKED - claim your reward!",
		Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	tailleMax(t, 24, 12)
	S.son("Palier")
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, 140) }, Enum.EasingStyle.Back)
	b.Activated:Connect(function()
		S.son("clic")
		b:Destroy()
		ctx.ouvrir("passe")
	end)
	task.delay(4.6, function()
		if not b.Parent then return end
		S.tween(b, 0.3, { Position = UDim2.new(0.5, 0, 0, -90) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.35, function()
			if b.Parent then b:Destroy() end
		end)
	end)
end

---------------------------------------------------------------------------
-- ACHATS (Robux)
---------------------------------------------------------------------------
-- produit avec une part de hasard : fiche d'achat de la boutique (contenu + chances avant le bouton BUY)
local function acheterAvecFiche(cle)
	local B = ctx.modules.Boutique
	if B and B.ficheAchat then
		B.ficheAchat(cle)
	else
		P.toast("The shop is not ready yet", false)
	end
end
local function acheterDirect(cle)
	local ok, msg = Et.acheter(cle)
	if not ok then P.toast(tostring(msg or "Error"), false) end
end

---------------------------------------------------------------------------
-- CASES ET COLONNES DE LA FRISE
---------------------------------------------------------------------------
local function etatCase(n, piste, niv, prem)
	if Et.reclame(piste, n) then return "fait" end
	if n > niv then return "verrou" end
	if piste == "P" and not prem and n ~= 1 then return "premium" end
	return "reclamer"
end

local function reclamer(c)
	if occupe then return end
	occupe = true
	local ok, res = Et.action("Reclamer", c.piste, c.n)
	occupe = false
	if not ok then
		P.toast(tostring(res or "Error"), false)
		return
	end
	S.son("Reclamer")
	flotter(c, res)
	montrerGains(res, "TIER " .. c.n .. " REWARD")
	rafraichir()
end

local function clicCase(c)
	local e = c.etat
	if e == "reclamer" then
		reclamer(c)
	elseif e == "verrou" then
		P.toast("Reach tier " .. c.n .. " to unlock this reward", false)
	elseif e == "premium" then
		P.toast("Get the Premium Pass to unlock this reward", false)
	else
		S.son("clic")
		P.toast("Already claimed", true)
	end
end

local function construireCase(parent, n, piste)
	local r = (piste == "P" and C.PASSE.PREMIUM or C.PASSE.GRATUIT)[n]
	local prem = piste == "P"
	local c = { n = n, piste = piste, r = r, etat = "verrou" }
	local b = S.bouton(parent, { Position = prem and UDim2.fromOffset(0, 0) or UDim2.new(0, 0, 0.5, 24), Size = UDim2.new(1, 0, 0.5, -24), Text = "",
		AutoButtonColor = false, BackgroundColor3 = prem and Color3.fromRGB(62, 48, 24) or S.THEME.carte, ZIndex = 2 })
	S.arrondi(b, 10)
	c.traitBase = { couleur = prem and S.THEME.premium or NOIR, transp = prem and 0.3 or 0.2 }
	c.trait = S.contour(b, 2, c.traitBase.couleur, c.traitBase.transp)
	c.bouton = b
	-- icône sur un fond (teinté par la rareté pour un objet)
	local rar = rareteRecompense(r)
	local fondI = S.cadre(b, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 0.56, -6),
		BackgroundColor3 = rar and S.couleurRarete(rar):Lerp(S.THEME.carte2, 0.6) or (prem and Color3.fromRGB(92, 72, 34) or S.THEME.carte2) })
	S.arrondi(fondI, 8)
	iconeRecompense(S.cadre(fondI, { Position = UDim2.fromOffset(3, 3), Size = UDim2.new(1, -6, 1, -6), BackgroundTransparency = 1 }), r)
	if rar then
		local barre = S.cadre(fondI, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -3), Size = UDim2.new(1, -12, 0, 3), ZIndex = 3 })
		S.arrondi(barre, 2)
		S.peindreRarete(barre, rar)
	end
	-- texte court de la récompense
	c.texte = S.texte(b, { Position = UDim2.new(0, 5, 0.56, 3), Size = UDim2.new(1, -10, 0.24, -3), Text = C.texteRecompense(r), Font = S.F.titre,
		TextScaled = true, TextWrapped = true })
	tailleMax(c.texte, 14, 7)
	S.contourTexte(c.texte, 1.5, NOIR, 0.15)
	-- ligne d'état (bas) : CLAIM, TIER 14, PREMIUM ou CLAIMED
	local ligne = S.cadre(b, { Position = UDim2.new(0, 6, 0.8, 0), Size = UDim2.new(1, -12, 0.2, -6), BackgroundTransparency = 1 })
	c.pilule = S.cadre(ligne, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = S.THEME.vert, Visible = false })
	S.arrondi(c.pilule, 8)
	S.contour(c.pilule, 2, NOIR, 0)
	c.pEch = Instance.new("UIScale")
	c.pEch.Parent = c.pilule
	tailleMax(S.texte(c.pilule, { Size = UDim2.fromScale(1, 1), Text = "CLAIM", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir }), 16, 8)
	c.eTexte = S.texte(ligne, { Size = UDim2.fromScale(1, 1), Text = "", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.gris })
	tailleMax(c.eTexte, 13, 7)
	S.contourTexte(c.eTexte, 1.2, NOIR, 0.2)
	-- voile (verrouillé / réclamé), cadenas, coche
	c.voile = S.cadre(b, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 0.5, Visible = false, ZIndex = 4 })
	S.arrondi(c.voile, 10)
	c.cadenasGris = cadenas(b, 30, S.THEME.gris, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31), Visible = false, ZIndex = 5 })
	c.cadenasOr = cadenas(b, 30, S.THEME.premium, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31), Visible = false, ZIndex = 5 })
	c.coche = coche(b, 40, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31), Visible = false, ZIndex = 5 })
	-- lien ODDS d'une caisse (zone de toucher assez grande au doigt)
	local idC = caisseDe(r)
	if idC then
		local tactile = S.tactile()
		local hit = S.bouton(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(tactile and 56 or 48, tactile and 44 or 32),
			BackgroundTransparency = 1, Text = "", ZIndex = 6 })
		local pil = S.cadre(hit, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -9, 0, 9), Size = UDim2.fromOffset(40, 18), BackgroundColor3 = NOIR, BackgroundTransparency = 0.2 })
		S.arrondi(pil, 5)
		S.contour(pil, 1.2, S.THEME.cyan, 0.2)
		S.texte(pil, { Size = UDim2.fromScale(1, 1), Text = "ODDS", Font = S.F.titre, TextSize = 11, TextColor3 = S.THEME.cyan })
		hit.Activated:Connect(function()
			S.son("clic")
			ctx.ouvrir("caisses", { caisse = idC, cotes = true })
		end)
	end
	b.Activated:Connect(function() clicCase(c) end)
	return c
end

local function majCase(c, niv, prem)
	local e = etatCase(c.n, c.piste, niv, prem)
	c.etat = e
	c.pilule.Visible = e == "reclamer"
	c.eTexte.Visible = e ~= "reclamer"
	c.voile.Visible = e ~= "reclamer"
	c.voile.BackgroundTransparency = (e == "fait") and 0.42 or 0.5
	c.coche.Visible = e == "fait"
	c.cadenasGris.Visible = e == "verrou"
	c.cadenasOr.Visible = e == "premium"
	if e == "fait" then
		c.eTexte.Text, c.eTexte.TextColor3 = "CLAIMED", S.THEME.vert
	elseif e == "verrou" then
		c.eTexte.Text, c.eTexte.TextColor3 = "TIER " .. c.n, S.THEME.gris
	elseif e == "premium" then
		c.eTexte.Text, c.eTexte.TextColor3 = "PREMIUM", S.THEME.premium
	end
	if e == "reclamer" then
		table.insert(brillants, c)
	else
		c.trait.Color, c.trait.Transparency, c.trait.Thickness = c.traitBase.couleur, c.traitBase.transp, 2
		c.pEch.Scale = 1
	end
end

local function construireColonne(n)
	local col = { n = n }
	local f = S.cadre(U.defile, { LayoutOrder = n, Size = UDim2.new(0, COL_L, 1, 0), BackgroundTransparency = 1 })
	col.cadre = f
	-- surbrillance du palier actuel
	col.surbrillance = S.cadre(f, { Position = UDim2.fromOffset(-3, -3), Size = UDim2.new(1, 6, 1, 6), BackgroundColor3 = S.THEME.accent,
		BackgroundTransparency = 0.84, Visible = false, ZIndex = 1 })
	S.arrondi(col.surbrillance, 13)
	S.contour(col.surbrillance, 2, S.THEME.accent, 0.15)
	-- frise du milieu : trait de progression + rond du numéro
	col.trait = S.cadre(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, -COL_E / 2, 0.5, 0), Size = UDim2.new(1, COL_E, 0, 8),
		BackgroundColor3 = S.THEME.carte2, ZIndex = 2 })
	col.plein = S.cadre(col.trait, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = S.THEME.accent })
	col.rond = rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(38, 38),
		BackgroundColor3 = S.THEME.carte2, ZIndex = 3 }))
	col.rondTrait = S.contour(col.rond, 2.5, NOIR, 0)
	col.num = S.texte(col.rond, { Size = UDim2.fromScale(1, 1), Text = tostring(n), Font = S.F.titre, TextScaled = true })
	tailleMax(col.num, 17, 8)
	col.P = construireCase(f, n, "P")
	col.F = construireCase(f, n, "F")
	return col
end

local function majColonne(col, niv, prem, frac)
	local n = col.n
	local atteint = n <= niv
	local actuel = n == niv
	col.surbrillance.Visible = actuel
	local plein = 0
	if n < niv then
		plein = 1
	elseif actuel then
		plein = (niv >= C.PASSE.PALIERS_MAX) and 1 or (0.5 + 0.5 * frac)
	end
	col.plein.Size = UDim2.fromScale(plein, 1)
	col.rond.BackgroundColor3 = atteint and S.THEME.accent or S.THEME.carte2
	col.rond.Size = actuel and UDim2.fromOffset(46, 46) or UDim2.fromOffset(38, 38)
	col.rondTrait.Color = actuel and BLANC or NOIR
	col.rondTrait.Thickness = actuel and 3 or 2.5
	col.num.TextColor3 = atteint and S.THEME.noir or S.THEME.gris
	majCase(col.P, niv, prem)
	majCase(col.F, niv, prem)
end

---------------------------------------------------------------------------
-- DÉFILEMENT DE LA FRISE
-- (CanvasPosition est en unités du canevas, sans l'UIScale ; les tailles « Absolute » sont à l'écran : on convertit
-- avec la largeur réelle d'une colonne)
---------------------------------------------------------------------------
local function unite()
	local c1 = colonnes[1]
	local k = c1 and (c1.cadre.AbsoluteSize.X / COL_L) or 1
	if k <= 0.01 then k = 1 end
	return k
end

local function viserX(x, anime)
	local k = unite()
	local fen = U.defile.AbsoluteWindowSize.X / k
	local total = U.defile.AbsoluteCanvasSize.X / k
	x = math.clamp(x, 0, math.max(0, total - fen))
	if anime then
		S.tween(U.defile, 0.3, { CanvasPosition = Vector2.new(x, 0) })
	else
		U.defile.CanvasPosition = Vector2.new(x, 0)
	end
end

local function centrer(n, anime)
	local k = unite()
	local fen = U.defile.AbsoluteWindowSize.X / k
	viserX(PAD + (n - 1) * (COL_L + COL_E) + COL_L / 2 - fen / 2, anime)
end

local function defiler(nb)
	viserX(U.defile.CanvasPosition.X + nb * (COL_L + COL_E), true)
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
local function construireEntete(contenu)
	local h = S.tactile() and 104 or 96
	U.hEntete = h
	local e = S.cadre(contenu, { Size = UDim2.new(1, 0, 0, h), BackgroundTransparency = 1 })
	-- badge du palier
	local badge = S.cadre(e, { Size = UDim2.fromOffset(h, h), BackgroundColor3 = S.THEME.carte })
	S.arrondi(badge, 14)
	S.contour(badge, 3, S.THEME.accent, 0)
	S.texte(badge, { Position = UDim2.fromOffset(0, 8), Size = UDim2.new(1, 0, 0, 16), Text = "TIER", Font = S.F.titre, TextSize = 14, TextColor3 = S.THEME.gris })
	U.badgeNum = S.texte(badge, { Position = UDim2.fromOffset(6, 24), Size = UDim2.new(1, -12, 1, -30), Text = "1", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.accent })
	tailleMax(U.badgeNum, 60, 18)
	S.contourTexte(U.badgeNum, 3, NOIR, 0)
	-- milieu : saison, titre, barre d'XP, bonus du jour
	local mil = S.cadre(e, { Position = UDim2.fromOffset(h + 16, 0), Size = UDim2.new(1, -(h + 16 + 336), 1, 0), BackgroundTransparency = 1 })
	local ligne = S.cadre(mil, { Size = UDim2.new(1, 0, 0, 20), BackgroundTransparency = 1 })
	local ll = S.liste(ligne, 8, true)
	ll.VerticalAlignment = Enum.VerticalAlignment.Center
	local saison = S.texte(ligne, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, Text = C.PASSE.NOM,
		Font = S.F.titre, TextSize = 15, TextColor3 = S.THEME.accent })
	S.contourTexte(saison, 1.5, NOIR, 0.1)
	U.pastillePrem = S.cadre(ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = S.THEME.premium, Visible = false })
	S.arrondi(U.pastillePrem, 6)
	S.contour(U.pastillePrem, 1.5, NOIR, 0)
	S.marge(U.pastillePrem, 0, 8, 0, 8)
	S.texte(U.pastillePrem, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "PREMIUM", Font = S.F.titre, TextSize = 12, TextColor3 = S.THEME.noir })
	U.titre = S.texte(mil, { Position = UDim2.fromOffset(0, 22), Size = UDim2.new(1, 0, 0, 30), Text = "", Font = S.F.titre, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.titre, 26, 12)
	S.contourTexte(U.titre, 2, NOIR, 0.1)
	local fond = S.cadre(mil, { Position = UDim2.fromOffset(0, 56), Size = UDim2.new(1, 0, 0, 20), BackgroundColor3 = S.THEME.carte2 })
	S.arrondi(fond, 10)
	S.contour(fond, 2, NOIR, 0.05)
	U.xpBarre = S.cadre(fond, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = S.THEME.accent })
	S.arrondi(U.xpBarre, 10)
	local gb = Instance.new("UIGradient")
	gb.Rotation = 90
	gb.Color = ColorSequence.new(BLANC, Color3.fromRGB(215, 175, 130))
	gb.Parent = U.xpBarre
	U.xpTexte = S.texte(fond, { Size = UDim2.fromScale(1, 1), Text = "", Font = S.F.titre, TextScaled = true })
	tailleMax(U.xpTexte, 13, 8)
	S.contourTexte(U.xpTexte, 1.5, NOIR, 0)
	U.bonusJour = S.texte(mil, { Position = UDim2.fromOffset(0, 79), Size = UDim2.new(1, 0, 0, 16), Text = "", Font = S.F.titre, TextScaled = true,
		TextColor3 = S.THEME.cyan, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.bonusJour, 14, 8)
	S.contourTexte(U.bonusJour, 1.2, NOIR, 0.2)
	-- droite : CLAIM ALL, +1 TIER, +10 TIERS
	local dr = S.cadre(e, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 320, 1, 0), BackgroundTransparency = 1 })
	U.reclamerTout = S.boutonAction(dr, "CLAIM ALL", S.THEME.vert, { Size = UDim2.new(1, 0, 0.5, -3), TextSize = 20 })
	U.palier1 = S.boutonAction(dr, "", S.THEME.texte, { Position = UDim2.new(0, 0, 0.5, 3), Size = UDim2.new(0.5, -3, 0.5, -3), TextSize = 14 })
	U.palier10 = S.boutonAction(dr, "", S.THEME.texte, { Position = UDim2.new(0.5, 3, 0.5, 3), Size = UDim2.new(0.5, -3, 0.5, -3), TextSize = 14 })
	U.reclamerTout.Activated:Connect(function()
		if occupe then return end
		if Et.aReclamer() <= 0 then
			P.toast("Nothing to claim right now. Play to reach the next tier!", false)
			return
		end
		occupe = true
		U.reclamerTout.Text = "..."
		local ok, res = Et.action("ReclamerTout")
		occupe = false
		if not ok then
			P.toast(tostring(res or "Error"), false)
		else
			S.son("Reclamer")
			montrerGains(res, "REWARDS CLAIMED!", true)
		end
		rafraichir()
	end)
	U.palier1.Activated:Connect(function() acheterAvecFiche("PALIER_1") end)
	U.palier10.Activated:Connect(function() acheterAvecFiche("PALIER_10") end)
end

local function construireBanniere(contenu)
	local b = S.cadre(contenu, { Position = UDim2.fromOffset(0, U.hEntete + 8), Size = UDim2.new(1, 0, 0, 88), BackgroundColor3 = BLANC })
	U.banniere = b
	S.arrondi(b, 12)
	S.contour(b, 2.5, NOIR, 0)
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(80, 30, 140)), ColorSequenceKeypoint.new(0.55, Color3.fromRGB(136, 58, 200)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(226, 146, 36)) })
	g.Parent = b
	-- reflet qui passe (animé avec la frise)
	local reflet = S.cadre(b, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, ZIndex = 1 })
	S.arrondi(reflet, 12)
	U.refletDeg = Instance.new("UIGradient")
	U.refletDeg.Rotation = 20
	U.refletDeg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.44, 1), NumberSequenceKeypoint.new(0.5, 0.72),
		NumberSequenceKeypoint.new(0.56, 1), NumberSequenceKeypoint.new(1, 1) })
	U.refletDeg.Parent = reflet
	-- textes
	local titre = S.texte(b, { Position = UDim2.fromOffset(16, 8), Size = UDim2.new(0.36, -16, 0, 30), Text = "PREMIUM PASS", Font = S.F.titre, TextScaled = true,
		TextColor3 = S.THEME.premium, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
	tailleMax(titre, 28, 12)
	S.contourTexte(titre, 2.5, NOIR, 0)
	U.banniereTexte = S.texte(b, { Position = UDim2.fromOffset(16, 40), Size = UDim2.new(0.36, -16, 1, -46), Text = "", Font = S.F.gras, TextScaled = true,
		TextWrapped = true, RichText = true, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 2 })
	tailleMax(U.banniereTexte, 14, 8)
	S.contourTexte(U.banniereTexte, 1, NOIR, 0.35)
	-- aperçus des skins de la piste premium
	local ap = S.cadre(b, { Position = UDim2.new(0.36, 4, 0, 8), Size = UDim2.new(0.64, -360, 1, -16), BackgroundTransparency = 1, ZIndex = 2 })
	local la = S.liste(ap, 6, true)
	la.VerticalAlignment = Enum.VerticalAlignment.Center
	local nb = math.max(1, #PREMIUM.skins)
	for i, id in ipairs(PREMIUM.skins) do
		local f = S.cadre(ap, { LayoutOrder = i, Size = UDim2.new(1 / nb, -6, 1, 0), BackgroundColor3 = NOIR, BackgroundTransparency = 0.55 })
		S.arrondi(f, 8)
		local o = C.OBJET[id]
		if o then
			local barre = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -3), Size = UDim2.new(1, -12, 0, 3), ZIndex = 2 })
			S.arrondi(barre, 2)
			S.peindreRarete(barre, o.rarete)
		end
		local vp = Instance.new("ViewportFrame")
		vp.Size = UDim2.fromScale(1, 1)
		vp.BackgroundTransparency = 1
		vp.Parent = f
		S.apercuArme(vp, "Sheriff", id)
	end
	-- boutons d'achat
	local bt = S.cadre(b, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(340, 58), BackgroundTransparency = 1, ZIndex = 2 })
	U.achatPrem = S.boutonAction(bt, "", S.THEME.premium, { Size = UDim2.new(0.5, -4, 1, 0), TextSize = 15 })
	U.achatPremPlus = S.boutonAction(bt, "", S.THEME.texte, { Position = UDim2.new(0.5, 4, 0, 0), Size = UDim2.new(0.5, -4, 1, 0), TextSize = 13 })
	U.achatPrem.Activated:Connect(function() acheterDirect("PASS_PREMIUM") end)
	U.achatPremPlus.Activated:Connect(function() acheterAvecFiche("PASS_PREMIUM_PLUS") end)
end

local function etiquette(parent, texte, couleur, position)
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = position, Size = UDim2.fromOffset(78, 26), BackgroundColor3 = couleur })
	S.arrondi(f, 7)
	S.contour(f, 2, NOIR, 0)
	local t = S.texte(f, { Size = UDim2.fromScale(1, 1), Text = texte, Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	tailleMax(t, 13, 8)
	return f
end

local function construirePiste(contenu)
	U.piste = S.cadre(contenu, { BackgroundTransparency = 1 })
	-- étiquettes PREMIUM / FREE + flèches
	local lab = S.cadre(U.piste, { Size = UDim2.new(0, 84, 1, 0), BackgroundTransparency = 1 })
	etiquette(lab, "PREMIUM", S.THEME.premium, UDim2.fromScale(0.5, 0.25))
	etiquette(lab, "FREE", S.THEME.cyan, UDim2.fromScale(0.5, 0.75))
	U.cadenasP = cadenas(lab, 22, S.THEME.premium, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0.25, -18) })
	local hF = S.tactile() and 44 or 36
	local fl = S.cadre(lab, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(80, hF), BackgroundTransparency = 1 })
	local gauche = S.bouton(fl, { Size = UDim2.new(0.5, -3, 1, 0), Text = "<", TextSize = 22, AutoButtonColor = false })
	local droite = S.bouton(fl, { Position = UDim2.new(0.5, 3, 0, 0), Size = UDim2.new(0.5, -3, 1, 0), Text = ">", TextSize = 22, AutoButtonColor = false })
	for _, b in ipairs({ gauche, droite }) do
		S.arrondi(b, 9)
		S.contour(b, 2, NOIR, 0.1)
		S.survol(b, 1.08)
	end
	gauche.Activated:Connect(function() S.son("clic") defiler(-5) end)
	droite.Activated:Connect(function() S.son("clic") defiler(5) end)
	-- frise qui défile (horizontale)
	U.defile = S.defilante(U.piste, { Position = UDim2.fromOffset(90, 0), Size = UDim2.new(1, -90, 1, 0), CanvasSize = UDim2.new(0, 0, 1, -10) }, true)
	S.liste(U.defile, COL_E, true)
	S.marge(U.defile, 6, PAD, 4, PAD)
	for n = 1, C.PASSE.PALIERS_MAX do
		colonnes[n] = construireColonne(n)
	end
end

local function construire(contenu)
	construireEntete(contenu)
	construireBanniere(contenu)
	construirePiste(contenu)
	construit = true
end

-- place la frise sous l'entête (et sous la bannière si elle est là)
local function disposer()
	local y = U.hEntete + 8
	if U.banniere.Visible then y += 88 + 8 end
	U.piste.Position = UDim2.fromOffset(0, y)
	U.piste.Size = UDim2.new(1, 0, 1, -y)
end

---------------------------------------------------------------------------
-- MISE À JOUR
---------------------------------------------------------------------------
local function majBanniere(niv)
	local attente = 0
	for k = 2, niv do
		if not Et.reclame("P", k) then attente += 1 end
	end
	local noms = {}
	for _, id in ipairs(PREMIUM.skins) do
		local o = C.OBJET[id]
		if o then table.insert(noms, o.nom) end
	end
	local t = "Unlock " .. table.concat(noms, ", ") .. ", " .. PREMIUM.couteaux .. " knives and " .. C.formater(PREMIUM.pieces) .. " coins!"
	if attente > 0 then
		t = '<font color="#FFE27A">' .. attente .. " Premium reward" .. (attente > 1 and "s are" or " is") .. " waiting for you!</font>\n" .. t
	end
	U.banniereTexte.Text = t
	local v1, v2 = Et.produitVisible("PASS_PREMIUM"), Et.produitVisible("PASS_PREMIUM_PLUS")
	U.achatPrem.Visible, U.achatPremPlus.Visible = v1, v2
	U.achatPrem.Text = "GET PREMIUM\n" .. robux("PASS_PREMIUM")
	U.achatPremPlus.Text = "PREMIUM + 10 TIERS\n" .. robux("PASS_PREMIUM_PLUS")
	-- un seul bouton visible : il prend toute la place
	if v1 and not v2 then
		U.achatPrem.Size = UDim2.fromScale(1, 1)
	else
		U.achatPrem.Size = UDim2.new(0.5, -4, 1, 0)
	end
	if v2 and not v1 then
		U.achatPremPlus.Position, U.achatPremPlus.Size = UDim2.new(), UDim2.fromScale(1, 1)
	else
		U.achatPremPlus.Position, U.achatPremPlus.Size = UDim2.new(0.5, 4, 0, 0), UDim2.new(0.5, -4, 1, 0)
	end
end

rafraichir = function()
	if not construit then return end
	local niv = Et.niveau()
	local prem = Et.etat.prem == true
	local maxi = niv >= C.PASSE.PALIERS_MAX
	local xp = tonumber(Et.etat.xp) or 0
	local xpMax = math.max(1, tonumber(Et.etat.xpMax) or (maxi and C.ECO.XP_BONUS or C.coutPalier(niv)))
	local frac = math.clamp(xp / xpMax, 0, 1)
	-- entête
	U.badgeNum.Text = tostring(niv)
	U.titre.Text = maxi and "MAX TIER!" or ("Tier " .. niv .. "  ->  " .. (niv + 1))
	if maxi then
		U.xpTexte.Text = "BONUS  " .. C.formater(xp) .. " / " .. C.formater(xpMax) .. " XP  ->  +" .. C.ECO.BONUS_PIECES .. " COINS"
	else
		U.xpTexte.Text = C.formater(xp) .. " / " .. C.formater(xpMax) .. " XP"
	end
	U.xpBarre.BackgroundColor3 = maxi and S.THEME.vert or S.THEME.accent
	S.tween(U.xpBarre, 0.35, { Size = UDim2.fromScale(frac, 1) })
	local bj = tonumber(Et.etat.bj)
	if bj and bj > 0 then
		U.bonusJour.Text = bj .. (bj == 1 and " match" or " matches") .. " left today with DOUBLE XP"
		U.bonusJour.TextColor3 = S.THEME.cyan
	elseif bj then
		U.bonusJour.Text = "DOUBLE XP is back tomorrow"
		U.bonusJour.TextColor3 = S.THEME.gris
	else
		U.bonusJour.Text = ""
	end
	U.pastillePrem.Visible = prem
	-- CLAIM ALL
	local n = Et.aReclamer()
	if n > 0 then
		U.reclamerTout.Text = "CLAIM ALL (" .. n .. ")"
		U.reclamerTout.BackgroundColor3 = S.THEME.vert
		U.reclamerTout.TextColor3 = S.THEME.noir
	else
		U.reclamerTout.Text = "ALL CLAIMED"
		U.reclamerTout.BackgroundColor3 = S.THEME.carte2
		U.reclamerTout.TextColor3 = S.THEME.gris
	end
	-- +1 / +10 TIERS (cachés au palier 50 et dans les pays où c'est interdit)
	local v1, v10 = Et.produitVisible("PALIER_1"), Et.produitVisible("PALIER_10")
	U.palier1.Visible, U.palier10.Visible = v1, v10
	U.palier1.Text = "+1 TIER  " .. robux("PALIER_1")
	U.palier10.Text = "+10 TIERS  " .. robux("PALIER_10")
	U.reclamerTout.Size = (v1 or v10) and UDim2.new(1, 0, 0.5, -3) or UDim2.fromScale(1, 1)
	-- bannière premium
	U.banniere.Visible = not prem
	if not prem then majBanniere(niv) end
	U.cadenasP.Visible = not prem
	-- frise
	brillants = {}
	for k = 1, #colonnes do
		majColonne(colonnes[k], niv, prem, frac)
	end
	disposer()
end

-- animation (seulement quand le panneau est ouvert) : cases à réclamer qui brillent, reflet de la bannière
local function demarrerAnim()
	if connAnim then return end
	connAnim = RunService.Heartbeat:Connect(function()
		local t = os.clock()
		local s = (math.sin(t * 4.2) + 1) / 2
		for _, c in ipairs(brillants) do
			c.trait.Color = S.THEME.vert:Lerp(BLANC, s * 0.7)
			c.trait.Transparency = 0
			c.trait.Thickness = 2.5 + s * 1.5
			c.pEch.Scale = 1 + s * 0.07
		end
		if U.refletDeg then
			U.refletDeg.Offset = Vector2.new(((t * 0.35) % 2.6) - 1.3, 0)
		end
	end)
end

local function arreterAnim()
	if connAnim then
		connAnim:Disconnect()
		connAnim = nil
	end
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	-- ce que débloque la piste premium (pour la bannière)
	local function compter(r)
		if type(r) ~= "table" then return end
		if r.t == "lot" then
			for _, x in ipairs(r.liste or {}) do compter(x) end
		elseif r.t == "pieces" then
			PREMIUM.pieces += tonumber(r.n) or 0
		elseif r.t == "objet" then
			local o = C.OBJET[r.id]
			if o and o.type == "sheriff" then table.insert(PREMIUM.skins, o.id) end
			if o and o.type == "couteau" then PREMIUM.couteaux += 1 end
		end
	end
	for _, r in ipairs(C.PASSE.PREMIUM) do compter(r) end

	P.enregistrer("passe", {
		titre = "BATTLE PASS", largeur = 1150, hauteur = 740, couleur = S.THEME.premium,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function()
			if U.bandeau and U.bandeau.Parent then U.bandeau:Destroy() end
			rafraichir()
			demarrerAnim()
			-- la frise s'ouvre centrée sur le palier actuel (après la mise en page)
			task.delay(0.06, function()
				if P.ouvert() == "passe" then centrer(Et.niveau(), false) end
			end)
		end,
		fermer = function() arreterAnim() end,
	})
	Et.surChange(function()
		if construit and P.ouvert() == "passe" then rafraichir() end
	end)
	-- nouveau palier : bandeau dans le lobby (gardé pour le retour au lobby si on est en match)
	Et.surEvt("palier", function(t)
		local niv = tonumber(t.niv) or Et.niveau()
		if ctx.dansLobby() then
			if P.ouvert() == "passe" then
				S.son("Palier") -- le passe est déjà sous les yeux : juste le son (la frise se met à jour toute seule)
			else
				bandeauPalier(niv)
			end
		else
			palierEnAttente = niv
		end
	end)
	-- bonus du palier 50 (des pièces toutes les 2 000 XP)
	Et.surEvt("bonus", function(t)
		if ctx.dansLobby() then
			P.toast("MAX TIER BONUS: +" .. C.formater(tonumber(t.pieces) or C.ECO.BONUS_PIECES) .. " COINS", true)
		end
	end)
	ctx.surMode(function(enLobby)
		if not enLobby then
			if U.bandeau and U.bandeau.Parent then U.bandeau:Destroy() end
			return
		end
		if palierEnAttente then
			local niv = palierEnAttente
			palierEnAttente = nil
			task.delay(2, function()
				if ctx.dansLobby() and P.ouvert() ~= "passe" then bandeauPalier(niv) end
			end)
		end
	end)
end

return M
