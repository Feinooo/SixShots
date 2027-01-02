--[[
	SIX SHOTS — LOBBY : CAISSES (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 2026-12-12 (mission LOBBY v2 « façon Arène », lot UI-C).
	Contrats : docs/lobby_v2/CONTRAT_UI_V2.md (§4 UI-C) + docs/lobby/CONTRAT_UI.md. Notes : docs/lobby_v2/UI_C.md.

	Panneau CRATES (« caisses », args { caisse = id, cotes = bool }), « juste milieu » :
	  - le HÉROS (à gauche) : la caisse choisie en grand (modèle 3D ReplicatedStorage.LobbyCaisses.<id> qui se balance
	    doucement, ses pièces Anim_* « attente » qui tournent ; sinon son image ; sinon une caisse dessinée), son nom,
	    son accroche, son prix et OPEN (ou OPEN FREE si on en a, + R$ si le produit Robux est proposé) ;
	  - à droite, SES CHANCES (action Cotes du serveur, rechargées à chaque ouverture du panneau) : liste compacte par
	    rareté, chaque objet avec son %. Elles sont dans la MÊME VUE que les boutons d'achat (règle Roblox) et ces
	    boutons restent grisés tant qu'elles ne sont pas affichées ;
	  - en bas, une rangée de vignettes pour changer de caisse.
	  CHRISTMAS CRATE : la plus précieuse (cadre rouge / or / vert, VERY RARE, HOLLYQUILL LEFT 87 / 100, ENDS IN 9D 14H).
	  CHRISTMAS CRATE X2 (« NoelX2 », jamais achetable) : seulement si on en a — ou si un lien ODDS la demande (cadeau du
	  10e jour) — avec OPEN FREE et SES chances, badge X2.
	Pays restreint (Et.restreint()) : aucun achat, un message à la place ; OPEN FREE reste. Confirmation avant de
	dépenser des pièces (P.confirmer).
	L'ouverture elle-même : ctx.modules.Ouverture.jouer(res). API : M.apresOuverture(id) (appelée par Ouverture).
	v3 (2026-12-12, LOBBY v3, agent OUVERTURE) : la caisse du héros est VIVANTE (la même caisse 3D que l'ouverture :
	Ouverture.outils, attributs Animations / Effets des caisses v3 ; elle tombe quand on la choisit, fait un petit bond
	de temps en temps en laissant fuir sa lumière, étoiles à ses points d'éclat, paillettes / flocons / braises selon
	son ambiance, elle trépigne quand la souris est sur OPEN), reflet qui balaie les boutons OPEN, gros « x5 » quand
	on en a plusieurs et OPEN ALL (5) (action OuvrirLot : Ouverture.ouvrirLot). M.ouvrirTout(id).
	(2026-12-30, demande du user) OPEN 5 : 5 caisses payées en pièces d'un coup ; plus de message « êtes-vous sûr » (les
	chances sont affichées à côté des boutons, et rien ne s'achète avant qu'elles soient chargées).
	v4 (2026-12-12, LOBBY v4, agent OUVERTURE ; contrat docs/lobby_v4/CONTRAT_OUVERTURE_V4.md, notes
	docs/lobby_v4/ouverture/COMPTE_RENDU.md) :
	  - le CONTENU vient du catalogue (action Cotes = C.chances) : skins ET LOTS (pièces, XP, caisse ; FORMAT_LOTS.md),
	    chacun avec son icône, son nom (C.nomEntree), sa rareté et son % ; en haut, une barre qui montre la part de
	    chaque rareté ; en bas, TOTAL 100% (règle Roblox des objets payants au hasard : tout est montré avant l'achat) ;
	  - un SKIN de la liste se touche : la vitrine façon Valorant s'ouvre (ctx.modules.Vitrine.ouvrir, retour ici ;
	    petite pastille VIEW) ; jamais pour un lot ; rien ne casse si la vitrine n'est pas là ;
	  - TOP PRIZE (la plus rare de la caisse) en haut du héros ; prix sur chaque vignette ; ombre sous la caisse 3D ;
	  - une ouverture qui part au serveur le dit à Ouverture (debutDemande / finDemande : le bandeau d'un palier gagné
	    par l'XP d'un lot attend la révélation).
	v5 (2026-12-13, LOBBY v5, agent OUVERTURE ; contrat docs/lobby_v5/CONTRAT_OUVERTURE.md) : LA LUCK (agent ÉCONOMIE,
	docs/lobby_v5/economie/API.md). Les chances du serveur (action Cotes) comprennent déjà la luck du joueur ; ici :
	  - le bandeau « LUCK x2 ACTIVE » + le temps qui reste (ou PERMANENT), en haut des chances (rien sans luck, rien
	    dans un pays où elle ne s'applique pas, rien si le serveur ne la publie pas encore) ;
	  - sur chaque ligne touchée par la luck, l'ancien % barré au-dessus du nouveau (champ « base » des Cotes) ;
	  - la luck change (achat, fin du minuteur, admin) : les chances sont redemandées tout de suite (événement « luck »
	    du serveur, état publié, et le minuteur local à la seconde près) ; à la fin : « Your luck has ended ».
]]

local RunService = game:GetService("RunService")

local M = {}

local ctx, C, S, Et, P

---------------------------------------------------------------------------
-- DA « Arène » : outils de Style v2 (UI-A) avec un secours propre si l'un manque encore
---------------------------------------------------------------------------
local POLICE = Enum.Font.FredokaOne
local ENCRE = Color3.fromRGB(22, 24, 38)
local FOND = Color3.fromRGB(26, 30, 44)
local CARTE = Color3.fromRGB(40, 46, 66)
local VERT = Color3.fromRGB(110, 210, 40)
local VERT_CLAIR = Color3.fromRGB(140, 230, 90)
local BLEU = Color3.fromRGB(60, 140, 255)
local OR = Color3.fromRGB(255, 196, 40)
local ROUGE = Color3.fromRGB(255, 90, 100)
local GRIS = Color3.fromRGB(176, 184, 206)
local PIECE = Color3.fromRGB(255, 200, 40)
local BLANC = Color3.new(1, 1, 1)
local COULEURS_BOUTON = { Vert = VERT, Bleu = BLEU, Or = OR, Gris = Color3.fromRGB(74, 82, 108) }

local function appliquer(o, props)
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end

-- appelle une fonction de Style si elle existe (nil si absente ou en erreur)
local function essayer(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	if ok then return r end
	warn("[LOBBY] Style : " .. tostring(r))
	return nil
end

-- contour sombre d'un texte (reprend celui que Style a déjà pu poser)
local function trait(t, ep, couleur)
	local s = t:FindFirstChildOfClass("UIStroke")
	if not s then s = S.contourTexte(t, ep or 1.5, couleur or ENCRE, 0) end
	s.Thickness = ep or 1.5
	s.Color = couleur or ENCRE
	s.Transparency = 0
	return s
end

-- texte Fredoka blanc à contour sombre
local function txt(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = POLICE
	trait(t, ep or 1.5)
	return t
end

local function titre(parent, texte, props)
	local t = essayer(S.titre, parent, texte, props)
	if not t then
		t = S.texte(parent, { Text = texte, TextSize = 30 })
		trait(t, 2)
	end
	appliquer(t, props)
	t.Font = POLICE
	return t
end

local function panneau(parent, props)
	local f = essayer(S.panneauSombre, parent, props)
	if not f then
		f = S.cadre(parent, { BackgroundColor3 = FOND, BackgroundTransparency = 0.1 })
		S.arrondi(f, 16)
	end
	return appliquer(f, props)
end

-- genre = "Vert" | "Bleu" | "Or" | "Gris"
local function bouton(genre, parent, texte, props)
	local b = essayer(S["bouton" .. genre], parent, texte, props)
	if not b then
		b = S.boutonAction(parent, texte, COULEURS_BOUTON[genre], props)
		b.Font = POLICE
		b.TextColor3 = genre == "Or" and ENCRE or BLANC
	end
	return b
end

-- grise (ou rend actif) un bouton ; change son texte si donné
local function griser(b, oui, texte)
	if type(S.desactiver) == "function" then
		local ok = pcall(S.desactiver, b, oui, texte)
		if ok then return end
	end
	if texte then b.Text = texte end
	b.AutoButtonColor = false
	b.BackgroundTransparency = oui and 0.5 or 0
	b.TextTransparency = oui and 0.4 or 0
end

-- petite pastille ronde (« X2 »)
local function badge(parent, texte, couleur, props)
	local b = essayer(S.badge, parent, texte, couleur, props)
	if b then return appliquer(b, props) end
	b = S.texte(parent, { Text = texte, TextSize = 15, BackgroundTransparency = 0, BackgroundColor3 = couleur,
		Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X })
	b.Font = POLICE
	appliquer(b, props)
	S.arrondi(b, 13)
	S.marge(b, 0, 8, 0, 8)
	trait(b, 1.5)
	return b
end

-- pilule sombre (contenu en ligne : icône + textes)
local function pilule(parent, props, couleur)
	local f = S.cadre(parent, { BackgroundColor3 = couleur or FOND, BackgroundTransparency = 0.05, Size = UDim2.fromOffset(0, 30),
		AutomaticSize = Enum.AutomaticSize.X })
	appliquer(f, props)
	S.arrondi(f, 15)
	S.marge(f, 0, 12, 0, 12)
	local l = S.liste(f, 6, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	return f
end

-- compte à rebours (« 9D 14H », « 13H 05M », « 04:59 »)
local function compte(s)
	local r = essayer(S.compteARebours, s)
	if type(r) == "string" then return r end
	s = math.max(0, math.floor(s))
	local j, h, m = math.floor(s / 86400), math.floor((s % 86400) / 3600), math.floor((s % 3600) / 60)
	if j >= 1 then return string.format("%dD %dH", j, h) end
	if h >= 1 then return string.format("%dH %02dM", h, m) end
	if s > 0 then return string.format("%02d:%02d", m, s % 60) end
	return "0:00"
end

---------------------------------------------------------------------------
-- ÉTAT DU MODULE
---------------------------------------------------------------------------
local construit = false
local estOuvert = false
local selection = nil       -- id de la caisse en grand
local forcee = nil          -- caisse demandée par un lien (ODDS) : montrée même si elle n'est pas dans la liste
local cotes = {}            -- [id] = { liste } | { erreur } | { charge = true } ; vidé à chaque ouverture du panneau
local demandes = {}         -- [id] = numéro de la dernière demande de chances
local occupe = false        -- une ouverture part au serveur
local U = {}                -- éléments de l'interface
local tuiles = {}           -- [id] = vignette
local rangees = {}          -- lignes de la liste des chances
local apercu = nil          -- caisse 3D du héros { d3, fx, placer(angle)... } (animerHeros)
local fxCache = {}          -- [id] = attribut Effets lu (Ouverture.outils.lireEffets)
local fxSc = { nbPart = 0, fini = true } -- « scène » des effets 2D du héros (étoiles, ambiance) : effets = U.fxHeros
local survolOpen = false    -- la souris est sur un bouton OPEN (la caisse trépigne)
local reflets = {}          -- reflets qui balaient les boutons OPEN
local rendu = nil           -- connexion RenderStepped (balancement)
local jeton = 0             -- boucle du compte à rebours (une seule à la fois)
local epoque = nil          -- (2026-12-31) numéro de la photo des sorties (Et.global.ep) : il change quand un couteau sort
local dernierRestants = nil -- compteur des HOLLYQUILL (épuisé : chances de Noël rechargées)
local luckVue = nil         -- (v5) la luck vue au dernier contrôle (« 2|perm », « 1 »...) : elle change -> chances rechargées

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function son(nom, vitesse, volume)
	local ok, s = pcall(S.son, nom, vitesse, volume)
	return ok and s or nil
end

local function maintenant()
	return workspace:GetServerTimeNow()
end

-- id du modèle 3D / de l'image (la X2 prend ceux de la caisse de Noël)
local function idModele(c)
	return c.base or c.id
end

-- montrée dans la rangée ?
local function visible(c)
	if c.id == forcee then return true end
	if c.gagnable then return Et.caisses(c.id) > 0 end
	if c.evenement == "noel" then return Et.noelActif() or Et.caisses(c.id) > 0 end
	return true
end

-- caisses de la rangée, dans l'ordre : celles de Noël d'abord pendant l'événement (les plus précieuses)
local function caissesVisibles()
	local liste = {}
	local noel = Et.noelActif()
	for passe = 1, 2 do
		for _, c in ipairs(C.CAISSES) do
			local enTete = c.evenement == "noel" and noel
			if visible(c) and ((passe == 1) == enTete) then table.insert(liste, c.id) end
		end
	end
	return liste
end

-- achetable en pièces en ce moment (sans compter la règle des pays)
local function vendue(c)
	if c.gagnable or tonumber(c.prix) == nil then return false end
	if c.evenement == "noel" then return Et.noelActif() end
	return true
end

local function robuxVisible(c)
	return vendue(c) and c.produit ~= nil and Et.produitVisible(c.produit)
end

-- restants (ou nil), limite, heure de fin de l'événement
local function infoNoel()
	local n = Et.global.noel
	local limite = (type(n) == "table" and tonumber(n.limite)) or C.NOEL.LIMITE
	local restants = (type(n) == "table" and tonumber(n.restants)) or nil
	local fin = (type(n) == "table" and tonumber(n.fin)) or C.finNoel()
	return restants, limite, fin
end

-- caisse dessinée (secours sans image ni modèle) : corps, bande, couvercle, serrure
local function dessinCaisse(parent, couleur, props)
	local f = S.cadre(parent, { BackgroundTransparency = 1 })
	appliquer(f, props)
	local corps = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.92), Size = UDim2.fromScale(0.86, 0.5),
		BackgroundColor3 = couleur:Lerp(ENCRE, 0.35) })
	S.arrondi(corps, 8)
	S.contour(corps, 2, ENCRE, 0)
	local bande = S.cadre(corps, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.18), Size = UDim2.fromScale(0.74, 0.12),
		BackgroundColor3 = couleur:Lerp(BLANC, 0.45) })
	S.arrondi(bande, 4)
	local couv = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.44), Size = UDim2.fromScale(0.94, 0.2),
		BackgroundColor3 = couleur })
	S.arrondi(couv, 8)
	S.contour(couv, 2, ENCRE, 0)
	local serrure = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.44), Size = UDim2.fromScale(0.15, 0.18),
		BackgroundColor3 = OR })
	S.arrondi(serrure, 5)
	S.contour(serrure, 2, ENCRE, 0)
	return f
