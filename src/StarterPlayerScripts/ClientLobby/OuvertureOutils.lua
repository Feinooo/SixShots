--[[
	SIX SHOTS — LOBBY v5 : OUTILS PARTAGÉS DE L'OUVERTURE (ModuleScript, enfant du LocalScript ClientLobby, frère
	d'Ouverture). 2026-12-13, agent OUVERTURE (contrat docs/lobby_v5/CONTRAT_OUVERTURE.md).
	Pas dans la liste ORDRE du chargeur : c'est Ouverture qui le charge (require) et l'initialise.

	Repris de l'Ouverture v4 (mêmes règles, même format) pour être partagés entre :
	  - la scène 3D de l'ouverture (OuvertureScene) : la VRAIE caisse copiée dans le workspace (placement groupé
	    BulkMoveTo, une seule opération par image) ;
	  - le menu des caisses (Caisses.lua) : la caisse vivante dans un ViewportFrame (M.outils d'Ouverture, inchangé).
	Contenu :
	  Lots    : ce qui sort d'une caisse (skin, ou lot de pièces / XP / caisse : docs/lobby_v4/menage/FORMAT_LOTS.md),
	            nom affiché, icône 2D d'un lot ;
	  Caisse  : modèle ReplicatedStorage.LobbyCaisses.<id> (la X2 prend celui de sa « base »), attributs JSON
	            « Effets » et « Animations », copie rangée (corps / couvercle / serrure / néons / pièces animées),
	            repères (centre, haut, avant, charnière, fente, jaillissement, éclats), pose d'une image ;
	  Fx2D    : étoile et particules d'ambiance 2D (le héros du menu des caisses) ;
	  outils  : la table publique d'avant (M.outils d'Ouverture), même noms, mêmes paramètres.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local O = {}
local C, S

local POLICE = Enum.Font.FredokaOne
local ENCRE = Color3.fromRGB(22, 24, 38)
local CARTE = Color3.fromRGB(40, 46, 66)
local BLANC = Color3.new(1, 1, 1)
local BLANC_NEON = Color3.fromRGB(236, 242, 255)
local OR = Color3.fromRGB(255, 196, 70)
local CYAN = Color3.fromRGB(70, 210, 255)
O.BLANC, O.BLANC_NEON, O.OR = BLANC, BLANC_NEON, OR

-- néons posés sur le couvercle (v1) ; depuis la v2, tout nom qui finit par « _C » suit le couvercle
local SUIT_COUVERCLE = { Neon_Gemme = true, Neon_Bandes_C = true }
local TYPES_ANIM = { rotation = true, oscillation = true, translation = true }

---------------------------------------------------------------------------
-- PETITS OUTILS
---------------------------------------------------------------------------
function O.init(ctx)
	C, S = ctx.C, ctx.S
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	CYAN = (S.THEME and S.THEME.cyan) or CYAN
	O.ENCRE, O.POLICE, O.CYAN = ENCRE, POLICE, CYAN
end
O.ENCRE, O.POLICE, O.CYAN = ENCRE, POLICE, CYAN

-- contour d'un texte (Style.contourTexte, avec un secours)
function O.trait(t, ep, couleur)
	local s = t:FindFirstChildOfClass("UIStroke")
	if not s then
		local ok, r = pcall(S.contourTexte, t, ep or 1.5, couleur or ENCRE, 0)
		s = ok and r or nil
		if not s then
			s = Instance.new("UIStroke")
			s.Parent = t
		end
	end
	s.Thickness = ep or 1.5
	s.Color = couleur or ENCRE
	s.Transparency = 0
	return s
end

-- texte du lobby (police et contour du lobby)
function O.txt(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = POLICE
	O.trait(t, ep or 1.5)
	return t
end

function O.infoRarete(id)
	return C.RARETE[id or ""] or C.RARETES[1]
end

function O.parRang(t, rang)
	return t[math.clamp(math.floor(tonumber(rang) or 1), 1, #t)]
end

-- couleur de la LUMIÈRE d'une rareté (LIMITED : or ; son dégradé est peint à part)
function O.lumiere(r)
	return r.id == "LIMITED" and OR or r.couleur
end

function O.outBack(k)
	local c1 = 1.70158
	local c3 = c1 + 1
	return 1 + c3 * (k - 1) ^ 3 + c1 * (k - 1) ^ 2
end

-- couleurs d'un dégradé de rareté qui défilent (LIMITED : rouge / or / vert sapin) ; t en secondes
function O.couleurDegrade(t, r)
	local d = (r and r.degrade) or (C.RARETE.LIMITED and C.RARETE.LIMITED.degrade)
	if not d or #d == 0 then return OR end
	local x = (t * 1.3) % #d
	local i = math.floor(x)
	return d[i + 1]:Lerp(d[(i + 1) % #d + 1], x - i)
end

function O.nsq(...)
	local pts = {}
	local a = { ... }
	for i = 1, #a, 2 do table.insert(pts, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(pts)
end

---------------------------------------------------------------------------
-- (v5) LA LUCK DU JOUEUR (agent ÉCONOMIE : docs/lobby_v5/economie/API.md) : lue avec prudence (rien si ses patchs
-- ne sont pas encore là). -> { m = 2, perm = vrai si c'est la permanente qui joue, reste = secondes } ou nil
-- (pas de luck, luck bloquée dans un pays restreint, champ pas encore publié)
---------------------------------------------------------------------------
local function appel(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	return ok and r or nil
end

function O.luck(Et)
	if not Et then return nil end
	local L = appel(Et.luck)
	if type(L) ~= "table" then
		L = type(Et.etat) == "table" and type(Et.etat.luck) == "table" and Et.etat.luck or nil
	end
	if not L or L.bloque == true then return nil end
	local maintenant = workspace:GetServerTimeNow()
	local perm, temp, fin = tonumber(L.perm) or 0, tonumber(L.temp) or 0, tonumber(L.fin) or 0
	local tempActif = temp > 1 and fin > maintenant
	local m = tonumber(appel(Et.luckActive))
	if not m then m = math.max(perm, tempActif and temp or 0, 1) end
	if m <= 1.001 then return nil end
	local reste = tonumber(appel(Et.luckRestante)) or (tempActif and (fin - maintenant) or 0)
	-- c'est la permanente qui joue si elle est au moins aussi forte que la temporaire en cours
	local permanente = perm >= m - 0.001 or not tempActif or reste <= 0
	return { m = m, perm = permanente, reste = math.max(0, reste) }
end

-- « 2 » / « 1.5 » (x de la luck, sans zéro inutile)
function O.texteMult(m)
	m = math.floor((tonumber(m) or 1) * 100 + 0.5) / 100
	if m == math.floor(m) then return tostring(math.floor(m)) end
	return (string.gsub(string.format("%.2f", m), "0+$", ""))
end

-- « 71:59:12 » (C.formaterDuree de l'agent ÉCONOMIE, sinon le même format)
function O.duree(s)
	local r = C and appel(C.formaterDuree, s)
	if type(r) == "string" then return r end
	s = math.max(0, math.floor(tonumber(s) or 0))
	return string.format("%d:%02d:%02d", math.floor(s / 3600), math.floor((s % 3600) / 60), s % 60)
end

-- texte du bandeau : « LUCK x2 ACTIVE », puis « 71:59:12 » ou « PERMANENT »
function O.textesLuck(info)
	return "LUCK x" .. O.texteMult(info.m) .. " ACTIVE", info.perm and "PERMANENT" or O.duree(info.reste)
end

-- LE BANDEAU DE LA LUCK (menu des caisses + écran d'ouverture) : pilule sombre, trèfle vert, « LUCK x2 ACTIVE » et le
-- temps qui reste (ou PERMANENT). B.maj(Et) le met à jour (caché s'il n'y a pas de luck) et renvoie l'info (ou nil).
local VERT_LUCK = Color3.fromRGB(110, 235, 130)
function O.bandeauLuck(parent, props, hauteur)
	hauteur = hauteur or 34
	local f = S.cadre(parent, { Name = "BandeauLuck", Size = UDim2.fromOffset(0, hauteur), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = Color3.fromRGB(18, 34, 28), BackgroundTransparency = 0.04, Visible = false })
	for k, v in pairs(props or {}) do f[k] = v end
	local z = f.ZIndex
	S.arrondi(f, math.floor(hauteur / 2))
	local tr = S.contour(f, 2, VERT_LUCK, 0)
	if tr then
		local g = Instance.new("UIGradient")
		g.Color = ColorSequence.new(VERT_LUCK, Color3.fromRGB(255, 214, 90))
		g.Parent = tr
	end
	S.marge(f, 0, 14, 0, 10)
	local l = S.liste(f, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	-- trèfle à 4 feuilles (4 ronds), sans image
	local cote = math.floor(hauteur * 0.55)
	local trefle = S.cadre(f, { Size = UDim2.fromOffset(cote, cote), BackgroundTransparency = 1, LayoutOrder = 1, Rotation = 45, ZIndex = z })
	for i = 0, 3 do
		local feuille = S.cadre(trefle, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromScale(0.52, 0.52), BackgroundColor3 = VERT_LUCK, ZIndex = z,
			Position = UDim2.fromScale(0.5 + ((i == 1) and 0.22 or (i == 3) and -0.22 or 0), 0.5 + ((i == 0) and -0.22 or (i == 2) and 0.22 or 0)) })
		S.arrondi(feuille, 99)
	end
	local t1 = O.txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = math.floor(hauteur * 0.56),
		TextColor3 = VERT_LUCK, LayoutOrder = 2, ZIndex = z }, 2)
	local t2 = O.txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = math.floor(hauteur * 0.5),
		TextColor3 = BLANC, LayoutOrder = 3, ZIndex = z }, 1.5)
	local B = { cadre = f, t1 = t1, t2 = t2 }
	function B.maj(Et)
		local info = O.luck(Et)
		f.Visible = info ~= nil
		if info then
			local a, b = O.textesLuck(info)
			-- (2026-12-18, OUVERTURE v2) comparé au DERNIER TEXTE ÉCRIT, pas à .Text : la traduction remplace
			-- « LUCK x2 ACTIVE » par « CHANCE x2 ACTIVE » ; comparé à .Text, le bandeau réécrivait l'anglais à chaque
			-- image et clignotait entre les deux langues (et sa largeur avec)
			if B.a ~= a then B.a = a; t1.Text = a end
			if B.b ~= b then B.b = b; t2.Text = b end
		end
		return info
	end
	return B
end

---------------------------------------------------------------------------
-- LOTS : pièces, XP ou caisse qui sortent d'une caisse (lu avec prudence : marche aussi sans C.LOT / C.estLot)
---------------------------------------------------------------------------
local Lots = {}
O.Lots = Lots

-- un id de lot ? (toujours « L_... », jamais un id de skin)
function Lots.estId(id)
	if type(id) ~= "string" then return false end
	if type(C.estLot) == "function" then
		local ok, r = pcall(C.estLot, id)
		if ok then return r == true end
	end
	return string.sub(id, 1, 2) == "L_"
end

-- la récompense d'un lot du catalogue (ou nil)
function Lots.recompense(id)
	local def = type(C.LOT) == "table" and C.LOT[id or ""] or nil
	return (type(def) == "table" and type(def.r) == "table") and def.r or nil
end

-- nom affiché d'une entrée (skin ou lot), en MAJUSCULES
function Lots.nom(id, r)
	if type(r) == "table" then return C.texteRecompense(r) end
	if type(C.nomEntree) == "function" then
		local ok, n = pcall(C.nomEntree, id)
		if ok and type(n) == "string" and n ~= "" then return n end
	end
	local o = C.OBJET[id or ""]
	if o then return string.upper(o.nom) end
	local rl = Lots.recompense(id)
	if rl then return C.texteRecompense(rl) end
	return string.upper(tostring(id or "?"))
end

-- ce qui est sorti : { lot = récompense ou nil, objet = skin ou nil, rarete = id de rareté, nom = texte }
function Lots.decrire(res)
	local id = res.id
	local lot = type(res.lot) == "table" and res.lot or nil
	if not lot and Lots.estId(id) then lot = Lots.recompense(id) or { t = "?" } end
	local o = (not lot) and C.OBJET[id or ""] or nil
	local def = type(C.LOT) == "table" and C.LOT[id or ""] or nil
	local rid = res.rarete or (type(def) == "table" and def.rarete) or (o and o.rarete) or "COMMON"
	return { lot = lot, objet = o, rarete = rid, nom = Lots.nom(id, lot and lot.t ~= "?" and lot or nil) }
end

-- image du tas de pièces selon le montant (mêmes seuils que les cartes de Style)
function Lots.imagePieces(n)
	n = tonumber(n) or 0
	if n < 200 then return "pieces_1" elseif n < 500 then return "pieces_2" elseif n < 1500 then return "pieces_3"
	elseif n < 5000 then return "pieces_4" end
	return "pieces_5"
end

-- texte et couleur du statut d'un lot (cartes du récapitulatif)
function Lots.statut(r)
	if r.t == "pieces" then return "Added to your coins!", Color3.fromRGB(255, 200, 40) end
	if r.t == "xp" then return "Battle Pass XP!", CYAN end
	if r.t == "caisse" then return "Added to your crates!", Color3.fromRGB(110, 210, 40) end
	return "", Color3.fromRGB(176, 184, 206)
end

-- ICÔNE 2D D'UN LOT (r = { t = "pieces" | "xp" | "caisse", n, id }) dans un carré de « taille » px :
-- tas de pièces (image pieces_1..5), médaille d'XP cyan, image de la caisse gagnée (ou une caisse dessinée).
-- Renvoie { cadre, visuel, largeur } ; « visuel » est ce qui se retourne comme une pièce lancée.
function Lots.icone(parent, r, taille, z)
	z = z or parent.ZIndex
	local cadre = S.cadre(parent, { Name = "IconeLot", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1, ZIndex = z })
	local visuel
	local t = type(r) == "table" and r.t or "?"
	if t == "pieces" then
		local img = S.img(Lots.imagePieces(r.n))
		if img then
			visuel = S.image(cadre, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
				ScaleType = Enum.ScaleType.Fit, ZIndex = z })
		else
			visuel = S.icPiece(cadre, math.floor(taille * 0.7), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), ZIndex = z })
		end
	elseif t == "xp" then
		visuel = S.cadre(cadre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78),
			BackgroundColor3 = CYAN, ZIndex = z })
		S.arrondi(visuel, taille)
		S.contour(visuel, math.max(2, math.floor(taille / 26)), ENCRE, 0)
		local anneau = S.cadre(visuel, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.74, 0.74),
			BackgroundColor3 = Color3.fromRGB(150, 236, 255), BackgroundTransparency = 0.35, ZIndex = z })
		S.arrondi(anneau, taille)
		local tx = O.txt(visuel, { Size = UDim2.fromScale(1, 1), Text = "XP", TextScaled = true, TextColor3 = BLANC, ZIndex = z + 1 }, math.max(2, taille / 40))
		S.marge(tx, math.floor(taille * 0.17), math.floor(taille * 0.17), math.floor(taille * 0.17), math.floor(taille * 0.17))
	elseif t == "caisse" then
		local c = C.CAISSE[r.id or ""]
		local img = S.img("caisse_" .. tostring(r.id)) or (c and c.base and S.img("caisse_" .. c.base))
		if img then
			visuel = S.image(cadre, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
				ScaleType = Enum.ScaleType.Fit, ZIndex = z })
		else
			-- caisse dessinée : un coffre de sa couleur, un couvercle plus clair et une serrure dorée
			local coul = c and c.couleur or OR
			visuel = S.cadre(cadre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.86, 0.6),
				BackgroundColor3 = coul, ZIndex = z })
			S.arrondi(visuel, math.floor(taille * 0.08))
			S.contour(visuel, math.max(2, math.floor(taille / 30)), ENCRE, 0)
			local cv = S.cadre(visuel, { Size = UDim2.fromScale(1, 0.34), BackgroundColor3 = coul:Lerp(BLANC, 0.3), ZIndex = z })
			S.arrondi(cv, math.floor(taille * 0.08))
			S.contour(cv, math.max(2, math.floor(taille / 30)), ENCRE, 0)
			local se = S.cadre(visuel, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.16, 0.3),
				BackgroundColor3 = OR, ZIndex = z + 1 })
			S.arrondi(se, math.floor(taille * 0.03))
			S.contour(se, 2, ENCRE, 0)
		end
	else
		visuel = S.cadre(cadre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7),
			BackgroundColor3 = CARTE, ZIndex = z })
		S.arrondi(visuel, math.floor(taille * 0.12))
		O.txt(visuel, { Size = UDim2.fromScale(1, 1), Text = "?", TextSize = math.floor(taille / 3), ZIndex = z + 1 }, 2)
	end
	return { cadre = cadre, visuel = visuel, largeur = visuel.Size }
