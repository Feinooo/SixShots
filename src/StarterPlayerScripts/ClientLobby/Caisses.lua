--[[
	SIX SHOTS — LOBBY : CAISSES (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	Contrat : docs/lobby/CONTRAT_UI.md (agent E2). Notes : docs/lobby/UI_E2.md.

	Panneau CRATES (« caisses », args { caisse = id, cotes = bool }) :
	  - à gauche, les caisses (la CHRISTMAS CRATE en premier et en grand tant que l'événement dure, avec
	    « HOLLYQUILL LEFT: 37 / 100 » en direct et le temps qui reste ; « SOLD OUT » quand il n'en reste plus ; après
	    l'événement elle ne reste que si on en a encore à ouvrir) ; image, nom, accroche, prix, « x2 » si on en a ;
	  - à droite, la caisse choisie : aperçu 3D qui tourne (ou image, ou caisse dessinée), nom, accroche, YOU HAVE 2,
	    boutons OPEN FREE / OPEN - 800 COINS / OPEN - R$ 65, et SOUS LES BOUTONS, DANS LA MÊME VUE, LES CHANCES de
	    chaque objet (action Cotes du serveur, rechargée à chaque ouverture du panneau) : barre par rareté, puis
	    aperçu / nom / rareté / %, objets possédés marqués « OWNED - duplicate gives X coins ».
	Règles Roblox : les boutons d'achat (pièces ET Robux) restent grisés tant que les chances ne sont pas affichées ;
	pays restreint (Et.restreint()) : aucun achat, message à la place, OPEN FREE reste. Confirmation avant de dépenser
	des pièces (P.confirmer). Pas assez de pièces : bouton grisé + « Need 300 more coins » + GET COINS.
	L'ouverture elle-même : ctx.modules.Ouverture.jouer(res).
	API : M.apresOuverture(id) (appelée par Ouverture à la fermeture : chances et compteurs rechargés).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local M = {}

local ctx, C, S, Et, P, T

local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)

local construit = false
local estOuvert = false
local selection = nil       -- id de la caisse affichée à droite
local cotes = {}            -- [id] = { liste = {...} } | { erreur = "..." } | { charge = true } ; vidé à chaque ouverture
local demandes = {}         -- [id] = numéro de la dernière demande de chances (on ignore les réponses dépassées)
local occupe = false        -- une ouverture est en cours d'envoi
local U = {}                -- éléments de l'interface
local tuiles = {}           -- [id] = éléments de la tuile de la caisse
local rangees = {}          -- lignes de la liste des chances
local apercu3D = nil        -- caisse 3D de l'en-tête (tourne pendant que le panneau est ouvert)
local rendu = nil           -- connexion RenderStepped (rotation)
local jeton = 0             -- boucle du compte à rebours (une seule à la fois)
local dernierRestants = nil -- compteur des HOLLYQUILL (si épuisé : chances de Noël rechargées)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function son(nom, vitesse, volume)
	local ok, s = pcall(S.son, nom, vitesse, volume)
	return ok and s or nil
end

local function maintenant()
	return math.floor(workspace:GetServerTimeNow())
end

-- caisses à montrer, dans l'ordre : Noël d'abord pendant l'événement ; après, seulement si on en a encore
local function caissesVisibles()
	local liste = {}
	local noel = Et.noelActif()
	for _, c in ipairs(C.CAISSES) do
		if c.evenement == "noel" and noel then table.insert(liste, c.id) end
	end
	for _, c in ipairs(C.CAISSES) do
		if not c.evenement then table.insert(liste, c.id) end
	end
	for _, c in ipairs(C.CAISSES) do
		if c.evenement and not (c.evenement == "noel" and noel) and Et.caisses(c.id) > 0 then table.insert(liste, c.id) end
	end
	return liste
end

-- la caisse est-elle en vente en ce moment (hors règle des pays) ?
local function caisseVendue(c)
	if c.evenement == "noel" then return Et.noelActif() end
	return true
end

local function texteHollyquill()
	local n = Et.global.noel
	if type(n) ~= "table" or tonumber(n.restants) == nil then return "HOLLYQUILL: ONLY " .. C.NOEL.LIMITE end
	local restants = tonumber(n.restants)
	if restants <= 0 then return "HOLLYQUILL: SOLD OUT" end
	return "HOLLYQUILL LEFT: " .. restants .. " / " .. tostring(tonumber(n.limite) or C.NOEL.LIMITE)
end

local function texteFin()
	local n = Et.global.noel
	local fin = (type(n) == "table" and tonumber(n.fin)) or C.finNoel()
	local reste = fin - maintenant()
	if reste <= 0 then return "EVENT OVER" end
	local j = math.floor(reste / 86400)
	local h = math.floor((reste % 86400) / 3600)
	local m = math.floor((reste % 3600) / 60)
	if j > 0 then return "ENDS IN " .. j .. "d " .. h .. "h" end
	if h > 0 then return "ENDS IN " .. h .. "h " .. m .. "m" end
	return "ENDS IN " .. m .. "m " .. (reste % 60) .. "s"
end

-- caisse dessinée (secours sans image) : corps, bande lumineuse, couvercle, serrure
local function dessinCaisse(parent, couleur, props)
	local f = S.cadre(parent, { BackgroundTransparency = 1 })
	for k, v in pairs(props or {}) do f[k] = v end
	local corps = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.92), Size = UDim2.fromScale(0.86, 0.5),
		BackgroundColor3 = couleur:Lerp(NOIR, 0.4) })
	S.arrondi(corps, 6)
	S.contour(corps, 2, NOIR, 0)
	local bande = S.cadre(corps, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.18), Size = UDim2.fromScale(0.74, 0.12),
		BackgroundColor3 = couleur:Lerp(BLANC, 0.4) })
	S.arrondi(bande, 3)
	local couv = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.44), Size = UDim2.fromScale(0.94, 0.2),
		BackgroundColor3 = couleur })
	S.arrondi(couv, 6)
	S.contour(couv, 2, NOIR, 0)
	local serrure = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.44), Size = UDim2.fromScale(0.15, 0.18),
		BackgroundColor3 = T.premium })
	S.arrondi(serrure, 4)
	S.contour(serrure, 2, NOIR, 0)
	return f
