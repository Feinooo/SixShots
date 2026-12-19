--[[
	SIX SHOTS — LOBBY : LA GLISSADE « PINGOUIN » (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-12, LOBBY v3
	Contrat : docs/lobby_v3/CONTRAT_GLISSE_LOBBY.md ; notes : docs/lobby_v3/glisse/COMPTE_RENDU.md.

	Dans le LOBBY seulement (jamais en match : le combat garde SA glissade, dans ArenaJeu), la même touche que la
	glissade du match (réglages : touches.Glisser, LeftControl par défaut) ou, au doigt, un bouton SLIDE à la même place
	et du même look que celui du match :
	  - le perso PLONGE à plat ventre comme un pingouin sur la banquise (petit bond, « flop » du ventre, bouffée de
	    poussière), file sur le ventre en battant des ailerons et des pieds, en se dandinant, avec des paillettes
	    colorées, de petits nuages et deux traînées derrière les mains ; l'élan ralentit en GLISSE.DUREE s ;
	  - puis il se relève d'un BOND (« boing », bras en l'air, éclat d'étoiles) ;
	  - s'il fonce dans un mur : BONK, il reste assommé un instant, 3 petites étoiles lui tournent autour de la tête.
	Mouvement : celui du Humanoid (WalkSpeed + Move, comme la glissade du match) : les murs l'arrêtent, on ne sort
	jamais du lobby, on ne reste coincé nulle part. La pose est écrite dans les articulations (AnimationConstraint.Transform
	dans RunService.PreSimulation, après l'Animator : méthode de la doc Roblox ; jamais C0/C1), à la taille de chaque
	avatar. Pendant la glissade, le buste et la tête de TON perso passent dans le groupe de collision « ArenaFantome »
	(créé par le serveur) : seul le HumanoidRootPart, toujours debout, touche le décor.
	Vu par les AUTRES : si le serveur a le RemoteEvent ArenaRemotes.GlisseLobby (code serveur à coller : en bas de ce
	fichier), il pose l'attribut « GlisseLobby » (« glisse » / « bonk » / nil) sur le perso, et chaque client dessine la même
	pose, les mêmes effets et les sons en 3D. Sans lui : tout marche, mais seulement sur ton écran.
	Tout s'arrête proprement (perso remis debout, vitesse et animations normales) si on meurt, réapparaît, passe le
	portail, entre en match ou ouvre un menu.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local PhysicsService = game:GetService("PhysicsService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local GLISSE = {
	DUREE = 0.8,         -- s : l'élan ralentit pendant ce temps, puis on se relève
	DEPART = 44,         -- vitesse au départ quand on court (marche du lobby : 21 ; glissade du match : 48)
	DEPART_ARRET = 17,   -- à l'arrêt : une petite glissade droit devant (~6 studs)
	FIN = 14,            -- vitesse à la fin de l'élan (~19 studs en tout quand on court)
	FIN_ARRET = 4,
	VIRAGE = 2.2,        -- rad/s : on peut tourner un peu pendant la glissade (joystick / touches)
	PLONGEON = 0.2,      -- s : le plongeon sur le ventre (le « flop » du son LG_Glisse_Depart tombe à 0,20 s)
	RELEVE = 0.42,       -- s : il se relève d'un bond
	RELEVE_VITE = 0.22,  -- s : relevé discret (saut, menu, bord dans le vide)
	RECHARGE = 0.12,     -- s entre la fin d'une glissade et la suivante (on peut reglisser vite)
	TAMPON = 0.25,       -- s : appui juste avant d'atterrir (ou pendant la recharge) : elle part dès que possible
	EN_L_AIR = 0.25,     -- s en l'air (marche de la place...) avant de couper la glissade
	BONK = 0.5,          -- s assommé contre un mur (on ne bouge plus), puis on se relève
	FOV = 6,             -- degrés de champ de vision en plus pendant l'élan (impression de vitesse ; 0 = rien)
}
-- la pose « pingouin » (radians ; repère de chaque articulation : X = droite, Y = haut, Z = arrière ; rotation X
-- positive = un membre part vers l'avant, le buste part en arrière ; genou plié = X négatif)
local POSE = {
	PENCHE = 1.38,       -- tout le corps couché vers l'avant (~79°) : à plat ventre
	CAMBRE = 0.24,       -- la poitrine se relève un peu
	TETE = 1.05,         -- la tête regarde devant (elle compense le corps couché)
	AILE_X = -0.35,      -- ailerons (les bras le long du corps) un peu levés vers le ciel
	AILERONS = 0.4,      -- ailerons écartés du corps
	BATTEMENT = 0.3,     -- ils battent de haut en bas (joie !)
	FREQ_AILES = 7.5,    -- Hz
	HANCHE = -0.24,      -- jambes tendues derrière, un peu levées
	GENOU = -0.55,       -- pieds en l'air
	JAMBES = 0.22,       -- battement des pieds (crawl)
	FREQ_PIEDS = 5.5,
	CHEVILLE = -0.45,    -- pointes de pied tendues
	ROULIS = 0.1,        -- il se dandine sur le ventre
	FREQ_ROULIS = 3,
	MARGE = 0.18,        -- studs entre le ventre et le sol
}
-- sons faits maison (audio/lobby_v3/glisse_sons.py -> audio/lobby_v3/glisse/LG_Glisse_*.wav) : IDs à remplir par le
-- pilote après l'envoi ; vide = secours (sons sous licence du Creator Store déjà utilisés par le jeu)
local SONS = {
	Depart = "rbxassetid://94106303311313", -- LG_Glisse_Depart.wav (1,0 s : sifflet qui monte, FLOP à 0,20, glisse qui ralentit)
	Boing = "rbxassetid://119384079885061",  -- LG_Glisse_Boing.wav (0,6 s : il se relève d'un bond)
	Bonk = "rbxassetid://131651711003599",   -- LG_Glisse_Bonk.wav (0,85 s : contre un mur, petites étoiles)
}
local SECOURS = {
	Depart = { id = "rbxassetid://9114658416", vitesse = 1.15, gain = 0.75 },   -- frottement de la glissade du match
	Boing = { id = "rbxassetid://106984966606682", vitesse = 0.8, gain = 1 },   -- « Cartoon Pop - Daily Sounds »
	Bonk = { id = "rbxassetid://106984966606682", vitesse = 0.55, gain = 1.2 },
}
local VOLUME = 0.6          -- x volume des effets des réglages (comme les sons LB_ du lobby)
local ATTRIBUT = "GlisseLobby"
local REMOTE = "GlisseLobby"
local GROUPE_FANTOME = "ArenaFantome"
local GROUPE_AUDIO = "GlisseLobby" -- nos émetteurs 3D ne sont entendus que par notre écouteur
local DISTANCE_MAX = 220   -- au-delà, on ne dessine pas la glissade d'un autre joueur
local TAU = 2 * math.pi

-- articulation -> pièce qui la contient (R15)
local ARTICULATIONS = {
	Root = "LowerTorso", Waist = "UpperTorso", Neck = "Head",
	LeftShoulder = "LeftUpperArm", LeftElbow = "LeftLowerArm", LeftWrist = "LeftHand",
	RightShoulder = "RightUpperArm", RightElbow = "RightLowerArm", RightWrist = "RightHand",
	LeftHip = "LeftUpperLeg", LeftKnee = "LeftLowerLeg", LeftAnkle = "LeftFoot",
	RightHip = "RightUpperLeg", RightKnee = "RightLowerLeg", RightAnkle = "RightFoot",
}
-- pièces qui touchent le décor (le Humanoid leur remet CanCollide : on change seulement leur groupe)
local COLLISION = { "LowerTorso", "UpperTorso", "Head" }

---------------------------------------------------------------------------
-- ÉTAT
---------------------------------------------------------------------------
local ctx = nil
local persos = {}          -- [modele] = état visuel (moi et les autres)
local ignores = setmetatable({}, { __mode = "k" }) -- persos dont la pose a planté une fois : plus de pose
local controles = nil      -- PlayerModule:GetControls() (lecture du joystick / des touches)
local remoteLobby = nil    -- ArenaRemotes.GlisseLobby (facultatif)
local REG = { touche = "LeftControl", vol = 0.8 }
-- ma glissade : etat = nil | "glisse" | "bonk"
local G = { etat = nil, debut = 0, finA = -10, tampon = nil, enAir = nil, bonkFin = 0, dir = nil, v0 = 0, vFin = 0,
	marche = nil, ecrit = nil, hum = nil, hrp = nil, visu = nil, envoye = nil, cxMarche = nil, saut = false,
	fovAlpha = 0, fovBase = nil, fovEcrit = nil }
local Son = { sortie = nil, dossier = nil, ecoute = nil, lecteurs = {} }
local UI = { bouton = nil, sg = nil, echelle = nil, rangee = nil, y = 34 }

local paramsSol = RaycastParams.new()
paramsSol.FilterType = Enum.RaycastFilterType.Exclude
paramsSol.RespectCanCollide = true

-- rayons (sol, murs) : ils ignorent tous les persos (joueurs, bots) et la caméra
local function majFiltre()
	local liste = {}
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl.Character then table.insert(liste, pl.Character) end
	end
	local cam = workspace.CurrentCamera
	if cam then table.insert(liste, cam) end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then table.insert(liste, bots) end
	-- (2026-12-18, FIN DE PARTIE) les bots qui se promènent au lobby (on les traverse : pas de « bonk » contre eux)
	if workspace:FindFirstChild("LobbyBots") then table.insert(liste, workspace.LobbyBots) end
	paramsSol.FilterDescendantsInstances = liste
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function lisse(actuel, cible, vitesse, dt)
	return actuel + (cible - actuel) * (1 - math.exp(-vitesse * dt))
end
local function angleLisse(actuel, cible, vitesse, dt)
	local ecart = (cible - actuel + math.pi) % TAU - math.pi
	return actuel + ecart * (1 - math.exp(-vitesse * dt))
end
local function douce(u) -- 0 -> 1 en douceur
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
-- monte vite, dépasse un peu, revient (k = force du dépassement)
local function rebond(u, k)
	u = math.clamp(u, 0, 1) - 1
	return 1 + (k + 1) * u * u * u + k * u * u
end
local function plat(v)
	local p = Vector3.new(v.X, 0, v.Z)
	return p.Magnitude > 1e-3 and p.Unit or nil
end
local function nouvelleInstance(classe)
	local ok, o = pcall(Instance.new, classe)
	return ok and o or nil
end

-- la touche du réglage correspond-elle ? (comme ArenaJeu : nom de touche, ou bouton de souris)
local function correspond(input, b)
	if type(b) ~= "string" then return false end
	if input.UserInputType == Enum.UserInputType.Keyboard then return input.KeyCode.Name == b end
	return input.UserInputType.Name == b
end

local function majReglages()
	local brut = joueur:GetAttribute("ReglagesActifs")
	local r = nil
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" then r = t end
	end
	local t = r and type(r.touches) == "table" and r.touches.Glisser
	REG.touche = (type(t) == "string" and t ~= "") and t or "LeftControl"
	REG.vol = (r and tonumber(r.volEffets)) or 0.8
end

-- au doigt ? (PreferredInput, la règle Roblox ; secours : Style)
local function auDoigt()
	local ok, doigt = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end)
	if ok then return doigt end
	return ctx and ctx.S and ctx.S.tactile() or false
end

-- un menu du lobby est ouvert (panneau, réglages, ouverture de caisse) : pas de glissade
local function menuOuvert()
	if not ctx then return true end
	local P = ctx.P
	if P and P.ouvert and P.ouvert() ~= nil then return true end
	if joueur:GetAttribute("ReglagesLobby") == true or joueur:GetAttribute("UIOuverte") == true then return true end
	local o = ctx.modules and ctx.modules.Ouverture
	if o and type(o.enCours) == "function" then
		local ok, r = pcall(o.enCours)
		if ok and r then return true end
	end
	return false
end

-- au lobby où l'on marche (attribut « LobbyMonde » du serveur), pas en match
local function dansLobby()
	return ctx ~= nil and ctx.dansLobby() and ReplicatedStorage:GetAttribute("LobbyMonde") == true
end

-- direction voulue par le joueur (joystick ou touches), dans le monde, à plat ; zéro s'il ne touche à rien
local function entreeMonde()
	if not controles then return Vector3.zero end
	local ok, mv = pcall(function() return controles:GetMoveVector() end)
	if not ok or typeof(mv) ~= "Vector3" or mv.Magnitude < 0.1 then return Vector3.zero end
	local cam = workspace.CurrentCamera
	if not cam then return Vector3.zero end
	local avant = Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
	if avant.Magnitude < 0.05 then avant = Vector3.new(cam.CFrame.UpVector.X, 0, cam.CFrame.UpVector.Z) end
	local droite = Vector3.new(cam.CFrame.RightVector.X, 0, cam.CFrame.RightVector.Z)
	if avant.Magnitude < 1e-3 or droite.Magnitude < 1e-3 then return Vector3.zero end
	local d = droite.Unit * mv.X + avant.Unit * (-mv.Z)
	return d.Magnitude > 0.05 and d or Vector3.zero
end

-- tourne le vecteur plat a vers b d'au plus maxA radians
local function tournerVers(a, b, maxA)
	local ang = math.atan2(a:Cross(b).Y, a:Dot(b))
	return CFrame.Angles(0, math.clamp(ang, -maxA, maxA), 0):VectorToWorldSpace(a)
end

---------------------------------------------------------------------------
-- SONS : AudioPlayer -> Wire -> AudioDeviceOutput (les miens, 2D) ; -> AudioEmitter sur le perso (les autres, 3D,
-- entendus par notre AudioListener sur la caméra, groupe GROUPE_AUDIO). Secours : Sound.
---------------------------------------------------------------------------
local function infoSon(nom)
	local id = SONS[nom]
	if type(id) == "string" and id ~= "" then return id, 1, 1 end
	local s = SECOURS[nom]
	return s.id, s.vitesse, s.gain
end

local function brancher(source, cible)
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = cible
	w.Parent = source
	return w
end

-- un lecteur pour le son « nom » : branché sur cible (AudioDeviceOutput / AudioEmitter) ; sinon un Sound dans parent
local function creerLecteur(nom, parent, cible)
	local id, vitesse, gain = infoSon(nom)
	local ap = cible and nouvelleInstance("AudioPlayer")
	if ap then
		local ok = pcall(function()
			ap.Name = "Glisse_" .. nom
			ap.Asset = id
			ap.PlaybackSpeed = vitesse
			ap.Volume = 0
			brancher(ap, cible)
			ap.Parent = parent
		end)
		if ok then return { ap = ap, gain = gain } end
		ap:Destroy()
	end
	local s = Instance.new("Sound")
	s.Name = "Glisse_" .. nom
	s.SoundId = id
	s.PlaybackSpeed = vitesse
	if parent:IsA("BasePart") then
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = 10
		s.RollOffMaxDistance = 140
	end
	s.Parent = parent
	return { son = s, gain = gain }
end

local function jouer(l)
	if not l then return end
	local vol = REG.vol * VOLUME * (l.gain or 1)
	l.jeton = (l.jeton or 0) + 1
	if l.fondu then -- un fondu de coupure encore en cours ne doit pas éteindre ce nouveau son
		l.fondu:Cancel()
		l.fondu = nil
	end
	if vol <= 0.005 then return end
	pcall(function()
		if l.ap then
			l.ap:Stop()
			l.ap.Volume = vol
			l.ap.TimePosition = 0
			l.ap:Play()
		elseif l.son then
			l.son:Stop()
			l.son.Volume = vol
			l.son.TimePosition = 0
			l.son:Play()
		end
	end)
end

-- fondu rapide puis arrêt (la glisse coupée par un mur, un saut...)
local function couper(l, duree)
	if not l then return end
	local o = l.ap or l.son
	if not o then return end
	local enCours = false
	pcall(function() enCours = o.IsPlaying end)
	if not enCours then return end
	l.jeton = (l.jeton or 0) + 1
	local mon = l.jeton
	if l.fondu then l.fondu:Cancel() end
	local ok, tw = pcall(function() return TweenService:Create(o, TweenInfo.new(duree or 0.12), { Volume = 0 }) end)
	if not ok then
		l.fondu = nil
		pcall(function() o:Stop() end)
		return
	end
	l.fondu = tw
	tw.Completed:Connect(function()
		if l.jeton == mon then
			l.fondu = nil
			pcall(function() o:Stop() end)
		end
	end)
	tw:Play()
end

local function initSons()
	local dossier = Instance.new("Folder")
	dossier.Name = "SixShotsGlisseLobby"
	dossier.Parent = SoundService
	Son.dossier = dossier
	local sortie = nouvelleInstance("AudioDeviceOutput")
	if sortie then
		sortie.Name = "Sortie"
		sortie.Parent = dossier
		Son.sortie = sortie
	end
	for nom in pairs(SONS) do Son.lecteurs[nom] = creerLecteur(nom, dossier, Son.sortie) end
end

-- notre « oreille » pour les sons 3D des autres (créée la 1re fois qu'un autre joueur glisse près de nous)
local function assurerEcoute()
	if Son.ecoute and Son.ecoute.Parent then return true end
	local cam = workspace.CurrentCamera
	if not (cam and Son.sortie) then return false end
	local l = nouvelleInstance("AudioListener")
	if not l then return false end
	local ok = pcall(function()
		l.Name = "SixShotsGlisseLobby_Ecoute"
		l.AudioInteractionGroup = GROUPE_AUDIO
		brancher(l, Son.sortie)
		l.Parent = cam
	end)
	if not ok then
		l:Destroy()
		return false
	end
	Son.ecoute = l
	return true
end

local function jouerSon(e, nom)
	if e.moi then jouer(Son.lecteurs[nom]) elseif e.sons then jouer(e.sons[nom]) end
end
local function couperSon(e, nom, duree)
	if e.moi then couper(Son.lecteurs[nom], duree) elseif e.sons then couper(e.sons[nom], duree) end
end

---------------------------------------------------------------------------
-- PERSOS SUIVIS (articulations, mesures du corps)
---------------------------------------------------------------------------
local function trouverArticulations(modele)
	local art = {}
	for nom, partie in pairs(ARTICULATIONS) do
		local p = modele:FindFirstChild(partie)
		local a = p and p:FindFirstChild(nom)
		if a and (a:IsA("AnimationConstraint") or a:IsA("Motor6D")) then art[nom] = a end
	end
	if not (art.Root and art.Waist and art.Neck) then return nil end -- pas un R15 (ou pas encore chargé)
	return art
end

-- C0 / C1 d'une articulation (LECTURE seule : sur AnimationConstraint ce sont des alias des attachments)
local function cadres(j)
	local ok, c0, c1 = pcall(function() return j.C0, j.C1 end)
	if ok and typeof(c0) == "CFrame" and typeof(c1) == "CFrame" then return c0, c1 end
	local ok2, a0, a1 = pcall(function() return j.Attachment0, j.Attachment1 end)
	if ok2 and a0 and a1 then return a0.CFrame, a1.CFrame end
	return CFrame.identity, CFrame.identity
end

-- mesure le corps couché (pose PENCHE, sans descente) : de combien le descendre pour que le ventre frôle le sol
-- (descente), jusqu'où la tête dépasse devant le HumanoidRootPart (avance), où sont les pieds (recul). Repère du HRP.
local function mesurer(e)
	local m = e.modele
	local lt, ut, tete = m:FindFirstChild("LowerTorso"), m:FindFirstChild("UpperTorso"), m:FindFirstChild("Head")
	if not (lt and ut and tete) then return false end
	local c0r, c1r = cadres(e.art.Root)
	local c0w, c1w = cadres(e.art.Waist)
	local c0n, c1n = cadres(e.art.Neck)
	e.c0Racine = c0r
	e.pivot = c0r.Position
	local cfLT = c0r * CFrame.Angles(-POSE.PENCHE, 0, 0) * c1r:Inverse()
	local cfUT = cfLT * c0w * CFrame.Angles(POSE.CAMBRE, 0, 0) * c1w:Inverse()
	local cfT = cfUT * c0n * CFrame.Angles(POSE.TETE, 0, 0) * c1n:Inverse()
	local bas, avance = math.huge, 0
	for _, b in ipairs({ { cfLT, lt.Size }, { cfUT, ut.Size }, { cfT, tete.Size } }) do
		local cf, s = b[1], b[2] * 0.5
		for sx = -1, 1, 2 do
			for sy = -1, 1, 2 do
				for sz = -1, 1, 2 do
					local p = cf:PointToWorldSpace(Vector3.new(sx * s.X, sy * s.Y, sz * s.Z))
					bas = math.min(bas, p.Y)
					avance = math.max(avance, -p.Z)
				end
			end
		end
	end
	e.H0 = e.hum.HipHeight + e.hrp.Size.Y / 2 -- hauteur du centre du HRP au-dessus du sol, debout
	e.descente = math.clamp(bas + e.H0 - POSE.MARGE, -0.5, 4)
	e.avance = math.clamp(avance, 1, 5)
	e.recul = math.clamp(e.hum.HipHeight + 0.6, 1, 5)
	e.mesure = true
	return true
end

local function oublier(modele)
	local e = persos[modele]
	if not e then return end
	persos[modele] = nil
	e.mode = nil
end

local function suivre(modele, moi)
	local e = persos[modele]
	if e then return e end
	if ignores[modele] then return nil end
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local hrp = modele:FindFirstChild("HumanoidRootPart")
	if not (hum and hrp) then return nil end
	local art = trouverArticulations(modele)
	if not art then return nil end
	e = { modele = modele, hum = hum, hrp = hrp, art = art, moi = moi == true, mode = nil, ecrit = {}, base = {},
		actif = false, lacet = 0, pente = 0, sol = 0, ySol = nil, dirVis = nil, dernier = nil, mesure = false }
	persos[modele] = e
	modele.AncestryChanged:Connect(function(_, parent)
		if parent == nil then oublier(modele) end
	end)
	return e
end

-- valeur laissée par l'Animator pour cette image (s'il ne l'a pas réécrite, par ex. un perso lointain dont
-- l'animation est ralentie, on reprend la dernière vraie valeur : rien ne s'empile)
local function lireBase(e, nom, a)
	local t = a.Transform
	local ecrit = e.ecrit[nom]
	if ecrit and t == ecrit and e.base[nom] then return e.base[nom] end
	e.base[nom] = t
	return t
end

-- rend les articulations à l'Animator et arrête de les toucher
local function relacher(e)
	if not e.actif then return end
	for nom, a in pairs(e.art) do
		if a.Parent and e.ecrit[nom] and a.Transform == e.ecrit[nom] and e.base[nom] then a.Transform = e.base[nom] end
	end
	e.ecrit = {}
	e.base = {}
	e.actif = false
end

-- MON perso : buste et tête dans le groupe « fantôme » pendant la glissade (seul le HRP touche le décor)
local function fantome(e, oui)
	if not e.moi then return end
	if oui then
		if e.groupes then return end
		local ok, existe = pcall(function() return PhysicsService:IsCollisionGroupRegistered(GROUPE_FANTOME) end)
		if not (ok and existe) then return end -- (sans lui : le buste touche le décor, la glissade marche quand même)
		e.groupes = {}
		for _, nom in ipairs(COLLISION) do
			local p = e.modele:FindFirstChild(nom)
			if p and p:IsA("BasePart") then
				e.groupes[p] = p.CollisionGroup
				pcall(function() p.CollisionGroup = GROUPE_FANTOME end)
			end
		end
	elseif e.groupes then
		for p, g in pairs(e.groupes) do
			if p.Parent then pcall(function() p.CollisionGroup = g end) end
		end
		e.groupes = nil
	end
end

---------------------------------------------------------------------------
-- EFFETS (créés la 1re fois que le perso glisse ; ils vivent et meurent avec lui)
---------------------------------------------------------------------------
local PAILLETTES = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 255, 255)), ColorSequenceKeypoint.new(0.35, Color3.fromRGB(110, 225, 255)),
	ColorSequenceKeypoint.new(0.7, Color3.fromRGB(255, 130, 215)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 215, 70)),
})
local ETOILES = ColorSequence.new(Color3.fromRGB(255, 236, 120), Color3.fromRGB(255, 170, 40))

