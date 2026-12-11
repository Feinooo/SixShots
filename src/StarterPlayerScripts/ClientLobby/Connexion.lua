--[[
	SIX SHOTS — LOBBY : RÉCOMPENSES DE CONNEXION (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11,
	mission LOBBY (E1)
	Panneau « connexion » (DAILY REWARDS) : 10 cases (jour 1 à 10). Jours passés cochés (assombris), jour actuel mis
	en avant (TODAY, contour doré), le suivant marqué NEXT, le 10e en GROS à droite (cadeau doré ; pendant Noël la
	CHRISTMAS CRATE : C.CONNEXION[10].noel). En bas : ce qu'on a reçu aujourd'hui, « Come back in 5h 12m for day 4! »
	(compte à rebours vers cx.prochain, heure du serveur) et « Miss a day? No problem, your streak keeps going. ».
	S'ouvre TOUT SEUL à l'arrivée si cx.vu == false (son « Jour », « Jour10 » le 10e jour) : montre ce qui vient d'être
	reçu (action Jour -> lignes) puis appelle VuJour à la fermeture. Bouton OPEN CRATE si une caisse vient d'être reçue.
	Contrat : docs/lobby/CONTRAT_UI.md.
]]

local M = {}

local C, S, Et, P, ctx
local U = {}
local cases = {}          -- [1..10]
local construit = false
local aVoir = false       -- le cadeau du jour n'a pas encore été vu (cx.vu == false à l'ouverture)
local autoFait = false    -- ouverture automatique déjà faite (ou panneau déjà ouvert à la main)
local attenteAuto = false
local jeton = 0           -- change à chaque ouverture / fermeture (arrête le compte à rebours)
local recu = nil          -- lignes reçues aujourd'hui (action Jour)
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local NB_JOURS = 10

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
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

-- récompense du jour d ; le 10e jour pendant Noël = la version de Noël
local function recompenseJour(d)
	local r = C.CONNEXION[d]
	if type(r) == "table" and r.noel and Et.noelActif() then return r.noel end
	return r
end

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

local function resumeTexte(lignes)
	local morceaux = {}
	for _, l in ipairs(lignes) do
		if type(l) == "table" and (l.t == "pieces" or l.t == "xp" or l.t == "caisse") then
			table.insert(morceaux, C.texteRecompense(l))
		elseif type(l) == "table" and l.t == "objet" then
			local o = C.OBJET[l.id]
			table.insert(morceaux, o and string.upper(o.nom) or tostring(l.id))
		end
	end
	return table.concat(morceaux, " + ")
end

-- « 5h 12m » / « 12m 30s »
local function duree(s)
	s = math.max(0, math.floor(s))
	local h = math.floor(s / 3600)
	local m = math.floor((s % 3600) / 60)
	if h > 0 then return h .. "h " .. m .. "m" end
	return m .. "m " .. (s % 60) .. "s"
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
local function tasPieces(parent, n)
	local niveau = n < 200 and 1 or (n < 400 and 2 or (n < 700 and 3 or (n < 2000 and 4 or 5)))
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

