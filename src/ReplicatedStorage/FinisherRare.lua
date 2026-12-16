--[[
	SIX SHOTS — FINISHER « RARE » (Tier 3 Bleu — Impulsion Cinétique / Éclat d'Énergie, ~1,65 s).
	ModuleScript « FinisherRare » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers (nom "Rare").
	Chaque skin Rare (Valkyrie, Tempest, Phantom, Inferno, Chronos, Ronin, Pulse, Eclipse) teinte automatiquement
	l'effet avec sa couleur signature (attribut « AccentRGX » de l'outil -> paramètre `couleur`).

	DÉROULÉ (~1,65 s — net, nerveux, nettement au-dessus de FinisherRagdoll, calibré sous Épique / Légendaire / Mythique) :
	  0.00 s  IMPACT : anneau de choc à l'impact, contour lumineux (Highlight Occluded) + flash blanc bref
	  0.06 s  IMPULSION (0,36 s) : anneau d'énergie horizontal qui balaie la cible de bas en haut, léger soulèvement
	          cinétique (+0,32 stud) et tension énergétique
	  0.42 s  ÉCLATEMENT : le corps se dissout en ~28 éclats géométriques lumineux (néon + verre teinté) projetés dans
	          le sens du tir, flash sphérique, onde au sol et gerbe d'étincelles montantes + accord cristallin
	  1.65 s  fin propre, dossier détruit par Finishers.
]]
local M = {}

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer
local BLANC = Color3.new(1, 1, 1)
local ACCENT_DEFAUT = Color3.fromRGB(64, 214, 255)
local VERTICAL = CFrame.Angles(0, 0, math.pi / 2)

local C = {
	SCAN_DEBUT = 0.06,
	ECLAT = 0.42,
	FIN = 1.65,
	SOULEVE = 0.32,
	MAX_ECLATS = 28,
}
M.CACHE = C.ECLAT

local ID = {
	WHOOSH = "rbxassetid://9125517884",
	TIC = "rbxassetid://99779642647996",
	CLUNK = "rbxassetid://9125626478",
	VERRE = "rbxassetid://9114604477",
	CARILLON = "rbxassetid://97831431233822",
}

local dossierSons = SoundService:FindFirstChild("FinisherRareSons")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "FinisherRareSons"
	dossierSons.Parent = SoundService
end
local modelesSons = {}
local function modeleSon(id)
	local m = modelesSons[id]
	if not (m and m.Parent) then
		m = Instance.new("Sound")
		m.SoundId = id
		m.Volume = 0
		m.Parent = dossierSons
		modelesSons[id] = m
	end
	return m
end
task.spawn(function()
	local liste = {}
	for _, id in pairs(ID) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)

local function seg(x, a, b) return math.clamp((x - a) / (b - a), 0, 1) end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function hasard(a, b) return a + math.random() * (b - a) end
local function dirHasard()
	local z = hasard(-1, 1)
	local a = hasard(0, math.pi * 2)
	local r = math.sqrt(math.max(0, 1 - z * z))
	return Vector3.new(r * math.cos(a), z, r * math.sin(a))
end

local function volumeEffets()
	local brut = joueur and joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

local function attenDistance(centre, estTueur)
	if estTueur then return 0.78 end
	local cam = workspace.CurrentCamera
	if not cam then return 0.6 end
	local d = (cam.CFrame.Position - centre).Magnitude
	return math.clamp(1 - d / 160, 0.08, 0.92)
end

local function jouerSon(id, vol, vit, debut, duree)
	if vol <= 0.005 then return end
	local s = modeleSon(id):Clone()
	s.Volume = vol
	s.PlaybackSpeed = vit or 1
	s.Parent = SoundService
	if debut then s.TimePosition = debut end
	s:Play()
	Debris:AddItem(s, math.max(0.35, duree or 1.2))
end

local function nouvellePiece(classe, taille, cf, couleur, matiere, parent)
	local p = Instance.new(classe)
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = matiere
	p.Parent = parent
	return p
end

local function cacherCorps(modele)
	if not modele then return end
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") or d:IsA("Decal") then
			d.Transparency = 1
			if d:IsA("BasePart") then
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
			end
		elseif d:IsA("BillboardGui") then
			d.Enabled = false
		end
	end
end

local function torseDe(modele)
	return modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso") or modele:FindFirstChild("HumanoidRootPart")
end

