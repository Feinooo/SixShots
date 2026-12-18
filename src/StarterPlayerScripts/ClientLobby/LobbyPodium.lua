--[[
	SIX SHOTS — LOBBY v5 : le PODIUM qui vit (ModuleScript, enfant du LocalScript ClientLobby, démarré par Monde.lua)
	2026-12-13, agent PODIUM (docs/lobby_v5/CONTRAT_PODIUM.md ; notes docs/lobby_v5/podium/ ; pièce 3D :
	blender/lobby/v5_podium/, podium_donnees.json).

	Sur les 3 marches (Marqueur_Podium_Place_1..3) : les 3 meilleurs du DERNIER MATCH joué sur ce serveur, en vrai
	avatar, en pose de victoire (bras levés, respiration, ils regardent un peu autour d'eux), avec au-dessus de la tête
	une étiquette « rang + pseudo + kills » (« YOU » si c'est toi). Avant tout match : le top 3 du classement KILLS ;
	sans rien (Studio) : des statues or / argent / bronze. L'enseigne (Marqueur_Podium_Plaque) dit « CHAMPIONS » et ce
	qu'on voit (« LAST MATCH » + la map, « TOP KILLS », ou « PLAY A MATCH TO BE HERE »). Une pluie d'étincelles d'or
	quand les champions changent ; le halo derrière le n°1 respire.
	Données : attribut ReplicatedStorage « Podium » (JSON) + modèles ReplicatedStorage.PodiumAvatars (serveur :
	ServerScriptService.LobbyPodiumServeur). Ici, on n'en fait que des COPIES LOCALES : racine ancrée, aucune collision,
	aucun script, poses écrites dans les articulations (.Transform, Motor6D ou AnimationConstraint).
	Fiable : un joueur parti reste sur le podium (c'est une copie) ; un avatar qui n'arrive pas = statue ; pas de
	match = classement ou statues ; un bot = son avatar de départ (jamais d'arme ni de skin).
	Tout s'arrête en match (attribut joueur EnArene) : copies, étiquettes, lumières et étincelles sortent du monde ;
	une mise à jour arrivée pendant le match est appliquée (avec sa fête) au retour.
	Ne lit que ses pièces : LV5_Podium_*, Marqueur_Podium_* (INTERFACES §5).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

local M = {}
-- (la coupe qui tournait sur le podium v4 n'existe plus ; si elle traînait encore, Monde ne l'anime pas)
M.PIECES_ANIMEES = { "Anim_Coupe_Podium" }

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local NOM_DOSSIER = "LobbyPodiumLocal"
local HAUTEUR_CHAMPION = 5.8          -- taille visée (pieds -> haut de la tête), comme les mannequins du rendu
local ECHELLE_MIN, ECHELLE_MAX = 0.8, 1.3
local DIST_VIE = 110                  -- au-delà (caméra -> podium), les poses sont figées et les étincelles coupées
local DIST_ETIQUETTE = 90             -- distance max d'affichage des étiquettes
local RAYON_FONDU = 2.4               -- un perso debout sur une place : le champion devient transparent
local ATTENTE_MODELES = 10            -- s : attente des avatars du serveur (sinon : statue)
local COULEUR_RANG = {
	[1] = Color3.fromRGB(226, 190, 120), [2] = Color3.fromRGB(214, 218, 226), [3] = Color3.fromRGB(196, 128, 84),
}
local LETTRES = Color3.fromRGB(238, 214, 170)  -- lettres champagne clair (PLAN.md §7)
local BLANC = Color3.fromRGB(250, 248, 244)
local GRAPHITE = Color3.fromRGB(33, 36, 45)
local ENCRE = Color3.fromRGB(16, 18, 24)
local HALO = Color3.fromRGB(255, 214, 170)
local HALO_BAS = Color3.fromRGB(255, 188, 128)

-- POSES DE VICTOIRE (radians, repère de l'articulation : X = droite, Y = haut, Z = arrière ; X positif = membre vers
-- l'avant / buste en arrière). MÊMES VALEURS que blender/lobby/v5_podium/podium.py (POSES) : le rendu = le jeu.
local POSES = {
	[1] = { -- les deux bras levés en V
		Waist = { 0.07, 0, 0 }, Neck = { 0.13, 0, 0 },
		RightShoulder = { -0.22, 0, 2.5 }, LeftShoulder = { -0.22, 0, -2.5 },
		RightElbow = { 0.35, 0, 0 }, LeftElbow = { 0.35, 0, 0 },
		RightHip = { 0, 0, 0.06 }, LeftHip = { 0, 0, -0.06 }, RightAnkle = { 0, 0, -0.06 }, LeftAnkle = { 0, 0, 0.06 },
	},
	[2] = { -- bras droit levé, tourné vers le centre
		Waist = { 0.03, 0.08, 0 }, Neck = { 0.06, 0.1, 0 },
		RightShoulder = { -0.25, 0, 2.75 }, RightElbow = { 0.6, 0, 0 },
		LeftShoulder = { 0.1, 0, -0.2 }, LeftElbow = { 0.3, 0, 0 },
		RightHip = { 0, 0, 0.05 }, LeftHip = { 0, 0, -0.05 }, RightAnkle = { 0, 0, -0.05 }, LeftAnkle = { 0, 0, 0.05 },
	},
	[3] = { -- bras gauche levé, tourné vers le centre
		Waist = { 0.03, -0.08, 0 }, Neck = { 0.06, -0.1, 0 },
		LeftShoulder = { -0.25, 0, -2.75 }, LeftElbow = { 0.6, 0, 0 },
		RightShoulder = { 0.1, 0, 0.2 }, RightElbow = { 0.3, 0, 0 },
		RightHip = { 0, 0, 0.05 }, LeftHip = { 0, 0, -0.05 }, RightAnkle = { 0, 0, -0.05 }, LeftAnkle = { 0, 0, 0.05 },
	},
}
-- articulation -> partie qui la contient (rig R15)
local ARTICULATIONS = {
	Waist = "UpperTorso", Neck = "Head",
	LeftHip = "LeftUpperLeg", LeftAnkle = "LeftFoot", RightHip = "RightUpperLeg", RightAnkle = "RightFoot",
	LeftShoulder = "LeftUpperArm", LeftElbow = "LeftLowerArm", RightShoulder = "RightUpperArm", RightElbow = "RightLowerArm",
}

local function police(famille, poids, secours)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	if ok and typeof(f) == "Font" then return f end
	return Font.fromEnum(secours)
end
local POLICE_TITRE = police("Montserrat", Enum.FontWeight.Bold, Enum.Font.GothamBold)
local POLICE = police("BuilderSans", Enum.FontWeight.Bold, Enum.Font.GothamBold)
local POLICE_FINE = police("BuilderSans", Enum.FontWeight.SemiBold, Enum.Font.GothamMedium)

---------------------------------------------------------------------------
-- ÉTAT
---------------------------------------------------------------------------
local E -- état du module démarré (nil = arrêté)

local function connecter(signal, f)
	local c = signal:Connect(f)
	table.insert(E.connexions, c)
	return c
end

local function enLobby()
	return not joueur:GetAttribute("EnArene")
end

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function marqueur(nom)
	local lobby = E and E.lobby
	if not lobby or not lobby.Parent then return nil end
	local dossier = lobby:FindFirstChild("Marqueurs")
	local m = dossier and dossier:FindFirstChild(nom) or lobby:FindFirstChild(nom, true)
	if m and m:IsA("BasePart") then return m end
	return nil
end

local function milliers(n)
	local s = tostring(math.floor(tonumber(n) or 0))
	local r = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (r:gsub("^,", ""))
end

---------------------------------------------------------------------------
-- LES COPIES D'AVATARS
---------------------------------------------------------------------------
-- prépare une copie : aucun script, racine ancrée, rien qui touche / bloque / se clique, pas d'Animator (il remettrait
-- les articulations à zéro), pas de nom au-dessus de la tête
local function preparer(m)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("BackpackItem") or d:IsA("ForceField") or d:IsA("Sound")
			or d:IsA("LayerCollector") or d:IsA("Animator") or d:IsA("ProximityPrompt") or d:IsA("ClickDetector") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = false
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.Massless = true
		elseif d:IsA("AnimationConstraint") then
			pcall(function() d.IsKinematic = true end) -- (articulation rigide : les bras ne pendent pas)
		end
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		pcall(function() hum.EvaluateStateMachine = false end)
		pcall(function() hum.BreakJointsOnDeath = false end)
	end
	local racine = m:FindFirstChild("HumanoidRootPart")
	if racine and racine:IsA("BasePart") then
		racine.Anchored = true
		racine.Transparency = 1
		m.PrimaryPart = racine
	end
	return racine
end

-- statue : tout le corps d'une seule matière (or, argent, bronze), sans habits ni visage ni accessoires
local function enStatue(m, rang)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("Clothing") or d:IsA("ShirtGraphic") or d:IsA("BodyColors") or d:IsA("Accessory")
			or d:IsA("Decal") or d:IsA("SurfaceAppearance") or d:IsA("WrapLayer") then
			d:Destroy()
		end
	end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" then
			d.Color = COULEUR_RANG[rang]
			d.Material = Enum.Material.Metal
			d.Reflectance = 0.06
			if d:IsA("MeshPart") then pcall(function() d.TextureID = "" end) end
		end
	end
end

-- parties du corps (pas les accessoires) -> bas des pieds et haut de la tête (pose de repos)
local function bornesCorps(m)
	local bas, haut = math.huge, -math.huge
	for _, p in ipairs(m:GetChildren()) do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then
			local cf, t = p.CFrame, p.Size / 2
			for _, sx in ipairs({ -1, 1 }) do
				for _, sy in ipairs({ -1, 1 }) do
					for _, sz in ipairs({ -1, 1 }) do
						local y = (cf * Vector3.new(sx * t.X, sy * t.Y, sz * t.Z)).Y
						if y < bas then bas = y end
						if y > haut then haut = y end
					end
				end
			end
		end
	end
	return bas, haut
end

local function articulations(m)
	local j = {}
	for nom, partie in pairs(ARTICULATIONS) do
		local p = m:FindFirstChild(partie)
		local a = p and p:FindFirstChild(nom)
		if a and (a:IsA("Motor6D") or a:IsA("AnimationConstraint")) then j[nom] = a end
	end
	return j
end

-- place la copie sur sa marche : taille normalisée, pieds sur le dessus du marqueur, regard du marqueur
local function poser(m, mk)
	local racine = m.PrimaryPart
	if not racine then return false end
	m:PivotTo(CFrame.new())
	local bas, haut = bornesCorps(m)
	local h = haut - bas
	if h > 0.5 and h < 100 then
		local s = math.clamp(HAUTEUR_CHAMPION / h, ECHELLE_MIN, ECHELLE_MAX)
		pcall(function() m:ScaleTo(m:GetScale() * s) end)
	end
	local dessus = mk.Position + mk.CFrame.UpVector * (mk.Size.Y / 2)
	local regard = mk.CFrame.LookVector
	regard = Vector3.new(regard.X, 0, regard.Z)
	if regard.Magnitude < 0.01 then regard = Vector3.new(0, 0, -1) end
	m:PivotTo(CFrame.lookAt(dessus, dessus + regard.Unit))
	local bas2 = bornesCorps(m)
	m:PivotTo(m:GetPivot() + Vector3.new(0, dessus.Y - bas2, 0))
	return true
end

local function etiquette(c, entree, mode)
	local tete = c.modele:FindFirstChild("Head")
	if not tete or not entree or mode == "vide" then return end
	local moi = entree.u ~= 0 and entree.u == joueur.UserId and not entree.b
	local g = nouveau("BillboardGui", {
		Name = "Podium_Etiquette_" .. c.rang, Adornee = tete, Size = UDim2.fromScale(3.7, 1.15),
		StudsOffsetWorldSpace = Vector3.new(0, 1.75, 0), LightInfluence = 0, Brightness = 1.15,
		MaxDistance = DIST_ETIQUETTE, AlwaysOnTop = false, ResetOnSpawn = false, ClipsDescendants = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Enabled = E.actif,
	})
	local fond = nouveau("Frame", {
		Size = UDim2.fromScale(1, 1), BackgroundColor3 = GRAPHITE, BackgroundTransparency = 0.08, BorderSizePixel = 0,
	}, g)
	nouveau("UICorner", { CornerRadius = UDim.new(0.22, 0) }, fond)
	nouveau("UIStroke", { Color = COULEUR_RANG[c.rang], Transparency = 0.35, Thickness = 1.5 }, fond)
	nouveau("UIGradient", {
		Rotation = 90,
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 0.12) }),
	}, fond)
	-- pastille du rang (couleur or / argent / bronze)
	local pastille = nouveau("Frame", {
		AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.045, 0.5), Size = UDim2.fromScale(0.2, 0.62),
		BackgroundColor3 = COULEUR_RANG[c.rang], BorderSizePixel = 0,
	}, fond)
	nouveau("UIAspectRatioConstraint", { AspectRatio = 1 }, pastille)
	nouveau("UICorner", { CornerRadius = UDim.new(1, 0) }, pastille)
	local rangT = nouveau("TextLabel", {
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = tostring(c.rang), TextScaled = true,
		FontFace = POLICE_TITRE, TextColor3 = ENCRE,
	}, pastille)
	rangT:SetAttribute("SansTraduction", true)
	nouveau("UIPadding", { PaddingTop = UDim.new(0.18, 0), PaddingBottom = UDim.new(0.18, 0) }, rangT)
	-- pseudo (jamais traduit), centré à droite de la pastille
	local nom = nouveau("TextLabel", {
		Position = UDim2.fromScale(0.27, 0.1), Size = UDim2.fromScale(0.69, 0.47), BackgroundTransparency = 1,
		Text = tostring(entree.n or "?"), TextScaled = true, FontFace = POLICE, TextColor3 = BLANC,
		TextTruncate = Enum.TextTruncate.AtEnd,
	})
	nom:SetAttribute("SansTraduction", true)
	nom.Parent = fond
	-- kills : le nombre (jamais traduit, calé à droite) | « KILLS » (traduit, calé à gauche) : « 14 KILLS » centré
	local n = nouveau("TextLabel", {
		Position = UDim2.fromScale(0.27, 0.6), Size = UDim2.fromScale(0.33, 0.28), BackgroundTransparency = 1,
		Text = milliers(entree.k), TextScaled = true, FontFace = POLICE, TextColor3 = LETTRES,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	n:SetAttribute("SansTraduction", true)
	n.Parent = fond
	nouveau("TextLabel", {
		Position = UDim2.fromScale(0.62, 0.6), Size = UDim2.fromScale(0.34, 0.28), BackgroundTransparency = 1,
		Text = "KILLS", TextScaled = true, FontFace = POLICE_FINE, TextColor3 = LETTRES, TextTransparency = 0.15,
		TextXAlignment = Enum.TextXAlignment.Left,
	}, fond)
	if moi then
		local toi = nouveau("Frame", {
			AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, -3), Size = UDim2.fromScale(0.3, 0.36),
			BackgroundColor3 = COULEUR_RANG[1], BorderSizePixel = 0,
		}, g)
		nouveau("UICorner", { CornerRadius = UDim.new(1, 0) }, toi)
		nouveau("TextLabel", {
			Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "YOU", TextScaled = true, FontFace = POLICE,
			TextColor3 = ENCRE,
		}, toi)
	end
	g.Parent = joueur:WaitForChild("PlayerGui")
	c.etiquette = g
end

-- attend le modèle du serveur pour cette version (PodiumAvatars.Place_<rang>) ; nil si rien dans le temps imparti
local function modeleServeur(rang, version, monE, jeton)
	local debut = os.clock()
	while os.clock() - debut < ATTENTE_MODELES do
		if E ~= monE or monE.jeton ~= jeton then return nil end
		local d = ReplicatedStorage:FindFirstChild("PodiumAvatars")
		local m = d and d:FindFirstChild("Place_" .. rang)
		if m and m:IsA("Model") and m:GetAttribute("Version") == version then return m end
		task.wait(0.25)
	end
	return nil
end

-- la statue de base du serveur (construite au démarrage : on l'attend un peu), sinon le mannequin R15 de la vitrine
local function baseStatue(monE, jeton)
	local debut = os.clock()
	repeat
		local d = ReplicatedStorage:FindFirstChild("PodiumAvatars")
		local m = d and d:FindFirstChild("Statue")
		if m and m:IsA("Model") then return m end
		if E ~= monE or monE.jeton ~= jeton then return nil end
		task.wait(0.5)
	until os.clock() - debut > ATTENTE_MODELES
	local m = ReplicatedStorage:FindFirstChild("MannequinVitrine")
	if m and m:IsA("Model") then return m end
	return nil
end

local function creerChampion(rang, source, statue, mk)
	local ok, m = pcall(function() return source:Clone() end)
	if not ok or not m then return nil end
	m.Name = "PodiumChampion_" .. rang
	if not preparer(m) then
		m:Destroy()
		return nil
	end
	if statue then enStatue(m, rang) end
	if not poser(m, mk) then
		m:Destroy()
		return nil
	end
	local c = { rang = rang, modele = m, joints = articulations(m), statue = statue, phase = rang * 1.7,
		pieds = mk.Position + mk.CFrame.UpVector * (mk.Size.Y / 2), fondu = 0 }
	c.base = {}
	for nom, a in pairs(POSES[rang]) do
		if c.joints[nom] then c.base[nom] = CFrame.Angles(a[1], a[2], a[3]) end
	end
	for nom, j in pairs(c.joints) do j.Transform = c.base[nom] or CFrame.identity end
	c.parties = {}
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" then table.insert(c.parties, d) end
	end
	return c
end

local function retirerChampions(liste)
	for _, c in ipairs(liste or {}) do
		if c.etiquette then c.etiquette:Destroy() end
		if c.modele then c.modele:Destroy() end
	end
end

---------------------------------------------------------------------------
-- L'ENSEIGNE (CHAMPIONS + ce qu'on voit)
---------------------------------------------------------------------------
local function enseigne()
	local mk = marqueur("Marqueur_Podium_Plaque")
	if not mk then return end
	if E.enseigne and E.enseigne.Parent and E.enseigne.Adornee == mk then return end
	if E.enseigne then E.enseigne:Destroy() end
	local g = nouveau("SurfaceGui", {
		Name = "Podium_Enseigne", Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
		PixelsPerStud = 64, LightInfluence = 0, Brightness = 1.2, AlwaysOnTop = false, MaxDistance = 300,
		ResetOnSpawn = false, ClipsDescendants = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Adornee = mk,
		Enabled = E.actif,
	})
	nouveau("TextLabel", {
		Name = "Titre", Position = UDim2.fromScale(0.05, 0.1), Size = UDim2.fromScale(0.9, 0.5),
		BackgroundTransparency = 1, Text = "CHAMPIONS", TextScaled = true, FontFace = POLICE_TITRE, TextColor3 = LETTRES,
	}, g)
	-- sous-titre : seul et centré, ou « LAST MATCH • MAP » (texte calé à droite | point | map calée à gauche)
	local sous = nouveau("Frame", {
		Name = "Sous", Position = UDim2.fromScale(0.04, 0.63), Size = UDim2.fromScale(0.92, 0.22),
		BackgroundTransparency = 1,
	}, g)
	E.sousTexte = nouveau("TextLabel", {
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", TextScaled = true, FontFace = POLICE_FINE,
		TextColor3 = BLANC,
	}, sous)
	E.sousPoint = nouveau("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.02, 0.3),
		BackgroundColor3 = LETTRES, BorderSizePixel = 0, Visible = false,
	}, sous)
	nouveau("UIAspectRatioConstraint", { AspectRatio = 1 }, E.sousPoint)
	nouveau("UICorner", { CornerRadius = UDim.new(1, 0) }, E.sousPoint)
	local carte = nouveau("TextLabel", {
		Position = UDim2.fromScale(0.53, 0), Size = UDim2.fromScale(0.47, 1), BackgroundTransparency = 1, Text = "",
		TextScaled = true, FontFace = POLICE_FINE, TextColor3 = LETTRES, TextXAlignment = Enum.TextXAlignment.Left,
		Visible = false,
	})
	carte:SetAttribute("SansTraduction", true) -- (nom de map : jamais traduit)
	carte.Parent = sous
	E.sousCarte = carte
	g.Parent = joueur:WaitForChild("PlayerGui")
	E.enseigne = g
end

local function majEnseigne(d)
	enseigne()
	if not E.sousTexte then return end
	local mode = d and d.mode or "vide"
	local carte = d and type(d.carte) == "string" and d.carte or ""
	if mode == "match" then
		E.sousTexte.Text = "LAST MATCH"
	elseif mode == "kills" then
		E.sousTexte.Text = "TOP KILLS"
	else
		E.sousTexte.Text = "PLAY A MATCH TO BE HERE"
	end
	local avecCarte = mode == "match" and carte ~= ""
	E.sousCarte.Text = avecCarte and string.upper(carte) or ""
	E.sousCarte.Visible = avecCarte
	E.sousPoint.Visible = avecCarte
	E.sousTexte.Size = avecCarte and UDim2.fromScale(0.47, 1) or UDim2.fromScale(1, 1)
	E.sousTexte.TextXAlignment = avecCarte and Enum.TextXAlignment.Right or Enum.TextXAlignment.Center
end

---------------------------------------------------------------------------
-- LUMIÈRES, HALO, ÉTINCELLES
---------------------------------------------------------------------------
local function brancherLumieres()
	if E.lumieres then return end
	local lobby = E.lobby
	if not lobby then return end
	E.lumieres = {}
	for _, nom in ipairs({ "Champion", "Scene", "Halo", "Voute" }) do
		local mk = marqueur("Marqueur_Podium_Lumiere_" .. nom)
		for _, l in ipairs(mk and mk:GetDescendants() or {}) do
			if l:IsA("Light") then
				table.insert(E.lumieres, { l = l, etait = l.Enabled, base = l.Brightness, halo = nom == "Halo" })
			end
		end
	end
	local h = lobby:FindFirstChild("LV5_Podium_Halo_Led", true)
	if h and h:IsA("BasePart") then E.halo = { p = h, couleur = h.Color } end
end

local function emetteurs()
	if E.pluie then return end
	local mk = marqueur("Marqueur_Podium_Confettis")
	local mk1 = marqueur("Marqueur_Podium_Place_1")
	if not mk or not mk1 then return end
	-- pluie d'étincelles d'or (une salve quand les champions changent), sur une Part locale (pas dans le lobby)
	local zone = nouveau("Part", {
		Name = "Podium_Pluie", Size = mk.Size, CFrame = mk.CFrame, Anchored = true, CanCollide = false, CanQuery = false,
		CanTouch = false, Transparency = 1, CastShadow = false,
	}, E.dossier)
	E.pluie = nouveau("ParticleEmitter", {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Bottom,
		Rate = 0, Lifetime = NumberRange.new(2.2, 3.4), Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(25, 25),
		Acceleration = Vector3.new(0, -5, 0), Drag = 1.2, Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-160, 160), LightEmission = 0.7, LightInfluence = 0.2,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.8, 0.28),
			NumberSequenceKeypoint.new(1, 0) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.75, 0.1),
			NumberSequenceKeypoint.new(1, 1) }),
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 228, 160)),
			ColorSequenceKeypoint.new(0.5, LETTRES), ColorSequenceKeypoint.new(1, BLANC) }),
	}, zone)
	-- quelques étincelles qui montent autour du n°1 (seulement quand on est près)
	local autour = nouveau("Part", {
		Name = "Podium_Eclats", Size = Vector3.new(3, 0.2, 2.2),
		CFrame = mk1.CFrame + mk1.CFrame.UpVector * (mk1.Size.Y / 2 + 0.1), Anchored = true, CanCollide = false,
		CanQuery = false, CanTouch = false, Transparency = 1, CastShadow = false,
	}, E.dossier)
	E.eclats = nouveau("ParticleEmitter", {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Top,
		Rate = 0, Lifetime = NumberRange.new(1.6, 2.6), Speed = NumberRange.new(0.8, 1.8), SpreadAngle = Vector2.new(20, 20),
		LightEmission = 0.8, LightInfluence = 0,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.22),
			NumberSequenceKeypoint.new(1, 0) }),
		Color = ColorSequence.new(Color3.fromRGB(255, 226, 170)),
	}, autour)
