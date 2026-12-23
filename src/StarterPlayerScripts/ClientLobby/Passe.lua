--[[
	SIX SHOTS — LOBBY : PASSE DE COMBAT (ModuleScript, enfant du LocalScript ClientLobby)
	v2 du 2026-12-12 (mission LOBBY v2, lot UI-B) : DA d'Arène, « juste milieu ». Contrats : docs/lobby/CONTRAT_UI.md,
	docs/lobby_v2/CONTRAT_UI_V2.md. Compte rendu : docs/lobby_v2/UI_B.md.
	Panneau « passe » (BATTLE PASS) :
	  - en haut, la progression : le palier en gros, SEASON 1 (+ PREMIUM), la barre d'XP, deux chiffres qui rassurent
	    (« 1,016 » XP TO NEXT TIER, « +150 » XP PER MATCH, partie type d'après C.ECO : le passe est plus lent depuis la v2), la ligne DOUBLE XP
	    (bj), et CLAIM ALL ;
	  - la frise des 50 paliers (s'ouvre centrée sur le palier actuel) : piste PREMIUM en haut (bande dorée), piste
	    GRATUITE en bas, trait de progression et ronds numérotés au milieu. Cartes S.carteObjet ; états : verrouillé,
	    à réclamer (anneau vert qui pulse), réclamé. Clic : réclamer ; une caisse pas réclamable -> ses chances ;
	  - à droite, FIXE (visible quel que soit le défilement) : la grande carte OBJECTIF = le palier 50 premium,
	    le WYRMFIRE (C.PASSE.OBJECTIF) qui tourne, « TIER 50 », « PREMIUM », « ONLY IN THE BATTLE PASS ». Un clic dessus
	    fait défiler la frise jusqu'au 50. En bas de cette carte, discret : GET PREMIUM (+ PREMIUM + 10 TIERS dessous,
	    plus petit) si pas premium, sinon +1 TIER / +10 TIERS, CLAIM au palier 50, CLAIMED ensuite ;
	  - hors panneau : bandeau « TIER 13 UNLOCKED - claim your reward! » à chaque palier (Et.surEvt « palier »), gardé
	    pour le retour au lobby si on était en match ; petit message du bonus du palier 50.
	Les achats aléatoires (+1 / +10 TIERS, PREMIUM + 10 TIERS : il y a des caisses dans les paliers) passent par la
	fiche d'achat de la boutique (ctx.modules.Boutique.ficheAchat : contenu + chances AVANT le bouton BUY).
	2026-12-12 (LOBBY v4, agent MENUS) : un clic sur un SKIN de la frise (pas à réclamer) ou sur la carte OBJECTIF ouvre
	sa VITRINE (S.vitrine -> ctx.modules.Vitrine.ouvrir(id, { arme, retour = "passe" }) ; sans module : comme avant) ;
	boutons sur une seule ligne (S.uneLigne) ; le bonus DOUBLE XP suit SEASON 1. Le contenu des paliers est lu dans
	C.PASSE (ménage des skins : rien en dur ici).
]]

local RunService = game:GetService("RunService")

local M = {}

local C, S, Et, P, ctx
local U = {}
local colonnes = {}      -- [n] = colonne du palier n
local construit = false
local occupe = false
local connAnim = nil
local palierEnAttente = nil
local OBJ = { piste = "P", palier = 50, id = "Wyrmfire" } -- remplacé par C.PASSE.OBJECTIF à l'init
local tourneObj = { angle = 20, etat = nil }
local COL_L, COL_E, PAD = 118, 10, 10                     -- largeur d'une colonne, écart, marge de la frise
local H_ROND = 40                                         -- hauteur de la bande du milieu (ronds numérotés)
local L_OBJ = 270                                         -- largeur de la carte OBJECTIF
local L_ETIQ = 78                                         -- largeur de la colonne PREMIUM / FREE
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local BLEU = Color3.fromRGB(60, 140, 255)
local VERT = Color3.fromRGB(110, 215, 45)
local GRIS = Color3.fromRGB(170, 180, 204)

local rafraichir, centrer -- (déclarées plus bas)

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
	-- (LOBBY v4) et reste sur UNE ligne (avant : « TOUT RÉCUPÉRER / (2) », « PASSER PREMIUM R$ / 399 »)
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

local function etiquette(parent, txt, couleur, props)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = couleur, ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 1.5, encre(), 0)
	S.marge(f, 0, 9, 0, 9)
	local t = texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = txt, TextSize = 13, ZIndex = f.ZIndex + 1 }, 1.2)
	return f, t
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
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

-- « 150 COINS + FRONTIER » (pour un message court)
local function resumeTexte(lignes)
	local morceaux = {}
	for _, l in ipairs(lignes) do
		if type(l) == "table" then
			if l.t == "objet" then
				local o = C.OBJET[l.id]
				local t = o and string.upper(o.nom) or tostring(l.id)
				-- (2026-12-19) doublon gardé (échanges) : pas de pièces
				if l.doublon and l.garde then
					t = t .. " (duplicate)"
				elseif l.doublon then
					t = t .. " (duplicate: +" .. C.formater(l.pieces or 0) .. " COINS)"
				end
				table.insert(morceaux, t)
			elseif l.t == "pieces" or l.t == "xp" or l.t == "caisse" then
				table.insert(morceaux, C.texteRecompense(l))
			end
		end
	end
	return table.concat(morceaux, " + ")
end