local function emetteur(parent, props)
	local p = Instance.new("ParticleEmitter")
	p.Enabled = false
	p.Rate = 0
	for k, v in pairs(props) do p[k] = v end
	p.Parent = parent
	return p
end

local function creerEffets(e)
	local hrp = e.hrp
	local fx = { trainees = {}, etoilesTete = {} }
	-- point au SOL sous le ventre (replacé à chaque image), regard dans le sens de la glissade
	fx.sol = Instance.new("Attachment")
	fx.sol.Name = "GlisseLobby_Sol"
	fx.sol.Parent = hrp
	-- paillettes de couleur qui giclent derrière
	fx.paillettes = emetteur(fx.sol, {
		Name = "Paillettes", Texture = "rbxasset://textures/particles/sparkles_main.dds", Color = PAILLETTES,
		LightEmission = 0.8, LightInfluence = 0.2,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 0) }),
		Transparency = NumberSequence.new(0.05), Lifetime = NumberRange.new(0.35, 0.6), Rate = 30,
		Speed = NumberRange.new(5, 10), SpreadAngle = Vector2.new(40, 65), EmissionDirection = Enum.NormalId.Back,
		Acceleration = Vector3.new(0, -14, 0), Drag = 2, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-200, 200),
	})
	-- petits nuages ronds qui restent derrière (dessin animé)
	fx.nuages = emetteur(fx.sol, {
		Name = "Nuages", Texture = "rbxasset://textures/particles/smoke_main.dds",
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 2.4) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(0.4, 0.7), Rate = 22, Speed = NumberRange.new(1, 3), SpreadAngle = Vector2.new(60, 60),
		EmissionDirection = Enum.NormalId.Top, Drag = 3, Acceleration = Vector3.new(0, 1.5, 0), LightInfluence = 0.6,
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40),
	})
	-- « flop » : bouffée au moment où le ventre touche le sol (et au bonk)
	fx.bouffee = emetteur(fx.sol, {
		Name = "Bouffee", Texture = "rbxasset://textures/particles/smoke_main.dds",
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 3.4) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(7, 12), SpreadAngle = Vector2.new(85, 20),
		EmissionDirection = Enum.NormalId.Top, Drag = 6, LightInfluence = 0.6,
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-80, 80),
	})
	-- « boing » : éclat d'étoiles dorées quand il se relève d'un bond
	fx.eclat = emetteur(fx.sol, {
		Name = "Eclat", Texture = "rbxasset://textures/particles/sparkles_main.dds", Color = ETOILES,
		LightEmission = 1, LightInfluence = 0,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0) }),
		Transparency = NumberSequence.new(0), Lifetime = NumberRange.new(0.45, 0.75), Speed = NumberRange.new(9, 15),
		SpreadAngle = Vector2.new(80, 80), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -26, 0),
		Drag = 1.5, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-250, 250),
	})
	-- deux traînées derrière les mains (les ailerons)
	for _, nom in ipairs({ "LeftHand", "RightHand" }) do
		local main = e.modele:FindFirstChild(nom)
		if main and main:IsA("BasePart") then
			local a0 = Instance.new("Attachment")
			a0.Name = "GlisseLobby_T0"
			a0.Position = Vector3.new(0, 0.3, 0)
			a0.Parent = main
			local a1 = Instance.new("Attachment")
			a1.Name = "GlisseLobby_T1"
			a1.Position = Vector3.new(0, -0.3, 0)
			a1.Parent = main
			local tr = Instance.new("Trail")
			tr.Name = "GlisseLobby_Trainee"
			tr.Attachment0, tr.Attachment1 = a0, a1
			tr.Lifetime = 0.22
			tr.MinLength = 0.05
			tr.FaceCamera = true
			tr.Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(110, 225, 255))
			tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
			tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.2) })
			tr.LightEmission = 0.6
			tr.LightInfluence = 0.3
			tr.Enabled = false
			tr.Parent = main
			table.insert(fx.trainees, tr)
		end
	end
	-- 3 petites étoiles qui tournent autour de la tête (bonk)
	local tete = e.modele:FindFirstChild("Head")
	if tete and tete:IsA("BasePart") then
		for i = 1, 3 do
			local att = Instance.new("Attachment")
			att.Name = "GlisseLobby_Etoile" .. i
			att.Parent = tete
			local pe = emetteur(att, {
				Name = "Etoile", Texture = "rbxasset://textures/particles/sparkles_main.dds", Color = ETOILES,
				LightEmission = 1, LightInfluence = 0,
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0) }),
				Transparency = NumberSequence.new(0), Lifetime = NumberRange.new(0.18, 0.22), Rate = 50,
				Speed = NumberRange.new(0, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300),
			})
			table.insert(fx.etoilesTete, { att = att, pe = pe })
		end
	end
	-- sons 3D des AUTRES joueurs
	if not e.moi then
		local em = assurerEcoute() and nouvelleInstance("AudioEmitter") or nil
		if em then
			local ok = pcall(function()
				em.Name = "GlisseLobby_Son"
				em.AudioInteractionGroup = GROUPE_AUDIO
				em:SetDistanceAttenuation({ [0] = 1, [12] = 1, [40] = 0.4, [90] = 0.1, [150] = 0 })
				em.Parent = hrp
			end)
			if not ok then
				em:Destroy()
				em = nil
			end
		end
		e.sons = {}
		for nom in pairs(SONS) do e.sons[nom] = creerLecteur(nom, em or hrp, em) end
	end
	e.fx = fx
	return fx
