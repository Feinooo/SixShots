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
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")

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
local apercu = nil          -- caisse 3D du héros { placer(angle), animer(t) }
local rendu = nil           -- connexion RenderStepped (balancement)
local jeton = 0             -- boucle du compte à rebours (une seule à la fois)
local dernierRestants = nil -- compteur des HOLLYQUILL (épuisé : chances de Noël rechargées)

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

local function sousNomme(d, racine, nom)
	local a = d.Parent
	while a and a ~= racine do
		if a.Name == nom then return true end
		a = a.Parent
	end
	return false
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
-- PIÈCES ANIMÉES Anim_* (attribut JSON « Animations » du modèle :
-- [{ piece, pivot, axe (ou axe_roblox), type = "rotation", angle, moment = "secousses" | "ouverture" | "attente" }])
---------------------------------------------------------------------------
local function lireAnimations(src)
	local brut = src:GetAttribute("Animations")
	if type(brut) ~= "string" or brut == "" then return {} end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return {} end
	if t.piece ~= nil then t = { t } end
	local res = {}
	for _, a in ipairs(t) do
		if type(a) == "table" and type(a.piece) == "string" and (a.type == nil or a.type == "rotation") then
			local axe = a.axe or a.axe_roblox
			local v = Vector3.yAxis
			if type(axe) == "table" and tonumber(axe[1]) and tonumber(axe[2]) and tonumber(axe[3]) then
				local w = Vector3.new(tonumber(axe[1]), tonumber(axe[2]), tonumber(axe[3]))
				if w.Magnitude > 0.001 then v = w.Unit end
			end
			table.insert(res, { piece = a.piece, pivot = a.pivot, axe = v, angle = tonumber(a.angle) or 360,
				moment = tostring(a.moment or "attente"), vitesse = tonumber(a.vitesse) })
		end
	end
	return res
end

-- pièces animées d'une copie m du modèle src, pour un moment ; { parts = { {part, base} }, pivot, axe, angle, vitesse }
local function animationsDe(src, m, moment)
	local res = {}
	local defs = lireAnimations(src)
	if #defs == 0 then return res end
	local rot = src:GetPivot().Rotation
	for _, a in ipairs(defs) do
		if a.moment == moment then
			local parts, somme = {}, Vector3.zero
			for _, d in ipairs(m:GetDescendants()) do
				if d:IsA("BasePart") and (d.Name == a.piece or sousNomme(d, m, a.piece)) then
					table.insert(parts, { part = d, base = d.CFrame })
					somme += d.Position
				end
			end
			if #parts > 0 then
				local pivot = somme / #parts
				if type(a.pivot) == "string" then
					local mk = m:FindFirstChild(a.pivot, true)
					if mk and mk:IsA("BasePart") then
						pivot = mk.Position
					elseif mk and mk:IsA("Attachment") then
						pivot = mk.WorldPosition
					end
				end
				table.insert(res, { parts = parts, pivot = pivot, axe = rot:VectorToWorldSpace(a.axe), angle = a.angle, vitesse = a.vitesse })
			end
		end
	end
	return res
end

-- vitesse (degrés / s) d'une animation « attente »
local function vitesseAttente(e)
	if e.vitesse then return e.vitesse end
	local v = math.clamp(math.abs(e.angle) / 4, 15, 120)
	return e.angle < 0 and -v or v
end