local function badgeTexte(parent, texte, couleur)
	local c = carre(parent, 0.78)
	c.BackgroundTransparency = 0
	c.BackgroundColor3 = couleur
	S.arrondi(c, 10)
	S.contour(c, 2.5, NOIR, 0)
	S.texte(c, { Position = UDim2.fromScale(0.1, 0.2), Size = UDim2.fromScale(0.8, 0.6), Text = texte, Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	return c
end

-- cadeau : image « cadeau » / « cadeau_gros », ou un paquet dessiné (doré pour le gros)
local function dessinCadeau(parent, gros)
	local img = S.img(gros and "cadeau_gros" or "cadeau")
	if img then return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) end
	local f = carre(parent, 0.94)
	local coul = gros and Color3.fromRGB(255, 200, 60) or S.THEME.rouge
	local ruban = gros and Color3.fromRGB(220, 40, 70) or S.THEME.accent
	local boite = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.96), Size = UDim2.fromScale(0.74, 0.5), BackgroundColor3 = coul:Lerp(NOIR, 0.12), ZIndex = 1 })
	S.arrondi(boite, 5)
	S.contour(boite, 2.5, NOIR, 0)
	S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(0.2, 1), BackgroundColor3 = ruban })
	local couv = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.86, 0.18), BackgroundColor3 = coul, ZIndex = 2 })
	S.arrondi(couv, 5)
	S.contour(couv, 2.5, NOIR, 0)
	S.cadre(couv, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(0.18, 1), BackgroundColor3 = ruban })
	S.arrondi(S.cadre(couv, { Position = UDim2.fromScale(0.05, 0.15), Size = UDim2.fromScale(0.3, 0.2), BackgroundColor3 = BLANC, BackgroundTransparency = 0.6 }), 2)
	-- noeud : deux boucles + le centre
	for _, s in ipairs({ -1, 1 }) do
		local boucle = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + s * 0.12, 0.27), Size = UDim2.fromScale(0.22, 0.15),
			Rotation = -s * 28, BackgroundColor3 = ruban, ZIndex = 3 })
		S.arrondi(boucle, 6)
		S.contour(boucle, 2, NOIR, 0)
	end
	local centre = rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31), Size = UDim2.fromScale(0.11, 0.11), BackgroundColor3 = ruban, ZIndex = 4 }))
	S.contour(centre, 2, NOIR, 0)
	return f
end

local function trait(parent, x1, y1, x2, y2, ep, couleur)
	local dx, dy = x2 - x1, y2 - y1
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset((x1 + x2) / 2, (y1 + y2) / 2),
		Size = UDim2.fromOffset(math.sqrt(dx * dx + dy * dy) + ep * 0.6, ep), Rotation = math.deg(math.atan(dy / math.max(dx, 0.001))), BackgroundColor3 = couleur })
	S.arrondi(f, math.floor(ep / 2))
	return f
end

local function coche(parent, taille, props)
	local f = rond(S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundColor3 = S.THEME.vert }))
	S.contour(f, 2.5, NOIR, 0)
	local ep = math.max(3, math.floor(taille * 0.14))
	trait(f, taille * 0.26, taille * 0.52, taille * 0.43, taille * 0.69, ep, BLANC)
	trait(f, taille * 0.43, taille * 0.69, taille * 0.75, taille * 0.33, ep, BLANC)
	for k, v in pairs(props or {}) do f[k] = v end
	return f
end

local function iconeRecompense(parent, r)
	if type(r) ~= "table" then return end
	if r.t == "caisse" then
		dessinCaisse(parent, r.id)
	elseif r.t == "pieces" then
		tasPieces(parent, tonumber(r.n) or 0)
	elseif r.t == "xp" then
		badgeTexte(parent, "XP", S.THEME.cyan)
	elseif r.t == "lot" then
		local id = caisseDe(r)
		if id then dessinCaisse(parent, id) else dessinCadeau(parent, true) end
	end
end

-- petites étincelles qui partent du centre d'une case
local function eclat(parent, couleur)
	for i = 1, 12 do
		local a = (i / 12) * math.pi * 2
		local p = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromOffset(11, 11), Rotation = 45,
			BackgroundColor3 = couleur, ZIndex = 7 })
		S.contour(p, 1.5, NOIR, 0.2)
		local dist = 70 + (i % 3) * 22
		S.tween(p, 0.75, { Position = UDim2.new(0.5, math.cos(a) * dist, 0.45, math.sin(a) * dist), BackgroundTransparency = 1, Size = UDim2.fromOffset(4, 4) })
		task.delay(0.8, function() p:Destroy() end)
	end
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
-- éléments communs à toutes les cases : voile + coche (passé), étiquette TODAY / NEXT, petite coche « reçu »
local function communs(c, f, grand)
	c.voile = S.cadre(f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 0.45, Visible = false, ZIndex = 4 })
	S.arrondi(c.voile, grand and 14 or 12)
	c.coche = coche(f, grand and 64 or 44, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Visible = false, ZIndex = 5 })
	-- étiquette à cheval sur le bord du haut, jamais plus large que la case (sur téléphone en portrait elle cachait « DAY N »)
	c.etiquette = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), Size = UDim2.new(0.82, 0, 0, 20), BackgroundColor3 = S.THEME.accent,
		Visible = false, ZIndex = 6 })
	local borne = Instance.new("UISizeConstraint")
	borne.MaxSize = Vector2.new(90, 20)
	borne.Parent = c.etiquette
	S.arrondi(c.etiquette, 7)
	S.contour(c.etiquette, 2, NOIR, 0)
	c.etiquetteTxt = S.texte(c.etiquette, { Size = UDim2.new(1, -6, 1, -2), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Text = "TODAY", Font = S.F.titre, TextScaled = true, TextColor3 = S.THEME.noir })
	tailleMax(c.etiquetteTxt, 13, 7)
	-- coche « reçu » en pastille sur le coin (à cheval sur le bord), pour ne pas cacher « DAY N »
	c.recu = coche(f, 24, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -4, 0, 2), Visible = false, ZIndex = 7 })
	c.ech = Instance.new("UIScale")
	c.ech.Parent = f