end

-- icône d'un lot qui tourne : largeur = |cos| (une pièce lancée) tant que la vitesse est grande, puis pleine
function Lots.majIcone(ic, angle, vitesse, t)
	local k = math.clamp((vitesse - 60) / 700, 0, 1)
	local f = 1 - k * (1 - math.abs(math.cos(math.rad(angle))))
	local b = ic.largeur
	ic.visuel.Size = UDim2.new(b.X.Scale * f, b.X.Offset * f, b.Y.Scale, b.Y.Offset)
	ic.cadre.Position = UDim2.new(0.5, 0, 0.5, math.sin(t * 2.2) * 6)
end

---------------------------------------------------------------------------
-- LA CAISSE EN 3D (ReplicatedStorage.LobbyCaisses.<id>) : attributs « Effets » et « Animations »
---------------------------------------------------------------------------
local Caisse = {}
O.Caisse = Caisse

function Caisse.modeleSource(c)
	local dossier = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	return c and dossier and dossier:FindFirstChild(c.base or c.id) or nil
end

local function sousNomme(d, racine, nom)
	local a = d.Parent
	while a and a ~= racine do
		if a.Name == nom then return true end
		a = a.Parent
	end
	return false
end

-- longueur d'une boîte (cf, taille) le long d'une direction
local function etendue(cf, taille, dir)
	return math.abs(cf.RightVector:Dot(dir)) * taille.X + math.abs(cf.UpVector:Dot(dir)) * taille.Y + math.abs(cf.LookVector:Dot(dir)) * taille.Z
