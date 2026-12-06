--[[
	POSES ET EFFETS DES AUTRES PERSOS (joueurs et bots) — LocalScript dans StarterPlayerScripts.
	Tout est dessiné sur TON écran, à TA fréquence d'images : c'est fluide même si le réseau ne l'est pas.
	Rien ici ne change le jeu (hitbox, dégâts, vitesse) : c'est seulement visuel.

	1. GLISSADE (demande du user 2026-12-06 : « l'animation glissade vraiment belle à voir en tant qu'adversaire »)
	   Quand un perso glisse (attribut « Glisse » mis par le serveur), son corps prend une VRAIE pose de glissade
	   au lieu de l'ancienne anim « assis » : penché en arrière, jambe avant tendue talon au sol, jambe arrière
	   repliée sous lui, main gauche qui frôle le sol, arme tenue devant, tête droite. Il « tombe » dans la glissade
	   (petit coup de reins au départ) et tremble légèrement à cause du sol.
	   EFFETS : nuage de poussière au départ, poussière qui reste derrière lui (couleur du sol), petites étincelles
	   sous le talon, traînée de vitesse, et le son de glissade en 3D (tu l'entends arriver).
	2. JAMBES DANS LE SENS DE LA COURSE : quand un perso se décale sur le côté en regardant devant (strafe), son
	   bassin et ses jambes tournent vers là où il va, le haut du corps reste tourné vers là où il vise -> il ne
	   « court plus de face en avançant de côté ». Pareil pendant une glissade de côté.

	Technique : les articulations (AnimationConstraint, ou Motor6D sur les vieux persos) sont modifiées dans
	RunService.PreSimulation, juste après que l'Animator a écrit les animations de l'image (méthode de la doc Roblox).
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

-- POSE DE GLISSADE (radians). PENCHE = tout le corps penché en arrière ; DOS = le haut du dos encore un peu plus ;
-- ROULIS = penché du côté de la main qui frôle le sol (gauche) ; ELAN = petit coup de reins en plus au départ ;
-- VIBRATION = tremblement du sol ; ENTREE / SORTIE = vitesse du fondu vers la pose / retour à la course
-- (réglée le 2026-12-06 en regardant un bot figé en glissade, de profil et de 3/4)
local P = { PENCHE = 0.6, DOS = 0.2, ROULIS = 0.16, ELAN = 0.14, VIBRATION = 0.014, ENTREE = 16, SORTIE = 9 }
-- JAMBES dans le sens de la course : angle max (radians) en courant / en glissade, vitesse du suivi, vitesse mini
local JAMBES = { MAX_COURSE = 1.1, MAX_GLISSE = 1.2, SUIVI = 9, VITESSE_MIN = 4 }
-- au-delà de cette distance de la caméra, on ne s'occupe pas du perso (trop loin pour voir la différence)
local DISTANCE_MAX = 260

local SON_GLISSE = { id = "rbxassetid://9114658416", volume = 0.5, vitesse = 1.15 } -- même son que ta glissade

-- articulation -> partie qui la contient (rig R15)
local ARTICULATIONS = {
	Root = "LowerTorso", Waist = "UpperTorso", Neck = "Head",
	LeftHip = "LeftUpperLeg", LeftKnee = "LeftLowerLeg", LeftAnkle = "LeftFoot",
	RightHip = "RightUpperLeg", RightKnee = "RightLowerLeg", RightAnkle = "RightFoot",
	LeftShoulder = "LeftUpperArm", LeftElbow = "LeftLowerArm", LeftWrist = "LeftHand",
	RightShoulder = "RightUpperArm", RightElbow = "RightLowerArm",
}

-- La pose, articulation par articulation (repère de l'articulation : X = droite, Y = haut, Z = arrière).
-- Rotation X positive : une jambe ou un bras part VERS L'AVANT, le buste part EN ARRIÈRE ; genou plié = X négatif.
local function poseGlissade()
	local buste = P.PENCHE + P.DOS -- inclinaison totale du haut du corps
	return {
		Root = CFrame.Angles(P.PENCHE, 0, P.ROULIS),
		Waist = CFrame.Angles(P.DOS, 0, -P.ROULIS * 0.4), -- (recalculée à chaque image, voir majPerso)
		Neck = CFrame.Angles(-buste * 0.8, 0, -P.ROULIS * 0.6),          -- la tête reste droite, elle regarde devant
		-- jambe AVANT (droite) tendue, ~70° vers l'avant : le talon touche le sol
		RightHip = CFrame.Angles(1.2 - P.PENCHE, -0.1, 0.06),
		RightKnee = CFrame.Angles(-0.1, 0, 0),
		RightAnkle = CFrame.Angles(-0.35, 0, 0),
		-- jambe ARRIÈRE (gauche) COUCHÉE sous la jambe avant : cuisse vers l'avant, genou tourné vers l'extérieur,
		-- tibia replié à plat dessous (avec la cuisse droite, ça faisait « à genou » au lieu de « en glissade »)
		LeftHip = CFrame.Angles(1.0 - P.PENCHE, 0.35, -0.4),
		LeftKnee = CFrame.Angles(-2.3, 0, 0),
		LeftAnkle = CFrame.Angles(0.4, 0, 0),
		-- main GAUCHE qui traîne vers le sol, en arrière et sur le côté
		LeftShoulder = CFrame.Angles(-0.5 - buste, 0, -0.55),
		LeftElbow = CFrame.Angles(0.3, 0, 0),
		LeftWrist = CFrame.Angles(-0.35, 0, 0),
		-- bras DROIT (l'arme) tenu devant, à l'horizontale malgré le buste penché
		RightShoulder = CFrame.Angles(1.57 - buste, 0.12, 0),
		RightElbow = CFrame.Angles(0.15, 0, 0),
	}
end
local POSE = poseGlissade()

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

local function lisse(actuel, cible, vitesse, dt)
	return actuel + (cible - actuel) * (1 - math.exp(-vitesse * dt))
end
local function angleLisse(actuel, cible, vitesse, dt)
	local ecart = (cible - actuel + math.pi) % (2 * math.pi) - math.pi
	return actuel + ecart * (1 - math.exp(-vitesse * dt))
end

---------------------------------------------------------------------------
-- EFFETS DE GLISSADE (créés la 1re fois que le perso glisse, seulement sur ton écran)
---------------------------------------------------------------------------
local function creerEffets(e)
	local hrp = e.hrp
	local fx = {}
	-- point au SOL sous le perso (replacé à chaque image par un rayon vers le bas), orienté dans le sens de la glissade
	fx.sol = Instance.new("Attachment")
	fx.sol.Name = "PosesPersos_Sol"
	fx.sol.Parent = hrp
	fx.talon = Instance.new("Attachment")
	fx.talon.Name = "PosesPersos_Talon"
	fx.talon.Parent = hrp

	-- poussière qui reste derrière lui (elle ne suit pas le perso : ça dessine une traînée au sol)
	local p = Instance.new("ParticleEmitter")
	p.Name = "Poussiere"
	p.Texture = "rbxasset://textures/particles/smoke_main.dds"
	p.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.4, 1.9), NumberSequenceKeypoint.new(1, 3.1) })
	p.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.62), NumberSequenceKeypoint.new(0.2, 0.5), NumberSequenceKeypoint.new(1, 1) })
	p.Lifetime = NumberRange.new(0.55, 0.95)
	p.Rate = 65
	p.Speed = NumberRange.new(1.5, 4)
	p.SpreadAngle = Vector2.new(70, 70)
	p.EmissionDirection = Enum.NormalId.Top
	p.Drag = 3
	p.Acceleration = Vector3.new(0, 1.2, 0)
	p.Rotation = NumberRange.new(0, 360)
	p.RotSpeed = NumberRange.new(-50, 50)
	p.LightInfluence = 0.7
	p.Enabled = false
	p.Parent = fx.sol
	fx.poussiere = p

	-- nuage au DÉPART : une bouffée qui s'étale sur les côtés
	local b = Instance.new("ParticleEmitter")
	b.Name = "Bouffee"
	b.Texture = "rbxasset://textures/particles/smoke_main.dds"
	b.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 3.6) })
	b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) })
	b.Lifetime = NumberRange.new(0.45, 0.75)
	b.Speed = NumberRange.new(6, 11)
	b.SpreadAngle = Vector2.new(85, 20)
	b.EmissionDirection = Enum.NormalId.Top
	b.Drag = 6
	b.Rotation = NumberRange.new(0, 360)
	b.RotSpeed = NumberRange.new(-80, 80)
	b.LightInfluence = 0.7
	b.Rate = 0
	b.Enabled = false
	b.Parent = fx.sol
	fx.bouffee = b

	-- petites ÉTINCELLES sous le talon, projetées vers l'arrière
	local s = Instance.new("ParticleEmitter")
	s.Name = "Etincelles"
	s.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	s.Color = ColorSequence.new(Color3.fromRGB(255, 236, 170), Color3.fromRGB(255, 140, 45))
	s.LightEmission = 1
	s.LightInfluence = 0
	s.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0) })
	s.Transparency = NumberSequence.new(0.1)
	s.Lifetime = NumberRange.new(0.15, 0.32)
	s.Rate = 36
	s.Speed = NumberRange.new(9, 16)
	s.SpreadAngle = Vector2.new(22, 14)
	s.EmissionDirection = Enum.NormalId.Back
	s.Acceleration = Vector3.new(0, -45, 0)
	s.Drag = 1.5
	s.Enabled = false
	s.Parent = fx.talon
	fx.etincelles = s

	-- TRAÎNÉE de vitesse (léger flou de mouvement derrière le corps)
	local a0 = Instance.new("Attachment")
	a0.Name = "PosesPersos_Trainee0"
	a0.Position = Vector3.new(0, 0.7, 0.3)
	a0.Parent = hrp
	local a1 = Instance.new("Attachment")
	a1.Name = "PosesPersos_Trainee1"
	a1.Position = Vector3.new(0, -0.9, 0.3)
	a1.Parent = hrp
	local tr = Instance.new("Trail")
	tr.Name = "PosesPersos_Trainee"
	tr.Attachment0 = a0
	tr.Attachment1 = a1
	tr.Lifetime = 0.22
	tr.MinLength = 0.05
	tr.Color = ColorSequence.new(Color3.fromRGB(255, 255, 255))
	tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1) })
	tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.35) })
	tr.LightEmission = 0.35
	tr.LightInfluence = 0.5
	tr.Enabled = false
	tr.Parent = hrp
	fx.trainee = tr

	-- son de glissade en 3D (il suit le perso)
	local son = Instance.new("Sound")
	son.Name = "PosesPersos_Son"
	son.SoundId = SON_GLISSE.id
	son.PlaybackSpeed = SON_GLISSE.vitesse
	son.RollOffMode = Enum.RollOffMode.InverseTapered
	son.RollOffMinDistance = 8
	son.RollOffMaxDistance = 150
	son.Parent = hrp
	fx.son = son

	e.fx = fx
	return fx