end

-- visuel 2D d'une caisse : son image, sinon la caisse dessinée
local function visuelCaisse(parent, c, props)
	local img = S.img("caisse_" .. idModele(c))
	if img then
		return S.image(parent, appliquer({ Image = img }, props))
	end
	return dessinCaisse(parent, c.couleur, props)
end

---------------------------------------------------------------------------
-- LA CAISSE EN 3D DU HÉROS : la même que l'écran d'ouverture (Ouverture.outils : modèle, attributs Animations et
-- Effets des caisses v3, projection pour les effets 2D). Elle tombe quand on la choisit, respire, fait un petit bond
-- toutes les 3,6 s (le couvercle s'entrouvre, sa lumière fuit), étoiles aux points d'éclat, ambiance (paillettes,
-- flocons, braises...), et trépigne quand la souris est sur un bouton OPEN.
---------------------------------------------------------------------------
local function outilsOuverture()
	local O = ctx.modules.Ouverture
	return O and O.outils or nil
end

-- attribut « Effets » d'une caisse (gardé : il ne change pas pendant la partie) ; nil sans le module Ouverture
local function effetsDe(c)
	local outils = outilsOuverture()
	if not outils then return nil end
	if fxCache[c.id] then return fxCache[c.id] end
	local ok, fx = pcall(outils.lireEffets, c)
	if not ok then return nil end
	-- gardé seulement quand l'attribut est là (le modèle peut arriver un peu plus tard)
	if fx.v3 then fxCache[c.id] = fx end
	return fx
end

local function apercuCaisse(vp, c)
	local outils = outilsOuverture()
	local fx = effetsDe(c)
	if not outils or not fx then return nil end
	local d3 = outils.preparer(vp, c, fx)
	if not d3 then return nil end
	vp.Ambient = Color3.fromRGB(180, 180, 192)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vp
	vp.CurrentCamera = cam
	local d = (d3.tailleB.Magnitude / 2) / math.tan(math.rad(15)) * 1.08 -- (un peu de marge : elle saute)
	local etat = { d3 = d3, fx = fx, vp = vp, outils = outils, tau = 0, tChoix = os.clock(), tEclat = 0, tAmbiance = 0, q = {} }
	function etat.placer(angle)
		local a = math.rad(angle)
		local dir = (d3.avant * math.cos(a) + d3.lateral * math.sin(a) + d3.haut * 0.42).Unit
		cam.CFrame = CFrame.lookAt(d3.centre + dir * d, d3.centre, d3.haut)
	end
	etat.placer(0)
	outils.poser(d3, etat.q)
	return etat
end

-- une étoile à un point d'éclat (cf = repère du corps ou du couvercle)
local function etoileHeros(a, e, couleur, taille)
	local cf = e.couvercle and a.d3.globC or a.d3.glob
	if not cf or not U.fxHeros then return end
	a.outils.etoile(fxSc, a.outils.projeter(a.vp, cf * e.pos, U.fxHeros), couleur, taille, 0.45)
end

-- chaque image (panneau ouvert)
local function animerHeros(t, dt)
	local a = apercu
	if not a or not a.d3 then return end
	local d3, q = a.d3, a.q
	fxSc.fini = not estOuvert
	a.tau += dt * (survolOpen and 2.5 or 1)
	q.tau = a.tau
	-- arrivée : elle tombe (0,25 s) et rebondit, un « toc » doux et des étoiles
	local s = os.clock() - a.tChoix
	local chute = s < 0.25 and (1 - s / 0.25) ^ 2 or 0
	q.racine = chute > 0 and CFrame.new(d3.haut * (chute * d3.hauteur * 1.6)) or nil
	local saut, ang, w = 0, 0, 0
	if s >= 0.25 and s < 0.45 then saut = math.sin((s - 0.25) / 0.2 * math.pi) * 0.4 end
	if s >= 0.25 and not a.atterri then
		a.atterri = true
		local id = S.SONS and S.SONS.Caisse_Choc
		if type(id) == "string" and id ~= "" then son("Caisse_Choc", 1.05, 0.25) end
		for i = 1, math.min(3, #d3.eclats) do etoileHeros(a, d3.eclats[i], BLANC, 30) end
	end
	-- petit bond régulier : le couvercle s'entrouvre et la lumière fuit
	local cyc = (os.clock() - a.tChoix) % 3.6
	local entrouvert = 0
	if s > 1 and cyc < 0.42 then
		entrouvert = math.sin(cyc / 0.42 * math.pi)
		saut += entrouvert * 0.45
		ang = entrouvert * 0.16
		if cyc > 0.18 and not a.bondEclat then
			a.bondEclat = true
			if #d3.eclats > 0 then etoileHeros(a, d3.eclats[math.random(1, #d3.eclats)], a.fx.secondaire, 34) end
		end
	else
		a.bondEclat = false
	end
	-- souris sur OPEN : elle trépigne d'impatience
	if survolOpen then
		w = 0.022 * math.sin(t * 32)
		ang = math.max(ang, 0.06 + 0.04 * math.abs(math.sin(t * 17)))
		entrouvert = math.max(entrouvert, 0.6)
	end
	q.saut, q.ang, q.w = saut, ang, w
	a.outils.poser(d3, q)
	-- (v4) l'ombre reste au sol (sous le dessous de la caisse au repos) ; plus la caisse est haute, plus elle est petite
	if U.ombre and U.heros then
		local p = a.outils.projeter(a.vp, d3.bas, U.heros)
		U.ombre.Visible = p ~= nil
		if p then
			local haut = math.clamp(saut + chute * 2.5, 0, 1)
			U.ombre.Position = UDim2.fromScale(p.X, p.Y)
			U.ombreEch.Scale = 1 - 0.45 * haut
			U.ombre.BackgroundTransparency = 0.5 + 0.35 * haut
		end
	end
	-- néons qui respirent ; ceux de la fente s'allument quand le couvercle s'entrouvre
	local respire = 0.5 + 0.5 * math.sin(t * 2.6)
	a.outils.neons(d3, a.fx.neons:Lerp(BLANC, 0.1 + 0.25 * respire), "corps")
	a.outils.neons(d3, a.fx.neons:Lerp(BLANC, 0.2 + 0.7 * entrouvert), "fente")
	-- étoiles aux points d'éclat, ambiance
	if U.fxHeros and #d3.eclats > 0 and t - a.tEclat > (survolOpen and 0.18 or 0.4) then
		a.tEclat = t
		etoileHeros(a, d3.eclats[math.random(1, #d3.eclats)], (math.random() < 0.5) and BLANC or a.fx.secondaire, 20 + math.random() * 10)
	end
	if U.fxHeros and t - a.tAmbiance > 0.3 then
		a.tAmbiance = t
		local p = a.outils.projeter(a.vp, d3.glob * d3.centre, U.fxHeros)
		if p then a.outils.ambiance(fxSc, p, a.fx) end
	end
end

-- reflet qui balaie un bouton OPEN (dans un cadre qui le découpe ; plus étroit que le bouton : rien aux coins)
local function ajouterReflet(b)
	local clip = S.cadre(b, { Name = "Reflet", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -10, 0.7, 0),
		BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = b.ZIndex + 1 })
	local bande = S.cadre(clip, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(-0.5, 0.5), Size = UDim2.fromScale(0.34, 1.6),
		BackgroundColor3 = BLANC, BackgroundTransparency = 0.45, ZIndex = b.ZIndex + 1 })
	local g = Instance.new("UIGradient")
	g.Rotation = 18
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.2), NumberSequenceKeypoint.new(1, 1) })
	g.Parent = bande
	table.insert(reflets, { bouton = b, bande = bande, decalage = #reflets * 0.35 })
end

local function animerReflets(t)
	for _, r in ipairs(reflets) do
		local actif = r.bouton.Visible and not r.bouton:GetAttribute("Desactive")
		local k = ((t + r.decalage) % 2.6) / 0.6
		r.bande.Visible = actif and k <= 1
		if actif and k <= 1 then r.bande.Position = UDim2.fromScale(-0.3 + 1.6 * k, 0.5) end
	end
end

---------------------------------------------------------------------------
-- CHANCES (action Cotes)
---------------------------------------------------------------------------
local afficherCotes, majActions -- (plus bas)

local function chargerCotes(id, force)
	local e = cotes[id]
	if e and not force and (e.liste or e.charge) then return end
	demandes[id] = (demandes[id] or 0) + 1
	local numero = demandes[id]
	if not (e and e.liste) then
		cotes[id] = { charge = true }
		if estOuvert and selection == id then
			afficherCotes(id)
			majActions()
		end
	end
	task.spawn(function()
		local ok, res = Et.cotes(id)
		if numero ~= demandes[id] then return end -- une demande plus récente est partie
		if ok and type(res) == "table" then
			cotes[id] = { liste = res }
		elseif not (cotes[id] and cotes[id].liste) then
			cotes[id] = { erreur = type(res) == "string" and res or "Try again" }
		end
		if estOuvert and selection == id then
			afficherCotes(id)
			majActions()
		end
		-- (2026-12-31) étiquette NEW de cette caisse : partie une fois ses chances regardées un moment
		if cotes[id] and cotes[id].liste and Et.nouveau(id) then
			task.delay(2.5, function()
				if estOuvert and selection == id then Et.vuNouveau(id) end
			end)
		end
	end)
end

-- (v4) l'entrée des chances est-elle un LOT (pièces, XP, caisse) ? (FORMAT_LOTS : x.lot = true, ids « L_... »)
local function estLot(x)
	if x.lot == true then return true end
	if type(C.estLot) == "function" then
		local ok, r = pcall(C.estLot, x.id)
		if ok then return r == true end
	end
	return type(x.id) == "string" and string.sub(x.id, 1, 2) == "L_"
end

-- (v4) récompense d'un lot du catalogue ({ t, n, id }), ou nil
local function recompenseLot(id)
	local def = type(C.LOT) == "table" and C.LOT[id or ""] or nil
	return (type(def) == "table" and type(def.r) == "table") and def.r or nil
end

-- (v4) nom affiché d'une entrée (skin ou lot), en MAJUSCULES
local function nomEntree(id)
	if type(C.nomEntree) == "function" then
		local ok, n = pcall(C.nomEntree, id)
		if ok and type(n) == "string" and n ~= "" then return n end
	end
	local o = C.OBJET[id or ""]
	if o then return string.upper(o.nom) end
	local r = recompenseLot(id)
	if r then return C.texteRecompense(r) end
	return tostring(id)
end

-- (v4) la vitrine façon Valorant (module Vitrine, agent VITRINE) : nil si elle n'est pas installée
local function vitrine()
	local V = ctx.modules.Vitrine
	return (type(V) == "table" and type(V.ouvrir) == "function") and V or nil
end

-- (v4) montre un skin dans la vitrine (retour : ce panneau) ; jamais un lot
local function voirSkin(id)
	local o = C.OBJET[id or ""]
	local V = vitrine()
	if not o or not V then return end
	local ok, err = pcall(V.ouvrir, id, { arme = o.type == "couteau" and "couteau" or "sheriff", retour = "caisses" })
	if not ok then warn("[LOBBY] vitrine : " .. tostring(err)) end
end

-- (v4) une ligne de la liste : cliquable (TextButton) ou non (Frame), mêmes propriétés
local function ligneCliquable(props, auClic)
	local f
	if auClic then
		f = Instance.new("TextButton")
		f.Text = ""
		f.AutoButtonColor = false
		f.BorderSizePixel = 0
		appliquer(f, props)
		f.Parent = U.liste
		f.Activated:Connect(function()
			son("clic")
			auClic()
		end)
		essayer(S.survol, f, 1.02)
	else
		f = S.cadre(U.liste, props)
	end
	return f
end

-- titre d'une rareté : pastille + total (« EPIC        15% »)
local function ligneRarete(rid, total, ordre)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -4, 0, 30), BackgroundTransparency = 1, LayoutOrder = ordre })
	S.pastilleRarete(f, rid, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 2, 0.5, 0) })
	table.insert(rangees, f)
	if not total then return end -- (2027-01-02) caisse sans pourcentages (sansPourcent)
	local t = txt(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0.5, 0), Size = UDim2.fromOffset(90, 26),
		Text = C.formaterPct(total), TextSize = 18, TextXAlignment = Enum.TextXAlignment.Right })
	local r = C.RARETE[rid]
	if r and r.degrade then
		S.peindreRarete(t, rid, "TextColor3")
	else
		t.TextColor3 = S.couleurRarete(rid):Lerp(BLANC, 0.25)
	end