end

-- visuel 2D d'une caisse : son image (S.img("caisse_<id>")), sinon la caisse dessinée
local function visuelCaisse(parent, c, props)
	local img = S.img("caisse_" .. c.id)
	if img then
		local i = S.image(parent, { Image = img })
		for k, v in pairs(props or {}) do i[k] = v end
		return i
	end
	return dessinCaisse(parent, c.couleur, props)
end

-- aperçu 3D de la caisse (ReplicatedStorage.LobbyCaisses.<id>) dans un ViewportFrame ; renvoie { placer(angle) } ou nil
local function apercuCaisse(vp, c)
	local dossier = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	local src = dossier and dossier:FindFirstChild(c.id)
	if not src then return nil end
	local m = Instance.new("Model")
	for _, ch in ipairs(src:GetChildren()) do
		local ok, copie = pcall(function() return ch:Clone() end)
		if ok and copie then copie.Parent = m end
	end
	local marqueurs, n = {}, 0
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("ProximityPrompt") or d:IsA("Sound") or d:IsA("ParticleEmitter") then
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
					d.Color = c.couleur:Lerp(BLANC, 0.2)
				end
			end
		end
	end
	if n == 0 then
		m:Destroy()
		return nil
	end
	local cf, taille = m:GetBoundingBox()
	local centre = marqueurs.Marqueur_Centre and marqueurs.Marqueur_Centre.Position or cf.Position
	vp.Ambient = Color3.fromRGB(170, 170, 182)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vp
	vp.CurrentCamera = cam
	m.Parent = vp
	local d = (taille.Magnitude / 2) / math.tan(math.rad(15)) * 1.08
	local base = Vector3.new(0.35, 0.5, 1).Unit
	local etat = {}
	function etat.placer(angle)
		local dir = CFrame.fromAxisAngle(Vector3.yAxis, math.rad(angle)):VectorToWorldSpace(base)
		cam.CFrame = CFrame.lookAt(centre + dir * d, centre, Vector3.yAxis)
	end
	etat.placer(0)
	return etat
end

---------------------------------------------------------------------------
-- CHANCES (action Cotes)
---------------------------------------------------------------------------
local afficherCotes, majActions -- (déclarées plus bas)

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

