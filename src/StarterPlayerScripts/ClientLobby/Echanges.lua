--[[
	SIX SHOTS — LOBBY : PROFILS ET ÉCHANGES (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-19
	Demande du user : « si on clique sur l'avatar de la personne on puisse voir son profil ou lui demander de faire un
	échange ». Serveur : ServerScriptService.Echanges (règles, vérifications, échange d'un bloc). Règles : LobbyCommun
	(C.ECHANGE, C.echangeable : pas les 5 Sheriffs de départ, pas le passe, pas le couteau Classic ; le Sheriff et le
	couteau d'un bundle s'échangent séparément ; pas de pièces).
	  - clic (souris) / tap (doigt) sur un autre joueur ou un bot du lobby : petit menu PROFILE / TRADE (PC : l'avatar
	    sous la souris s'entoure d'un liseré blanc) ;
	  - panneau « profil » : avatar 3D, niveau, stats, armes équipées, collection (doublons « x2 ») et bouton TRADE ;
	  - demande reçue : carte ACCEPT / DECLINE (20 s) à droite de l'écran, au-dessus des menus ;
	  - panneau « echange » : YOU OFFER / <NOM> OFFERS (8 skins au plus de chaque côté), mes skins échangeables en bas
	    (clic = ajouter, clic sur une carte de mon offre = la retirer), ACCEPT des deux côtés -> 5 s de compte à rebours
	    -> l'échange. Une offre qui change remet les deux ACCEPT à zéro (le serveur aussi). Fermer = annuler l'échange ;
	  - un bot : profil visible, il refuse les échanges (« isn't accepting trades right now »).
	Pendant un échange : attribut local EchangeOuvert (ClientLobby.PartieAuto : « occupé », le départ du match attend).
]]

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local GuiService = game:GetService("GuiService")

local joueur = Players.LocalPlayer

local M = {}
local ctx, C, S, Et, P

local BLANC = Color3.new(1, 1, 1)
local ORANGE = Color3.fromRGB(255, 140, 40)

local U = {}              -- interface
local session = nil       -- dernier état de l'échange ouvert (événements echangeOuvert / echangeMaj)
local monOffre = {}       -- mon offre { { g, id, num } } : changée tout de suite au clic, envoyée au serveur
local envoisEnCours = 0   -- offres envoyées dont le serveur n'a pas encore répondu
local jetonEnvoi = 0
local profil = { cible = nil, modele = nil, jeton = 0 }

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function texte(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = S.POLICE
	if ep ~= 0 then S.contourTexte(t, ep or 1.5, S.ENCRE, 0) end
	return t
end

local function tailleMax(t, max, min)
	local l = Instance.new("UITextSizeConstraint")
	l.MaxTextSize = max
	l.MinTextSize = min or 9
	l.Parent = t
	return t
end

local function vider(f)
	for _, ch in ipairs(f:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
end

local function echelleGui()
	local e = ctx.gui:FindFirstChildOfClass("UIScale")
	return e and e.Scale or 1
end

local function rangDe(id)
	local o = C.OBJET[id]
	local r = o and C.RARETE[o.rarete]
	return r and r.rang or 0
end

local function copieOffre(l)
	local res = {}
	for i, x in ipairs(type(l) == "table" and l or {}) do
		res[i] = { g = x.g, id = x.id, num = tonumber(x.num) }
	end
	return res
end

local function signature(l)
	local t = {}
	for _, x in ipairs(l or {}) do table.insert(t, tostring(x.g) .. ":" .. tostring(x.id) .. "#" .. tostring(x.num or "") .. "x" .. tostring(x.n or "")) end
	return table.concat(t, ",")
end

-- carte d'un exemplaire { g, id, num, n } : le Sheriff ou le couteau, son numéro, son nombre (« x2 »)
local function carte(parent, x, props)
	-- (2026-12-23) une COULEUR à 10 R$ le dit sur sa carte : elle porte la rareté de son skin, on ne doit pas pouvoir la faire
	-- passer pour lui dans un échange
	local opts = { genre = x.g == "K" and "Knife" or nil, bundle = false, quantite = x.n,
		marque = x.num and C.texteNumero(x.num) or (C.estCouleur(x.id) and "COLOR - 10 ROBUX") or false }
	for k, v in pairs(props or {}) do opts[k] = v end
	local c = S.carteObjet(parent, x.id, opts)
	-- le couteau d'un skin de Sheriff (ou le Sheriff d'un bundle) porte le même nom : une petite pastille les distingue
	local o = C.OBJET[x.id]
	if o and (x.g == "K" or o.couteau or C.paireDe(x.id)) then -- (2027-01-01) et le Sheriff assorti à un couteau
		S.etiquette(c.cadre, x.g == "K" and "KNIFE" or "SHERIFF", x.g == "K" and Color3.fromRGB(60, 140, 255) or Color3.fromRGB(84, 94, 128),
			{ Name = "Partie", Position = UDim2.fromOffset(6, 6), Size = UDim2.fromOffset(0, 20), ZIndex = 30 })
	end
	return c
end

---------------------------------------------------------------------------
-- QUI EST SOUS LA SOURIS / LE DOIGT
---------------------------------------------------------------------------
local paramsPerso = RaycastParams.new()
paramsPerso.FilterType = Enum.RaycastFilterType.Include
local paramsMur = RaycastParams.new()
paramsMur.FilterType = Enum.RaycastFilterType.Exclude

-- peut-on cliquer sur un avatar maintenant ? (au lobby, aucun menu ni écran par-dessus)
local function peutCliquer()
	if not ctx.dansLobby() or ctx.enAttente() then return false end
	if P.ouvert() then return false end
	for _, a in ipairs({ "UIOuverte", "VitrineOuverte", "OuvertureCaisse", "ChoixDepartOuvert", "ReglagesLobby" }) do
		if joueur:GetAttribute(a) == true then return false end
	end
	if ctx.gui:FindFirstChild("Confirmation") then return false end
	local ouv = ctx.modules.Ouverture
	if ouv and type(ouv.enCours) == "function" then
		local ok, r = pcall(ouv.enCours)
		if ok and r == true then return false end
	end
	return true
end

-- rayon -> { uid, nom, modele } (joueur) | { bot, nom, modele } (bot du lobby) | nil
local function cibleSous(rayon)
	local liste = {}
	for _, p in ipairs(Players:GetPlayers()) do
		if p ~= joueur and p.Character then table.insert(liste, p.Character) end
	end
	local bots = workspace:FindFirstChild("LobbyBots")
	if bots then table.insert(liste, bots) end
	if #liste == 0 then return nil end
	paramsPerso.FilterDescendantsInstances = liste
	local r = workspace:Raycast(rayon.Origin, rayon.Direction.Unit * C.ECHANGE.DISTANCE_CLIC, paramsPerso)
	if not r then return nil end
	-- un mur devant lui ? (les parties invisibles ou traversables ne cachent rien)
	local exclus = { joueur.Character }
	for _, x in ipairs(liste) do table.insert(exclus, x) end
	for _ = 1, 5 do
		paramsMur.FilterDescendantsInstances = exclus
		local m = workspace:Raycast(rayon.Origin, rayon.Direction.Unit * r.Distance, paramsMur)
		if not m then break end
		local inst = m.Instance
		if inst:IsA("BasePart") and inst.Transparency < 0.9 and inst.CanCollide then return nil end
		table.insert(exclus, inst)
	end
	local inst = r.Instance
	for _, p in ipairs(Players:GetPlayers()) do
		if p ~= joueur and p.Character and inst:IsDescendantOf(p.Character) then
			return { uid = p.UserId, nom = p.DisplayName, modele = p.Character }
		end
	end
	if bots and inst:IsDescendantOf(bots) then
		local m = inst
		while m.Parent and m.Parent ~= bots do m = m.Parent end
		local hum = m:FindFirstChildOfClass("Humanoid")
		return { bot = m.Name, nom = (hum and hum.DisplayName ~= "" and hum.DisplayName) or m.Name, modele = m }
	end
	return nil
end

---------------------------------------------------------------------------
-- DEMANDES
---------------------------------------------------------------------------
local function demanderEchange(cible)
	if cible == nil then return end
	task.spawn(function()
		local ok, res = Et.action("EchangeDemander", cible)
		if ok then
			if res ~= "open" then P.toast("Trade request sent!", true) end
		else
			P.toast(tostring(res or "Error"), false)
		end
	end)
end

---------------------------------------------------------------------------
-- MENU DE L'AVATAR (PROFILE / TRADE)
---------------------------------------------------------------------------
local function fermerMenu()
	if U.menu then
		local m = U.menu
		U.menu = nil
		if S.animerSortie then S.animerSortie(m, function() m:Destroy() end) else m:Destroy() end
	end
end

local ouvrirProfil -- (plus bas)

-- pos = position à l'écran de l'InputObject (sous la barre du haut de Roblox)
local function menuAvatar(cible, pos)
	fermerMenu()
	local e = echelleGui()
	local inset = GuiService:GetGuiInset()
	local vue = workspace.CurrentCamera.ViewportSize
	local largeur, hauteur = 230, 158
	local x = math.clamp((pos.X + inset.X) / e + 14, 8, vue.X / e - largeur - 8)
	local y = math.clamp((pos.Y + inset.Y) / e - 30, 8, vue.Y / e - hauteur - 8)
	local f = S.panneauSombre(U.dessus, { Name = "MenuAvatar", Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(largeur, hauteur),
		ZIndex = 70, Active = true })
	U.menu = f
	U.menuCible = cible
	U.menuDepuis = os.clock()
	local nom = S.titre(f, string.upper(cible.nom or ""), { Position = UDim2.fromOffset(12, 8), Size = UDim2.new(1, -24, 0, 34), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 71 })
	tailleMax(nom, 26)
	local hB = S.tactile() and 48 or 44
	local bProfil = S.boutonBleu(f, "PROFILE", { Position = UDim2.fromOffset(12, 48), Size = UDim2.new(1, -24, 0, hB), TextSize = 20, ZIndex = 71 })
	local bEchange = S.boutonOr(f, "TRADE", { Position = UDim2.fromOffset(12, 48 + hB + 8), Size = UDim2.new(1, -24, 0, hB), TextSize = 20, ZIndex = 71 })
	bProfil.Activated:Connect(function()
		fermerMenu()
		ouvrirProfil(cible)
	end)
	bEchange.Activated:Connect(function()
		fermerMenu()
		demanderEchange(cible.uid or cible.bot)
	end)
	if S.animerEntree then S.animerEntree(f, 0.9) end
	-- il disparaît tout seul au bout de 8 s
	task.delay(8, function()
		if U.menu == f then fermerMenu() end
	end)
end

---------------------------------------------------------------------------
-- PROFIL
---------------------------------------------------------------------------
local function modeleDe(cible)
	if type(cible) == "number" then
		local p = Players:GetPlayerByUserId(cible)
		return p and p.Character
	end
	for _, d in ipairs(type(cible) == "string" and { "LobbyBots", "ArenaBots" } or {}) do -- au lobby, sinon dans le match
		local m = workspace:FindFirstChild(d) and workspace[d]:FindFirstChild(cible)
		if m then return m end
	end
	return nil
end

-- l'avatar en 3D (copie immobile du personnage)
local function montrerAvatar(vp, modele)
	vp:ClearAllChildren()
	if not (modele and modele.Parent) then return false end
	local ancien = modele.Archivable
	modele.Archivable = true
	local ok, c = pcall(function() return modele:Clone() end)
	modele.Archivable = ancien
	if not ok or not c then return false end
	for _, d in ipairs(c:GetDescendants()) do
		if d:IsA("BaseScript") or d:IsA("Sound") or d:IsA("LayerCollector") or d:IsA("ParticleEmitter") or d:IsA("Highlight") or d:IsA("Trail")
			or d:IsA("Beam") or d:IsA("Light") or d:IsA("ForceField") or d:IsA("Tool") then
			d:Destroy()
		end
	end
	for _, d in ipairs(c:GetDescendants()) do
		if d:IsA("BasePart") then d.Anchored = true end
	end
	local hum = c:FindFirstChildOfClass("Humanoid")
	if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
	local monde = Instance.new("WorldModel")
	monde.Parent = vp
	c:PivotTo(CFrame.Angles(0, math.rad(-18), 0))
	c.Parent = monde
	local cf, taille = c:GetBoundingBox()
	local cam = Instance.new("Camera")
	cam.FieldOfView = 32
	cam.Parent = vp
	vp.CurrentCamera = cam
	local h = math.max(taille.Y, 3)
	local dist = (h * 0.5) / math.tan(math.rad(cam.FieldOfView / 2)) * 1.18
	cam.CFrame = CFrame.lookAt(cf.Position + Vector3.new(0, h * 0.04, -dist), cf.Position)
	vp.Ambient = Color3.fromRGB(165, 168, 180)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.35, -0.8, 1)
	return true
end

local STATS = { "KILLS", "K/D", "WINS", "BEST STREAK", "RANKED RP" }

local function construireProfil(contenu)
	-- à gauche, du bas vers le haut : bouton TRADE, raison (s'il ne peut pas), niveau / VIP, @pseudo, nom ; l'avatar
	-- prend le reste
	local hB = S.hauteurBouton(true)
	local gauche = S.encart(contenu, { Name = "Avatar", Size = UDim2.new(0.34, -8, 1, 0) })
	local yG = 14 + hB + 6
	U.pBouton = S.boutonOr(gauche, "TRADE", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -14), Size = UDim2.new(1, -28, 0, hB), TextSize = 24 })
	U.pRaison = S.sousTexte(gauche, "", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -yG), Size = UDim2.new(1, -28, 0, 18), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Center })
	tailleMax(U.pRaison, 15)
	yG += 22
	local tags = S.cadre(gauche, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -yG), Size = UDim2.new(1, -28, 0, 30), BackgroundTransparency = 1 })
	local lt = S.liste(tags, 8, true)
	lt.VerticalAlignment = Enum.VerticalAlignment.Center
	U.pNiv, U.pNivTxt = S.etiquette(tags, "TIER 1", S.THEME.bleu, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 28) })
	U.pVip = S.etiquette(tags, "VIP", S.THEME.dore, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), Visible = false })
	yG += 34
	U.pPseudo = S.sousTexte(gauche, "", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -yG), Size = UDim2.new(1, -28, 0, 20) })
	yG += 22
	U.pNom = S.titre(gauche, "", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -yG), Size = UDim2.new(1, -28, 0, 36), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.pNom, 32)
	yG += 38
	U.pVue = Instance.new("ViewportFrame")
	U.pVue.Name = "Vue"
	U.pVue.BackgroundTransparency = 1
	U.pVue.Position = UDim2.fromOffset(8, 8)
	U.pVue.Size = UDim2.new(1, -16, 1, -(yG + 8))
	U.pVue.Parent = gauche

	local droite = S.cadre(contenu, { Name = "Infos", Position = UDim2.new(0.34, 8, 0, 0), Size = UDim2.new(0.66, -8, 1, 0), BackgroundTransparency = 1 })
	local stats = S.cadre(droite, { Size = UDim2.new(1, 0, 0, 74), BackgroundTransparency = 1 })
	S.liste(stats, 8, true)
	U.pStats = {}
	for i, nom in ipairs(STATS) do
		local e = S.encart(stats, { LayoutOrder = i, Size = UDim2.new(0.2, -7, 1, 0) })
		local v = S.titre(e, "0", { Position = UDim2.fromOffset(4, 4), Size = UDim2.new(1, -8, 0.56, -4), TextScaled = true })
		tailleMax(v, 28)
		local l = S.sousTexte(e, nom, { Position = UDim2.fromScale(0, 0.58), Size = UDim2.new(1, -6, 0.42, -4), TextScaled = true,
			TextXAlignment = Enum.TextXAlignment.Center })
		tailleMax(l, 13, 6) -- (« BEST STREAK » traduit en entier, sur 2 lignes s'il le faut)
		S.marge(l, 0, 3, 0, 3)
		U.pStats[i] = v
	end
	local tEquipe = S.titreSection(droite, "EQUIPPED", { Position = UDim2.fromOffset(0, 84) })
	U.pEquipe = S.cadre(droite, { Position = UDim2.fromOffset(0, 112), Size = UDim2.new(1, 0, 0, 148), BackgroundTransparency = 1 })
	local grilleEq = S.grille(U.pEquipe, UDim2.fromOffset(116, 146), UDim2.fromOffset(10, 10))
	U.pColTitre = S.titreSection(droite, "COLLECTION", { Position = UDim2.fromOffset(0, 270) })
	U.pCol = S.defilante(droite, { Position = UDim2.fromOffset(0, 298), Size = UDim2.new(1, 0, 1, -298) })
	S.marge(U.pCol, 4, 10, 4, 4)
	local grilleCol = S.grille(U.pCol, UDim2.fromOffset(116, 146), UDim2.fromOffset(8, 8))
	U.pChargement = S.sousTexte(droite, "Loading...", { Position = UDim2.fromOffset(0, 300), Size = UDim2.new(1, 0, 0, 24), Visible = false })
	-- mise en page selon la place (petit écran : ~400 unités de haut au lieu de ~630) : cartes plus petites
	-- (petit écran, téléphone en paysage : ~250 unités de haut) mode COMPACT : armes équipées et collection sur UNE rangée,
	-- la collection défile de gauche à droite
	local function placer()
		local H = droite.AbsoluteSize.Y / echelleGui()
		if H <= 1 then return end
		local hS = H < 520 and 60 or 74
		stats.Size = UDim2.new(1, 0, 0, hS)
		tEquipe.Position = UDim2.fromOffset(0, hS + 8)
		local compact = H < 420
		if compact then
			local hRang = math.max(60, math.floor(H - (hS + 36) - 4))
			local hC = math.clamp(hRang - 12, 60, 146)
			local lC = math.floor(hC * 116 / 146)
			local lEq = 2 * lC + 10
			U.pEquipe.Position = UDim2.fromOffset(0, hS + 36)
			U.pEquipe.Size = UDim2.new(0, lEq, 0, hRang)
			grilleEq.CellSize = UDim2.fromOffset(lC, hC)
			U.pColTitre.Position = UDim2.fromOffset(lEq + 14, hS + 8)
			U.pCol.Position = UDim2.fromOffset(lEq + 14, hS + 36)
			U.pCol.Size = UDim2.new(1, -(lEq + 14), 0, hRang)
			U.pChargement.Position = UDim2.fromOffset(lEq + 14, hS + 40)
			U.pCol.ScrollingDirection = Enum.ScrollingDirection.X
			U.pCol.AutomaticCanvasSize = Enum.AutomaticSize.X
			grilleCol.FillDirection = Enum.FillDirection.Vertical
			grilleCol.FillDirectionMaxCells = 1
			grilleCol.CellSize = UDim2.fromOffset(lC, hC)
			return
		end
		local hEq = math.clamp(math.floor(H * 0.3), 96, 146)
		U.pEquipe.Position = UDim2.fromOffset(0, hS + 36)
		U.pEquipe.Size = UDim2.new(1, 0, 0, hEq)
		grilleEq.CellSize = UDim2.fromOffset(math.floor(hEq * 116 / 146), hEq)
		local yCol = hS + 36 + hEq + 8
		U.pColTitre.Position = UDim2.fromOffset(0, yCol)
		U.pCol.Position = UDim2.fromOffset(0, yCol + 28)
		U.pCol.Size = UDim2.new(1, 0, 1, -(yCol + 28))
		U.pChargement.Position = UDim2.fromOffset(0, yCol + 30)
		U.pCol.ScrollingDirection = Enum.ScrollingDirection.Y
		U.pCol.AutomaticCanvasSize = Enum.AutomaticSize.Y
		grilleCol.FillDirection = Enum.FillDirection.Horizontal
		grilleCol.FillDirectionMaxCells = 0
		local hC = math.clamp(math.floor(H - (yCol + 28) - 16), 90, 146)
		grilleCol.CellSize = UDim2.fromOffset(math.floor(hC * 116 / 146), hC)
	end
	droite:GetPropertyChangedSignal("AbsoluteSize"):Connect(placer)
	task.defer(placer)
	U.pBouton.Activated:Connect(function()
		if U.pBouton:GetAttribute("Desactive") == true then return end
		local cible = profil.cible
		P.fermer()
		demanderEchange(cible)
	end)
end

local function remplirProfil(prof)
	U.pChargement.Visible = false
	U.pNom.Text = string.upper(tostring(prof.nom or ""))
	U.pPseudo.Text = "@" .. tostring(prof.pseudo or prof.nom or "")
	U.pNivTxt.Text = "TIER " .. tostring(prof.niv or 1) -- (2026-12-23, demande du user : « palier », pas « niveau »)
	U.pVip.Visible = prof.vip == true
	local kills, morts = tonumber(prof.kills) or 0, tonumber(prof.morts) or 0
	local kd = morts > 0 and (kills / morts) or kills
	local valeurs = { C.formater(kills), string.format("%.2f", kd), C.formater(tonumber(prof.victoires) or 0), C.formater(tonumber(prof.serie) or 0),
		prof.rp and C.formater(tonumber(prof.rp) or 0) or "-" }
	for i, v in ipairs(valeurs) do U.pStats[i].Text = v end
	-- ses armes en main
	vider(U.pEquipe)
	local col = type(prof.col) == "table" and prof.col or {}
	local function numDe(g, id)
		id = C.OBJET[id] and C.OBJET[id].base or id -- (2026-12-23) une couleur porte le numéro de son skin de base (« #37 »)
		for _, e in ipairs(col) do
			if e.g == g and e.id == id and type(e.nums) == "table" then return e.nums[1] end
		end
		return nil
	end
	if prof.skin and C.OBJET[prof.skin] then
		carte(U.pEquipe, { g = "S", id = prof.skin, num = numDe("S", prof.skin) }, { Size = UDim2.fromOffset(116, 146), LayoutOrder = 1 })
	end
	local k = prof.couteau or C.COUTEAU_CLASSIC
	carte(U.pEquipe, { g = "K", id = k, num = numDe("K", k) }, { Size = UDim2.fromOffset(116, 146), LayoutOrder = 2 })
	-- sa collection : de la plus rare à la plus commune
	vider(U.pCol)
	local liste = table.clone(col)
	local ordre = {}
	for i, o in ipairs(C.OBJETS) do ordre[o.id] = i end
	table.sort(liste, function(a, b)
		local ra, rb = rangDe(a.id), rangDe(b.id)
		if ra ~= rb then return ra > rb end
		if a.id ~= b.id then return (ordre[a.id] or 999) < (ordre[b.id] or 999) end
		return a.g == "S" and b.g ~= "S"
	end)
	local n = 0
	for i, e in ipairs(liste) do
		if C.OBJET[e.id] then
			n += tonumber(e.n) or 1
			carte(U.pCol, { g = e.g, id = e.id, num = type(e.nums) == "table" and e.nums[1] or nil, n = e.n }, { LayoutOrder = i })
		end
	end
	U.pColTitre.Text = "COLLECTION (" .. n .. ")"
	-- bouton TRADE : un bot refuse lui-même (le serveur répond), un joueur qui ne peut pas : la raison
	U.pBouton.Visible = prof.moi ~= true
	local peut = prof.bot == true or prof.peut == true
	S.desactiver(U.pBouton, not peut, "TRADE")
	U.pRaison.Text = (not peut and prof.raison and prof.raison ~= "bot") and tostring(prof.raison) or ""
end

local function chargerProfil()
	profil.jeton += 1
	local mon = profil.jeton
	U.pChargement.Visible = true
	vider(U.pCol)
	vider(U.pEquipe)
	U.pNom.Text = ""
	U.pPseudo.Text = ""
	for _, v in ipairs(U.pStats) do v.Text = "" end
	U.pBouton.Visible = false
	U.pRaison.Text = ""
	montrerAvatar(U.pVue, profil.modele or modeleDe(profil.cible))
	task.spawn(function()
		local ok, prof = Et.action("Profil", profil.cible)
		if mon ~= profil.jeton or P.ouvert() ~= "profil" then return end
		if not ok or type(prof) ~= "table" then
			U.pChargement.Text = tostring(prof or "Error")
			return
		end
		remplirProfil(prof)
	end)
end

ouvrirProfil = function(cible)
	profil.cible = cible.uid or cible.bot
	profil.modele = cible.modele
	P.ouvrir("profil")
end

---------------------------------------------------------------------------
-- DEMANDE REÇUE (carte ACCEPT / DECLINE)
---------------------------------------------------------------------------
local function construirePile()
	U.pile = S.cadre(U.dessus, { Name = "DemandesEchange", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -18, 0.42, 0),
		Size = UDim2.fromOffset(390, 420), BackgroundTransparency = 1, ZIndex = 75 })
	local l = S.liste(U.pile, 10)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.demandes = {}
end

local function carteDemande(t)
	local uid = tonumber(t.uid)
	if not uid then return end
	if U.demandes[uid] then U.demandes[uid]:Destroy() end
	local duree = tonumber(t.duree) or C.ECHANGE.DEMANDE_EXPIRE
	local f = S.panneauSombre(U.pile, { Name = "Demande", Size = UDim2.fromOffset(390, 136), ZIndex = 76, Active = true })
	U.demandes[uid] = f
	S.titreSection(f, "TRADE REQUEST", { Position = UDim2.fromOffset(16, 10), Size = UDim2.new(1, -32, 0, 24), ZIndex = 77 })
	local q = texte(f, { Position = UDim2.fromOffset(16, 36), Size = UDim2.new(1, -32, 0, 26), Text = tostring(t.nom) .. " wants to trade with you",
		TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 77 })
	tailleMax(q, 19)
	local hB = S.tactile() and 46 or 42
	local oui = S.boutonVert(f, "ACCEPT", { Position = UDim2.new(0, 16, 1, -(hB + 18)), Size = UDim2.new(0.5, -22, 0, hB), TextSize = 20, ZIndex = 77 })
	local non = S.boutonGris(f, "DECLINE", { Position = UDim2.new(0.5, 6, 1, -(hB + 18)), Size = UDim2.new(0.5, -22, 0, hB), TextSize = 20, ZIndex = 77 })
	local barre = S.cadre(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -8), Size = UDim2.new(1, -32, 0, 4),
		BackgroundColor3 = S.THEME.dore, ZIndex = 77 })
	S.arrondi(barre, 2)
	S.tween(barre, duree, { Size = UDim2.new(0, 0, 0, 4) }, Enum.EasingStyle.Linear)
	if S.animerEntree then S.animerEntree(f, 0.85) end
	S.son("Texte_Pop")
	local fini = false
	local function fermer()
		if fini then return end
		fini = true
		if U.demandes[uid] == f then U.demandes[uid] = nil end
		if S.animerSortie then S.animerSortie(f, function() f:Destroy() end) else f:Destroy() end
	end
	oui.Activated:Connect(function()
		if fini then return end
		fermer()
		task.spawn(function()
			local ok, res = Et.action("EchangeRepondre", uid, true)
			if not ok then P.toast(tostring(res or "Error"), false) end
		end)
	end)
	non.Activated:Connect(function()
		if fini then return end
		fermer()
		task.spawn(Et.action, "EchangeRepondre", uid, false)
	end)
	task.delay(duree, fermer)