-- XP d'une partie « normale » (fin de partie + quelques kills), arrondie à 10 : pour rassurer sur la vitesse du passe
local function xpParMatch()
	local e = C.ECO or {}
	local base = (tonumber(e.XP_FIN) or 50) + (tonumber(e.XP_KILL) or 10) * 6 + (tonumber(e.XP_TETE) or 5) * 2
	return math.floor(base / 10 + 0.5) * 10
end

-- (LOBBY v4) le skin d'une récompense (ou d'un lot) et son genre, sinon nil : un clic dessus ouvre sa vitrine
local function skinDe(r)
	if type(r) ~= "table" then return nil end
	if r.t == "objet" and C.OBJET[r.id or ""] then return r.id, r.genre end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if type(x) == "table" and x.t == "objet" and C.OBJET[x.id or ""] then return x.id, x.genre end
		end
	end
	return nil
end

-- ce que montre la carte (S.carteObjet) d'une récompense : id d'objet, { t = "caisse" | "pieces" | "xp" }
local function idCarte(r)
	if type(r) ~= "table" then return { t = "pieces", n = 0 } end
	if r.t == "objet" then return r.id end
	if r.t == "caisse" then return { t = "caisse", id = r.id } end
	if r.t == "pieces" then return { t = "pieces", n = tonumber(r.n) or 0 } end
	if r.t == "xp" then return { t = "xp", n = tonumber(r.n) or 0 } end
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
		return idCarte(principal or liste[1])
	end
	return { t = "pieces", n = 0 }
end

-- pièces « en plus » d'un lot (ex. palier 50 gratuit : LEGEND VAULT + 500 pièces), sinon 0
local function piecesEnPlus(r)
	if type(r) ~= "table" or r.t ~= "lot" then return 0 end
	local n = 0
	for _, x in ipairs(r.liste or {}) do
		if x.t == "pieces" then n += tonumber(x.n) or 0 end
	end
	return n
end

---------------------------------------------------------------------------
-- CARTE DE SECOURS (si Style n'a pas S.carteObjet)
---------------------------------------------------------------------------
local function iconeSecours(parent, id)
	if type(id) == "table" then
		if id.t == "caisse" then
			local cai = C.CAISSE[id.id]
			local img = S.img("caisse_" .. tostring((cai and cai.base) or id.id))
			if img then
				S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) })
			else
				local f = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.8, 0.6),
					BackgroundColor3 = cai and cai.couleur or GRIS })
				S.arrondi(f, 8)
			end
		elseif id.t == "pieces" then
			local img = S.img("pieces_2") or S.img("piece")
			if img then S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) }) end
		elseif id.t == "xp" then
			local t = titre(parent, "XP", { Size = UDim2.fromScale(1, 1), TextScaled = true, TextColor3 = Color3.fromRGB(56, 204, 255) })
			tailleMax(t, 40, 10)
		end
		return
	end
	local o = C.OBJET[id]
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = parent
	S.apercuArme(vp, (o and o.type == "couteau") and "Knife" or "Sheriff", id)
end

local function carteSecours(parent, id, props)
	local f = panneau(parent, { Size = props.Size, Position = props.Position })
	local zone = S.cadre(f, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -34), BackgroundTransparency = 1 })
	iconeSecours(zone, id)
	local nomTxt
	if type(id) == "table" then
		if id.t == "caisse" then
			local cai = C.CAISSE[id.id]
			nomTxt = cai and cai.nom or tostring(id.id)
		elseif id.t == "xp" then
			nomTxt = "+" .. C.formater(id.n or 0) .. " XP"
		else
			nomTxt = C.formater(id.n or 0) .. " COINS"
		end
	else
		local o = C.OBJET[id]
		nomTxt = o and string.upper(o.nom) or tostring(id)
	end
	local n = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 6, 1, -6), Size = UDim2.new(1, -12, 0, 22), Text = nomTxt, TextScaled = true })
	tailleMax(n, 15, 7)
	local voile = S.cadre(f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 0.5, Visible = false, ZIndex = 6 })
	S.arrondi(voile, 16)
	local b = S.bouton(f, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 7 })
	b.Activated:Connect(function()
		if props.surClic then props.surClic() end
	end)
	local api = { cadre = f }
	function api.maj(p)
		if type(p) ~= "table" or p.etat == nil then return end
		voile.Visible = p.etat == "verrouille" or p.etat == "reclame"
		voile.BackgroundTransparency = p.etat == "reclame" and 0.35 or 0.5
	end
	if props.etat then api.maj({ etat = props.etat }) end
	return api
end

local function carteStandard(parent, id, props)
	if S.carteObjet then return S.carteObjet(parent, id, props) end
	return carteSecours(parent, id, props)
end

---------------------------------------------------------------------------
-- MESSAGES (gains, bandeau du palier)
---------------------------------------------------------------------------
-- montre ce qu'on vient de réclamer : grand écran de la boutique pour un objet / une caisse / plusieurs gains,
-- sinon un message court
local function montrerGains(lignes, titreEcran, force)
	lignes = type(lignes) == "table" and lignes or {}
	if #lignes == 0 then return end
	local gros = force == true or #lignes > 1
	for _, l in ipairs(lignes) do
		if type(l) == "table" and (l.t == "objet" or l.t == "caisse") then gros = true end
	end
	local B = ctx.modules.Boutique
	if gros and B and B.ecranGains then
		B.ecranGains(titreEcran, nil, lignes)
	else
		P.toast("YOU GOT: " .. resumeTexte(lignes), true)
	end
end