end

-- un objet : petit aperçu 3D (lot : son icône), nom (+ BUNDLE / OWNED / ce que fait le lot), % ; (v4) un skin se
-- touche pour le voir dans la vitrine (pastille VIEW)
local function ligneObjet(x, ordre)
	local lot = estLot(x)
	local o = (not lot) and C.OBJET[x.id] or nil
	local h = S.tactile() and 52 or 48
	local coul = S.couleurRarete(x.rarete)
	local cliquable = o ~= nil and vitrine() ~= nil
	local f = ligneCliquable({ Size = UDim2.new(1, -4, 0, h), BackgroundColor3 = x.possede and Color3.fromRGB(36, 62, 46) or CARTE, LayoutOrder = ordre },
		cliquable and function() voirSkin(x.id) end or nil)
	S.arrondi(f, 10)
	local barre = S.cadre(f, { Position = UDim2.fromOffset(0, 7), Size = UDim2.new(0, 4, 1, -14) })
	S.arrondi(barre, 2)
	S.peindreRarete(barre, x.rarete)
	local fondAp = S.cadre(f, { Position = UDim2.fromOffset(10, 4), Size = UDim2.new(0, 68, 1, -8), BackgroundColor3 = coul:Lerp(CARTE, 0.7) })
	S.arrondi(fondAp, 8)
	local rl = lot and recompenseLot(x.id) or nil
	if lot then
		-- (v4) icône du lot : tas de pièces, médaille d'XP, la caisse (outils d'Ouverture : mêmes icônes qu'à l'ouverture)
		local outils = outilsOuverture()
		local ok = rl ~= nil and outils ~= nil and outils.iconeLot ~= nil and pcall(outils.iconeLot, fondAp, rl, h - 12, fondAp.ZIndex)
		if not ok then
			txt(fondAp, { Size = UDim2.fromScale(1, 1), Text = "?", TextSize = 20, TextColor3 = GRIS })
		end
	else
		local genre = (o and o.type == "couteau") and "Knife" or "Sheriff"
		local vp = Instance.new("ViewportFrame")
		vp.Size = UDim2.fromScale(1, 1)
		vp.BackgroundTransparency = 1
		vp.Parent = fondAp
		if not (o and S.apercuArme(vp, genre, x.id)) then
			vp:Destroy()
			txt(fondAp, { Size = UDim2.fromScale(1, 1), Text = genre == "Knife" and "KNIFE" or "SHERIFF", TextSize = 11, TextColor3 = GRIS })
		end
	end
	-- sous-ligne : bundle, déjà possédé ; lot : ce qu'il fait
	local info, couleurInfo = nil, GRIS
	if lot then
		if rl and rl.t == "xp" then
			info, couleurInfo = "Battle Pass XP", S.THEME and S.THEME.cyan or Color3.fromRGB(70, 210, 255)
		elseif rl and rl.t == "caisse" then
			info, couleurInfo = "A free crate to open", VERT_CLAIR
		end
	else
		if o and o.bundle then info, couleurInfo = "BUNDLE: SHERIFF + KNIFE", OR end
		if o and o.type == "couteau" then info = "KNIFE" end -- (2026-12-31) son nom seul ne le dit pas
		-- (2027-01-01, mission BUNDLES) le Sheriff porte le nom de son couteau : on dit lequel sort (jamais « BUNDLE » : un seul des deux)
		if o and o.type == "sheriff" and C.paireDe(x.id) then info = "SHERIFF" end
		if x.possede then
			local r = C.RARETE[x.rarete]
			-- (2026-12-19, DOUBLONS ET ÉCHANGES) un skin qui s'échange est GARDÉ en double (à échanger ou vendre)
			if C.echangeable(C.partiePrincipale(x.id) or "S", x.id) then
				info, couleurInfo = "OWNED - duplicates are kept to trade or sell", VERT_CLAIR
			else
				info, couleurInfo = "OWNED - duplicate gives " .. C.formater(r and r.doublon or 0) .. " coins", VERT_CLAIR
			end
		end
	end
	local large = cliquable and 246 or 186
	txt(f, { Position = UDim2.fromOffset(88, info and 4 or 0), Size = UDim2.new(1, -large, 0, info and 24 or h), Text = nomEntree(x.id),
		TextSize = 16, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	if info then
		txt(f, { Position = UDim2.fromOffset(88, 26), Size = UDim2.new(1, -large, 0, 16), Text = info, TextSize = 12, TextColor3 = couleurInfo,
			TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd }, 1)
	end
	if cliquable then
		local voir = S.cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -106, 0.5, 0), Size = UDim2.fromOffset(52, 24), BackgroundColor3 = BLEU })
		S.arrondi(voir, 12)
		S.contour(voir, 1.5, ENCRE, 0)
		txt(voir, { Size = UDim2.fromScale(1, 1), Text = "VIEW", TextSize = 13 }, 1)
	end
	table.insert(rangees, f)
	if x.pct == nil then return end -- (2027-01-02) caisse sans pourcentages
	-- (v5) luck active : l'ancien % (sans luck, champ « base ») barré au-dessus du nouveau
	local pct, base = tonumber(x.pct) or 0, tonumber(x.base)
	local avecBase = base ~= nil and math.abs(base - pct) > 0.00001
	txt(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, avecBase and 7 or 0), Size = UDim2.fromOffset(92, 26),
		Text = C.formaterPct(pct), TextSize = 18, TextColor3 = coul:Lerp(BLANC, 0.35), TextXAlignment = Enum.TextXAlignment.Right })
	if avecBase then
		txt(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, -12), Size = UDim2.fromOffset(92, 16), RichText = true,
			Text = "<s>" .. C.formaterPct(base) .. "</s>", TextSize = 13, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Right }, 1)
	end