end

-- continu = paillettes + nuages + traînées
local function effetsContinus(e, oui)
	local fx = e.fx
	if not fx or fx.continu == oui then return end
	fx.continu = oui
	fx.paillettes.Enabled = oui
	fx.nuages.Enabled = oui
	for _, tr in ipairs(fx.trainees) do
		if oui then tr:Clear() end
		tr.Enabled = oui
	end
end

local function etoilesTete(e, oui)
	local fx = e.fx
	if not fx or fx.etoilesOn == oui then return end
	fx.etoilesOn = oui
	for _, s in ipairs(fx.etoilesTete) do s.pe.Enabled = oui end
end

---------------------------------------------------------------------------
-- LA POSE
---------------------------------------------------------------------------
-- hauteur du sol sous un point (rayon vers le bas qui ignore les persos et ce qui ne se touche pas)
local function hauteurSol(pos)
	local res = workspace:Raycast(pos, Vector3.new(0, -14, 0), paramsSol)
	return res and res.Position.Y or nil, res
end

-- où est le sol sous le perso, et sa pente dans le sens de la glissade (le corps couché la suit)
local function mesurerSol(e, dir, dt)
	local pos = e.hrp.Position
	local haut = pos + Vector3.new(0, 1, 0)
	local y0 = hauteurSol(haut)
	local cibleSol, ciblePente = 0, 0
	if y0 then
		cibleSol = math.clamp((pos.Y - y0) - e.H0, -1, 2.5)
		if e.mode == "glisse" or e.mode == "bonk" then
			local yA = hauteurSol(haut + dir * (e.avance * 0.85)) or y0
			local yB = hauteurSol(haut - dir * e.recul) or y0
			ciblePente = math.clamp(math.atan2(yA - yB, e.avance * 0.85 + e.recul), -0.45, 0.45)
		end
	end
	e.sol = lisse(e.sol, cibleSol, 18, dt)
	e.pente = lisse(e.pente, ciblePente, 10, dt)
	e.ySol = y0 or (pos.Y - e.H0)
