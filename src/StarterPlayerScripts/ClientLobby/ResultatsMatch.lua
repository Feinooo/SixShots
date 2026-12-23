--[[
	SIX SHOTS — LOBBY : RÉSULTATS DU MATCH (ModuleScript « ResultatsMatch », enfant du LocalScript ClientLobby ;
	ajouté à la liste ORDRE de ClientLobby)
	2026-12-19, mission FIN DE PARTIE v2, chantier « stats_lobby » (docs/fin_de_partie_v2/stats_lobby/).

	Demande du user : « lorsque je suis au lobby et que le match se termine, fais une meilleure présentation des stats,
	une meilleure interface ».

	- Un joueur RESTÉ AU LOBBY pendant le match voit, dès la fin, le panneau « MATCH RESULTS » (il remplace pour lui
	  l'ancien écran de fin d'ArenaJeu, qui se tait grâce à l'attribut local « ResultatsLobby », patch J1) :
	    * en-tête : MATCH RESULTS, la map, la durée jouée, l'égalité tranchée / NO WINNER s'il le faut, la croix ;
	    * à gauche, le PODIUM des 3 premiers : buste 3D (même portrait que le classement du match), pseudo, kills, sur
	      des marches or / argent / bronze ; le 1er a la couronne du classement, un halo et des rayons qui tournent ;
	    * à droite, le classement COMPLET : place, portrait, pseudo, KILLS, DEATHS, K/D, STREAK (meilleure série) ;
	    * en bas : BEST STREAK et BEST K/D du match, et SON résultat s'il a joué (place, pièces, XP) ;
	    * lui-même en BLEU (comme sur le classement du match : bleu = toi) avec « YOU » ;
	    * se ferme tout seul (barre de temps en bas, qui avance même souris dessus), ou par la croix.
	- Un joueur revenu du match (il vient de voir la cinématique) : rien ne s'ouvre ; la pilule « MATCH RESULTS » à
	  droite de l'écran rouvre le panneau, pour tout le monde, jusqu'au départ du match suivant.
	- Ne bloque rien : pas de voile, aucune touche prise, ScreenGui sous le vote des maps ; un menu du lobby, une
	  caisse, la vitrine, une confirmation, ou le vote qui arriverait dessus (petits écrans) : le panneau se range
	  dans la pilule. Occupé au moment de la fin : il s'ouvre dès que le joueur a fini (25 s au plus).
	Données : ArenaRemotes.Fin (le même envoi que l'écran de fin : place, pièces, XP...) + l'attribut ReplicatedStorage
	« Scores » (TOUS les combattants, même ordre que le classement du serveur ; « b » = meilleure série du match, patch
	S1 ; sans lui, la colonne STREAK et BEST STREAK sont simplement cachées).
	Portraits : bustes 3D copiés AU REPOS (repères des articulations, comme le classement du match d'ArenaJeu) depuis
	les bots du lobby (les mêmes que ceux du match, copiés à l'avance pendant qu'ils se promènent), les persos du lobby,
	les acteurs de la cinématique (2 premiers) ou les bots du match s'ils sont chargés ; sinon la photo Roblox (joueur)
	ou une silhouette, remplacée dès que le bot revient au lobby.
	Textes en anglais (traduits par ClientTraduction : voir TEXTES.md) ; pseudos, maps et chiffres jamais traduits
	(attribut SansTraduction).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

M.REGLAGES = {
	DUREE = 16,            -- (s) fermeture automatique du panneau ouvert tout seul (le temps passe même souris dessus)
	OUVERTURE_MAX = 25,    -- (s) après la fin : passé ce délai, plus d'ouverture automatique (il était occupé)
	LARGEUR = 880,         -- taille du panneau (unités du lobby, avant l'UIScale commune)
	HAUTEUR = 420,
	HAUT_LIBRE = 236,      -- PC : le panneau reste SOUS le vote des maps (ArenaMenu : y 64 + 44 + 124 = 232)
	BAS_LIBRE = 232,       -- PC : et AU-DESSUS de la pastille du bouton PLAY, de PLAY et de la rangée des menus (Hud)
	LIGNES_MAX = 8,        -- au-delà, le classement défile
	CACHE_MAX = 40,        -- bustes gardés en mémoire (bots du lobby, joueurs)
}

local IMAGES = {
	couronne = "rbxassetid://72809835422975",  -- Couronne_Classement (la couronne du classement du match)
	halo = "rbxassetid://113046848145778",      -- lueur ronde blanche (BoutiqueDeco), teintée
	rayons = "rbxassetid://137534052133978",    -- 12 rayons doux blancs (BoutiqueDeco), teintés
	etincelle = "rbxassetid://131500567752612", -- étoile à 4 branches blanche (BoutiqueDeco), teintée
}

local c3 = Color3.fromRGB
local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local COUL = {
	or1 = c3(255, 206, 24),
	moi = c3(60, 140, 255),       -- toi (bleu, comme ta tuile du classement du match)
	moiClair = c3(150, 214, 255),
	serie = c3(255, 140, 40),
	kd = c3(70, 190, 255),
	fondCarte = c3(30, 35, 52),
	fondPortrait = c3(22, 26, 40),
}
local RANG = {
	[1] = { c = c3(255, 206, 24), clair = c3(255, 242, 148), fonce = c3(196, 120, 10) },
	[2] = { c = c3(214, 224, 240), clair = c3(255, 255, 255), fonce = c3(118, 130, 156) },
	[3] = { c = c3(236, 146, 74), clair = c3(255, 204, 156), fonce = c3(140, 72, 30) },
}

local ctx, S
local U = {}                -- interface : gui, echelle, pilule, panneau courant, minuteur
local R = nil               -- résultats du dernier match (voir lireResultats) ; nil = rien à montrer
local etatPanneau = "ferme" -- "ferme" | "ouvert" | "fermeture"
local enAttente = false     -- ouverture automatique à faire dès que le joueur est libre
local debutMatch = nil      -- heure serveur du début du match en cours (durée jouée)
local etatPrecedent = nil
local connAnim = nil
local bustes = {}           -- [clé] = { modele = Model (buste au repos, tête à l'origine), t = os.clock() }
local attentesPortrait = {} -- portraits à compléter plus tard : { contenu, e, cadrage, rayon }
local dernierRelance = 0

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	if props then S.appliquer(o, props) end
	if parent then o.Parent = parent end
	return o
end

local function rond(o)
	local c = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	c.CornerRadius = UDim.new(1, 0)
	c.Parent = o
	return o
end

-- dégradé : couleurs = { { 0, Color3 }, { 1, Color3 } ... } ; transparences (facultatif) = { { 0, 0.8 }, { 1, 1 } }
local function degrade(o, couleurs, rotation, transparences)
	local g = Instance.new("UIGradient")
	g.Rotation = rotation or 90
	local pts = {}
	for _, c in ipairs(couleurs) do table.insert(pts, ColorSequenceKeypoint.new(c[1], c[2])) end
	g.Color = ColorSequence.new(pts)
	if transparences then
		local tp = {}
		for _, t in ipairs(transparences) do table.insert(tp, NumberSequenceKeypoint.new(t[1], t[2])) end
		g.Transparency = NumberSequence.new(tp)
	end
	g.Parent = o
	return g
end

-- pseudos, maps, chiffres : jamais traduits (le traducteur ne les suit pas)
local function sansTrad(o)
	o:SetAttribute("SansTraduction", true)
	return o
end

local function lireJSON(attribut, defaut)
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute(attribut) or "") end)
	return (ok and type(t) == "table") and t or defaut
end

local function mmss(s)
	s = math.max(0, math.floor((tonumber(s) or 0) + 0.5))
	return string.format("%d:%02d", s // 60, s % 60)
end

local function kdTexte(k, m)
	k, m = tonumber(k) or 0, tonumber(m) or 0
	return string.format("%.2f", m > 0 and k / m or k)
end

local function auLobby()
	return joueur:GetAttribute("EnArene") ~= true
end

-- un écran qui prend toute la place (vitrine, ouverture de caisse, choix du 1er Sheriff)
local function occupePleinEcran()
	return joueur:GetAttribute("VitrineOuverte") == true or joueur:GetAttribute("OuvertureCaisse") == true
		or joueur:GetAttribute("ChoixDepartOuvert") == true or joueur:GetAttribute("FeteOuverte") == true
end
-- (2026-12-23) les résultats sont-ils à l'écran ? (ClientLobby.PremiereCaisse attend qu'ils aient été vus)
function M.panneauOuvert() return etatPanneau ~= "ferme" end

-- le joueur fait autre chose : un menu du lobby, les réglages, une confirmation, une caisse...
local function occupe()
	if occupePleinEcran() then return true end
	if joueur:GetAttribute("UIOuverte") == true or joueur:GetAttribute("ReglagesLobby") == true then return true end
	if ctx and ctx.gui and ctx.gui:FindFirstChild("Confirmation") then return true end
	local ouv = ctx and ctx.modules and ctx.modules.Ouverture
	if ouv and type(ouv.enCours) == "function" then
		local ok, r = pcall(ouv.enCours)
		if ok and r == true then return true end
	end
	return false
end

-- le vote des maps (ArenaMenu.Menu.Vote) s'il est à l'écran
local function cadreVote()
	local pg = joueur:FindFirstChild("PlayerGui")
	local g = pg and pg:FindFirstChild("ArenaMenu")
	if not (g and g:IsA("ScreenGui") and g.Enabled) then return nil end
	local menu = g:FindFirstChild("Menu")
	local v = menu and menu:FindFirstChild("Vote")
	if not (v and v:IsA("GuiObject")) then return nil end
	local o = v
	while o and o ~= g do
		if o:IsA("GuiObject") and not o.Visible then return nil end
		o = o.Parent
	end
	return v
end

local function chevauche(a, b)
	local pa, ta = a.AbsolutePosition, a.AbsoluteSize
	local pb, tb = b.AbsolutePosition, b.AbsoluteSize
	return pa.X < pb.X + tb.X and pb.X < pa.X + ta.X and pa.Y < pb.Y + tb.Y and pb.Y < pa.Y + ta.Y
end

---------------------------------------------------------------------------
-- DURÉE JOUÉE : début du match = Fin (chrono du match) - dureeMatch (Config) ; admin END MATCH : durée réelle
---------------------------------------------------------------------------
local function dureeMatchConfig()
	local c = lireJSON("Config", {})
	return tonumber(c.dureeMatch) or 240
end

local function majDebut()
	if ReplicatedStorage:GetAttribute("Etat") ~= "Match" then return end
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local d = dureeMatchConfig()
	if fin > 0 and d > 0 then
		debutMatch = fin - d
	elseif not debutMatch then
		debutMatch = workspace:GetServerTimeNow()
	end
end

---------------------------------------------------------------------------
-- PORTRAITS : buste 3D au repos (même méthode que les portraits du classement du match, ArenaJeu copieTeteBot)
---------------------------------------------------------------------------
local function repere(p, n)
	local a = p and p:FindFirstChild(n)
	return (a and a:IsA("Attachment")) and a or nil
end

-- copie du perso en POSE DE REPOS (reconstruite par les paires de repères « ...RigAttachment » des articulations :
-- rien n'est lu des articulations elles-mêmes), tête à l'origine, de face (-Z). Rien n'est modifié sur l'original.
local function copieBuste(perso)
	local tete = perso and perso:FindFirstChild("Head")
	if not (tete and tete:IsA("BasePart")) then return nil end
	local torse = perso:FindFirstChild("UpperTorso") or perso:FindFirstChild("Torso")
	local repos = {}
	if torse and torse:IsA("BasePart") then
		repos[torse] = CFrame.new()
		local corps = {}
		for _, o in ipairs(perso:GetChildren()) do
			if o:IsA("BasePart") and o.Name ~= "HumanoidRootPart" then table.insert(corps, o) end
		end
		local avance = true
		while avance do
			avance = false
			for _, p0 in ipairs(corps) do
				if repos[p0] then
					for _, a0 in ipairs(p0:GetChildren()) do
						if a0:IsA("Attachment") and string.sub(a0.Name, -13) == "RigAttachment" then
							for _, p1 in ipairs(corps) do
								local a1 = not repos[p1] and repere(p1, a0.Name)
								if a1 then
									repos[p1] = repos[p0] * a0.CFrame * a1.CFrame:Inverse()
									avance = true
								end
							end
						end
					end
				end
			end
		end
		if not repos[tete] then repos[tete] = torse.CFrame:ToObjectSpace(tete.CFrame) end
	else
		repos[tete] = CFrame.new()
	end
	local inv = repos[tete]:Inverse()
	local m = Instance.new("Model")
	m.Name = "Buste"
	local function copier(p, cf)
		local ok, c = pcall(function() return p:Clone() end)
		if not ok or not c then return nil end
		for _, d in ipairs(c:GetDescendants()) do
			if d:IsA("JointInstance") or d:IsA("Constraint") or d:IsA("WeldConstraint") or d:IsA("Highlight")
				or d:IsA("Attachment") or d:IsA("ValueBase") or d:IsA("LuaSourceContainer") or d:IsA("Sound")
				or d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("LayerCollector") or d:IsA("Beam") or d:IsA("Trail") then
				d:Destroy()
			end
		end
		c.Anchored = true
		c.CanCollide = false
		c.LocalTransparencyModifier = 0
		c.CFrame = inv * cf
		c.Parent = m
		return c
	end
	for p, cf in pairs(repos) do
		local c = copier(p, cf)
		if c and p ~= tete then c.Transparency = 0 end
	end
	-- vêtements classiques : il faut un Humanoid (invisible) du MÊME type de corps pour que Roblox les plaque
	for _, v in ipairs(perso:GetChildren()) do
		if v:IsA("Clothing") or v:IsA("ShirtGraphic") or v:IsA("BodyColors") then pcall(function() v:Clone().Parent = m end) end
	end
	pcall(function()
		local hum = Instance.new("Humanoid")
		local orig = perso:FindFirstChildOfClass("Humanoid")
		hum.RigType = orig and orig.RigType or Enum.HumanoidRigType.R15
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.Parent = m
	end)
	-- tête « dynamique » : sans sa texture (la couleur de peau revient) + le visage classique par-dessus
	local copie = m:FindFirstChild("Head")
	if copie and copie:IsA("MeshPart") and copie.TextureID ~= "" then
		copie.TextureID = ""
		if not copie:FindFirstChildOfClass("Decal") then
			local visage = Instance.new("Decal")
			visage.Name = "face"
			visage.Face = Enum.NormalId.Front
			visage.Texture = "rbxasset://textures/face.png"
			visage.Parent = copie
		end
	end
	-- accessoires (cheveux, chapeaux...) et vêtements 3D, posés au repos par leur repère
	for _, acc in ipairs(perso:GetChildren()) do
		local h = acc:IsA("Accessory") and acc:FindFirstChild("Handle")
		if h and h:IsA("BasePart") then
			for _, a in ipairs(h:GetChildren()) do
				if a:IsA("Attachment") then
					local pose = nil
					for p, cf in pairs(repos) do
						local ap = repere(p, a.Name)
						if ap then pose = cf * ap.CFrame * a.CFrame:Inverse() break end
					end
					if pose then
						copier(h, pose)
						break
					end
				end
			end
		end
	end
	-- la tête hors du modèle du Humanoid : le visage reste projeté de face (voir ArenaJeu, 2026-12-10 soir)
	if copie then
		local seule = Instance.new("Model")
		seule.Name = "TeteSeule"
		copie.Parent = seule
		seule.Parent = m
	end
	m:SetAttribute("TailleTete", tete.Size.Y)
	return m
end

-- cadrage = part de la hauteur du portrait prise par la tête (0,68 = tête + haut des épaules, comme le classement du
-- match ; 0,52 = buste, pour le podium)
local function vueBuste(parent, modele, cadrage)
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Buste"
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Ambient = c3(178, 182, 192)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(0.12, -0.42, 1) -- lumière de face, un peu d'en haut
	local h = tonumber(modele:GetAttribute("TailleTete")) or 1.2
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	local marge = cadrage >= 0.6 and 0.06 or 0.1 -- haut du crâne sous le haut du portrait
	local hauteur = h / cadrage
	local decalage = 0.5 - (marge + cadrage / 2)
	local centre = Vector3.new(0, -decalage * hauteur, 0)
	local d = (hauteur / 2) / math.tan(math.rad(cam.FieldOfView / 2))
	cam.CFrame = CFrame.lookAt(centre + Vector3.new(0, 0, -d), centre)
	cam.Parent = vp
	vp.CurrentCamera = cam
	modele:Clone().Parent = vp
	vp.Parent = parent
	return vp
end

local function rangerCache()
	local n, plusVieux, cleVieux = 0, math.huge, nil
	for cle, b in pairs(bustes) do
		n += 1
		if b.t < plusVieux then plusVieux, cleVieux = b.t, cle end
	end
	if n > M.REGLAGES.CACHE_MAX and cleVieux then bustes[cleVieux] = nil end
end

-- buste en cache (frais = âge maximum en s pour le refaire depuis perso ; nil = garder le cache)
local function bustePret(cle, perso, frais)
	local b = bustes[cle]
	if b and (not perso or not frais or os.clock() - b.t < frais) then return b.modele end
	if not perso then return nil end
	local ok, m = pcall(copieBuste, perso)
	if ok and m then
		bustes[cle] = { modele = m, t = os.clock() }
		rangerCache()
		return m
	end
	return b and b.modele or nil
end

-- un perso utilisable pour un portrait : debout, tête visible (pas un bot qui part en fondu)
local function persoPropre(m)
	if not (m and m:IsA("Model") and m.Parent) then return nil end
	local tete = m:FindFirstChild("Head")
	if not (tete and tete:IsA("BasePart")) or tete.Transparency > 0.05 then return nil end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health <= 0 then return nil end
	return m
end

-- copie propre du 1er / 2e posée par la cinématique de fin (ReplicatedStorage.CinematiqueFin.Acteurs : « Acteur1_12 »)
local function acteurDe(place)
	local d = ReplicatedStorage:FindFirstChild("CinematiqueFin")
	local a = d and d:FindFirstChild("Acteurs")
	if not a then return nil end
	local meilleur, num = nil, -1
	for _, m in ipairs(a:GetChildren()) do
		local p, n = string.match(m.Name, "^Acteur(%d+)_(%d+)$")
		if m:IsA("Model") and tonumber(p) == place and tonumber(n) and tonumber(n) > num then
			meilleur, num = m, tonumber(n)
		end
	end
	return meilleur
end

local function trouverBuste(e)
	if e.u then
		-- un joueur AU LOBBY : son perso (propre) ; au match : l'acteur de la cinématique (2 premiers) ; sinon sa photo
		local pl = Players:GetPlayerByUserId(e.u)
		if pl and pl:GetAttribute("EnArene") ~= true then
			local m = bustePret("u" .. e.u, persoPropre(pl.Character), 20)
			if m then return m end
		end
		local b = bustes["u" .. e.u]
		if b then return b.modele end
		if e.place <= 2 then
			local a = acteurDe(e.place)
			if a then return bustePret("u" .. e.u, a) end
		end
		return nil
	end
	-- un bot : copié au lobby (avant le match), sinon au lobby maintenant, l'acteur de la cinématique, le bot du match
	local cle = "b:" .. e.nom
	local b = bustes[cle]
	if b then return b.modele end
	local lb = workspace:FindFirstChild("LobbyBots")
	local m = persoPropre(lb and lb:FindFirstChild(e.nom))
	if m then return bustePret(cle, m) end
	if e.place <= 2 then
		local a = acteurDe(e.place)
		if a then return bustePret(cle, a) end
	end
	local ab = workspace:FindFirstChild("ArenaBots")
	m = persoPropre(ab and ab:FindFirstChild(e.nom))
	if m then return bustePret(cle, m) end
	return nil
end

-- silhouette neutre (en attendant le vrai buste)
local function silhouette(contenu)
	local teinte = c3(112, 124, 156)
	local tete = S.cadre(contenu, { Name = "Silhouette", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.16),
		Size = UDim2.fromScale(0.4, 0.4), BackgroundColor3 = teinte, BackgroundTransparency = 0.35 })
	rond(tete)
	local epaules = S.cadre(contenu, { Name = "Silhouette", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.62),
		Size = UDim2.fromScale(0.78, 0.6), BackgroundColor3 = teinte, BackgroundTransparency = 0.35 })
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.45, 0)
	c.Parent = epaules
end

local function viderPortrait(contenu)
	for _, ch in ipairs(contenu:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
end

-- pose le portrait de e dans contenu (cadre transparent qui remplit la case) ; rayon = coins
local function poserPortrait(contenu, e, cadrage, rayon)
	viderPortrait(contenu)
	local modele = trouverBuste(e)
	if modele then
		S.arrondi(vueBuste(contenu, modele, cadrage), rayon)
		return
	end
	if e.u then
		local img = S.image(contenu, { Name = "Photo", Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Crop,
			Image = "rbxthumb://type=AvatarHeadShot&id=" .. tostring(math.floor(e.u)) .. "&w=150&h=150" })
		S.arrondi(img, rayon)
		return
	end
	silhouette(contenu)
	table.insert(attentesPortrait, { contenu = contenu, e = e, cadrage = cadrage, rayon = rayon })
end

-- les portraits encore en silhouette : on réessaie (un bot revenu au lobby, l'acteur de la cinématique arrivé...)
local function relancerPortraits()
	for i = #attentesPortrait, 1, -1 do
		local a = attentesPortrait[i]
		if not a.contenu.Parent then
			table.remove(attentesPortrait, i)
		else
			local modele = trouverBuste(a.e)
			if modele then
				viderPortrait(a.contenu)
				local vp = vueBuste(a.contenu, modele, a.cadrage)
				S.arrondi(vp, a.rayon)
				vp.ImageTransparency = 1
				S.tween(vp, 0.35, { ImageTransparency = 0 })
				table.remove(attentesPortrait, i)
			end
		end
	end
end

-- bots du lobby (les mêmes identités que ceux du match) : buste copié 2,5 s après leur arrivée (avatar chargé)
local function surBotLobby(m)
	if not m:IsA("Model") then return end
	task.delay(2.5, function()
		local p = persoPropre(m)
		if p then
			bustePret("b:" .. p.Name, p, 0)
			if #attentesPortrait > 0 then relancerPortraits() end
		end
	end)
end

---------------------------------------------------------------------------
-- DONNÉES
---------------------------------------------------------------------------
local function coherent(liste, top)
	if #liste < #top then return false end
	for i, s in ipairs(top) do
		local e = liste[i]
		if type(e) ~= "table" or tostring(e.n) ~= tostring(s.n) or tonumber(e.k) ~= tonumber(s.k) then return false end
	end
	return true
end

-- data = ce qu'envoie ArenaServer (R.Fin) ; duree = secondes jouées (nil si inconnue)
local function lireResultats(data, duree, etaitAuLobby)
	local top = type(data.top) == "table" and data.top or {}
	-- le classement COMPLET est dans « Scores » (même ordre que le serveur) ; il doit coller au top envoyé avec la fin
	local liste = lireJSON("Scores", {})
	local t0 = os.clock()
	while not coherent(liste, top) and os.clock() - t0 < 0.6 do
		task.wait(0.1)
		liste = lireJSON("Scores", {})
	end
	if not coherent(liste, top) then liste = top end
	local entrees, serieConnue = {}, false
	for i, s in ipairs(liste) do
		if type(s) == "table" then
			local u = tonumber(s.u)
			local serie = tonumber(s.b)
			if serie ~= nil then serieConnue = true end
			table.insert(entrees, {
				place = i, nom = tostring(s.n or "?"), kills = tonumber(s.k) or 0, morts = tonumber(s.m) or 0,
				u = u, serie = serie, moi = (u ~= nil and u == joueur.UserId),
			})
		end
	end
	return {
		entrees = entrees,
		serieConnue = serieConnue,
		carte = tostring(data.carte or ""),
		duree = duree,
		gagnant = data.gagnant,
		departage = data.departage,
		rang = tonumber(data.rang),
		pieces = tonumber(data.pieces) or 0,
		xp = tonumber(data.xp) or 0,
		suite = tonumber(data.suite) or 0,
		bonus = data.bonusJour == true,
		vipXp = tonumber(data.vipXp), -- (2026-12-23) VIP de la saison : XP x2 ou x3 (avec le bonus du jour)
		tFin = os.clock(),
		auLobby = etaitAuLobby,
	}
end

-- BEST STREAK (meilleure série, 2 au moins) et BEST K/D (au moins 1 kill) ; égalité : le mieux classé
local function meilleurs(res)
	local bs, bk, kdMax = nil, nil, -1
	for _, e in ipairs(res.entrees) do
		local s = tonumber(e.serie) or 0
		if res.serieConnue and s >= 2 and (not bs or s > (tonumber(bs.serie) or 0)) then bs = e end
		if e.kills > 0 then
			local kd = e.kills / math.max(1, e.morts)
			if kd > kdMax + 1e-9 then kdMax, bk = kd, e end
		end
	end
	return bs, bk
end

---------------------------------------------------------------------------
-- CONSTRUCTION DU PANNEAU (hors de l'écran, parenté seulement à la fin : les textes « SansTraduction » le sont avant
-- que le traducteur les voie)
---------------------------------------------------------------------------
local HZ = 254 -- hauteur des deux zones du milieu (podium, classement)
local GEO = {
	[1] = { cx = 202, wm = 128, hm = 60, w = 124, h = 184, p = 108, chiffre = 34, nom = 19, kills = 28 },
	[2] = { cx = 64, wm = 128, hm = 42, w = 112, h = 172, p = 96, chiffre = 28, nom = 17, kills = 24 },
	[3] = { cx = 340, wm = 128, hm = 28, w = 112, h = 172, p = 96, chiffre = 22, nom = 17, kills = 24 },
}

-- chiffre qui défile de 0 à cible (animation du panneau) ; prefixe = « + »
local function compter(P, label, cible, duree, prefixe)
	cible = math.floor(tonumber(cible) or 0)
	prefixe = prefixe or ""
	if cible <= 0 then
		label.Text = prefixe .. "0"
		return
	end
	local t0 = nil
	table.insert(P.anims, function(t)
		t0 = t0 or t
		local u = math.clamp((t - t0) / duree, 0, 1)
		local txt = prefixe .. tostring(math.floor(cible * (1 - (1 - u) ^ 3) + 0.5))
		if label.Text ~= txt then label.Text = txt end
		return u >= 1
	end)
end

local function carte(parent, e, rang, avecCouronne)
	local g, col = GEO[rang], RANG[rang]
	local cadre = S.cadre(parent, { Name = "Carte" .. rang, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(g.cx, HZ - g.hm),
		Size = UDim2.fromOffset(g.w, g.h), BackgroundTransparency = 1, Visible = false, ZIndex = 4 })
	local pop = nouveau("UIScale", { Name = "Pop" }, cadre)
	local fond = S.cadre(cadre, { Name = "Fond", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, ZIndex = 4 })
	S.arrondi(fond, 14)
	degrade(fond, { { 0, COUL.fondCarte:Lerp(col.c, 0.26) }, { 0.55, COUL.fondCarte }, { 1, COUL.fondCarte:Lerp(NOIR, 0.25) } }, 90)
	S.contour(fond, rang == 1 and 2.5 or 2, col.c, 0.1)
	-- portrait sur un fond de la couleur de la place
	local zone = S.cadre(fond, { Name = "Portrait", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8),
		Size = UDim2.fromOffset(g.p, g.p), BackgroundColor3 = BLANC, ClipsDescendants = true, ZIndex = 5 })
	S.arrondi(zone, 10)
	degrade(zone, { { 0, col.c:Lerp(COUL.fondCarte, 0.3) }, { 1, col.fonce:Lerp(NOIR, 0.4) } }, 90)
	S.contour(zone, 2, S.ENCRE, 0.1)
	local contenu = S.cadre(zone, { Name = "Contenu", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 6 })
	poserPortrait(contenu, e, 0.52, 10)
	-- reflet léger en haut du portrait (verre)
	local reflet = S.cadre(zone, { Name = "Reflet", Size = UDim2.fromScale(1, 0.45), BackgroundColor3 = BLANC, ZIndex = 7 })
	S.arrondi(reflet, 10)
	degrade(reflet, { { 0, BLANC }, { 1, BLANC } }, 90, { { 0, 0.82 }, { 1, 1 } })
	-- pseudo
	local nom = S.texte(fond, { Name = "Nom", Position = UDim2.fromOffset(6, g.p + 14), Size = UDim2.new(1, -12, 0, 22), Text = e.nom,
		TextSize = g.nom, TextColor3 = e.moi and COUL.moiClair or BLANC, ZIndex = 5 })
	sansTrad(nom)
	S.uneLigne(nom, g.nom, 9)
	S.contourTexte(nom, 1.6, S.ENCRE, 0)
	-- kills : gros chiffre + « KILLS »
	local ligne = S.cadre(fond, { Name = "Kills", Position = UDim2.fromOffset(0, g.p + 38), Size = UDim2.new(1, 0, 0, 30),
		BackgroundTransparency = 1, ZIndex = 5 })
	local l = S.liste(ligne, 5, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local n = S.texte(ligne, { Name = "Nombre", LayoutOrder = 1, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		Text = "0", TextSize = g.kills, TextColor3 = col.clair, ZIndex = 5 })
	sansTrad(n)
	S.contourTexte(n, 2, S.ENCRE, 0)
	local k = S.texte(ligne, { Name = "Mot", LayoutOrder = 2, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X,
		Text = "KILLS", TextSize = 14, TextColor3 = S.THEME.gris, ZIndex = 5 })
	S.contourTexte(k, 1.3, S.ENCRE, 0)
	if e.moi then
		S.etiquette(fond, "YOU", COUL.moi, { Name = "Toi", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -2, 0, 2),
			Size = UDim2.fromOffset(0, 22), ZIndex = 9 })
	end
	local couronne = nil
	if avecCouronne then
		couronne = nouveau("ImageLabel", { Name = "Couronne", Image = IMAGES.couronne, BackgroundTransparency = 1,
			ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.55, 0.85), Position = UDim2.fromOffset(12, 6),
			Size = UDim2.fromOffset(46, 34), Rotation = -16, ZIndex = 10, Visible = false }, cadre)
	end
	return { cadre = cadre, pop = pop, nombre = n, kills = e.kills, couronne = couronne, rang = rang }
end

local function marche(parent, rang, vide)
	local g, col = GEO[rang], RANG[rang]
	local m = S.cadre(parent, { Name = "Marche" .. rang, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(g.cx, HZ),
		Size = UDim2.fromOffset(g.wm, g.hm), BackgroundColor3 = BLANC, BackgroundTransparency = vide and 0.6 or 0, ZIndex = 2 })
	S.arrondi(m, 8)
	degrade(m, { { 0, col.clair }, { 0.12, col.c }, { 1, col.fonce } }, 90)
	S.contour(m, 2, S.foncer(col.c, 0.45), vide and 0.6 or 0)
	local ch = S.texte(m, { Name = "Chiffre", Size = UDim2.fromScale(1, 1), Text = tostring(rang), TextSize = g.chiffre,
		TextColor3 = BLANC, TextTransparency = vide and 0.5 or 0, ZIndex = 3 })
	sansTrad(ch)
	S.contourTexte(ch, 2, S.foncer(col.c, 0.35), vide and 0.6 or 0)
	return { cadre = m, h = g.hm, w = g.wm }
end

local function construirePodium(P, zp, res)
	local premier = res.entrees[1]
	local gagnant = premier ~= nil and res.gagnant ~= nil
	-- derrière le 1er : rayons qui tournent, halo qui respire, étincelles
	if gagnant then
		local rayons = nouveau("ImageLabel", { Name = "Rayons", Image = IMAGES.rayons, ImageColor3 = COUL.or1, ImageTransparency = 0.82,
			BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(GEO[1].cx, 110),
			Size = UDim2.fromOffset(236, 236), ZIndex = 1 }, zp)
		local halo = nouveau("ImageLabel", { Name = "Halo", Image = IMAGES.halo, ImageColor3 = COUL.or1, ImageTransparency = 0.7,
			BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(GEO[1].cx, 104),
			Size = UDim2.fromOffset(200, 200), ZIndex = 1 }, zp)
		table.insert(P.anims, function(t)
			rayons.Rotation = (t * 9) % 360
			halo.ImageTransparency = 0.72 + 0.06 * math.sin(t * 1.7)
		end)
		for i = 1, 4 do
			local e = nouveau("ImageLabel", { Name = "Etincelle", Image = IMAGES.etincelle, ImageColor3 = c3(255, 236, 170),
				BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(0, 0), ZIndex = 11 }, zp)
			local periode = 2 + i * 0.37
			local phase = i * 0.61
			local cycle = -1
			table.insert(P.anims, function(t)
				if t < 1.2 then return end -- après l'arrivée du 1er
				local x = (t + phase) / periode
				local k = math.floor(x)
				local u = x - k
				if k ~= cycle then
					cycle = k
					e.Position = UDim2.fromOffset(GEO[1].cx + math.random(-70, 70), math.random(8, 130))
				end
				local v = u < 0.34 and math.sin(u / 0.34 * math.pi) or 0
				local s = 14 * v
				e.Size = UDim2.fromOffset(s, s)
				e.Rotation = u * 90
				e.ImageTransparency = 1 - 0.9 * v
			end)
		end
	end
	P.marches, P.cartes = {}, {}
	for rang = 1, 3 do
		local e = res.entrees[rang]
		P.marches[rang] = marche(zp, rang, e == nil)
		if e then P.cartes[rang] = carte(zp, e, rang, rang == 1 and gagnant) end
	end
end

local function construireClassement(P, zt, res)
	local TW = zt.Size.X.Offset
	local serie = res.serieConnue
	local nbNum = serie and 4 or 3
	local wc = serie and 48 or 58
	local xNum = TW - nbNum * wc
	local NOM_X = 66
	local numCols = { { "KILLS", "kills" }, { "DEATHS", "morts" }, { "K/D", "kd" } }
	if serie then table.insert(numCols, { "STREAK", "serie" }) end
	-- en-tête des colonnes
	local tete = S.cadre(zt, { Name = "Entete", Size = UDim2.new(1, 0, 0, 20), BackgroundTransparency = 1 })
	local function titreCol(txt, x, w, align)
		local t = S.texte(tete, { Position = UDim2.fromOffset(x, 0), Size = UDim2.fromOffset(w, 20), Text = txt, TextSize = 13,
			TextColor3 = S.THEME.gris, TextXAlignment = align or Enum.TextXAlignment.Center })
		S.uneLigne(t, 13, 8)
		S.contourTexte(t, 1.2, S.ENCRE, 0)
		return t
	end
	sansTrad(titreCol("#", 0, 34))
	titreCol("PLAYER", NOM_X, xNum - NOM_X - 4, Enum.TextXAlignment.Left)
	for i, c in ipairs(numCols) do titreCol(c[1], xNum + (i - 1) * wc, wc) end
	-- les lignes
	local PAS, HL = 28, 26
	local n = #res.entrees
	local defile = n > M.REGLAGES.LIGNES_MAX
	local conteneur
	if defile then
		conteneur = S.defilante(zt, { Name = "Lignes", Position = UDim2.fromOffset(0, 24), Size = UDim2.new(1, 0, 1, -24),
			AutomaticCanvasSize = Enum.AutomaticSize.None, CanvasSize = UDim2.fromOffset(0, n * PAS), ScrollBarThickness = 4 })
	else
		conteneur = S.cadre(zt, { Name = "Lignes", Position = UDim2.fromOffset(0, 24), Size = UDim2.new(1, 0, 1, -24),
			BackgroundTransparency = 1 })
	end
	local largeur = defile and -8 or 0 -- place de la barre de défilement
	P.lignes = {}
	local yMoi = nil
	for i, e in ipairs(res.entrees) do
		local col = RANG[e.place]
		local y = (i - 1) * PAS
		local row = S.cadre(conteneur, { Name = "Ligne" .. e.place, Position = UDim2.fromOffset(TW + 30, y), Size = UDim2.new(1, largeur, 0, HL),
			BackgroundColor3 = e.moi and COUL.moi or S.THEME.carte, BackgroundTransparency = e.moi and 0.35 or 0.4 })
		S.arrondi(row, 8)
		local trait = nil
		if e.moi then
			trait = S.contour(row, 1.5, COUL.moiClair, 0.1)
			yMoi = y
		end
		if col then
			local lis = S.cadre(row, { Name = "Place", Position = UDim2.fromOffset(3, 5), Size = UDim2.fromOffset(3, 16), BackgroundColor3 = col.c })
			S.arrondi(lis, 2)
		end
		local p = S.texte(row, { Position = UDim2.fromOffset(4, 0), Size = UDim2.fromOffset(30, HL), Text = "#" .. e.place, TextSize = 15,
			TextColor3 = col and col.c or S.THEME.gris })
		sansTrad(p)
		S.contourTexte(p, 1.4, S.ENCRE, 0)
		local zone = S.cadre(row, { Name = "Portrait", Position = UDim2.fromOffset(36, 1), Size = UDim2.fromOffset(24, 24),
			BackgroundColor3 = COUL.fondPortrait, ClipsDescendants = true })
		S.arrondi(zone, 6)
		local contenu = S.cadre(zone, { Name = "Contenu", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
		poserPortrait(contenu, e, 0.68, 6)
		local wNom = xNum - NOM_X - 6
		if e.moi then
			S.etiquette(row, "YOU", COUL.moi, { Name = "Toi", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(0, NOM_X + wNom, 0.5, 0),
				Size = UDim2.fromOffset(0, 18), ZIndex = 3 })
			wNom -= 52
		end
		local nom = S.texte(row, { Name = "Nom", Position = UDim2.fromOffset(NOM_X, 0), Size = UDim2.fromOffset(math.max(30, wNom), HL),
			Text = e.nom, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Left })
		sansTrad(nom)
		S.uneLigne(nom, 15, 9)
		S.contourTexte(nom, 1.4, S.ENCRE, 0)
		for j, c in ipairs(numCols) do
			local v, couleur, taille = "", BLANC, 16
			if c[2] == "kills" then
				v = tostring(e.kills)
			elseif c[2] == "morts" then
				v, couleur = tostring(e.morts), S.THEME.gris
			elseif c[2] == "kd" then
				v, couleur, taille = kdTexte(e.kills, e.morts), COUL.kd, 15
			else
				local s = tonumber(e.serie) or 0
				v = s >= 2 and ("x" .. s) or "-"
				couleur = s >= 2 and COUL.serie or S.THEME.gris
			end
			local t = S.texte(row, { Position = UDim2.fromOffset(xNum + (j - 1) * wc, 0), Size = UDim2.fromOffset(wc, HL), Text = v,
				TextSize = taille, TextColor3 = couleur })
			sansTrad(t)
			S.contourTexte(t, 1.4, S.ENCRE, 0)
		end
		table.insert(P.lignes, { cadre = row, y = y, trait = trait })
	end
	-- lui, plus bas que la 8e ligne : le classement défile jusqu'à lui
	if defile and yMoi and yMoi > (M.REGLAGES.LIGNES_MAX - 1) * PAS then
		P.defilerVers = { cadre = conteneur, y = math.max(0, yMoi - (M.REGLAGES.LIGNES_MAX - 2) * PAS) }
	end
end

local function puce(parent, ordre, titre, nom, valeur, couleur)
	local f = S.encart(parent, { Name = "Meilleur" .. ordre, LayoutOrder = ordre, Size = UDim2.fromOffset(226, 66), BackgroundTransparency = 0.25 })
	nouveau("UIScale", { Name = "Pop" }, f)
	local acc = S.cadre(f, { Name = "Accent", Position = UDim2.fromOffset(9, 10), Size = UDim2.fromOffset(4, 46), BackgroundColor3 = couleur })
	S.arrondi(acc, 2)
	local t = S.texte(f, { Name = "Titre", Position = UDim2.fromOffset(21, 7), Size = UDim2.new(1, -30, 0, 20), Text = titre, TextSize = 14,
		TextColor3 = couleur, TextXAlignment = Enum.TextXAlignment.Left })
	S.uneLigne(t, 14, 9)
	S.contourTexte(t, 1.3, S.ENCRE, 0)
	local n = S.texte(f, { Name = "Nom", Position = UDim2.fromOffset(21, 31), Size = UDim2.new(1, -104, 0, 26), Text = nom, TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left })
	sansTrad(n)
	S.uneLigne(n, 17, 9)
	S.contourTexte(n, 1.5, S.ENCRE, 0)
	local v = S.texte(f, { Name = "Valeur", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 26), Size = UDim2.fromOffset(78, 32),
		Text = valeur, TextSize = 26, TextColor3 = couleur, TextXAlignment = Enum.TextXAlignment.Right })
	sansTrad(v)
	S.uneLigne(v, 26, 12)
	S.contourTexte(v, 2, S.ENCRE, 0)
	return f
end

local function construireBas(P, zb, res)
	-- à gauche : les meilleurs du match
	local gauche = S.cadre(zb, { Name = "Meilleurs", Size = UDim2.new(0, 462, 1, 0), BackgroundTransparency = 1 })
	S.liste(gauche, 10, true)
	P.puces = {}
	local bs, bk = meilleurs(res)
	if bs then table.insert(P.puces, puce(gauche, 1, "BEST STREAK", bs.nom, "x" .. tostring(bs.serie), COUL.serie)) end
	if bk then table.insert(P.puces, puce(gauche, 2, "BEST K/D", bk.nom, kdTexte(bk.kills, bk.morts), COUL.kd)) end
	-- à droite : SON match
	local droite = S.cadre(zb, { Name = "Moi", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 360, 1, 0),
		BackgroundTransparency = 1 })
	if res.rang then
		local txt = "You finished #" .. tostring(res.rang)
		if res.suite > 0 then txt = txt .. "   -   WIN STREAK " .. tostring(res.suite) end
		local l1 = S.texte(droite, { Name = "Place", Position = UDim2.fromOffset(0, 2), Size = UDim2.new(1, 0, 0, 28), Text = txt, TextSize = 20,
			TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = (RANG[res.rang] and RANG[res.rang].clair) or BLANC })
		S.uneLigne(l1, 20, 10)
		S.contourTexte(l1, 1.8, S.ENCRE, 0)
		local l2 = S.cadre(droite, { Name = "Gains", Position = UDim2.fromOffset(0, 34), Size = UDim2.new(1, 0, 0, 30), BackgroundTransparency = 1 })
		local ll = S.liste(l2, 6, true, Enum.HorizontalAlignment.Right)
		ll.VerticalAlignment = Enum.VerticalAlignment.Center
		if res.pieces > 0 or res.xp > 0 then
			S.icPiece(l2, 24, { LayoutOrder = 1 })
			local np = S.texte(l2, { Name = "Pieces", LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X,
				Text = "+0", TextSize = 22, TextColor3 = S.THEME.piece })
			sansTrad(np)
			S.contourTexte(np, 2, S.ENCRE, 0)
			local mp = S.texte(l2, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "COINS",
				TextSize = 16, TextColor3 = S.THEME.piece })
			S.contourTexte(mp, 1.5, S.ENCRE, 0)
			S.cadre(l2, { LayoutOrder = 4, Size = UDim2.fromOffset(8, 2), BackgroundTransparency = 1 })
			local nx = S.texte(l2, { Name = "Xp", LayoutOrder = 5, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X,
				Text = "+0", TextSize = 22, TextColor3 = S.THEME.cyan })
			sansTrad(nx)
			S.contourTexte(nx, 2, S.ENCRE, 0)
			local mx = S.texte(l2, { LayoutOrder = 6, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "XP",
				TextSize = 16, TextColor3 = S.THEME.cyan })
			S.contourTexte(mx, 1.5, S.ENCRE, 0)
			if res.vipXp then
				-- (2026-12-23) VIP de la saison : ce qu'il lui a donné, en or
				sansTrad(S.etiquette(l2, "VIP " .. res.vipXp .. "X", S.THEME.dore, { Name = "Bonus", LayoutOrder = 7, Size = UDim2.fromOffset(0, 22), ZIndex = 4 }))
			elseif res.bonus then
				sansTrad(S.etiquette(l2, "2X", S.THEME.cyan, { Name = "Bonus", LayoutOrder = 7, Size = UDim2.fromOffset(0, 22), ZIndex = 4 }))
			end
			P.gains = { pieces = np, xp = nx }
		else
			local mc = S.texte(l2, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X,
				Text = "MATCH COMPLETE", TextSize = 18, TextColor3 = S.THEME.gris })
			S.contourTexte(mc, 1.5, S.ENCRE, 0)
		end
	else
		local t = S.texte(droite, { Name = "Inviter", Size = UDim2.fromScale(1, 1), Text = "Play the next match to earn rewards!", TextSize = 17,
			TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })
		S.uneLigne(t, 17, 10)
		S.contourTexte(t, 1.4, S.ENCRE, 0)
	end
end

local function construirePanneau(res)
	local RG = M.REGLAGES
	local W, H = RG.LARGEUR, RG.HAUTEUR
	local tactile = S.tactile()
	local P = { anims = {}, res = res }

	-- ancre (placée selon l'écran) > mobile (entrée / sortie) > ombre + corps
	local ancre = S.cadre(nil, { Name = "Resultats", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(W, H), BackgroundTransparency = 1 })
	P.ancre = ancre
	P.ajuste = nouveau("UIScale", { Name = "Ajuste" }, ancre)
	local mobile = S.cadre(ancre, { Name = "Mobile", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	P.mobile = mobile
	P.entree = nouveau("UIScale", { Name = "Entree" }, mobile)
	local ombre = S.cadre(mobile, { Name = "Ombre", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 6),
		Size = UDim2.new(1, 8, 1, 8), BackgroundColor3 = c3(4, 6, 12), BackgroundTransparency = 0.62, ZIndex = 1 })
	S.arrondi(ombre, S.RAYON.panneau + 4)
	local corps = S.cadre(mobile, { Name = "Corps", Size = UDim2.fromScale(1, 1), BackgroundColor3 = S.THEME.panneau,
		BackgroundTransparency = 0.04, ZIndex = 2 })
	S.arrondi(corps, S.RAYON.panneau)
	S.contour(corps, 1.5, BLANC, 0.86)
	degrade(corps, { { 0, BLANC }, { 1, c3(196, 198, 210) } }, 90)
	P.corps = corps
	-- lueur dorée discrète en haut
	local lueur = S.cadre(corps, { Name = "Lueur", Size = UDim2.new(1, 0, 0, 130), BackgroundColor3 = COUL.or1 })
	S.arrondi(lueur, S.RAYON.panneau)
	degrade(lueur, { { 0, COUL.or1 }, { 1, COUL.or1 } }, 90, { { 0, 0.88 }, { 1, 1 } })

	-- EN-TÊTE : trait doré, MATCH RESULTS, map + durée, égalité / pas de gagnant ; croix
	local entete = S.cadre(corps, { Name = "Entete", Position = UDim2.fromOffset(22, 12), Size = UDim2.new(1, -96, 0, 42), BackgroundTransparency = 1 })
	local le = S.liste(entete, 12, true)
	le.VerticalAlignment = Enum.VerticalAlignment.Center
	local accent = S.cadre(entete, { Name = "Accent", LayoutOrder = 0, Size = UDim2.fromOffset(6, 30), BackgroundColor3 = COUL.or1 })
	S.arrondi(accent, 3)
	P.titre = S.titre(entete, "MATCH RESULTS", { LayoutOrder = 1, Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X, TextSize = 30 })
	if res.carte ~= "" or res.duree then
		local pil = S.pill(entete, { Name = "Carte", LayoutOrder = 2, Size = UDim2.fromOffset(0, 32) })
		if res.carte ~= "" then
			local t = S.texte(pil, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X,
				Text = string.upper(res.carte), TextSize = 18 })
			sansTrad(t)
			S.contourTexte(t, 1.5, S.ENCRE, 0)
		end
		if res.duree then
			if res.carte ~= "" then
				rond(S.cadre(pil, { LayoutOrder = 2, Size = UDim2.fromOffset(6, 6), BackgroundColor3 = S.THEME.gris }))
			end
			local d = S.texte(pil, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X,
				Text = mmss(res.duree), TextSize = 18, TextColor3 = COUL.or1 })
			sansTrad(d)
			S.contourTexte(d, 1.5, S.ENCRE, 0)
		end
	end
	local tag = (res.departage == "morts" and "TIE-BREAK: FEWER DEATHS") or (res.departage == "premier" and "TIE-BREAK: REACHED IT FIRST")
		or (res.gagnant == nil and "NO WINNER") or nil
	if tag then
		S.etiquette(entete, tag, res.gagnant and S.THEME.cyan or S.THEME.grisBouton, { Name = "Info", LayoutOrder = 3, Size = UDim2.fromOffset(0, 26), ZIndex = 3 })
	end
	local taille = tactile and 48 or 42
	local fermer = S.boutonRond(corps, "X", S.THEME.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 12),
		Size = UDim2.fromOffset(taille, taille), TextSize = 22, ZIndex = 6 })
	fermer:SetAttribute("SansSon", true) -- la fermeture joue déjà « Fermer »
	sansTrad(fermer)
	P.fermer = fermer
	local sep = S.cadre(corps, { Name = "Separation", Position = UDim2.fromOffset(20, 62), Size = UDim2.new(1, -40, 0, 2),
		BackgroundColor3 = BLANC, BackgroundTransparency = 0.9 })
	S.arrondi(sep, 1)

	-- MILIEU : podium (gauche), classement complet (droite)
	local zp = S.cadre(corps, { Name = "Podium", Position = UDim2.fromOffset(20, 72), Size = UDim2.fromOffset(404, HZ),
		BackgroundTransparency = 1, ZIndex = 3 })
	construirePodium(P, zp, res)
	S.cadre(corps, { Name = "Separation2", Position = UDim2.fromOffset(436, 80), Size = UDim2.fromOffset(2, HZ - 12),
		BackgroundColor3 = BLANC, BackgroundTransparency = 0.9 })
	local zt = S.cadre(corps, { Name = "Classement", Position = UDim2.fromOffset(450, 72), Size = UDim2.fromOffset(W - 470, HZ),
		BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 3 })
	construireClassement(P, zt, res)

	-- BAS : les meilleurs du match, son match ; barre du temps
	local sep3 = S.cadre(corps, { Name = "Separation3", Position = UDim2.new(0, 20, 1, -90), Size = UDim2.new(1, -40, 0, 2),
		BackgroundColor3 = BLANC, BackgroundTransparency = 0.9 })
	S.arrondi(sep3, 1)
	local zb = S.cadre(corps, { Name = "Bas", Position = UDim2.new(0, 20, 1, -82), Size = UDim2.new(1, -40, 0, 66),
		BackgroundTransparency = 1, ZIndex = 3 })
	construireBas(P, zb, res)
	local fondT = S.cadre(corps, { Name = "Temps", Position = UDim2.new(0, 24, 1, -9), Size = UDim2.new(1, -48, 0, 4),
		BackgroundColor3 = NOIR, BackgroundTransparency = 0.55 })
	S.arrondi(fondT, 2)
	local pleinT = S.cadre(fondT, { Name = "Plein", Size = UDim2.fromScale(1, 1), BackgroundColor3 = COUL.or1 })
	S.arrondi(pleinT, 2)
	P.temps, P.tempsPlein = fondT, pleinT
	return P