-- petit « +150 COINS » qui monte au-dessus de la case réclamée
local function flotter(c, lignes)
	local t = texte(c.colonne, { AnchorPoint = Vector2.new(0.5, 0.5), Position = c.piste == "P" and UDim2.fromScale(0.5, 0.2) or UDim2.fromScale(0.5, 0.75),
		Size = UDim2.new(1, 24, 0, 24), Text = resumeTexte(type(lignes) == "table" and lignes or {}), TextScaled = true, TextColor3 = OR, ZIndex = 40 }, 2)
	tailleMax(t, 18, 9)
	local tr = t:FindFirstChildOfClass("UIStroke")
	local haut = c.piste == "P" and 0.02 or 0.55
	S.tween(t, 0.9, { Position = UDim2.fromScale(0.5, haut), TextTransparency = 1 })
	if tr then S.tween(tr, 0.9, { Transparency = 1 }) end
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
	b.Size = UDim2.fromOffset(560, 58)
	b.BackgroundColor3 = Color3.fromRGB(26, 30, 44)
	b.BackgroundTransparency = 0.08
	b.BorderSizePixel = 0
	b.ZIndex = 83
	b.Parent = ctx.gui
	U.bandeau = b
	rond(b)
	S.contour(b, 3, OR, 0)
	local t = titre(b, "TIER " .. tostring(niv) .. " UNLOCKED - claim your reward!", { Position = UDim2.fromOffset(22, 0), Size = UDim2.new(1, -44, 1, 0),
		TextScaled = true, ZIndex = 84 })
	tailleMax(t, 24, 12)
	S.son("Palier")
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, 120) }, Enum.EasingStyle.Back)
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

-- (2026-12-23) pas encore gagné = « avenir » : en pleine lumière (avant « verrouille » : les skins, les plus belles
-- récompenses, étaient grisés alors que les pièces brillaient)
local ETAT_CARTE = { fait = "reclame", verrou = "avenir", premium = "avenir", reclamer = "areclamer" }
-- clé de ce que montre une carte (idCarte renvoie une table neuve à chaque appel pour les pièces, l'XP et les caisses)
local function cleCarte(x)
	if type(x) ~= "table" then return tostring(x) end
	return tostring(x.t) .. ":" .. tostring(x.id) .. ":" .. tostring(x.n)
end
-- un skin qu'on ne trouve QUE dans le passe (pas les 5 Sheriffs de départ) : petite ligne « PASS ONLY » sous son nom
local function marquePasse(id)
	local o = type(id) == "string" and C.OBJET[id] or nil
	return o and o.source == "passe" and not C.estStarter(id) and "PASS ONLY" or false
end

-- (2026-12-23) cliquer vite : chaque case a SA demande ; un double clic sur la même case ne compte qu'une fois
local casesEnRoute = {}
local function reclamer(c)
	local cle = c.piste .. c.n
	if casesEnRoute[cle] then return end
	casesEnRoute[cle] = true
	local ok, res = Et.action("Reclamer", c.piste, c.n)
	casesEnRoute[cle] = nil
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
		return
	end
	-- (LOBBY v4) un skin (même verrouillé ou déjà réclamé) : sa VITRINE (en grand, ses animations, ses sons) ; en la
	-- fermant on revient au passe
	local idS, genre = skinDe(c.r)
	if idS and S.vitrine and S.vitrine(ctx, idS, "passe", genre) then return end
	-- une caisse : on montre ce qu'il y a dedans (ses chances)
	local idC = caisseDe(c.r)
	if idC then
		ctx.ouvrir("caisses", { caisse = idC, cotes = true })
		return
	end
	if e == "verrou" then
		P.toast("Reach tier " .. c.n .. " to unlock this reward", false)
	elseif e == "premium" then
		P.toast("Get the Premium Pass to unlock this reward", false)
	else
		P.toast("Already claimed", true)
	end
end

local function construireCase(col, n, piste)
	local r = C.recompensePasse and C.recompensePasse(piste, n, Et.etat.st) or (piste == "P" and C.PASSE.PREMIUM or C.PASSE.GRATUIT)[n]
	local c = { n = n, piste = piste, r = r, idAffiche = cleCarte(idCarte(r)), etat = nil, etatCarte = nil, colonne = col.cadre }
	local hCase = UDim2.new(1, 0, 0.5, -(H_ROND / 2 + 8))
	local pos = piste == "P" and UDim2.fromOffset(0, 4) or UDim2.new(0, 0, 0.5, H_ROND / 2 + 4)
	c.carte = carteStandard(col.cadre, idCarte(r), { Size = hCase, Position = pos, etat = "avenir", marque = marquePasse(idCarte(r)),
		surClic = function() clicCase(c) end })
	c.etatCarte = "avenir"
	c.cadre = c.carte.cadre
	-- pièces en plus d'un lot (petite pastille dorée, haut gauche : le haut droit est pris par le cadenas)
	local plus = piecesEnPlus(r)
	if plus > 0 then
		etiquette(c.cadre, "+" .. C.formater(plus), OR, { Position = UDim2.fromOffset(5, 5), ZIndex = 30 })
	end
	-- (à réclamer : la carte standard pulse toute seule, état « areclamer »)
	-- l'OBJECTIF (palier 50 premium : le WYRMFIRE) : anneau doré permanent
	if piste == OBJ.piste and n == OBJ.palier then
		local a = S.cadre(c.cadre, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 28 })
		S.arrondi(a, 14)
		S.contour(a, 4, OR, 0)
		c.estObjectif = true
	end
	return c
end