-- une ligne de titre de rareté (« EPIC  -  18% »)
local function ligneTitreRarete(rid, total, ordre)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -6, 0, 26), BackgroundTransparency = 1, LayoutOrder = ordre })
	local r = C.RARETE[rid]
	local t = S.texte(f, { Position = UDim2.fromOffset(4, 0), Size = UDim2.new(1, -8, 1, 0), Text = (r and r.nom or tostring(rid)) .. "  -  " .. C.formaterPct(total),
		Font = S.F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Left })
	if r and r.degrade then
		S.peindreRarete(t, rid, "TextColor3")
	else
		t.TextColor3 = S.couleurRarete(rid)
	end
	S.contourTexte(t, 1.5, NOIR, 0.2)
	table.insert(rangees, f)
end

-- une ligne d'objet : aperçu 3D, nom, info (OWNED...), rareté, %
local function ligneObjet(x, ordre)
	local o = C.OBJET[x.id]
	local h = S.tactile() and 60 or 56
	local coul = S.couleurRarete(x.rarete)
	local f = S.cadre(U.liste, { Size = UDim2.new(1, -6, 0, h), BackgroundColor3 = x.possede and Color3.fromRGB(26, 44, 36) or T.fond, LayoutOrder = ordre })
	S.arrondi(f, 8)
	local barre = S.cadre(f, { Position = UDim2.fromOffset(0, 8), Size = UDim2.new(0, 4, 1, -16) })
	S.arrondi(barre, 2)
	S.peindreRarete(barre, x.rarete)
	local fondAp = S.cadre(f, { Position = UDim2.fromOffset(10, 5), Size = UDim2.new(0, 100, 1, -10), BackgroundColor3 = coul:Lerp(T.carte2, 0.72) })
	S.arrondi(fondAp, 6)
	local genre = (o and o.type == "couteau") and "Knife" or "Sheriff"
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = fondAp
	if not (o and S.apercuArme(vp, genre, x.id)) then
		vp:Destroy()
		S.texte(fondAp, { Size = UDim2.fromScale(1, 1), Text = genre == "Knife" and "KNIFE" or "SHERIFF", Font = S.F.titre, TextSize = 12, TextColor3 = T.gris })
	end
	-- nom et info
	local nom = S.texte(f, { Position = UDim2.fromOffset(122, 7), Size = UDim2.new(1, -312, 0, 22), Text = o and string.upper(o.nom) or tostring(x.id),
		Font = S.F.titre, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(nom, 1.5, NOIR, 0.3)
	local info, couleurInfo = (genre == "Knife") and "Knife skin" or "Sheriff skin", T.gris
	if o and o.type == "sheriff" and o.couteau then info = "Sheriff skin + its own knife" end
	if o and o.limite then
		local n = Et.global.noel
		local restants = type(n) == "table" and tonumber(n.restants)
		info = "Only " .. C.NOEL.LIMITE .. " in the whole game!" .. (restants and ("  " .. restants .. " left") or "")
		couleurInfo = T.premium
	end
	if x.possede then
		local r = C.RARETE[x.rarete]
		info = "OWNED - duplicate gives " .. C.formater(r and r.doublon or 0) .. " coins"
		couleurInfo = T.vert
	end
	S.texte(f, { Position = UDim2.fromOffset(122, 30), Size = UDim2.new(1, -312, 0, 18), Text = info, Font = S.F.gras, TextSize = 13,
		TextColor3 = couleurInfo, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	-- rareté + pourcentage
	S.pastilleRarete(f, x.rarete, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -100, 0.5, 0) })
	local pct = S.texte(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(84, 30),
		Text = C.formaterPct(tonumber(x.pct) or 0), Font = S.F.titre, TextSize = 20, TextColor3 = coul:Lerp(BLANC, 0.3), TextXAlignment = Enum.TextXAlignment.Right })
	S.contourTexte(pct, 1.5, NOIR, 0.1)
	table.insert(rangees, f)
end

-- barre des raretés (de la plus commune à gauche à la plus rare à droite)
local function remplirBarre(totaux, ordre)
	for _, s in ipairs(U.barre:GetChildren()) do
		if s:IsA("GuiObject") then s:Destroy() end
	end
	local n = 0
	for i = #ordre, 1, -1 do
		local rid = ordre[i]
		local pct = totaux[rid]
		n += 1
		local seg = S.cadre(U.barre, { Size = UDim2.new(math.clamp(pct / 100, 0, 1), 0, 1, 0), LayoutOrder = n })
		S.peindreRarete(seg, rid)
		if pct >= 7 then
			local t = S.texte(seg, { Size = UDim2.fromScale(1, 1), Text = C.formaterPct(pct), Font = S.F.titre, TextSize = 13, TextColor3 = BLANC })
			S.contourTexte(t, 1.5, NOIR, 0)
		end
	end
end

afficherCotes = function(id)
	for _, f in ipairs(rangees) do f:Destroy() end
	rangees = {}
	U.liste.CanvasPosition = Vector2.zero
	local e = cotes[id]
	U.reessayer.Visible = false
	if not e or e.charge then
		remplirBarre({}, {})
		U.cotesEtat.Text = "Loading the odds..."
		U.cotesEtat.Visible = true
		return
	end
	if e.erreur then
		remplirBarre({}, {})
		U.cotesEtat.Text = "Couldn't load the odds (" .. tostring(e.erreur) .. ")."
		U.cotesEtat.Visible = true
		U.reessayer.Visible = true
		return
	end
	local liste = e.liste
	if #liste == 0 then
		remplirBarre({}, {})
		U.cotesEtat.Text = "Nothing can come out of this crate right now."
		U.cotesEtat.Visible = true
		return
	end
	U.cotesEtat.Visible = false
	-- de la plus rare à la plus commune (le serveur l'envoie déjà triée : on s'en assure), puis la plus probable
	local tri = {}
	for _, x in ipairs(liste) do
		if type(x) == "table" and x.id and x.rarete then table.insert(tri, x) end
	end
	table.sort(tri, function(a, b)
		local ra = C.RARETE[a.rarete] and C.RARETE[a.rarete].rang or 0
		local rb = C.RARETE[b.rarete] and C.RARETE[b.rarete].rang or 0
		if ra ~= rb then return ra > rb end
		local pa, pb = tonumber(a.pct) or 0, tonumber(b.pct) or 0
		if pa ~= pb then return pa > pb end
		return tostring(a.id) < tostring(b.id)
	end)
	liste = tri
	-- totaux par rareté
	local totaux, ordre = {}, {}
	for _, x in ipairs(liste) do
		if type(x) == "table" and x.rarete then
			if not totaux[x.rarete] then
				totaux[x.rarete] = 0
				table.insert(ordre, x.rarete)
			end
			totaux[x.rarete] += tonumber(x.pct) or 0
		end
	end
	remplirBarre(totaux, ordre)
	local n, derniere = 0, nil
	for _, x in ipairs(liste) do
		if type(x) == "table" and x.id then
			if x.rarete ~= derniere then
				derniere = x.rarete
				n += 1
				ligneTitreRarete(x.rarete, totaux[x.rarete] or 0, n)
			end
			n += 1
			ligneObjet(x, n)
		end
	end
end

-- le cadre des chances clignote (on arrive par un bouton ODDS)
local function pulserCotes()
	task.spawn(function()
		for _ = 1, 3 do
			if not estOuvert then break end
			U.cotesTrait.Color = T.accent
			U.cotesTrait.Thickness = 3
			U.cotesTrait.Transparency = 0
			task.wait(0.25)
			U.cotesTrait.Color = NOIR
			U.cotesTrait.Thickness = 2
			U.cotesTrait.Transparency = 0.2
			task.wait(0.2)
		end
	end)
end

---------------------------------------------------------------------------
-- MISES À JOUR
---------------------------------------------------------------------------
local function majTuiles()
	local vis = caissesVisibles()
	local place = {}
	for i, id in ipairs(vis) do place[id] = i end
	local noel = Et.noelActif()
	local restreint = Et.restreint()
	for id, tu in pairs(tuiles) do
		local c = C.CAISSE[id]
		tu.bouton.Visible = place[id] ~= nil
		tu.bouton.LayoutOrder = place[id] or 99
		local grand = c.evenement == "noel" and noel
		tu.bouton.Size = UDim2.new(1, -4, 0, grand and 160 or 106)
		tu.bande.Visible = grand
		if grand then
			tu.restants.Text = texteHollyquill()
			tu.fin.Text = texteFin()
		end
		if restreint then
			tu.prix.Text, tu.prix.TextColor3, tu.icone.Visible = "EARN IT FOR FREE", T.gris, false
		elseif not caisseVendue(c) then
			tu.prix.Text, tu.prix.TextColor3, tu.icone.Visible = "EVENT OVER", T.gris, false
		else
			tu.prix.Text, tu.prix.TextColor3, tu.icone.Visible = C.formater(c.prix), T.piece, true
		end
		local n = Et.caisses(id)
		tu.badge.Visible = n > 0
		tu.badge.Text = "x" .. n
		local choisi = id == selection
		tu.trait.Color = choisi and T.accent or NOIR
		tu.trait.Thickness = choisi and 3 or 2
		tu.trait.Transparency = choisi and 0 or 0.2
		tu.bouton.BackgroundColor3 = choisi and T.carte2 or T.carte
	end
end

local function majEntete()
	local c = C.CAISSE[selection or ""]
	if not c then return end
	U.nom.Text = c.nom
	U.nom.TextColor3 = c.couleur:Lerp(BLANC, 0.35)
	U.accroche.Text = c.accroche
	U.traitEntete.BackgroundColor3 = c.couleur
	local noel = c.evenement == "noel"
	U.special.Visible = noel
	U.fin.Visible = noel
	if noel then
		U.special.Text = Et.noelActif() and texteHollyquill() or C.NOEL.MARQUE
		U.fin.Text = Et.noelActif() and texteFin() or "EVENT OVER - open the ones you have"
	end
	local n = Et.caisses(c.id)
	U.possede.Visible = n > 0
	U.possedeTexte.Text = "YOU HAVE " .. n
end

local function majVisuel()
	for _, ch in ipairs(U.visuel:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	apercu3D = nil
	local c = C.CAISSE[selection or ""]
	if not c then return end
	U.visuel.BackgroundColor3 = c.couleur:Lerp(T.carte2, 0.72)
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = U.visuel
	apercu3D = apercuCaisse(vp, c)
	if not apercu3D then
		vp:Destroy()
		visuelCaisse(U.visuel, c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9) })
	end