end

local function construireCase(parent, d)
	local r = C.CONNEXION[d]
	local c = { d = d }
	local f = S.cadre(parent, { LayoutOrder = d, BackgroundColor3 = S.THEME.carte })
	S.arrondi(f, 12)
	c.trait = S.contour(f, 2, NOIR, 0.15)
	c.cadre = f
	c.bandeau = S.cadre(f, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 0, 24), BackgroundColor3 = S.THEME.carte2 })
	S.arrondi(c.bandeau, 8)
	c.jour = S.texte(c.bandeau, { Size = UDim2.fromScale(1, 1), Text = "DAY " .. d, Font = S.F.titre, TextSize = 15 })
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 36), Size = UDim2.new(1, -16, 1, -(36 + 42)), BackgroundTransparency = 1 })
	iconeRecompense(zone, r)
	c.texte = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -6), Size = UDim2.new(1, -12, 0, 34), Text = C.texteRecompense(r),
		Font = S.F.titre, TextScaled = true, TextWrapped = true })
	tailleMax(c.texte, 15, 8)
	S.contourTexte(c.texte, 1.5, NOIR, 0.15)
	communs(c, f, false)
	return c
end

-- le 10e jour, en grand (cadeau doré ; Christmas Crate pendant Noël)
local function construireGros(parent)
	local c = { d = 10, noel = nil }
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.26, -6, 1, 0), BackgroundColor3 = BLANC })
	S.arrondi(f, 14)
	c.trait = S.contour(f, 3, S.THEME.accent, 0)
	c.cadre = f
	c.degrade = Instance.new("UIGradient")
	c.degrade.Rotation = 90
	c.degrade.Parent = f
	-- halo clair derrière le cadeau
	rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.86, 0.86), SizeConstraint = Enum.SizeConstraint.RelativeXX,
		BackgroundColor3 = BLANC, BackgroundTransparency = 0.78 }))
	c.bandeau = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0, 28), BackgroundColor3 = NOIR, BackgroundTransparency = 0.25 })
	S.arrondi(c.bandeau, 8)
	c.jour = S.texte(c.bandeau, { Size = UDim2.fromScale(1, 1), Text = "DAY 10", Font = S.F.titre, TextSize = 18, TextColor3 = S.THEME.accent })
	c.titreGros = S.texte(f, { Position = UDim2.fromOffset(8, 40), Size = UDim2.new(1, -16, 0, 26), Text = "BIG GIFT!", Font = S.F.titre, TextScaled = true })
	tailleMax(c.titreGros, 24, 10)
	S.contourTexte(c.titreGros, 2.5, NOIR, 0)
	c.zone = S.cadre(f, { Position = UDim2.fromOffset(12, 70), Size = UDim2.new(1, -24, 1, -(70 + 70)), BackgroundTransparency = 1 })
	c.texte = S.texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -10), Size = UDim2.new(1, -16, 0, 54), Text = "", Font = S.F.titre,
		TextScaled = true, TextWrapped = true })
	tailleMax(c.texte, 18, 9)
	S.contourTexte(c.texte, 2, NOIR, 0)
	communs(c, f, true)
	return c
end