end

local function feter()
	if E.pluie and E.actif and E.proche then
		E.pluie:Emit(70)
		task.delay(0.6, function() if E and E.pluie and E.actif then E.pluie:Emit(40) end end)
	end
end

---------------------------------------------------------------------------
-- MISE À JOUR (nouvelles données du serveur)
---------------------------------------------------------------------------
local function lireDonnees()
	local brut = ReplicatedStorage:GetAttribute("Podium")
	if type(brut) ~= "string" or brut == "" then return { v = 0, mode = "vide", carte = "", places = {} } end
	local ok, d = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(d) ~= "table" then return { v = 0, mode = "vide", carte = "", places = {} } end
	if type(d.places) ~= "table" then d.places = {} end
	return d
end

local function appliquer()
	if not E then return end
	if not E.actif then
		E.enAttente = true -- (en match : appliqué au retour)
		return
	end
	E.jeton += 1
	local monE, jeton = E, E.jeton
	local d = lireDonnees()
	local mks = {}
	for r = 1, 3 do
		mks[r] = marqueur("Marqueur_Podium_Place_" .. r)
		if not mks[r] then
			E.enAttente = true -- (marches pas encore là : streaming) -> réessayé dès qu'un marqueur arrive
			return
		end
	end
	E.enAttente = false
	majEnseigne(d)
	brancherLumieres()
	emetteurs()
	local parRang = {}
	for _, p in ipairs(d.places) do
		if type(p) == "table" and tonumber(p.r) then parRang[tonumber(p.r)] = p end
	end
	local nouveaux = {}
	local statueCherchee, statueBase = false, nil
	local function statueUneFois() -- (on n'attend la statue qu'une fois par mise à jour)
		if not statueCherchee then
			statueCherchee = true
			statueBase = baseStatue(monE, jeton)
		end
		return statueBase
	end
	for r = 1, 3 do
		local p = parRang[r]
		local source, statue = nil, false
		if d.mode == "vide" then
			source, statue = statueUneFois(), true
		elseif p then
			if p.a then source = modeleServeur(r, d.v, monE, jeton) end
			if not source and E == monE and monE.jeton == jeton then source, statue = statueUneFois(), true end
		end
		if E ~= monE or monE.jeton ~= jeton then
			retirerChampions(nouveaux)
			return
		end
		if source then
			local c = creerChampion(r, source, statue, mks[r])
			if c then
				c.entree = p
				table.insert(nouveaux, c)
			end
		end
	end
	if E ~= monE or monE.jeton ~= jeton then
		retirerChampions(nouveaux)
		return
	end
	retirerChampions(E.champions)
	E.champions = nouveaux
	for _, c in ipairs(nouveaux) do
		c.modele.Parent = E.dossier
		for nom, j in pairs(c.joints) do j.Transform = c.base[nom] or CFrame.identity end
		etiquette(c, c.entree, d.mode)
	end
	E.centre = mks[1].Position
	if E.versionVue ~= nil and E.versionVue ~= d.v and d.mode ~= "vide" then feter() end
	E.versionVue = d.v
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE (seulement en lobby)
---------------------------------------------------------------------------
local function chaqueImage()
	local cam = workspace.CurrentCamera
	if not cam or not E.centre then return end
	local t = os.clock()
	E.proche = (cam.CFrame.Position - E.centre).Magnitude < DIST_VIE
	if E.eclats then E.eclats.Rate = E.proche and 3 or 0 end
	if not E.proche then return end
	-- halo qui respire
	local k = 0.5 + 0.5 * math.sin(t * 1.3)
	if E.halo and E.halo.p.Parent then E.halo.p.Color = HALO_BAS:Lerp(HALO, 0.55 + 0.45 * k) end
	for _, x in ipairs(E.lumieres or {}) do
		if x.halo and x.l.Parent then x.l.Brightness = x.base * (0.8 + 0.35 * k) end
	end
	-- persos debout sur une place (4 fois par seconde)
	if t >= (E.prochainFondu or 0) then
		E.prochainFondu = t + 0.25
		local pos = {}
		for _, pl in ipairs(Players:GetPlayers()) do
			local hrp = pl.Character and pl.Character:FindFirstChild("HumanoidRootPart")
			if hrp then table.insert(pos, hrp.Position) end
		end
		for _, c in ipairs(E.champions or {}) do
			-- (INSTALLATION 2026-12-18, vu en Play) le Humanoid d'une copie remet CanCollide = true sur UpperTorso /
			-- LowerTorso quand elle entre dans le jeu : on pouvait monter sur les épaules du n°1 (7,2) puis sur la
			-- voûte du podium (13,3). On recoupe ici, 4 fois par seconde.
			for _, part in ipairs(c.parties) do
				if part.CanCollide then part.CanCollide = false end
			end
			local dessus = false
			for _, p in ipairs(pos) do
				local dh = Vector3.new(p.X - c.pieds.X, 0, p.Z - c.pieds.Z).Magnitude
				if dh < RAYON_FONDU and p.Y > c.pieds.Y - 1 and p.Y < c.pieds.Y + 7 then dessus = true end
			end
			local cible = dessus and 0.75 or 0
			if cible ~= c.fondu then
				c.fondu = cible
				for _, part in ipairs(c.parties) do part.LocalTransparencyModifier = cible end
				if c.etiquette then c.etiquette.Enabled = E.actif and not dessus end
			end
		end
	end
	-- poses vivantes : respiration, bras qui saluent un peu, tête qui regarde autour
	for _, c in ipairs(E.champions or {}) do
		local ph = c.phase
		local resp = math.sin(t * 1.7 + ph)
		local j = c.joints
		local function ecrire(nom, extra)
			local a = j[nom]
			if a and a.Parent then a.Transform = (c.base[nom] or CFrame.identity) * extra end
		end
		ecrire("Waist", CFrame.Angles(0.015 * resp, 0.04 * math.sin(t * 0.45 + ph), 0))
		ecrire("Neck", CFrame.Angles(0.03 * math.sin(t * 0.9 + ph), 0.16 * math.sin(t * 0.33 + ph * 2), 0))
		local salut = 0.07 * math.sin(t * (c.rang == 1 and 2.6 or 2.1) + ph)
		ecrire("RightShoulder", CFrame.Angles(0, 0, salut))
		ecrire("LeftShoulder", CFrame.Angles(0, 0, c.rang == 1 and -salut or -0.02 * resp))
		ecrire("RightElbow", CFrame.Angles(0.05 * resp, 0, 0))
		ecrire("LeftElbow", CFrame.Angles(0.05 * resp, 0, 0))
	end
