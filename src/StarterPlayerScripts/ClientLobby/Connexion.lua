--[[
	SIX SHOTS — LOBBY : RÉCOMPENSES DE CONNEXION (ModuleScript, enfant du LocalScript ClientLobby)
	v2 du 2026-12-12 (mission LOBBY v2, lot UI-B) : DA d'Arène, « juste milieu ». Contrats : docs/lobby/CONTRAT_UI.md,
	docs/lobby_v2/CONTRAT_UI_V2.md. Compte rendu : docs/lobby_v2/UI_B.md.
	Panneau « connexion » (DAILY REWARDS) :
	  - à gauche, les 10 jours en 2 rangées de 5 : jours passés cochés (assombris), jour actuel mis en avant (TODAY,
	    contour doré, un peu plus gros), le suivant marqué NEXT, le 10e doré ;
	  - à droite, le JOUR 10 EN GRAND (le but, comme l'objectif du passe) : pendant Noël et tant qu'il reste des
	    HOLLYQUILL, la CHRISTMAS CRATE X2 (id « NoelX2 » : image de la caisse de Noël + badge X2, « 2X HOLLYQUILL
	    CHANCE », ODDS -> ses chances) ; sinon la BOUNTY CRATE. Ce qu'il donne vient de C.CONNEXION[10] (.noel) ;
	  - en bas : « NEXT GIFT IN » + compte à rebours (S.compteARebours, vers cx.prochain, heure du serveur), une petite
	    ligne qui rassure, OPEN CRATE (si une caisse vient d'être reçue) et COLLECT! / OK.
	S'ouvre TOUT SEUL à l'arrivée si cx.vu == false (son « Jour », « Jour10 » le 10e jour) : action Jour, la case du jour
	saute, puis VuJour à la fermeture.
	v3 (2026-12-12, LOBBY v3, agent OUVERTURE) : le 10e jour de Noël donne 5 CHRISTMAS CRATE X2 et plus de pièces
	({ t = "caisse", id = "NoelX2", n = 5 }) : un tas de caisses + un gros « x5 » + badge X2 LUCK (case 10 et grande
	carte), pas de pastille de pièces à 0 ; à la réception, les caisses tombent une à une et le « x5 » claque ; le bouton
	du bas devient OPEN ALL (5) (menu des caisses puis Caisses.ouvrirTout : les 5 d'un coup).
	(2026-12-23, demande du user : « plus alléchant, pour que les joueurs se disent : ohhh il faut que je revienne demain » ; jour 10
	inchangé) en bas, LE CADEAU DE DEMAIN en grand (image, nom, ce qu'il peut donner, compte à rebours) : il saute aux yeux juste après
	celui du jour ; chaque case prend la couleur de son cadeau ; le jour 7 (vedette) est mis en avant. Minuit passé pendant qu'on
	joue : le cadeau arrive tout seul (Economie.surveillerJour) et le menu se rouvre.
	(2026-12-28) UN NOUVEAU ne le voit plus en arrivant : ce menu passait entre lui et son premier match, et « STARTER CRATE demain » ne lui
	disait rien. Il s'ouvre juste après sa toute première caisse (PremiereCaisse), avec un bouton COLLECT & PLAY! qui le renvoie jouer.
]]

local M = {}

local C, S, Et, P, ctx
local U = {}
local cases = {}          -- [1..10]
local construit = false
local aVoir = false       -- le cadeau du jour n'a pas encore été vu (cx.vu == false à l'ouverture)
local autoPour = false    -- jour (cx.prochain) pour lequel le menu s'est déjà ouvert, tout seul ou à la main
local attenteAuto = false
local nouveau = false     -- (2026-12-28) 1er jour et aucun match fini : le menu attend la fin de son premier match (tropTot)
local jeton = 0           -- change à chaque ouverture / fermeture (arrête le compte à rebours)
local recu = nil          -- lignes reçues aujourd'hui (action Jour)
local NB_JOURS = 10
local L_DIX = 280         -- largeur de la grande carte du jour 10
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local BLEU = Color3.fromRGB(60, 140, 255)
local VERT = Color3.fromRGB(110, 215, 45)
local GRIS = Color3.fromRGB(170, 180, 204)
local VIOLET = Color3.fromRGB(165, 90, 245)
local CYAN = Color3.fromRGB(56, 204, 255)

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
	-- texte qui rétrécit s'il est trop long (traductions), jamais plus grand que « taille »
	b.TextScaled = true
	tailleMax(b, taille or 20, 9)
	S.marge(b, 0, 8, 0, 8)
	-- (LOBBY v4) et reste sur UNE ligne (« RÉCUPÉRER ! », « OUVRIR TOUT (5) » ne passent jamais à la ligne)
	if S.uneLigne then S.uneLigne(b, taille or 20, 9) end
	return b, sup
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
	local f = S.cadre(parent, { Size = UDim2.fromOffset(30, 30), BackgroundColor3 = couleur or Color3.fromRGB(255, 70, 80), ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 2, encre(), 0)
	texte(f, { Size = UDim2.fromScale(1, 1), Text = txt, TextSize = 14, ZIndex = f.ZIndex + 1 }, 1.2)
	return f
end

local function etiquette(parent, txt, couleur, props)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = couleur, ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 1.5, encre(), 0)
	S.marge(f, 0, 9, 0, 9)
	local t = texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = txt, TextSize = 13, ZIndex = f.ZIndex + 1 }, 1.2)
	return f, t
end

-- « 9D 14H », « 13H 05M », « 04:59 » (S.compteARebours de Style ; secours identique)
local function compte(s)
	if S.compteARebours then return S.compteARebours(s) end
	s = math.max(0, math.floor(s))
	local j = math.floor(s / 86400)
	local h = math.floor((s % 86400) / 3600)
	local m = math.floor((s % 3600) / 60)
	if j >= 1 then return string.format("%dD %02dH", j, h) end
	if h >= 1 then return string.format("%dH %02dM", h, m) end
	return string.format("%02d:%02d", m, s % 60)
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- reste-t-il des HOLLYQUILL ? (restants inconnu : on suppose que oui, le serveur décide)
local function noelDispo()
	if not Et.noelActif() then return false end
	local g = type(Et.global.noel) == "table" and Et.global.noel or {}
	local r = tonumber(g.restants)
	return r == nil or r > 0
end

-- récompense du jour d ; le 10e jour pendant Noël (s'il reste des HOLLYQUILL) = la version de Noël
local function recompenseJour(d)
	local r = C.CONNEXION[d]
	if type(r) == "table" and r.noel and noelDispo() then return r.noel end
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

local function piecesDe(r)
	if type(r) ~= "table" then return 0 end
	if r.t == "pieces" then return tonumber(r.n) or 0 end
	local n = 0
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if x.t == "pieces" then n += tonumber(x.n) or 0 end
		end
	end
	return n
end

-- nombre de caisses d'une récompense (le 10e jour de Noël : 5 CHRISTMAS CRATE X2 ; n absent = 1)
local function nbCaisses(r)
	if type(r) ~= "table" then return 0 end
	if r.t == "caisse" then return math.max(1, math.floor(tonumber(r.n) or 1)) end
	local n = 0
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if type(x) == "table" and x.t == "caisse" then n += math.max(1, math.floor(tonumber(x.n) or 1)) end
		end
	end
	return n
end

-- texte court d'une case (un lot : juste le nom de sa caisse, les pièces sont en pastille)
local function texteCase(r)
	if type(r) == "table" and r.t == "lot" then
		local id = caisseDe(r)
		local cai = id and C.CAISSE[id]
		if cai then return cai.nom end
		return C.texteRecompense({ t = "pieces", n = piecesDe(r) }) -- (l'XP du lot est en pastille sur l'image)
	end
	if type(r) == "table" and r.t == "caisse" and C.CAISSE[r.id] then return C.CAISSE[r.id].nom end -- (le nombre est sur l'image)
	return C.texteRecompense(r)
end

-- couleur d'un cadeau : celle de sa caisse, or pour les pièces, cyan pour l'XP
local function couleurDe(r)
	local cai = C.CAISSE[caisseDe(r) or ""]
	if cai then return cai.couleur or OR end
	return piecesDe(r) > 0 and OR or CYAN
end
local function xpDe(r)
	local n = 0
	for _, x in ipairs(type(r) == "table" and r.t == "lot" and r.liste or {}) do
		if x.t == "xp" then n += tonumber(x.n) or 0 end
	end
	return n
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
		o = rond(S.cadre(parent, { BackgroundColor3 = Color3.fromRGB(255, 200, 40) }))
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
local function tasPieces(parent, n)
	local niveau = n < 100 and 1 or (n < 200 and 2 or (n < 500 and 3 or (n < 2000 and 4 or 5)))
	local img = S.img("pieces_" .. niveau)
	if img then return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) end
	local c = carre(parent, 1)
	for _, p in ipairs(TAS[niveau]) do piece(c, p[1], p[2], p[3]) end
	return c
end

-- une caisse : son image (celle de sa caisse « base » pour la X2) ou une caisse dessinée, dans parent
local function uneCaisse(parent, id)
	local cai = C.CAISSE[id]
	local base = (cai and cai.base) or id
	local img = S.img("caisse_" .. tostring(base))
	if img then
		return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) })
	end
	local caiB = C.CAISSE[base] or cai
	local coul = caiB and caiB.couleur or GRIS
	local o = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.86, 0.66), BackgroundColor3 = coul:Lerp(NOIR, 0.4) })
	S.arrondi(o, 8)
	S.contour(o, 2, encre(), 0)
	local couv = S.cadre(o, { Size = UDim2.fromScale(1, 0.36), BackgroundColor3 = coul })
	S.arrondi(couv, 8)
	local sangle = (base == "Noel") and Color3.fromRGB(46, 214, 120) or coul:Lerp(NOIR, 0.62)
	for _, x in ipairs({ 0.22, 0.78 }) do
		S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(0.1, 1), BackgroundColor3 = sangle, ZIndex = 2 })
	end
	return o