end

local function placerSol(e, dir)
	local fx = e.fx
	local hrp = e.hrp
	local params = e.paramsSol
	if not params then
		params = RaycastParams.new()
		local cartes = workspace:FindFirstChild("ArenaCartes")
		if cartes then
			params.FilterType = Enum.RaycastFilterType.Include
			params.FilterDescendantsInstances = { cartes }
		else
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances = { e.modele }
		end
		e.paramsSol = params
	end
	local res = workspace:Raycast(hrp.Position, Vector3.new(0, -7, 0), params)
	local sol = res and res.Position or (hrp.Position - Vector3.new(0, 2.2, 0))
	local d = (dir and dir.Magnitude > 0.1) and dir.Unit or Vector3.new(hrp.CFrame.LookVector.X, 0, hrp.CFrame.LookVector.Z).Unit
	local base = sol + Vector3.new(0, 0.12, 0)
	fx.sol.WorldCFrame = CFrame.lookAt(base + d * 0.6, base + d * 1.6)
	fx.talon.WorldCFrame = CFrame.lookAt(base + d * 1.6, base + d * 2.6)
	return res
end

local function debutGlisse(e)
	local fx = e.fx or creerEffets(e)
	local res = placerSol(e, e.vLisse)
	-- poussière de la couleur du sol (éclaircie, un peu chaude)
	local couleur = Color3.fromRGB(205, 198, 186)
	if res and res.Instance and res.Instance:IsA("BasePart") then
		couleur = res.Instance.Color:Lerp(Color3.fromRGB(232, 224, 212), 0.6)
	end
	fx.poussiere.Color = ColorSequence.new(couleur)
	fx.bouffee.Color = ColorSequence.new(couleur)
	fx.bouffee:Emit(16)
	fx.poussiere.Enabled = true
	fx.etincelles.Enabled = true
	fx.trainee:Clear()
	fx.trainee.Enabled = true
	if fx.tween then fx.tween:Cancel() end
	fx.son.Volume = SON_GLISSE.volume * volumeEffets()
	fx.son.TimePosition = 0
	fx.son:Play()