end

-- (v4) barre de la part de chaque rareté (de la plus commune, à gauche, à la plus rare) : on voit d'un coup d'oeil
-- ce qui sort souvent et ce qui est rare
local function barreRaretes(raretes, totaux, ordre)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -4, 0, 14), BackgroundColor3 = CARTE, LayoutOrder = ordre, ClipsDescendants = true })
	S.arrondi(f, 7)
	S.liste(f, 0, true)
	for i, rid in ipairs(raretes) do
		local seg = S.cadre(f, { Size = UDim2.new(math.max(0, totaux[rid] or 0) / 100, 0, 1, 0), LayoutOrder = i })
		local lim = Instance.new("UISizeConstraint")
		lim.MinSize = Vector2.new(5, 0)
		lim.Parent = seg
		S.peindreRarete(seg, rid)
	end
	table.insert(rangees, f)
end

-- (v4) dernière ligne : TOTAL (la somme des chances affichées : 100%)
local function ligneTotal(total, ordre)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -4, 0, 32), BackgroundTransparency = 1, LayoutOrder = ordre })
	S.cadre(f, { Size = UDim2.new(1, 0, 0, 2), BackgroundColor3 = GRIS, BackgroundTransparency = 0.6 })
	txt(f, { Position = UDim2.fromOffset(10, 4), Size = UDim2.new(0.5, 0, 1, -4), Text = "TOTAL", TextSize = 18, TextXAlignment = Enum.TextXAlignment.Left })
	txt(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 4), Size = UDim2.new(0.5, 0, 1, -4), Text = C.formaterPct(total),
		TextSize = 18, TextXAlignment = Enum.TextXAlignment.Right })
	table.insert(rangees, f)
end

-- (v4) petite ligne d'aide en haut de la liste
local function ligneAide(texte, ordre)
	local t = txt(U.liste, { Size = UDim2.new(1, -4, 0, 18), Text = texte, TextSize = 13, TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left,
		LayoutOrder = ordre }, 1)
	table.insert(rangees, t)
end

local majTop -- (v4, plus bas) TOP PRIZE du héros

afficherCotes = function(id)
	for _, f in ipairs(rangees) do f:Destroy() end
	rangees = {}
	U.liste.CanvasPosition = Vector2.zero
	local e = cotes[id]
	-- (2027-01-02, demande du user) la première caisse, offerte et jamais vendue : ce qu'elle contient, sans pourcentages
	local sans = C.CAISSE[id] ~= nil and C.CAISSE[id].sansPourcent == true
	U.cotesTitre.Text = sans and "WHAT'S INSIDE" or "ODDS"
	U.cotesSous.Text = sans and "You get one of these." or "Your chances for each item. They add up to 100%."
	U.reessayer.Visible = false
	if not e or e.charge then
		U.cotesEtat.Text = "Loading the odds..."
		U.cotesEtat.Visible = true
		return
	end
	if e.erreur then
		U.cotesEtat.Text = "Couldn't load the odds (" .. tostring(e.erreur) .. ")."
		U.cotesEtat.Visible = true
		U.reessayer.Visible = true
		return
	end
	local tri, place = {}, {}
	for i, x in ipairs(e.liste) do
		if type(x) == "table" and x.id and x.rarete then
			table.insert(tri, x)
			place[x] = i
		end
	end
	if #tri == 0 then
		U.cotesEtat.Text = "Nothing can come out of this crate right now."
		U.cotesEtat.Visible = true
		return
	end
	U.cotesEtat.Visible = false
	-- de la plus rare à la plus commune, puis la plus probable
	table.sort(tri, function(a, b)
		local ra = C.RARETE[a.rarete] and C.RARETE[a.rarete].rang or 0
		local rb = C.RARETE[b.rarete] and C.RARETE[b.rarete].rang or 0
		if ra ~= rb then return ra > rb end
		local pa, pb = tonumber(a.pct) or 0, tonumber(b.pct) or 0
		if pa ~= pb then return pa > pb end
		-- (v4) à égalité : l'ordre du serveur (C.chances : les skins avant les lots, puis l'ordre du catalogue)
		return (place[a] or 0) < (place[b] or 0)
	end)
	local totaux, raretes, somme, skins = {}, {}, 0, 0
	for _, x in ipairs(tri) do
		if not totaux[x.rarete] then table.insert(raretes, 1, x.rarete) end -- (tri : la plus rare d'abord -> commune d'abord ici)
		totaux[x.rarete] = (totaux[x.rarete] or 0) + (tonumber(x.pct) or 0)
		somme += tonumber(x.pct) or 0
		if not estLot(x) and C.OBJET[x.id] then skins += 1 end
	end
	-- (v4) la barre des raretés, l'aide (s'il y a un skin à voir), puis la liste, puis le TOTAL
	if not sans then barreRaretes(raretes, totaux, 1) end
	local n = 1
	if skins > 0 and vitrine() then
		n += 1
		ligneAide(S.tactile() and "Tap a skin to see it up close." or "Click a skin to see it up close.", n)
	end
	local derniere = nil
	for _, x in ipairs(tri) do
		if x.rarete ~= derniere then
			derniere = x.rarete
			n += 1
			ligneRarete(x.rarete, not sans and (totaux[x.rarete] or 0) or nil, n)
		end
		n += 1
		ligneObjet(x, n)
	end
	if not sans then ligneTotal(math.floor(somme * 100 + 0.5) / 100, n + 1) end
	if not sans then ligneAide("Probabilities are rounded and may not add up to exactly 100%.", n + 2) end -- (2026-12-23, règle Roblox)
	if majTop then majTop(id, tri) end