end

---------------------------------------------------------------------------
-- ÉCHANGE
---------------------------------------------------------------------------
local majEchange -- (plus bas)

-- combien de cet exemplaire sont déjà dans mon offre (et lesquels des numérotés)
local function dansMonOffre(g, id)
	local n, nums, nNums = 0, {}, 0
	for _, x in ipairs(monOffre) do
		if x.g == g and x.id == id then
			n += 1
			if x.num then
				nums[x.num] = (nums[x.num] or 0) + 1 -- (2026-12-22) plusieurs exemplaires d'admin portent le même #000
				nNums += 1
			end
		end
	end
	return n, nums, nNums
end

-- mes skins échangeables pas encore offerts : { { g, id, n (restants), num (le prochain ajouté) } }
local function disponibles()
	local res = {}
	for i, o in ipairs(C.OBJETS) do
		for _, g in ipairs({ "S", "K" }) do
			if C.echangeable(g, o.id) and not Et.aVenir(o.id) then -- (2026-12-31) pas avant sa sortie
				local n = Et.nombre(g, o.id) - Et.lies(g, o.id) -- (2026-12-23) les exemplaires liés restent à lui
				if n > 0 then
					local pris, numsPris, nNumsPris = dansMonOffre(g, o.id)
					local reste = n - pris
					if reste > 0 then
						-- le prochain ajouté : un exemplaire sans numéro d'abord, puis le plus petit numéro pas encore offert
						local nums = Et.numeros(g, o.id)
						local sansNum = n - #nums
						local prochain = nil
						if pris - nNumsPris >= sansNum then
							for _, x in ipairs(nums) do
								if (numsPris[x] or 0) <= 0 then
									prochain = x
									break
								end
								numsPris[x] -= 1
							end
						end
						table.insert(res, { g = g, id = o.id, n = reste, num = prochain, ordre = i })
					end
				end
			end
		end
	end
	table.sort(res, function(a, b)
		local ra, rb = rangDe(a.id), rangDe(b.id)
		if ra ~= rb then return ra > rb end
		if a.ordre ~= b.ordre then return a.ordre < b.ordre end
		return a.g == "S" and b.g ~= "S"
	end)
	return res