---------------------------------------------------------------------------
-- LA CAISSE EN 3D DU HÉROS
---------------------------------------------------------------------------
local function apercuCaisse(vp, c)
	local dossier = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	local src = dossier and dossier:FindFirstChild(idModele(c))
	if not src then return nil end
	local m = Instance.new("Model")
	for _, ch in ipairs(src:GetChildren()) do
		local ok, copie = pcall(function() return ch:Clone() end)
		if ok and copie then copie.Parent = m end
	end
	local marqueurs, n = {}, 0
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("ProximityPrompt") or d:IsA("Sound") or d:IsA("ParticleEmitter")
			or d:IsA("JointInstance") or d:IsA("WeldConstraint") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			if string.sub(d.Name, 1, 8) == "Marqueur" then
				d.Transparency = 1
				marqueurs[d.Name] = d
			elseif d.Transparency < 0.99 then
				n += 1
				if string.sub(d.Name, 1, 5) == "Neon_" then
					d.Material = Enum.Material.Neon
					d.Color = c.couleur:Lerp(BLANC, 0.25)
				end
			end
		end
	end
	if n == 0 then
		m:Destroy()
		return nil
	end
	local anims = animationsDe(src, m, "attente")
	local cf, taille = m:GetBoundingBox()
	local centre = marqueurs.Marqueur_Centre and marqueurs.Marqueur_Centre.Position or cf.Position
	local avant = Vector3.zAxis -- (l'avant des caisses regarde +Z dans Roblox)
	if marqueurs.Marqueur_Avant then
		local v = marqueurs.Marqueur_Avant.Position - centre
		v = Vector3.new(v.X, 0, v.Z)
		if v.Magnitude > 0.05 then avant = v.Unit end
	end
	local lateral = Vector3.yAxis:Cross(avant)
	vp.Ambient = Color3.fromRGB(180, 180, 192)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vp
	vp.CurrentCamera = cam
	m.Parent = vp
	local d = (taille.Magnitude / 2) / math.tan(math.rad(15)) * 1.0
	local etat = {}
	function etat.placer(angle)
		local a = math.rad(angle)
		local dir = (avant * math.cos(a) + lateral * math.sin(a) + Vector3.yAxis * 0.42).Unit
		cam.CFrame = CFrame.lookAt(centre + dir * d, centre, Vector3.yAxis)
	end
	function etat.animer(t)
		for _, e in ipairs(anims) do
			local r = CFrame.new(e.pivot) * CFrame.fromAxisAngle(e.axe, math.rad((t * vitesseAttente(e)) % 360)) * CFrame.new(-e.pivot)
			for _, p in ipairs(e.parts) do p.part.CFrame = r * p.base end
		end
	end
	etat.placer(0)
	return etat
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
		local ok, res = Et.action("Cotes", id)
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
	end)
end

-- titre d'une rareté : pastille + total (« EPIC        15% »)
local function ligneRarete(rid, total, ordre)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -4, 0, 30), BackgroundTransparency = 1, LayoutOrder = ordre })
	S.pastilleRarete(f, rid, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 2, 0.5, 0) })
	local t = txt(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0.5, 0), Size = UDim2.fromOffset(90, 26),
		Text = C.formaterPct(total), TextSize = 18, TextXAlignment = Enum.TextXAlignment.Right })
	local r = C.RARETE[rid]
	if r and r.degrade then
		S.peindreRarete(t, rid, "TextColor3")
	else
		t.TextColor3 = S.couleurRarete(rid):Lerp(BLANC, 0.25)
	end
	table.insert(rangees, f)
end