end

-- caisse(s) d'une récompense : une seule, ou n >= 2 = un petit tas de 3 + un gros « x5 » ; la X2 : badge X2 LUCK.
-- -> l'objet, { echelles = UIScale des caisses du tas, compte = UIScale du « x5 » } (la petite fête du 10e jour)
local PILE = { { 0.31, 0.36, 0.56 }, { 0.69, 0.36, 0.56 }, { 0.5, 0.6, 0.7 } }
local function dessinCaisse(parent, id, gros, n)
	local cai = C.CAISSE[id]
	local anim = { echelles = {} }
	local o
	if (n or 1) >= 2 then
		o = S.cadre(parent, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
		for i, p in ipairs(PILE) do
			local f = S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(p[1], p[2]), Size = UDim2.fromScale(p[3], p[3]),
				BackgroundTransparency = 1, ZIndex = i })
			local e = Instance.new("UIScale")
			e.Parent = f
			table.insert(anim.echelles, e)
			uneCaisse(f, id)
		end
		local cadreX = S.cadre(parent, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1.02, 1.02), Size = UDim2.fromScale(0.5, 0.36),
			BackgroundTransparency = 1, Rotation = -8, ZIndex = 9 })
		anim.compte = Instance.new("UIScale")
		anim.compte.Parent = cadreX
		local t = titre(cadreX, "x" .. n, { Size = UDim2.fromScale(1, 1), TextScaled = true, TextColor3 = OR, ZIndex = 9 })
		tailleMax(t, gros and 64 or 34, 12)
	else
		o = uneCaisse(parent, id)
	end
	if cai and cai.x2 then
		local et, etT = etiquette(parent, "X2 LUCK", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), ZIndex = 10,
			Size = UDim2.fromOffset(0, gros and 30 or 22) })
		etT.TextSize = gros and 18 or 13
		etT.ZIndex = 11
		et.Rotation = 6
	end
	return o, anim
