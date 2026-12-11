--[[
	SIX SHOTS — FINISHER DU COUTEAU (le même pour TOUS les couteaux) : RAGDOLL FIGÉ PUIS COUPE HORIZONTALE.
	ModuleScript « FinisherCouteau » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers (nom "Couteau") :
	M.demarrer(...) renvoie un effet { t0, vitesse, maj, fin, dossier, modele } que la boucle de Finishers fait avancer
	chaque image, puis détruit. Tout est LOCAL et purement visuel : aucun contrôle bloqué. Le vrai corps (figé et
	fantôme côté serveur) est caché tout de suite et remplacé par une COPIE qu'on pose nous-mêmes.

	Demande du user (2026-12-09) : « l'adversaire passe en ragdoll et adopte une pose naturelle, son mouvement est
	brièvement figé, le joueur réalise une coupe horizontale, une séparation visuelle nette accompagne le mouvement de
	la lame, puis une transition fluide et un retour rapide au gameplay » ; « stylisé, propre et non graphique ».

	DÉROULÉ (1,7 s) :
	  0.00  RAGDOLL : le corps part mou en arrière (loin du tueur) : il bascule, plie les genoux, la tête part en
	        arrière, les bras s'ouvrent ; le mouvement freine...
	  0.30  ... et se FIGE (il dérive encore à peine : un « arrêt sur image »), teinté de blanc bleuté.
	        Chez le tueur, la coupe horizontale part à ce moment (ArenaJeu, GESTES.coupFinisher).
	  0.44-0.54  la LAME passe : un trait de lumière horizontal traverse le corps à la taille, de la gauche vers la
	        droite du tueur (sa lame passe le milieu de son écran à 0,50 s)
	  0.50  COUPE : éclair blanc, étincelles le long du trait
	  0.56  SÉPARATION : le haut glisse le long de la coupe (vers la droite du tueur) et penche, le bas fléchit ;
	        les deux faces de la coupe sont de la LUMIÈRE (aucun sang, aucun détail : un effet de lame lumineuse)
	  0.90-1.55  les deux moitiés se DISSOLVENT en éclats de lumière qui montent (le haut d'abord)
	  1.70  fin
	Squelette R15 posé par cinématique directe : chaque pièce suit son parent autour du pivot de son Motor6D, toutes
	les pièces ancrées et déplacées en un seul BulkMoveTo par image (pas de physique : la même pose chez tous).
	Son : un seul fichier calé sur ces moments (audio/couteau_baril_sons.py : finisher_couteau), pas spatialisé (comme
	le finisher du Water Gun) : plein pour le tueur, plus bas avec la distance pour les autres.
]]
local M = {}

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

-- moments (s) : les mêmes que dans audio/couteau_baril_sons.py (finisher_couteau) et que GESTES.coupFinisher
local C = {
	RAGDOLL = 0.30, LAME = { 0.44, 0.54 }, COUPE = 0.50, SEPARE = 0.56, DISSOUT = { 0.90, 1.55 }, FIN = 1.7,
	CHUTE = 0.45, -- (studs) le corps s'affaisse en pliant les genoux
	SON = "rbxassetid://116859565136540",
	LUEUR = Color3.fromRGB(200, 238, 255),
	BLANC = Color3.new(1, 1, 1),
}
M.C = C
M.CACHE = 0.5 -- (Finishers : si l'effet n'est pas joué, le corps disparaît à ce moment)

-- pose « ragdoll » (radians) dans le repère de chaque articulation R15 (X à droite, Y en haut, Z en arrière) :
-- rx > 0 = vers l'avant pour un membre qui pend (bras, cuisse), vers l'arrière pour le torse et la tête ;
-- rx < 0 au genou = la jambe se plie ; rz = bras qui s'écarte du corps
-- (2026-12-09, vu en jeu : la 1re pose, deux fois plus petite, se lisait de face comme un corps encore debout ; celle-ci
-- se lit tout de suite : tête et buste partis en arrière, un peu tournés, bras jetés sur les côtés, genoux qui lâchent)
local POSE = {
	Waist = { 0.28, 0.12, 0.06 }, Neck = { 0.42, -0.15, 0.08 },
	RightShoulder = { 0.45, 0, 0.95 }, LeftShoulder = { 0.3, 0, -1.0 },
	RightElbow = { 0.7, 0, 0 }, LeftElbow = { 0.6, 0, 0 },
	RightWrist = { 0.3, 0, 0 }, LeftWrist = { 0.3, 0, 0 },
	RightHip = { 0.35, 0, 0.08 }, LeftHip = { 0.22, 0, -0.1 },
	RightKnee = { -0.75, 0, 0 }, LeftKnee = { -0.55, 0, 0 },
	RightAnkle = { 0.3, 0, 0 }, LeftAnkle = { 0.25, 0, 0 },
}
-- après la séparation, le bas fléchit encore
local AFFAISSE = { RightKnee = { -0.4, 0, 0 }, LeftKnee = { -0.45, 0, 0 }, RightHip = { 0.25, 0, 0 }, LeftHip = { 0.3, 0, 0 } }

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end

local function piece(taille, cf, couleur, parent)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = couleur
	p.Size = taille
	p.CFrame = cf
	p.Transparency = 1
	p.Parent = parent
	return p
end

local function emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end

local dossierSons = Instance.new("Folder")
dossierSons.Name = "FinisherCouteauSons"
dossierSons.Parent = SoundService
local modeleSon = Instance.new("Sound")
modeleSon.SoundId = C.SON
modeleSon.Volume = 0
modeleSon.Parent = dossierSons
task.spawn(function()
	pcall(function() ContentProvider:PreloadAsync({ modeleSon }) end)
end)

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

local function cacherCorps(modele)
	if not modele then return end
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") or d:IsA("Decal") then
			d.Transparency = 1
			if d:IsA("BasePart") then d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
		elseif d:IsA("BillboardGui") then
			d.Enabled = false
		end
	end
end

-- copie du corps, propre : pas de scripts, d'animations, de sons, de noms au-dessus de la tête ni d'arme
local A_RETIRER = {
	"LuaSourceContainer", "Animator", "AnimationController", "Sound", "BillboardGui", "Highlight", "ParticleEmitter",
	"Trail", "Beam", "Tool", "ForceField", "BodyMover", "Constraint", "Light", "Fire", "Smoke", "Sparkles",
}
local function copieCorps(modele)
	local avant = modele.Archivable
	modele.Archivable = true
	local ok, copie = pcall(function() return modele:Clone() end)
	modele.Archivable = avant
	if not ok or not copie then return nil end
	for _, d in ipairs(copie:GetDescendants()) do
		for _, classe in ipairs(A_RETIRER) do
			if d:IsA(classe) then d:Destroy() break end
		end
	end
	local hum = copie:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.BreakJointsOnDeath = false -- (un Humanoid mort qui entre dans le jeu casserait ses articulations)
	end
	for _, d in ipairs(copie:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
		end
	end
	copie.Name = "CorpsFinisherCouteau"
	return copie
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function maj(f, t, dt)
	-- son (de secours : pas encore chargé au démarrage) ; pas de son à nous si le style joue le sien (son = false)
	if not f.sonParti and not f.sansSon and modeleSon.IsLoaded then
		f.sonParti = true
		if t < 0.25 then
			local s = modeleSon:Clone()
			s.Volume = 1.4 * f.volume
			s.PlaybackSpeed = f.vitesse
			s.TimePosition = t
			s.Parent = SoundService
			s:Play()
			Debris:AddItem(s, C.FIN / f.vitesse + 1)
		end
	end

	-- pose : ragdoll qui freine puis se fige (dérive très lente), le bas qui fléchit et le haut qui glisse après la coupe
	local pr = 0.92 * out3(seg(t, 0, C.RAGDOLL)) + 0.08 * seg(t, C.RAGDOLL, 0.95)
	local af = out3(seg(t, C.SEPARE, C.SEPARE + 0.45))
	local gl = out3(seg(t, C.SEPARE, C.SEPARE + 0.40))
	local racine = CFrame.new(f.pied) * CFrame.fromAxisAngle(f.axeBascule, f.bascule * pr + 0.05 * af) * CFrame.new(-f.pied)
		+ Vector3.new(0, -(C.CHUTE * pr + 0.3 * af), 0)
	local parts, cfs = f.parts, f.cfs
	table.clear(parts)
	table.clear(cfs)
	for _, e in ipairs(f.ordre) do
		local w
		if not e.parent then
			w = racine * e.w0
		else
			local pw = e.parent.w
			if e.C0 then
				local a, b = POSE[e.nom], AFFAISSE[e.nom]
				local rx, ry, rz = 0, 0, 0
				if a then rx, ry, rz = a[1] * pr * e.var, a[2] * pr, a[3] * pr * e.var end
				if b then rx += b[1] * af; ry += b[2] * af; rz += b[3] * af end
				w = pw * e.C0 * CFrame.Angles(rx, ry, rz) * e.C0inv * e.rel
				if e.coupe and gl > 0 then
					-- le haut glisse le long de la coupe (vers la droite du tueur), descend un peu et penche
					local piv = (pw * e.C0).Position
					w = CFrame.new(piv + f.droite * (f.glisse * gl) + Vector3.new(0, -0.3 * gl, 0))
						* CFrame.fromAxisAngle(f.dir, -0.34 * gl) * CFrame.new(-piv) * w
				end
			else
				w = pw * e.rel
			end
		end
		e.w = w
		table.insert(parts, e.p)
		table.insert(cfs, w)
	end

	-- faces de la coupe (lumière) : collées à la taille, sur chaque moitié
	if f.faceHaut and t >= C.SEPARE - 0.02 then
		local k = 1 - seg(t, C.DISSOUT[1], C.DISSOUT[1] + 0.35)
		f.faceHaut.Transparency = 1 - 0.95 * k
		f.faceBas.Transparency = 1 - 0.95 * (1 - seg(t, C.DISSOUT[1] + 0.1, C.DISSOUT[1] + 0.5))
		table.insert(parts, f.faceHaut)
		table.insert(cfs, f.haut.w * f.relFaceHaut)
		table.insert(parts, f.faceBas)
		table.insert(cfs, f.bas.w * f.relFaceBas)
	end

	-- le trait de la lame : il pousse de la gauche vers la droite du tueur, puis s'affine et s'efface
	if t >= C.LAME[1] then
		local u = out3(seg(t, C.LAME[1], C.LAME[2]))
		local apres = seg(t, C.LAME[2], C.LAME[2] + 0.28)
		local L = f.longueurTrait
		local debut = f.pointCoupe - f.droite * (L / 2)
		local centre = debut + f.droite * (L * u / 2)
		local epaisseur = 0.07 * (1 - 0.8 * apres)
		f.trait.Size = Vector3.new(math.max(0.05, L * u), epaisseur, epaisseur)
		f.trait.Transparency = apres
		f.halo.Size = Vector3.new(math.max(0.05, L * u), epaisseur * 4, epaisseur * 4)
		f.halo.Transparency = 0.7 + 0.3 * apres
		local cf = CFrame.fromMatrix(centre, f.droite, Vector3.yAxis)
		table.insert(parts, f.trait)
		table.insert(cfs, cf)
		table.insert(parts, f.halo)
		table.insert(cfs, cf)
	end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)

	-- la coupe : éclair + étincelles le long du trait (une seule fois)
	if not f.coupeFaite and t >= C.COUPE then
		f.coupeFaite = true
		f.lumiere.Parent.CFrame = CFrame.new(f.pointCoupe)
		if f.etincelles then
			f.etincelles.Parent.CFrame = CFrame.fromMatrix(f.pointCoupe, f.droite, Vector3.yAxis)
			f.etincelles:Emit(f.lod >= 0.8 and 26 or 12)
		end
	end
	-- (2026-12-09, vu en jeu : à 5 l'éclair teintait tout le sol en cyan)
	f.lumiere.Brightness = 2.5 * seg(t, C.COUPE - 0.03, C.COUPE) * (1 - out3(seg(t, C.COUPE, C.COUPE + 0.4)))

	-- teinte : blanc bleuté pendant l'arrêt sur image, puis tout blanc quand ça se dissout
	local fige = seg(t, C.RAGDOLL - 0.05, C.RAGDOLL + 0.12)
	local dissout = seg(t, C.DISSOUT[1] - 0.1, C.DISSOUT[1] + 0.3)
	f.contour.FillTransparency = 1 - 0.2 * fige - 0.45 * dissout
	f.contour.OutlineTransparency = 1 - 0.6 * fige

	-- dissolution : chaque pièce s'efface (le haut d'abord), des éclats de lumière montent
	if t >= C.DISSOUT[1] then
		if not f.eclatsPartis and f.eclats then
			f.eclatsPartis = true
			for _, em in ipairs(f.eclats) do em.Enabled = true end
		end
		for _, e in ipairs(f.ordre) do
			local k = seg(t, C.DISSOUT[1] + e.retard, C.DISSOUT[1] + e.retard + 0.45)
			e.p.Transparency = e.transp0 + (1 - e.transp0) * k
			for _, d in ipairs(e.decals) do d.Transparency = k end
		end
		if f.eclats and t >= C.DISSOUT[2] - 0.15 then
			for _, em in ipairs(f.eclats) do em.Enabled = false end
		end
	end

	-- (2026-12-11) effets en plus d'un style (couteau Hollyquill : FinisherHollyquill.demarrerCouteau)
	if f.style and f.style.maj then f.style.maj(f, t, dt) end
end

---------------------------------------------------------------------------
-- DÉPART
---------------------------------------------------------------------------
-- modele = corps de la victime, posTueur = position du tueur, charge = nombre de finishers qui tournent déjà
-- style (2026-12-11, facultatif : un couteau de skin qui habille la même coupe) = { lueur = Color3 (faces, halo,
-- étincelles, voile), blanc = Color3 (trait de la lame), son = false (il joue le sien), fin = durée,
-- init = function(f) (ses pièces, une fois), maj = function(f, t, dt) (chaque image, après la coupe) }
function M.demarrer(modele, impact, posTueur, dossierParent, charge, style)
	if typeof(modele) ~= "Instance" then return nil end
	local st = type(style) == "table" and style or {}
	local LUEUR, BLANC = st.lueur or C.LUEUR, st.blanc or C.BLANC
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso")
	local bas = modele:FindFirstChild("LowerTorso") or torse
	if not torse or not bas then return nil end
	local copie = copieCorps(modele)
	if not copie then return nil end

	local cam = workspace.CurrentCamera
	local centre = torse.Position
	local distance = cam and (cam.CFrame.Position - centre).Magnitude or 0
	local hasard = Random.new(math.floor(centre.X * 13 + centre.Z * 7 + centre.Y * 3))
	local dir = typeof(posTueur) == "Vector3" and (centre - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	dir = dir.Magnitude > 0.01 and dir.Unit or Vector3.new(0, 0, -1)

	local f = {
		t0 = os.clock(), modele = modele, maj = maj, fin = C.FIN, parts = {}, cfs = {},
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		-- volume : plein pour le tueur (sa caméra est à côté de posTueur), puis baisse avec la distance pour les autres
		volume = volumeEffets() * ((typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8) and 1
			or math.clamp(1 - (distance - 25) / 250, 0.25, 0.85)),
		lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1),
		dir = dir,
		droite = dir:Cross(Vector3.yAxis).Unit, -- la droite du tueur (la lame va dans ce sens)
		axeBascule = Vector3.yAxis:Cross(dir).Unit, -- le corps bascule loin du tueur
		bascule = 0.36 + 0.08 * hasard:NextNumber(), -- (radians : 21 à 25°)
		-- (2026-12-09, vu en jeu : à ~1 stud la séparation se voyait à peine à 5 studs)
		glisse = 1.4 + 0.3 * hasard:NextNumber(),
		style = st, sansSon = st.son == false,
	}

	-- squelette : chaque Motor6D (dans la copie) relie une pièce à son parent ; la racine est le bas du torse
	local entree = {}
	local function nouvelle(p, parent)
		local e = { p = p, w0 = p.CFrame, parent = parent, var = 0.85 + 0.3 * hasard:NextNumber(), transp0 = p.Transparency, decals = {} }
		for _, d in ipairs(p:GetChildren()) do
			if d:IsA("Decal") then table.insert(e.decals, d) end
		end
		entree[p] = e
		return e
	end
	local copieBas = copie:FindFirstChild(bas.Name)
	if not copieBas then copie:Destroy() return nil end
	local racine = nouvelle(copieBas, nil)
	local ordre = { racine }
	local joints = {}
	for _, j in ipairs(copie:GetDescendants()) do
		if j:IsA("Motor6D") and j.Part0 and j.Part1 then
			table.insert(joints, { Part0 = j.Part0, Part1 = j.Part1, C0 = j.C0, C1 = j.C1, Name = j.Name })
		end
	end
	-- articulations déjà cassées à la mort (BreakJointsOnDeath) : on les retrouve par les points d'attache du squelette
	-- R15 (« WaistRigAttachment » dans le haut ET dans le bas du torse = la taille, etc.)
	if #joints < 3 then
		local parNom = {}
		for _, a in ipairs(copie:GetDescendants()) do
			if a:IsA("Attachment") and a.Parent:IsA("BasePart") and a.Name:sub(-13) == "RigAttachment" then
				parNom[a.Name] = parNom[a.Name] or {}
				table.insert(parNom[a.Name], a)
			end
		end
		for nom, l in pairs(parNom) do
			if #l == 2 then
				table.insert(joints, { Part0 = l[1].Parent, Part1 = l[2].Parent, C0 = l[1].CFrame, C1 = l[2].CFrame, Name = nom:sub(1, -14) })
			end
		end
	end
	local ajoute = true
	while ajoute do
		ajoute = false
		for _, j in ipairs(joints) do
			local p0, p1 = j.Part0, j.Part1
			-- (les joints peuvent aller dans les deux sens : on part toujours de la pièce déjà posée)
			local parentE, enfant, c0 = entree[p0], p1, j.C0
			if not parentE and entree[p1] and not entree[p0] then
				parentE, enfant, c0 = entree[p1], p0, j.C1
			end
			if parentE and not entree[enfant] and enfant.Name ~= "HumanoidRootPart" and enfant.Transparency < 0.95 then
				local e = nouvelle(enfant, parentE)
				e.nom = j.Name
				e.C0 = c0
				e.C0inv = c0:Inverse()
				e.rel = parentE.w0:Inverse() * enfant.CFrame
				table.insert(ordre, e)
				ajoute = true
			end
		end
	end
	-- le reste (accessoires, vêtements 3D...) suit la pièce du corps la plus proche
	for _, p in ipairs(copie:GetDescendants()) do
		if p:IsA("BasePart") and not entree[p] and p.Name ~= "HumanoidRootPart" and p.Transparency < 0.95 then
			local meilleur, dMin = nil, math.huge
			for _, e in ipairs(ordre) do
				local d = (e.p.Position - p.Position).Magnitude
				if d < dMin then meilleur, dMin = e, d end
			end
			if meilleur then
				local e = nouvelle(p, meilleur)
				e.rel = meilleur.w0:Inverse() * p.CFrame
				table.insert(ordre, e)
			end
		elseif p:IsA("BasePart") and not entree[p] then
			p.Transparency = 1
		end
	end
	-- (accessoires ajoutés après coup : il faut que chaque pièce soit posée APRÈS son parent -> on retrie)
	local profondeur = {}
	local function prof(e)
		if not e.parent then return 0 end
		if not profondeur[e] then profondeur[e] = prof(e.parent) + 1 end
		return profondeur[e]
	end
	table.sort(ordre, function(a, b) return prof(a) < prof(b) end)
	f.ordre = ordre

	-- moitiés : tout ce qui pend sous le haut du torse est « en haut » (il glisse, se dissout d'abord)
	local haut = entree[copie:FindFirstChild("UpperTorso") or false]
	if haut and haut.parent == racine and haut.C0 then
		haut.coupe = true
		f.haut, f.bas = haut, racine
	end
	for _, e in ipairs(ordre) do
		local x, estHaut = e, false
		while x do
			if x == haut then estHaut = true break end
			x = x.parent
		end
		e.retard = (estHaut and 0 or 0.12) + 0.08 * hasard:NextNumber()
	end

	f.dossier = Instance.new("Folder")
	f.dossier.Name = "FinisherCouteau"
	f.dossier.Parent = dossierParent or workspace
	copie.Parent = f.dossier
	cacherCorps(modele)

	-- point de la coupe : à la taille (pivot entre le haut et le bas du torse), un peu devant, côté tueur
	local pointTaille
	if f.haut then
		pointTaille = (racine.w0 * f.haut.C0).Position
	else
		pointTaille = torse.Position - Vector3.new(0, torse.Size.Y * 0.2, 0)
	end
	-- (la pose ragdoll à la coupe fait descendre la taille : on la vise là où elle sera)
	local pr = 0.92 + 0.08 * seg(C.COUPE, C.RAGDOLL, 0.95)
	local ySol = bas.Position.Y - bas.Size.Y / 2
	for _, e in ipairs(ordre) do ySol = math.min(ySol, e.p.Position.Y - e.p.Size.Y / 2) end
	f.pied = Vector3.new(centre.X, ySol, centre.Z)
	local racineCoupe = CFrame.new(f.pied) * CFrame.fromAxisAngle(f.axeBascule, f.bascule * pr) * CFrame.new(-f.pied) + Vector3.new(0, -C.CHUTE * pr, 0)
	f.pointCoupe = racineCoupe * pointTaille - dir * 0.35
	-- (le tueur fait passer SA lame à cette hauteur sur son écran : ArenaJeu, finisher du couteau ; attribut local, non
	-- répliqué, posé sur le vrai corps que le serveur a envoyé)
	pcall(function() modele:SetAttribute("CoupeCouteau", f.pointCoupe) end)
	local largeur = math.max(torse.Size.X, 2)
	f.longueurTrait = largeur + 3

	-- faces de la coupe (lumière), sur chaque moitié
	if f.haut then
		local j = f.haut
		local tailleFace = Vector3.new(j.p.Size.X * 0.94, 0.05, j.p.Size.Z * 0.9)
		f.faceHaut = piece(tailleFace, j.p.CFrame, LUEUR, f.dossier)
		f.faceBas = piece(Vector3.new(racine.p.Size.X * 0.94, 0.05, racine.p.Size.Z * 0.9), racine.p.CFrame, LUEUR, f.dossier)
		-- (dans le repère de chaque moitié : le pivot de la taille)
		f.relFaceBas = CFrame.new(j.C0.Position)
		f.relFaceHaut = j.rel:Inverse() * CFrame.new(j.C0.Position)
	end

	-- le trait de la lame + son halo
	f.trait = piece(Vector3.new(0.05, 0.07, 0.07), CFrame.new(f.pointCoupe), BLANC, f.dossier)
	f.halo = piece(Vector3.new(0.05, 0.28, 0.28), CFrame.new(f.pointCoupe), LUEUR, f.dossier)

	-- lumière + étincelles de la coupe
	local hote = piece(Vector3.one * 0.2, CFrame.new(f.pointCoupe), LUEUR, f.dossier)
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = LUEUR
	f.lumiere.Range = 10
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = hote
	if f.lod >= 0.5 then
		f.etincelles = emetteur(hote, {
			Color = ColorSequence.new(BLANC, LUEUR), LightEmission = 1,
			Lifetime = NumberRange.new(0.22, 0.45), Speed = NumberRange.new(7, 16), SpreadAngle = Vector2.new(25, 70),
			EmissionDirection = Enum.NormalId.Right, Drag = 3, Acceleration = Vector3.new(0, -20, 0),
			Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
		})
		hote.Size = Vector3.new(f.longueurTrait * 0.7, 0.1, 0.1)
		-- éclats de lumière qui montent pendant la dissolution (un émetteur par moitié)
		f.eclats = {}
		for _, e in ipairs({ f.haut, racine }) do
			if e then
				local em = emetteur(e.p, {
					Color = ColorSequence.new(BLANC, LUEUR), LightEmission = 1,
					Lifetime = NumberRange.new(0.35, 0.7), Speed = NumberRange.new(1.5, 4), SpreadAngle = Vector2.new(40, 40),
					EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 4, 0), Drag = 1,
					Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
					Rate = math.floor(55 * f.lod),
					Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0) }),
					Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) }),
				})
				table.insert(f.eclats, em)
			end
		end
	end

	-- teinte « arrêt sur image » (cachée derrière les murs, comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = copie
	hl.FillColor = LUEUR
	hl.OutlineColor = BLANC
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.contour = hl

	-- (2026-12-11) style : ses pièces à lui, sa durée
	if st.fin then f.fin = st.fin end
	if st.init then st.init(f) end

	-- son (2D, voir l'en-tête)
	if modeleSon.IsLoaded and not f.sansSon then
		f.sonParti = true
		local s = modeleSon:Clone()
		s.Volume = 1.4 * f.volume
		s.PlaybackSpeed = f.vitesse
		s.Parent = SoundService
		s:Play()
		Debris:AddItem(s, C.FIN / f.vitesse + 1)
	end
	maj(f, 0, 0)
	return f
end

return M