-- un objet : petit aperçu 3D, nom (+ BUNDLE / OWNED), %
local function ligneObjet(x, ordre)
	local o = C.OBJET[x.id]
	local h = S.tactile() and 52 or 48
	local coul = S.couleurRarete(x.rarete)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -4, 0, h), BackgroundColor3 = x.possede and Color3.fromRGB(36, 62, 46) or CARTE, LayoutOrder = ordre })
	S.arrondi(f, 10)
	local barre = S.cadre(f, { Position = UDim2.fromOffset(0, 7), Size = UDim2.new(0, 4, 1, -14) })
	S.arrondi(barre, 2)
	S.peindreRarete(barre, x.rarete)
	local fondAp = S.cadre(f, { Position = UDim2.fromOffset(10, 4), Size = UDim2.new(0, 68, 1, -8), BackgroundColor3 = coul:Lerp(CARTE, 0.7) })
	S.arrondi(fondAp, 8)
	local genre = (o and o.type == "couteau") and "Knife" or "Sheriff"
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = fondAp
	if not (o and S.apercuArme(vp, genre, x.id)) then
		vp:Destroy()
		txt(fondAp, { Size = UDim2.fromScale(1, 1), Text = genre == "Knife" and "KNIFE" or "SHERIFF", TextSize = 11, TextColor3 = GRIS })
	end
	-- sous-ligne : bundle, déjà possédé
	local info, couleurInfo = nil, GRIS
	if o and o.bundle then info, couleurInfo = "BUNDLE: SHERIFF + KNIFE", OR end
	if x.possede then
		local r = C.RARETE[x.rarete]
		info, couleurInfo = "OWNED - duplicate gives " .. C.formater(r and r.doublon or 0) .. " coins", VERT_CLAIR
	end
	txt(f, { Position = UDim2.fromOffset(88, info and 4 or 0), Size = UDim2.new(1, -170, 0, info and 24 or h), Text = o and string.upper(o.nom) or tostring(x.id),
		TextSize = 16, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	if info then
		txt(f, { Position = UDim2.fromOffset(88, 26), Size = UDim2.new(1, -170, 0, 16), Text = info, TextSize = 12, TextColor3 = couleurInfo,
			TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd }, 1)
	end
	txt(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(74, 26),
		Text = C.formaterPct(tonumber(x.pct) or 0), TextSize = 18, TextColor3 = coul:Lerp(BLANC, 0.35), TextXAlignment = Enum.TextXAlignment.Right })
	table.insert(rangees, f)
end

afficherCotes = function(id)
	for _, f in ipairs(rangees) do f:Destroy() end
	rangees = {}
	U.liste.CanvasPosition = Vector2.zero
	local e = cotes[id]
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
	local tri = {}
	for _, x in ipairs(e.liste) do
		if type(x) == "table" and x.id and x.rarete then table.insert(tri, x) end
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
		return tostring(a.id) < tostring(b.id)
	end)
	local totaux = {}
	for _, x in ipairs(tri) do
		totaux[x.rarete] = (totaux[x.rarete] or 0) + (tonumber(x.pct) or 0)
	end
	local n, derniere = 0, nil
	for _, x in ipairs(tri) do
		if x.rarete ~= derniere then
			derniere = x.rarete
			n += 1
			ligneRarete(x.rarete, totaux[x.rarete] or 0, n)
		end
		n += 1
		ligneObjet(x, n)
	end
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
		local choisi = id == selection
		if tu.noel then
			tu.sel.Thickness = choisi and 4 or 2
		else
			tu.sel.Transparency = choisi and 0 or 1
		end
		S.tween(tu.ech, 0.12, { Scale = choisi and 1.06 or 1 })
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

local function majHeros()
	local c = C.CAISSE[selection or ""]
	if not c then return end
	U.nom.Text = c.nom
	U.accroche.Text = c.accroche or ""
	local noel = c.evenement == "noel"
	U.cadreNoel.Visible = noel
	U.tresRare.Visible = noel and not c.x2
	-- la place du nom : plus étroite quand la colonne de Noël est à droite
	local large = noel and 280 or 170
	U.nom.Size = UDim2.new(1, -large, 0, 34)
	U.accroche.Size = UDim2.new(1, -large, 0, 32)
	local n = Et.caisses(c.id)
	U.possede.Visible = n > 0
	U.possedeTexte.Text = "YOU HAVE " .. n
	local restants, limite = infoNoel()
	U.restants.Visible = noel and Et.noelActif()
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
	local couleur = noel and OR or c.couleur
	for _, cercle in ipairs(U.cercles) do cercle.BackgroundColor3 = couleur end
end

local function majVisuel()
	for _, ch in ipairs(U.visuel:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	apercu = nil
	local c = C.CAISSE[selection or ""]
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
		badge(U.visuel, "X2", OR, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 70, 0, 6), ZIndex = 4 })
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
	-- achat en pièces (seulement s'il n'y en a pas déjà une gratuite à ouvrir)
	local achat = charge and not gratuit and not restreint and enVente
	U.prix.Visible = achat
	U.bPieces.Visible = achat
	if achat then
		U.prixTexte.Text = C.formater(prix)
		U.prixTexte.TextColor3 = manque > 0 and ROUGE or PIECE
		griser(U.bPieces, not (cotesPretes and manque <= 0 and not occupe), nil)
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
	elseif restreint then
		msg, coul = "Crates can't be bought in your country. Earn them in the Battle Pass and Daily Rewards!", OR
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
	local ok, res = Et.action("Ouvrir", id, mode)
	occupe = false
	if ok and type(res) == "table" then
		local O = ctx.modules.Ouverture
		if O and O.jouer then
			O.jouer(res, { mode = mode, cotesVues = true })
		else
			local o = C.OBJET[res.id or ""]
			P.toast("You got " .. (o and string.upper(o.nom) or "a new skin") .. "!", true)
		end
		-- objets possédés changés : chances rechargées
		if estOuvert then chargerCotes(id, true) end
	else
		P.toast(type(res) == "string" and res or "Try again", false)
	end
	majActions()