local function construireBas(contenu, h, hB)
	local bas = S.cadre(contenu, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, h), BackgroundColor3 = S.THEME.carte })
	S.arrondi(bas, 12)
	S.contour(bas, 2, NOIR, 0.1)
	local larg = 470 -- place des boutons à droite
	U.recu = S.texte(bas, { Position = UDim2.fromOffset(18, 10), Size = UDim2.new(1, -(18 + larg), 0, 30), Text = "", Font = S.F.titre, TextScaled = true,
		TextColor3 = S.THEME.accent, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.recu, 26, 10)
	S.contourTexte(U.recu, 2, NOIR, 0)
	U.recuEch = Instance.new("UIScale")
	U.recuEch.Parent = U.recu
	U.retour = S.texte(bas, { Position = UDim2.fromOffset(18, 44), Size = UDim2.new(1, -(18 + larg), 0, 28), Text = "", Font = S.F.titre, TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.retour, 20, 9)
	S.contourTexte(U.retour, 1.5, NOIR, 0.1)
	U.note = S.texte(bas, { Position = UDim2.fromOffset(18, 76), Size = UDim2.new(1, -(18 + larg), 0, 22), Text = "Miss a day? No problem, your streak keeps going.",
		Font = S.F.gras, TextScaled = true, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.note, 15, 8)
	local bt = S.cadre(bas, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(450, hB + 14), BackgroundTransparency = 1 })
	local l = S.liste(bt, 12, true, Enum.HorizontalAlignment.Right)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.ouvrirCaisse = S.boutonAction(bt, "OPEN CRATE", S.THEME.texte, { LayoutOrder = 1, Size = UDim2.fromOffset(210, hB + 14), TextSize = 20, Visible = false })
	U.ok = S.boutonAction(bt, "COLLECT!", S.THEME.accent, { LayoutOrder = 2, Size = UDim2.fromOffset(210, hB + 14), TextSize = 22 })
	U.ok.Activated:Connect(function() P.fermer() end)
	U.ouvrirCaisse.Activated:Connect(function()
		if U.caisseRecue then ctx.ouvrir("caisses", { caisse = U.caisseRecue }) end
	end)
	-- écran étroit (téléphone tenu droit) : boutons plus petits et textes à la place qui reste (sinon ils étaient coupés)
	local function disposer()
		-- largeur en unités de l'interface (l'écran entier a une échelle globale : on la retire avec la hauteur connue)
		local a = bas.AbsoluteSize
		local etroit = a.X > 0 and a.Y > 0 and a.X * (h / a.Y) < 640
		local lb = etroit and 118 or 210
		local nb = U.ouvrirCaisse.Visible and 2 or 1
		local reserve = etroit and (nb * (lb + 12) + 8) or larg
		for _, b in ipairs({ U.ouvrirCaisse, U.ok }) do
			b.Size = UDim2.fromOffset(lb, hB + 14)
			b.TextSize = etroit and 15 or (b == U.ok and 22 or 20)
		end
		bt.Size = UDim2.fromOffset(etroit and nb * (lb + 12) or 450, hB + 14)
		for _, t in ipairs({ U.recu, U.retour, U.note }) do
			t.Size = UDim2.new(1, -(18 + reserve), 0, t.Size.Y.Offset) -- (ne pas toucher TextWrapped : le mettre à false coupe TextScaled)
			local c = t:FindFirstChildOfClass("UITextSizeConstraint")
			if c then
				if c:GetAttribute("Min") == nil then c:SetAttribute("Min", c.MinTextSize) end
				c.MinTextSize = etroit and 6 or c:GetAttribute("Min")
			end
		end
	end
	bas:GetPropertyChangedSignal("AbsoluteSize"):Connect(disposer)
	U.ouvrirCaisse:GetPropertyChangedSignal("Visible"):Connect(disposer)
	disposer()
end

local function construire(contenu)
	local hB = S.tactile() and 48 or 40
	local H_BAS = 112
	-- haut : phrase + série
	local phrase = S.texte(contenu, { Position = UDim2.fromOffset(4, 2), Size = UDim2.new(1, -240, 0, 30), Text = "A free gift every day you play! Collect all 10.",
		Font = S.F.titre, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(phrase, 20, 10)
	S.contourTexte(phrase, 1.5, NOIR, 0.1)
	local serie = S.cadre(contenu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(220, 34), BackgroundColor3 = S.THEME.accent })
	S.arrondi(serie, 9)
	S.contour(serie, 2, NOIR, 0)
	U.serie = S.texte(serie, { Size = UDim2.fromScale(1, 1), Text = "", Font = S.F.titre, TextSize = 17, TextColor3 = S.THEME.noir })
	-- jours 1 à 9 (5 + 4) et le 10e en grand à droite
	local zone = S.cadre(contenu, { Position = UDim2.fromOffset(0, 48), Size = UDim2.new(1, 0, 1, -(48 + H_BAS + 12)), BackgroundTransparency = 1 })
	local gauche = S.cadre(zone, { Size = UDim2.new(0.74, -6, 1, 0), BackgroundTransparency = 1 })
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.new(0.2, -8, 0.5, -5)
	g.CellPadding = UDim2.fromOffset(10, 10)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = gauche
	for d = 1, NB_JOURS - 1 do
		cases[d] = construireCase(gauche, d)
	end
	cases[NB_JOURS] = construireGros(zone)
	construireBas(contenu, H_BAS, hB)
	construit = true
end

---------------------------------------------------------------------------
-- MISE À JOUR
---------------------------------------------------------------------------
local function appliquer(c, etat)
	c.etat = etat
	c.voile.Visible = etat == "fait"
	c.coche.Visible = etat == "fait"
	c.recu.Visible = etat == "aujourdhui"
	c.etiquette.Visible = etat == "aujourdhui" or etat == "prochain"
	local gros = c.d == NB_JOURS
	if etat == "aujourdhui" then
		c.etiquette.BackgroundColor3 = S.THEME.accent
		c.etiquetteTxt.Text = "TODAY"
		c.trait.Color, c.trait.Thickness, c.trait.Transparency = gros and BLANC or S.THEME.accent, 3.5, 0
	elseif etat == "prochain" then
		c.etiquette.BackgroundColor3 = S.THEME.cyan
		c.etiquetteTxt.Text = "NEXT"
		c.trait.Color, c.trait.Thickness, c.trait.Transparency = S.THEME.cyan, 3, 0
	elseif gros then
		c.trait.Color, c.trait.Thickness, c.trait.Transparency = S.THEME.accent, 3, 0
	else
		c.trait.Color, c.trait.Thickness, c.trait.Transparency = NOIR, 2, 0.15
	end
	if not gros then
		local auj = etat == "aujourdhui"
		c.cadre.BackgroundColor3 = auj and Color3.fromRGB(72, 60, 26) or S.THEME.carte
		c.bandeau.BackgroundColor3 = auj and S.THEME.accent or S.THEME.carte2
		c.jour.TextColor3 = auj and S.THEME.noir or S.THEME.texte
	end
end

-- le 10e jour : cadeau doré, ou la Christmas Crate pendant Noël (refait si l'événement change)
local function majGros(c)
	local noel = Et.noelActif()
	if c.noel ~= noel then
		c.noel = noel
		for _, ch in ipairs(c.zone:GetChildren()) do ch:Destroy() end
		if noel then
			dessinCaisse(c.zone, "Noel")
			c.degrade.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 70, 100)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(255, 190, 70)),
				ColorSequenceKeypoint.new(1, Color3.fromRGB(40, 170, 100)) })
			c.titreGros.Text = "CHRISTMAS GIFT!"
		else
			dessinCadeau(c.zone, true)
			c.degrade.Color = ColorSequence.new(Color3.fromRGB(255, 216, 96), Color3.fromRGB(206, 122, 20))
			c.titreGros.Text = "BIG GIFT!"
		end
	end
	c.texte.Text = C.texteRecompense(recompenseJour(NB_JOURS))