end

local function finGlisse(e)
	local fx = e.fx
	if not fx then return end
	fx.poussiere.Enabled = false
	fx.etincelles.Enabled = false
	fx.trainee.Enabled = false
	if fx.son.IsPlaying then
		if fx.tween then fx.tween:Cancel() end
		fx.tween = TweenService:Create(fx.son, TweenInfo.new(0.25), { Volume = 0 })
		fx.tween:Play()
	end
end

---------------------------------------------------------------------------
-- SUIVI DES PERSOS
---------------------------------------------------------------------------
local persos = {} -- [modele] = état
local ignores = setmetatable({}, { __mode = "k" }) -- persos qui ont provoqué une erreur : on les laisse tranquilles

local function trouverArticulations(modele)
	local j = {}
	for nom, partie in pairs(ARTICULATIONS) do
		local p = modele:FindFirstChild(partie)
		local a = p and p:FindFirstChild(nom)
		if not a or not (a:IsA("AnimationConstraint") or a:IsA("Motor6D")) then return nil end
		j[nom] = a
	end
	return j
end

local function suivre(modele)
	if persos[modele] or ignores[modele] then return end
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local hrp = modele:FindFirstChild("HumanoidRootPart")
	if not hum or not hrp then return end
	local art = trouverArticulations(modele)
	if not art then return end -- pas un R15 (ou pas encore chargé) : on réessaiera
	persos[modele] = {
		modele = modele, hum = hum, hrp = hrp, art = art,
		a = 0, jYaw = 0, vLisse = Vector3.zero, vy = 0, pPrec = hrp.Position,
		glisse = false, debutGlisse = 0, ecrit = {}, base = {}, actif = false,
	}