end

local function envoyerOffre()
	jetonEnvoi += 1
	local mon = jetonEnvoi
	envoisEnCours += 1
	majEchange()
	task.delay(0.15, function()
		if mon ~= jetonEnvoi or not session then
			envoisEnCours = math.max(0, envoisEnCours - 1)
			if not session then return end
			majEchange()
			return
		end
		local ok, res = Et.action("EchangeOffre", copieOffre(monOffre))
		envoisEnCours = math.max(0, envoisEnCours - 1)
		if not ok then
			P.toast(tostring(res or "Error"), false)
			if session then monOffre = copieOffre(session.moi and session.moi.offre) end
		end
		if session then majEchange() end
	end)
end

local function ajouter(x)
	if not session then return end
	if #monOffre >= C.ECHANGE.MAX_OBJETS then
		P.toast(C.ECHANGE.MAX_OBJETS .. " skins max per trade", false)
		return
	end
	table.insert(monOffre, { g = x.g, id = x.id, num = x.num })
	envoyerOffre()
end

local function retirer(i)
	if not session or not monOffre[i] then return end
	table.remove(monOffre, i)
	envoyerOffre()
end

local function construireEchange(contenu)
	local hHaut = 340 -- (refait à chaque changement de taille : voir placer, plus bas)
	U.cotes = {}
	for i, qui in ipairs({ "moi", "lui" }) do
		local e = S.encart(contenu, { Name = qui == "moi" and "MonOffre" or "SonOffre", Position = UDim2.new((i - 1) * 0.5, i == 1 and 0 or 6, 0, 0),
			Size = UDim2.new(0.5, -6, 0, hHaut) })
		local t = S.titreSection(e, qui == "moi" and "YOU OFFER" or "THEY OFFER", { Position = UDim2.fromOffset(14, 8), Size = UDim2.new(1, -160, 0, 26),
			TextScaled = true })
		tailleMax(t, 20)
		local pret, pretTxt = S.etiquette(e, "NOT READY", S.THEME.grisBouton, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 8),
			Size = UDim2.fromOffset(0, 26) })
		local grille = S.cadre(e, { Name = "Cases", Position = UDim2.fromOffset(12, 42), Size = UDim2.new(1, -24, 1, -52), BackgroundTransparency = 1 })
		S.grille(grille, UDim2.new(0.25, -6, 0.5, -4), UDim2.fromOffset(8, 8))
		local cases = {}
		for k = 1, C.ECHANGE.MAX_OBJETS do
			local c = S.cadre(grille, { Name = "Case" .. k, LayoutOrder = k, BackgroundColor3 = S.THEME.carte2, BackgroundTransparency = 0.7 })
			S.arrondi(c, S.RAYON.carte)
			S.contour(c, 1.5, BLANC, 0.88)
			cases[k] = c
		end
		local trait = e:FindFirstChild("Lisere")
		U.cotes[qui] = { encart = e, titre = t, pret = pret, pretTxt = pretTxt, cases = cases, trait = trait, sig = nil }
	end
	U.bandeau = texte(contenu, { Position = UDim2.fromOffset(0, hHaut + 8), Size = UDim2.new(1, 0, 0, 30), Text = "", TextScaled = true,
		TextColor3 = S.THEME.dore }, 1.8)
	tailleMax(U.bandeau, 22)
	local yBas = hHaut + 46
	local bas = S.encart(contenu, { Name = "MesSkins", Position = UDim2.fromOffset(0, yBas), Size = UDim2.new(1, -266, 1, -yBas) })
	S.titreSection(bas, "YOUR TRADABLE SKINS", { Position = UDim2.fromOffset(14, 6), Size = UDim2.new(1, -28, 0, 24) })
	U.inv = S.defilante(bas, { Position = UDim2.fromOffset(8, 34), Size = UDim2.new(1, -16, 1, -38) }, true)
	S.marge(U.inv, 2, 4, 6, 4)
	S.liste(U.inv, 8, true)
	U.invVide = S.sousTexte(bas, "No skins to trade yet. Skins from crates can be traded (not the starter, Battle Pass or gift skins).",
		{ Position = UDim2.fromOffset(14, 40), Size = UDim2.new(1, -28, 0, 48), TextWrapped = true, Visible = false })
	U.invSig = nil
	local col = S.cadre(contenu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, yBas), Size = UDim2.new(0, 254, 1, -yBas),
		BackgroundTransparency = 1 })
	U.bAccepter = S.boutonVert(col, "ACCEPT", { Size = UDim2.new(1, 0, 0, 60), TextSize = 26 })
	U.bAnnuler = S.boutonGris(col, "CANCEL TRADE", { Position = UDim2.fromOffset(0, 70), Size = UDim2.new(1, 0, 0, 48), TextSize = 20 })
	U.bAnnuler:SetAttribute("SonBouton", "Retour")
	local avert = S.sousTexte(col, "Trades are final. Check what you get!", { Position = UDim2.fromOffset(0, 126), Size = UDim2.new(1, 0, 0, 40), TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Center, TextSize = 14 })
	-- mise en page selon la place (petit écran : la fenêtre prend 90 % de l'écran, il reste ~400 unités de haut au lieu
	-- de ~630) : les offres prennent un peu plus de la moitié, mes skins et les boutons le reste
	local function placer()
		local e = echelleGui()
		local H = contenu.AbsoluteSize.Y / e
		if H <= 1 then return end
		hHaut = math.clamp(math.floor(H * 0.54), 150, 340)
		for _, cote in pairs(U.cotes) do cote.encart.Size = UDim2.new(0.5, -6, 0, hHaut) end
		U.bandeau.Position = UDim2.fromOffset(0, hHaut + 8)
		yBas = hHaut + 46
		local hBas = H - yBas
		bas.Position = UDim2.fromOffset(0, yBas)
		bas.Size = UDim2.new(1, -266, 1, -yBas)
		col.Position = UDim2.new(1, 0, 0, yBas)
		col.Size = UDim2.new(0, 254, 1, -yBas)
		local hA = math.clamp(math.floor(hBas * 0.42), 40, 60)
		local hC = math.clamp(math.floor(hBas * 0.3), 34, 48)
		U.bAccepter.Size = UDim2.new(1, 0, 0, hA)
		U.bAnnuler.Position = UDim2.fromOffset(0, hA + 8)
		U.bAnnuler.Size = UDim2.new(1, 0, 0, hC)
		avert.Position = UDim2.fromOffset(0, hA + hC + 14)
		avert.Visible = hBas - (hA + hC + 14) >= 30
		-- cartes de mes skins : toute la hauteur de la bande
		local hCarte = math.clamp(math.floor(hBas - 46), 70, 144)
		U.invTaille = UDim2.fromOffset(math.floor(hCarte * 114 / 144), hCarte)
		for _, c in ipairs(U.inv:GetChildren()) do
			if c:IsA("GuiObject") then c.Size = U.invTaille end
		end
	end
	contenu:GetPropertyChangedSignal("AbsoluteSize"):Connect(placer)
	task.defer(placer)
	U.bAccepter.Activated:Connect(function()
		if not session or U.bAccepter:GetAttribute("Desactive") == true then return end
		local oui = not (session.moi and session.moi.pret)
		local v = session.v
		S.desactiver(U.bAccepter, true, "...")
		task.spawn(function()
			local ok, res = Et.action("EchangePret", v, oui)
			if not ok then P.toast(tostring(res or "Error"), false) end
			if session then majEchange() end
		end)
	end)
	U.bAnnuler.Activated:Connect(function()
		P.fermer() -- (fermer = annuler l'échange)
	end)
end

local function dessinerCote(qui, offre, cliquable)
	local cote = U.cotes[qui]
	local sig = signature(offre)
	if sig == cote.sig then return false end
	local avant = cote.sig
	cote.sig = sig
	for _, c in ipairs(cote.cases) do vider(c) end
	for i = 1, C.ECHANGE.MAX_OBJETS do
		local x = offre[i]
		if x and C.OBJET[x.id] then
			carte(cote.cases[i], x, { Size = UDim2.fromScale(1, 1), surClic = cliquable and function() retirer(i) end or nil })
		end
	end
	return avant ~= nil
end

local function majInventaire()
	local liste = disponibles()
	local sig = signature(liste)
	if sig == U.invSig then return end
	U.invSig = sig
	vider(U.inv)
	U.invVide.Visible = #liste == 0 and #monOffre == 0
	for i, x in ipairs(liste) do
		carte(U.inv, x, { Size = U.invTaille or UDim2.fromOffset(114, 144), LayoutOrder = i, surClic = function() ajouter(x) end })
	end
end

local function pretVisuel(cote, pret)
	cote.pret.BackgroundColor3 = pret and S.THEME.vertBas or S.THEME.grisBouton
	cote.pretTxt.Text = pret and "READY" or "NOT READY"
end

majEchange = function()
	if not session or not U.cotes then return end
	local lui = session.lui or {}
	local moi = session.moi or {}
	local nomLui = string.upper(tostring(lui.nom or ""))
	U.cotes.lui.titre.Text = nomLui .. " OFFERS"
	pretVisuel(U.cotes.moi, moi.pret == true)
	pretVisuel(U.cotes.lui, lui.pret == true)
	dessinerCote("moi", monOffre, true)
	if dessinerCote("lui", copieOffre(lui.offre), false) then
		-- son offre a changé : on le voit (contour orange qui s'efface)
		local tr = U.cotes.lui.trait
		if tr then
			tr.Color = ORANGE
			tr.Transparency = 0
			tr.Thickness = 3
			S.tween(tr, 1.2, { Transparency = 0.9, Thickness = 1.5 })
			task.delay(1.2, function() if tr.Parent then tr.Color = BLANC end end)
		end
		S.son("Texte_Pop")
	end
	majInventaire()
	-- bouton ACCEPT
	local vide = #monOffre == 0 and #(lui.offre or {}) == 0
	local attente = envoisEnCours > 0
	if moi.pret then
		S.desactiver(U.bAccepter, attente, "UNDO ACCEPT")
	else
		S.desactiver(U.bAccepter, vide or attente, "ACCEPT")
	end
	-- bandeau
	if session.fin then
		local reste = math.max(0, math.ceil(session.fin - workspace:GetServerTimeNow()))
		U.bandeau.Text = "TRADING IN " .. reste .. "..."
		U.bandeau.TextColor3 = S.THEME.vertHaut
	elseif vide then
		U.bandeau.Text = "Choose your skins below to add them to the trade."
		U.bandeau.TextColor3 = S.THEME.gris
	elseif moi.pret and not lui.pret then
		U.bandeau.Text = "Waiting for " .. tostring(lui.nom or "") .. " to accept..."
		U.bandeau.TextColor3 = S.THEME.gris
	elseif lui.pret and not moi.pret then
		U.bandeau.Text = tostring(lui.nom or "") .. " accepted. Your turn!"
		U.bandeau.TextColor3 = S.THEME.dore
	else
		U.bandeau.Text = "Check both offers, then press ACCEPT."
		U.bandeau.TextColor3 = S.THEME.dore
	end
end

-- fin de l'échange (fait, annulé) : le panneau se ferme sans rien renvoyer au serveur
local function finSession()
	session = nil
	monOffre = {}
	envoisEnCours = 0
	jetonEnvoi += 1
	joueur:SetAttribute("EchangeOuvert", nil)
	if P.ouvert() == "echange" then P.fermer(true) end
end

-- écran « TRADE COMPLETE! » : ce qu'il a reçu
local function recap(t)
	local fond = Instance.new("TextButton")
	fond.Name = "RecapEchange"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(8, 10, 20)
	fond.BackgroundTransparency = 0.4
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 85
	fond.Parent = U.dessus
	local recu = type(t.recu) == "table" and t.recu or {}
	local donne = type(t.donne) == "table" and t.donne or {}
	local boite = S.panneauSombre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(640, 390),
		BackgroundTransparency = 0.03, ZIndex = 86, Active = true })
	if S.animerEntree then S.animerEntree(boite) end
	S.titre(boite, "TRADE COMPLETE!", { Position = UDim2.fromOffset(22, 16), Size = UDim2.new(1, -44, 0, 40), TextSize = 32, TextColor3 = S.THEME.vertHaut })
	S.sousTexte(boite, "With " .. tostring(t.nom or ""), { Position = UDim2.fromOffset(22, 58), Size = UDim2.new(1, -44, 0, 20) })
	S.titreSection(boite, "YOU GOT", { Position = UDim2.fromOffset(22, 86), Size = UDim2.new(1, -44, 0, 24) })
	local rang = S.defilante(boite, { Position = UDim2.fromOffset(18, 114), Size = UDim2.new(1, -36, 0, 158) }, true)
	S.liste(rang, 8, true)
	if #recu == 0 then
		S.sousTexte(rang, "Nothing (it was a gift)", { Size = UDim2.fromOffset(400, 30) })
	end
	for i, x in ipairs(recu) do
		carte(rang, { g = x.g, id = x.id, num = x.num }, { Size = UDim2.fromOffset(114, 144), LayoutOrder = i })
	end
	S.sousTexte(boite, "You gave " .. #donne .. " skin(s).", { Position = UDim2.fromOffset(22, 278), Size = UDim2.new(1, -44, 0, 20) })
	local hB = S.tactile() and 56 or 52
	local ok = S.boutonVert(boite, "OK", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -16), Size = UDim2.fromOffset(220, hB), TextSize = 24 })
	local fini = false
	local function fermer()
		if fini then return end
		fini = true
		S.tween(fond, 0.12, { BackgroundTransparency = 1 })
		if S.animerSortie then S.animerSortie(boite, function() fond:Destroy() end) else fond:Destroy() end
	end
	ok.Activated:Connect(fermer)
	S.clicDehors(fond, boite, fermer)
	S.son(#recu > 0 and "Reclamer" or "Achat")
end

---------------------------------------------------------------------------
-- ÉVÉNEMENTS DU SERVEUR
---------------------------------------------------------------------------
local RAISONS_REFUS = {
	bot = "{1} isn't accepting trades right now",
	refus = "{1} declined your trade",
	expire = "{1} didn't answer",
	occupe = "{1} is busy right now",
}
local function remplacer(modele, nom)
	return (string.gsub(modele, "{1}", function() return tostring(nom or "") end))
end

local function brancherEvenements()
	Et.surEvt("echangeDemande", function(t)
		if not ctx.dansLobby() then return end
		carteDemande(t)
	end)
	Et.surEvt("echangeRefus", function(t)
		P.toast(remplacer(RAISONS_REFUS[t.raison] or "{1} declined your trade", t.nom), false)
	end)
	Et.surEvt("echangeOuvert", function(t)
		session = t
		monOffre = copieOffre(t.moi and t.moi.offre)
		envoisEnCours = 0
		if U.cotes then
			U.cotes.moi.sig, U.cotes.lui.sig, U.invSig = nil, nil, nil
		end
		joueur:SetAttribute("EchangeOuvert", true)
		fermerMenu()
		-- la carte de demande de ce joueur n'a plus lieu d'être
		local uid = t.lui and tonumber(t.lui.uid)
		if uid and U.demandes[uid] then
			U.demandes[uid]:Destroy()
			U.demandes[uid] = nil
		end
		P.ouvrir("echange")
		S.son("Ouvrir")
	end)
	Et.surEvt("echangeMaj", function(t)
		if not session or t.id ~= session.id then return end
		session = t
		if envoisEnCours == 0 then monOffre = copieOffre(t.moi and t.moi.offre) end
		majEchange()
	end)
	Et.surEvt("echangeFerme", function(t)
		if session and t.id ~= session.id then return end
		local avait = session ~= nil
		finSession()
		if not avait then return end
		local msg
		if t.raison == "cancel" then
			msg = t.moi and "Trade cancelled" or remplacer("{1} cancelled the trade", t.par)
		elseif t.raison == "left" then
			msg = remplacer("{1} left the game", t.par)
		elseif t.raison == "match" then
			msg = "Trade cancelled: the match started"
		elseif t.raison == "idle" then
			msg = "Trade closed (no activity)"
		else
			msg = "Trade cancelled: an offer changed"
		end
		P.toast(msg, false)
	end)
	Et.surEvt("echangeFini", function(t)
		finSession()
		recap(t)
	end)
end

---------------------------------------------------------------------------
-- CLIC ET SURVOL DES AVATARS
---------------------------------------------------------------------------
local function brancherClics()
	-- PC : clic gauche bref, sans glisser (glisser = tourner la caméra)
	local debut = nil
	UserInputService.InputBegan:Connect(function(input, traite)
		local t = input.UserInputType
		if t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch then return end
		-- un clic ailleurs que sur le petit menu le ferme
		if U.menu and os.clock() - (U.menuDepuis or 0) > 0.15 then
			local inset = GuiService:GetGuiInset()
			local p = Vector2.new(input.Position.X, input.Position.Y) + inset
			local a, s = U.menu.AbsolutePosition, U.menu.AbsoluteSize
			if p.X < a.X or p.Y < a.Y or p.X > a.X + s.X or p.Y > a.Y + s.Y then fermerMenu() end
		end
		if traite or t ~= Enum.UserInputType.MouseButton1 then return end
		debut = { pos = Vector2.new(input.Position.X, input.Position.Y), t = os.clock() }
	end)
	UserInputService.InputEnded:Connect(function(input, traite)
		if input.UserInputType ~= Enum.UserInputType.MouseButton1 or not debut then return end
		local d = debut
		debut = nil
		if traite or os.clock() - d.t > 0.4 then return end
		local pos = Vector2.new(input.Position.X, input.Position.Y)
		if (pos - d.pos).Magnitude > 8 then return end
		if not peutCliquer() then return end
		local cible = cibleSous(workspace.CurrentCamera:ScreenPointToRay(pos.X, pos.Y))
		if cible then menuAvatar(cible, pos) end
	end)
	-- doigt : un tap dans le monde (pas sur un bouton)
	UserInputService.TouchTapInWorld:Connect(function(pos, traite)
		if traite or not peutCliquer() then return end
		local cible = cibleSous(workspace.CurrentCamera:ScreenPointToRay(pos.X, pos.Y))
		if cible then menuAvatar(cible, pos) end
	end)
	-- PC : liseré blanc autour de l'avatar sous la souris
	if not UserInputService.MouseEnabled then return end
	local h = Instance.new("Highlight")
	h.Name = "SurvolAvatar"
	h.FillTransparency = 1
	h.OutlineColor = BLANC
	h.OutlineTransparency = 0.15
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Enabled = false
	h.Parent = workspace.CurrentCamera -- (objet local au client)
	local prochain = 0
	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		if now < prochain then return end
		prochain = now + 0.1
		local cible = nil
		if peutCliquer() and not UserInputService:GetFocusedTextBox() then
			local m = UserInputService:GetMouseLocation()
			cible = cibleSous(workspace.CurrentCamera:ViewportPointToRay(m.X, m.Y))
		end
		local modele = U.menu and U.menuCible and U.menuCible.modele or (cible and cible.modele)
		if modele and modele.Parent then
			h.Adornee = modele
			h.Enabled = true
		else
			h.Enabled = false
			h.Adornee = nil
		end
	end)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	P.enregistrer("profil", {
		titre = "PROFILE", icone = "menu_profil", largeur = 1080, hauteur = 700, couleur = S.THEME.bleu,
		construire = function(contenu) construireProfil(contenu) end,
		ouvrir = function() chargerProfil() end,
		fermer = function()
			profil.jeton += 1
			if U.pVue then U.pVue:ClearAllChildren() end
		end,
	})
	P.enregistrer("echange", {
		titre = "TRADE", icone = "menu_echange", largeur = 1120, hauteur = 720, couleur = S.THEME.dore,
		construire = function(contenu) construireEchange(contenu) end,
		ouvrir = function()
			if not session then
				task.defer(function() if P.ouvert() == "echange" and not session then P.fermer(true) end end)
				return
			end
			joueur:SetAttribute("EchangeOuvert", true)
			majEchange()
		end,
		fermer = function()
			-- fermer le panneau pendant l'échange = l'annuler (le serveur prévient l'autre)
			if session then
				session = nil
				monOffre = {}
				joueur:SetAttribute("EchangeOuvert", nil)
				task.spawn(Et.action, "EchangeAnnuler")
			end
		end,
	})
	-- écran à part JUSTE AU-DESSUS du vote de la map (ArenaMenu, DisplayOrder 10 ; le lobby est à 6) : petit menu de
	-- l'avatar, demandes reçues, écran de fin d'échange. Même échelle que l'écran du lobby.
	U.dessus = Instance.new("ScreenGui")
	U.dessus.Name = "EchangesDessus"
	U.dessus.ResetOnSpawn = false
	U.dessus.IgnoreGuiInset = ctx.gui.IgnoreGuiInset
	U.dessus.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	U.dessus.DisplayOrder = 12
	local echelle = Instance.new("UIScale")
	echelle.Scale = echelleGui()
	echelle.Parent = U.dessus
	local echLobby = ctx.gui:FindFirstChildOfClass("UIScale")
	if echLobby then
		echLobby:GetPropertyChangedSignal("Scale"):Connect(function() echelle.Scale = echLobby.Scale end)
	end
	U.dessus.Parent = ctx.gui.Parent
	construirePile()
	brancherEvenements()
	brancherClics()
	-- compte à rebours de l'échange (bandeau) ; mes skins changent (caisse, vente...) : la liste suit
	RunService.Heartbeat:Connect(function()
		if session and session.fin and P.ouvert() == "echange" and U.bandeau then
			local reste = math.max(0, math.ceil(session.fin - workspace:GetServerTimeNow()))
			local txt = "TRADING IN " .. reste .. "..."
			if U.bandeau.Text ~= txt then U.bandeau.Text = txt end
		end
	end)
	Et.surChange(function()
		if session and P.ouvert() == "echange" then majEchange() end
	end)
	-- (Studio seulement) tests sans souris : attribut TestClicAvatar = "x,y" (point de la vue, comme
	-- Camera:WorldToViewportPoint) -> le même chemin qu'un clic (résultat dans l'attribut TestClicResultat) ;
	-- TestMenuAvatar = "PROFILE" / "TRADE" -> le bouton du petit menu ouvert
	if RunService:IsStudio() then
		joueur:GetAttributeChangedSignal("TestClicAvatar"):Connect(function()
			local x, y = string.match(tostring(joueur:GetAttribute("TestClicAvatar")), "^(%-?[%d%.]+),(%-?[%d%.]+)$")
			if not x then return end
			joueur:SetAttribute("TestClicAvatar", nil)
			if not peutCliquer() then
				joueur:SetAttribute("TestClicResultat", "bloque")
				return
			end
			local vue = Vector2.new(tonumber(x), tonumber(y))
			local cible = cibleSous(workspace.CurrentCamera:ViewportPointToRay(vue.X, vue.Y))
			joueur:SetAttribute("TestClicResultat", cible and tostring(cible.nom) or "rien")
			local inset = GuiService:GetGuiInset()
			if cible then menuAvatar(cible, vue - inset) end
		end)
		joueur:GetAttributeChangedSignal("TestMenuAvatar"):Connect(function()
			local quoi = joueur:GetAttribute("TestMenuAvatar")
			if quoi == nil then return end
			joueur:SetAttribute("TestMenuAvatar", nil)
			if quoi == "MOI" then -- mon propre profil
				ouvrirProfil({ uid = joueur.UserId, nom = joueur.DisplayName, modele = joueur.Character })
				return
			end
			local cible = U.menu and U.menuCible
			if not cible then return end
			fermerMenu()
			if quoi == "PROFILE" then ouvrirProfil(cible) else demanderEchange(cible.uid or cible.bot) end
		end)
	end
	ctx.surMode(function(enLobby)
		if not enLobby then
			fermerMenu()
			for uid, f in pairs(U.demandes or {}) do
				f:Destroy()
				U.demandes[uid] = nil
			end
		end
	end)
end

-- (pour les autres menus) ouvrir le profil d'un joueur : M.ouvrirProfil(player), ou d'un bot : M.ouvrirProfil("son pseudo")
function M.ouvrirProfil(pl)
	if type(pl) == "string" then
		ouvrirProfil({ bot = pl, nom = pl })
	elseif typeof(pl) == "Instance" and pl:IsA("Player") and pl ~= joueur then
		ouvrirProfil({ uid = pl.UserId, nom = pl.DisplayName, modele = pl.Character })
	end
end

return M