local function majCase(c, niv, prem)
	if C.recompensePasse then
		local r = C.recompensePasse(c.piste, c.n, Et.etat.st)
		local nvId = idCarte(r)
		if cleCarte(nvId) ~= c.idAffiche then
			c.r = r
			c.idAffiche = cleCarte(nvId)
			if c.carte.maj then c.carte.maj({ id = nvId, etat = c.etatCarte }) end
		end
	end
	local e = etatCase(c.n, c.piste, niv, prem)
	c.etat = e
	local ec = ETAT_CARTE[e]
	if c.etatCarte ~= ec then
		c.etatCarte = ec
		if c.carte.maj then c.carte.maj({ etat = ec }) end
	end
end

local function xColonne(n) return PAD + (n - 1) * (COL_L + COL_E) end

local function construireColonne(n)
	local col = { n = n }
	local f = S.cadre(U.defile, { Position = UDim2.fromOffset(xColonne(n), 0), Size = UDim2.new(0, COL_L, 1, 0), BackgroundTransparency = 1, ZIndex = 3 })
	col.cadre = f
	-- surbrillance du palier actuel (derrière les cartes)
	col.surbrillance = S.cadre(f, { Position = UDim2.fromOffset(-4, -2), Size = UDim2.new(1, 8, 1, 4), BackgroundColor3 = BLANC, BackgroundTransparency = 0.88,
		Visible = false })
	S.arrondi(col.surbrillance, 16)
	-- rond du numéro (sur le trait de progression)
	col.rond = rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(34, 34),
		BackgroundColor3 = Color3.fromRGB(40, 46, 66), ZIndex = 5 }))
	col.rondTrait = S.contour(col.rond, 2.5, encre(), 0)
	col.num = texte(col.rond, { Size = UDim2.fromScale(1, 1), Text = tostring(n), TextScaled = true, ZIndex = 6 }, 1.2)
	tailleMax(col.num, 17, 8)
	col.P = construireCase(col, n, "P")
	col.F = construireCase(col, n, "F")
	return col
end

local function majColonne(col, niv, prem)
	local n = col.n
	local atteint = n <= niv
	local actuel = n == niv
	col.surbrillance.Visible = actuel
	col.rond.BackgroundColor3 = atteint and OR or Color3.fromRGB(40, 46, 66)
	col.rond.Size = actuel and UDim2.fromOffset(42, 42) or UDim2.fromOffset(34, 34)
	col.rondTrait.Color = actuel and BLANC or encre()
	col.rondTrait.Thickness = actuel and 3 or 2.5
	col.num.TextColor3 = atteint and BLANC or GRIS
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

local function largeurFrise()
	return PAD * 2 + C.PASSE.PALIERS_MAX * COL_L + (C.PASSE.PALIERS_MAX - 1) * COL_E
end

local function viserX(x, anime)
	local k = unite()
	local fen = U.defile.AbsoluteWindowSize.X / k
	x = math.clamp(x, 0, math.max(0, largeurFrise() - fen))
	if anime then
		S.tween(U.defile, 0.35, { CanvasPosition = Vector2.new(x, 0) })
	else
		U.defile.CanvasPosition = Vector2.new(x, 0)
	end
end

centrer = function(n, anime)
	local k = unite()
	local fen = U.defile.AbsoluteWindowSize.X / k
	viserX(xColonne(n) + COL_L / 2 - fen / 2, anime)
end

local function defiler(nb)
	viserX(U.defile.CanvasPosition.X + nb * (COL_L + COL_E), true)
end