end

-- icône d'une récompense dans parent (qui a déjà sa taille) ; -> anim de dessinCaisse (ou nil)
local function iconeRecompense(parent, r, gros)
	if type(r) ~= "table" then return end
	if r.t == "caisse" then
		local _, anim = dessinCaisse(parent, r.id, gros, nbCaisses(r))
		return anim
	elseif r.t == "pieces" then
		tasPieces(parent, tonumber(r.n) or 0)
	elseif r.t == "xp" then
		local c = carre(parent, 0.8)
		c.BackgroundTransparency = 0
		c.BackgroundColor3 = Color3.fromRGB(56, 204, 255)
		rond(c)
		S.contour(c, 2.5, encre(), 0)
		local t = titre(c, "XP", { Position = UDim2.fromScale(0.15, 0.2), Size = UDim2.fromScale(0.7, 0.6), TextScaled = true })
		tailleMax(t, 60, 10)
	elseif r.t == "lot" then
		local id = caisseDe(r)
		local anim
		if id then
			_, anim = dessinCaisse(parent, id, gros, nbCaisses(r))
		else
			tasPieces(parent, piecesDe(r))
			if xpDe(r) > 0 then
				local et, etT = etiquette(parent, "+" .. C.formater(xpDe(r)) .. " XP", CYAN, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 4, 0, 0), ZIndex = 10,
					Size = UDim2.fromOffset(0, gros and 28 or 23) })
				etT.TextSize = gros and 17 or 14
				etT.ZIndex = 11
				et.Rotation = 6
			end
		end
		-- les pièces du lot (aucune pastille quand il n'y en a pas : le 10e jour de Noël)
		local n = piecesDe(r)
		if id and n > 0 then
			local p = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, 0), Size = UDim2.fromOffset(0, gros and 28 or 22),
				AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = Color3.fromRGB(26, 30, 44), ZIndex = 8 })
			rond(p)
			S.contour(p, 1.5, OR, 0)
			S.marge(p, 0, 8, 0, 4)
			local l = S.liste(p, 4, true)
			l.VerticalAlignment = Enum.VerticalAlignment.Center
			S.icPiece(p, gros and 20 or 16, { LayoutOrder = 1, ZIndex = 9 })
			texte(p, { LayoutOrder = 2, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "+" .. C.formater(n), TextSize = gros and 17 or 13,
				TextColor3 = Color3.fromRGB(255, 214, 80), ZIndex = 9 }, 1.2)
		end
		return anim
	end
end

-- coche blanche dans un rond vert (taille en pixels)
local function trait(parent, x1, y1, x2, y2, ep, couleur)
	local dx, dy = x2 - x1, y2 - y1
	local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset((x1 + x2) / 2, (y1 + y2) / 2),
		Size = UDim2.fromOffset(math.sqrt(dx * dx + dy * dy) + ep * 0.6, ep), Rotation = math.deg(math.atan(dy / math.max(dx, 0.001))), BackgroundColor3 = couleur })
	S.arrondi(f, math.floor(ep / 2))
	return f
end