end

-- « Serrure » / « Couvercle » (quelle que soit la casse), sinon nil
local function normaliserSuit(s)
	if type(s) ~= "string" then return nil end
	local b = string.lower(s)
	if b == "serrure" then return "Serrure" end
	if b == "couvercle" then return "Couvercle" end
	return nil
end

-- ce que suit une pièce : attribut Suit, puis la Serrure (nom ou ancêtre), puis le couvercle (nom ou ancêtre
-- Couvercle, néons posés dessus, suffixe « _C ») ; nil = le corps
local function suitDe(d, m, nom)
	local s = normaliserSuit(d:GetAttribute("Suit"))
	if s then return s end
	if nom == "Serrure" or sousNomme(d, m, "Serrure") then return "Serrure" end
	if nom == "Couvercle" or sousNomme(d, m, "Couvercle") or SUIT_COUVERCLE[nom] == true or string.sub(nom, -2) == "_C" then
		return "Couvercle"
	end
	return nil
end

local function vecJson(v)
	if type(v) == "table" and tonumber(v[1]) and tonumber(v[2]) and tonumber(v[3]) then
		return Vector3.new(tonumber(v[1]), tonumber(v[2]), tonumber(v[3]))
	end
	return nil
end

local function couleurJson(v)
	local w = vecJson(v)
	if not w then return nil end
	return Color3.fromRGB(math.clamp(w.X, 0, 255), math.clamp(w.Y, 0, 255), math.clamp(w.Z, 0, 255))