end

-- remet les articulations comme l'Animator les a laissées et arrête de les toucher
local function relacher(e)
	if not e.actif then return end
	for nom, a in pairs(e.art) do
		if a.Parent and e.ecrit[nom] and a.Transform == e.ecrit[nom] and e.base[nom] then a.Transform = e.base[nom] end
	end
	e.ecrit = {}
	e.base = {}
	e.actif = false
end

local function oublier(modele)
	local e = persos[modele]
	if not e then return end
	relacher(e)
	if e.fx then
		finGlisse(e)
		for _, nom in ipairs({ "sol", "talon", "trainee", "son" }) do
			if e.fx[nom] then e.fx[nom]:Destroy() end
		end
		for _, n in ipairs({ "PosesPersos_Trainee0", "PosesPersos_Trainee1" }) do
			local a = e.hrp:FindFirstChild(n)
			if a then a:Destroy() end
		end
	end
	persos[modele] = nil
end

-- liste des persos à suivre (les autres joueurs + les bots), mise à jour 2 fois par seconde
task.spawn(function()
	while true do
		local vus = {}
		for _, j in ipairs(Players:GetPlayers()) do
			if j ~= joueur and j.Character then vus[j.Character] = true end
		end
		local bots = workspace:FindFirstChild("ArenaBots")
		if bots then
			for _, m in ipairs(bots:GetChildren()) do
				if m:IsA("Model") then vus[m] = true end
			end
		end
		for m in pairs(vus) do suivre(m) end
		for m, e in pairs(persos) do
			if not vus[m] or not m.Parent or not e.hrp.Parent then oublier(m) end
		end
		task.wait(0.5)
	end
end)