end

-- le cadre des chances clignote (on arrive par un lien ODDS)
local function pulserCotes()
	task.spawn(function()
		U.eclat.Visible = true
		for _ = 1, 3 do
			if not estOuvert then break end
			S.tween(U.eclatTrait, 0.2, { Transparency = 0 })
			task.wait(0.28)
			S.tween(U.eclatTrait, 0.22, { Transparency = 1 })
			task.wait(0.26)
		end
		U.eclatTrait.Transparency = 1
		U.eclat.Visible = false
	end)
end

-- (v4) TOP PRIZE : la plus rare de la caisse (un skin d'abord s'il y en a un à cette rareté) ; pas pour Noël (VERY RARE
-- et HOLLYQUILL LEFT le disent déjà)
majTop = function(id, tri)
	if not U.top or id ~= selection then return end
	if C.CAISSE[id] and C.CAISSE[id].premiere then -- (2026-12-23) pas de « TOP PRIZE » pour la première caisse
		U.top.Visible = false
		return
	end
	local c = C.CAISSE[id or ""]
	U.topCaisse = id
	if not c or c.evenement == "noel" or #tri == 0 then
		U.top.Visible = false
		return
	end
	local function rang(x) return C.RARETE[x.rarete] and C.RARETE[x.rarete].rang or 0 end
	local meilleur = tri[1]
	for _, x in ipairs(tri) do
		if rang(x) < rang(meilleur) then break end
		if not estLot(x) and C.OBJET[x.id] then
			meilleur = x
			break
		end
	end
	local skin = (not estLot(meilleur)) and C.OBJET[meilleur.id] ~= nil
	local coul = S.couleurRarete(meilleur.rarete)
	U.topNom.Text = nomEntree(meilleur.id)
	U.topNom.TextColor3 = coul:Lerp(BLANC, 0.3)
	U.topTrait.Color = coul
	U.topId = skin and meilleur.id or nil
	U.topVoir.Visible = skin and vitrine() ~= nil
	U.top.Visible = true
end

---------------------------------------------------------------------------
-- MISES À JOUR
---------------------------------------------------------------------------
local function majTuiles()
	local vis = caissesVisibles()
	local place = {}
	for i, id in ipairs(vis) do place[id] = i end
	local nb = math.max(1, #vis)
	for id, tu in pairs(tuiles) do
		tu.bouton.Visible = place[id] ~= nil
		tu.bouton.LayoutOrder = place[id] or 99
		tu.bouton.Size = UDim2.new(1 / nb, -10, 1, 0)
		local n = Et.caisses(id)
		tu.compteur.Visible = n > 0
		tu.compteurTexte.Text = "x" .. n
		tu.neuf.Visible = Et.nouveau(id)
		if tu.prix then tu.prix.Visible = vendue(tu.caisse) and not Et.restreint() end
		local choisi = id == selection
		if tu.noel then
			tu.sel.Thickness = choisi and 4 or 2
		else
			tu.sel.Transparency = choisi and 0 or 1
		end
		tu.choisi = choisi
		S.tween(tu.ech, 0.22, { Scale = choisi and 1.06 or (tu.survol and 1.05 or 1) }, Enum.EasingStyle.Back)
	end
end

-- « ENDS IN 9D 14H » (caisse de Noël), chaque seconde
local function majFin()
	local c = C.CAISSE[selection or ""]
	if not c or c.evenement ~= "noel" then return end
	local _, _, fin = infoNoel()
	local reste = fin - maintenant()
	if Et.noelActif() and reste > 0 then
		U.finLbl.Text = "ENDS IN"
		U.finVal.Text = compte(reste)
		U.finVal.Visible = true
	else
		U.finLbl.Text = "EVENT OVER"
		U.finVal.Visible = false
	end
end

-- (v5) la luck : le bandeau à jour (chaque seconde) ; elle a changé (achat, fin du minuteur, admin) -> les chances
-- sont redemandées au serveur (les boutons d'achat attendent qu'elles soient affichées, comme toujours)
local function majLuck()
	local info = nil
	local outils = outilsOuverture()
	if U.luck then
		local ok, r = pcall(U.luck.maj, Et)
		info = ok and r or nil
		-- (2026-12-23) la première caisse ne dépend pas de la luck : pas de bandeau au-dessus de ses chances
		local c = C.CAISSE[selection or ""]
		if c and c.premiere then U.luck.cadre.Visible = false end
	elseif outils and type(outils.luck) == "function" then
		local ok, r = pcall(outils.luck, Et)
		info = ok and r or nil
	end
	local cle = info and (tostring(info.m) .. (info.perm and "|p" or "|t")) or "1"
	if luckVue ~= nil and cle ~= luckVue then
		cotes = {}
		if estOuvert and selection then chargerCotes(selection, true) end
	end
	luckVue = cle
end

local function majHeros()
	local c = C.CAISSE[selection or ""]
	if not c then return end
	U.nom.Text = c.nom
	U.accroche.Text = c.accroche or ""
	local noel = c.evenement == "noel"
	U.cadreNoel.Visible = noel
	U.tresRare.Visible = noel and not c.x2
	-- la place du nom : plus étroite quand la colonne d'infos est à droite ((v4) TOP PRIZE : toujours)
	local large = 280
	if U.top and U.topCaisse ~= c.id then U.top.Visible = false end
	U.nom.Size = UDim2.new(1, -large, 0, 34)
	U.accroche.Size = UDim2.new(1, -large, 0, 32)
	local n = Et.caisses(c.id)
	U.possede.Visible = n > 0
	U.possedeTexte.Text = "YOU HAVE " .. n
	local restants, limite = infoNoel()
	U.restants.Visible = noel -- (2026-12-23) après le 6 janvier aussi : le passe premium donne encore des CHRISTMAS CRATE
	if restants and restants <= 0 then
		U.restantsLbl.Text = "HOLLYQUILL: SOLD OUT"
		U.restantsVal.Visible = false
	else
		U.restantsLbl.Text = "HOLLYQUILL LEFT"
		U.restantsVal.Text = (restants and tostring(restants) or "?") .. " / " .. tostring(limite)
		U.restantsVal.Visible = true
	end
	U.fin.Visible = noel
	majFin()
	-- halo : la couleur des néons de la caisse (attribut Effets), sinon celle de la caisse (Noël : or)
	local fx = effetsDe(c)
	local couleur = (fx and fx.v3 and fx.neons) or (noel and OR) or c.couleur
	for _, cercle in ipairs(U.cercles) do cercle.BackgroundColor3 = couleur end
	-- gros « x5 » quand on en a plusieurs (il saute quand le nombre change)
	U.compte.Visible = n >= 2
	U.compteTexte.Text = "x" .. n
	if U.compteDernier ~= nil and U.compteDernier ~= n and n >= 2 then
		U.compteEch.Scale = 1.45
		S.tween(U.compteEch, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	end
	U.compteDernier = n
end

local function majVisuel()
	for _, ch in ipairs(U.visuel:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	apercu = nil
	local c = C.CAISSE[selection or ""]
	if U.ombre then U.ombre.Visible = false end -- (v4 : remise par animerHeros si la caisse est en 3D)
	if not c then return end
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = U.visuel
	local ok, res = pcall(apercuCaisse, vp, c)
	apercu = ok and res or nil
	if not ok then warn("[LOBBY] caisse 3D : " .. tostring(res)) end
	if not apercu then
		vp:Destroy()
		local img = visuelCaisse(U.visuel, c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1) })
		local ar = Instance.new("UIAspectRatioConstraint")
		ar.Parent = img
	end
	-- la X2 : badge sur la caisse
	if c.x2 then
		badge(U.visuel, "X2 LUCK", OR, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 80, 0, 6), ZIndex = 4, TextColor3 = ENCRE })
	end
end