end

local function griser(b, actif, couleur)
	b.BackgroundColor3 = actif and couleur or T.carte2
	b.TextColor3 = actif and T.noir or T.gris
end

majActions = function()
	if not construit then return end
	local c = C.CAISSE[selection or ""]
	if not c then return end
	local charge = Et.etat.p ~= nil
	local n = Et.caisses(c.id)
	local restreint = Et.restreint()
	local vendue = caisseVendue(c)
	local e = cotes[c.id]
	local cotesPretes = e ~= nil and e.liste ~= nil
	local manque = c.prix - Et.pieces()
	-- OPEN FREE (caisses gagnées : passe, connexion... marche partout, même dans les pays restreints)
	U.bGratuit.Visible = n > 0
	U.bGratuit.Text = "OPEN FREE"
	griser(U.bGratuit, not occupe, T.cyan)
	-- achat en pièces
	local montrerPieces = charge and not restreint and vendue
	U.bPieces.Visible = montrerPieces
	if montrerPieces then
		U.bPieces.Text = "OPEN - " .. C.formater(c.prix) .. " COINS"
		griser(U.bPieces, cotesPretes and manque <= 0 and not occupe, T.accent)
	end
	-- achat en Robux
	local montrerRobux = charge and not restreint and vendue and c.produit ~= nil and Et.produitVisible(c.produit)
	U.bRobux.Visible = montrerRobux
	if montrerRobux then
		U.bRobux.Text = "OPEN - R$ " .. tostring(Et.prixRobux(c.produit))
		griser(U.bRobux, cotesPretes and not occupe, T.vert)
	end
	U.bAcheterPieces.Visible = montrerPieces and manque > 0 and P.existe("boutique")
	-- message sous les boutons
	local msg, coul = "", T.gris
	if not charge then
		msg = "Loading..."
	elseif restreint then
		msg, coul = "Crates can't be bought in your country. Earn them in the Battle Pass and Daily Rewards!", T.accent
	elseif not vendue then
		msg, coul = "This event is over. You can still open the crates you have.", T.accent
	elseif not cotesPretes then
		msg = (e and e.erreur) and "Buying is paused until the odds are shown." or "Loading the odds..."
	elseif manque > 0 then
		msg, coul = "Need " .. C.formater(manque) .. " more coins", T.rouge
	elseif n > 0 then
		msg, coul = "You have " .. n .. " to open for free!", T.cyan
	else
		msg = "Check the odds below before you open."
	end
	U.message.Text = msg
	U.message.TextColor3 = coul
	-- rien à cliquer (pays restreint sans caisse gagnée) : le message prend la place des boutons
	U.rangBoutons.Visible = U.bGratuit.Visible or U.bPieces.Visible or U.bRobux.Visible
	U.message.Position = U.rangBoutons.Visible and UDim2.new(0, 2, 0, U.hBouton + 6) or UDim2.fromOffset(2, 8)