end

-- paramètres de la pose à l'instant now ; nil = plus de pose (le relevé est fini)
local function parametres(e, now)
	local mode = e.mode
	if not mode then return nil end
	local p = { w = 1, penche = POSE.PENCHE, cambre = POSE.CAMBRE, roulis = 0, saut = 0, teteJeu = 0,
		epauleG = POSE.AILE_X, epauleD = POSE.AILE_X, aile = POSE.AILERONS, coude = 0.08, poignet = 0,
		hancheG = POSE.HANCHE, hancheD = POSE.HANCHE, genouG = POSE.GENOU, genouD = POSE.GENOU, cheville = POSE.CHEVILLE }
	local t = now - e.tDebut
	if mode == "glisse" and t < GLISSE.PLONGEON then
		-- LE PLONGEON : petit bond, bras lancés devant, puis « flop » sur le ventre (le corps dépasse un peu : splat)
		local u = t / GLISSE.PLONGEON
		p.w = math.max(e.wDepart or 0, math.min(1, u * 3))
		p.penche = (e.pencheDepart or 0) + (POSE.PENCHE - (e.pencheDepart or 0)) * rebond(u, 2.2)
		p.saut = 0.6 * math.sin(math.pi * u)
		local bras = 2.9 * math.sin(math.pi * math.min(1, u * 1.15))
		p.epauleG, p.epauleD = POSE.AILE_X * u + bras, POSE.AILE_X * u + bras
		p.aile = POSE.AILERONS * u
		p.cambre = POSE.CAMBRE * u
		p.hancheG, p.hancheD = POSE.HANCHE * u, POSE.HANCHE * u
		p.genouG, p.genouD = POSE.GENOU * u, POSE.GENOU * u
		p.cheville = POSE.CHEVILLE * u
	elseif mode == "glisse" then
		-- SUR LE VENTRE : ailerons qui battent, pieds qui battent, il se dandine ; petit rebond du ventre au début
		local tg = t - GLISSE.PLONGEON
		local ta = TAU * t
		p.saut = 0.18 * math.exp(-tg / 0.08) * math.abs(math.sin(tg * 26))
		local fa = math.sin(ta * POSE.FREQ_AILES)
		p.epauleG = POSE.AILE_X + POSE.BATTEMENT * fa
		p.epauleD = POSE.AILE_X + POSE.BATTEMENT * fa
		p.aile = POSE.AILERONS + 0.08 * math.sin(ta * POSE.FREQ_AILES + 1.3)
		p.poignet = 0.25 * math.sin(ta * POSE.FREQ_AILES - 0.8)
		local fp = math.sin(ta * POSE.FREQ_PIEDS)
		p.hancheG = POSE.HANCHE + POSE.JAMBES * fp
		p.hancheD = POSE.HANCHE - POSE.JAMBES * fp
		local fg = math.sin(ta * POSE.FREQ_PIEDS + 0.9)
		p.genouG = POSE.GENOU + 0.35 * fg
		p.genouD = POSE.GENOU - 0.35 * fg
		p.roulis = POSE.ROULIS * math.sin(ta * POSE.FREQ_ROULIS)
		p.teteJeu = 0.07 * math.sin(ta * POSE.FREQ_ROULIS * 2 + 0.5)
		p.penche = POSE.PENCHE + 0.03 * math.sin(ta * POSE.FREQ_ROULIS * 2)
	elseif mode == "bonk" then
		-- BONK : la tête part en arrière, il rebondit un peu et vacille, bras en croix
		local tb = now - e.tMode
		local choc = math.sin(math.pi * math.clamp(tb / 0.22, 0, 1))
		p.penche = POSE.PENCHE - 0.55 * choc
		p.saut = 0.35 * choc
		p.roulis = 0.22 * math.sin(tb * 15) * math.exp(-tb * 2.5)
		p.teteJeu = 0.3 * math.sin(tb * 11) * math.exp(-tb * 1.5)
		p.epauleG, p.epauleD = -0.05, -0.05
		p.aile = 0.95 + 0.15 * math.sin(tb * 9)
		p.hancheG, p.hancheD = -0.1, -0.1
		p.genouG, p.genouD = -0.25, -0.25
	else
		-- LE RELEVÉ : il se redresse d'un coup (ça dépasse un peu en arrière : « boing ») ; avec bond : bras en l'air
		local ur = math.clamp((now - e.tMode) / e.releveDuree, 0, 1)
		if ur >= 1 then
			e.mode = nil
			return nil
		end
		local k = 1 - douce(ur)
		local hop = e.releveSaut and math.sin(math.pi * math.min(1, ur / 0.8)) or 0
		p.penche = (e.releveDe or POSE.PENCHE) * (1 - rebond(ur, e.releveSaut and 2.6 or 1.2))
		p.w = (e.wDe or 1) * ((ur < 0.7) and 1 or (1 - douce((ur - 0.7) / 0.3)))
		p.saut = 0.85 * hop
		p.cambre = POSE.CAMBRE * k
		p.epauleG = POSE.AILE_X * k + 2.6 * hop
		p.epauleD = p.epauleG
		p.aile = POSE.AILERONS * k + 0.45 * hop
		p.hancheG = POSE.HANCHE * k + 0.35 * hop
		p.hancheD = p.hancheG
		p.genouG = POSE.GENOU * k - 0.7 * hop
		p.genouD = p.genouG
		p.cheville = POSE.CHEVILLE * k
	end
	return p