end

-- attribut JSON « Effets » : { couleur_signature, couleur_secondaire, couleur_neons_attente, eclats, lueur,
-- jaillissement, ambiance } ; tout est facultatif (sans rien : la couleur de la caisse)
function Caisse.lireEffets(src, c)
	local e = {}
	local brut = src and src:GetAttribute("Effets")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" then e = t end
	end
	local base = (c and c.couleur) or OR
	local fx = {
		v3 = next(e) ~= nil,
		signature = couleurJson(e.couleur_signature) or base,
		secondaire = couleurJson(e.couleur_secondaire) or base:Lerp(BLANC, 0.5),
		neons = couleurJson(e.couleur_neons_attente),
		eclats = {},
		lueur = type(e.lueur) == "string" and e.lueur or nil,
		jaillissement = type(e.jaillissement) == "string" and e.jaillissement or nil,
		ambiance = string.lower(type(e.ambiance) == "string" and e.ambiance or ""),
	}
	fx.neons = fx.neons or fx.signature:Lerp(BLANC, 0.25)
	if type(e.eclats) == "table" then
		for _, n in ipairs(e.eclats) do
			if type(n) == "string" then table.insert(fx.eclats, n) end
		end
	end
	-- l'ambiance est un texte libre (en français) : on y cherche des mots
	local a = fx.ambiance
	local function cherche(mots)
		for _, m in ipairs(mots) do
			if string.find(a, m, 1, true) then return true end
		end
		return false
	end
	fx.neige = cherche({ "flocon", "neige", "snow" })
	fx.paillettes = cherche({ "paillette", "scintill", "glitter" }) or not fx.v3
	fx.braises = cherche({ "braise", "ember", "étincelles de feu" })
	fx.confettis = cherche({ "confetti" })
	fx.pieces = cherche({ "pièce", "pieces", "coin" })
	fx.douilles = cherche({ "douille", "shell" })
	fx.eclairs = cherche({ "éclair", "eclair", "électri", "electri", "crépit" })
	return fx
end

-- attribut JSON « Animations » : [{ piece, pivot, axe | axe_roblox, type = "rotation" | "oscillation" | "translation",
-- angle, amplitude, duree, vitesse, moment = "attente" | "secousses" | "ouverture", va_et_vient, suit, phase,
-- deplacement [x, y, z] }] ; une même pièce peut avoir plusieurs entrées (elles se composent)
local function lireAnimations(src)
	local brut = src:GetAttribute("Animations")
	if type(brut) ~= "string" or brut == "" then return {} end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return {} end
	if t.piece ~= nil then t = { t } end
	local res = {}
	for _, a in ipairs(t) do
		local ty = type(a) == "table" and (a.type or "rotation") or nil
		if ty and type(a.piece) == "string" and TYPES_ANIM[ty] then
			local w = vecJson(a.axe or a.axe_roblox)
			table.insert(res, {
				piece = a.piece, pivot = a.pivot, type = ty,
				axe = (w and w.Magnitude > 0.001) and w.Unit or Vector3.yAxis,
				angle = tonumber(a.angle) or (ty == "rotation" and 360 or 20),
				amplitude = tonumber(a.amplitude),
				duree = tonumber(a.duree) or tonumber(a.duree_s),
				vitesse = tonumber(a.vitesse),
				moment = tostring(a.moment or "attente"),
				vaEtVient = a.va_et_vient == true,
				suit = normaliserSuit(a.suit),
				phase = tonumber(a.phase) or 0,
				deplacement = vecJson(a.deplacement) or Vector3.zero,
			})
		end
	end
	return res
end

-- nom de la pièce animée à laquelle appartient d (elle-même ou un ancêtre), ou nil
local function pieceAnimee(d, racine, noms)
	if noms[d.Name] then return d.Name end
	local a = d.Parent
	while a and a ~= racine do
		if noms[a.Name] then return a.Name end
		a = a.Parent
	end
	return nil
end