end

local function clicGratuit()
	if occupe or not selection then return end
	if Et.caisses(selection) <= 0 then
		P.toast("You don't have this crate", false)
		return
	end
	ouvrirCaisse(selection, "gratuite")
end

local function clicPieces()
	local c = C.CAISSE[selection or ""]
	if not c or occupe or Et.restreint() or not vendue(c) then return end
	local e = cotes[c.id]
	if not (e and e.liste) then
		P.toast("Wait for the odds to load", false)
		return
	end
	local manque = c.prix - Et.pieces()
	if manque > 0 then
		P.toast("Need " .. C.formater(manque) .. " more coins", false)
		return
	end
	P.confirmer("OPEN CRATE?", "Spend " .. C.formater(c.prix) .. " coins to open the " .. c.nom .. "?\nYou have " .. C.formater(Et.pieces()) .. " coins.",
		"OPEN", function() ouvrirCaisse(c.id, "pieces") end)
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
	-- caisses gagnées à ouvrir
	local compteur = pilule(carte, { Position = UDim2.fromOffset(4, 4), Size = UDim2.fromOffset(0, 22), ZIndex = 3, Visible = false }, VERT)
	local compteurTexte = txt(compteur, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 14, ZIndex = 3 })
	b.Activated:Connect(function()
		son("clic")
		choisir(c.id)
	end)
	tuiles[c.id] = { bouton = b, ech = ech, sel = sel, noel = noel, compteur = compteur, compteurTexte = compteurTexte }
end

local function construireInfos(h)
	-- colonne d'infos en haut à droite du héros (badges, compteurs de Noël)
	local infos = S.cadre(h, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 12), Size = UDim2.fromOffset(240, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1, ZIndex = 3 })
	S.liste(infos, 6, false, Enum.HorizontalAlignment.Right)
	U.tresRare = pilule(infos, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 28), ZIndex = 3 }, ROUGE)
	degradeNoel(U.tresRare)
	U.tresRare.BackgroundColor3 = BLANC
	txt(U.tresRare, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "VERY RARE", TextSize = 16, ZIndex = 3 }, 2)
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
	U.bRobux = bouton("Bleu", rang, "R$", { Size = UDim2.fromOffset(120, hB), LayoutOrder = 4, TextSize = 20, ZIndex = 3 })
	U.message = txt(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -6), Size = UDim2.new(1, -24, 0, 32), Text = "", TextSize = 14,
		TextColor3 = GRIS, TextWrapped = true, ZIndex = 3 })
	U.bGratuit.Activated:Connect(clicGratuit)
	U.bPieces.Activated:Connect(clicPieces)
	U.bRobux.Activated:Connect(clicRobux)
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
	-- la caisse
	U.visuel = S.cadre(h, { Position = UDim2.fromOffset(10, yVis), Size = UDim2.new(1, -20, 1, -(yVis + bas)), BackgroundTransparency = 1, ZIndex = 2 })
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
	titre(bloc, "ODDS", { Position = UDim2.fromOffset(16, 10), Size = UDim2.new(1, -32, 0, 30), TextSize = 26, TextXAlignment = Enum.TextXAlignment.Left })
	txt(bloc, { Position = UDim2.fromOffset(16, 42), Size = UDim2.new(1, -32, 0, 30), Text = "Your chances for each item. They add up to 100%.",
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
		rendu = RunService.RenderStepped:Connect(function()
			if not apercu then return end
			local t = os.clock()
			apercu.placer(38 * math.sin(t * 0.55))
			apercu.animer(t)
		end)
	end
	jeton += 1
	local monJeton = jeton
	task.spawn(function()
		while estOuvert and monJeton == jeton do
			pcall(majFin)
			task.wait(1)
		end
	end)
end

local function surOuvrir(args)
	if not construit then return end
	estOuvert = true
	cotes = {} -- chances rechargées à chaque ouverture du panneau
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
	majVisuel()
	choisir(selection)
	if args.cotes then pulserCotes() end
	demarrerBoucles()
end

local function surFermer()
	estOuvert = false
	forcee = nil
	jeton += 1
	if rendu then
		rendu:Disconnect()
		rendu = nil
	end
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
		majTout()
	end)
end

return M