---------------------------------------------------------------------------
-- CONSTRUCTION : PROGRESSION (en haut)
---------------------------------------------------------------------------
-- un chiffre + son petit nom dessous (« 1,016 » / « XP TO NEXT TIER »)
local function chiffre(parent, ordre, nom, couleur)
	local f = S.cadre(parent, { LayoutOrder = ordre, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local v = texte(f, { Size = UDim2.new(0, 0, 0.6, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 18, TextColor3 = couleur or BLANC,
		TextXAlignment = Enum.TextXAlignment.Left }, 1.5)
	local l = texte(f, { Position = UDim2.fromScale(0, 0.6), Size = UDim2.new(0, 0, 0.4, 0), AutomaticSize = Enum.AutomaticSize.X, Text = nom, TextSize = 13,
		TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left }, 1)
	return f, v, l
end

local function construireEntete(contenu)
	local hB = hBouton()
	local h = 88
	U.hEntete = h
	local e = S.cadre(contenu, { Size = UDim2.new(1, 0, 0, h), BackgroundTransparency = 1 })
	-- palier (gros chiffre)
	local badge = panneau(e, { Size = UDim2.fromOffset(h, h) })
	texte(badge, { Position = UDim2.fromOffset(0, 8), Size = UDim2.new(1, 0, 0, 16), Text = "TIER", TextSize = 15, TextColor3 = GRIS }, 1)
	U.badgeNum = titre(badge, "1", { Position = UDim2.fromOffset(6, 24), Size = UDim2.new(1, -12, 1, -30), TextScaled = true, TextColor3 = OR })
	tailleMax(U.badgeNum, 56, 18)
	-- droite : CLAIM ALL
	local lD = S.tactile() and 210 or 230
	U.reclamerTout, U.sReclamerTout = boutonDans("Vert", e, "CLAIM ALL", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 0, 0.5, 0),
		Size = UDim2.fromOffset(lD, hB + 10) }, 22)
	U.reclamerTout.Activated:Connect(function()
		if occupe then return end
		if Et.aReclamer() <= 0 then
			P.toast("Nothing to claim right now. Play to reach the next tier!", false)
			return
		end
		occupe = true
		desactiver(U.reclamerTout, true, "...")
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
	-- milieu : saison (+ PREMIUM, DOUBLE XP), barre d'XP, deux chiffres qui rassurent
	local mil = S.cadre(e, { Position = UDim2.fromOffset(h + 18, 0), Size = UDim2.new(1, -(h + 18 + lD + 18), 1, 0), BackgroundTransparency = 1 })
	local ligne = S.cadre(mil, { Size = UDim2.new(1, 0, 0, 22), BackgroundTransparency = 1 })
	local ll = S.liste(ligne, 8, true)
	ll.VerticalAlignment = Enum.VerticalAlignment.Center
	texte(ligne, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, Text = C.PASSE.NOM, TextSize = 18, TextColor3 = OR })
	U.pastillePrem = etiquette(ligne, "PREMIUM", OR, { LayoutOrder = 2, Visible = false, ZIndex = 2 })
	-- (LOBBY v4) le bonus DOUBLE XP suit SEASON 1 sur la même ligne, à sa taille (avant : coincé à droite, en
	-- rétrécissant, par-dessus la saison quand la phrase traduite est longue)
	U.bonusJour = texte(ligne, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 15,
		TextColor3 = Color3.fromRGB(56, 204, 255) })
	local fond = S.cadre(mil, { Position = UDim2.fromOffset(0, 26), Size = UDim2.new(1, 0, 0, 24), BackgroundColor3 = Color3.fromRGB(14, 16, 26), BackgroundTransparency = 0.2 })
	rond(fond)
	U.xpBarre = S.cadre(fond, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = BLANC })
	rond(U.xpBarre)
	U.xpDegrade = Instance.new("UIGradient")
	U.xpDegrade.Rotation = 90
	U.xpDegrade.Color = ColorSequence.new(Color3.fromRGB(255, 220, 90), Color3.fromRGB(240, 160, 20))
	U.xpDegrade.Parent = U.xpBarre
	U.xpTexte = texte(fond, { Size = UDim2.fromScale(1, 1), Text = "", TextScaled = true, ZIndex = 2 }, 1.5)
	tailleMax(U.xpTexte, 15, 8)
	local chiffres = S.cadre(mil, { Position = UDim2.fromOffset(2, 56), Size = UDim2.new(1, -2, 1, -56), BackgroundTransparency = 1 })
	S.liste(chiffres, 26, true)
	U.cReste, U.vReste = chiffre(chiffres, 1, "XP TO NEXT TIER", BLANC)
	U.cMatch, U.vMatch = chiffre(chiffres, 2, "XP PER MATCH", VERT)
end

---------------------------------------------------------------------------
-- CONSTRUCTION : LA FRISE (milieu) ET L'OBJECTIF (droite)
---------------------------------------------------------------------------
local function construireFrise(zone)
	local hB = hBouton()
	-- étiquettes PREMIUM / FREE + flèches
	local lab = S.cadre(zone, { Size = UDim2.new(0, L_ETIQ, 1, 0), BackgroundTransparency = 1 })
	U.etiqPrem = etiquette(lab, "PREMIUM", OR, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.25), ZIndex = 2 })
	etiquette(lab, "FREE", Color3.fromRGB(70, 80, 108), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.75), ZIndex = 2 })
	local fl = S.cadre(lab, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(L_ETIQ - 4, hB - 4), BackgroundTransparency = 1 })
	local gauche = boutonDans("Gris", fl, "<", { Size = UDim2.new(0.5, -3, 1, 0) }, 22)
	local droite = boutonDans("Gris", fl, ">", { Position = UDim2.new(0.5, 3, 0, 0), Size = UDim2.new(0.5, -3, 1, 0) }, 22)
	gauche.Activated:Connect(function() defiler(-5) end)
	droite.Activated:Connect(function() defiler(5) end)
	-- frise qui défile (horizontale) ; disposition à la main (bandes et trait continus derrière les colonnes)
	local ep = S.tactile() and 0 or 6
	U.defile = S.defilante(zone, { Position = UDim2.fromOffset(L_ETIQ + 4, 0), Size = UDim2.new(1, -(L_ETIQ + 4 + L_OBJ + 14), 1, 0) }, true)
	U.defile.AutomaticCanvasSize = Enum.AutomaticSize.None
	U.defile.CanvasSize = UDim2.new(0, largeurFrise(), 1, -ep)
	U.defile.ScrollBarThickness = ep
	-- bande dorée de la piste PREMIUM (en haut) et bande de la piste FREE (en bas)
	local bandeP = S.cadre(U.defile, { Position = UDim2.fromOffset(2, 0), Size = UDim2.new(1, -4, 0.5, -(H_ROND / 2)), BackgroundColor3 = OR, BackgroundTransparency = 0.82, ZIndex = 1 })
	S.arrondi(bandeP, 16)
	local bandeF = S.cadre(U.defile, { Position = UDim2.new(0, 2, 0.5, H_ROND / 2), Size = UDim2.new(1, -4, 0.5, -(H_ROND / 2)), BackgroundColor3 = Color3.fromRGB(40, 46, 66),
		BackgroundTransparency = 0.45, ZIndex = 1 })
	S.arrondi(bandeF, 16)
	-- trait de progression (plein jusqu'au palier actuel)
	local trait = S.cadre(U.defile, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, PAD + COL_L / 2, 0.5, 0),
		Size = UDim2.new(0, largeurFrise() - 2 * PAD - COL_L, 0, 8), BackgroundColor3 = Color3.fromRGB(14, 16, 26), BackgroundTransparency = 0.2, ZIndex = 2 })
	rond(trait)
	U.traitPlein = S.cadre(trait, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = OR, ZIndex = 2 })
	rond(U.traitPlein)
	U.traitLong = largeurFrise() - 2 * PAD - COL_L
	for n = 1, C.PASSE.PALIERS_MAX do
		colonnes[n] = construireColonne(n)
	end