local function coche(parent, taille, props)
	local f = rond(S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundColor3 = VERT }))
	S.contour(f, 2.5, encre(), 0)
	local ep = math.max(3, math.floor(taille * 0.14))
	trait(f, taille * 0.26, taille * 0.52, taille * 0.43, taille * 0.69, ep, BLANC)
	trait(f, taille * 0.43, taille * 0.69, taille * 0.75, taille * 0.33, ep, BLANC)
	for k, v in pairs(props or {}) do f[k] = v end
	return f
end

-- petites étincelles qui partent du centre d'une case
local function eclat(parent, couleur)
	for i = 1, 12 do
		local a = (i / 12) * math.pi * 2
		local p = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromOffset(11, 11), Rotation = 45,
			BackgroundColor3 = couleur, ZIndex = 30 })
		local dist = 70 + (i % 3) * 22
		S.tween(p, 0.75, { Position = UDim2.new(0.5, math.cos(a) * dist, 0.45, math.sin(a) * dist), BackgroundTransparency = 1, Size = UDim2.fromOffset(4, 4) })
		task.delay(0.8, function() p:Destroy() end)
	end
end

---------------------------------------------------------------------------
-- (2026-12-28) COLLECT & PLAY! : un nouveau qui vient d'ouvrir sa première caisse repart jouer d'un seul appui
---------------------------------------------------------------------------
local function apresPremierMatch() return aVoir and nouveau and Et.etat.pc ~= true end

local function rejouer()
	local hud = ctx.modules.Hud
	if not (hud and hud.jouer) then return end
	local rs = game:GetService("ReplicatedStorage")
	local t0 = os.clock()
	-- (entre deux matchs, le vote peut mettre quelques secondes à commencer)
	while ctx.dansLobby() and os.clock() - t0 < 20 do
		local etat = rs:GetAttribute("Etat")
		if etat == "Vote" or etat == "Match" then
			hud.jouer(true) -- comme PLAY NOW / JOIN MATCH
			return
		end
		task.wait(0.25)
	end
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
-- une case de la grille (jours 1 à 10)
local function construireCase(parent, d)
	local c = { d = d, cle = nil }
	local f = panneau(parent, { LayoutOrder = d })
	c.cadre = f
	c.ech = f:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	c.ech.Parent = f
	-- le jour 10 : fond doré (le but)
	if d == NB_JOURS then
		local g = S.cadre(f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = OR, BackgroundTransparency = 0.72 })
		S.arrondi(g, 16)
	else
		-- les autres : une lueur de la couleur du cadeau, qui monte du bas (plus forte pour le jour vedette)
		c.vedette = C.CONNEXION[d].vedette == true
		c.lueur = S.cadre(f, { Name = "Lueur", Size = UDim2.fromScale(1, 1), BackgroundColor3 = OR })
		S.arrondi(c.lueur, 16)
		local gr = Instance.new("UIGradient")
		gr.Rotation = 90
		gr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, c.vedette and 0.8 or 1), NumberSequenceKeypoint.new(1, c.vedette and 0.35 or 0.62) })
		gr.Parent = c.lueur
	end
	c.jour = texte(f, { Position = UDim2.fromOffset(0, 10), Size = UDim2.new(1, 0, 0, 22), Text = "DAY " .. d, TextSize = 17,
		TextColor3 = d == NB_JOURS and OR or BLANC }, 1.5)
	c.zone = S.cadre(f, { Position = UDim2.fromOffset(10, 30), Size = UDim2.new(1, -20, 1, -(30 + 32)), BackgroundTransparency = 1 })
	c.texte = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -6), Size = UDim2.new(1, -12, 0, 24), Text = "", TextScaled = true, TextWrapped = true })
	tailleMax(c.texte, 15, 7)
	-- états : voile + coche (passé), anneau (aujourd'hui / prochain), étiquette TODAY / NEXT à cheval sur le haut
	c.voile = S.cadre(f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 0.45, Visible = false, ZIndex = 10 })
	S.arrondi(c.voile, 16)
	c.coche = coche(f, 40, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Visible = false, ZIndex = 11 })
	c.anneau = S.cadre(f, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 12 })
	S.arrondi(c.anneau, 16)
	c.trait = S.contour(c.anneau, 3, OR, 0)
	local etiq, etiqTxt = etiquette(f, "TODAY", OR, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0), Visible = false, ZIndex = 14 })
	c.etiquette, c.etiquetteTxt = etiq, etiqTxt
	return c
end

-- (re)dessine l'icône et le texte d'une case (seulement si sa récompense change : le jour 10 pendant / après Noël)
local function majContenu(c)
	local r = recompenseJour(c.d)
	local cle = tostring(caisseDe(r)) .. ":" .. tostring(piecesDe(r)) .. ":" .. tostring(type(r) == "table" and r.t) .. ":" .. nbCaisses(r)
	if c.cle == cle then return end
	c.cle = cle
	for _, ch in ipairs(c.zone:GetChildren()) do ch:Destroy() end
	iconeRecompense(c.zone, r, false)
	if c.lueur then c.lueur.BackgroundColor3 = couleurDe(r) end
	c.texte.Text = texteCase(r)
end