end

local function cx()
	return type(Et.etat.cx) == "table" and Et.etat.cx or {}
end

local function jourActuel()
	return math.clamp(math.floor(tonumber(cx().j) or 0), 0, NB_JOURS)
end

local function majRetour()
	if not construit then return end
	local prochainT = tonumber(cx().prochain)
	local jour = (jourActuel() % NB_JOURS) + 1
	if not prochainT then
		U.retour.Text = "Play every day to get all 10 gifts!"
		return
	end
	local reste = prochainT - workspace:GetServerTimeNow()
	if reste > 0 then
		U.retour.Text = "Come back in " .. duree(reste) .. " for day " .. jour .. "!"
	else
		U.retour.Text = "Day " .. jour .. " is ready! Join the game again to get it."
	end
end

local function majTout()
	if not construit then return end
	local j = jourActuel()
	local prochain = (j % NB_JOURS) + 1
	U.serie.Text = j > 0 and ("DAY " .. j .. " OF " .. NB_JOURS) or "YOUR FIRST GIFT"
	for d = 1, NB_JOURS do
		local etat
		if j > 0 and d < j then
			etat = "fait"
		elseif d == j then
			etat = "aujourdhui"
		elseif d == prochain then
			etat = "prochain"
		else
			etat = "futur"
		end
		appliquer(cases[d], etat)
	end
	majGros(cases[NB_JOURS])
	-- ce qu'on a reçu aujourd'hui
	local texte
	if recu and #recu > 0 then
		texte = resumeTexte(recu)
	elseif j > 0 then
		texte = C.texteRecompense(recompenseJour(j))
	end
	U.recu.Text = texte and ("TODAY YOU GOT: " .. texte) or "Your first gift is on its way!"
	-- une caisse reçue aujourd'hui et pas encore ouverte : bouton OPEN CRATE
	local idC
	if recu then
		for _, l in ipairs(recu) do
			if type(l) == "table" and l.t == "caisse" then idC = l.id break end
		end
	end
	if not idC and j > 0 then idC = caisseDe(recompenseJour(j)) end
	U.caisseRecue = (idC and Et.caisses(idC) > 0) and idC or nil
	U.ouvrirCaisse.Visible = U.caisseRecue ~= nil
	U.ok.Text = aVoir and "COLLECT!" or "OK"
	majRetour()
