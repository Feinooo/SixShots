--[[
	SIX SHOTS — SERVEUR
	Script à mettre dans ServerScriptService.

	Arène FPS en chacun pour soi : un revolver (6 balles) + un couteau,
	manches chronométrées, pièces, niveaux et skins de revolver.
	Le serveur construit toute la carte (Dust Town + le lobby), fabrique les armes,
	vérifie chaque tir envoyé par les clients et fait jouer les bots.

	Tous les réglages sont en haut : CONFIG et SKINS.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local CONFIG = {
	NOM_JEU = "SIX SHOTS",
	DATASTORE = "SixShots_Joueurs_v1",
	NETTOYER = true,            -- supprime la Baseplate et la SpawnLocation du modèle de base

	JOUEURS_MIN = 2,            -- joueurs nécessaires pour lancer une manche SANS bots
	REMPLIR_AVEC_BOTS = 6,      -- on complète avec des bots jusqu'à ce nombre de combattants (0 = pas de bots)
	DUREE_PAUSE = 15,           -- secondes au lobby entre deux manches
	DUREE_MANCHE = 180,
	DUREE_FIN = 8,              -- écran de fin de manche
	KILLS_VICTOIRE = 20,        -- le premier à ce nombre de kills gagne direct

	PV = 100,
	VITESSE = 18,
	REAPPARITION = 3,
	PROTECTION = 2,             -- invincibilité à l'apparition (annulée dès qu'on tire)
	SOIN_KILL = 25,             -- PV rendus au tueur

	REVOLVER = { DEGATS = 50, TETE = 100, BALLES = 6, CADENCE = 0.38, RECHARGE = 1.9, PORTEE = 500 },
	COUTEAU = { DEGATS = 100, PORTEE = 7.5, CADENCE = 0.6 },
	TOLERANCE = 7,              -- marge (studs) pour accepter un tir du client malgré le ping

	PIECES_KILL = 10, PIECES_TETE = 5, PIECES_MANCHE = 10, PIECES_VICTOIRE = 60, PIECES_NIVEAU = 25,
	XP_KILL = 20, XP_TETE = 10, XP_MANCHE = 20, XP_VICTOIRE = 80,

	BOT = { VITESSE = 16, CADENCE = 1.25, PRECISION = 0.45, VUE = 180 },

	ARENE = Vector3.new(0, 0, 0),       -- centre de l'arène, au niveau du sol
	LOBBY = Vector3.new(0, 300, 1500),  -- centre du lobby (loin, dans le ciel)
}

-- Skins de revolver (le couteau prend les mêmes couleurs).
-- matMetal / matBois = nom d'un Enum.Material. accent = bandes néon (facultatif).
local SKINS = {
	{ id = "Classic", nom = "Classic", prix = 0,    niveau = 1,  metal = Color3.fromRGB(70, 72, 78),    matMetal = "Metal",  bois = Color3.fromRGB(112, 70, 40),  matBois = "Wood" },
	{ id = "Desert",  nom = "Desert",  prix = 300,  niveau = 1,  metal = Color3.fromRGB(196, 168, 120), matMetal = "Metal",  bois = Color3.fromRGB(86, 52, 28),   matBois = "WoodPlanks" },
	{ id = "Ivory",   nom = "Ivory",   prix = 600,  niveau = 3,  metal = Color3.fromRGB(40, 40, 44),    matMetal = "Metal",  bois = Color3.fromRGB(235, 228, 210), matBois = "Marble" },
	{ id = "Frost",   nom = "Frost",   prix = 900,  niveau = 5,  metal = Color3.fromRGB(170, 215, 255), matMetal = "Ice",    bois = Color3.fromRGB(225, 240, 255), matBois = "Glass", accent = Color3.fromRGB(120, 200, 255) },
	{ id = "Toxic",   nom = "Toxic",   prix = 1500, niveau = 8,  metal = Color3.fromRGB(35, 38, 35),    matMetal = "Metal",  bois = Color3.fromRGB(25, 25, 25),   matBois = "SmoothPlastic", accent = Color3.fromRGB(90, 255, 80) },
	{ id = "Gold",    nom = "Gold",    prix = 2500, niveau = 10, metal = Color3.fromRGB(255, 196, 60),  matMetal = "Foil",   bois = Color3.fromRGB(30, 22, 18),   matBois = "Wood" },
	{ id = "Inferno", nom = "Inferno", prix = 4000, niveau = 15, metal = Color3.fromRGB(40, 25, 22),    matMetal = "Basalt", bois = Color3.fromRGB(60, 20, 10),   matBois = "CrackedLava", accent = Color3.fromRGB(255, 110, 30) },
	{ id = "Galaxy",  nom = "Galaxy",  prix = 7500, niveau = 20, metal = Color3.fromRGB(70, 30, 140),   matMetal = "Glass",  bois = Color3.fromRGB(20, 10, 45),   matBois = "SmoothPlastic", accent = Color3.fromRGB(200, 120, 255) },
}

-- Points d'apparition dans l'arène (x, z par rapport au centre)
local SPAWNS = {
	{ -100, -4 }, { 100, 4 }, { 0, -100 }, { 0, 100 },
	{ -98, -98 }, { 98, -98 }, { -98, 98 }, { 98, 98 },
	{ -45, -12 }, { 45, 12 }, { -18, 10 }, { 22, -6 },
	{ -72, 62 }, { 75, -62 }, { -74, -62 }, { 30, 66 },
}

local NOMS_BOTS = { "Dusty", "Jesse", "Clint", "Billy", "Wyatt", "Annie", "Doc", "Buck", "Colt", "Maverick", "Rattler", "Sundance" }

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local A = CONFIG.ARENE
local SKIN_PAR_ID = {}
for _, s in ipairs(SKINS) do SKIN_PAR_ID[s.id] = s end

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function bloc(parent, taille, cf, couleur, materiau, nom, forme)
	local p = Instance.new("Part")
	p.Name = nom or "Bloc"
	p.Anchored = true
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = materiau or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function panneau(partie, texte, face, couleur)
	local g = Instance.new("SurfaceGui")
	g.Face = face or Enum.NormalId.Front
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 40
	g.Parent = partie
	nouveau("TextLabel", {
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = texte, TextScaled = true,
		Font = Enum.Font.Antique, TextColor3 = couleur or Color3.fromRGB(250, 228, 180),
		TextStrokeTransparency = 0.5,
	}, g)
	return g
end

if CONFIG.NETTOYER then
	for _, nom in ipairs({ "Baseplate", "SpawnLocation" }) do
		local o = workspace:FindFirstChild(nom)
		if o then o:Destroy() end
	end
end

Players.CharacterAutoLoads = false

---------------------------------------------------------------------------
-- REMOTES + CONFIG PUBLIÉE POUR LES CLIENTS
---------------------------------------------------------------------------
local dossierRemotes = nouveau("Folder", { Name = "ArenaRemotes" }, ReplicatedStorage)
local function remote(nom, estFonction)
	return nouveau(estFonction and "RemoteFunction" or "RemoteEvent", { Name = nom }, dossierRemotes)
end
local R = {
	Tir = remote("Tir"), Recharger = remote("Recharger"), Couteau = remote("Couteau"),
	Effet = remote("Effet"), Touche = remote("Touche"), Degat = remote("Degat"),
	KillFeed = remote("KillFeed"), Kill = remote("Kill"), Mort = remote("Mort"),
	Fin = remote("Fin"), Message = remote("Message"), Niveau = remote("Niveau"),
	Boutique = remote("Boutique", true),
}

ReplicatedStorage:SetAttribute("NomJeu", CONFIG.NOM_JEU)
ReplicatedStorage:SetAttribute("Config", HttpService:JSONEncode({
	cadence = CONFIG.REVOLVER.CADENCE, recharge = CONFIG.REVOLVER.RECHARGE, balles = CONFIG.REVOLVER.BALLES,
	portee = CONFIG.REVOLVER.PORTEE, couteau = CONFIG.COUTEAU.CADENCE, killsVictoire = CONFIG.KILLS_VICTOIRE,
	reapparition = CONFIG.REAPPARITION,
}))
do
	local liste = {}
	for _, s in ipairs(SKINS) do table.insert(liste, { id = s.id, nom = s.nom, prix = s.prix, niveau = s.niveau }) end
	ReplicatedStorage:SetAttribute("Skins", HttpService:JSONEncode(liste))
end
ReplicatedStorage:SetAttribute("Etat", "Attente")
ReplicatedStorage:SetAttribute("Fin", 0)
ReplicatedStorage:SetAttribute("Scores", "[]")

---------------------------------------------------------------------------
-- ARMES (modèles rangés dans ReplicatedStorage.ArenaModeles)
-- Le canon pointe vers l'avant de la Handle (-Z) : le perso tient l'arme droit devant lui.
---------------------------------------------------------------------------
local dossierModeles = nouveau("Folder", { Name = "ArenaModeles" }, ReplicatedStorage)

local function pieceArme(parent, nom, taille, cf, couleur, materiau, forme)
	local p = Instance.new("Part")
	p.Name = nom
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = materiau
	p.Anchored = false
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function souder(modele, racine)
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") and p ~= racine then
			nouveau("WeldConstraint", { Part0 = racine, Part1 = p }, p)
		end
	end
end

local CYL = Enum.PartType.Cylinder
local Y90 = CFrame.Angles(0, math.rad(90), 0)

local function construireRevolver(skin)
	local outil = nouveau("Tool", { Name = "Revolver", CanBeDropped = false, RequiresHandle = true, ToolTip = "Revolver" })
	outil:SetAttribute("Skin", skin.id)
	local metal, mm = skin.metal, Enum.Material[skin.matMetal]
	local bois, mb = skin.bois, Enum.Material[skin.matBois]
	local h = pieceArme(outil, "Handle", Vector3.new(0.32, 0.95, 0.5), CFrame.new(0, 0, 0.05), bois, mb)
	pieceArme(outil, "Crosse", Vector3.new(0.34, 0.3, 0.56), CFrame.new(0, -0.42, 0.1), bois, mb)
	pieceArme(outil, "Carcasse", Vector3.new(0.34, 0.42, 1.0), CFrame.new(0, 0.62, -0.3), metal, mm)
	pieceArme(outil, "Barillet", Vector3.new(0.62, 0.56, 0.56), CFrame.new(0, 0.66, -0.42) * Y90, metal, mm, CYL)
	pieceArme(outil, "Canon", Vector3.new(1.5, 0.22, 0.22), CFrame.new(0, 0.74, -1.5) * Y90, metal, mm, CYL)
	pieceArme(outil, "SousCanon", Vector3.new(0.14, 0.12, 1.1), CFrame.new(0, 0.58, -1.35), metal, mm)
	pieceArme(outil, "Guidon", Vector3.new(0.06, 0.14, 0.1), CFrame.new(0, 0.9, -2.15), metal, mm)
	pieceArme(outil, "Chien", Vector3.new(0.1, 0.26, 0.16), CFrame.new(0, 0.86, 0.18) * CFrame.Angles(math.rad(-25), 0, 0), metal, mm)
	pieceArme(outil, "Pontet", Vector3.new(0.08, 0.06, 0.42), CFrame.new(0, 0.2, -0.38), metal, mm)
	pieceArme(outil, "Detente", Vector3.new(0.06, 0.22, 0.06), CFrame.new(0, 0.32, -0.3), metal, mm)
	if skin.accent then
		pieceArme(outil, "Ligne", Vector3.new(0.36, 0.06, 1.02), CFrame.new(0, 0.62, -0.3), skin.accent, Enum.Material.Neon)
		pieceArme(outil, "Anneau", Vector3.new(0.08, 0.3, 0.3), CFrame.new(0, 0.74, -2.2) * Y90, skin.accent, Enum.Material.Neon, CYL)
		pieceArme(outil, "LigneCrosse", Vector3.new(0.36, 0.06, 0.52), CFrame.new(0, -0.1, 0.05), skin.accent, Enum.Material.Neon)
	end
	local bout = Instance.new("Attachment")
	bout.Name = "Bout"
	bout.Position = h.CFrame:PointToObjectSpace(Vector3.new(0, 0.74, -2.3))
	bout.Parent = h
	souder(outil, h)
	return outil
end

local function construireCouteau(skin)
	local outil = nouveau("Tool", { Name = "Knife", CanBeDropped = false, RequiresHandle = true, ToolTip = "Knife" })
	outil:SetAttribute("Skin", skin.id)
	local metal, mm = skin.metal, Enum.Material[skin.matMetal]
	local bois, mb = skin.bois, Enum.Material[skin.matBois]
	local h = pieceArme(outil, "Handle", Vector3.new(0.24, 0.28, 0.85), CFrame.new(0, 0, 0.1), bois, mb)
	pieceArme(outil, "Garde", Vector3.new(0.18, 0.5, 0.12), CFrame.new(0, 0, -0.38), metal, mm)
	pieceArme(outil, "Lame", Vector3.new(0.05, 0.32, 1.3), CFrame.new(0, 0.02, -1.1), Color3.fromRGB(205, 210, 215), Enum.Material.Metal)
	pieceArme(outil, "Pointe", Vector3.new(0.05, 0.18, 0.35), CFrame.new(0, 0.09, -1.9), Color3.fromRGB(205, 210, 215), Enum.Material.Metal)
	pieceArme(outil, "Dos", Vector3.new(0.07, 0.07, 1.25), CFrame.new(0, 0.16, -1.1), metal, mm)
	if skin.accent then
		pieceArme(outil, "Ligne", Vector3.new(0.07, 0.06, 1.0), CFrame.new(0, -0.08, -1.05), skin.accent, Enum.Material.Neon)
	end
	souder(outil, h)
	return outil
end

for _, s in ipairs(SKINS) do
	local r = construireRevolver(s)
	r.Name = "Revolver_" .. s.id
	r.Parent = dossierModeles
	local c = construireCouteau(s)
	c.Name = "Knife_" .. s.id
	c.Parent = dossierModeles
end

local function cloneArme(type, skinId)
	local modele = dossierModeles:FindFirstChild(type .. "_" .. tostring(skinId)) or dossierModeles:FindFirstChild(type .. "_Classic")
	local o = modele:Clone()
	o.Name = type
	return o
end

---------------------------------------------------------------------------
-- LA CARTE : DUST TOWN (ville du Far West dans un canyon)
---------------------------------------------------------------------------
local C = {
	sable = Color3.fromRGB(222, 186, 128), terre = Color3.fromRGB(176, 128, 82),
	bois = Color3.fromRGB(128, 86, 50), boisFonce = Color3.fromRGB(84, 56, 34), boisClair = Color3.fromRGB(170, 124, 80),
	toit = Color3.fromRGB(92, 58, 38), vitre = Color3.fromRGB(40, 34, 30), cactus = Color3.fromRGB(86, 140, 70),
	foin = Color3.fromRGB(226, 196, 104), toile = Color3.fromRGB(236, 226, 200), grange = Color3.fromRGB(150, 60, 45),
	pierre = Color3.fromRGB(150, 140, 125),
}
local ROCHES = { Color3.fromRGB(184, 104, 62), Color3.fromRGB(160, 88, 54), Color3.fromRGB(200, 128, 78), Color3.fromRGB(172, 98, 66) }
local rngCarte = Random.new(1849)
local function couleurRoche() return ROCHES[rngCarte:NextInteger(1, #ROCHES)] end
local function P(x, y, z) return CFrame.new(A.X + x, A.Y + y, A.Z + z) end

local dossierCarte = nouveau("Folder", { Name = "ArenaCarte" }, workspace)
local dossierLobby = nouveau("Folder", { Name = "ArenaLobby" }, workspace)
local dossierBots = nouveau("Folder", { Name = "ArenaBots" }, workspace)

local function batiment(x, z, l, p, h, couleur, nom, face, echelle)
	local m = nouveau("Model", { Name = nom }, dossierCarte)
	-- la façade est du côté -Z local ; face = 1 → elle regarde +Z dans le monde
	local base = P(x, 0, z) * CFrame.Angles(0, face == 1 and math.pi or 0, 0)
	local av = -p / 2
	local W = Enum.Material.Wood
	bloc(m, Vector3.new(l, h, p), base * CFrame.new(0, h / 2, 0), couleur, Enum.Material.WoodPlanks, "Murs")
	bloc(m, Vector3.new(l + 2, 0.8, p + 2), base * CFrame.new(0, h + 0.4, 0), C.toit, W, "Toit")
	bloc(m, Vector3.new(l + 0.6, 5, 0.8), base * CFrame.new(0, h + 2.5, av - 0.6), couleur:Lerp(Color3.new(0, 0, 0), 0.12), Enum.Material.WoodPlanks, "Facade")
	local enseigne = bloc(m, Vector3.new(l * 0.75, 3, 0.3), base * CFrame.new(0, h + 2.6, av - 1.15), C.boisFonce, W, "Enseigne")
	panneau(enseigne, nom)
	-- porche + auvent
	bloc(m, Vector3.new(l, 0.8, 6), base * CFrame.new(0, 0.4, av - 3), C.boisFonce, Enum.Material.WoodPlanks, "Porche")
	local hp = math.min(9, h - 2)
	bloc(m, Vector3.new(l + 0.4, 0.5, 6.6), base * CFrame.new(0, hp + 0.25, av - 3.1), C.toit, W, "Auvent")
	for i = 0, 3 do
		local px = -l / 2 + 0.6 + i * (l - 1.2) / 3
		bloc(m, Vector3.new(0.6, hp - 0.8, 0.6), base * CFrame.new(px, 0.8 + (hp - 0.8) / 2, av - 5.9), C.bois, W, "Poteau")
	end
	-- porte + fenêtres
	bloc(m, Vector3.new(4.5, 7.5, 0.4), base * CFrame.new(0, 0.8 + 3.75, av - 0.1), C.boisFonce, W, "Porte")
	for _, sx in ipairs({ -1, 1 }) do
		bloc(m, Vector3.new(3.6, 3.6, 0.3), base * CFrame.new(sx * l / 4, 4.6, av - 0.1), C.vitre, Enum.Material.Glass, "Fenetre")
		if h >= 15 then
			bloc(m, Vector3.new(3.6, 3.6, 0.3), base * CFrame.new(sx * l / 4, h - 4, av - 0.1), C.vitre, Enum.Material.Glass, "Fenetre")
		end
	end
	if h >= 15 then
		bloc(m, Vector3.new(3.6, 3.6, 0.3), base * CFrame.new(0, h - 4, av - 0.1), C.vitre, Enum.Material.Glass, "Fenetre")
	end
	-- échelle pour monter sur le toit
	if echelle then
		local th = math.ceil((h + 0.8) / 2) * 2
		local tr = Instance.new("TrussPart")
		tr.Anchored = true
		tr.Size = Vector3.new(2, th, 2)
		tr.CFrame = base * CFrame.new(l / 2 + 2, th / 2, p / 4)
		tr.Color = C.boisFonce
		tr.Material = W
		tr.Parent = m
	end
end

local function grange(x, z, l, p, h, nom, face)
	local m = nouveau("Model", { Name = nom }, dossierCarte)
	local base = P(x, 0, z) * CFrame.Angles(0, face == 1 and math.pi or 0, 0)
	local W = Enum.Material.Wood
	bloc(m, Vector3.new(l, 0.6, p), base * CFrame.new(0, 0.3, 0), C.boisFonce, Enum.Material.WoodPlanks, "Plancher")
	for ix = -1, 1 do
		for _, iz in ipairs({ -1, 1 }) do
			bloc(m, Vector3.new(1, h, 1), base * CFrame.new(ix * (l / 2 - 0.5), h / 2, iz * (p / 2 - 0.5)), C.bois, W, "Poteau")
		end
	end
	bloc(m, Vector3.new(l, h, 0.8), base * CFrame.new(0, h / 2, p / 2 - 0.4), C.grange, Enum.Material.WoodPlanks, "Fond")
	for _, sx in ipairs({ -1, 1 }) do
		bloc(m, Vector3.new(0.8, h * 0.45, p - 1), base * CFrame.new(sx * (l / 2 - 0.4), h * 0.225, 0), C.grange, Enum.Material.WoodPlanks, "Cote")
	end
	local a = math.rad(22)
	local lp = (p / 2 + 1.5) / math.cos(a)
	for _, sz in ipairs({ -1, 1 }) do
		bloc(m, Vector3.new(l + 2, 0.8, lp), base * CFrame.new(0, h + math.tan(a) * p / 4, sz * p / 4) * CFrame.Angles(-sz * a, 0, 0), C.toit, W, "Toit")
	end
	local enseigne = bloc(m, Vector3.new(l * 0.6, 2.4, 0.3), base * CFrame.new(0, h - 1.4, -p / 2 + 0.3), C.boisFonce, W, "Enseigne")
	panneau(enseigne, nom)
	for i, pos in ipairs({ { -7, 3 }, { 0, 5 }, { 7, 2 } }) do
		bloc(m, Vector3.new(5, 3, 3), base * CFrame.new(pos[1], 2.1, pos[2]) * CFrame.Angles(0, i * 0.3, 0), C.foin, Enum.Material.Fabric, "Foin")
	end
end

local function chateauDEau(x, z)
	local m = nouveau("Model", { Name = "WaterTower" }, dossierCarte)
	local o = P(x, 0, z)
	local hP = 18
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			bloc(m, Vector3.new(1.2, hP, 1.2), o * CFrame.new(sx * 4, hP / 2, sz * 4), C.bois, Enum.Material.Wood, "Pied")
		end
		bloc(m, Vector3.new(0.5, 0.5, 11), o * CFrame.new(sx * 4, 7, 0) * CFrame.Angles(math.rad(38), 0, 0), C.boisFonce, Enum.Material.Wood, "Croisillon")
	end
	bloc(m, Vector3.new(11, 1, 11), o * CFrame.new(0, hP + 0.5, 0), C.boisFonce, Enum.Material.WoodPlanks, "Plateforme")
	bloc(m, Vector3.new(8, 7, 7), o * CFrame.new(0, hP + 5, 0) * CFrame.Angles(0, 0, math.pi / 2), C.bois, Enum.Material.WoodPlanks, "Reservoir", CYL)
	bloc(m, Vector3.new(0.6, 7.6, 7.6), o * CFrame.new(0, hP + 9.2, 0) * CFrame.Angles(0, 0, math.pi / 2), C.toit, Enum.Material.Wood, "Couvercle", CYL)
	local tr = Instance.new("TrussPart")
	tr.Anchored = true
	tr.Size = Vector3.new(2, 20, 2)
	tr.CFrame = o * CFrame.new(6.5, 10, 0)
	tr.Color = C.boisFonce
	tr.Material = Enum.Material.Wood
	tr.Parent = m
end

local function puits(x, z)
	local m = nouveau("Model", { Name = "Well" }, dossierCarte)
	bloc(m, Vector3.new(3, 7, 7), P(x, 1.5, z) * CFrame.Angles(0, 0, math.pi / 2), C.pierre, Enum.Material.Cobblestone, "Puits", CYL)
	bloc(m, Vector3.new(0.3, 5.6, 5.6), P(x, 2.95, z) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(40, 70, 90), Enum.Material.Glass, "Eau", CYL)
	for _, sx in ipairs({ -1, 1 }) do
		bloc(m, Vector3.new(0.6, 6, 0.6), P(x + sx * 3, 5, z), C.bois, Enum.Material.Wood, "Montant")
	end
	bloc(m, Vector3.new(8, 0.6, 5), P(x, 8.2, z), C.toit, Enum.Material.Wood, "Toit")
end

local function chariot(x, z, angle)
	local m = nouveau("Model", { Name = "Wagon" }, dossierCarte)
	local o = P(x, 0, z) * CFrame.Angles(0, angle, 0)
	bloc(m, Vector3.new(5, 2.5, 10), o * CFrame.new(0, 2.6, 0), C.bois, Enum.Material.WoodPlanks, "Caisse")
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			bloc(m, Vector3.new(0.5, 3, 3), o * CFrame.new(sx * 2.8, 1.5, sz * 3.2), C.boisFonce, Enum.Material.Wood, "Roue", CYL)
		end
	end
	bloc(m, Vector3.new(9, 5, 5), o * CFrame.new(0, 3.85, 0) * Y90, C.toile, Enum.Material.Fabric, "Bache", CYL)
	bloc(m, Vector3.new(0.4, 0.4, 4), o * CFrame.new(0, 1.5, -7), C.boisFonce, Enum.Material.Wood, "Timon")
end

local function caisses(x, z, n)
	local m = nouveau("Model", { Name = "Crates" }, dossierCarte)
	for i = 1, n do
		local dx, dz, dy = (i - 1) % 2 * 4.3, math.floor((i - 1) / 2) % 2 * 4.3, (i > 4) and 4 or 0
		bloc(m, Vector3.new(4, 4, 4), P(x + dx, 2 + dy, z + dz) * CFrame.Angles(0, rngCarte:NextNumber(-0.2, 0.2), 0), C.boisClair, Enum.Material.WoodPlanks, "Caisse")
	end
	if n >= 3 then
		bloc(m, Vector3.new(4, 4, 4), P(x + 2, 6, z + 1), C.boisClair, Enum.Material.WoodPlanks, "Caisse")
	end
end

local function tonneau(x, z)
	bloc(dossierCarte, Vector3.new(3.4, 2.6, 2.6), P(x, 1.7, z) * CFrame.Angles(0, 0, math.pi / 2), C.bois, Enum.Material.Wood, "Tonneau", CYL)
end

local function cactus(x, z, h)
	local m = nouveau("Model", { Name = "Cactus" }, dossierCarte)
	local o = P(x, 0, z) * CFrame.Angles(0, rngCarte:NextNumber(0, 6.28), 0)
	local G = Enum.Material.Grass
	bloc(m, Vector3.new(h, 1.8, 1.8), o * CFrame.new(0, h / 2, 0) * CFrame.Angles(0, 0, math.pi / 2), C.cactus, G, "Tronc", CYL)
	bloc(m, Vector3.new(1.8, 1.8, 1.8), o * CFrame.new(0, h, 0), C.cactus, G, "Sommet", Enum.PartType.Ball)
	for _, sx in ipairs({ -1, 1 }) do
		local hb = h * (sx == 1 and 0.55 or 0.4)
		bloc(m, Vector3.new(1.8, 1.2, 1.2), o * CFrame.new(sx * 1.4, hb, 0), C.cactus, G, "Bras", CYL)
		bloc(m, Vector3.new(2.6, 1.2, 1.2), o * CFrame.new(sx * 2.2, hb + 1.1, 0) * CFrame.Angles(0, 0, math.pi / 2), C.cactus, G, "Bras", CYL)
	end
end

local function rocher(x, z, taille)
	for _ = 1, 3 do
		local s = taille * rngCarte:NextNumber(0.6, 1)
		bloc(dossierCarte, Vector3.new(s * 1.3, s, s * 1.1),
			P(x + rngCarte:NextNumber(-taille / 2, taille / 2), s * 0.35, z + rngCarte:NextNumber(-taille / 2, taille / 2))
				* CFrame.Angles(rngCarte:NextNumber(-0.4, 0.4), rngCarte:NextNumber(0, 6.28), rngCarte:NextNumber(-0.4, 0.4)),
			couleurRoche(), Enum.Material.Rock, "Rocher")
	end
end

local function barriere(x1, z1, x2, z2)
	local a = A + Vector3.new(x1, 0, z1)
	local b = A + Vector3.new(x2, 0, z2)
	local L = (b - a).Magnitude
	local cf = CFrame.lookAt(a, b)
	local n = math.max(1, math.floor(L / 5))
	for i = 0, n do
		bloc(dossierCarte, Vector3.new(0.6, 3.6, 0.6), cf * CFrame.new(0, 1.8, -L * i / n), C.bois, Enum.Material.Wood, "Piquet")
	end
	for _, hh in ipairs({ 1.4, 2.8 }) do
		bloc(dossierCarte, Vector3.new(0.3, 0.4, L), cf * CFrame.new(0, hh, -L / 2), C.boisClair, Enum.Material.Wood, "Lisse")
	end
end

local function cimetiere(x, z)
	for i = 0, 3 do
		for j = 0, 2 do
			local o = P(x - 9 + i * 6, 0, z - 6 + j * 6) * CFrame.Angles(0, rngCarte:NextNumber(-0.15, 0.15), rngCarte:NextNumber(-0.08, 0.08))
			bloc(dossierCarte, Vector3.new(0.5, 3.4, 0.5), o * CFrame.new(0, 1.7, 0), C.boisClair, Enum.Material.Wood, "Croix")
			bloc(dossierCarte, Vector3.new(1.8, 0.45, 0.5), o * CFrame.new(0, 2.5, 0), C.boisClair, Enum.Material.Wood, "Croix")
			bloc(dossierCarte, Vector3.new(2, 0.7, 4), o * CFrame.new(0, 0.2, 1.6), C.terre, Enum.Material.Ground, "Tombe")
		end
	end
	barriere(x - 13, z - 10, x + 13, z - 10)
	barriere(x + 13, z - 10, x + 13, z + 12)
	barriere(x - 13, z + 12, x - 13, z - 10)
end

local function portail(x)
	for _, z in ipairs({ -18, 18 }) do
		bloc(dossierCarte, Vector3.new(1.6, 18, 1.6), P(x, 9, z), C.bois, Enum.Material.Wood, "Poteau")
	end
	bloc(dossierCarte, Vector3.new(1.8, 1.6, 38), P(x, 17.6, 0), C.boisFonce, Enum.Material.Wood, "Poutre")
	local e = bloc(dossierCarte, Vector3.new(0.4, 3.4, 16), P(x, 14.8, 0), C.boisFonce, Enum.Material.Wood, "Enseigne")
	panneau(e, "DUST TOWN", Enum.NormalId.Left)
	panneau(e, "DUST TOWN", Enum.NormalId.Right)
end

local function construireCarte()
	-- sol, rue, ornières
	bloc(dossierCarte, Vector3.new(320, 6, 320), P(0, -3, 0), C.sable, Enum.Material.Sand, "Sol")
	bloc(dossierCarte, Vector3.new(230, 0.3, 32), P(0, 0.15, 0), C.terre, Enum.Material.Ground, "Rue")
	for _, z in ipairs({ -5, 5 }) do
		bloc(dossierCarte, Vector3.new(230, 0.32, 1.4), P(0, 0.16, z), C.terre:Lerp(Color3.new(0, 0, 0), 0.15), Enum.Material.Ground, "Orniere")
	end

	-- falaises du canyon tout autour
	for cote = 1, 4 do
		for i = -6, 6 do
			local h = rngCarte:NextNumber(38, 62)
			local t = i * 22
			local x, z, rot
			if cote == 1 then
				x, z, rot = t, -128, 0
			elseif cote == 2 then
				x, z, rot = t, 128, 0
			elseif cote == 3 then
				x, z, rot = -128, t, math.pi / 2
			else
				x, z, rot = 128, t, math.pi / 2
			end
			local largeur, epaisseur = rngCarte:NextNumber(24, 34), rngCarte:NextNumber(18, 26)
			local cf = P(x, h / 2 - 2, z) * CFrame.Angles(0, rot + rngCarte:NextNumber(-0.25, 0.25), rngCarte:NextNumber(-0.06, 0.06))
			local couleur = couleurRoche()
			bloc(dossierCarte, Vector3.new(largeur, h, epaisseur), cf, couleur, Enum.Material.Rock, "Falaise")
			bloc(dossierCarte, Vector3.new(largeur + 0.6, 2.5, epaisseur + 0.6), cf * CFrame.new(0, rngCarte:NextNumber(-h / 4, h / 4), 0),
				couleur:Lerp(Color3.new(0, 0, 0), 0.2), Enum.Material.Sandstone, "Strate")
		end
	end
	-- murs invisibles (on ne peut pas sortir, les balles passent au travers)
	for _, mur in ipairs({ { 0, -114, 240, 2 }, { 0, 114, 240, 2 }, { -114, 0, 2, 240 }, { 114, 0, 2, 240 } }) do
		local p = bloc(dossierCarte, Vector3.new(mur[3], 400, mur[4]), P(mur[1], 200, mur[2]), Color3.new(1, 1, 1), nil, "MurInvisible")
		p.Transparency = 1
		p.CanQuery = false
		p.CastShadow = false
	end

	-- rangée nord (façades vers le sud) et rangée sud (façades vers le nord)
	batiment(-62, -38, 30, 24, 18, Color3.fromRGB(150, 70, 50), "SALOON", 1, true)
	batiment(-24, -38, 22, 22, 15, Color3.fromRGB(110, 120, 130), "BANK", 1, false)
	batiment(12, -38, 24, 22, 13, Color3.fromRGB(196, 160, 110), "GENERAL STORE", 1, true)
	batiment(54, -38, 32, 24, 22, Color3.fromRGB(90, 110, 80), "HOTEL", 1, false)
	batiment(-60, 38, 28, 24, 16, Color3.fromRGB(170, 120, 70), "SHERIFF", -1, true)
	batiment(-22, 38, 24, 22, 14, Color3.fromRGB(130, 90, 110), "POST OFFICE", -1, false)
	grange(18, 40, 28, 22, 12, "STABLE", -1)
	batiment(58, 38, 26, 24, 18, Color3.fromRGB(80, 70, 70), "UNDERTAKER", -1, true)

	-- la rue
	puits(0, 0)
	chariot(-40, 7, math.pi / 2)
	chariot(38, -8, math.pi / 2 + 0.2)
	caisses(-86, -10, 3)
	caisses(82, 6, 3)
	caisses(26, 11, 2)
	for _, t in ipairs({ { -12, -13 }, { 12, 13 }, { 60, 12 }, { -58, -12 }, { -70, 13 }, { 70, -12 }, { -6, 14 } }) do
		tonneau(t[1], t[2])
	end
	bloc(dossierCarte, Vector3.new(8, 2.2, 3), P(-26, 1.1, -14), C.bois, Enum.Material.WoodPlanks, "Abreuvoir")
	bloc(dossierCarte, Vector3.new(7.4, 0.2, 2.4), P(-26, 2.15, -14), Color3.fromRGB(50, 80, 100), Enum.Material.Glass, "Eau")
	portail(100)
	portail(-100)

	-- derrière la rangée nord
	chateauDEau(-88, -85)
	rocher(-30, -82, 8)
	rocher(42, -92, 9)
	rocher(92, -60, 7)
	caisses(8, -74, 5)
	chariot(70, -80, 0.6)
	-- derrière la rangée sud
	barriere(-88, 75, -56, 75)
	barriere(-56, 75, -56, 97)
	barriere(-56, 97, -88, 97)
	barriere(-88, 97, -88, 90)
	barriere(-88, 82, -88, 75)
	for i, pos in ipairs({ { -80, 82 }, { -66, 88 }, { -74, 92 } }) do
		bloc(dossierCarte, Vector3.new(5, 3, 3), P(pos[1], 1.5, pos[2]) * CFrame.Angles(0, i, 0), C.foin, Enum.Material.Fabric, "Foin")
	end
	cimetiere(62, 82)
	rocher(30, 92, 8)
	rocher(-30, 72, 6)
	caisses(-8, 78, 3)

	for _, c in ipairs({
		{ -100, -40, 9 }, { -60, -104, 7 }, { 12, -104, 8 }, { 70, -104, 6 }, { 104, -30, 8 },
		{ 104, 40, 7 }, { 86, 104, 9 }, { -12, 104, 7 }, { -48, 104, 8 }, { -104, 55, 6 }, { -104, 28, 8 },
	}) do
		cactus(c[1], c[2], c[3])
	end
end

local function construireLobby()
	local L = CONFIG.LOBBY
	local function Q(x, y, z) return CFrame.new(L.X + x, L.Y + y, L.Z + z) end
	bloc(dossierLobby, Vector3.new(96, 12, 96), Q(0, -8, 0), C.sable, Enum.Material.Sand, "Ile")
	bloc(dossierLobby, Vector3.new(80, 2, 80), Q(0, -1, 0), C.boisFonce, Enum.Material.WoodPlanks, "Plancher")
	for _, mur in ipairs({ { 0, -40, 80, 1 }, { 0, 40, 80, 1 }, { -40, 0, 1, 80 }, { 40, 0, 1, 80 } }) do
		bloc(dossierLobby, Vector3.new(mur[3], 0.5, mur[4]), Q(mur[1], 3, mur[2]), C.boisClair, Enum.Material.Wood, "Rampe")
		local p = bloc(dossierLobby, Vector3.new(mur[3], 40, mur[4]), Q(mur[1], 20, mur[2]), Color3.new(1, 1, 1), nil, "MurInvisible")
		p.Transparency = 1
		p.CanQuery = false
	end
	for i = -4, 4 do
		for _, cote in ipairs({ { i * 10, -40 }, { i * 10, 40 }, { -40, i * 10 }, { 40, i * 10 } }) do
			bloc(dossierLobby, Vector3.new(0.8, 3.4, 0.8), Q(cote[1], 1.7, cote[2]), C.bois, Enum.Material.Wood, "Piquet")
		end
	end
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "ArenaSpawn"
	spawn.Anchored = true
	spawn.Size = Vector3.new(10, 0.4, 10)
	spawn.CFrame = Q(0, 0.2, 0)
	spawn.Color = Color3.fromRGB(255, 196, 70)
	spawn.Material = Enum.Material.Neon
	spawn.Duration = 0
	spawn.Neutral = true
	spawn.Parent = dossierLobby
	-- grand panneau titre
	for _, sx in ipairs({ -1, 1 }) do
		bloc(dossierLobby, Vector3.new(1.4, 22, 1.4), Q(sx * 20, 11, -32), C.bois, Enum.Material.Wood, "Poteau")
	end
	local titre = bloc(dossierLobby, Vector3.new(40, 10, 1), Q(0, 16, -32) * CFrame.Angles(0, math.pi, 0), C.boisFonce, Enum.Material.WoodPlanks, "Titre")
	panneau(titre, CONFIG.NOM_JEU, Enum.NormalId.Front, Color3.fromRGB(255, 200, 80))
	local sous = bloc(dossierLobby, Vector3.new(34, 3, 0.6), Q(0, 9.5, -32) * CFrame.Angles(0, math.pi, 0), C.boisFonce, Enum.Material.WoodPlanks, "SousTitre")
	panneau(sous, "FREE FOR ALL  -  REVOLVER & KNIFE")
	-- déco
	for _, t in ipairs({ { -32, -20 }, { -30, -24 }, { 32, 24 }, { 28, 30 }, { -34, 30 } }) do
		bloc(dossierLobby, Vector3.new(3.4, 2.6, 2.6), Q(t[1], 1.7, t[2]) * CFrame.Angles(0, 0, math.pi / 2), C.bois, Enum.Material.Wood, "Tonneau", CYL)
	end
	for _, c in ipairs({ { 30, -28 }, { -28, 18 }, { 18, 32 } }) do
		bloc(dossierLobby, Vector3.new(4, 4, 4), Q(c[1], 2, c[2]) * CFrame.Angles(0, 0.3, 0), C.boisClair, Enum.Material.WoodPlanks, "Caisse")
	end
	for _, l in ipairs({ { -20, -20 }, { 20, -20 }, { -20, 20 }, { 20, 20 } }) do
		bloc(dossierLobby, Vector3.new(0.6, 9, 0.6), Q(l[1], 4.5, l[2]), C.boisFonce, Enum.Material.Wood, "Lampadaire")
		local lampe = bloc(dossierLobby, Vector3.new(1.2, 1.4, 1.2), Q(l[1], 9.4, l[2]), Color3.fromRGB(255, 190, 110), Enum.Material.Neon, "Lanterne")
		nouveau("PointLight", { Range = 22, Brightness = 1.6, Color = Color3.fromRGB(255, 180, 100) }, lampe)
	end
end

local function reglerLumiere()
	Lighting.ClockTime = 16.6
	Lighting.Brightness = 2.6
	Lighting.Ambient = Color3.fromRGB(120, 95, 75)
	Lighting.OutdoorAmbient = Color3.fromRGB(170, 140, 110)
	Lighting.GlobalShadows = true
	local atm = Lighting:FindFirstChildOfClass("Atmosphere") or nouveau("Atmosphere", {}, Lighting)
	atm.Density = 0.32
	atm.Offset = 0.1
	atm.Color = Color3.fromRGB(240, 200, 150)
	atm.Decay = Color3.fromRGB(190, 120, 80)
	atm.Glare = 0.4
	atm.Haze = 1.6
	if not Lighting:FindFirstChild("ArenaCouleurs") then
		nouveau("ColorCorrectionEffect", { Name = "ArenaCouleurs", Brightness = 0.02, Contrast = 0.12, Saturation = 0.08, TintColor = Color3.fromRGB(255, 245, 230) }, Lighting)
		nouveau("BloomEffect", { Name = "ArenaBloom", Intensity = 0.5, Size = 24, Threshold = 1.6 }, Lighting)
		nouveau("SunRaysEffect", { Name = "ArenaRayons", Intensity = 0.06, Spread = 0.6 }, Lighting)
	end
end

construireCarte()
construireLobby()
reglerLumiere()

---------------------------------------------------------------------------
-- SAUVEGARDE
---------------------------------------------------------------------------
local magasin
do
	local ok, res = pcall(function() return DataStoreService:GetDataStore(CONFIG.DATASTORE) end)
	if ok then magasin = res else warn("[SIX SHOTS] DataStore indisponible : " .. tostring(res)) end
end
local donnees = {}
local chargeOk = {}

local function xpMax(n) return 100 + (n - 1) * 40 end

local function charger(joueur)
	local d
	if magasin then
		local ok, res = pcall(function() return magasin:GetAsync("J_" .. joueur.UserId) end)
		if ok then
			d = res
			chargeOk[joueur] = true
		else
			warn("[SIX SHOTS] Chargement raté (pas de sauvegarde pour cette session) : " .. tostring(res))
		end
	end
	if type(d) ~= "table" then d = {} end
	d.pieces = tonumber(d.pieces) or 0
	d.xp = tonumber(d.xp) or 0
	d.niveau = tonumber(d.niveau) or 1
	d.kills = tonumber(d.kills) or 0
	d.morts = tonumber(d.morts) or 0
	d.victoires = tonumber(d.victoires) or 0
	if type(d.skins) ~= "table" then d.skins = {} end
	d.skins.Classic = true
	if not SKIN_PAR_ID[d.skin or ""] or not d.skins[d.skin] then d.skin = "Classic" end
	return d
end

local function sauvegarder(joueur)
	local d = donnees[joueur]
	if not d or not magasin or not chargeOk[joueur] then return end
	local ok, err = pcall(function() magasin:SetAsync("J_" .. joueur.UserId, d) end)
	if not ok then warn("[SIX SHOTS] Sauvegarde ratée : " .. tostring(err)) end
end

local function publier(joueur)
	local d = donnees[joueur]
	if not d then return end
	joueur:SetAttribute("Pieces", d.pieces)
	joueur:SetAttribute("Niveau", d.niveau)
	joueur:SetAttribute("Xp", d.xp)
	joueur:SetAttribute("XpMax", xpMax(d.niveau))
	joueur:SetAttribute("Skin", d.skin)
	joueur:SetAttribute("Skins", HttpService:JSONEncode(d.skins))
	joueur:SetAttribute("Victoires", d.victoires)
	joueur:SetAttribute("KillsTotal", d.kills)
	local ls = joueur:FindFirstChild("leaderstats")
	local lv = ls and ls:FindFirstChild("Level")
	if lv then lv.Value = d.niveau end
end

local function donnerXp(joueur, montant)
	local d = donnees[joueur]
	if not d then return end
	d.xp += montant
	local monte = false
	while d.xp >= xpMax(d.niveau) do
		d.xp -= xpMax(d.niveau)
		d.niveau += 1
		d.pieces += CONFIG.PIECES_NIVEAU
		monte = true
	end
	publier(joueur)
	if monte then R.Niveau:FireClient(joueur, d.niveau, CONFIG.PIECES_NIVEAU) end
end

R.Boutique.OnServerInvoke = function(joueur, action, id)
	local d = donnees[joueur]
	if not d then return false, "Loading..." end
	local skin = SKIN_PAR_ID[id]
	if not skin then return false, "Unknown skin" end
	if action == "Acheter" then
		if d.skins[id] then return false, "Already owned" end
		if d.niveau < skin.niveau then return false, "Level " .. skin.niveau .. " required" end
		if d.pieces < skin.prix then return false, "Not enough coins" end
		d.pieces -= skin.prix
		d.skins[id] = true
		d.skin = id
		publier(joueur)
		return true, skin.nom .. " unlocked!"
	elseif action == "Equiper" then
		if not d.skins[id] then return false, "Not owned" end
		d.skin = id
		publier(joueur)
		return true, skin.nom .. " equipped"
	end
	return false, "?"
end

---------------------------------------------------------------------------
-- COMBAT
---------------------------------------------------------------------------
local manche = { etat = "Attente", numero = 0 }
local combattants = {}  -- [modèle] = fiche
local etatArme = {}     -- [clé] = { balles, rechargeFin, dernierTir, dernierCouteau }
local scores = {}       -- [clé] = { nom, kills, morts, bot, userId }

local surMort, finirManche, lancerRecharge, apparaitreBot

local paramsCarte = RaycastParams.new()
paramsCarte.FilterType = Enum.RaycastFilterType.Include
paramsCarte.FilterDescendantsInstances = { dossierCarte }

local function ligneLibre(a, b)
	local d = b - a
	if d.Magnitude < 0.5 then return true end
	local res = workspace:Raycast(a, d, paramsCarte)
	return res == nil or (res.Position - a).Magnitude >= d.Magnitude - 1.5
end

local function trouverFiche(partie)
	local o = partie
	while o and o ~= workspace do
		if combattants[o] then return combattants[o] end
		o = o.Parent
	end
	return nil
end

local function estTete(partie)
	if partie.Name == "Head" then return true end
	local acc = partie.Parent
	if acc and acc:IsA("Accessory") then
		local t = acc.AccessoryType
		return t == Enum.AccessoryType.Hat or t == Enum.AccessoryType.Hair or t == Enum.AccessoryType.Face
	end
	return false
end

local function publierScores()
	local liste = {}
	for _, s in pairs(scores) do
		table.insert(liste, { n = s.nom, k = s.kills, m = s.morts, b = s.bot or nil, u = s.userId })
	end
	table.sort(liste, function(a, b)
		if a.k ~= b.k then return a.k > b.k end
		return a.m < b.m
	end)
	ReplicatedStorage:SetAttribute("Scores", HttpService:JSONEncode(liste))
end

local function enleverProtection(fiche)
	fiche.protegeJusqua = 0
	local ff = fiche.modele:FindFirstChild("ArenaProtection")
	if ff then ff:Destroy() end
end

local function enregistrer(modele, infos)
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local fiche = {
		modele = modele, humanoid = hum, joueur = infos.joueur, bot = infos.bot,
		nom = infos.nom, cle = infos.cle, serie = 0, protegeJusqua = os.clock() + CONFIG.PROTECTION,
	}
	combattants[modele] = fiche
	etatArme[infos.cle] = { balles = CONFIG.REVOLVER.BALLES, dernierTir = 0, dernierCouteau = 0 }
	if infos.joueur then
		infos.joueur:SetAttribute("Balles", CONFIG.REVOLVER.BALLES)
		infos.joueur:SetAttribute("Recharge", false)
	end
	if not scores[infos.cle] then
		scores[infos.cle] = { nom = infos.nom, kills = 0, morts = 0, bot = infos.bot ~= nil, userId = infos.joueur and infos.joueur.UserId or nil }
		publierScores()
	end
	local ff = nouveau("ForceField", { Name = "ArenaProtection" }, modele)
	Debris:AddItem(ff, CONFIG.PROTECTION)
	hum.Died:Connect(function() surMort(fiche) end)
	return fiche
end

local function infliger(attaquant, cible, degats, tete, arme)
	if not cible or cible.mort or attaquant == cible then return false end
	local hum = cible.humanoid
	if not hum or hum.Health <= 0 then return false end
	if os.clock() < (cible.protegeJusqua or 0) then return false end
	cible.derniereAttaque = { par = attaquant, tete = tete, arme = arme, t = os.clock() }
	hum.Health = math.max(0, hum.Health - degats)
	local tue = hum.Health <= 0
	if attaquant.joueur then R.Touche:FireClient(attaquant.joueur, tete, tue, degats) end
	if cible.joueur then
		local r = attaquant.modele:FindFirstChild("HumanoidRootPart")
		R.Degat:FireClient(cible.joueur, r and r.Position or nil, degats)
	end
	return true
end

-- tir vérifié par le serveur (bots, ou client qui n'a rien touché de valable)
local function tirer(fiche, origine, direction)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { fiche.modele, dossierLobby }
	local dir = direction.Unit * CONFIG.REVOLVER.PORTEE
	local res = workspace:Raycast(origine, dir, params)
	local point = res and res.Position or (origine + dir)
	local touche = false
	if res then
		local cible = trouverFiche(res.Instance)
		if cible and cible ~= fiche then
			local t = estTete(res.Instance)
			touche = infliger(fiche, cible, t and CONFIG.REVOLVER.TETE or CONFIG.REVOLVER.DEGATS, t, "Revolver")
		end
	end
	R.Effet:FireAllClients("Tir", fiche.modele, point, touche)
end

lancerRecharge = function(fiche)
	local e = etatArme[fiche.cle]
	if not e or e.rechargeFin or e.balles >= CONFIG.REVOLVER.BALLES then return end
	e.rechargeFin = os.clock() + CONFIG.REVOLVER.RECHARGE
	if fiche.joueur then fiche.joueur:SetAttribute("Recharge", true) end
	R.Effet:FireAllClients("Recharge", fiche.modele)
	task.delay(CONFIG.REVOLVER.RECHARGE, function()
		if etatArme[fiche.cle] ~= e then return end
		e.rechargeFin = nil
		e.balles = CONFIG.REVOLVER.BALLES
		if fiche.joueur then
			fiche.joueur:SetAttribute("Balles", e.balles)
			fiche.joueur:SetAttribute("Recharge", false)
		end
	end)
end

local function coupCouteau(fiche, direction)
	local hrp = fiche.modele:FindFirstChild("HumanoidRootPart")
	if not hrp then return end
	local look = (typeof(direction) == "Vector3" and direction.Magnitude > 0.1) and direction.Unit or hrp.CFrame.LookVector
	local meilleur, md = nil, math.huge
	for m, c in pairs(combattants) do
		if c ~= fiche and not c.mort then
			local t = m:FindFirstChild("HumanoidRootPart")
			if t then
				local d = t.Position - hrp.Position
				local mag = d.Magnitude
				if mag <= CONFIG.COUTEAU.PORTEE and mag < md and (mag < 2.5 or d.Unit:Dot(look) > 0.35) and ligneLibre(hrp.Position, t.Position) then
					meilleur, md = c, mag
				end
			end
		end
	end
	local touche = false
	if meilleur then touche = infliger(fiche, meilleur, CONFIG.COUTEAU.DEGATS, false, "Knife") end
	R.Effet:FireAllClients("Couteau", fiche.modele, touche)
end

R.Tir.OnServerEvent:Connect(function(joueur, origine, direction, partie, point)
	if manche.etat ~= "Manche" then return end
	if typeof(origine) ~= "Vector3" or typeof(direction) ~= "Vector3" or direction.Magnitude < 0.5 then return end
	direction = direction.Unit
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	if not fiche or fiche.mort or not perso:FindFirstChild("Revolver") then return end
	local tete = perso:FindFirstChild("Head")
	if not tete or (tete.Position - origine).Magnitude > 10 then return end
	local e = etatArme[fiche.cle]
	local now = os.clock()
	if not e or e.rechargeFin or e.balles <= 0 then return end
	if now - e.dernierTir < CONFIG.REVOLVER.CADENCE * 0.8 then return end
	e.dernierTir = now
	e.balles -= 1
	joueur:SetAttribute("Balles", e.balles)
	enleverProtection(fiche)

	-- le client dit ce qu'il a touché : on vérifie que c'est crédible
	local valide = false
	if typeof(partie) == "Instance" and partie:IsA("BasePart") and typeof(point) == "Vector3" then
		local cible = trouverFiche(partie)
		if cible and cible ~= fiche and not cible.mort then
			local versPoint = point - origine
			local dist = versPoint.Magnitude
			local okDir = dist > 0.1 and versPoint.Unit:Dot(direction) > 0.97
			local okPos = (partie.Position - point).Magnitude <= partie.Size.Magnitude * 0.5 + CONFIG.TOLERANCE
			if okDir and okPos and dist <= CONFIG.REVOLVER.PORTEE + 5 and ligneLibre(origine, point) then
				valide = true
				local t = estTete(partie)
				local touche = infliger(fiche, cible, t and CONFIG.REVOLVER.TETE or CONFIG.REVOLVER.DEGATS, t, "Revolver")
				R.Effet:FireAllClients("Tir", perso, point, touche)
			end
		end
	end
	if not valide then tirer(fiche, origine, direction) end
	if e.balles <= 0 then lancerRecharge(fiche) end
end)

R.Recharger.OnServerEvent:Connect(function(joueur)
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	if fiche and not fiche.mort and manche.etat == "Manche" then lancerRecharge(fiche) end
end)

R.Couteau.OnServerEvent:Connect(function(joueur, direction)
	if manche.etat ~= "Manche" then return end
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	if not fiche or fiche.mort or not perso:FindFirstChild("Knife") then return end
	local e = etatArme[fiche.cle]
	local now = os.clock()
	if not e or now - e.dernierCouteau < CONFIG.COUTEAU.CADENCE * 0.8 then return end
	e.dernierCouteau = now
	enleverProtection(fiche)
	coupCouteau(fiche, direction)
end)

local function recompenserKill(joueur, tete)
	local d = donnees[joueur]
	if not d then return 0 end
	local gain = CONFIG.PIECES_KILL + (tete and CONFIG.PIECES_TETE or 0)
	d.pieces += gain
	d.kills += 1
	donnerXp(joueur, CONFIG.XP_KILL + (tete and CONFIG.XP_TETE or 0))
	return gain
end

surMort = function(fiche)
	if fiche.mort then return end
	fiche.mort = true
	combattants[fiche.modele] = nil
	local enCours = manche.etat == "Manche"
	local numero = manche.numero
	local sv = scores[fiche.cle]
	if sv and enCours then sv.morts += 1 end
	if fiche.joueur and donnees[fiche.joueur] then donnees[fiche.joueur].morts += 1 end

	local att = fiche.derniereAttaque
	local tueur = att and att.par
	if tueur == fiche or (att and os.clock() - att.t > 10) then tueur = nil end
	if tueur and enCours then
		local sk = scores[tueur.cle]
		if sk then sk.kills += 1 end
		tueur.serie = (tueur.serie or 0) + 1
		if tueur.joueur then
			local gain = recompenserKill(tueur.joueur, att.tete)
			local ls = tueur.joueur:FindFirstChild("leaderstats")
			local kv = ls and ls:FindFirstChild("Kills")
			if kv and sk then kv.Value = sk.kills end
			R.Kill:FireClient(tueur.joueur, fiche.nom, att.tete, gain, tueur.serie)
		end
		if not tueur.mort and tueur.humanoid and tueur.humanoid.Health > 0 then
			tueur.humanoid.Health = math.min(tueur.humanoid.MaxHealth, tueur.humanoid.Health + CONFIG.SOIN_KILL)
		end
		local s = tueur.serie
		if s == 3 or s == 5 or s == 8 or (s >= 10 and s % 5 == 0) then
			R.Message:FireAllClients(string.upper(tueur.nom) .. " IS ON A " .. s .. " KILL STREAK!")
		end
		if fiche.serie >= 3 then
			R.Message:FireAllClients(string.upper(tueur.nom) .. " ENDED " .. string.upper(fiche.nom) .. "'S STREAK!")
		end
	end
	if enCours then
		R.KillFeed:FireAllClients(tueur and tueur.nom or nil, fiche.nom, att and att.arme or nil, (tueur and att.tete) or false)
	end
	if fiche.joueur then
		R.Mort:FireClient(fiche.joueur, tueur and tueur.nom or nil, CONFIG.REAPPARITION)
	end
	publierScores()
	if enCours and tueur then
		local sk = scores[tueur.cle]
		if sk and sk.kills >= CONFIG.KILLS_VICTOIRE then task.defer(finirManche) end
	end
	if fiche.bot then
		task.delay(CONFIG.REAPPARITION, function()
			if fiche.modele then fiche.modele:Destroy() end
			if manche.etat == "Manche" and manche.numero == numero then apparaitreBot(fiche.bot) end
		end)
	end
end

local function choisirSpawn()
	local candidats = {}
	for _, s in ipairs(SPAWNS) do
		local pos = A + Vector3.new(s[1], 3.5, s[2])
		local mini = math.huge
		for m, f in pairs(combattants) do
			local r = m:FindFirstChild("HumanoidRootPart")
			if r and not f.mort then mini = math.min(mini, (r.Position - pos).Magnitude) end
		end
		table.insert(candidats, { pos = pos, d = mini })
	end
	table.sort(candidats, function(a, b) return a.d > b.d end)
	local c = candidats[math.random(1, math.min(3, #candidats))]
	return CFrame.lookAt(c.pos, Vector3.new(A.X, c.pos.Y, A.Z))
end

---------------------------------------------------------------------------
-- APPARITION DES JOUEURS
---------------------------------------------------------------------------
local function donnerArmes(joueur, perso)
	local d = donnees[joueur]
	local id = d and d.skin or "Classic"
	local sac = joueur:FindFirstChildOfClass("Backpack")
	if not sac then return end
	sac:ClearAllChildren()
	for _, o in ipairs(perso:GetChildren()) do
		if o:IsA("Tool") then o:Destroy() end
	end
	local rev = cloneArme("Revolver", id)
	local cou = cloneArme("Knife", id)
	rev.Parent = sac
	cou.Parent = sac
	local hum = perso:FindFirstChildOfClass("Humanoid")
	if hum then hum:EquipTool(rev) end
end

local function faireApparaitre(joueur)
	if not joueur.Parent then return end
	local enArene = manche.etat == "Manche"
	joueur:SetAttribute("EnArene", enArene)
	joueur:LoadCharacter()
	local perso = joueur.Character
	if not perso then return end
	local hrp = perso:WaitForChild("HumanoidRootPart", 5)
	if not hrp then return end
	if enArene and manche.etat == "Manche" then
		perso:PivotTo(choisirSpawn())
		enregistrer(perso, { joueur = joueur, nom = joueur.DisplayName, cle = "J" .. joueur.UserId })
		donnerArmes(joueur, perso)
	else
		joueur:SetAttribute("EnArene", false)
		local L = CONFIG.LOBBY
		perso:PivotTo(CFrame.new(L + Vector3.new(math.random(-12, 12), 4, math.random(-6, 14))))
	end
end

---------------------------------------------------------------------------
-- BOTS
---------------------------------------------------------------------------
local ANIMS_BOT = {
	idle = "rbxassetid://507766666",
	course = "rbxassetid://507767714",
	arme = "rbxassetid://507768375",
}

local function creerIdentiteBot(i)
	local peaux = { Color3.fromRGB(234, 184, 146), Color3.fromRGB(204, 142, 105), Color3.fromRGB(160, 105, 70), Color3.fromRGB(110, 70, 45) }
	local chemises = { Color3.fromRGB(150, 60, 45), Color3.fromRGB(60, 90, 140), Color3.fromRGB(200, 180, 140), Color3.fromRGB(70, 110, 70), Color3.fromRGB(40, 40, 45) }
	return {
		cle = "B" .. i,
		nom = NOMS_BOTS[(i - 1) % #NOMS_BOTS + 1],
		peau = peaux[math.random(1, #peaux)],
		chemise = chemises[math.random(1, #chemises)],
		pantalon = Color3.fromRGB(math.random(50, 90), math.random(40, 60), math.random(30, 45)),
		chapeau = Color3.fromRGB(math.random(70, 130), math.random(45, 80), math.random(25, 45)),
		skin = SKINS[math.random(1, 5)].id,
	}
end

local function chargerAnim(animator, id, priorite)
	local a = Instance.new("Animation")
	a.AnimationId = id
	local ok, piste = pcall(function() return animator:LoadAnimation(a) end)
	if ok and piste then
		piste.Priority = priorite
		return piste
	end
	return nil
end

apparaitreBot = function(id)
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor = id.peau
	desc.LeftArmColor = id.peau
	desc.RightArmColor = id.peau
	desc.TorsoColor = id.chemise
	desc.LeftLegColor = id.pantalon
	desc.RightLegColor = id.pantalon
	local ok, modele = pcall(function() return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15) end)
	if not ok or not modele then
		warn("[SIX SHOTS] Bot impossible à créer : " .. tostring(modele))
		return
	end
	if manche.etat ~= "Manche" then modele:Destroy() return end
	modele.Name = id.nom
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local hrp = modele:FindFirstChild("HumanoidRootPart")
	local tete = modele:FindFirstChild("Head")
	hum.DisplayName = "[BOT] " .. id.nom
	hum.MaxHealth = CONFIG.PV
	hum.Health = CONFIG.PV
	hum.WalkSpeed = CONFIG.BOT.VITESSE
	local animate = modele:FindFirstChild("Animate")
	if animate then animate:Destroy() end
	-- chapeau de cow-boy
	if tete then
		local bord = pieceArme(modele, "ChapeauBord", Vector3.new(0.2, 2.6, 2.6), tete.CFrame * CFrame.new(0, 0.5, 0) * CFrame.Angles(0, 0, math.pi / 2), id.chapeau, Enum.Material.Fabric, CYL)
		local haut = pieceArme(modele, "ChapeauHaut", Vector3.new(1.0, 1.35, 1.35), tete.CFrame * CFrame.new(0, 0.95, 0) * CFrame.Angles(0, 0, math.pi / 2), id.chapeau, Enum.Material.Fabric, CYL)
		nouveau("WeldConstraint", { Part0 = tete, Part1 = bord }, bord)
		nouveau("WeldConstraint", { Part0 = tete, Part1 = haut }, haut)
	end
	modele:PivotTo(choisirSpawn())
	modele.Parent = dossierBots
	pcall(function() hrp:SetNetworkOwner(nil) end)
	local rev = cloneArme("Revolver", id.skin)
	hum:EquipTool(rev)

	local att = nouveau("Attachment", { Name = "ArenaVisee" }, hrp)
	local ao = nouveau("AlignOrientation", {
		Mode = Enum.OrientationAlignmentMode.OneAttachment, Attachment0 = att,
		MaxTorque = math.huge, Responsiveness = 40, Enabled = false,
	}, hrp)

	local fiche = enregistrer(modele, { bot = id, nom = id.nom, cle = id.cle })
	fiche.ia = {
		prochainChoix = 0, prochainTir = os.clock() + 1, prochainPas = 0, prochainCouteau = 0,
		finDestination = 0, bloque = 0, errance = 0, ao = ao,
	}
	local animator = hum:FindFirstChildOfClass("Animator") or nouveau("Animator", {}, hum)
	fiche.anims = {
		idle = chargerAnim(animator, ANIMS_BOT.idle, Enum.AnimationPriority.Idle),
		course = chargerAnim(animator, ANIMS_BOT.course, Enum.AnimationPriority.Movement),
		arme = chargerAnim(animator, ANIMS_BOT.arme, Enum.AnimationPriority.Action),
	}
	if fiche.anims.idle then fiche.anims.idle:Play() end
	if fiche.anims.arme then fiche.anims.arme:Play() end
end

local function voit(fiche, cible)
	local t1 = fiche.modele:FindFirstChild("Head")
	local t2 = cible.modele:FindFirstChild("Head")
	if not t1 or not t2 then return false end
	return ligneLibre(t1.Position, t2.Position)
end

local function chercherCible(fiche, hrp)
	local meilleur, score = nil, math.huge
	for m, c in pairs(combattants) do
		if c ~= fiche and not c.mort then
			local r = m:FindFirstChild("HumanoidRootPart")
			if r then
				local d = (r.Position - hrp.Position).Magnitude
				if d <= CONFIG.BOT.VUE then
					local s = d
					if not voit(fiche, c) then s += 120 end
					if s < score then meilleur, score = c, s end
				end
			end
		end
	end
	return meilleur
end

local function tirBot(fiche, cible, dist)
	local e = etatArme[fiche.cle]
	if not e or e.rechargeFin then return end
	if e.balles <= 0 then lancerRecharge(fiche) return end
	local tete = fiche.modele:FindFirstChild("Head")
	local visee = (math.random() < 0.15 and cible.modele:FindFirstChild("Head"))
		or cible.modele:FindFirstChild("UpperTorso") or cible.modele:FindFirstChild("HumanoidRootPart")
	if not tete or not visee then return end
	local origine = tete.Position + (visee.Position - tete.Position).Unit * 1.5
	local chance = math.clamp(CONFIG.BOT.PRECISION * (1.25 - dist / 160), 0.08, 0.85)
	local point = visee.Position
	if math.random() > chance then
		local ecart = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
		if ecart.Magnitude < 0.01 then ecart = Vector3.new(1, 0, 0) end
		point += ecart.Unit * (2.5 + math.random() * 3)
	end
	e.balles -= 1
	e.dernierTir = os.clock()
	enleverProtection(fiche)
	tirer(fiche, origine, point - origine)
	if e.balles <= 0 then lancerRecharge(fiche) end
end

local function destinationAuHasard(etat, now)
	local s = SPAWNS[math.random(1, #SPAWNS)]
	etat.destination = A + Vector3.new(s[1], 0, s[2])
	etat.finDestination = now + 10
end

local function ia(fiche)
	local m = fiche.modele
	local hum = fiche.humanoid
	local hrp = m:FindFirstChild("HumanoidRootPart")
	if fiche.mort or not hrp or hum.Health <= 0 or manche.etat ~= "Manche" then return end
	local now = os.clock()
	local etat = fiche.ia
	if now >= etat.prochainChoix then
		etat.cible = chercherCible(fiche, hrp)
		etat.prochainChoix = now + 0.7
	end
	local cible = etat.cible
	if cible and (cible.mort or not cible.modele.Parent) then
		cible = nil
		etat.cible = nil
	end
	local thrp = cible and cible.modele:FindFirstChild("HumanoidRootPart")
	local visible = thrp ~= nil and voit(fiche, cible)

	if visible then
		local versCible = thrp.Position - hrp.Position
		local dist = versCible.Magnitude
		local plat = Vector3.new(versCible.X, 0, versCible.Z)
		hum.AutoRotate = false
		if plat.Magnitude > 0.1 then
			etat.ao.CFrame = CFrame.lookAt(Vector3.zero, plat.Unit)
			etat.ao.Enabled = true
		end
		if dist <= 6 and now >= etat.prochainCouteau then
			etat.prochainCouteau = now + 1.2
			coupCouteau(fiche, versCible.Unit)
		end
		if now >= etat.prochainPas then
			local cote = hrp.CFrame.RightVector * (math.random() < 0.5 and -1 or 1) * math.random(5, 12)
			local avance = Vector3.zero
			if plat.Magnitude > 0.1 then
				if dist > 70 then avance = plat.Unit * 18 elseif dist < 12 then avance = plat.Unit * 6 end
			end
			hum:MoveTo(hrp.Position + cote + avance)
			etat.prochainPas = now + math.random(7, 15) / 10
		end
		if now >= etat.prochainTir then
			etat.prochainTir = now + CONFIG.BOT.CADENCE * (0.8 + math.random() * 0.5)
			tirBot(fiche, cible, dist)
		end
	else
		hum.AutoRotate = true
		etat.ao.Enabled = false
		local but
		if thrp and now >= etat.errance then
			but = thrp.Position
		else
			if not etat.destination or now >= etat.finDestination or (hrp.Position - etat.destination).Magnitude < 6 then
				destinationAuHasard(etat, now)
			end
			but = etat.destination
		end
		if now >= etat.prochainPas then
			hum:MoveTo(but)
			etat.prochainPas = now + 0.5
		end
	end

	-- coincé contre un mur : on saute, puis on part ailleurs
	local p = hrp.Position
	if etat.dernierePos and (p - etat.dernierePos).Magnitude < 0.25 and hum.MoveDirection.Magnitude > 0.1 then
		hum.Jump = true
		etat.bloque += 0.15
		if etat.bloque > 1.2 then
			etat.bloque = 0
			etat.errance = now + 3
			destinationAuHasard(etat, now)
		end
	else
		etat.bloque = 0
	end
	etat.dernierePos = p

	local an = fiche.anims
	if an and an.course and an.idle then
		local v = hrp.AssemblyLinearVelocity
		local bouge = Vector3.new(v.X, 0, v.Z).Magnitude > 1.5
		if bouge and not an.course.IsPlaying then
			an.course:Play(0.2)
			an.idle:Stop(0.2)
		elseif not bouge and an.course.IsPlaying then
			an.course:Stop(0.2)
			an.idle:Play(0.2)
		end
	end
end

local accIa = 0
RunService.Heartbeat:Connect(function(dt)
	accIa += dt
	if accIa < 0.15 then return end
	accIa = 0
	for _, f in pairs(combattants) do
		if f.bot and f.ia then
			local ok, err = pcall(ia, f)
			if not ok then warn("[SIX SHOTS] IA : " .. tostring(err)) end
		end
	end
end)

---------------------------------------------------------------------------
-- MANCHES
---------------------------------------------------------------------------
local function definirEtat(etat, duree)
	manche.etat = etat
	ReplicatedStorage:SetAttribute("Etat", etat)
	ReplicatedStorage:SetAttribute("Fin", duree and (workspace:GetServerTimeNow() + duree) or 0)
end

local function demarrerManche()
	manche.numero += 1
	scores = {}
	for _, j in ipairs(Players:GetPlayers()) do
		local ls = j:FindFirstChild("leaderstats")
		local kv = ls and ls:FindFirstChild("Kills")
		if kv then kv.Value = 0 end
	end
	definirEtat("Manche", CONFIG.DUREE_MANCHE)
	publierScores()
	for _, j in ipairs(Players:GetPlayers()) do task.spawn(faireApparaitre, j) end
	local nbBots = math.max(0, CONFIG.REMPLIR_AVEC_BOTS - #Players:GetPlayers())
	for i = 1, nbBots do
		local id = creerIdentiteBot(i)
		task.spawn(apparaitreBot, id)
	end
end

finirManche = function()
	if manche.etat ~= "Manche" then return end
	definirEtat("Fin", CONFIG.DUREE_FIN)
	for m, f in pairs(combattants) do
		f.protegeJusqua = math.huge
		for _, o in ipairs(m:GetChildren()) do
			if o:IsA("Tool") then o:Destroy() end
		end
		if f.joueur then
			local sac = f.joueur:FindFirstChildOfClass("Backpack")
			if sac then sac:ClearAllChildren() end
		end
		if f.humanoid then f.humanoid.WalkSpeed = 0 end
	end
	local liste = {}
	for cle, s in pairs(scores) do
		table.insert(liste, { cle = cle, nom = s.nom, kills = s.kills, morts = s.morts, bot = s.bot })
	end
	table.sort(liste, function(a, b)
		if a.kills ~= b.kills then return a.kills > b.kills end
		return a.morts < b.morts
	end)
	local gagnant = liste[1]
	if gagnant and gagnant.kills == 0 then gagnant = nil end
	local top = {}
	for i = 1, math.min(5, #liste) do
		top[i] = { n = liste[i].nom, k = liste[i].kills, m = liste[i].morts, b = liste[i].bot }
	end
	for _, j in ipairs(Players:GetPlayers()) do
		local cle = "J" .. j.UserId
		local rang
		for i, e in ipairs(liste) do
			if e.cle == cle then rang = i end
		end
		local pieces, xp = 0, 0
		if rang then
			local estGagnant = gagnant ~= nil and gagnant.cle == cle
			pieces = CONFIG.PIECES_MANCHE + (estGagnant and CONFIG.PIECES_VICTOIRE or 0)
			xp = CONFIG.XP_MANCHE + (estGagnant and CONFIG.XP_VICTOIRE or 0)
			local d = donnees[j]
			if d then
				d.pieces += pieces
				if estGagnant then d.victoires += 1 end
			end
			donnerXp(j, xp)
		end
		R.Fin:FireClient(j, {
			gagnant = gagnant and gagnant.nom or nil, killsGagnant = gagnant and gagnant.kills or 0,
			top = top, rang = rang, pieces = pieces, xp = xp, duree = CONFIG.DUREE_FIN,
		})
	end
end

local function retourLobby()
	for _, m in ipairs(dossierBots:GetChildren()) do m:Destroy() end
	combattants = {}
	etatArme = {}
	definirEtat("Pause", CONFIG.DUREE_PAUSE)
	for _, j in ipairs(Players:GetPlayers()) do task.spawn(faireApparaitre, j) end
end

task.spawn(function()
	while true do
		local minimum = CONFIG.REMPLIR_AVEC_BOTS > 0 and 1 or CONFIG.JOUEURS_MIN
		while #Players:GetPlayers() < minimum do
			if manche.etat ~= "Attente" then definirEtat("Attente") end
			task.wait(1)
		end
		definirEtat("Pause", CONFIG.DUREE_PAUSE)
		local fin = os.clock() + CONFIG.DUREE_PAUSE
		local assez = true
		while os.clock() < fin do
			task.wait(0.25)
			if #Players:GetPlayers() < minimum then assez = false break end
		end
		if assez then
			demarrerManche()
			local finManche = os.clock() + CONFIG.DUREE_MANCHE
			while os.clock() < finManche and manche.etat == "Manche" do
				task.wait(0.25)
				if #Players:GetPlayers() == 0 then break end
			end
			if manche.etat == "Manche" then finirManche() end
			task.wait(CONFIG.DUREE_FIN)
			retourLobby()
		end
	end
end)

---------------------------------------------------------------------------
-- JOUEURS
---------------------------------------------------------------------------
local function surJoueur(joueur)
	local ls = nouveau("Folder", { Name = "leaderstats" }, joueur)
	nouveau("IntValue", { Name = "Kills", Value = 0 }, ls)
	nouveau("IntValue", { Name = "Level", Value = 1 }, ls)
	donnees[joueur] = charger(joueur)
	publier(joueur)

	joueur.CharacterAdded:Connect(function(perso)
		local hum = perso:WaitForChild("Humanoid", 10)
		if not hum then return end
		hum.MaxHealth = CONFIG.PV
		hum.Health = CONFIG.PV
		hum.WalkSpeed = CONFIG.VITESSE
		hum.Died:Connect(function()
			task.delay(CONFIG.REAPPARITION, function()
				if joueur.Parent and joueur.Character == perso then faireApparaitre(joueur) end
			end)
		end)
	end)
	joueur.CharacterRemoving:Connect(function(perso)
		local f = combattants[perso]
		if f then
			f.mort = true
			combattants[perso] = nil
		end
	end)
	faireApparaitre(joueur)
end

Players.PlayerAdded:Connect(surJoueur)
for _, j in ipairs(Players:GetPlayers()) do task.spawn(surJoueur, j) end

Players.PlayerRemoving:Connect(function(joueur)
	sauvegarder(joueur)
	donnees[joueur] = nil
	chargeOk[joueur] = nil
end)

game:BindToClose(function()
	for _, j in ipairs(Players:GetPlayers()) do sauvegarder(j) end
end)

task.spawn(function()
	while true do
		task.wait(120)
		for _, j in ipairs(Players:GetPlayers()) do sauvegarder(j) end
	end
end)

print("[SIX SHOTS] Serveur prêt.")