-- le jour 10 en grand (à droite) : cadre doré + panneau sombre dedans
local function construireDix(zone)
	local hB = hBouton()
	local bord = S.cadre(zone, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, L_DIX, 1, 0), BackgroundColor3 = BLANC })
	S.arrondi(bord, 18)
	U.dixDegrade = Instance.new("UIGradient")
	U.dixDegrade.Rotation = 90
	U.dixDegrade.Parent = bord
	local c = panneau(bord, { Position = UDim2.fromOffset(3, 3), Size = UDim2.new(1, -6, 1, -6) })
	c.BackgroundTransparency = 0
	U.dix = c
	-- haut : DAY 10 + BIG GIFT! / CHRISTMAS GIFT!
	local t = titre(c, "DAY " .. NB_JOURS, { Position = UDim2.fromOffset(14, 10), Size = UDim2.new(1, -28, 0, 34), TextScaled = true, TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(t, 32, 12)
	U.dixAuj = etiquette(c, "TODAY", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 16), Visible = false, ZIndex = 5 })
	U.dixSous = texte(c, { Position = UDim2.fromOffset(14, 44), Size = UDim2.new(1, -28, 0, 20), Text = "", TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = GRIS }, 1.2)
	tailleMax(U.dixSous, 17, 8)
	-- bas (du bas vers le haut) : ODDS, accroche, nom de la caisse ; l'image prend le reste
	local y = 12
	U.dixOdds, U.sDixOdds = boutonDans("Bleu", c, "ODDS", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -28, 0, hB) }, 18)
	U.dixOdds.Activated:Connect(function()
		local id = caisseDe(recompenseJour(NB_JOURS))
		if id then ctx.ouvrir("caisses", { caisse = id, cotes = true }) end
	end)
	y += hB + 8
	U.dixAcc = texte(c, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -24, 0, 22), Text = "", TextScaled = true,
		TextColor3 = Color3.fromRGB(255, 226, 120) }, 1.5)
	tailleMax(U.dixAcc, 18, 8)
	y += 22 + 2
	U.dixNom = titre(c, "", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -24, 0, 34), TextScaled = true })
	tailleMax(U.dixNom, 30, 10)
	y += 34 + 4
	U.dixImg = S.cadre(c, { Position = UDim2.fromOffset(16, 70), Size = UDim2.new(1, -32, 1, -(70 + y)), BackgroundTransparency = 1 })
	U.dixCle = nil
end

local function majDix()
	local r = recompenseJour(NB_JOURS)
	local id = caisseDe(r)
	local cle = tostring(id) .. ":" .. tostring(piecesDe(r)) .. ":" .. nbCaisses(r)
	if U.dixCle ~= cle then
		U.dixCle = cle
		for _, ch in ipairs(U.dixImg:GetChildren()) do ch:Destroy() end
		local z = carre(U.dixImg, 1)
		U.dixAnim = iconeRecompense(z, r, true)
		local cai = id and C.CAISSE[id]
		U.dixNom.Text = cai and cai.nom or C.texteRecompense(r)
		U.dixAcc.Text = cai and (cai.accroche or "") or ""
		U.sDixOdds.Visible = id ~= nil
		local noel = cai ~= nil and cai.evenement == "noel"
		U.dixSous.Text = noel and "CHRISTMAS GIFT!" or "BIG GIFT!"
		if noel then
			U.dixDegrade.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 70, 100)), ColorSequenceKeypoint.new(0.5, OR),
				ColorSequenceKeypoint.new(1, Color3.fromRGB(46, 214, 120)) })
		else
			U.dixDegrade.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 226, 110)), ColorSequenceKeypoint.new(0.5, OR),
				ColorSequenceKeypoint.new(1, Color3.fromRGB(230, 120, 30)) })
		end
	end
end