end

-- la racine : couche tout le corps (rotation au pivot), le tourne vers la glissade (lacet), le descend au ras du sol
-- (descente mesurée + écart du sol réel) et ajoute le bond. Tout est calculé dans le repère du HRP, puis ramené dans
-- celui de l'articulation : LT = HRP * C0 * T * C1^-1 avec T = C0^-1 * monde * C0 * R.
local function poseRacine(e, p, penche)
	local k = (1 - math.cos(penche)) / (1 - math.cos(POSE.PENCHE))
	local descente = (e.descente + e.sol) * math.clamp(k, -0.2, 1.2) - p.saut
	local piv = e.pivot
	local tourne = CFrame.new(piv) * CFrame.Angles(0, e.lacet, 0) * CFrame.new(-piv)
	local monde = CFrame.new(0, -descente, 0) * tourne
	return e.c0Racine:Inverse() * monde * e.c0Racine * CFrame.Angles(-penche, p.roulis, 0)
end

local function ecrire(e, nom, a, cible, w)
	local base = lireBase(e, nom, a)
	a.Transform = (w >= 0.999) and cible or base:Lerp(cible, w)
	e.ecrit[nom] = a.Transform
end

local function appliquer(e, p)
	local art = e.art
	local w = math.clamp(p.w, 0, 1)
	-- le corps couché suit la pente du sol (la tête se relève dans une montée)
	local k = math.clamp((1 - math.cos(p.penche)) / (1 - math.cos(POSE.PENCHE)), 0, 1)
	local penche = p.penche - e.pente * k
	e.actif = true
	ecrire(e, "Root", art.Root, poseRacine(e, p, penche), w)
	-- la tête compense le corps couché : elle regarde toujours devant
	local tete = POSE.TETE * math.clamp(p.penche / POSE.PENCHE, -0.5, 1.2) + p.teteJeu
	local cibles = {
		Waist = CFrame.Angles(p.cambre, 0, 0),
		Neck = CFrame.Angles(tete, 0, 0),
		LeftShoulder = CFrame.Angles(p.epauleG, 0, -p.aile),
		RightShoulder = CFrame.Angles(p.epauleD, 0, p.aile),
		LeftElbow = CFrame.Angles(p.coude, 0, 0),
		RightElbow = CFrame.Angles(p.coude, 0, 0),
		LeftWrist = CFrame.Angles(0, 0, -p.poignet),
		RightWrist = CFrame.Angles(0, 0, p.poignet),
		LeftHip = CFrame.Angles(p.hancheG, 0, -0.1),
		RightHip = CFrame.Angles(p.hancheD, 0, 0.1),
		LeftKnee = CFrame.Angles(p.genouG, 0, 0),
		RightKnee = CFrame.Angles(p.genouD, 0, 0),
		LeftAnkle = CFrame.Angles(p.cheville, 0, 0),
		RightAnkle = CFrame.Angles(p.cheville, 0, 0),
	}
	for nom, cf in pairs(cibles) do
		local a = art[nom]
		if a and a.Parent then ecrire(e, nom, a, cf, w) end
	end
end

---------------------------------------------------------------------------
-- LES MOMENTS (les mêmes pour mon perso et pour ceux des autres)
---------------------------------------------------------------------------
local function preparer(e)
	majFiltre()
	if not e.mesure and not mesurer(e) then return false end
	if not e.fx then creerEffets(e) end
	return true
end

-- sens du perso : sa vitesse s'il bouge, sinon là où il regarde
local function directionBrute(e)
	local v = e.hrp.AssemblyLinearVelocity
	return (Vector3.new(v.X, 0, v.Z).Magnitude > 3 and plat(v)) or plat(e.hrp.CFrame.LookVector) or Vector3.new(0, 0, -1)
end
local function directionVue(e)
	return e.dirVis or directionBrute(e)
end

-- couleur de la poussière : le sol, éclairci
local function couleurSol(e)
	local _, res = hauteurSol(e.hrp.Position + Vector3.new(0, 1, 0))
	local c = Color3.fromRGB(225, 232, 245)
	if res and res.Instance and res.Instance:IsA("BasePart") then c = res.Instance.Color:Lerp(Color3.fromRGB(240, 240, 250), 0.6) end
	e.fx.nuages.Color = ColorSequence.new(c)
	e.fx.bouffee.Color = ColorSequence.new(c)
end

local function visuGlisse(e, dir)
	if not preparer(e) then
		jouerSon(e, "Depart")
		return
	end
	local now = os.clock()
	local d = e.dernier
	e.wDepart = (e.mode and d) and d.w or 0
	e.pencheDepart = (e.mode and d) and d.penche or 0
	e.mode = "glisse"
	e.tDebut, e.tMode = now, now
	e.splat = false
	e.etoilesFin = nil
	e.dirVis = dir or directionBrute(e)
	couleurSol(e)
	etoilesTete(e, false)
	fantome(e, true)
	jouerSon(e, "Depart")
end

local function visuBonk(e)
	if not preparer(e) then
		jouerSon(e, "Bonk")
		return
	end
	local now = os.clock()
	if e.mode ~= "glisse" then
		e.tDebut = now - GLISSE.PLONGEON
		e.dirVis = directionBrute(e)
	end
	e.mode = "bonk"
	e.tMode = now
	e.etoilesFin = now + GLISSE.BONK + GLISSE.RELEVE * 0.8
	effetsContinus(e, false)
	e.pouf = 6 -- (émis à la prochaine image, une fois le point au sol bien placé)
	couperSon(e, "Depart", 0.08)
	jouerSon(e, "Bonk")
	fantome(e, true)
end