end

-- la grande carte OBJECTIF : le palier 50 premium (WYRMFIRE), toujours visible à droite
local function construireObjectif(zone)
	local hB = hBouton()
	local o = C.OBJET[OBJ.id]
	-- cadre doré (dégradé) + panneau sombre dedans
	local bord = S.cadre(zone, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, L_OBJ, 1, 0), BackgroundColor3 = BLANC })
	S.arrondi(bord, 18)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 226, 110)), ColorSequenceKeypoint.new(0.5, OR),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(230, 120, 30)) })
	g.Parent = bord
	U.objectif = bord
	local c = panneau(bord, { Position = UDim2.fromOffset(3, 3), Size = UDim2.new(1, -6, 1, -6) })
	c.BackgroundTransparency = 0
	-- clic n'importe où sur la carte (hors boutons) : (LOBBY v4) la VITRINE du WYRMFIRE si elle existe (ses animations,
	-- ses sons : c'est ce qui donne envie), sinon la frise va au palier 50
	local clic = S.bouton(c, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", AutoButtonColor = false })
	clic.Activated:Connect(function()
		S.son("clic")
		if S.vitrine and S.vitrine(ctx, OBJ.id, "passe") then return end
		centrer(OBJ.palier, true)
		local col = colonnes[OBJ.palier]
		local case = col and col[OBJ.piste]
		if case then
			-- petit flash sur la carte de l'objectif
			local f = S.cadre(case.cadre, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 0.3, ZIndex = 35 })
			S.arrondi(f, 14)
			S.tween(f, 0.7, { BackgroundTransparency = 1 })
			task.delay(0.75, function() f:Destroy() end)
		end
	end)
	-- halo de la rareté MYTHIC derrière l'arme
	local r = C.RARETE[o and o.rarete or "MYTHIC"] or C.RARETES[1]
	local halo = rond(S.cadre(c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.9, 0.9),
		SizeConstraint = Enum.SizeConstraint.RelativeXX, BackgroundColor3 = r.couleur, BackgroundTransparency = 0.78 }))
	local gh = Instance.new("UIGradient")
	gh.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	gh.Rotation = 90
	gh.Parent = halo
	-- haut : TIER 50 + PREMIUM
	local t50 = titre(c, "TIER " .. tostring(OBJ.palier), { Position = UDim2.fromOffset(14, 10), Size = UDim2.new(1, -28, 0, 34), TextScaled = true,
		TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(t50, 32, 12)
	etiquette(c, "PREMIUM", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 16), ZIndex = 5 })
	-- bas (du bas vers le haut) : les boutons (1 rangée, 2 si l'offre PREMIUM + 10 TIERS est proposée), ONLY IN THE
	-- BATTLE PASS, nom + rareté ; l'arme prend le reste (U.objPlacer refait la mise en page quand le nombre de rangées change)
	local hR = hB + 4
	U.objBoutons = S.cadre(c, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -24, 0, hR), BackgroundTransparency = 1 })
	local seul = texte(c, { AnchorPoint = Vector2.new(0.5, 1), Size = UDim2.new(1, -24, 0, 20), Text = "ONLY IN THE BATTLE PASS", TextScaled = true,
		TextColor3 = Color3.fromRGB(255, 226, 120) }, 1.2)
	tailleMax(seul, 16, 8)
	local ligne = S.cadre(c, { AnchorPoint = Vector2.new(0.5, 1), Size = UDim2.new(1, -24, 0, 22), BackgroundTransparency = 1 })
	local ll = S.liste(ligne, 8, true, Enum.HorizontalAlignment.Center)
	ll.VerticalAlignment = Enum.VerticalAlignment.Center
	S.pastilleRarete(ligne, r.id, { LayoutOrder = 1 })
	U.objPossede = etiquette(ligne, "OWNED", VERT, { LayoutOrder = 2, Visible = false, ZIndex = 2 })
	local nom = titre(c, o and string.upper(o.nom) or string.upper(tostring(OBJ.id)), { AnchorPoint = Vector2.new(0.5, 1), Size = UDim2.new(1, -24, 0, 36),
		TextScaled = true })
	tailleMax(nom, 34, 12)
	local vp = Instance.new("ViewportFrame")
	vp.Position = UDim2.fromOffset(6, 46)
	vp.BackgroundTransparency = 1
	vp.Parent = c
	tourneObj.etat = S.apercuArme(vp, "Sheriff", OBJ.id, { recul = 1.0, angle = tourneObj.angle })
	-- (LOBBY v4) « PREVIEW » sur l'arme quand la vitrine existe : on comprend qu'un clic la montre en grand
	local V = ctx.modules and ctx.modules.Vitrine
	if type(V) == "table" and type(V.ouvrir) == "function" then
		etiquette(c, "PREVIEW", BLEU, { Position = UDim2.fromOffset(14, 50), ZIndex = 6 })
	end
	local sec = nil
	if not tourneObj.etat then
		sec = titre(c, o and string.upper(o.nom) or "?", { Position = vp.Position, TextScaled = true, TextColor3 = r.couleur })
		tailleMax(sec, 30, 10)
	end
	-- (2026-12-12, LOBBY v4, pilote) petit téléphone (carte de moins de 340 px de haut) : mode COMPACT, sinon l'arme
	-- n'a plus que ~30 px (vu sur un écran 800x360) -> on cache « ONLY IN THE BATTLE PASS » et l'arme monte sous TIER 50
	function U.objPlacer(nb)
		nb = nb or U.objNb or 1
		local hCarte = c.AbsoluteSize.Y
		local compact = hCarte > 0 and hCarte < 340
		local hBoutons = (nb == 2) and (hR + 6 + hB - 6) or hR
		U.objBoutons.Size = UDim2.new(1, -24, 0, hBoutons)
		local y = 12 + hBoutons + 8
		seul.Visible = not compact
		seul.Position = UDim2.new(0.5, 0, 1, -y)
		if not compact then y += 24 end
		ligne.Position = UDim2.new(0.5, 0, 1, -y)
		y += 26
		nom.Position = UDim2.new(0.5, 0, 1, -y)
		y += 38
		local haut = compact and 34 or 46
		vp.Position = UDim2.fromOffset(6, haut)
		vp.Size = UDim2.new(1, -12, 1, -(haut + y))
		if sec then sec.Position = vp.Position sec.Size = vp.Size end
	end
	U.objNb = 1
	U.objPlacer(1)
	c:GetPropertyChangedSignal("AbsoluteSize"):Connect(function() U.objPlacer(U.objNb) end)
	-- boutons de la carte : GET PREMIUM (+ PREMIUM + 10 TIERS dessous, plus petit), ou +1 TIER / +10 TIERS, ou CLAIM,
	-- ou CLAIMED (tailles en pixels : la 1re rangée garde sa place quand la 2e apparaît)
	local plein = { Size = UDim2.new(1, 0, 0, hR) }
	U.oPrem, U.sPrem = boutonDans("Or", U.objBoutons, "GET PREMIUM", plein, 18)
	U.oPremPlus, U.sPremPlus = boutonDans("Bleu", U.objBoutons, "PREMIUM + 10 TIERS", { Position = UDim2.fromOffset(0, hR + 6), Size = UDim2.new(1, 0, 0, hB - 6) }, 15)
	U.oP1, U.sP1 = boutonDans("Bleu", U.objBoutons, "+1 TIER", { Size = UDim2.new(0.5, -4, 0, hR) }, 16)
	U.oP10, U.sP10 = boutonDans("Bleu", U.objBoutons, "+10 TIERS", { Position = UDim2.new(0.5, 4, 0, 0), Size = UDim2.new(0.5, -4, 0, hR) }, 16)
	U.oClaim, U.sClaim = boutonDans("Vert", U.objBoutons, "CLAIM", plein, 20)
	U.oFait, U.sFait = boutonDans("Gris", U.objBoutons, "CLAIMED", plein, 18)
	U.hR = hR
	desactiver(U.oFait, true, "CLAIMED")
	U.oPrem.Activated:Connect(function() acheterDirect("PASS_PREMIUM") end)
	U.oPremPlus.Activated:Connect(function() acheterAvecFiche("PASS_PREMIUM_PLUS") end)
	U.oP1.Activated:Connect(function() acheterAvecFiche("PALIER_1") end)
	U.oP10.Activated:Connect(function() acheterAvecFiche("PALIER_10") end)
	U.oClaim.Activated:Connect(function()
		local col = colonnes[OBJ.palier]
		local case = col and col[OBJ.piste]
		if case and case.etat == "reclamer" then reclamer(case) end
	end)