local function construireBas(contenu, hBas, hB)
	local bas = S.cadre(contenu, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, hBas), BackgroundTransparency = 1 })
	-- droite, l'un sous l'autre : OPEN CRATE puis COLLECT! / OK (seul : au milieu)
	local lB = L_DIX
	U.ok, U.sOk = boutonDans("Vert", bas, "COLLECT!", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1), Size = UDim2.new(0, lB, 0.5, -4) }, 22)
	U.ouvrirCaisse, U.sOuvrirCaisse = boutonDans("Bleu", bas, "OPEN CRATE", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0),
		Size = UDim2.new(0, lB, 0.5, -4), Visible = false }, 20)
	U.ok.Activated:Connect(function()
		local encore = apresPremierMatch()
		P.fermer()
		if encore then
			nouveau = false
			task.spawn(rejouer)
		end
	end)
	-- OPEN CRATE : le menu des caisses sur la caisse reçue ; OPEN ALL (5) : le menu, puis les 5 s'ouvrent d'un coup
	U.ouvrirCaisse.Activated:Connect(function()
		local id = U.caisseRecue
		if not id then return end
		local tout = Et.caisses(id) >= 2
		ctx.ouvrir("caisses", { caisse = id })
		if tout then
			task.spawn(function()
				local Ca = ctx.modules.Caisses
				if Ca and Ca.ouvrirTout then Ca.ouvrirTout(id) end
			end)
		end
	end)
	-- gauche : LE CADEAU DE DEMAIN (majDemain) : bord et lueur de sa couleur, image qui flotte, nom, ce qu'il promet, compte à rebours
	local place = S.cadre(bas, { Name = "PlaceDemain", Size = UDim2.new(1, -(lB + 16), 1, 0), BackgroundTransparency = 1 })
	local bord = S.cadre(place, { Name = "Demain", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLEU })
	S.arrondi(bord, 18)
	U.demainEch = Instance.new("UIScale")
	U.demainEch.Parent = bord
	U.demainBord = bord
	local f = panneau(bord, { Position = UDim2.fromOffset(3, 3), Size = UDim2.new(1, -6, 1, -6) })
	f.BackgroundTransparency = 0
	U.demainLueur = S.cadre(f, { Name = "Lueur", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLEU })
	S.arrondi(U.demainLueur, 15)
	local gr = Instance.new("UIGradient")
	gr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.55, 0.85), NumberSequenceKeypoint.new(1, 1) })
	gr.Parent = U.demainLueur
	local cote = hBas - 14
	U.demainImg = S.cadre(f, { Name = "Image", Position = UDim2.fromOffset(14, 4), Size = UDim2.fromOffset(cote, cote), BackgroundTransparency = 1, ZIndex = 3 })
	local xT, lC = cote + 30, 176
	local haut = S.cadre(f, { Position = UDim2.new(0, xT, 0.08, 0), Size = UDim2.new(1, -(xT + lC), 0, 24), BackgroundTransparency = 1, ZIndex = 3 })
	local l = S.liste(haut, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local _, tDemain = etiquette(haut, "TOMORROW", BLEU, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 24), ZIndex = 4 })
	tDemain.TextSize = 15
	U.demainJour = texte(haut, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 17, TextColor3 = GRIS, ZIndex = 4 })
	U.demainNom = titre(f, "", { Position = UDim2.new(0, xT, 0.33, 0), Size = UDim2.new(1, -(xT + lC), 0.36, 0), TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
	tailleMax(U.demainNom, 32, 12)
	U.demainAcc = texte(f, { Position = UDim2.new(0, xT, 0.69, 0), Size = UDim2.new(1, -(xT + lC), 0.23, 0), Text = "", TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = Color3.fromRGB(255, 226, 120), ZIndex = 3 })
	tailleMax(U.demainAcc, 18, 8)
	U.prochain = S.cadre(f, { Name = "Compte", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(lC - 24, 66), BackgroundTransparency = 1, ZIndex = 3 })
	local tp = texte(U.prochain, { Size = UDim2.new(1, 0, 0, 22), Text = "NEXT GIFT IN", TextScaled = true, TextColor3 = GRIS, ZIndex = 3 })
	tailleMax(tp, 16, 8)
	local pil = S.cadre(U.prochain, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, 38), BackgroundColor3 = Color3.fromRGB(26, 30, 44), ZIndex = 3 })
	rond(pil)
	S.contour(pil, 2, OR, 0)
	U.compte = titre(pil, "--", { Size = UDim2.fromScale(1, 1), TextColor3 = OR, ZIndex = 4 })
	U.compte.TextScaled = false
	U.compte.TextSize = 23
end

-- (2026-12-23) le cadeau de demain : redessiné seulement quand il change
local function majDemain(jour)
	local r = recompenseJour(jour)
	local cle = jour .. ":" .. tostring(caisseDe(r)) .. ":" .. piecesDe(r) .. ":" .. nbCaisses(r)
	if U.demainCle == cle then return end
	U.demainCle = cle
	for _, ch in ipairs(U.demainImg:GetChildren()) do ch:Destroy() end
	local z = carre(U.demainImg, 1)
	iconeRecompense(z, r, false)
	-- elle flotte doucement
	z.Position = UDim2.new(0.5, 0, 0.5, 3)
	game:GetService("TweenService"):Create(z, TweenInfo.new(1.1, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Position = UDim2.new(0.5, 0, 0.5, -4) }):Play()
	local coul = couleurDe(r)
	U.demainBord.BackgroundColor3, U.demainLueur.BackgroundColor3 = coul, coul
	U.demainJour.Text = "DAY " .. jour
	U.demainNom.Text = texteCase(r)
	local cai = C.CAISSE[caisseDe(r) or ""]
	if cai then
		U.demainAcc.Text = cai.accroche or ""
	else
		-- un jour simple : ce qui vient juste après (toujours une caisse)
		local suite = (jour % NB_JOURS) + 1
		local caiS = C.CAISSE[caisseDe(recompenseJour(suite)) or ""]
		U.demainAcc.Text = caiS and ("Then on day " .. suite .. ": " .. caiS.nom) or ""
	end
end