-- se relever : saut = avec le bond et l'éclat d'étoiles ; son = avec le « boing »
local function visuReleve(e, saut, son, duree)
	if not e.mode or e.mode == "releve" then return end
	local d = e.dernier
	e.releveDe = d and d.penche or POSE.PENCHE
	e.wDe = d and d.w or 1
	e.mode = "releve"
	e.tMode = os.clock()
	e.releveDuree = duree
	e.releveSaut = saut
	effetsContinus(e, false)
	if not son then couperSon(e, "Depart", 0.15) end
	if saut then e.eclat = 16 end
	if son then jouerSon(e, "Boing") end
end

-- tout de suite debout, tout éteint (mort, réapparition, match, perso trop loin)
local function visuStop(e)
	e.mode = nil
	e.etoilesFin = nil
	e.dirVis = nil
	e.pouf, e.eclat, e.dernier = nil, nil, nil
	pcall(relacher, e)
	pcall(fantome, e, false)
	effetsContinus(e, false)
	etoilesTete(e, false)
	couperSon(e, "Depart", 0.1)
end

local function majEffets(e, now, dir)
	local fx = e.fx
	if not fx then return end
	-- le point au sol, sous le ventre
	local pos = e.hrp.Position
	local base = Vector3.new(pos.X, (e.ySol or pos.Y - 3) + 0.15, pos.Z) + dir * (e.avance * 0.35)
	fx.sol.WorldCFrame = CFrame.lookAt(base, base + dir)
	local enGlisse = e.mode == "glisse" and (now - e.tDebut) >= GLISSE.PLONGEON
	if enGlisse and not e.splat then
		e.splat = true
		fx.bouffee:Emit(14)
	end
	if e.pouf then
		fx.bouffee:Emit(e.pouf)
		e.pouf = nil
	end
	if e.eclat then
		fx.eclat:Emit(e.eclat)
		e.eclat = nil
	end
	effetsContinus(e, enGlisse)
	-- les étoiles qui tournent autour de la tête
	local etoiles = e.etoilesFin ~= nil and now < e.etoilesFin
	etoilesTete(e, etoiles)
	if etoiles then
		local tete = e.modele:FindFirstChild("Head")
		if tete then
			for i, s in ipairs(fx.etoilesTete) do
				local a = now * 7 + i * TAU / 3
				s.att.WorldPosition = tete.Position + Vector3.new(math.cos(a) * 0.9, 0.85 + 0.12 * math.sin(a * 2), math.sin(a) * 0.9)
			end
		end
	end
end