end

local function construire(contenu)
	construireEntete(contenu)
	local y = U.hEntete + 12
	local zone = S.cadre(contenu, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -y), BackgroundTransparency = 1 })
	construireFrise(zone)
	construireObjectif(zone)
	construit = true
end

---------------------------------------------------------------------------
-- MISE À JOUR
---------------------------------------------------------------------------
-- boutons de la carte OBJECTIF selon l'état (pas premium / premium / palier 50 / réclamé)
local function majObjectif(niv, prem)
	local hR = U.hR
	for _, s in ipairs({ U.sPrem, U.sPremPlus, U.sP1, U.sP10, U.sClaim, U.sFait }) do s.Visible = false end
	U.objPossede.Visible = Et.possede(OBJ.id)
	local fait = Et.reclame(OBJ.piste, OBJ.palier)
	local premiumRequis = OBJ.piste == "P"
	local nb = 1
	if fait then
		U.sFait.Visible = true
	elseif niv >= OBJ.palier and (prem or not premiumRequis) then
		U.sClaim.Visible = true
		desactiver(U.oClaim, occupe, occupe and "..." or "CLAIM")
	elseif premiumRequis and not prem then
		-- l'achat reste clair mais discret : GET PREMIUM, et dessous (plus petit) PREMIUM + 10 TIERS (produit aléatoire :
		-- caché dans les pays restreints)
		U.sPrem.Visible = Et.produitVisible("PASS_PREMIUM")
		desactiver(U.oPrem, false, "GET PREMIUM  " .. robux("PASS_PREMIUM"))
		if Et.produitVisible("PASS_PREMIUM_PLUS") then
			U.sPremPlus.Visible = true
			nb = 2
		end
	else
		-- (produits aléatoires : cachés dans les pays restreints -> la rangée reste vide)
		local v1, v10 = Et.produitVisible("PALIER_1"), Et.produitVisible("PALIER_10")
		U.sP1.Visible = v1
		U.sP10.Visible = v10
		U.sP1.Size = v10 and UDim2.new(0.5, -4, 0, hR) or UDim2.new(1, 0, 0, hR)
		U.sP10.Position = v1 and UDim2.new(0.5, 4, 0, 0) or UDim2.new()
		U.sP10.Size = v1 and UDim2.new(0.5, -4, 0, hR) or UDim2.new(1, 0, 0, hR)
	end
	if U.objNb ~= nb then
		U.objNb = nb
		U.objPlacer(nb)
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
	-- progression
	U.badgeNum.Text = tostring(niv)
	if maxi then
		U.xpTexte.Text = "BONUS  " .. C.formater(xp) .. " / " .. C.formater(xpMax) .. " XP  ->  +" .. C.ECO.BONUS_PIECES .. " COINS"
		U.xpDegrade.Color = ColorSequence.new(Color3.fromRGB(170, 240, 90), Color3.fromRGB(70, 185, 30))
	else
		U.xpTexte.Text = C.formater(xp) .. " / " .. C.formater(xpMax) .. " XP"
		U.xpDegrade.Color = ColorSequence.new(Color3.fromRGB(255, 220, 90), Color3.fromRGB(240, 160, 20))
	end
	S.tween(U.xpBarre, 0.35, { Size = UDim2.fromScale(math.max(frac, 0.02), 1) })
	U.cReste.Visible = not maxi
	-- (chiffres seuls : rien à traduire ; le mot est dans la petite ligne dessous)
	U.vReste.Text = C.formater(math.max(0, xpMax - xp))
	local bj = tonumber(Et.etat.bj)
	-- (2026-12-23) VIP de la saison : +1 (x2, ou x3 pendant le bonus du jour ; même règle que Economie.finMatch)
	local vip = Et.vip()
	local parMatch = xpParMatch() * (1 + ((bj and bj > 0) and 1 or 0) + (vip and 1 or 0))
	U.vMatch.Text = "+" .. C.formater(parMatch)
	if bj and bj > 0 then
		local mot = vip and "TRIPLE XP" or "DOUBLE XP"
		U.bonusJour.Text = bj == 1 and ("1 match left today with " .. mot) or (bj .. " matches left today with " .. mot)
		U.bonusJour.TextColor3 = Color3.fromRGB(56, 204, 255)
	elseif bj then
		U.bonusJour.Text = vip and "DOUBLE XP with your VIP" or "DOUBLE XP is back tomorrow"
		U.bonusJour.TextColor3 = GRIS
	else
		U.bonusJour.Text = ""
	end
	U.pastillePrem.Visible = prem
	U.etiqPrem.BackgroundTransparency = prem and 0 or 0.35
	-- CLAIM ALL
	local n = Et.aReclamer()
	if n > 0 then
		desactiver(U.reclamerTout, occupe, occupe and "..." or ("CLAIM ALL (" .. n .. ")"))
	else
		desactiver(U.reclamerTout, true, "ALL CLAIMED")
	end
	-- frise : trait de progression, colonnes
	local plein = (niv - 1) * (COL_L + COL_E) + (maxi and 0 or frac * (COL_L + COL_E))
	U.traitPlein.Size = UDim2.new(0, math.clamp(plein, 0, U.traitLong), 1, 0)
	for k = 1, #colonnes do
		majColonne(colonnes[k], niv, prem)
	end
	majObjectif(niv, prem)