local function construire(contenu)
	local hB = hBouton()
	local hBas = S.Ecran.telephone() and 88 or 108
	-- haut : phrase + petite ligne qui rassure + série
	local phrase = texte(contenu, { Position = UDim2.fromOffset(2, 0), Size = UDim2.new(0.46, 0, 0, 28), Text = "A free gift every day you play! Collect all 10.",
		TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left }, 1.5)
	tailleMax(phrase, 20, 9)
	local note = texte(contenu, { Position = UDim2.new(0.46, 14, 0, 2), Size = UDim2.new(0.54, -170, 0, 26), Text = "Miss a day? No problem, your streak keeps going.",
		TextScaled = true, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
	tailleMax(note, 15, 7)
	local serie, serieTxt = etiquette(contenu, "", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), Size = UDim2.fromOffset(0, 28), ZIndex = 5 })
	U.serie = serieTxt
	U.serie.TextSize = 16
	serie.Name = "Serie"
	-- milieu : les 10 jours (2 rangées de 5) et le jour 10 en grand à droite
	local y = 40
	local zone = S.cadre(contenu, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -(y + hBas + 10)), BackgroundTransparency = 1 })
	local gauche = S.cadre(zone, { Size = UDim2.new(1, -(L_DIX + 16), 1, 0), BackgroundTransparency = 1 })
	S.marge(gauche, 12, 4, 4, 4)
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.new(0.2, -10, 0.5, -10)
	g.CellPadding = UDim2.fromOffset(12, 14)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.HorizontalAlignment = Enum.HorizontalAlignment.Center
	g.Parent = gauche
	for d = 1, NB_JOURS do
		cases[d] = construireCase(gauche, d)
	end
	construireDix(zone)
	construireBas(contenu, hBas, hB)
	construit = true
end

---------------------------------------------------------------------------
-- MISE À JOUR
---------------------------------------------------------------------------
local function appliquer(c, etat)
	c.etat = etat
	c.voile.Visible = etat == "fait"
	c.coche.Visible = etat == "fait"
	local vedette = c.vedette and etat == "futur"
	c.anneau.Visible = etat == "aujourdhui" or etat == "prochain" or c.d == NB_JOURS or vedette
	c.etiquette.Visible = etat == "aujourdhui" or etat == "prochain" or vedette
	if etat == "aujourdhui" then
		c.etiquette.BackgroundColor3 = OR
		c.etiquetteTxt.Text = "TODAY"
		c.trait.Color, c.trait.Thickness = OR, 4
	elseif etat == "prochain" then
		c.etiquette.BackgroundColor3 = BLEU
		c.etiquetteTxt.Text = "NEXT"
		c.trait.Color, c.trait.Thickness = BLEU, 3
	elseif vedette then
		c.etiquette.BackgroundColor3 = VIOLET
		c.etiquetteTxt.Text = "BIG GIFT!"
		c.trait.Color, c.trait.Thickness = VIOLET, 2.5
	else
		c.trait.Color, c.trait.Thickness = OR, 2
	end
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
	U.prochain.Visible = prochainT ~= nil
	-- (à zéro, le serveur donne le cadeau dans la seconde : le menu fête le nouveau jour)
	if prochainT then U.compte.Text = compte(math.max(0, prochainT - workspace:GetServerTimeNow())) end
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
		majContenu(cases[d])
		appliquer(cases[d], etat)
	end
	majDix()
	majDemain(prochain)
	U.dixAuj.Visible = j == NB_JOURS
	-- une caisse reçue aujourd'hui et pas encore ouverte : bouton OPEN CRATE
	local idC
	if recu then
		for _, l in ipairs(recu) do
			if type(l) == "table" and l.t == "caisse" then
				idC = l.id
				break
			end
		end
	end
	if not idC and j > 0 then idC = caisseDe(recompenseJour(j)) end
	U.caisseRecue = (idC and Et.caisses(idC) > 0) and idC or nil
	U.sOuvrirCaisse.Visible = U.caisseRecue ~= nil
	U.sOk.AnchorPoint = Vector2.new(1, U.caisseRecue and 1 or 0.5)
	U.sOk.Position = UDim2.fromScale(1, U.caisseRecue and 1 or 0.5)
	U.sOk.Size = UDim2.new(0, L_DIX, U.caisseRecue and 0.5 or 0.62, U.caisseRecue and -4 or 0)
	local nb = U.caisseRecue and Et.caisses(U.caisseRecue) or 0
	U.ouvrirCaisse.Text = nb >= 2 and ("OPEN ALL (" .. math.min(nb, 5) .. ")") or "OPEN CRATE"
	desactiver(U.ok, false, apresPremierMatch() and "COLLECT & PLAY!" or aVoir and "COLLECT!" or "OK")
	majRetour()
end