-- une image pour un perso (dans PreSimulation : juste après l'Animator, avant la physique)
local function majVisu(e, dt, now)
	local hrp, hum = e.hrp, e.hum
	if not (e.modele.Parent and hrp.Parent) or hum.Health <= 0 then
		visuStop(e)
		return
	end
	-- sécurité : une glissade ou un bonk qui dure trop (message perdu...) se termine tout seul
	if (e.mode == "glisse" and now - e.tDebut > GLISSE.DUREE + 1.5) or (e.mode == "bonk" and now - e.tMode > GLISSE.BONK + 1.5) then
		visuReleve(e, false, false, GLISSE.RELEVE_VITE)
	end
	if not e.moi and e.mode == "glisse" then
		local v = hrp.AssemblyLinearVelocity
		if Vector3.new(v.X, 0, v.Z).Magnitude > 4 then e.dirVis = plat(v) end
	end
	local dir = directionVue(e)
	mesurerSol(e, dir, dt)
	-- le corps se tourne vers la glissade (le HRP, lui, tourne vers là où on va : l'écart revient vite à 0)
	local loc = hrp.CFrame:VectorToObjectSpace(dir)
	e.lacet = angleLisse(e.lacet, (e.mode == "glisse" or e.mode == "bonk") and math.atan2(-loc.X, -loc.Z) or 0, 14, dt)
	local p = parametres(e, now)
	if p then
		appliquer(e, p)
		e.dernier = p
	else
		relacher(e)
		fantome(e, false)
		e.dernier = nil
		e.dirVis = nil
	end
	majEffets(e, now, dir)
end

local function chaqueImage(dt)
	local now = os.clock()
	for modele, e in pairs(persos) do
		if e.mode or e.actif or (e.etoilesFin and now < e.etoilesFin + 0.2) or (e.fx and (e.fx.continu or e.fx.etoilesOn)) then
			local ok, err = pcall(majVisu, e, dt, now)
			if not ok then
				warn("[LOBBY] Glisse : " .. tostring(err))
				pcall(visuStop, e)
				ignores[modele] = true
				oublier(modele)
			end
		end
	end
end

---------------------------------------------------------------------------
-- MA GLISSADE (le mouvement)
---------------------------------------------------------------------------
local function envoyer(valeur)
	if G.envoye == valeur then return end
	G.envoye = valeur
	if remoteLobby then pcall(function() remoteLobby:FireServer(valeur) end) end
end

local function ecrireMarche(hum, v)
	hum.WalkSpeed = v
	G.ecrit = hum.WalkSpeed
end

local function restaurerMarche()
	if G.cxMarche then
		G.cxMarche:Disconnect()
		G.cxMarche = nil
	end
	local hum = G.hum
	if hum and hum.Parent and G.marche then pcall(function() hum.WalkSpeed = G.marche end) end
	G.ecrit = nil
end

local function vivant()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end

local function peutGlisser()
	return dansLobby() and not menuOuvert() and vivant()
end

local ETATS_INTERDITS = {
	[Enum.HumanoidStateType.Seated] = true, [Enum.HumanoidStateType.Swimming] = true,
	[Enum.HumanoidStateType.Climbing] = true, [Enum.HumanoidStateType.Dead] = true,
	[Enum.HumanoidStateType.Physics] = true, [Enum.HumanoidStateType.Ragdoll] = true,
	[Enum.HumanoidStateType.FallingDown] = true, [Enum.HumanoidStateType.PlatformStanding] = true,
	[Enum.HumanoidStateType.GettingUp] = true,
}

local function demarrer()
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if not (hum and hrp) or hum.Health <= 0 or hrp.Anchored or ETATS_INTERDITS[hum:GetState()] then
		G.tampon = nil
		return
	end
	local now = os.clock()
	if hum.FloorMaterial == Enum.Material.Air then -- en l'air : elle partira à l'atterrissage
		G.tampon = G.tampon or now
		return
	end
	-- direction : là où l'on court ; sinon là où l'on veut aller ; à l'arrêt : petite glissade droit devant
	local v = hrp.AssemblyLinearVelocity
	local vPlat = Vector3.new(v.X, 0, v.Z)
	local entree = entreeMonde()
	local dir, v0, vFin
	if vPlat.Magnitude > 6 then
		dir, v0, vFin = vPlat.Unit, GLISSE.DEPART, GLISSE.FIN
	elseif entree.Magnitude > 0.1 then
		dir, v0, vFin = entree.Unit, GLISSE.DEPART, GLISSE.FIN
	else
		dir, v0, vFin = plat(hrp.CFrame.LookVector) or Vector3.new(0, 0, -1), GLISSE.DEPART_ARRET, GLISSE.FIN_ARRET
	end
	G.etat = "glisse"
	G.debut = now
	G.dir = dir
	G.v0, G.vFin = v0, vFin
	G.tampon = nil
	G.enAir = nil
	G.saut = false
	G.hum, G.hrp = hum, hrp
	G.marche = hum.WalkSpeed
	-- quelqu'un d'autre change la vitesse de marche pendant la glissade : c'est elle qu'on remettra à la fin
	G.cxMarche = hum:GetPropertyChangedSignal("WalkSpeed"):Connect(function()
		if G.etat and G.ecrit and math.abs(hum.WalkSpeed - G.ecrit) > 0.01 then G.marche = hum.WalkSpeed end
	end)
	G.visu = suivre(perso, true)
	if G.visu then visuGlisse(G.visu, dir) else jouer(Son.lecteurs.Depart) end
	envoyer("glisse")
end

-- fin de l'élan (raison : "fin" = normale, "bonk" = après le choc, "saut" / "air" / "menu" = relevé discret)
local function finir(raison)
	if not G.etat then return end
	restaurerMarche()
	G.etat = nil
	G.finA = os.clock()
	local e = G.visu
	if e and e.mode then
		if raison == "fin" then
			visuReleve(e, true, true, GLISSE.RELEVE)
		elseif raison == "bonk" then
			visuReleve(e, true, false, GLISSE.RELEVE)
		else
			visuReleve(e, false, false, GLISSE.RELEVE_VITE)
		end
	elseif raison == "fin" then
		jouer(Son.lecteurs.Boing) -- (perso sans pose : on entend quand même le « boing »)
	end
	envoyer(nil)
end

-- arrêt IMMÉDIAT (match, mort, nouveau perso) : tout est remis comme avant
local function arreter()
	if G.etat then
		restaurerMarche()
		G.etat = nil
		G.finA = os.clock()
	end
	G.tampon = nil
	if G.visu then pcall(visuStop, G.visu) end
	envoyer(nil)
end

local function bonk()
	G.etat = "bonk"
	G.bonkFin = os.clock() + GLISSE.BONK
	local hum = G.hum
	if hum and hum.Parent and G.marche then ecrireMarche(hum, G.marche) end
	if G.visu then visuBonk(G.visu) else jouer(Son.lecteurs.Bonk) end
	envoyer("bonk")
end

-- un mur juste devant (la tête du perso couché dépasse de « avance » devant le HRP) ? Pas une pente ni une marche
-- (boîte de 0,9 à 2,1 studs au-dessus du sol), pas un perso.
local function murDevant(hrp, dir, v, dt)
	local e = G.visu
	local avance = (e and e.avance) or 2.4
	local ySol = hrp.Position.Y - ((e and e.H0) or 3)
	local centre = Vector3.new(hrp.Position.X, ySol + 1.5, hrp.Position.Z)
	local portee = avance + 0.4 + v * dt * 2
	local res = workspace:Blockcast(CFrame.lookAt(centre, centre + dir), Vector3.new(1.4, 1.2, 0.4), dir * portee, paramsSol)
	if not res or math.abs(res.Normal.Y) > 0.55 then return false end
	return res.Distance + 0.2 <= avance + v * dt + 0.1
end

-- rend le champ de vision tel qu'on l'a trouvé (seulement si personne d'autre ne l'a changé entre-temps)
local function remettreFov()
	local cam = workspace.CurrentCamera
	if cam and G.fovBase and G.fovEcrit and math.abs(cam.FieldOfView - G.fovEcrit) < 0.05 then cam.FieldOfView = G.fovBase end
	G.fovAlpha, G.fovBase, G.fovEcrit = 0, nil, nil
end

-- le champ de vision s'élargit un peu pendant l'élan (seulement avec la caméra normale de Roblox)
local function majFov(dt)
	local cam = workspace.CurrentCamera
	if not cam or GLISSE.FOV <= 0 then return end
	local cible = (G.etat == "glisse") and 1 or 0
	if cible == 0 and G.fovAlpha <= 0 then return end
	if cam.CameraType ~= Enum.CameraType.Custom then
		remettreFov() -- une autre caméra prend la main
		return
	end
	if not G.fovBase or (G.fovEcrit and math.abs(cam.FieldOfView - G.fovEcrit) > 0.05) then
		G.fovBase = cam.FieldOfView - GLISSE.FOV * G.fovAlpha -- (quelqu'un a changé le champ : on repart de lui)
	end
	G.fovAlpha = lisse(G.fovAlpha, cible, cible == 1 and 10 or 6, dt)
	if cible == 0 and G.fovAlpha < 0.01 then
		cam.FieldOfView = G.fovBase
		G.fovAlpha, G.fovBase, G.fovEcrit = 0, nil, nil
		return
	end
	cam.FieldOfView = G.fovBase + GLISSE.FOV * G.fovAlpha
	G.fovEcrit = cam.FieldOfView
end

-- le joueur saute (touche, bouton saut, ou le Humanoid est déjà en train de sauter / monte vite)
local function veutSauter(hum, hrp)
	if G.saut then return true end
	local etat = hum:GetState()
	if etat == Enum.HumanoidStateType.Jumping then return true end
	return etat == Enum.HumanoidStateType.Freefall and hrp.AssemblyLinearVelocity.Y > 8
end

-- à chaque image, juste APRÈS les contrôles de Roblox (priorité Input + 1) : notre Move passe devant le leur
local function pilotage(dt)
	dt = math.min(dt, 0.1)
	local now = os.clock()
	if not G.etat then
		if G.tampon then
			if now - G.tampon > GLISSE.TAMPON then
				G.tampon = nil
			elseif now - G.finA >= GLISSE.RECHARGE and peutGlisser() then
				local perso = joueur.Character
				local hum = perso and perso:FindFirstChildOfClass("Humanoid")
				if hum and hum.FloorMaterial ~= Enum.Material.Air then demarrer() end
			end
		end
		majFov(dt)
		return
	end
	local hum, hrp = G.hum, G.hrp
	if not (hum and hum.Parent and hrp and hrp.Parent) or hum.Health <= 0 or not dansLobby() then
		arreter()
		remettreFov()
		return
	end
	if menuOuvert() then
		finir("menu")
		return
	end
	if veutSauter(hum, hrp) or ETATS_INTERDITS[hum:GetState()] then
		finir("saut") -- pas de saut glissé : on se relève, le saut part normalement
		return
	end
	if G.etat == "glisse" then
		local p = (now - G.debut) / GLISSE.DUREE
		if p >= 1 then
			finir("fin")
			majFov(dt)
			return
		end
		if hum.FloorMaterial == Enum.Material.Air then
			G.enAir = G.enAir or now
			if now - G.enAir > GLISSE.EN_L_AIR then
				finir("air")
				return
			end
		else
			G.enAir = nil
		end
		-- on peut tourner un peu
		local entree = entreeMonde()
		if entree.Magnitude > 0.1 then G.dir = tournerVers(G.dir, entree.Unit, GLISSE.VIRAGE * dt) end
		-- vitesse : part de v0 et redescend vers vFin, en douceur à la fin (comme la glissade du match)
		local v = G.v0 - (G.v0 - G.vFin) * (1 - (1 - p) ^ 2)
		if murDevant(hrp, G.dir, v, dt) then
			bonk()
			return
		end
		ecrireMarche(hum, v)
		hum:Move(G.dir, false)
		if G.visu then G.visu.dirVis = G.dir end
	elseif G.etat == "bonk" then
		hum:Move(Vector3.zero, false) -- assommé : on ne bouge plus un instant
		if now >= G.bonkFin then finir("bonk") end
	end
	majFov(dt)
end

-- appui sur la touche ou le bouton SLIDE
local function essayer()
	if G.etat or not peutGlisser() then return end -- réappuyer pendant la glissade ne fait rien
	if os.clock() - G.finA < GLISSE.RECHARGE then
		G.tampon = os.clock()
		return
	end
	demarrer()
end

---------------------------------------------------------------------------
-- LE BOUTON SLIDE (au doigt) : même place et même look que celui du match (ArenaJeu : rond("SLIDE", -136, -34, 64)),
-- avec la même échelle que le HUD du match
---------------------------------------------------------------------------
local function construireBouton()
	local sg = Instance.new("ScreenGui")
	sg.Name = "ArenaLobbyGlisse"
	sg.ResetOnSpawn = false
	sg.IgnoreGuiInset = true
	sg.DisplayOrder = 5 -- sous les menus du lobby (6) : un panneau ouvert passe devant
	sg.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	local ech = Instance.new("UIScale")
	ech.Parent = sg
	UI.echelle = ech
	local function majEchelle()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		ech.Scale = math.clamp(math.min(vs.Y / 740, vs.X / 1240), 0.85, 1.28)
	end
	local cxCam = nil
	local function brancherCam()
		if cxCam then cxCam:Disconnect() end
		local cam = workspace.CurrentCamera
		if cam then cxCam = cam:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle) end
		majEchelle()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(brancherCam)
	brancherCam()
	local b = Instance.new("TextButton")
	b.Name = "Slide"
	b.AnchorPoint = Vector2.new(1, 1)
	b.Position = UDim2.new(1, -136, 1, -34)
	b.Size = UDim2.fromOffset(64, 64)
	b.Text = "SLIDE"
	b.TextSize = 13
	b.Font = Enum.Font.GothamBlack
	b.TextColor3 = Color3.fromRGB(248, 250, 255)
	b.BackgroundColor3 = Color3.fromRGB(40, 48, 72)
	b.BackgroundTransparency = 0.2
	b.BorderSizePixel = 0
	b.AutoButtonColor = true
	b.Visible = false
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(0, 32)
	coin.Parent = b
	local trait = Instance.new("UIStroke")
	trait.Thickness = 2
	trait.Color = Color3.new(0, 0, 0)
	trait.Transparency = 0.2
	trait.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	trait.Parent = b
	-- la glissade part dès qu'on pose le doigt (pas au relâché)
	b.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then essayer() end
	end)
	b.Parent = sg
	sg.Parent = (ctx.gui and ctx.gui.Parent) or joueur:FindFirstChildOfClass("PlayerGui") or joueur:WaitForChild("PlayerGui")
	UI.sg = sg
	UI.bouton = b
end

-- petit écran + rangée des menus du lobby très large (langues aux mots longs) : si elle arrive sous le bouton, le
-- bouton remonte juste au-dessus d'elle (il reste à droite de RANKED et à gauche du bouton saut de Roblox)
local function placerBouton()
	local b = UI.bouton
	local y = 34
	local gui = ctx and ctx.gui
	if gui and not (UI.rangee and UI.rangee:IsDescendantOf(gui)) then
		local r = gui:FindFirstChild("Menus", true) -- (la rangée du Hud ; cherchée une fois)
		UI.rangee = (r and r:IsA("GuiObject")) and r or nil
	end
	local rangee = UI.rangee
	if gui and rangee and UI.echelle and rangee.AbsoluteSize.Y > 0 then
		-- (chaque ScreenGui peut être décalé sur l'écran : encoche des téléphones)
		local droiteRangee = gui.AbsolutePosition.X + rangee.AbsolutePosition.X + rangee.AbsoluteSize.X
		local gaucheBouton = UI.sg.AbsolutePosition.X + b.AbsolutePosition.X
		if droiteRangee > gaucheBouton - 6 then
			local echLobby = gui:FindFirstChildOfClass("UIScale")
			local ls = echLobby and echLobby.Scale or 1
			y = math.max(34, (8 * ls + rangee.AbsoluteSize.Y + 8) / math.max(UI.echelle.Scale, 0.1))
		end
	end
	if math.abs(y - UI.y) > 0.5 then
		UI.y = y
		b.Position = UDim2.new(1, -136, 1, -y)
	end
end

local function majBouton()
	if not UI.bouton then return end
	local voir = auDoigt() and dansLobby() and vivant() and not menuOuvert()
	if UI.bouton.Visible ~= voir then UI.bouton.Visible = voir end
	if voir then placerBouton() end
end

---------------------------------------------------------------------------
-- LES AUTRES JOUEURS (attribut « GlisseLobby » posé par le serveur)
---------------------------------------------------------------------------
local function surAttribut(perso)
	local v = perso:GetAttribute(ATTRIBUT)
	local e = persos[perso]
	if not dansLobby() then
		if e and e.mode then visuStop(e) end
		return
	end
	if v ~= nil then
		local hrp = perso:FindFirstChild("HumanoidRootPart")
		local cam = workspace.CurrentCamera
		if not (hrp and cam) or (hrp.Position - cam.CFrame.Position).Magnitude > DISTANCE_MAX then return end
		e = e or suivre(perso, false)
		if not e then return end
	end
	if not e then return end
	if v == "glisse" then
		if e.mode ~= "glisse" then visuGlisse(e, nil) end
	elseif v == "bonk" then
		if e.mode ~= "bonk" then visuBonk(e) end
	elseif e.mode == "glisse" then
		visuReleve(e, true, true, GLISSE.RELEVE)
	elseif e.mode == "bonk" then
		visuReleve(e, true, false, GLISSE.RELEVE)
	end
end

local function brancherPerso(perso)
	perso:GetAttributeChangedSignal(ATTRIBUT):Connect(function() surAttribut(perso) end)
	if perso:GetAttribute(ATTRIBUT) ~= nil then task.defer(surAttribut, perso) end
end

local function brancherJoueur(pl)
	if pl == joueur then return end
	pl.CharacterAdded:Connect(brancherPerso)
	if pl.Character then brancherPerso(pl.Character) end
end

---------------------------------------------------------------------------
-- MISE EN PLACE
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	majReglages()
	joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(majReglages)
	initSons()
	majFiltre()
	construireBouton()

	-- lecture du joystick / des touches (PlayerModule de Roblox)
	task.spawn(function()
		local ok, module = pcall(function()
			return require(joueur:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule"))
		end)
		if ok and module then
			local ok2, c = pcall(function() return module:GetControls() end)
			if ok2 then controles = c end
		end
	end)
	-- le RemoteEvent qui montre la glissade aux autres (facultatif : sans lui, elle ne se voit que chez soi)
	task.spawn(function()
		local dossier = ReplicatedStorage:WaitForChild("ArenaRemotes", 30)
		local r = dossier and dossier:WaitForChild(REMOTE, 15)
		if r and r:IsA("RemoteEvent") then remoteLobby = r end
	end)
	-- l'écouteur des sons 3D suit la caméra
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
		if Son.ecoute and workspace.CurrentCamera then Son.ecoute.Parent = workspace.CurrentCamera end
	end)

	-- la touche des réglages (la même que la glissade du match)
	UserInputService.InputBegan:Connect(function(input, traite)
		if traite then return end
		if correspond(input, REG.touche) then essayer() end
	end)
	-- sauter pendant la glissade la termine (pas de saut glissé)
	UserInputService.JumpRequest:Connect(function()
		if G.etat then G.saut = true end
	end)

	RunService:BindToRenderStep("SixShotsGlisseLobby", Enum.RenderPriority.Input.Value + 1, pilotage)
	RunService.PreSimulation:Connect(chaqueImage)

	-- tout ce qui doit arrêter la glissade
	joueur.CharacterAdded:Connect(function()
		arreter()
		G.visu = nil
		G.envoye = nil -- (le nouveau perso n'a pas l'attribut)
		remettreFov()
	end)
	joueur.CharacterRemoving:Connect(function()
		arreter()
		remettreFov()
	end)
	ctx.surMode(function(enLobby)
		if enLobby then return end
		-- en match : ma glissade est coupée net, et on ne dessine plus celles des autres
		arreter()
		remettreFov()
		pcall(majBouton)
		for _, e in pairs(persos) do
			if not e.moi and e.mode then pcall(visuStop, e) end
		end
	end)
	joueur:GetAttributeChangedSignal("Pret"):Connect(function()
		if joueur:GetAttribute("Pret") == true and G.etat then finir("menu") end -- portail / PLAY
	end)
	if ctx.P and ctx.P.surChange then
		ctx.P.surChange(function(nom)
			if nom ~= nil and G.etat then finir("menu") end
			pcall(majBouton)
		end)
	end

	for _, pl in ipairs(Players:GetPlayers()) do brancherJoueur(pl) end
	Players.PlayerAdded:Connect(brancherJoueur)
	-- (2026-12-19) les bots qui se promènent au lobby glissent aussi de temps en temps (attribut posé par PartieAuto)
	task.spawn(function()
		local dossier = workspace:WaitForChild("LobbyBots", 120)
		if not dossier then return end
		dossier.ChildAdded:Connect(function(m)
			if m:IsA("Model") then brancherPerso(m) end
		end)
		for _, m in ipairs(dossier:GetChildren()) do
			if m:IsA("Model") then brancherPerso(m) end
		end
	end)

	-- bouton SLIDE (au doigt, au lobby, sans menu ouvert) et filtre des rayons
	task.spawn(function()
		local n = 0
		while true do
			pcall(majBouton)
			n += 1
			if n % 2 == 0 then pcall(majFiltre) end
			task.wait(0.25)
		end
	end)
	pcall(function()
		UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function() pcall(majBouton) end)
	end)
end

return M

--[[ POUR LE PILOTE — CÔTÉ SERVEUR (ArenaServer.server.lua), facultatif : sans ça, la glissade ne se voit que chez soi.

1) Dans la table « local R = { ... } » des remotes (vers la ligne 334, à côté de « Glisse = remote("Glisse"), ») :

	GlisseLobby = remote("GlisseLobby"), -- (LOBBY v3) glissade « pingouin » du lobby : les autres clients la dessinent

2) À côté du gestionnaire « R.Glisse.OnServerEvent » (vers la ligne 5871) :

	-- (LOBBY v3) glissade du lobby : attribut « GlisseLobby » ("glisse" / "bonk" / nil) sur le perso, au lobby seulement
	local compteGlisseLobby = {}
	R.GlisseLobby.OnServerEvent:Connect(function(joueur, valeur)
		local s = math.floor(os.clock())
		local c = compteGlisseLobby[joueur]
		if not c or c.s ~= s then
			c = { s = s, n = 0 }
			compteGlisseLobby[joueur] = c
		end
		c.n += 1
		if c.n > 12 and valeur ~= nil then return end -- (12 messages par seconde au plus ; « fini » passe toujours)
		local perso = joueur.Character
		if not perso then return end
		local hum = perso:FindFirstChildOfClass("Humanoid")
		local v = nil
		if (valeur == "glisse" or valeur == "bonk") and hum and hum.Health > 0 and not joueur:GetAttribute("EnArene") then
			v = valeur
		end
		if perso:GetAttribute("GlisseLobby") ~= v then perso:SetAttribute("GlisseLobby", v) end
	end)
	Players.PlayerRemoving:Connect(function(joueur) compteGlisseLobby[joueur] = nil end)
]]