end

---------------------------------------------------------------------------
-- ANIMATIONS
---------------------------------------------------------------------------
local function animerEntree(P)
	P.mobile.Position = UDim2.new(0.5, 0, 0.5, 34)
	P.entree.Scale = 0.9
	S.tween(P.mobile, 0.34, { Position = UDim2.fromScale(0.5, 0.5) }, Enum.EasingStyle.Quint)
	S.tween(P.entree, 0.36, { Scale = 1 }, Enum.EasingStyle.Back)
	-- le titre glisse depuis la gauche
	local tp = P.titre.Parent
	if tp then
		local base = tp.Position
		tp.Position = base - UDim2.fromOffset(18, 0)
		S.tween(tp, 0.4, { Position = base }, Enum.EasingStyle.Quint)
	end
	-- les marches montent (3e, 2e, 1er), puis les cartes arrivent dans le même ordre (le 1er en dernier)
	local ordre = { 3, 2, 1 }
	for i, rang in ipairs(ordre) do
		local m = P.marches[rang]
		if m then
			m.cadre.Size = UDim2.fromOffset(m.w, 0)
			task.delay(0.1 + (i - 1) * 0.1, function()
				if m.cadre.Parent then S.tween(m.cadre, 0.32, { Size = UDim2.fromOffset(m.w, m.h) }, Enum.EasingStyle.Back) end
			end)
		end
	end
	for i, rang in ipairs(ordre) do
		local c = P.cartes[rang]
		if c then
			task.delay(0.34 + (i - 1) * 0.2, function()
				if not c.cadre.Parent then return end
				c.cadre.Visible = true
				c.pop.Scale = 0.3
				S.tween(c.pop, 0.38, { Scale = 1 }, Enum.EasingStyle.Back)
				if rang == 1 then S.son("Recap_Carte", 1, 0.5) else S.son("Texte_Pop", 1 + (3 - rang) * 0.08, 0.45) end
				compter(P, c.nombre, c.kills, 0.55, "")
				if c.couronne then
					task.delay(0.26, function()
						if not c.couronne.Parent then return end
						local fin = c.couronne.Position
						c.couronne.Position = fin - UDim2.fromOffset(0, 34)
						c.couronne.Rotation = -44
						c.couronne.Visible = true
						S.tween(c.couronne, 0.5, { Position = fin }, Enum.EasingStyle.Bounce)
						S.tween(c.couronne, 0.42, { Rotation = -16 }, Enum.EasingStyle.Back)
					end)
				end
			end)
		end
	end
	-- les lignes du classement glissent depuis la droite, l'une après l'autre
	for i, l in ipairs(P.lignes or {}) do
		task.delay(0.22 + (i - 1) * 0.045, function()
			if not l.cadre.Parent then return end
			local t = S.tween(l.cadre, 0.34, { Position = UDim2.fromOffset(0, l.y) }, Enum.EasingStyle.Quint)
			if l.trait then
				-- sa ligne : le liseré pulse deux fois
				t.Completed:Connect(function()
					if not l.trait.Parent then return end
					TweenService:Create(l.trait, TweenInfo.new(0.32, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true),
						{ Transparency = 0.75 }):Play()
				end)
			end
		end)
	end
	if P.defilerVers then
		task.delay(0.6, function()
			local d = P.defilerVers
			if d.cadre.Parent then S.tween(d.cadre, 0.4, { CanvasPosition = Vector2.new(0, d.y) }) end
		end)
	end
	-- les meilleurs du match, puis ses gains qui défilent
	for i, f in ipairs(P.puces or {}) do
		local pop = f:FindFirstChild("Pop")
		if pop then
			pop.Scale = 0.6
			f.Visible = false
			task.delay(1.0 + (i - 1) * 0.1, function()
				if not f.Parent then return end
				f.Visible = true
				S.tween(pop, 0.32, { Scale = 1 }, Enum.EasingStyle.Back)
			end)
		end
	end
	if P.gains then
		task.delay(1.15, function()
			if not P.gains.pieces.Parent then return end
			compter(P, P.gains.pieces, P.res.pieces, 0.8, "+")
			compter(P, P.gains.xp, P.res.xp, 0.8, "+")
			if P.res.pieces > 0 then S.son("Lot_Pieces", 1, 0.4) end
		end)
	end