majActions = function()
	if not construit then return end
	local c = C.CAISSE[selection or ""]
	if not c then return end
	local charge = Et.etat.p ~= nil
	local n = Et.caisses(c.id)
	local restreint = Et.restreint()
	local enVente = vendue(c)
	local e = cotes[c.id]
	local cotesPretes = e ~= nil and e.liste ~= nil
	local prix = tonumber(c.prix) or 0
	local manque = prix - Et.pieces()
	local gratuit = n > 0
	-- OPEN FREE (caisses gagnées : passe, connexion... marche partout, même dans les pays restreints)
	U.bGratuit.Visible = gratuit
	if gratuit then griser(U.bGratuit, occupe, nil) end
	-- OPEN ALL (5) : plusieurs caisses gagnées d'un coup (au plus 5 ; OPEN FREE reste pour une seule)
	U.bTout.Visible = n >= 2
	if n >= 2 then griser(U.bTout, occupe, n <= 5 and ("OPEN ALL (" .. n .. ")") or "OPEN 5") end
	-- achat en pièces (seulement s'il n'y en a pas déjà une gratuite à ouvrir)
	local achat = charge and not gratuit and not restreint and enVente
	U.prix.Visible = achat
	U.bPieces.Visible = achat
	if achat then
		U.prixTexte.Text = C.formater(prix)
		U.prixTexte.TextColor3 = manque > 0 and ROUGE or PIECE
		griser(U.bPieces, not (cotesPretes and manque <= 0 and not occupe), nil)
	end
	-- (2026-12-30) OPEN 5 en pièces : grisé tant qu'il n'a pas de quoi en payer 5
	U.caseCinq.Visible = achat
	if achat then
		local assez = Et.pieces() >= prix * 5
		U.prixCinq.Text = C.formater(prix * 5)
		U.prixCinq.TextColor3 = assez and PIECE or ROUGE
		griser(U.bCinq, not (cotesPretes and assez and not occupe), nil)
	end
	-- achat en Robux
	local robux = achat and robuxVisible(c)
	U.bRobux.Visible = robux
	if robux then
		griser(U.bRobux, not (cotesPretes and not occupe), "R$ " .. tostring(Et.prixRobux(c.produit)))
	end
	-- une ligne sous les boutons
	local msg, coul = "", GRIS
	if not charge then
		msg = "Loading..."
	elseif gratuit then
		msg = ""
	elseif c.gagnable then
		msg, coul = "Win it on day 10 of Daily Rewards!", OR
	elseif tonumber(c.prix) == nil then
		-- (v4) caisse jamais vendue (la STARTER depuis le ménage) : on la gagne
		msg, coul = "Win it in the Battle Pass and Daily Rewards!", OR
	elseif restreint then
		msg, coul = "Crates can't be bought in your country. Earn them in the Battle Pass and Daily Rewards!", OR
	elseif not enVente and n <= 0 then
		msg, coul = "Get it in the Premium Pass!", OR
	elseif not enVente then
		msg, coul = "This event is over. You can still open the crates you have.", OR
	elseif not cotesPretes then
		msg = (e and e.erreur) and "Buying is paused until the odds are shown." or "Loading the odds..."
	elseif manque > 0 then
		msg, coul = "Need " .. C.formater(manque) .. " more coins", ROUGE
	end
	U.message.Text = msg
	U.message.TextColor3 = coul
	U.rangBoutons.Visible = U.bGratuit.Visible or U.bPieces.Visible or U.bRobux.Visible
	if not U.rangBoutons.Visible then survolOpen = false end
end

local function majTout()
	if not construit then return end
	majTuiles()
	majHeros()
	majActions()
end

---------------------------------------------------------------------------
-- ACTIONS
---------------------------------------------------------------------------
local function choisir(id)
	if not C.CAISSE[id] then return end
	local change = selection ~= id
	selection = id
	-- la vignette choisie « claque » (grossit puis revient)
	local tu = tuiles[id]
	if change and tu then tu.ech.Scale = 1.2 end
	majTuiles()
	majHeros()
	if change then majVisuel() end
	chargerCotes(id)
	afficherCotes(id)
	majActions()
end

local function ouvrirCaisse(id, mode)
	if occupe then return end
	if not ctx.dansLobby() then
		P.toast("Finish your match first", false)
		return
	end
	occupe = true
	majActions()
	local O = ctx.modules.Ouverture
	-- (v4) la demande est « en route » : le bandeau d'un palier (XP d'un lot) attendra la révélation
	if O and O.debutDemande then O.debutDemande() end
	local ok, res = Et.ouvrirCaisse(id, mode)
	if O and O.finDemande then O.finDemande() end
	occupe = false
	if ok and type(res) == "table" then
		if O and O.jouer then
			O.jouer(res, { mode = mode, cotesVues = true })
		else
			P.toast("You got " .. nomEntree(res.id) .. "!", true)
		end
		-- objets possédés changés : chances rechargées
		if estOuvert then chargerCotes(id, true) end
	else
		P.toast(type(res) == "string" and res or "Try again", false)
	end
	majActions()
end

-- OPEN ALL : jusqu'à 5 caisses POSSÉDÉES d'un coup (action OuvrirLot ; l'écran du lot est dans Ouverture)
local function ouvrirTout(id)
	local n = Et.caisses(id)
	if occupe or n <= 0 then return end
	if not ctx.dansLobby() then
		P.toast("Finish your match first", false)
		return
	end
	local O = ctx.modules.Ouverture
	if n < 2 or not (O and O.ouvrirLot) then
		ouvrirCaisse(id, "gratuite")
		return
	end
	occupe = true
	majActions()
	local ok, msg = O.ouvrirLot(id, math.min(n, 5))
	occupe = false
	if ok then
		if estOuvert then chargerCotes(id, true) end
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
	end
	majActions()
end

local function clicTout()
	if selection then ouvrirTout(selection) end
end

local function clicGratuit()
	if occupe or not selection then return end
	if Et.caisses(selection) <= 0 then
		P.toast("You don't have this crate", false)
		return
	end
	local e = cotes[selection]
	if not (e and e.liste) then
		P.toast("Wait for the odds to load", false)
		return
	end
	ouvrirCaisse(selection, "gratuite")
end

-- la caisse choisie, si on peut en payer n en pièces maintenant (sinon un message dit pourquoi)
local function payable(n)
	local c = C.CAISSE[selection or ""]
	if not c or occupe or Et.restreint() or not vendue(c) then return nil end
	local e = cotes[c.id]
	if not (e and e.liste) then
		P.toast("Wait for the odds to load", false)
		return nil
	end
	local manque = c.prix * n - Et.pieces()
	if manque > 0 then
		P.toast("Need " .. C.formater(manque) .. " more coins", false)
		return nil
	end
	return c
end

-- (2026-12-30, demande du user) un clic ouvre, sans message de confirmation
local function clicPieces()
	local c = payable(1)
	if c then ouvrirCaisse(c.id, "pieces") end
end

local function clicCinq()
	local c = payable(5)
	local O = ctx.modules.Ouverture
	if not c or not (O and O.ouvrirLot) then return end
	if not ctx.dansLobby() then
		P.toast("Finish your match first", false)
		return
	end
	occupe = true
	majActions()
	local ok, msg = O.ouvrirLot(c.id, 5, "pieces")
	occupe = false
	if ok then
		if estOuvert then chargerCotes(c.id, true) end
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
	end
	majActions()
end

local function clicRobux()
	local c = C.CAISSE[selection or ""]
	if not c or not robuxVisible(c) or occupe then return end
	local e = cotes[c.id]
	if not (e and e.liste) then
		P.toast("Wait for the odds to load", false)
		return
	end
	local ok, msg = Et.acheter(c.produit)
	if not ok then P.toast(msg or "Not available", false) end
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
-- dégradé rouge / or / vert sapin (cadres de Noël)
local function degradeNoel(parent)
	local d = C.RARETE.LIMITED.degrade
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]), ColorSequenceKeypoint.new(1, d[3]) })
	g.Rotation = 35
	g.Parent = parent
	return g
end

local function construireTuile(c)
	local b = Instance.new("TextButton")
	b.Name = c.id
	b.Text = ""
	b.AutoButtonColor = false
	b.BackgroundTransparency = 1
	b.Size = UDim2.new(0.2, -10, 1, 0)
	b.LayoutOrder = c.ordre
	b.Parent = U.rangee
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(132, math.huge)
	lim.Parent = b
	local ech = Instance.new("UIScale")
	ech.Parent = b
	local carte = panneau(b, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = CARTE, BackgroundTransparency = 0, Active = false })
	local fondImg = S.cadre(carte, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 5), Size = UDim2.new(1, -10, 1, -30),
		BackgroundColor3 = c.couleur, BackgroundTransparency = 0.78 })
	S.arrondi(fondImg, 10)
	local img = visuelCaisse(fondImg, c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1) })
	local ar = Instance.new("UIAspectRatioConstraint")
	ar.Parent = img
	local nom = txt(carte, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.new(1, -8, 0, 20), Text = c.nom,
		TextScaled = true })
	local lt = Instance.new("UITextSizeConstraint")
	lt.MaxTextSize = 13
	lt.Parent = nom
	-- contour : sélection (blanc) ; Noël : rouge / or / vert toujours
	local cadreSel = S.cadre(b, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4 })
	S.arrondi(cadreSel, 16)
	local sel = Instance.new("UIStroke")
	sel.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	sel.Thickness = 3
	sel.Color = BLANC
	sel.Transparency = 1
	sel.Parent = cadreSel
	local noel = c.evenement == "noel"
	if noel then
		sel.Transparency = 0
		sel.Thickness = 2
		degradeNoel(sel)
	end
	if c.x2 then
		badge(carte, "X2", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -4, 0, 4), ZIndex = 3 })
	end
	-- (v4) le prix en pièces, en haut à droite (caché dans les pays où on n'achète pas : voir majTuiles)
	local prix = nil
	if tonumber(c.prix) and not c.gagnable then
		prix = pilule(carte, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -4, 0, 4), Size = UDim2.fromOffset(0, 20), ZIndex = 3 })
		S.marge(prix, 0, 6, 0, 4)
		S.icPiece(prix, 14, { LayoutOrder = 1, ZIndex = 3 })
		txt(prix, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = C.formater(c.prix), TextSize = 12, TextColor3 = PIECE,
			LayoutOrder = 2, ZIndex = 3 }, 1)
	end
	-- caisses gagnées à ouvrir
	local compteur = pilule(carte, { Position = UDim2.fromOffset(4, 4), Size = UDim2.fromOffset(0, 22), ZIndex = 3, Visible = false }, VERT)
	local compteurTexte = txt(compteur, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 14, ZIndex = 3 })
	-- (Style.son("clic") se tait tout seul quand SonsBoutons joue déjà le clic)
	b.Activated:Connect(function()
		son("clic")
		choisir(c.id)
	end)
	local neuf = badge(carte, "NEW", ROUGE, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, -10), ZIndex = 5, Visible = false }) -- (2026-12-31) au-dessus de la tuile : prix et nom restent lisibles
	local tu = { bouton = b, ech = ech, sel = sel, noel = noel, neuf = neuf, compteur = compteur, compteurTexte = compteurTexte, prix = prix, caisse = c }
	tuiles[c.id] = tu
	-- survol (souris) : la vignette se soulève un peu
	b.MouseEnter:Connect(function()
		tu.survol = true
		if not tu.choisi then S.tween(ech, 0.15, { Scale = 1.05 }, Enum.EasingStyle.Back) end
	end)
	b.MouseLeave:Connect(function()
		tu.survol = false
		if not tu.choisi then S.tween(ech, 0.15, { Scale = 1 }) end
	end)