-- valeur de l'articulation laissée par l'Animator pour cette image (s'il ne l'a pas réécrite, par exemple un
-- perso lointain dont l'animation est ralentie, on reprend la dernière vraie valeur : pas d'effet qui s'empile)
local function lireBase(e, nom, a)
	local t = a.Transform
	local ecrit = e.ecrit[nom]
	if ecrit and t == ecrit and e.base[nom] then return e.base[nom] end
	e.base[nom] = t
	return t
end

local function majPerso(e, dt, camPos, t)
	local hrp, hum = e.hrp, e.hum
	local pos = hrp.Position
	-- vitesse LISSÉE à partir des positions affichées (ce que tu vois vraiment), sans les téléportations
	local dp = pos - e.pPrec
	e.pPrec = pos
	if dt > 0 and dp.Magnitude < 25 then
		local v = dp / dt
		e.vLisse = e.vLisse:Lerp(Vector3.new(v.X, 0, v.Z), 1 - math.exp(-10 * dt))
		e.vy = lisse(e.vy, v.Y, 10, dt)
	end
	local vivant = hum.Health > 0
	local loin = (pos - camPos).Magnitude > DISTANCE_MAX

	-- GLISSADE : début / fin
	local glisse = vivant and e.modele:GetAttribute("Glisse") == true
	if glisse ~= e.glisse then
		e.glisse = glisse
		if glisse then
			e.debutGlisse = t
			if not loin then debutGlisse(e) end
		else
			finGlisse(e)
		end
	end
	if glisse and e.fx then placerSol(e, e.vLisse) end

	if not vivant or loin then
		e.a = 0
		e.jYaw = 0
		relacher(e)
		return
	end

	e.a = lisse(e.a, glisse and 1 or 0, glisse and P.ENTREE or P.SORTIE, dt)
	if e.a < 0.002 then e.a = 0 end

	-- JAMBES dans le sens de la course : angle entre là où il regarde et là où il va (repère du perso)
	local cible = 0
	local vit = e.vLisse.Magnitude
	local auSol = math.abs(e.vy) < 4
	if vit > JAMBES.VITESSE_MIN and (auSol or glisse) then
		local loc = hrp.CFrame:VectorToObjectSpace(e.vLisse)
		local ang = math.atan2(-loc.X, -loc.Z) -- 0 = devant, -pi/2 = à droite, +pi/2 = à gauche
		if math.abs(ang) > 1.9 then -- il recule : les jambes restent vers l'avant (pas de demi-tour du bassin)
			ang = (ang + math.pi + math.pi) % (2 * math.pi) - math.pi
		end
		local max = glisse and JAMBES.MAX_GLISSE or JAMBES.MAX_COURSE
		cible = math.clamp(ang, -max, max) * math.clamp((vit - JAMBES.VITESSE_MIN) / 6, 0, 1)
	end
	e.jYaw = angleLisse(e.jYaw, cible, JAMBES.SUIVI, dt)
	if math.abs(e.jYaw) < 0.002 and cible == 0 then e.jYaw = 0 end

	if e.a == 0 and e.jYaw == 0 then
		relacher(e)
		return
	end
	e.actif = true

	local tourne = CFrame.Angles(0, e.jYaw, 0)
	local detourne = CFrame.Angles(0, -e.jYaw, 0)
	-- petit coup de reins au départ (il « tombe » dans la glissade) + léger tremblement du sol
	local tg = t - e.debutGlisse
	local elan = P.ELAN * math.sin(math.pi * math.clamp(tg / 0.28, 0, 1))
	local vib = P.VIBRATION * math.clamp(vit / 30, 0, 1)
	local secousse = CFrame.Angles(vib * math.sin(t * 47) + elan, 0, vib * math.sin(t * 39 + 1.3))
	-- bassin : tourné vers la glissade puis penché en arrière dans CE sens
	local poseBassin = tourne * POSE.Root * secousse
	-- haut du corps : TOUJOURS face à la visée, penché en arrière dans le repère du perso, quel que soit le sens de
	-- la glissade (sinon, en glissant de côté, le buste penchait de travers et le bras de l'arme partait vers le haut).
	-- La taille (Waist) défait la rotation du bassin puis applique cette orientation voulue.
	local poseHaut = poseBassin:Inverse() * CFrame.Angles(P.PENCHE + P.DOS + elan + vib * math.sin(t * 47), 0, P.ROULIS * 0.6)
	for nom, a in pairs(e.art) do
		if a.Parent then
			local base = lireBase(e, nom, a)
			local final = base
			if nom == "Root" then
				final = tourne * base
			elseif nom == "Waist" then
				final = detourne * base
			end
			local pose = e.a > 0 and POSE[nom]
			if pose then
				if nom == "Root" then
					pose = poseBassin
				elseif nom == "Waist" then
					pose = poseHaut
				end
				final = final:Lerp(pose, e.a)
			end
			a.Transform = final
			e.ecrit[nom] = a.Transform
		end
	end
end

RunService.PreSimulation:Connect(function(dt)
	local cam = workspace.CurrentCamera
	local camPos = cam and cam.CFrame.Position or Vector3.zero
	local t = os.clock()
	for m, e in pairs(persos) do
		if m.Parent and e.hrp.Parent then
			local ok, err = pcall(majPerso, e, dt, camPos, t)
			if not ok then
				warn("[SIX SHOTS] PosesPersos : " .. tostring(err))
				ignores[m] = true
				pcall(oublier, m)
			end
		end
	end
end)