end

-- animation (seulement quand le panneau est ouvert) : le WYRMFIRE de la carte OBJECTIF tourne
local function demarrerAnim()
	if connAnim then return end
	connAnim = RunService.Heartbeat:Connect(function(dt)
		if tourneObj.etat then
			tourneObj.angle = (tourneObj.angle + dt * 24) % 360
			tourneObj.etat.placer(tourneObj.angle)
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
	if type(C.PASSE.OBJECTIF) == "table" then
		OBJ = {
			piste = C.PASSE.OBJECTIF.piste or "P",
			palier = tonumber(C.PASSE.OBJECTIF.palier) or C.PASSE.PALIERS_MAX,
			id = C.PASSE.OBJECTIF.id or "Wyrmfire",
		}
	end
	P.enregistrer("passe", {
		titre = "BATTLE PASS", icone = "menu_passe", largeur = 1180, hauteur = 720, couleur = OR,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function()
			if not construit then return end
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
	local function annoncerPalier(niv)
		if ctx.dansLobby() then
			if P.ouvert() == "passe" then
				S.son("Palier") -- le passe est déjà sous les yeux : juste le son (la frise se met à jour toute seule)
			else
				bandeauPalier(niv)
			end
		else
			palierEnAttente = niv
		end
	end
	Et.surEvt("palier", function(t)
		local niv = tonumber(t.niv) or Et.niveau()
		-- (v4, agent OUVERTURE) palier passé grâce à l'XP d'un lot de caisse : l'annonce vient APRÈS la révélation
		-- (Ouverture.differer attend la fin de l'ouverture ; sans ouverture en cours : tout de suite, 0,45 s plus tard)
		local Ou = ctx.modules.Ouverture
		if Ou and type(Ou.differer) == "function" then
			Ou.differer(function() annoncerPalier(niv) end)
		else
			annoncerPalier(niv)
		end
	end)
	-- bonus du palier 50 (des pièces toutes les C.ECO.XP_BONUS XP)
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