-- le cadeau du jour apparaît (ouverture automatique à l'arrivée)
local function reveler()
	local j = jourActuel()
	local c = cases[j]
	if not c then return end
	S.son(j == NB_JOURS and "Jour10" or "Jour")
	c.ech.Scale = 0.5
	S.tween(c.ech, 0.55, { Scale = 1 }, Enum.EasingStyle.Back)
	eclat(c.cadre, OR)
	-- (2026-12-23) puis celui de DEMAIN saute aux yeux
	local mon = jeton
	task.delay(j == NB_JOURS and 2.2 or 1.2, function()
		if jeton ~= mon or not U.demainEch then return end
		U.demainEch.Scale = 0.9
		S.tween(U.demainEch, 0.5, { Scale = 1 }, Enum.EasingStyle.Back)
		eclat(U.demainImg, U.demainBord.BackgroundColor3)
		if type(S.SONS) == "table" and type(S.SONS.Texte_Pop) == "string" and S.SONS.Texte_Pop ~= "" then S.son("Texte_Pop", 1.1) end
	end)
	if j ~= NB_JOURS then return end
	eclat(U.dix, OR)
	-- 10e jour avec plusieurs caisses (Noël : x5) : elles tombent une à une dans la grande carte, puis le « x5 » claque
	local anim = U.dixAnim
	if not (anim and #anim.echelles >= 2) then return end
	for _, e in ipairs(anim.echelles) do e.Scale = 0 end
	if anim.compte then anim.compte.Scale = 0 end
	local pop = type(S.SONS) == "table" and type(S.SONS.Texte_Pop) == "string" and S.SONS.Texte_Pop ~= ""
	task.spawn(function()
		for i, e in ipairs(anim.echelles) do
			task.wait(0.16)
			S.tween(e, 0.4, { Scale = 1 }, Enum.EasingStyle.Back)
			if pop then S.son("Texte_Pop", 0.9 + 0.12 * i) end
		end
		task.wait(0.22)
		if anim.compte then
			anim.compte.Scale = 2.4
			S.tween(anim.compte, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
			eclat(U.dix, Color3.fromRGB(255, 70, 100))
			if pop then S.son("Texte_Pop", 1.25) end
		end
	end)
end

---------------------------------------------------------------------------
-- OUVERTURE AUTOMATIQUE À L'ARRIVÉE (cx.vu == false)
---------------------------------------------------------------------------
-- (2026-12-28) pas maintenant : un nouveau joue d'abord son premier match et ouvre sa première caisse
local function tropTot(pl)
	if cx().j == 1 and Et.etat.pc == true then
		nouveau = true
		return true
	end
	if not nouveau then return false end
	local pr, ou = ctx.modules.PremiereCaisse, ctx.modules.Ouverture
	if pr and (pr.aVenir() or pr.enCours()) or ou and ou.enCours() then return true end
	for _, a in ipairs({ "OuvertureCaisse", "VitrineOuverte", "EchangeOuvert", "PartirVite" }) do
		if pl:GetAttribute(a) == true then return true end
	end
	-- le départ est dans un instant : à son prochain retour au lobby
	local rs = game:GetService("ReplicatedStorage")
	return rs:GetAttribute("Etat") == "Vote" and (rs:GetAttribute("Fin") or 0) - workspace:GetServerTimeNow() < 4
end

local function essayerAuto()
	if attenteAuto or cx().vu ~= false or autoPour == (cx().prochain or 0) then return end
	attenteAuto = true
	task.delay(nouveau and 0.8 or 2.5, function()
		attenteAuto = false
		if cx().vu ~= false or autoPour == (cx().prochain or 0) then return end
		if not ctx.dansLobby() then return end -- en match : on réessaiera au retour dans le lobby
		local pl = game:GetService("Players").LocalPlayer
		if tropTot(pl) then
			essayerAuto()
			return
		end
		-- (2026-12-16) attend la fin de l'écran de chargement et du choix du Sheriff de départ avant Daily Rewards
		local pg = pl and pl:FindFirstChild("PlayerGui")
		local enChargement = pl ~= nil and pl:GetAttribute("ChargementFini") ~= true and pg ~= nil and pg:FindFirstChild("CouvertureLangue") ~= nil
		local choixEnCours = Et.etat.st == false or (pl ~= nil and pl:GetAttribute("ChoixDepartOuvert") == true)
		if enChargement or choixEnCours or P.ouvert() ~= nil or (ctx.enAttente and ctx.enAttente()) then
			essayerAuto() -- un autre écran est ouvert : on réessaie un peu plus tard
			return
		end
		autoPour = cx().prochain or 0
		ctx.ouvrir("connexion")
	end)
end

-- cadeau pas encore vu : ce qu'on vient de recevoir + la petite fête
local function feter()
	aVoir = true
	local mon = jeton
	task.spawn(function()
		local ok, res = Et.action("Jour")
		if jeton ~= mon then return end
		if ok and type(res) == "table" and type(res.lignes) == "table" then recu = res.lignes end
		majTout()
		reveler()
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
		titre = "DAILY REWARDS", icone = "menu_connexion", largeur = 1100, hauteur = 680, couleur = Color3.fromRGB(255, 70, 80),
		construire = function(contenu) construire(contenu) end,
		ouvrir = function()
			autoPour = cx().prochain or 0
			if not construit then return end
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
			if aVoir then feter() end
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
		if construit and P.ouvert() == "connexion" then
			majTout()
			-- minuit vient de passer pendant qu'il regardait le compte à rebours : la fête du nouveau jour, tout de suite
			if cx().vu == false and not aVoir then
				autoPour = cx().prochain or 0
				feter()
			end
		end
		essayerAuto()
	end)
	ctx.surMode(function(enLobby)
		if enLobby then essayerAuto() end
	end)
end

return M