-- copie la caisse et range ses pièces : corps (fixe), couvercle (tourne), serrure (s'envole), néons (ceux de la
-- fente / de l'intérieur à part), marqueurs, pièces animées (groupées par pièce)
function Caisse.copier(src, couleurNeon)
	local m = Instance.new("Model")
	for _, ch in ipairs(src:GetChildren()) do
		local ok, copie = pcall(function() return ch:Clone() end)
		if ok and copie then copie.Parent = m end
	end
	local defs = lireAnimations(src)
	local noms, suitDef = {}, {}
	for _, a in ipairs(defs) do
		noms[a.piece] = true
		if a.suit then suitDef[a.piece] = a.suit end
	end
	local d3 = { modele = m, corps = {}, couvercle = {}, serrure = {}, neons = {}, neonsFente = {}, neonsCorps = {}, marqueurs = {}, groupes = {} }
	local partsAnim = {}
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("ProximityPrompt") or d:IsA("Sound") or d:IsA("ParticleEmitter")
			or d:IsA("JointInstance") or d:IsA("WeldConstraint") then
			-- (soudures enlevées : chaque pièce est placée à la main, le couvercle ne doit pas entraîner le corps)
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			local nom = d.Name
			if string.sub(nom, 1, 8) == "Marqueur" then
				d.Transparency = 1
				d3.marqueurs[nom] = d
			elseif d.Transparency < 0.99 then
				local e = { part = d, base = d.CFrame, transp = d.Transparency }
				local suit = suitDe(d, m, nom)
				local anim = pieceAnimee(d, m, noms)
				if anim then
					-- le champ « suit » de la déf d'animation passe avant les règles de nom
					e.suit = suitDef[anim] or suit
					partsAnim[anim] = partsAnim[anim] or {}
					table.insert(partsAnim[anim], e)
				elseif suit == "Serrure" then
					table.insert(d3.serrure, e)
				elseif suit == "Couvercle" then
					table.insert(d3.couvercle, e)
				else
					table.insert(d3.corps, e)
				end
				if string.sub(nom, 1, 5) == "Neon_" then
					d.Material = Enum.Material.Neon
					d.Color = couleurNeon or BLANC_NEON
					table.insert(d3.neons, d)
					if string.sub(nom, 1, 10) == "Neon_Fente" or string.sub(nom, 1, 14) == "Neon_Interieur" then
						table.insert(d3.neonsFente, d)
						if not d3.fentePart and string.sub(nom, 1, 10) == "Neon_Fente" then d3.fentePart = d end
					else
						table.insert(d3.neonsCorps, d)
					end
				end
			end
		end
	end
	-- pièces animées : pivot (marqueur nommé, sinon leur centre), axe et déplacement dans le repère du modèle
	local rot = src:GetPivot().Rotation
	local parPiece = {}
	for _, a in ipairs(defs) do
		local parts = partsAnim[a.piece]
		if parts and #parts > 0 then
			local somme = Vector3.zero
			for _, e in ipairs(parts) do somme += e.base.Position end
			local pivot = somme / #parts
			if type(a.pivot) == "string" then
				local mk = m:FindFirstChild(a.pivot, true)
				if mk and mk:IsA("BasePart") then
					pivot = mk.Position
				elseif mk and mk:IsA("Attachment") then
					pivot = mk.WorldPosition
				end
			end
			a.pivotMonde = pivot
			a.axeMonde = rot:VectorToWorldSpace(a.axe)
			a.depMonde = rot:VectorToWorldSpace(a.deplacement)
			local g = parPiece[a.piece]
			if not g then
				g = { parts = parts, defs = {} }
				parPiece[a.piece] = g
				table.insert(d3.groupes, g)
			end
			table.insert(g.defs, a)
			if a.moment ~= "attente" then g.mixte = true end
			-- geste bref aux secousses (rotation <= 0,3 s : loquets) : un par secousse, à partir de la 2e
			if a.moment == "secousses" and a.type == "rotation" and not a.vaEtVient and a.duree and a.duree <= 0.3 then
				d3.nbCrans = (d3.nbCrans or 0) + 1
				a.cran = d3.nbCrans
			end
		end
	end
	-- centre de la serrure (ses pièces, sinon les pièces animées qui la suivent) : son envol tourne autour
	local somme, n = Vector3.zero, 0
	for _, e in ipairs(d3.serrure) do
		somme += e.base.Position
		n += 1
	end
	if n == 0 then
		for _, g in ipairs(d3.groupes) do
			for _, e in ipairs(g.parts) do
				if e.suit == "Serrure" then
					somme += e.base.Position
					n += 1
				end
			end
		end
	end
	d3.centreSerrure = n > 0 and somme / n or nil
	return d3
end

-- repère de la caisse (centre, haut, avant, bas), charnière du couvercle (et son sens), fente, jaillissement,
-- lueur et points d'éclat (marqueurs) ; tout dans le repère de la COPIE (= celui du modèle source)
function Caisse.reperer(d3, fx)
	local mk = d3.marqueurs
	local cfB, tailleB = d3.modele:GetBoundingBox()
	local centre = mk.Marqueur_Centre and mk.Marqueur_Centre.Position or cfB.Position
	local haut = Vector3.yAxis
	if mk.Marqueur_Dessous then
		local v = centre - mk.Marqueur_Dessous.Position
		if v.Magnitude > 0.05 then haut = v.Unit end
	end
	local avant = Vector3.zAxis -- (l'avant des caisses regarde +Z dans Roblox)
	if mk.Marqueur_Avant then
		local v = mk.Marqueur_Avant.Position - centre
		v -= haut * v:Dot(haut)
		if v.Magnitude > 0.05 then avant = v.Unit end
	end
	local lateral = haut:Cross(avant)
	local hauteur = math.max(0.5, etendue(cfB, tailleB, haut))
	local profondeur = math.max(0.5, etendue(cfB, tailleB, avant))
	d3.centre, d3.haut, d3.avant, d3.lateral, d3.hauteur = centre, haut, avant, lateral, hauteur
	d3.profondeur, d3.largeur, d3.tailleB = profondeur, math.max(0.5, etendue(cfB, tailleB, lateral)), tailleB
	d3.bas = mk.Marqueur_Dessous and mk.Marqueur_Dessous.Position or (centre - haut * (hauteur / 2))
	-- charnière : Marqueur_Charniere_A -> _B (sinon le bord arrière du haut)
	local A, B = mk.Marqueur_Charniere_A, mk.Marqueur_Charniere_B
	local milieu
	if A and B and (B.Position - A.Position).Magnitude > 0.05 then
		d3.pivot, d3.axe = A.Position, (B.Position - A.Position).Unit
		milieu = (A.Position + B.Position) / 2
	else
		d3.pivot, d3.axe = centre - avant * (profondeur / 2) + haut * (hauteur * 0.25), lateral
		milieu = d3.pivot
	end
	-- sens d'ouverture : le bord avant du couvercle doit MONTER (vérifié, quel que soit le sens de l'axe)
	local cc = centre + haut * (hauteur / 2) + avant * (profondeur * 0.25)
	if #d3.couvercle > 0 then
		local s = Vector3.zero
		for _, e in ipairs(d3.couvercle) do s += e.base.Position end
		cc = s / #d3.couvercle
	end
	local essai = (CFrame.new(d3.pivot) * CFrame.fromAxisAngle(d3.axe, math.rad(25)) * CFrame.new(-d3.pivot)) * cc
	d3.signe = ((essai - cc):Dot(haut) >= 0) and 1 or -1
	-- la fente (sans Neon_Fente) : à la hauteur de la charnière, sur la face avant
	d3.fenteBase = centre + haut * (milieu - centre):Dot(haut) + avant * (profondeur / 2)
	local function point(nom)
		local p = nom and mk[nom]
		return p and p.Position or nil
	end
	d3.jaillissement = point(fx and fx.jaillissement) or point("Marqueur_Jaillissement") or (centre + haut * (hauteur * 0.25))
	d3.lueur = point(fx and fx.lueur) or point("Marqueur_Lueur")
	d3.eclats = {}
	local listes = {}
	for _, n in ipairs(fx and fx.eclats or {}) do listes[n] = true end
	local parListe = next(listes) ~= nil
	for nom, p in pairs(mk) do
		if (parListe and listes[nom]) or (not parListe and string.sub(nom, 1, 15) == "Marqueur_Eclat_") then
			table.insert(d3.eclats, { pos = p.Position, couvercle = string.sub(nom, -2) == "_C" })
		end
	end
end

-- caméra 3/4 face d'un ViewportFrame, un peu plongeante ; la caisse ~ la moitié du cadre
local function cameraCaisse(d3, vp, recul)
	local cam = Instance.new("Camera")
	cam.FieldOfView = 34
	local d = (d3.tailleB.Magnitude / 2) / math.tan(math.rad(17)) * (recul or 1.6)
	local dir = (d3.avant + d3.lateral * 0.42 + d3.haut * 0.5).Unit
	local cible = d3.centre + d3.haut * (d3.hauteur * 0.1)
	cam.CFrame = CFrame.lookAt(cible + dir * d, cible, d3.haut)
	cam.Parent = vp
	vp.CurrentCamera = cam
	return cam
end

-- la caisse copiée dans un ViewportFrame (recul = false : sans caméra) ; nil si pas de modèle
function Caisse.preparer(vp, c, fx, recul)
	local src = Caisse.modeleSource(c)
	if not src then return nil end
	local d3 = Caisse.copier(src, fx and fx.neons)
	if #d3.corps + #d3.couvercle == 0 then
		d3.modele:Destroy()
		return nil
	end
	Caisse.reperer(d3, fx)
	if recul ~= false then cameraCaisse(d3, vp, recul) end
	d3.modele.Parent = vp
	d3.vp = vp
	return d3
end

-- (v5) la caisse copiée dans le WORKSPACE (scène 3D de l'ouverture) : rien ne se touche, rien ne se vise, elle fait
-- de l'ombre ; ses pièces sont placées d'un bloc (BulkMoveTo) ; echelle (facultatif) : plus petite (une caisse
-- GAGNÉE qui flotte) ; nil si pas de modèle
function Caisse.monde(parent, c, fx, echelle)
	local src = Caisse.modeleSource(c)
	if not src then return nil end
	local reduite
	if echelle and math.abs(echelle - 1) > 0.01 and src:IsA("Model") then
		local ok, copie = pcall(function()
			local m = src:Clone()
			m:ScaleTo(m:GetScale() * echelle)
			return m
		end)
		if ok and copie then
			reduite = copie
			src = copie
		end
	end
	local d3 = Caisse.copier(src, fx and fx.neons)
	if reduite then reduite:Destroy() end
	if #d3.corps + #d3.couvercle == 0 then
		d3.modele:Destroy()
		return nil
	end
	for _, d in ipairs(d3.modele:GetDescendants()) do
		if d:IsA("BasePart") then
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = d.Transparency < 0.5 and d.Material ~= Enum.Material.Neon
		end
	end
	Caisse.reperer(d3, fx)
	d3.bulk = true
	d3.modele.Name = "CaisseOuverture"
	d3.modele.Parent = parent
	return d3
end

-- va-et-vient : angle (oscillation) ou fraction du déplacement (translation)
local function onde(a, s, duree)
	local x = 2 * math.pi * (s / math.max(duree, 0.05) + (a.phase or 0))
	if a.type == "translation" then return 0.5 * (1 - math.cos(x)) end
	return (a.amplitude or a.angle) * math.sin(x)
end

-- transformation d'une animation (repère d'origine du modèle) ; q = { tau (temps « attente »), sS (s depuis la 1re
-- secousse, ou nil), sP (s depuis l'ouverture, ou nil), instants (secousses, s depuis la 1re) } ; nil = pas encore
local function transformAnim(a, q)
	local ty, valeur = a.type, 0
	local cyclique = ty ~= "rotation" or a.vaEtVient
	if a.moment == "secousses" then
		local s = q.sS
		if not s then return nil end
		if a.cran and q.instants then
			-- geste bref (loquet qui claque) : à la 2e secousse, le suivant à la 3e...
			s -= q.instants[math.min(a.cran + 1, #q.instants)] or 0
			if s < 0 then return nil end
			valeur = a.angle * O.outBack(math.clamp(s / a.duree, 0, 1))
		elseif not cyclique then
			local k = math.clamp(s / (a.duree or 1.3), 0, 1)
			valeur = a.angle * (1 - (1 - k) ^ 2)
		else
			local amort = math.min(1, s / 0.25)
			if q.sP then amort *= math.exp(-q.sP * 4) end
			valeur = onde(a, s, a.duree or 0.5) * amort
		end
	elseif a.moment == "ouverture" then
		local s = q.sP
		if not s then return nil end
		if ty == "rotation" and not a.vaEtVient then
			valeur = a.angle * (1 - (1 - math.clamp(s / (a.duree or 0.55), 0, 1)) ^ 3)
		elseif ty == "translation" and not a.vaEtVient then
			valeur = O.outBack(math.clamp(s / (a.duree or 0.5), 0, 1))
		else
			valeur = onde(a, s, a.duree or 0.6) * math.exp(-s * 1.5)
		end
	else
		local tau = q.tau or 0
		if not cyclique then
			local v = a.vitesse or ((a.duree and a.duree > 0) and a.angle / a.duree)
				or (math.clamp(math.abs(a.angle) / 4, 15, 120) * (a.angle < 0 and -1 or 1))
			valeur = (tau * v) % 360
		else
			valeur = onde(a, tau, a.duree or 2)
		end
	end
	if ty == "translation" then
		return CFrame.new(a.depMonde * valeur)
	end
	return CFrame.new(a.pivotMonde) * CFrame.fromAxisAngle(a.axeMonde, math.rad(valeur)) * CFrame.new(-a.pivotMonde)
end

-- une pièce à sa place : tout de suite (ViewportFrame) ou en fin de pose, d'un bloc (workspace)
local function placer(d3, part, cf)
	if d3.bulk then
		local n = d3.nbBulk + 1
		d3.nbBulk = n
		d3.lotParts[n] = part
		d3.lotCfs[n] = cf
	else
		part.CFrame = cf
	end
end

-- place toutes les pièces ; q = { w (roulis, rad), saut (0..1), ang (couvercle, rad), sP, sS, tau, tauGel, instants,
-- racine (CFrame d'ensemble : du repère du modèle vers la scène) } ; garde d3.glob / d3.globC (corps / couvercle,
-- racine comprise) pour les projections et les effets
function Caisse.poser(d3, q)
	if d3.bulk then
		d3.lotParts = d3.lotParts or {}
		d3.lotCfs = d3.lotCfs or {}
		d3.nbBulk = 0
	end
	local w, saut = q.w or 0, q.saut or 0
	local glob = CFrame.new(d3.bas) * CFrame.fromAxisAngle(d3.avant, w) * CFrame.fromAxisAngle(d3.haut, w * 0.6)
		* CFrame.new(d3.haut * (saut * d3.hauteur * 0.14)) * CFrame.new(-d3.bas)
	if q.racine then glob = q.racine * glob end
	local rotC = CFrame.new(d3.pivot) * CFrame.fromAxisAngle(d3.axe, (q.ang or 0) * d3.signe) * CFrame.new(-d3.pivot)
	local globC = glob * rotC
	for _, e in ipairs(d3.corps) do placer(d3, e.part, glob * e.base) end
	for _, e in ipairs(d3.couvercle) do placer(d3, e.part, globC * e.base) end
	-- la serrure (et ce qui la suit) : avec le couvercle, puis elle s'envole au saut en tournant et s'efface
	local globS, fondu = globC, nil
	if q.sP then
		local s = math.min(q.sP, 0.7)
		local p0 = d3.centreSerrure or d3.centre
		local dep = d3.haut * (d3.hauteur * (2.6 * s - 4 * s * s)) + d3.avant * (d3.hauteur * 1.5 * s)
		local tour = CFrame.new(p0) * CFrame.fromAxisAngle(d3.lateral, s * 11) * CFrame.new(-p0)
		globS = glob * CFrame.new(dep) * tour
		fondu = math.clamp((s - 0.2) / 0.3, 0, 1)
	end
	for _, e in ipairs(d3.serrure) do
		placer(d3, e.part, globS * e.base)
		if fondu then e.part.Transparency = e.transp + (1 - e.transp) * fondu end
	end
	-- pièces animées : leurs transformations composées (repère d'origine), puis ce qu'elles suivent. Une pièce qui a
	-- aussi une entrée « secousses » / « ouverture » garde son mouvement « attente » là où il est (q.tauGel)
	local tauNormal = q.tau
	for _, g in ipairs(d3.groupes) do
		q.tau = (g.mixte and q.tauGel) or tauNormal
		local r = CFrame.identity
		for _, a in ipairs(g.defs) do
			local tr = transformAnim(a, q)
			if tr then r = r * tr end
		end
		for _, e in ipairs(g.parts) do
			local suivi = glob
			if e.suit == "Couvercle" then
				suivi = globC
			elseif e.suit == "Serrure" then
				suivi = globS
				if fondu then e.part.Transparency = e.transp + (1 - e.transp) * fondu end
			end
			placer(d3, e.part, suivi * r * e.base)
		end
	end
	q.tau = tauNormal
	d3.glob, d3.globC = glob, globC
	if d3.bulk and d3.nbBulk > 0 then
		local parts, cfs = d3.lotParts, d3.lotCfs
		for i = #parts, d3.nbBulk + 1, -1 do
			parts[i] = nil
			cfs[i] = nil
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- position à l'écran (fractions du cadre ref) d'un point 3D vu par la caméra du ViewportFrame vp ; nil si derrière
function Caisse.projeter(vp, pos, ref)
	local cam = vp and vp.CurrentCamera
	if not cam or not pos then return nil end
	local p = cam.CFrame:PointToObjectSpace(pos)
	if p.Z > -0.05 then return nil end
	local taille, rs = vp.AbsoluteSize, ref.AbsoluteSize
	if taille.X < 2 or taille.Y < 2 or rs.X < 2 or rs.Y < 2 then return nil end
	local th = math.tan(math.rad(cam.FieldOfView / 2))
	local u = 0.5 + (p.X / -p.Z) / (th * taille.X / taille.Y) / 2
	local v = 0.5 - (p.Y / -p.Z) / th / 2
	local px = vp.AbsolutePosition + Vector2.new(u * taille.X, v * taille.Y)
	local rp = ref.AbsolutePosition
	return Vector2.new((px.X - rp.X) / rs.X, (px.Y - rp.Y) / rs.Y)
end

-- les deux bouts de la fente (monde), là où elle est maintenant
function Caisse.pointsFente(d3)
	local glob = d3.glob or CFrame.identity
	local centre = d3.fentePart and d3.fentePart.Position or (glob * d3.fenteBase)
	local lat = glob:VectorToWorldSpace(d3.lateral) * (d3.largeur * 0.42)
	return centre - lat, centre + lat
end

-- couleur des néons ; quoi = "fente" (fente + intérieur), "corps" (les autres) ou nil (tous)
function Caisse.neons(d3, couleur, quoi)
	if not d3 then return end
	local liste = (quoi == "fente" and d3.neonsFente) or (quoi == "corps" and d3.neonsCorps) or d3.neons
	for _, n in ipairs(liste) do n.Color = couleur end
end

---------------------------------------------------------------------------
-- EFFETS 2D (le héros du menu des caisses) : sc = { effets = cadre, nbPart = 0, fini = false }
---------------------------------------------------------------------------
local Fx2D = {}
O.Fx2D = Fx2D

local function rond(o)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = o
	return o
end

-- o = { depart, arrivee (UDim2), couleur, taille, rond, duree, tour, fin (taille finale, x), transp, style }
function Fx2D.particule(sc, o)
	if sc.fini or sc.nbPart > 180 then return end
	sc.nbPart += 1
	local taille = o.taille or 10
	local p = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = o.depart, Size = UDim2.fromOffset(taille, taille),
		BackgroundColor3 = o.couleur or BLANC, BackgroundTransparency = o.transp or 0, Rotation = math.random(0, 89) })
	if o.rond then S.arrondi(p, taille) end
	local duree = o.duree or 0.9
	local fin = o.fin or 0.3
	S.tween(p, duree, { Position = o.arrivee, BackgroundTransparency = 1, Rotation = p.Rotation + (o.tour or 180),
		Size = UDim2.fromOffset(taille * fin, taille * fin) }, o.style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.delay(duree + 0.05, function()
		p:Destroy()
		sc.nbPart -= 1
	end)
end

-- étoile à 4 branches qui scintille au point pos (fractions de sc.effets)
function Fx2D.etoile(sc, pos, couleur, taille, duree)
	if sc.fini or sc.nbPart > 180 or not pos then return end
	sc.nbPart += 1
	taille = taille or 26
	duree = duree or 0.5
	local f = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos.X, pos.Y), Size = UDim2.fromOffset(taille, taille),
		BackgroundTransparency = 1, Rotation = math.random(0, 45), ZIndex = 6 })
	for i = 0, 1 do
		local b = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = i == 0 and UDim2.new(1, 0, 0, 4) or UDim2.new(0, 4, 1, 0), BackgroundColor3 = couleur or BLANC, ZIndex = 6 })
		local g = Instance.new("UIGradient")
		g.Rotation = i == 0 and 0 or 90
		g.Transparency = O.nsq(0, 1, 0.5, 0, 1, 1)
		g.Parent = b
	end
	rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(7, 7),
		BackgroundColor3 = BLANC, ZIndex = 7 }))
	local ech = Instance.new("UIScale")
	ech.Scale = 0.1
	ech.Parent = f
	S.tween(ech, duree * 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	S.tween(f, duree, { Rotation = f.Rotation + 90 })
	task.delay(duree * 0.35, function()
		if f.Parent then S.tween(ech, duree * 0.65, { Scale = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In) end
	end)
	task.delay(duree + 0.05, function()
		f:Destroy()
		sc.nbPart -= 1
	end)
end

-- une particule d'ambiance autour du point pos, selon l'attribut Effets (paillettes, braises, éclairs, flocons)
function Fx2D.ambiance(sc, pos, fx)
	if not pos or not fx then return end
	local choix = {}
	if fx.paillettes then table.insert(choix, "p") end
	if fx.braises then table.insert(choix, "b") end
	if fx.eclairs then table.insert(choix, "e") end
	if fx.neige then table.insert(choix, "n") end
	if #choix == 0 then return end
	local k = choix[math.random(1, #choix)]
	local dx = (math.random() - 0.5) * 220
	if k == "n" then
		local x = math.random()
		Fx2D.particule(sc, { depart = UDim2.new(x, 0, 0, -12), arrivee = UDim2.new(x, math.random(-70, 70), 1, 12), couleur = BLANC,
			transp = 0.1, taille = math.random(4, 10), rond = true, duree = 2.4 + math.random() * 1.8, tour = 0, fin = 0.9,
			style = Enum.EasingStyle.Linear })
	elseif k == "p" then
		Fx2D.particule(sc, { depart = UDim2.new(pos.X, dx, pos.Y, math.random(-20, 30)), arrivee = UDim2.new(pos.X, dx * 1.15, pos.Y, -120 - math.random() * 140),
			couleur = (math.random() < 0.4) and BLANC or fx.secondaire, taille = math.random(5, 10), duree = 1.1 + math.random() * 0.6, tour = 180, fin = 0.2 })
	elseif k == "b" then
		Fx2D.particule(sc, { depart = UDim2.new(pos.X, dx, pos.Y, math.random(-10, 30)), arrivee = UDim2.new(pos.X, dx + math.random(-60, 60), pos.Y, -100 - math.random() * 120),
			couleur = (math.random() < 0.5) and Color3.fromRGB(255, 150, 40) or Color3.fromRGB(255, 96, 36), taille = math.random(4, 8), rond = true,
			duree = 1.0 + math.random() * 0.7, tour = 0, fin = 0.1 })
	else
		Fx2D.particule(sc, { depart = UDim2.new(pos.X, dx, pos.Y, math.random(-60, 20)), arrivee = UDim2.new(pos.X, dx + math.random(-30, 30), pos.Y, math.random(-90, -30)),
			couleur = fx.secondaire, taille = math.random(10, 16), duree = 0.22, tour = 90, fin = 0.1 })
	end
end

---------------------------------------------------------------------------
-- LA TABLE PUBLIQUE D'AVANT (M.outils d'Ouverture : le menu des caisses s'en sert, rien ne change pour lui)
---------------------------------------------------------------------------
O.outils = {
	-- fx = lireEffets(c) : { v3, signature, secondaire, neons, eclats, lueur, jaillissement, ambiance, neige, ... }
	lireEffets = function(c) return Caisse.lireEffets(Caisse.modeleSource(c), c) end,
	-- d3 = preparer(vp, c, fx) : la caisse copiée dans le ViewportFrame (sans caméra), repérée ; nil si pas de modèle
	preparer = function(vp, c, fx) return Caisse.preparer(vp, c, fx, false) end,
	poser = Caisse.poser,         -- poser(d3, { tau, w, saut, ang, sP, sS, racine })
	projeter = Caisse.projeter,   -- projeter(vp, pos, ref) -> Vector2 (fractions de ref) ou nil
	neons = Caisse.neons,         -- neons(d3, couleur, "fente" | "corps" | nil)
	etoile = Fx2D.etoile,         -- etoile(sc, pos, couleur, taille, duree) ; sc = { effets, nbPart, fini }
	ambiance = Fx2D.ambiance,     -- ambiance(sc, pos, fx)
	iconeLot = function(parent, r, taille, z) return Lots.icone(parent, r, taille, z) end, -- -> { cadre, visuel }
	decrire = Lots.decrire,       -- decrire(res ou { id }) -> { lot, objet, rarete, nom }
	estLot = Lots.estId,          -- estLot(id)
	nom = Lots.nom,               -- nom(id) : nom affiché en MAJUSCULES (skin ou lot)
	-- (v5) la luck : luck(Et) -> { m, perm, reste } ou nil ; bandeauLuck(parent, props, hauteur) -> { cadre, maj(Et) }
	luck = O.luck,
	bandeauLuck = O.bandeauLuck,
}

return O