end

local function construireInfos(h)
	-- colonne d'infos en haut à droite du héros (badges, compteurs de Noël)
	local infos = S.cadre(h, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 12), Size = UDim2.fromOffset(240, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1, ZIndex = 3 })
	S.liste(infos, 6, false, Enum.HorizontalAlignment.Right)
	U.tresRare = pilule(infos, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 28), ZIndex = 3 }, ROUGE)
	degradeNoel(U.tresRare)
	U.tresRare.BackgroundColor3 = BLANC
	txt(U.tresRare, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "WINTER 2026", TextSize = 16, ZIndex = 3 }, 2)
	-- (v4) TOP PRIZE : la plus rare de la caisse (touchée : la vitrine si c'est un skin)
	local top = Instance.new("TextButton")
	top.Name = "TopPrize"
	top.Text = ""
	top.AutoButtonColor = false
	top.BorderSizePixel = 0
	top.Size = UDim2.fromOffset(0, S.tactile() and 44 or 34)
	top.AutomaticSize = Enum.AutomaticSize.X
	top.BackgroundColor3 = FOND
	top.BackgroundTransparency = 0.08
	top.LayoutOrder = 2
	top.ZIndex = 3
	top.Visible = false
	top.Parent = infos
	S.arrondi(top, 22)
	U.topTrait = S.contour(top, 2, OR, 0)
	S.marge(top, 0, 12, 0, 12)
	local lt = S.liste(top, 6, true)
	lt.VerticalAlignment = Enum.VerticalAlignment.Center
	txt(top, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "TOP PRIZE", TextSize = 12, TextColor3 = GRIS, LayoutOrder = 1,
		ZIndex = 3 }, 1)
	U.topNom = txt(top, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 17, LayoutOrder = 2, ZIndex = 3 }, 2)
	U.topVoir = S.cadre(top, { Size = UDim2.fromOffset(44, 20), BackgroundColor3 = BLEU, LayoutOrder = 3, ZIndex = 3, Visible = false })
	S.arrondi(U.topVoir, 10)
	txt(U.topVoir, { Size = UDim2.fromScale(1, 1), Text = "VIEW", TextSize = 12, ZIndex = 3 }, 1)
	top.Activated:Connect(function()
		if U.topId and vitrine() then
			son("clic")
			voirSkin(U.topId)
		end
	end)
	U.top = top
	U.possede = pilule(infos, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 28), ZIndex = 3 }, VERT)
	U.possedeTexte = txt(U.possede, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 15, ZIndex = 3 })
	-- « HOLLYQUILL LEFT  87 / 100 »
	U.restants = pilule(infos, { LayoutOrder = 4, Size = UDim2.fromOffset(0, 34), ZIndex = 3 })
	U.restantsLbl = txt(U.restants, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 13, TextColor3 = GRIS,
		LayoutOrder = 1, ZIndex = 3 })
	U.restantsVal = txt(U.restants, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 22, TextColor3 = OR,
		LayoutOrder = 2, ZIndex = 3 }, 2)
	-- « ENDS IN  9D 14H »
	U.fin = pilule(infos, { LayoutOrder = 5, Size = UDim2.fromOffset(0, 30), ZIndex = 3 })
	U.finLbl = txt(U.fin, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 13, TextColor3 = GRIS,
		LayoutOrder = 1, ZIndex = 3 })
	U.finVal = txt(U.fin, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 18, LayoutOrder = 2, ZIndex = 3 })
end

local function construireActions(h)
	local hB = U.hBouton
	local rang = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -40), Size = UDim2.new(1, -20, 0, hB),
		BackgroundTransparency = 1, ZIndex = 3 })
	local l = S.liste(rang, 10, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.rangBoutons = rang
	U.bGratuit = bouton("Vert", rang, "OPEN FREE", { Size = UDim2.fromOffset(220, hB), LayoutOrder = 1, TextSize = 24, ZIndex = 3 })
	U.prix = pilule(rang, { LayoutOrder = 2, Size = UDim2.fromOffset(0, hB - 8), ZIndex = 3 })
	S.icPiece(U.prix, 26, { LayoutOrder = 1, ZIndex = 3 })
	U.prixTexte = txt(U.prix, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 24, TextColor3 = PIECE,
		LayoutOrder = 2, ZIndex = 3 }, 2)
	U.bPieces = bouton("Vert", rang, "OPEN", { Size = UDim2.fromOffset(170, hB), LayoutOrder = 3, TextSize = 24, ZIndex = 3 })
	-- (2026-12-30) OPEN 5, son prix posé sur le bord du haut
	U.caseCinq = S.cadre(rang, { Name = "Cinq", Size = UDim2.fromOffset(150, hB), BackgroundTransparency = 1, LayoutOrder = 4, ZIndex = 3 })
	U.bCinq = bouton("Or", U.caseCinq, "OPEN 5", { Size = UDim2.fromScale(1, 1), TextSize = 24, ZIndex = 3 })
	local pil = pilule(U.caseCinq, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, -8), Size = UDim2.fromOffset(0, 26), ZIndex = 5 })
	pil.BackgroundTransparency = 0
	S.icPiece(pil, 18, { LayoutOrder = 1, ZIndex = 5 })
	U.prixCinq = txt(pil, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 17, TextColor3 = PIECE,
		LayoutOrder = 2, ZIndex = 5 }, 1.5)
	U.bRobux = bouton("Bleu", rang, "R$", { Size = UDim2.fromOffset(120, hB), LayoutOrder = 5, TextSize = 20, ZIndex = 3 })
	-- OPEN ALL (5) : à droite d'OPEN FREE, doré (seulement des caisses déjà possédées)
	U.bTout = bouton("Or", rang, "OPEN ALL", { Size = UDim2.fromOffset(230, hB), LayoutOrder = 2, TextSize = 24, ZIndex = 3, Visible = false })
	U.message = txt(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -6), Size = UDim2.new(1, -24, 0, 32), Text = "", TextSize = 14,
		TextColor3 = GRIS, TextWrapped = true, ZIndex = 3 })
	U.bGratuit.Activated:Connect(clicGratuit)
	U.bPieces.Activated:Connect(clicPieces)
	U.bCinq.Activated:Connect(clicCinq)
	U.bRobux.Activated:Connect(clicRobux)
	U.bTout.Activated:Connect(clicTout)
	-- souris sur un bouton OPEN : la caisse trépigne ; un reflet balaie ces boutons de temps en temps
	for _, b in ipairs({ U.bGratuit, U.bPieces, U.bTout, U.bCinq }) do
		ajouterReflet(b)
		b.MouseEnter:Connect(function() survolOpen = not b:GetAttribute("Desactive") end)
		b.MouseLeave:Connect(function() survolOpen = false end)
	end
end