end

local function activer(oui)
	if not E or E.actif == oui then return end
	E.actif = oui
	E.dossier.Parent = oui and workspace or nil
	for _, x in ipairs(E.lumieres or {}) do
		if x.l.Parent then
			x.l.Enabled = oui and x.etait or false
			x.l.Brightness = x.base
		end
	end
	if E.enseigne then E.enseigne.Enabled = oui end
	for _, c in ipairs(E.champions or {}) do
		if c.etiquette then c.etiquette.Enabled = oui and c.fondu == 0 end
	end
	if E.boucle then
		E.boucle:Disconnect()
		E.boucle = nil
	end
	if oui then
		E.boucle = RunService.PreSimulation:Connect(function() -- (juste avant la physique : les articulations suivent)
			local okI, err = pcall(chaqueImage)
			if not okI and not E.erreurVue then
				E.erreurVue = true
				warn("[LOBBY] podium : " .. tostring(err))
			end
		end)
		if E.enAttente then task.spawn(appliquer) end
	elseif E.eclats then
		E.eclats.Rate = 0
	end
end

---------------------------------------------------------------------------
-- DÉMARRER / ARRÊTER (INTERFACES §5)
---------------------------------------------------------------------------
function M.arreter()
	if not E then return end
	local etat = E
	E = nil
	etat.jeton += 1
	if etat.boucle then etat.boucle:Disconnect() end
	for _, c in ipairs(etat.connexions) do c:Disconnect() end
	for _, x in ipairs(etat.lumieres or {}) do
		if x.l.Parent then
			x.l.Brightness = x.base
			x.l.Enabled = x.etait
		end
	end
	if etat.halo and etat.halo.p.Parent then etat.halo.p.Color = etat.halo.couleur end
	retirerChampions(etat.champions)
	if etat.enseigne then etat.enseigne:Destroy() end
	if etat.dossier then etat.dossier:Destroy() end
end

function M.demarrer(lobby, outils)
	M.arreter()
	if typeof(lobby) ~= "Instance" then return end
	E = { lobby = lobby, connexions = {}, actif = false, jeton = 0, champions = {}, enAttente = true }
	local monE = E
	E.dossier = Instance.new("Folder")
	E.dossier.Name = NOM_DOSSIER
	activer(enLobby())
	task.defer(function() if E == monE then appliquer() end end)
	-- nouvelles données du serveur
	connecter(ReplicatedStorage:GetAttributeChangedSignal("Podium"), function()
		if E == monE then task.spawn(appliquer) end
	end)
	-- match / lobby
	connecter(joueur:GetAttributeChangedSignal("EnArene"), function()
		if E == monE then activer(enLobby()) end
	end)
	-- les marqueurs peuvent arriver après (streaming) : on réessaie quand une place du podium arrive
	local prevu = false
	connecter(lobby.DescendantAdded, function(d)
		if prevu or E ~= monE or not monE.enAttente or not monE.actif then return end
		if string.sub(d.Name, 1, 16) ~= "Marqueur_Podium_" then return end
		prevu = true
		task.delay(0.5, function()
			prevu = false
			if E == monE and monE.enAttente then appliquer() end
		end)
	end)
end

return M