end

local fermerPanneau -- (déclarée plus bas)

local function arreterAnim()
	if connAnim then
		connAnim:Disconnect()
		connAnim = nil
	end
end

local function demarrerAnim()
	arreterAnim()
	local t = 0
	connAnim = RunService.Heartbeat:Connect(function(dt)
		local P = U.panneau
		if not P or not P.ancre.Parent then return end
		t += dt
		for i = #P.anims, 1, -1 do
			local ok, fini = pcall(P.anims[i], t, dt)
			if not ok then
				warn("[LOBBY] ResultatsMatch (animation) : " .. tostring(fini))
				table.remove(P.anims, i)
			elseif fini == true then
				table.remove(P.anims, i)
			end
		end
		-- fermeture automatique (2026-12-19 : plus de pause sous la souris, demande du user)
		if U.auto and etatPanneau == "ouvert" then
			U.reste -= dt
			P.tempsPlein.Size = UDim2.fromScale(math.clamp(U.reste / M.REGLAGES.DUREE, 0, 1), 1)
			if U.reste <= 0 then
				U.auto = false
				task.defer(fermerPanneau, false)
			end
		end
	end)
end

---------------------------------------------------------------------------
-- PLACE À L'ÉCRAN : sur PC, entre le vote des maps (haut) et PLAY / la rangée des menus (bas) ; petit écran : au milieu
-- (le vote, s'il arrive dessus, range le panneau dans la pilule)
---------------------------------------------------------------------------
local function majEchelle()
	local cam = workspace.CurrentCamera
	if not (cam and U.echelle) then return end
	local vs = cam.ViewportSize
	U.echelle.Scale = S.Ecran.menus(vs) -- la même que les menus du lobby
end

-- (2026-12-19) bas du vote des maps À L'ÉCRAN (cartes + ligne « VOTE TO JOIN THE MATCH » + rangée admin des maps),
-- en pixels de notre ScreenGui ; nil = pas de vote à l'écran
local function basVote()
	local v = cadreVote()
	if not v then return nil end
	local bas = v.AbsolutePosition.Y + v.AbsoluteSize.Y
	local info = v:FindFirstChild("InfoVote")
	if info and info:IsA("GuiObject") and info.Visible then bas = math.max(bas, info.AbsolutePosition.Y + info.AbsoluteSize.Y) end
	local adm = v.Parent and v.Parent:FindFirstChild("VoteAdmin")
	if adm and adm:IsA("GuiObject") and adm.Visible then bas = math.max(bas, adm.AbsolutePosition.Y + adm.AbsoluteSize.Y) end
	-- les AbsolutePosition partent du bas de la barre du haut de Roblox ; nos positions partent du haut de NOTRE
	-- ScreenGui (AbsolutePosition.Y = -58 avec IgnoreGuiInset) : on passe dans notre repère
	if U.gui then bas -= U.gui.AbsolutePosition.Y end
	return bas
end

local function placer()
	local P = U.panneau
	if not P then return end
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize or Vector2.new(1450, 900)
	local e = math.max(0.1, U.echelle.Scale)
	local W, H = vs.X / e, vs.Y / e
	local RG = M.REGLAGES
	local h = RG.HAUTEUR
	local k = math.clamp(math.min(1, (W - 40) / RG.LARGEUR, (H - 150) / h), 0.5, 1)
	-- (2026-12-19) le haut libre suit le vrai bas du vote (la ligne « VOTE TO JOIN » et la rangée admin passaient
	-- par-dessus le titre) ; s'il manque un peu de place, le panneau rétrécit au lieu de passer dessous
	local haut = RG.HAUT_LIBRE
	local bv = basVote()
	if bv then haut = math.max(haut, bv / e + 12) end
	local libre = H - haut - RG.BAS_LIBRE
	if libre < h * k and libre >= h * 0.6 then k = libre / h end
	P.ajuste.Scale = k
	local hk = h * k
	local y
	if libre >= hk - 0.5 then
		y = haut + libre / 2
	else
		y = math.clamp(H / 2, 56 + hk / 2, math.max(56 + hk / 2, H - 92 - hk / 2))
	end
	y = math.floor(y + 0.5)
	if P.ancre.Position.Y.Offset ~= y then P.ancre.Position = UDim2.new(0.5, 0, 0, y) end
end

---------------------------------------------------------------------------
-- OUVRIR / FERMER, PILULE
---------------------------------------------------------------------------
local function majPilule()
	local b = U.pilule
	if not b then return end
	local voir = R ~= nil and #R.entrees > 0 and etatPanneau == "ferme" and auLobby() and not occupe()
		and ReplicatedStorage:GetAttribute("Etat") ~= "Match"
	if voir and not b.Visible then
		b.Visible = true
		b.Position = U.pilulePos + UDim2.fromOffset(90, 0)
		S.tween(b, 0.32, { Position = U.pilulePos }, Enum.EasingStyle.Back)
	elseif not voir and b.Visible then
		b.Visible = false
	end
end

fermerPanneau = function(sec, muet)
	local P = U.panneau
	if not P or etatPanneau ~= "ouvert" then return end
	etatPanneau = "fermeture"
	U.auto = false
	local fait = false
	local function fin()
		if fait then return end
		fait = true
		if U.panneau == P then
			U.panneau = nil
			etatPanneau = "ferme"
			arreterAnim()
		end
		P.ancre:Destroy()
		majPilule()
	end
	if sec then
		fin()
		return
	end
	if not muet then S.son("Fermer") end
	S.tween(P.entree, 0.14, { Scale = 0.94 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	S.tween(P.mobile, 0.14, { Position = UDim2.new(0.5, 0, 0.5, 12) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	task.delay(0.15, fin)
end

local function ouvrirPanneau(auto)
	if not R or #R.entrees == 0 then return end
	if U.panneau then
		U.panneau.ancre:Destroy()
		U.panneau = nil
	end
	local ok, P = pcall(construirePanneau, R)
	if not ok then
		warn("[LOBBY] ResultatsMatch : " .. tostring(P))
		etatPanneau = "ferme"
		return
	end
	U.panneau = P
	etatPanneau = "ouvert"
	P.auto = auto == true
	U.auto = P.auto
	U.reste = M.REGLAGES.DUREE
	P.temps.Visible = U.auto
	P.fermer.Activated:Connect(function() fermerPanneau(false) end)
	P.ancre.Parent = U.gui
	placer()
	animerEntree(P)
	demarrerAnim()
	majPilule()
	S.son("Ouvrir")
end

-- ouverture automatique (joueur resté au lobby) dès qu'il est libre, 25 s au plus après la fin
local function essayerOuvrir()
	if not enAttente then return end
	if not R or not auLobby() or ReplicatedStorage:GetAttribute("Etat") == "Match"
		or os.clock() - R.tFin > M.REGLAGES.OUVERTURE_MAX then
		enAttente = false
		return
	end
	if occupe() then return end
	enAttente = false
	ouvrirPanneau(true)
end

local function construireGui()
	local gui = Instance.new("ScreenGui")
	gui.Name = "ResultatsMatch"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	-- au-dessus du lobby (6), SOUS le vote des maps (10), le compte à rebours (27) et les fenêtres plein écran
	gui.DisplayOrder = 8
	gui.Parent = joueur:WaitForChild("PlayerGui")
	U.gui = gui
	U.echelle = nouveau("UIScale", nil, gui)
	majEchelle()
	-- la pilule qui rouvre le panneau (à droite, en face du panneau BATTLE PASS de gauche)
	local tactile = S.tactile()
	local b = Instance.new("TextButton")
	b.Name = "PiluleResultats"
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.pilule
	b.BackgroundTransparency = 0.12
	b.AnchorPoint = Vector2.new(1, 0.5)
	local tel = S.Ecran.telephone() -- (2026-12-21) téléphone : plus petite, en face de la carte BATTLE PASS
	U.pilulePos = UDim2.new(1, -14, tel and 0.34 or tactile and 0.36 or 0.42, 0)
	b.Position = U.pilulePos
	b.Size = UDim2.fromOffset(0, tel and 44 or tactile and 52 or 48)
	b.AutomaticSize = Enum.AutomaticSize.X
	b.Visible = false
	rond(b)
	S.contour(b, 1.5, BLANC, 0.86)
	S.marge(b, 0, 16, 0, 12)
	local l = S.liste(b, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.dessin(b, "podium", { LayoutOrder = 1, Size = UDim2.fromOffset(30, 30) })
	local t = S.texte(b, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Text = "MATCH RESULTS", TextSize = tel and 15 or 18 })
	S.contourTexte(t, 1.6, S.ENCRE, 0)
	local f, ft = S.etiquette(b, "#1", COUL.moi, { Name = "Rang", LayoutOrder = 3, Size = UDim2.fromOffset(0, 24), Visible = false, ZIndex = 3 })
	sansTrad(f)
	U.piluleRang, U.piluleRangTexte = f, ft
	S.survol(b, 1.05)
	b.Activated:Connect(function()
		S.son("clic")
		ouvrirPanneau(false)
	end)
	b.Parent = gui
	U.pilule = b
end

---------------------------------------------------------------------------
-- ÉVÉNEMENTS
---------------------------------------------------------------------------
local function surFin(data)
	if type(data) ~= "table" then return end
	local duree = debutMatch and math.clamp(workspace:GetServerTimeNow() - debutMatch, 0, 3600) or nil
	local etaitAuLobby = auLobby()
	local res = lireResultats(data, duree, etaitAuLobby)
	if #res.entrees == 0 then return end
	R = res
	-- la place du joueur sur la pilule
	if U.piluleRang then
		U.piluleRang.Visible = res.rang ~= nil
		if res.rang then
			U.piluleRangTexte.Text = "#" .. tostring(res.rang)
			U.piluleRang.BackgroundColor3 = (RANG[res.rang] and RANG[res.rang].c) or COUL.moi
			U.piluleRangTexte.TextColor3 = RANG[res.rang] and S.ENCRE or BLANC
			local st = U.piluleRangTexte:FindFirstChild("ContourTexte")
			if st then st.Transparency = RANG[res.rang] and 1 or 0 end
		end
	end
	-- resté au lobby : le panneau s'ouvre (dès qu'il est libre) ; revenu du match : la pilule seulement
	enAttente = etaitAuLobby
	if etaitAuLobby then
		essayerOuvrir()
	end
	majPilule()
end

local function surEtat()
	local e = ReplicatedStorage:GetAttribute("Etat")
	if e == "Match" and etatPrecedent ~= "Match" then
		debutMatch = nil
		majDebut()
		-- un nouveau match commence : les résultats du précédent s'effacent
		R = nil
		enAttente = false
		fermerPanneau(true)
		table.clear(attentesPortrait)
	end
	etatPrecedent = e
	majPilule()
end

local function entretien()
	if etatPanneau == "ouvert" and U.panneau then
		placer() -- (2026-12-19) le vote peut changer de hauteur (ligne « VOTE TO JOIN », rangée admin)
		if not auLobby() then
			fermerPanneau(true)
		elseif occupe() then
			fermerPanneau(false, true) -- rangé dans la pilule (il fait autre chose)
		elseif U.panneau.auto then
			-- ouvert tout seul et le vote des maps arrive dessus (petit écran) : rangé dans la pilule ; rouvert à la main,
			-- il reste (le vote passe devant lui)
			local v = cadreVote()
			if v and chevauche(U.panneau.corps, v) then fermerPanneau(false, true) end
		end
	end
	essayerOuvrir()
	majPilule()
	if #attentesPortrait > 0 and os.clock() - dernierRelance > 1 then
		dernierRelance = os.clock()
		relancerPortraits()
	end
end

function M.init(c)
	ctx = c
	S = c.S
	construireGui()
	-- sons des boutons du lobby (survol / clic) sur ce ScreenGui aussi
	local sb = ctx.modules and ctx.modules.SonsBoutons
	if sb and type(sb.brancher) == "function" then pcall(sb.brancher, U.gui) end
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
		majEchelle()
		placer()
	end)
	-- durée jouée
	ReplicatedStorage:GetAttributeChangedSignal("Etat"):Connect(surEtat)
	ReplicatedStorage:GetAttributeChangedSignal("Fin"):Connect(majDebut)
	etatPrecedent = ReplicatedStorage:GetAttribute("Etat")
	majDebut()
	-- bots du lobby : bustes pris à l'avance (ce sont les mêmes que ceux du match)
	task.spawn(function()
		local lb = workspace:WaitForChild("LobbyBots", 120)
		if not lb then return end
		for _, m in ipairs(lb:GetChildren()) do surBotLobby(m) end
		lb.ChildAdded:Connect(surBotLobby)
	end)
	-- fin du match : le même envoi que l'écran de fin
	task.spawn(function()
		local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes", 60)
		local fin = remotes and remotes:WaitForChild("Fin", 60)
		if not (fin and fin:IsA("RemoteEvent")) then
			warn("[LOBBY] ResultatsMatch : ArenaRemotes.Fin introuvable")
			return
		end
		fin.OnClientEvent:Connect(function(data)
			local ok, err = pcall(surFin, data)
			if not ok then warn("[LOBBY] ResultatsMatch : " .. tostring(err)) end
		end)
		-- l'ancien écran de fin d'ArenaJeu se tait pour les joueurs du lobby (patch J1)
		joueur:SetAttribute("ResultatsLobby", true)
	end)
	ctx.surMode(function(enLobby)
		if not enLobby then fermerPanneau(true) end
		majPilule()
	end)
	task.spawn(function()
		while true do
			task.wait(0.2)
			local ok, err = pcall(entretien)
			if not ok then
				warn("[LOBBY] ResultatsMatch : " .. tostring(err))
				task.wait(1)
			end
		end
	end)
end

-- (test hors du jeu : construit le panneau détaché à partir de résultats donnés)
M._test = {
	construirePanneau = function(style, res)
		S = S or style
		return construirePanneau(res)
	end,
	meilleurs = meilleurs,
	mmss = mmss,
	kdTexte = kdTexte,
}

return M