local function construireHeros(gauche)
	local h = panneau(gauche, { Name = "Heros", Size = UDim2.new(1, 0, 1, -(U.hTuiles + 12)) })
	U.heros = h
	-- cadre de Noël (rouge / or / vert)
	U.cadreNoel = S.cadre(h, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2, Visible = false })
	S.arrondi(U.cadreNoel, 16)
	local tr = Instance.new("UIStroke")
	tr.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	tr.Thickness = 3
	tr.Color = BLANC
	tr.Parent = U.cadreNoel
	degradeNoel(tr)
	-- halo de la couleur de la caisse derrière elle
	local yVis = 76
	local bas = U.hBouton + 48
	local halo = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 0), Size = UDim2.fromScale(0.7, 0.7),
		BackgroundTransparency = 1 })
	halo.Position = UDim2.new(0.5, 0, 0.5, (yVis - bas) / 2)
	local arH = Instance.new("UIAspectRatioConstraint")
	arH.DominantAxis = Enum.DominantAxis.Height
	arH.Parent = halo
	U.cercles = {}
	for i, def in ipairs({ { 1, 0.9 }, { 0.72, 0.86 }, { 0.46, 0.8 } }) do
		local cercle = S.cadre(halo, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(def[1], def[1]),
			BackgroundColor3 = OR, BackgroundTransparency = def[2], ZIndex = 1 + i })
		S.arrondi(cercle, 999)
		table.insert(U.cercles, cercle)
	end
	-- (v4) ombre douce sous la caisse 3D (elle rétrécit quand la caisse saute ; placée par animerHeros)
	U.ombre = S.cadre(h, { Name = "Ombre", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromScale(0.34, 0.045), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 1, ZIndex = 1, Visible = false })
	S.arrondi(U.ombre, 999)
	local gO = Instance.new("UIGradient")
	gO.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.2), NumberSequenceKeypoint.new(0.7, 0.2),
		NumberSequenceKeypoint.new(1, 1) })
	gO.Parent = U.ombre
	U.ombreEch = Instance.new("UIScale")
	U.ombreEch.Parent = U.ombre
	-- la caisse
	U.visuel = S.cadre(h, { Position = UDim2.fromOffset(10, yVis), Size = UDim2.new(1, -20, 1, -(yVis + bas)), BackgroundTransparency = 1, ZIndex = 2 })
	-- effets 2D de la caisse vivante (étoiles d'éclat, paillettes, flocons...) : par-dessus, découpés au héros
	U.fxClip = S.cadre(h, { Name = "EffetsCaisse", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 3 })
	U.fxHeros = S.cadre(U.fxClip, { Position = UDim2.fromOffset(10, yVis), Size = UDim2.new(1, -20, 1, -(yVis + bas)), BackgroundTransparency = 1, ZIndex = 3 })
	fxSc.effets = U.fxHeros
	-- gros « x5 » (caisses de ce type à ouvrir), penché, à droite de la caisse
	U.compte = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 150, 1, -(bas + 36)), Size = UDim2.fromOffset(110, 60),
		BackgroundTransparency = 1, Rotation = -8, ZIndex = 4, Visible = false })
	U.compteEch = Instance.new("UIScale")
	U.compteEch.Parent = U.compte
	U.compteTexte = titre(U.compte, "x2", { Size = UDim2.fromScale(1, 1), TextSize = 50, TextColor3 = OR, ZIndex = 4 })
	-- nom + accroche
	U.nom = titre(h, "", { Position = UDim2.fromOffset(18, 12), Size = UDim2.new(1, -280, 0, 34), TextXAlignment = Enum.TextXAlignment.Left,
		TextScaled = true, ZIndex = 3 })
	local lt = Instance.new("UITextSizeConstraint")
	lt.MaxTextSize = 30
	lt.Parent = U.nom
	U.accroche = txt(h, { Position = UDim2.fromOffset(18, 44), Size = UDim2.new(1, -280, 0, 32), Text = "", TextSize = 14, TextColor3 = GRIS,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextWrapped = true, ZIndex = 3 }, 1)
	construireInfos(h)
	construireActions(h)
end

local function construireCotes(contenu)
	local bloc = panneau(contenu, { Name = "Cotes", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.4, -6, 1, 0) })
	U.cotesTitre = titre(bloc, "ODDS", { Position = UDim2.fromOffset(16, 10), Size = UDim2.new(1, -32, 0, 30), TextSize = 26, TextXAlignment = Enum.TextXAlignment.Left })
	U.cotesSous = txt(bloc, { Position = UDim2.fromOffset(16, 42), Size = UDim2.new(1, -32, 0, 30), Text = "Your chances for each item. They add up to 100%.",
		TextSize = 13, TextColor3 = GRIS, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top }, 1)
	U.liste = S.defilante(bloc, { Position = UDim2.fromOffset(8, 78), Size = UDim2.new(1, -16, 1, -86) })
	S.liste(U.liste, 5)
	S.marge(U.liste, 2, 6, 4, 2)
	U.cotesEtat = txt(bloc, { Position = UDim2.fromOffset(16, 96), Size = UDim2.new(1, -32, 0, 46), Text = "", TextSize = 16, TextColor3 = GRIS,
		TextWrapped = true, Visible = false })
	U.reessayer = bouton("Gris", bloc, "TRY AGAIN", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 150), Size = UDim2.fromOffset(170, U.hBouton) })
	U.reessayer.Visible = false
	U.reessayer.Activated:Connect(function()
		if selection then chargerCotes(selection, true) end
	end)
	-- (v5) le bandeau de la luck, en haut à droite des chances (outils d'Ouverture : le même que pendant l'ouverture)
	local outils = outilsOuverture()
	if outils and type(outils.bandeauLuck) == "function" then
		local ok, B = pcall(outils.bandeauLuck, bloc, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 10), ZIndex = 3 }, 28)
		if ok and type(B) == "table" then U.luck = B end
	end
	-- surlignage quand on arrive par un lien ODDS
	U.eclat = S.cadre(bloc, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 6, Visible = false })
	S.arrondi(U.eclat, 16)
	U.eclatTrait = Instance.new("UIStroke")
	U.eclatTrait.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	U.eclatTrait.Thickness = 4
	U.eclatTrait.Color = OR
	U.eclatTrait.Transparency = 1
	U.eclatTrait.Parent = U.eclat
end

local function construire(contenu)
	local tactile = S.tactile()
	U.hBouton = tactile and 54 or 50
	U.hTuiles = tactile and 96 or 90
	-- gauche : le héros + la rangée des caisses
	local gauche = S.cadre(contenu, { Name = "Gauche", Size = UDim2.new(0.6, -6, 1, 0), BackgroundTransparency = 1 })
	construireHeros(gauche)
	U.rangee = S.cadre(gauche, { Name = "Rangee", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, U.hTuiles),
		BackgroundTransparency = 1 })
	local l = S.liste(U.rangee, 10, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.marge(U.rangee, 4, 4, 4, 4)
	for _, c in ipairs(C.CAISSES) do construireTuile(c) end
	-- droite : les chances
	construireCotes(contenu)
	construit = true
end

---------------------------------------------------------------------------
-- OUVERTURE / FERMETURE DU PANNEAU
---------------------------------------------------------------------------
local function demarrerBoucles()
	if not rendu then
		rendu = RunService.RenderStepped:Connect(function(dt)
			local t = os.clock()
			animerReflets(t)
			if not apercu then return end
			apercu.placer(38 * math.sin(t * 0.55))
			local ok, err = pcall(animerHeros, t, math.min(dt, 0.1))
			if not ok then
				-- une caisse qui casse l'animation : elle reste immobile (pas d'erreur à chaque image)
				warn("[LOBBY] caisse vivante : " .. tostring(err))
				apercu.d3 = nil
			end
		end)
	end
	jeton += 1
	local monJeton = jeton
	task.spawn(function()
		while estOuvert and monJeton == jeton do
			pcall(majFin)
			pcall(majLuck)
			task.wait(1)
		end
	end)
end

local function surOuvrir(args)
	if not construit then return end
	estOuvert = true
	cotes = {} -- chances rechargées à chaque ouverture du panneau
	epoque = Et.global.ep
	args = type(args) == "table" and args or {}
	forcee = (type(args.caisse) == "string" and C.CAISSE[args.caisse]) and args.caisse or nil
	local vis = caissesVisibles()
	if forcee then
		selection = forcee
	elseif not (selection and table.find(vis, selection)) then
		selection = vis[1] or "Starter"
		-- une caisse gagnée à ouvrir ? on la montre d'abord
		for _, id in ipairs(vis) do
			if Et.caisses(id) > 0 then
				selection = id
				break
			end
		end
	end
	luckVue = nil
	pcall(majLuck)
	majVisuel()
	choisir(selection)
	if args.cotes then pulserCotes() end
	demarrerBoucles()
end

local function surFermer()
	estOuvert = false
	forcee = nil
	survolOpen = false
	fxSc.fini = true
	jeton += 1
	if rendu then
		rendu:Disconnect()
		rendu = nil
	end
end

-- OPEN ALL depuis un autre menu (ex. le 10e jour des cadeaux) : jusqu'à 5 caisses possédées de ce type
function M.ouvrirTout(id)
	if C.CAISSE[id or ""] then ouvrirTout(id) end
end

-- appelée par Ouverture quand l'écran d'ouverture se ferme
function M.apresOuverture(id)
	if estOuvert and construit then
		if id and C.CAISSE[id] then chargerCotes(id, true) end
		majTout()
	end
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	P.enregistrer("caisses", {
		titre = "CRATES", icone = "menu_caisses", largeur = 1150, hauteur = 700, couleur = OR,
		construire = function(contenu) construire(contenu) end,
		ouvrir = surOuvrir,
		fermer = surFermer,
	})
	Et.surChange(function()
		if not (construit and estOuvert) then return end
		-- la caisse choisie n'est plus là (fin de l'événement, X2 ouverte) : on passe à la 1re
		local vis = caissesVisibles()
		if selection and not table.find(vis, selection) and vis[1] then
			choisir(vis[1])
		end
		-- (2026-12-31) un couteau vient de sortir : toutes les chances sont redemandées
		if epoque ~= Et.global.ep then
			epoque = Et.global.ep
			cotes = {}
			if selection then chargerCotes(selection, true) end
		end
		-- les HOLLYQUILL viennent de s'épuiser : les chances de Noël changent
		local restants = infoNoel()
		if restants ~= dernierRestants then
			local avant = dernierRestants
			dernierRestants = restants
			if avant ~= nil and restants == 0 and avant > 0 then
				chargerCotes("Noel", true)
				if C.CAISSE.NoelX2 then chargerCotes("NoelX2", true) end
			end
		end
		pcall(majLuck)
		majTout()
	end)
	-- (v5) événement « luck » du serveur (achat, fin, admin) : chances redemandées ; à la fin, un petit message
	Et.surEvt("luck", function(t)
		if type(t) ~= "table" then return end
		if t.raison == "fin" and ctx.dansLobby() then P.toast("Your luck has ended", true) end
		cotes = {}
		luckVue = nil
		if construit and estOuvert and selection then chargerCotes(selection, true) end
		pcall(majLuck)
	end)
end

return M