local function eclater(f, t)
	f.eclate = true
	local acc, clair = f.acc, f.clair

	-- Sons du climax (coup sec + éclat cristallin + harmonique Rare)
	local v = f.volAudible
	jouerSon(ID.CLUNK, 0.28 * v, 1.15, nil, 0.7)
	jouerSon(ID.VERRE, 0.24 * v, 1.35, 0.04, 0.65)
	jouerSon(ID.CARILLON, 0.20 * v, 1.26, nil, 1.1)
	jouerSon(ID.CARILLON, 0.14 * v, 1.88, nil, 1.0)

	-- Génère ~28 éclats géométriques lumineux à partir des pièces du corps
	local nPieces = math.max(1, #f.pieces)
	local parPiece = math.max(1, math.floor(C.MAX_ECLATS / nPieces + 0.5))
	for _, e in ipairs(f.pieces) do
		if #f.eclats >= C.MAX_ECLATS then break end
		local S = e.p.Size
		for _ = 1, parPiece do
			if #f.eclats >= C.MAX_ECLATS then break end
			local pos = e.p.CFrame * Vector3.new(hasard(-0.4, 0.4) * S.X, hasard(-0.4, 0.4) * S.Y, hasard(-0.4, 0.4) * S.Z)
			local estNeon = math.random() < 0.65
			local taille = Vector3.new(hasard(0.10, 0.22), hasard(0.18, 0.42), hasard(0.22, 0.48))
			local p = nouvellePiece("WedgePart", taille, CFrame.new(pos),
				estNeon and (math.random() < 0.22 and BLANC or acc) or clair,
				estNeon and Enum.Material.Neon or Enum.Material.Glass, f.dossier)
			p.Transparency = estNeon and 0.05 or 0.2
			local plat = (pos - f.centre) * Vector3.new(1, 0, 1)
			local dir = plat.Magnitude > 0.05 and plat.Unit or dirHasard()
			local tang = Vector3.new(-dir.Z, 0, dir.X) * f.sens
			table.insert(f.eclats, {
				p = p, pos = pos, taille = taille, t0 = t, vie = hasard(0.68, 1.08),
				v = dir * hasard(6, 13) + tang * hasard(2.5, 5.5) + f.dirBalle * hasard(2, 6) + Vector3.new(0, hasard(3, 9), 0),
				axe = dirHasard(), w = hasard(6, 14),
				rot = CFrame.fromOrientation(hasard(0, 6.28), hasard(0, 6.28), hasard(0, 6.28)),
			})
		end
	end

	-- Cache le corps + détruit le Highlight et l'anneau de scan
	cacherCorps(f.modele)
	if f.contour then f.contour:Destroy(); f.contour = nil end
	if f.scan then f.scan:Destroy(); f.scan = nil end

	-- Flash sphérique central + onde d'énergie au sol
	f.boule = nouvellePiece("Part", Vector3.one * 0.6, CFrame.new(f.centre + Vector3.new(0, C.SOULEVE, 0)), clair, Enum.Material.Neon, f.dossier)
	f.boule.Shape = Enum.PartType.Ball
	f.boule.Transparency = 0.30

	f.ondeSol = nouvellePiece("Part", Vector3.new(0.08, 1.0, 1.0),
		CFrame.new(f.centre.X, f.solY, f.centre.Z) * VERTICAL, acc, Enum.Material.Neon, f.dossier)
	f.ondeSol.Shape = Enum.PartType.Cylinder
	f.ondeSol.Transparency = 0.15

	if f.etincelles then f.etincelles:Emit(32) end
	if f.braises then f.braises:Emit(20) end
end

local function majRare(f, t, dt)
	local acc, clair = f.acc, f.clair

	-- Anneau de choc d'impact (0.00 -> 0.24 s)
	if f.anneauImpact then
		local u = seg(t, 0, 0.24)
		if u >= 1 then
			f.anneauImpact:Destroy()
			f.anneauImpact = nil
		else
			local d = 0.5 + 3.4 * out3(u)
			f.anneauImpact.Size = Vector3.new(0.08, d, d)
			f.anneauImpact.Transparency = 0.15 + 0.85 * u
		end
	end

	if not f.eclate then
		-- Phase 1 : impulsion énergétique + balayage vertical + léger soulèvement
		local uScan = io3(seg(t, C.SCAN_DEBUT, C.ECLAT))
		local leve = C.SOULEVE * io3(seg(t, C.SCAN_DEBUT, C.ECLAT))
		local amp = 0.032 * uScan * uScan
		local decal = Vector3.new(hasard(-amp, amp), leve, hasard(-amp, amp))

		local hScan = f.bas + (f.haut - f.bas) * uScan + leve
		if f.scan then
			f.scan.CFrame = CFrame.new(f.centre.X, hScan, f.centre.Z) * VERTICAL
			local vis = seg(t, C.SCAN_DEBUT, C.SCAN_DEBUT + 0.06)
			local d = 3.2 + 0.5 * math.sin(uScan * math.pi)
			f.scan.Size = Vector3.new(0.11, d, d)
			f.scan.Transparency = 1 - 0.72 * vis
		end

		if f.contour then
			local flashInit = 1 - seg(t, 0, 0.10)
			f.contour.FillColor = acc:Lerp(BLANC, math.max(flashInit, 0.45 * uScan))
			f.contour.OutlineColor = acc:Lerp(BLANC, 0.35 + 0.5 * uScan)
			f.contour.OutlineTransparency = 0.05
			f.contour.FillTransparency = math.clamp(0.32 + 0.28 * (1 - uScan) - 0.30 * flashInit, 0.10, 0.75)
		end

		local parts, cfs = {}, {}
		for _, e in ipairs(f.pieces) do
			if e.p and e.p:IsDescendantOf(workspace) then
				table.insert(parts, e.p)
				table.insert(cfs, e.cf0 + decal)
				if not e.teinte and (e.cf0.Position.Y + leve) <= hScan then
					e.teinte = true
					pcall(function()
						e.p.Material = Enum.Material.Neon
						e.p.Color = clair
						e.p.Transparency = 0.22
					end)
				end
			end
		end
		if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end

		if f.lumiere then
			f.lumiere.Brightness = 0.9 + 2.2 * uScan
		end
		if t >= C.ECLAT then
			eclater(f, t)
		end
		return
	end

	-- Phase 2 : éclatement + dissipation des éclats géométriques
	local tc = t - C.ECLAT
	if f.lumiere then
		f.lumiere.Brightness = 3.6 * (1 - out3(seg(tc, 0, 0.32)))
	end
	if f.boule then
		if tc > 0.22 then
			f.boule:Destroy()
			f.boule = nil
		else
			local u = out3(seg(tc, 0, 0.20))
			f.boule.Size = Vector3.one * (0.6 + 3.6 * u)
			f.boule.Transparency = 0.30 + 0.70 * seg(tc, 0.02, 0.22)
		end
	end
	if f.ondeSol then
		if tc > 0.62 then
			f.ondeSol:Destroy()
			f.ondeSol = nil
		else
			local u = out3(seg(tc, 0, 0.60))
			local d = 1.0 + 10.5 * u
			f.ondeSol.Size = Vector3.new(0.08, d, d)
			f.ondeSol.Transparency = 0.15 + 0.85 * seg(tc, 0.08, 0.62)
		end
	end

	local parts, cfs = {}, {}
	for i = #f.eclats, 1, -1 do
		local e = f.eclats[i]
		local u = (t - e.t0) / e.vie
		if u >= 1 then
			e.p:Destroy()
			table.remove(f.eclats, i)
		else
			e.v = e.v * math.exp(-dt * 2.4) + Vector3.new(0, -14 * dt, 0)
			e.pos += e.v * dt
			if e.pos.Y < f.solY + 0.08 then
				e.pos = Vector3.new(e.pos.X, f.solY + 0.08, e.pos.Z)
				e.v = Vector3.new(e.v.X * 0.55, math.abs(e.v.Y) * 0.35, e.v.Z * 0.55)
				e.w *= 0.6
			end
			e.rot = CFrame.fromAxisAngle(e.axe, e.w * dt) * e.rot
			local k = 1 - seg(u, 0.55, 1.0)
			if k < 1 then
				e.p.Size = e.taille * math.max(0.02, k)
				e.p.Transparency = math.clamp(0.1 + 0.9 * (1 - k), 0, 1)
			end
			table.insert(parts, e.p)
			table.insert(cfs, CFrame.new(e.pos) * e.rot)
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

function M.demarrer(modele, impact, posTueur, tete, couleur, tueur, serie, dossierEffets)
	local torse = torseDe(modele)
	if not torse then return nil end
	local centre = torse.Position
	local acc = typeof(couleur) == "Color3" and couleur or ACCENT_DEFAUT
	local clair = acc:Lerp(BLANC, 0.42)
	local estTueur = (tueur == joueur)
	local volAudible = volumeEffets() * attenDistance(centre, estTueur)

	local dossier = Instance.new("Folder")
	dossier.Name = "FinisherRare"
	dossier.Parent = dossierEffets

	local pieces = {}
	local bas, haut = centre.Y - 2.6, centre.Y + 2.4
	local minY, maxY = math.huge, -math.huge
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 and not d:FindFirstAncestorOfClass("Tool") then
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			minY = math.min(minY, d.Position.Y - d.Size.Y * 0.5)
			maxY = math.max(maxY, d.Position.Y + d.Size.Y * 0.5)
			table.insert(pieces, { p = d, cf0 = d.CFrame })
		end
	end
	if #pieces == 0 then
		dossier:Destroy()
		return nil
	end
	if minY < math.huge then bas, haut = minY, maxY end

	local dir = posTueur and (centre - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	local dirBalle = dir.Magnitude > 0.01 and dir.Unit or Vector3.zero

	-- Détection sol (pour l'onde lumineuse et le rebond des éclats)
	local rp = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		rp.FilterType = Enum.RaycastFilterType.Include
		rp.FilterDescendantsInstances = { cartes }
	else
		rp.FilterType = Enum.RaycastFilterType.Exclude
		rp.FilterDescendantsInstances = { dossierEffets, modele }
	end
	local sol = workspace:Raycast(centre, Vector3.new(0, -10, 0), rp)
	local solY = sol and (sol.Position.Y + 0.06) or (bas + 0.06)

	-- Contour lumineux occluded sur le personnage
	local contour = Instance.new("Highlight")
	contour.Adornee = modele
	contour.DepthMode = Enum.HighlightDepthMode.Occluded
	contour.OutlineColor = acc
	contour.FillColor = BLANC
	contour.OutlineTransparency = 0.05
	contour.FillTransparency = 0.15
	contour.Parent = dossier

	-- Anneau de choc à l'impact
	local posImp = (typeof(impact) == "Vector3" and (impact - centre).Magnitude < 5) and impact or centre
	local cfImp = posTueur and CFrame.lookAt(posImp, posTueur) * CFrame.Angles(0, math.pi / 2, 0) or CFrame.new(posImp) * VERTICAL
	local anneauImpact = nouvellePiece("Part", Vector3.new(0.08, 0.5, 0.5), cfImp, clair, Enum.Material.Neon, dossier)
	anneauImpact.Shape = Enum.PartType.Cylinder
	anneauImpact.Transparency = 0.15

	-- Anneau horizontal de balayage énergétique
	local scan = nouvellePiece("Part", Vector3.new(0.11, 3.2, 3.2), CFrame.new(centre.X, bas, centre.Z) * VERTICAL, acc, Enum.Material.Neon, dossier)
	scan.Shape = Enum.PartType.Cylinder
	scan.Transparency = 1

	-- Ancre de lumière + particules
	local ancre = nouvellePiece("Part", Vector3.new(1.8, 3.8, 1.8), CFrame.new(centre), acc, Enum.Material.SmoothPlastic, dossier)
	ancre.Transparency = 1
	local lumiere = Instance.new("PointLight")
	lumiere.Color = acc
	lumiere.Range = 10
	lumiere.Brightness = 1.2
	lumiere.Shadows = false
	lumiere.Parent = ancre

	local etincelles = Instance.new("ParticleEmitter")
	etincelles.Enabled = false
	etincelles.LightInfluence = 0
	etincelles.LightEmission = 1
	etincelles.Shape = Enum.ParticleEmitterShape.Sphere
	etincelles.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	etincelles.Color = ColorSequence.new(BLANC, acc)
	etincelles.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(1, 0) })
	etincelles.Lifetime = NumberRange.new(0.32, 0.72)
	etincelles.Speed = NumberRange.new(9, 19)
	etincelles.Drag = 4.5
	etincelles.Acceleration = Vector3.new(0, -8, 0)
	etincelles.Parent = ancre

	local braises = Instance.new("ParticleEmitter")
	braises.Enabled = false
	braises.LightInfluence = 0
	braises.LightEmission = 1
	braises.Shape = Enum.ParticleEmitterShape.Sphere
	braises.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	braises.Color = ColorSequence.new(acc, clair)
	braises.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.18), NumberSequenceKeypoint.new(1, 0) })
	braises.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05), NumberSequenceKeypoint.new(1, 1) })
	braises.Lifetime = NumberRange.new(0.65, 1.15)
	braises.Speed = NumberRange.new(2, 6)
	braises.Drag = 2.5
	braises.Acceleration = Vector3.new(0, 7, 0)
	braises.Parent = ancre

	-- Sons d'amorce (impulsion + balayage)
	jouerSon(ID.TIC, 0.20 * volAudible, 1.15, nil, 0.4)
	jouerSon(ID.WHOOSH, 0.18 * volAudible, 1.25, nil, 0.5)

	return {
		t0 = os.clock(),
		vitesse = math.clamp(tonumber(joueur and joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		fin = C.FIN,
		maj = majRare,
		dossier = dossier,
		modele = modele,
		pieces = pieces,
		eclats = {},
		centre = centre,
		bas = bas,
		haut = haut,
		solY = solY,
		dirBalle = dirBalle,
		acc = acc,
		clair = clair,
		sens = (math.random() < 0.5) and 1 or -1,
		volAudible = volAudible,
		contour = contour,
		anneauImpact = anneauImpact,
		scan = scan,
		lumiere = lumiere,
		etincelles = etincelles,
		braises = braises,
	}
end

return M