end

-- le cadeau du jour apparaît (ouverture automatique à l'arrivée)
local function reveler()
	local j = jourActuel()
	local c = cases[j]
	if not c then return end
	S.son(j == NB_JOURS and "Jour10" or "Jour")
	c.ech.Scale = 0.45
	S.tween(c.ech, 0.55, { Scale = 1 }, Enum.EasingStyle.Back)
	eclat(c.cadre, S.THEME.accent)
	U.recuEch.Scale = 0.6
	S.tween(U.recuEch, 0.45, { Scale = 1 }, Enum.EasingStyle.Back)
end

---------------------------------------------------------------------------
-- OUVERTURE AUTOMATIQUE À L'ARRIVÉE (cx.vu == false)
---------------------------------------------------------------------------
local function essayerAuto()
	if autoFait or attenteAuto then return end
	if cx().vu ~= false then return end
	attenteAuto = true
	task.delay(2.5, function()
		attenteAuto = false
		if autoFait or cx().vu ~= false then return end
		if not ctx.dansLobby() then return end -- en match : on réessaiera au retour dans le lobby
		if P.ouvert() ~= nil or (ctx.enAttente and ctx.enAttente()) then
			essayerAuto() -- un autre menu est ouvert : on réessaie un peu plus tard
			return
		end
		autoFait = true
		ctx.ouvrir("connexion")
	end)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	NB_JOURS = #C.CONNEXION
	P.enregistrer("connexion", {
		titre = "DAILY REWARDS", largeur = 1060, hauteur = 650, couleur = S.THEME.rouge,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function()
			autoFait = true
			aVoir = cx().vu == false
			majTout()
			jeton += 1
			local mon = jeton
			-- compte à rebours (tant que le panneau est ouvert)
			task.spawn(function()
				while jeton == mon and P.ouvert() == "connexion" do
					majRetour()
					task.wait(1)
				end
			end)
			-- cadeau pas encore vu : ce qu'on vient de recevoir + la petite fête
			if aVoir then
				task.spawn(function()
					local ok, res = Et.action("Jour")
					if jeton ~= mon then return end
					if ok and type(res) == "table" and type(res.lignes) == "table" then recu = res.lignes end
					majTout()
					reveler()
				end)
			end
		end,
		fermer = function()
			jeton += 1
			if aVoir then
				aVoir = false
				task.spawn(function() Et.action("VuJour") end)
			end
		end,
	})
	Et.surChange(function()
		if construit and P.ouvert() == "connexion" then majTout() end
		essayerAuto()
	end)
	ctx.surMode(function(enLobby)
		if enLobby then essayerAuto() end
	end)
end

return M