end

local function majTout()
	if not construit then return end
	majTuiles()
	majEntete()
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
	majEntete()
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
	if not c or occupe then return end
	if Et.restreint() then return end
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
	if not c or not c.produit or occupe then return end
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
local function construireTuile(c)
	local b = S.bouton(U.gauche, { Name = c.id, Size = UDim2.new(1, -4, 0, 106), Text = "", AutoButtonColor = false, BackgroundColor3 = T.carte, LayoutOrder = c.ordre })
	S.arrondi(b, 12)
	local trait = S.contour(b, 2, NOIR, 0.2)
	S.arrondi(S.cadre(b, { Position = UDim2.fromOffset(0, 12), Size = UDim2.new(0, 5, 0, 82), BackgroundColor3 = c.couleur }), 3)
	local fondVis = S.cadre(b, { Position = UDim2.fromOffset(12, 10), Size = UDim2.fromOffset(86, 86), BackgroundColor3 = c.couleur:Lerp(T.carte, 0.7) })
	S.arrondi(fondVis, 10)
	visuelCaisse(fondVis, c, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9) })
	local nom = S.texte(b, { Position = UDim2.fromOffset(108, 10), Size = UDim2.new(1, -150, 0, 22), Text = c.nom, Font = S.F.titre, TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(nom, 1.5, NOIR, 0.3)
	S.texte(b, { Position = UDim2.fromOffset(108, 33), Size = UDim2.new(1, -116, 0, 32), Text = c.accroche, Font = S.F.gras, TextSize = 13, TextColor3 = T.gris,
		TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top })
	local ligne = S.cadre(b, { Position = UDim2.fromOffset(108, 70), Size = UDim2.new(1, -116, 0, 24), BackgroundTransparency = 1 })
	local l = S.liste(ligne, 6, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local icone = S.icPiece(ligne, 18, { LayoutOrder = 1 })
	local prix = S.texte(ligne, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = C.formater(c.prix), Font = S.F.titre, TextSize = 17,
		TextColor3 = T.piece, LayoutOrder = 2 })
	S.contourTexte(prix, 1.5, NOIR, 0.2)
	-- caisses à ouvrir
	local badge = S.texte(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -8, 0, 9), Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X,
		Text = "", Font = S.F.titre, TextSize = 14, TextColor3 = T.noir, BackgroundTransparency = 0, BackgroundColor3 = T.cyan, Visible = false, ZIndex = 3 })
	S.arrondi(badge, 8)
	S.marge(badge, 0, 8, 0, 8)
	S.contour(badge, 1.5, NOIR, 0)
	-- bande de Noël : compteur des HOLLYQUILL + fin de l'événement
	local bande = S.cadre(b, { Position = UDim2.fromOffset(10, 104), Size = UDim2.new(1, -20, 0, 46), BackgroundColor3 = T.fond, Visible = false })
	S.arrondi(bande, 8)
	local trBande = S.contour(bande, 2, BLANC, 0)
	local d = C.RARETE.LIMITED.degrade
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]), ColorSequenceKeypoint.new(1, d[3]) })
	g.Parent = trBande
	local restants = S.texte(bande, { Position = UDim2.fromOffset(10, 3), Size = UDim2.new(1, -20, 0, 22), Text = "", Font = S.F.titre, TextSize = 16,
		TextColor3 = T.premium, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(restants, 1.5, NOIR, 0)
	local fin = S.texte(bande, { Position = UDim2.fromOffset(10, 24), Size = UDim2.new(1, -20, 0, 18), Text = "", Font = S.F.gras, TextSize = 13,
		TextXAlignment = Enum.TextXAlignment.Left })
	b.Activated:Connect(function()
		son("clic")
		choisir(c.id)
	end)
	tuiles[c.id] = { bouton = b, trait = trait, prix = prix, icone = icone, badge = badge, bande = bande, restants = restants, fin = fin }
end

local function construireEntete(parent, h)
	local e = S.cadre(parent, { Name = "Entete", Size = UDim2.new(1, 0, 0, h), BackgroundColor3 = T.carte })
	S.arrondi(e, 12)
	S.contour(e, 2, NOIR, 0.2)
	U.traitEntete = S.cadre(e, { Position = UDim2.fromOffset(14, 0), Size = UDim2.new(1, -28, 0, 3), BackgroundColor3 = T.accent })
	S.arrondi(U.traitEntete, 2)
	local tv = h - 20
	U.visuel = S.cadre(e, { Position = UDim2.fromOffset(10, 10), Size = UDim2.fromOffset(tv, tv), BackgroundColor3 = T.carte2 })
	S.arrondi(U.visuel, 10)
	local x = tv + 24
	U.nom = S.texte(e, { Position = UDim2.fromOffset(x, 12), Size = UDim2.new(1, -(x + 10), 0, 34), Text = "", Font = S.F.titre, TextSize = 30,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(U.nom, 2, NOIR, 0.1)
	U.accroche = S.texte(e, { Position = UDim2.fromOffset(x, 48), Size = UDim2.new(1, -(x + 10), 0, 20), Text = "", Font = S.F.gras, TextSize = 16,
		TextColor3 = T.gris, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	U.special = S.texte(e, { Position = UDim2.fromOffset(x, 72), Size = UDim2.new(1, -(x + 10), 0, 30), Text = "", Font = S.F.titre, TextSize = 24,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, Visible = false })
	S.peindreRarete(U.special, "LIMITED", "TextColor3")
	S.contourTexte(U.special, 2, NOIR, 0)
	U.fin = S.texte(e, { Position = UDim2.fromOffset(x, 102), Size = UDim2.new(1, -(x + 150), 0, 20), Text = "", Font = S.F.titre, TextSize = 14,
		TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Top, Visible = false })
	-- « YOU HAVE 2 »
	U.possede = S.cadre(e, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -12, 1, -12), Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = T.cyan, Visible = false })
	S.arrondi(U.possede, 8)
	S.contour(U.possede, 2, NOIR, 0)
	S.marge(U.possede, 0, 12, 0, 12)
	U.possedeTexte = S.texte(U.possede, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", Font = S.F.titre, TextSize = 15, TextColor3 = T.noir })
end

local function construireActions(parent, y)
	local h = S.tactile() and 54 or 48
	U.hBouton = h
	local a = S.cadre(parent, { Name = "Actions", Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 0, h + 30), BackgroundTransparency = 1 })
	local rang = S.cadre(a, { Size = UDim2.new(1, 0, 0, h), BackgroundTransparency = 1 })
	local l = S.liste(rang, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.rangBoutons = rang
	local function bouton(texte, couleur, ordre, taille)
		local b = S.boutonAction(rang, texte, couleur, { Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = ordre, TextSize = taille or 17 })
		S.marge(b, 0, 14, 0, 14)
		return b
	end
	U.bGratuit = bouton("OPEN FREE", T.cyan, 1)
	U.bPieces = bouton("OPEN", T.accent, 2)
	U.bRobux = bouton("OPEN - R$", T.vert, 3)
	U.bAcheterPieces = bouton("GET COINS", T.carte2, 4, 15)
	U.bAcheterPieces.TextColor3 = T.texte
	U.message = S.texte(a, { Position = UDim2.fromOffset(2, h + 6), Size = UDim2.new(1, -4, 0, 22), Text = "", Font = S.F.gras, TextSize = 15,
		TextColor3 = T.gris, TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true })
	U.bGratuit.Activated:Connect(clicGratuit)
	U.bPieces.Activated:Connect(clicPieces)
	U.bRobux.Activated:Connect(clicRobux)
	U.bAcheterPieces.Activated:Connect(function() ctx.ouvrir("boutique", { onglet = "COINS" }) end)
end

local function construireCotes(parent, y)
	local bloc = S.cadre(parent, { Name = "Cotes", Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -y), BackgroundColor3 = T.carte })
	S.arrondi(bloc, 12)
	U.cotesTrait = S.contour(bloc, 2, NOIR, 0.2)
	local titre = S.texte(bloc, { Position = UDim2.fromOffset(14, 8), Size = UDim2.new(0.5, -14, 0, 24), Text = "WHAT'S INSIDE  -  ODDS", Font = S.F.titre,
		TextSize = 18, TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(titre, 1.5, NOIR, 0.2)
	S.texte(bloc, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 11), Size = UDim2.new(0.5, -14, 0, 20), Text = "Your chances for each item. They add up to 100%.",
		Font = S.F.gras, TextSize = 12, TextColor3 = T.gris, TextXAlignment = Enum.TextXAlignment.Right, TextTruncate = Enum.TextTruncate.AtEnd })
	U.barre = S.cadre(bloc, { Position = UDim2.fromOffset(14, 38), Size = UDim2.new(1, -28, 0, 22), BackgroundColor3 = T.carte2, ClipsDescendants = true })
	S.arrondi(U.barre, 6)
	S.liste(U.barre, 0, true)
	U.liste = S.defilante(bloc, { Position = UDim2.fromOffset(8, 68), Size = UDim2.new(1, -16, 1, -76) })
	S.liste(U.liste, 6)
	S.marge(U.liste, 2, 4, 2, 2)
	U.cotesEtat = S.texte(bloc, { Position = UDim2.fromOffset(14, 72), Size = UDim2.new(1, -28, 0, 40), Text = "", Font = S.F.gras, TextSize = 16,
		TextColor3 = T.gris, TextWrapped = true, Visible = false })
	U.reessayer = S.boutonAction(bloc, "TRY AGAIN", T.carte2, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 118),
		Size = UDim2.fromOffset(180, U.hBouton), TextColor3 = T.texte, TextSize = 16, Visible = false })
	U.reessayer.Activated:Connect(function()
		if selection then chargerCotes(selection, true) end
	end)
end

local function construire(contenu)
	local tactile = S.tactile()
	-- gauche : les caisses
	U.gauche = S.defilante(contenu, { Size = UDim2.new(0.31, -6, 1, 0) })
	S.liste(U.gauche, 10)
	S.marge(U.gauche, 4, 8, 4, 4)
	for _, c in ipairs(C.CAISSES) do construireTuile(c) end
	-- droite : la caisse choisie, ses boutons, ses chances
	local droite = S.cadre(contenu, { Position = UDim2.new(0.31, 6, 0, 0), Size = UDim2.new(0.69, -6, 1, 0), BackgroundTransparency = 1 })
	local hEntete = tactile and 132 or 150
	construireEntete(droite, hEntete)
	construireActions(droite, hEntete + 10)
	construireCotes(droite, hEntete + 10 + U.hBouton + 30 + 4)
	construit = true
end

---------------------------------------------------------------------------
-- OUVERTURE / FERMETURE DU PANNEAU
---------------------------------------------------------------------------
local function demarrerBoucles()
	if not rendu then
		rendu = RunService.RenderStepped:Connect(function()
			if apercu3D then apercu3D.placer((os.clock() * 28) % 360) end
		end)
	end
	jeton += 1
	local monJeton = jeton
	task.spawn(function()
		-- compte à rebours de l'événement (en-tête et tuile de Noël), chaque seconde
		while estOuvert and monJeton == jeton do
			if Et.noelActif() then
				local c = C.CAISSE[selection or ""]
				if c and c.evenement == "noel" then U.fin.Text = texteFin() end
				for _, tu in pairs(tuiles) do
					if tu.bande.Visible then tu.fin.Text = texteFin() end
				end
			end
			task.wait(1)
		end
	end)
end

local function surOuvrir(args)
	if not construit then return end
	estOuvert = true
	cotes = {} -- chances rechargées à chaque ouverture du panneau
	args = type(args) == "table" and args or {}
	local vis = caissesVisibles()
	local cible = args.caisse
	if cible and table.find(vis, cible) then
		selection = cible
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
	U.gauche.CanvasPosition = Vector2.zero
	majVisuel()
	choisir(selection)
	if args.cotes then pulserCotes() end
	demarrerBoucles()
end

local function surFermer()
	estOuvert = false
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
	T = S.THEME
	P.enregistrer("caisses", {
		titre = "CRATES", largeur = 1150, hauteur = 740, couleur = T.accent,
		construire = function(contenu) construire(contenu) end,
		ouvrir = surOuvrir,
		fermer = surFermer,
	})
	Et.surChange(function()
		if not (construit and estOuvert) then return end
		-- la caisse choisie n'est plus là (fin de l'événement) : on passe à la 1re
		local vis = caissesVisibles()
		if selection and not table.find(vis, selection) and vis[1] then
			choisir(vis[1])
		end
		-- les HOLLYQUILL viennent de s'épuiser : les chances de Noël changent
		local n = Et.global.noel
		local restants = type(n) == "table" and tonumber(n.restants) or nil
		if restants ~= dernierRestants then
			local avant = dernierRestants
			dernierRestants = restants
			if avant ~= nil and restants == 0 and avant > 0 then chargerCotes("Noel", true) end
		end
		majTout()
	end)
end

return M
