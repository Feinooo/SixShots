--[[
	SIX SHOTS — FINISHERS ÉPIQUES v2 (10 mises en scène 100 % uniques, 1 par skin Épique).
	ModuleScript « FinisherEpic » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers
	quand le nom du finisher est « Epic_<Id> » (ou « Epic » en secours).

	Les 10 finishers (~2.25 s à 2.55 s, purement visuels/locaux, Occluded derrière les murs, zéro blocage joueur) :
	  1. Astral    — CELESTIAL ALIGNMENT : 3 anneaux d'astrolabe laiton + carte stellaire -> alignement d'éclipse & étoiles
	  2. Obsidian  — BASALT MONOLITH     : 6 colonnes hexagonales de basalte fissurées de magma -> éclatement roche & braises
	  3. Seraph    — RADIANT ASCENSION   : faisceau cathédrale doré + 2 ailes de plumes porcelaine/or -> envol de plumes
	  4. Specter   — PHANTOM VANISH      : 2 rémanences spectrales dédoublées -> dissolution horizontale en rubans d'ombre
	  5. Plasma    — ARC CONTAINMENT     : anneau électromagnétique cuivre/blanc + arcs éclairs -> décharge plasma ionisée
	  6. Kitsune   — SPIRIT FOXFIRE      : 5 feux-follets en hélice + talismans ofuda -> sceau masque kitsune & pétales
	  7. Kraken    — ABYSSAL GRASP       : tourbillon abyssal + 5 tentacules articulés -> traction sous-marine & écume
	  8. Titan     — SEISMIC DROP        : 4 balises chantier ambre + bélier hydraulique tombant du ciel -> onde sismique
	  9. Nova      — SUPERNOVA COLLAPSE  : étoile dense + aspiration silencieuse des rubans -> éclatement supernova prismatique
	 10. Frostwyrm — GLACIAL SHATTER     : congélation montante + 8 pics de glacier -> éclatement cristallin de glace
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer
local BLANC = Color3.new(1, 1, 1)
-- (2026-12-23) le coeur de l'éclat (ASTRAL, PLASMA, NOVA) est blanc sur le skin de base ; sur une couleur à 10 Robux il prend sa
-- teinte, sinon les quatre couleurs finissaient dans la même boule blanche
local VARIANTE = script:GetAttribute("Variante")
local function blancOu(c) return VARIANTE and c:Lerp(BLANC, 0.12) or BLANC end
local VERTICAL = CFrame.Angles(0, 0, math.pi / 2)

-- Sons sur mesure synthétisés (audio/epic_v2/E_<Id>_Finisher.wav) — remplis lors de l'upload Open Cloud.
-- Si une piste custom n'est pas encore prête, le secours calibré par skin (PSE sous licence) prend le relais.
local SONS_CUSTOM = {
	Astral = "rbxassetid://96333576135029",
	Obsidian = "rbxassetid://91373532159770",
	Seraph = "rbxassetid://125646772180675",
	Specter = "rbxassetid://72585824212942",
	Plasma = "rbxassetid://138104839111423",
	Kitsune = "rbxassetid://72733635478931",
	Kraken = "rbxassetid://120257480606103",
	Titan = "rbxassetid://111818485779111",
	Nova = "rbxassetid://136422060020366",
	Frostwyrm = "rbxassetid://140151535204582",
}
M.SONS_CUSTOM = SONS_CUSTOM

local PSE = {
	WHOOSH = "rbxassetid://9125517884",
	ESPRIT = "rbxassetid://9119467553",
	TIC = "rbxassetid://99779642647996",
	CLUNK = "rbxassetid://9125626478",
	VERRE = "rbxassetid://9114604477",
	CRISTAL = "rbxassetid://9125611419",
	CARILLON = "rbxassetid://97831431233822",
	CLAC = "rbxassetid://16480551554",
	CLIC = "rbxassetid://9116785204",
	PLOUF = "rbxassetid://9125703162",
	BULLES = "rbxassetid://9120310416",
}

-- Timings exacts (en s) : alignés au milliseconde sur audio/epic_v2/E_<Id>_Finisher.wav
local TIMINGS = {
	Astral    = { climax = 0.80, fin = 2.40 },
	Obsidian  = { climax = 0.90, fin = 2.45 },
	Seraph    = { climax = 0.85, fin = 2.50 },
	Specter   = { climax = 0.72, fin = 2.25 },
	Plasma    = { climax = 0.80, fin = 2.35 },
	Kitsune   = { climax = 0.85, fin = 2.50 },
	Kraken    = { climax = 0.92, fin = 2.55 },
	Titan     = { climax = 0.75, fin = 2.40 },
	Nova      = { climax = 0.85, fin = 2.45 },
	Frostwyrm = { climax = 0.92, fin = 2.50 },
}

M.CACHE = 0.85
function M.cleDe(nom)
	if type(nom) ~= "string" then return "Astral" end
	local k = string.match(nom, "^Epic_(.+)$")
	if k and TIMINGS[k] then return k end
	if TIMINGS[nom] then return nom end
	return "Astral"
end

function M.eclat(nom)
	local t = TIMINGS[M.cleDe(nom)]
	return t and t.climax or M.CACHE
end

---------------------------------------------------------------------------
-- CACHE & LECTURE AUDIO
---------------------------------------------------------------------------
local dossierSons = SoundService:FindFirstChild("FinisherEpicV2Sons")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "FinisherEpicV2Sons"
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
local function valideId(id) return type(id) == "string" and id ~= "" and id ~= "rbxassetid://0" end
task.spawn(function()
	local liste = {}
	for _, id in pairs(SONS_CUSTOM) do if valideId(id) then table.insert(liste, modeleSon(id)) end end
	for _, id in pairs(PSE) do table.insert(liste, modeleSon(id)) end
	if #liste > 0 then pcall(function() ContentProvider:PreloadAsync(liste) end) end
end)

local function volumeEffets()
	local brut = joueur and joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

local function attenDistance(centre, estTueur)
	if estTueur then return 0.90 end
	local cam = workspace.CurrentCamera
	if not cam then return 0.65 end
	local d = (cam.CFrame.Position - centre).Magnitude
	return math.clamp(1 - d / 180, 0.08, 0.94)
end

local function jouerSon(id, vol, vit, duree)
	if not valideId(id) or vol <= 0.005 then return end
	local s = modeleSon(id):Clone()
	s.Volume = vol
	s.PlaybackSpeed = vit or 1
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, math.max(0.4, (duree or 2.8) / math.max(0.3, vit or 1) + 0.3))
end

local SECOURS_SONS = {
	Astral = { { 0.00, PSE.CARILLON, 0.24, 1.35, 0.8 }, { 0.80, PSE.CARILLON, 0.34, 1.80, 1.4 }, { 0.80, PSE.VERRE, 0.18, 1.4, 0.7 } },
	Obsidian = { { 0.00, PSE.CLUNK, 0.38, 0.65, 0.8 }, { 0.90, PSE.CLUNK, 0.45, 0.52, 1.0 }, { 0.90, PSE.CLAC, 0.34, 0.75, 0.6 } },
	Seraph = { { 0.00, PSE.ESPRIT, 0.22, 1.30, 0.9 }, { 0.85, PSE.CARILLON, 0.32, 1.25, 1.5 }, { 0.85, PSE.CARILLON, 0.24, 1.88, 1.4 } },
	Specter = { { 0.00, PSE.WHOOSH, 0.28, 1.45, 0.6 }, { 0.72, PSE.WHOOSH, 0.34, 0.65, 0.9 }, { 0.72, PSE.CLIC, 0.22, 1.40, 0.3 } },
	Plasma = { { 0.00, PSE.TIC, 0.26, 1.30, 0.5 }, { 0.80, PSE.CLAC, 0.36, 1.40, 0.6 }, { 0.80, PSE.VERRE, 0.24, 1.65, 0.7 } },
	Kitsune = { { 0.00, PSE.WHOOSH, 0.24, 1.20, 0.7 }, { 0.85, PSE.CARILLON, 0.30, 1.60, 1.3 }, { 0.85, PSE.CLAC, 0.28, 1.30, 0.5 } },
	Kraken = { { 0.00, PSE.BULLES, 0.32, 0.85, 1.0 }, { 0.92, PSE.PLOUF, 0.44, 0.82, 1.1 }, { 0.92, PSE.CLUNK, 0.32, 0.62, 0.8 } },
	Titan = { { 0.00, PSE.CLIC, 0.28, 0.90, 0.4 }, { 0.50, PSE.WHOOSH, 0.34, 0.55, 0.5 }, { 0.75, PSE.CLUNK, 0.55, 0.48, 1.2 } },
	Nova = { { 0.00, PSE.ESPRIT, 0.24, 1.15, 0.7 }, { 0.85, PSE.CARILLON, 0.34, 1.50, 1.5 }, { 0.85, PSE.CLUNK, 0.30, 0.85, 0.8 } },
	Frostwyrm = { { 0.00, PSE.CRISTAL, 0.34, 1.12, 0.9 }, { 0.92, PSE.VERRE, 0.44, 1.15, 0.9 }, { 0.92, PSE.CARILLON, 0.26, 2.00, 1.1 } },
}

local function lancerAudio(f)
	local cid = SONS_CUSTOM[f.cle]
	local v = f.volAudible
	if valideId(cid) then
		local m = modeleSon(cid)
		if m.IsLoaded or m.TimeLength > 0.05 then
			jouerSon(cid, 1.05 * v, f.vitesse, f.fin + 0.4)
			f.audioCustom = true
			return
		end
		-- Tente quand même le custom (préchargé) + secours si non chargé
		jouerSon(cid, 1.05 * v, f.vitesse, f.fin + 0.4)
		f.audioCustom = true
		return
	end
	f.secours = SECOURS_SONS[f.cle] or SECOURS_SONS.Astral
	f.secoursIdx = 1
end

local function majAudioSecours(f, t)
	if f.audioCustom or not f.secours then return end
	while f.secours[f.secoursIdx] and t >= f.secours[f.secoursIdx][1] do
		local s = f.secours[f.secoursIdx]
		jouerSon(s[2], s[3] * f.volAudible, s[4], s[5])
		f.secoursIdx += 1
	end
end

---------------------------------------------------------------------------
-- OUTILS GÉOMÉTRIE & PARTICULES
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function in3(x) return x * x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.65 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function hasard(a, b) return a + math.random() * (b - a) end
local function dirHasard()
	local z = hasard(-1, 1)
	local a = hasard(0, math.pi * 2)
	local r = math.sqrt(math.max(0, 1 - z * z))
	return Vector3.new(r * math.cos(a), z, r * math.sin(a))
end

local function nouvellePiece(classe, taille, cf, couleur, matiere, parent, transp)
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
	if transp then p.Transparency = transp end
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

local function creerAnneau(dossier, nb, couleur, matiere, transp)
	local t = {}
	for i = 1, nb do
		t[i] = nouvellePiece("Part", Vector3.new(0.1, 0.1, 0.8), CFrame.new(), couleur, matiere, dossier, transp or 0)
	end
	return t
end

local function poserAnneau(segs, cfCentre, rayon, ep, hauteur, transp, parts, cfs)
	local n = #segs
	local chord = 2 * rayon * math.sin(math.pi / n) * 1.07
	for i = 1, n do
		local p = segs[i]
		if p and p.Parent then
			local a = (i - 1) * (math.pi * 2 / n)
			p.Size = Vector3.new(ep, hauteur or ep, chord)
			if transp ~= nil then p.Transparency = transp end
			table.insert(parts, p)
			table.insert(cfs, cfCentre * CFrame.Angles(0, a, 0) * CFrame.new(rayon, 0, 0))
		end
	end
end

local function detruireListe(liste)
	if not liste then return end
	for _, p in ipairs(liste) do
		if typeof(p) == "Instance" and p.Parent then p:Destroy() end
	end
end

local function emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end

local function majDebrisPhysiques(f, t, dt, gravite, drag, rebond)
	local parts, cfs = {}, {}
	for i = #f.debris, 1, -1 do
		local e = f.debris[i]
		local u = (t - e.t0) / e.vie
		if u >= 1 then
			if e.p and e.p.Parent then e.p:Destroy() end
			table.remove(f.debris, i)
		else
			if e.tourb then
				local rel = (e.pos - f.centre) * Vector3.new(1, 0, 1)
				local tang = rel.Magnitude > 0.08 and Vector3.new(-rel.Z, 0, rel.X).Unit * e.tourb or Vector3.zero
				e.v = e.v * math.exp(-dt * (drag or 2.0)) + tang * (6.0 * (1 - u) * dt) + Vector3.new(0, -(gravite or 16) * dt, 0)
			else
				e.v = e.v * math.exp(-dt * (drag or 1.4)) + Vector3.new(0, -(gravite or 32) * dt, 0)
			end
			if e.osc then
				e.pos += Vector3.new(math.sin(t * e.osc + e.ph) * e.oscAmp * dt, 0, math.cos(t * e.osc * 0.8 + e.ph) * e.oscAmp * dt)
			end
			e.pos += e.v * dt
			if rebond and e.pos.Y < f.solY + 0.08 then
				e.pos = Vector3.new(e.pos.X, f.solY + 0.08, e.pos.Z)
				e.v = Vector3.new(e.v.X * 0.6, math.abs(e.v.Y) * rebond, e.v.Z * 0.6)
				e.w *= 0.6
			end
			e.rot = CFrame.fromAxisAngle(e.axe, e.w * dt) * e.rot
			local k = 1 - seg(u, 0.62, 1.0)
			if k < 1 then
				e.p.Size = e.taille * math.max(0.02, k)
				e.p.Transparency = math.clamp((e.baseT or 0) + (1 - (e.baseT or 0)) * (1 - k), 0, 1)
			end
			table.insert(parts, e.p)
			table.insert(cfs, CFrame.new(e.pos) * e.rot)
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

---------------------------------------------------------------------------
-- 1) ASTRAL — CELESTIAL ALIGNMENT (3 anneaux d'astrolabe laiton + carte stellaire)
---------------------------------------------------------------------------
local HANDLERS = {}

HANDLERS.Astral = {
	init = function(f)
		local OR = Color3.fromRGB(232, 194, 102)
		local CYAN = Color3.fromRGB(110, 232, 255)
		local BLEU = Color3.fromRGB(54, 76, 146)
		f.col1, f.col2, f.col3 = OR, CYAN, BLEU
		f.carteSol = creerAnneau(f.dossier, 12, OR, Enum.Material.Metal, 0.1)
		f.ticks = {}
		for i = 1, 6 do
			f.ticks[i] = nouvellePiece("Part", Vector3.new(0.08, 0.04, 0.85), CFrame.new(), CYAN, Enum.Material.Neon, f.dossier, 0.2)
		end
		f.ann1 = creerAnneau(f.dossier, 12, OR, Enum.Material.Metal, 0.0)
		f.ann2 = creerAnneau(f.dossier, 10, OR, Enum.Material.Metal, 0.0)
		f.ann3 = creerAnneau(f.dossier, 10, CYAN, Enum.Material.Neon, 0.12)
		f.contour.OutlineColor = OR
		f.contour.FillColor = BLEU
		f.lumiere.Color = CYAN
		f.poussiere = emetteur(f.ancre, {
			Color = ColorSequence.new(OR, CYAN), LightEmission = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.6, 1.3), Speed = NumberRange.new(3, 10), Drag = 3,
			Acceleration = Vector3.new(0, 6, 0), Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		local parts, cfs = {}, {}
		-- Carte stellaire au sol
		local uSol = t < cl and out3(seg(t, 0, 0.35)) or (1 - seg(t, cl + 0.3, f.fin))
		if f.carteSol then
			local rSol = 0.8 + 3.0 * out3(seg(t, 0, 0.45))
			poserAnneau(f.carteSol, CFrame.new(f.centre.X, f.solY + 0.04, f.centre.Z) * CFrame.Angles(0, t * 0.7, 0), rSol, 0.08, 0.04, 1 - uSol * 0.9, parts, cfs)
			for i, tk in ipairs(f.ticks) do
				local a = (i - 1) * (math.pi / 3) + t * 0.7
				tk.Transparency = 1 - uSol * 0.85
				table.insert(parts, tk)
				table.insert(cfs, CFrame.new(f.centre.X, f.solY + 0.05, f.centre.Z) * CFrame.Angles(0, a, 0) * CFrame.new(rSol * 0.72, 0, 0))
			end
		end
		if not f.eclate then
			local u = io3(seg(t, 0.05, cl))
			local align = in3(seg(t, cl - 0.18, cl))
			local leve = 0.75 * u
			local cAct = f.centre + Vector3.new(0, leve, 0)
			local rA = (2.8 - 0.45 * align) * out3(seg(t, 0, 0.22))
			local cf1 = CFrame.new(cAct) * CFrame.Angles(math.rad(35 * (1 - align)), t * 2.8, math.rad(16 * (1 - align)))
			local cf2 = CFrame.new(cAct) * CFrame.Angles(math.rad(-42 * (1 - align)), -t * 3.4, math.rad(90 * align))
			local cf3 = CFrame.new(cAct) * CFrame.Angles(math.rad(68 * (1 - align) + 90 * align), t * 4.6, 0)
			poserAnneau(f.ann1, cf1, math.max(0.4, rA), 0.12, 0.14, 0.0, parts, cfs)
			poserAnneau(f.ann2, cf2, math.max(0.35, rA * 0.84), 0.10, 0.10, 0.0, parts, cfs)
			poserAnneau(f.ann3, cf3, math.max(0.30, rA * 0.68), 0.07, 0.07, 0.1, parts, cfs)
			for _, e in ipairs(f.pieces) do
				if e.p and e.p:IsDescendantOf(workspace) then
					table.insert(parts, e.p)
					table.insert(cfs, e.cf0 + Vector3.new(0, leve, 0))
				end
			end
			f.contour.FillTransparency = 0.65 - 0.45 * u
			f.contour.OutlineTransparency = 0.05
			f.lumiere.Brightness = 1.0 + 3.0 * u
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				detruireListe(f.ann1); f.ann1 = nil
				detruireListe(f.ann2); f.ann2 = nil
				detruireListe(f.ann3); f.ann3 = nil
				f.eclatStar = nouvellePiece("Part", Vector3.one * 0.6, CFrame.new(cAct), blancOu(f.col2), Enum.Material.Neon, f.dossier, 0.1)
				f.eclatStar.Shape = Enum.PartType.Ball
				f.poussiere:Emit(42)
				-- 28 étoiles dorées/cyan en spirale ascendante
				for i = 1, 28 do
					local estOr = (i % 2 == 0)
					local a = i * 0.65
					local p0 = cAct + Vector3.new(math.cos(a) * hasard(0.2, 1.4), hasard(-1.4, 1.4), math.sin(a) * hasard(0.2, 1.4))
					local sz = Vector3.new(0.14, 0.14, 0.36) * hasard(0.65, 1.25)
					local p = nouvellePiece("Part", sz, CFrame.new(p0), estOr and f.col1 or f.col2, Enum.Material.Neon, f.dossier, 0.05)
					table.insert(f.debris, {
						p = p, pos = p0, taille = sz, t0 = t, vie = hasard(1.0, 1.5),
						v = Vector3.new(math.cos(a) * hasard(3, 7), hasard(4, 9), math.sin(a) * hasard(3, 7)),
						axe = dirHasard(), w = hasard(5, 11), rot = CFrame.new(), tourb = 1,
					})
				end
			end
			return
		end
		if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
		local tc = t - cl
		f.lumiere.Brightness = 4.5 * (1 - out3(seg(tc, 0, 0.45)))
		if f.eclatStar then
			local u = seg(tc, 0, 0.30)
			if u >= 1 then f.eclatStar:Destroy(); f.eclatStar = nil
			else f.eclatStar.Size = Vector3.one * (0.6 + 3.8 * out3(u)); f.eclatStar.Transparency = 0.1 + 0.9 * u end
		end
		majDebrisPhysiques(f, t, dt, -3.5, 1.8, nil)
	end,
}

---------------------------------------------------------------------------
-- 2) OBSIDIAN — BASALT MONOLITH (6 colonnes basalte volcanique fissurées -> éclatement)
---------------------------------------------------------------------------
HANDLERS.Obsidian = {
	init = function(f)
		local BASALTE = Color3.fromRGB(48, 44, 52)
		local LAVE = Color3.fromRGB(255, 94, 24)
		local BRONZE = Color3.fromRGB(184, 108, 66)
		f.col1, f.col2, f.col3 = BASALTE, LAVE, BRONZE
		f.colonnes = {}
		f.fentes = {}
		for i = 1, 6 do
			local a = (i - 1) * (math.pi / 3) + hasard(-0.15, 0.15)
			local dist = hasard(1.05, 1.45)
			local hMax = hasard(4.6, 6.2)
			local w = hasard(0.85, 1.15)
			local col = nouvellePiece("Part", Vector3.new(w, 0.2, w), CFrame.new(f.centre.X, f.solY, f.centre.Z), BASALTE, Enum.Material.Slate, f.dossier, 0)
			local fente = nouvellePiece("Part", Vector3.new(0.10, 0.2, w * 0.92), CFrame.new(f.centre.X, f.solY, f.centre.Z), LAVE, Enum.Material.Neon, f.dossier, 0.35)
			table.insert(f.colonnes, { p = col, f = fente, a = a, dist = dist, hMax = hMax, w = w, tilt = math.rad(hasard(6, 13)), t0 = (i - 1) * 0.045 })
		end
		f.solLave = nouvellePiece("Part", Vector3.new(0.08, 0.6, 0.6), CFrame.new(f.centre.X, f.solY + 0.03, f.centre.Z) * VERTICAL, LAVE, Enum.Material.Neon, f.dossier, 0.25)
		f.solLave.Shape = Enum.PartType.Cylinder
		f.contour.OutlineColor = LAVE
		f.contour.FillColor = BASALTE
		f.lumiere.Color = LAVE
		f.braises = emetteur(f.ancre, {
			Color = ColorSequence.new(Color3.fromRGB(255, 180, 60), LAVE), LightEmission = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.26), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.7, 1.4), Speed = NumberRange.new(5, 14), Drag = 2.5,
			Acceleration = Vector3.new(0, 8, 0), Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		if not f.eclate then
			local uAll = seg(t, 0, cl)
			local tense = seg(t, 0.55, cl)
			local parts, cfs = {}, {}
			for _, c in ipairs(f.colonnes) do
				local u = outBack(seg(t, c.t0, c.t0 + 0.32), 1.1)
				local h = math.max(0.2, c.hMax * u)
				local jitter = tense * 0.05
				local px = f.centre.X + math.cos(c.a) * c.dist + hasard(-jitter, jitter)
				local pz = f.centre.Z + math.sin(c.a) * c.dist + hasard(-jitter, jitter)
				local cfC = CFrame.new(px, f.solY + h * 0.45, pz) * CFrame.Angles(0, -c.a, 0) * CFrame.Angles(0, 0, c.tilt)
				c.p.Size = Vector3.new(c.w, h, c.w * 0.85)
				c.f.Size = Vector3.new(0.09, h * 0.88, c.w * 0.90)
				c.f.Transparency = 0.55 - 0.50 * tense
				table.insert(parts, c.p); table.insert(cfs, cfC)
				table.insert(parts, c.f); table.insert(cfs, cfC * CFrame.new(-c.w * 0.44, 0, 0))
			end
			if f.solLave then
				local d = 0.8 + 5.0 * out3(seg(t, 0, 0.40))
				f.solLave.Size = Vector3.new(0.08, d, d)
				f.solLave.Transparency = 0.42 - 0.28 * tense
			end
			f.contour.FillTransparency = 0.72 - 0.45 * uAll
			f.lumiere.Brightness = 1.2 + 3.2 * tense
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, c in ipairs(f.colonnes) do
					local baseP = c.p.Position
					c.p:Destroy(); c.f:Destroy()
					for _ = 1, 5 do
						local estLave = math.random() < 0.24
						local sz = Vector3.new(hasard(0.28, 0.62), hasard(0.32, 0.75), hasard(0.24, 0.55))
						local pos = baseP + Vector3.new(hasard(-0.5, 0.5), hasard(-1.8, 1.8), hasard(-0.5, 0.5))
						local p = nouvellePiece("WedgePart", sz, CFrame.new(pos),
							estLave and f.col2 or f.col1, estLave and Enum.Material.Neon or Enum.Material.Slate, f.dossier, 0)
						local dir = ((pos - f.centre) * Vector3.new(1, 0, 1))
						dir = dir.Magnitude > 0.05 and dir.Unit or dirHasard()
						table.insert(f.debris, {
							p = p, pos = pos, taille = sz, t0 = t, vie = hasard(1.0, 1.48),
							v = dir * hasard(9, 18) + Vector3.new(0, hasard(5, 14), 0) + f.dirBalle * 3,
							axe = dirHasard(), w = hasard(6, 13), rot = CFrame.fromOrientation(hasard(0, 6), hasard(0, 6), hasard(0, 6)),
						})
					end
				end
				f.colonnes = nil
				f.braises:Emit(48)
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 4.6 * (1 - out3(seg(tc, 0, 0.55)))
		if f.solLave then
			local u = seg(tc, 0.1, 1.4)
			if u >= 1 then f.solLave:Destroy(); f.solLave = nil
			else f.solLave.Color = f.col2:Lerp(f.col1, u * 0.75); f.solLave.Transparency = 0.2 + 0.8 * u end
		end
		majDebrisPhysiques(f, t, dt, 42, 0.9, 0.32)
	end,
}

---------------------------------------------------------------------------
-- 3) SERAPH — RADIANT ASCENSION (faisceau cathédrale + ailes porcelaine/or + plumes)
---------------------------------------------------------------------------
HANDLERS.Seraph = {
	init = function(f)
		local IVOIRE = Color3.fromRGB(244, 238, 224)
		local OR = Color3.fromRGB(244, 208, 110)
		local SOLAIRE = Color3.fromRGB(255, 234, 152)
		f.col1, f.col2, f.col3 = IVOIRE, OR, SOLAIRE
		f.faisceau = nouvellePiece("Part", Vector3.new(18, 0.4, 0.4), CFrame.new(f.centre.X, f.solY + 9, f.centre.Z) * VERTICAL, SOLAIRE, Enum.Material.Neon, f.dossier, 0.85)
		f.faisceau.Shape = Enum.PartType.Cylinder
		f.halo = creerAnneau(f.dossier, 12, OR, Enum.Material.Neon, 0.1)
		f.sceau = nouvellePiece("Part", Vector3.new(0.06, 0.8, 0.8), CFrame.new(f.centre.X, f.solY + 0.04, f.centre.Z) * VERTICAL, OR, Enum.Material.Neon, f.dossier, 0.4)
		f.sceau.Shape = Enum.PartType.Cylinder
		f.plumes = {}
		local defs = { { 3.1, 0.56, 52 }, { 2.7, 0.50, 34 }, { 2.3, 0.46, 18 }, { 1.8, 0.40, 2 } }
		for _, cote in ipairs({ -1, 1 }) do
			for i, d in ipairs(defs) do
				local lame = nouvellePiece("WedgePart", Vector3.new(0.08, d[2], 0.1), f.cfTorse, IVOIRE, Enum.Material.SmoothPlastic, f.dossier, 0.05)
				local bord = nouvellePiece("Part", Vector3.new(0.09, 0.07, 0.1), f.cfTorse, OR, Enum.Material.Neon, f.dossier, 0.05)
				table.insert(f.plumes, { cote = cote, long = d[1], larg = d[2], ang = d[3], dec = (i - 1) * 0.05, lame = lame, bord = bord })
			end
		end
		f.contour.OutlineColor = OR
		f.contour.FillColor = SOLAIRE
		f.lumiere.Color = SOLAIRE
		f.motes = emetteur(f.ancre, {
			Color = ColorSequence.new(BLANC, OR), LightEmission = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.20), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.9, 1.6), Speed = NumberRange.new(2, 7), Drag = 2,
			Acceleration = Vector3.new(0, 5.5, 0), Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		local parts, cfs = {}, {}
		if not f.eclate then
			local u = io3(seg(t, 0.04, cl))
			local leve = 0.85 * u
			local uF = out3(seg(t, 0, 0.42))
			f.faisceau.Size = Vector3.new(20, 0.5 + 3.6 * uF, 0.5 + 3.6 * uF)
			f.faisceau.Transparency = 0.86 - 0.24 * u
			f.sceau.Size = Vector3.new(0.06, 1.0 + 4.8 * uF, 1.0 + 4.8 * uF)
			f.sceau.Transparency = 0.52 - 0.25 * u
			poserAnneau(f.halo, CFrame.new(f.centre.X, f.haut + 0.65 + leve, f.centre.Z) * CFrame.Angles(0, t * 2.2, 0), 1.05 * uF, 0.08, 0.08, 0.08, parts, cfs)
			local cfT = f.cfTorse + Vector3.new(0, leve, 0)
			local charn = cfT * Vector3.new(0, 0.5, 0.65)
			for _, pl in ipairs(f.plumes) do
				local a0 = 0.26 + pl.dec
				local ouv = outBack(seg(t, a0, a0 + 0.45), 1.3)
				local L = math.max(0.06, pl.long * out3(seg(t, a0, a0 + 0.25)))
				local ang = math.rad(-65 + (pl.ang + 65) * ouv)
				local d = cfT:VectorToWorldSpace(Vector3.new(pl.cote * math.cos(ang), math.sin(ang), 0.35).Unit)
				local mid = charn + d * (L * 0.5 + 0.1)
				local cfL = CFrame.lookAt(mid, mid + d, cfT.UpVector) * CFrame.Angles(0, 0, math.pi)
				pl.lame.Size = Vector3.new(0.08, pl.larg, L)
				pl.bord.Size = Vector3.new(0.09, 0.06, L * 0.96)
				table.insert(parts, pl.lame); table.insert(cfs, cfL)
				table.insert(parts, pl.bord); table.insert(cfs, cfL * CFrame.new(0, -pl.larg * 0.48, 0))
			end
			for _, e in ipairs(f.pieces) do
				if e.p and e.p:IsDescendantOf(workspace) then
					table.insert(parts, e.p); table.insert(cfs, e.cf0 + Vector3.new(0, leve, 0))
				end
			end
			f.contour.FillTransparency = 0.72 - 0.55 * u
			f.lumiere.Brightness = 1.2 + 3.2 * u
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, pl in ipairs(f.plumes) do pl.lame:Destroy(); pl.bord:Destroy() end
				f.plumes = nil
				detruireListe(f.halo); f.halo = nil
				f.motes:Emit(40)
				for i = 1, 24 do
					local estOr = (i % 3 == 0)
					local pos = f.centre + Vector3.new(hasard(-1.8, 1.8), hasard(-0.8, 2.2), hasard(-1.4, 1.4))
					local sz = Vector3.new(0.06, 0.26, 0.72) * hasard(0.7, 1.25)
					local p = nouvellePiece("WedgePart", sz, CFrame.new(pos), estOr and f.col2 or f.col1,
						estOr and Enum.Material.Neon or Enum.Material.SmoothPlastic, f.dossier, 0.06)
					table.insert(f.debris, {
						p = p, pos = pos, taille = sz, t0 = t, vie = hasard(1.15, 1.62),
						v = Vector3.new(hasard(-2.5, 2.5), hasard(2.5, 6.2), hasard(-2.5, 2.5)),
						axe = dirHasard(), w = hasard(1.8, 4.2), rot = CFrame.fromOrientation(hasard(0, 6), hasard(0, 6), hasard(0, 6)),
						osc = hasard(4.0, 6.5), oscAmp = hasard(1.4, 2.6), ph = hasard(0, 6.28),
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 4.6 * (1 - out3(seg(tc, 0, 0.55)))
		if f.faisceau then
			local u = seg(tc, 0, 0.75)
			if u >= 1 then f.faisceau:Destroy(); f.faisceau = nil
			else f.faisceau.Size = Vector3.new(22, 4.1 * (1 - u * 0.7), 4.1 * (1 - u * 0.7)); f.faisceau.Transparency = 0.60 + 0.40 * u end
		end
		if f.sceau then
			local u = seg(tc, 0.1, 1.35)
			if u >= 1 then f.sceau:Destroy(); f.sceau = nil
			else f.sceau.Transparency = 0.28 + 0.72 * u end
		end
		majDebrisPhysiques(f, t, dt, -2.2, 1.6, nil)
	end,
}

---------------------------------------------------------------------------
-- 4) SPECTER — PHANTOM VANISH (2 rémanences fantômes dédoublées -> rubans d'ombre menthe)
---------------------------------------------------------------------------
HANDLERS.Specter = {
	init = function(f)
		local MENTHE = Color3.fromRGB(48, 255, 202)
		local OMBRE = Color3.fromRGB(28, 36, 42)
		f.col1, f.col2 = OMBRE, MENTHE
		local droite = Vector3.new(-f.dirBalle.Z, 0, f.dirBalle.X)
		if droite.Magnitude < 0.05 then droite = Vector3.xAxis else droite = droite.Unit end
		f.droite = droite
		-- 2 rémanences spectrales simplifiées (torse + tête) qui s'écartent de part et d'autre
		f.fantomes = {}
		for _, sgn in ipairs({ -1, 1 }) do
			local corpsF = nouvellePiece("Part", Vector3.new(1.8, 2.2, 1.0), f.cfTorse, MENTHE, Enum.Material.ForceField, f.dossier, 0.25)
			local teteF = nouvellePiece("Part", Vector3.new(1.15, 1.15, 1.15), f.cfTorse * CFrame.new(0, 1.6, 0), MENTHE, Enum.Material.ForceField, f.dossier, 0.25)
			teteF.Shape = Enum.PartType.Ball
			table.insert(f.fantomes, { sgn = sgn, c = corpsF, t = teteF })
		end
		f.onde = nouvellePiece("Part", Vector3.new(0.07, 0.6, 0.6), CFrame.new(f.centre.X, f.solY + 0.05, f.centre.Z) * VERTICAL, MENTHE, Enum.Material.Neon, f.dossier, 0.35)
		f.onde.Shape = Enum.PartType.Cylinder
		f.contour.OutlineColor = MENTHE
		f.contour.FillColor = OMBRE
		f.lumiere.Color = MENTHE
		f.brume = emetteur(f.ancre, {
			Color = ColorSequence.new(OMBRE, MENTHE), LightEmission = 0.7,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 2.6) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
			Lifetime = NumberRange.new(0.55, 1.05), Speed = NumberRange.new(4, 10), Drag = 3.5,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		if not f.eclate then
			local u = io3(seg(t, 0.08, cl))
			local split = math.sin(u * math.pi) * 2.0
			local parts, cfs = {}, {}
			for _, fm in ipairs(f.fantomes) do
				local off = f.droite * (fm.sgn * split)
				fm.c.Transparency = 0.25 + 0.35 * (1 - math.sin(u * math.pi))
				fm.t.Transparency = fm.c.Transparency
				table.insert(parts, fm.c); table.insert(cfs, f.cfTorse + off)
				table.insert(parts, fm.t); table.insert(cfs, (f.cfTorse * CFrame.new(0, 1.6, 0)) + off)
			end
			if f.onde then
				local uO = out3(seg(t, 0, 0.45))
				f.onde.Size = Vector3.new(0.07, 0.6 + 6.5 * uO, 0.6 + 6.5 * uO)
				f.onde.Transparency = 0.35 + 0.65 * uO
			end
			f.contour.FillTransparency = 0.55 - 0.35 * u
			f.lumiere.Brightness = 1.0 + 2.0 * u
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, fm in ipairs(f.fantomes) do fm.c:Destroy(); fm.t:Destroy() end
				f.fantomes = nil
				if f.onde then f.onde:Destroy(); f.onde = nil end
				f.brume:Emit(24)
				-- 26 rubans d'ombre menthe tirés latéralement dans le sillage furtif
				local vent = (f.dirBalle.Magnitude > 0.1 and f.dirBalle or f.droite)
				for i = 1, 26 do
					local estMenthe = (i % 3 == 0)
					local pos = f.centre + Vector3.new(hasard(-1.1, 1.1), hasard(-2.0, 2.0), hasard(-1.0, 1.0))
					local sz = Vector3.new(0.08, 0.14, hasard(0.85, 1.9))
					local p = nouvellePiece("Part", sz, CFrame.lookAt(pos, pos + vent),
						estMenthe and f.col2 or f.col1, estMenthe and Enum.Material.Neon or Enum.Material.SmoothPlastic, f.dossier, estMenthe and 0.15 or 0.25)
					table.insert(f.debris, {
						p = p, pos = pos, taille = sz, t0 = t, vie = hasard(0.75, 1.38), baseT = 0.2,
						v = vent * hasard(10, 22) + f.droite * hasard(-3, 3) + Vector3.new(0, hasard(0.5, 3.5), 0),
						axe = vent, w = hasard(-2, 2), rot = CFrame.lookAt(Vector3.zero, vent),
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 3.2 * (1 - out3(seg(tc, 0, 0.4)))
		majDebrisPhysiques(f, t, dt, -1.0, 2.2, nil)
	end,
}

---------------------------------------------------------------------------
-- 5) PLASMA — ARC CONTAINMENT (anneau cuivre-céramique + arcs électriques haute tension)
---------------------------------------------------------------------------
HANDLERS.Plasma = {
	init = function(f)
		local VIOLET = Color3.fromRGB(196, 74, 255)
		local CUIVRE = Color3.fromRGB(214, 136, 74)
		local CERAM = Color3.fromRGB(226, 230, 240)
		f.col1, f.col2, f.col3 = VIOLET, CUIVRE, CERAM
		f.anneauExt = creerAnneau(f.dossier, 12, CERAM, Enum.Material.SmoothPlastic, 0)
		f.anneauInt = creerAnneau(f.dossier, 12, CUIVRE, Enum.Material.Metal, 0)
		f.arcs = {}
		for i = 1, 8 do
			f.arcs[i] = nouvellePiece("Part", Vector3.new(0.08, 0.08, 1.5), CFrame.new(f.centre), VIOLET, Enum.Material.Neon, f.dossier, 0.05)
		end
		f.contour.OutlineColor = VIOLET
		f.contour.FillColor = BLANC
		f.lumiere.Color = VIOLET
		f.sparks = emetteur(f.ancre, {
			Color = ColorSequence.new(BLANC, VIOLET), LightEmission = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.28, 0.65), Speed = NumberRange.new(12, 26), Drag = 5,
			Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		if not f.eclate then
			local u = io3(seg(t, 0, cl))
			local yOff = math.sin(t * 14) * 1.4 * (1 - u * 0.4)
			local rRing = (2.6 - 0.85 * in2(seg(t, 0.35, cl))) * out3(seg(t, 0, 0.20))
			local cfR = CFrame.new(f.centre + Vector3.new(0, yOff, 0)) * CFrame.Angles(math.rad(14 * math.sin(t * 9)), t * 5.2, 0)
			local parts, cfs = {}, {}
			poserAnneau(f.anneauExt, cfR, math.max(0.5, rRing), 0.14, 0.22, 0, parts, cfs)
			poserAnneau(f.anneauInt, cfR, math.max(0.42, rRing * 0.88), 0.10, 0.14, 0, parts, cfs)
			-- Arcs électriques haute tension qui crépitent entre l'anneau et la cible
			for i, arc in ipairs(f.arcs) do
				local ang = i * (math.pi * 2 / 8) + math.floor(t * 28) * 0.7
				local pA = cfR * Vector3.new(math.cos(ang) * rRing, 0, math.sin(ang) * rRing)
				local pB = f.centre + Vector3.new(hasard(-0.7, 0.7), hasard(-1.8, 1.8), hasard(-0.7, 0.7))
				local dist = math.max(0.1, (pB - pA).Magnitude)
				arc.Size = Vector3.new(0.07, 0.07, dist)
				arc.Color = (math.random() < 0.35) and BLANC or f.col1
				table.insert(parts, arc)
				table.insert(cfs, CFrame.lookAt((pA + pB) * 0.5, pB))
			end
			-- Pincement jitter du corps
			local jit = 0.08 * u
			for _, e in ipairs(f.pieces) do
				if e.p and e.p:IsDescendantOf(workspace) then
					table.insert(parts, e.p)
					table.insert(cfs, e.cf0 + Vector3.new(hasard(-jit, jit), hasard(-jit, jit), hasard(-jit, jit)))
				end
			end
			f.contour.FillTransparency = 0.65 - 0.5 * u
			f.lumiere.Brightness = 1.6 + 3.4 * u
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				detruireListe(f.anneauExt); f.anneauExt = nil
				detruireListe(f.anneauInt); f.anneauInt = nil
				detruireListe(f.arcs); f.arcs = nil
				f.boule = nouvellePiece("Part", Vector3.one * 0.7, CFrame.new(f.centre), blancOu(f.col1), Enum.Material.Neon, f.dossier, 0.08)
				f.boule.Shape = Enum.PartType.Ball
				f.sparks:Emit(52)
				-- 12 éclairs radiaux + 20 étincelles ionisées
				for i = 1, 12 do
					local d = dirHasard()
					local sz = Vector3.new(0.09, 0.09, hasard(1.4, 2.8))
					local p = nouvellePiece("Part", sz, CFrame.lookAt(f.centre + d * 1.2, f.centre + d * 3), (i % 2 == 0) and BLANC or f.col1, Enum.Material.Neon, f.dossier, 0.05)
					table.insert(f.debris, {
						p = p, pos = f.centre + d * 1.2, taille = sz, t0 = t, vie = hasard(0.28, 0.55),
						v = d * hasard(16, 26), axe = d, w = 8, rot = CFrame.lookAt(Vector3.zero, d),
					})
				end
				for i = 1, 20 do
					local d = dirHasard()
					local sz = Vector3.one * hasard(0.14, 0.28)
					local p = nouvellePiece("Part", sz, CFrame.new(f.centre), (i % 3 == 0) and f.col2 or f.col1, Enum.Material.Neon, f.dossier, 0.05)
					table.insert(f.debris, {
						p = p, pos = f.centre, taille = sz, t0 = t, vie = hasard(0.75, 1.35),
						v = d * hasard(9, 18) + Vector3.new(0, hasard(3, 9), 0),
						axe = dirHasard(), w = hasard(8, 16), rot = CFrame.new(),
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 5.0 * (1 - out3(seg(tc, 0, 0.40)))
		if f.boule then
			local u = seg(tc, 0, 0.25)
			if u >= 1 then f.boule:Destroy(); f.boule = nil
			else f.boule.Size = Vector3.one * (0.7 + 4.4 * out3(u)); f.boule.Transparency = 0.08 + 0.92 * u end
		end
		majDebrisPhysiques(f, t, dt, 22, 2.0, 0.45)
	end,
}

---------------------------------------------------------------------------
-- 6) KITSUNE — SPIRIT FOXFIRE (5 feux-follets en hélice + ofuda -> masque kitsune & pétales)
---------------------------------------------------------------------------
HANDLERS.Kitsune = {
	init = function(f)
		local ROSE = Color3.fromRGB(255, 76, 148)
		local VERMIL = Color3.fromRGB(218, 48, 62)
		local PORC = Color3.fromRGB(246, 238, 228)
		f.col1, f.col2, f.col3 = ROSE, VERMIL, PORC
		f.wisps = {}
		for i = 1, 5 do
			local b = nouvellePiece("Part", Vector3.one * 0.42, CFrame.new(f.centre), (i % 2 == 0) and ROSE or VERMIL, Enum.Material.Neon, f.dossier, 0.06)
			b.Shape = Enum.PartType.Ball
			table.insert(f.wisps, { p = b, a0 = (i - 1) * (math.pi * 2 / 5) })
		end
		f.ofudas = {}
		for i = 1, 8 do
			local t = nouvellePiece("Part", Vector3.new(0.28, 0.65, 0.03), CFrame.new(f.centre), PORC, Enum.Material.SmoothPlastic, f.dossier, 0.05)
			table.insert(f.ofudas, { p = t, a0 = (i - 1) * (math.pi / 4), r = hasard(1.4, 2.3), y0 = hasard(-1.8, 0.2) })
		end
		f.contour.OutlineColor = ROSE
		f.contour.FillColor = VERMIL
		f.lumiere.Color = ROSE
		f.petales = emetteur(f.ancre, {
			Color = ColorSequence.new(PORC, ROSE), LightEmission = 0.85,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.26), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.9, 1.6), Speed = NumberRange.new(4, 11), Drag = 2.4,
			Acceleration = Vector3.new(0, 3.5, 0), RotSpeed = NumberRange.new(-180, 180),
			Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		if not f.eclate then
			local u = io3(seg(t, 0, cl))
			local parts, cfs = {}, {}
			for _, w in ipairs(f.wisps) do
				local a = w.a0 + t * 7.8
				local r = 2.2 * (1 - 0.68 * in2(seg(t, 0.40, cl)))
				local y = f.bas + (f.haut - f.bas + 1.8) * u
				table.insert(parts, w.p)
				table.insert(cfs, CFrame.new(f.centre.X + math.cos(a) * r, y, f.centre.Z + math.sin(a) * r))
			end
			for _, of in ipairs(f.ofudas) do
				local a = of.a0 - t * 3.0
				local pos = Vector3.new(f.centre.X + math.cos(a) * of.r, f.centre.Y + of.y0 + 2.4 * u, f.centre.Z + math.sin(a) * of.r)
				table.insert(parts, of.p)
				table.insert(cfs, CFrame.new(pos) * CFrame.Angles(math.sin(t * 7 + of.a0) * 0.4, -a, 0.25))
			end
			f.contour.FillTransparency = 0.72 - 0.50 * u
			f.lumiere.Brightness = 1.2 + 2.8 * u
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, w in ipairs(f.wisps) do w.p:Destroy() end; f.wisps = nil
				for _, of in ipairs(f.ofudas) do of.p:Destroy() end; f.ofudas = nil
				-- Sceau géométrique de masque Kitsune flottant fièrement au sommet (~0.85 s)
				local cM = f.centre + Vector3.new(0, 1.4, 0)
				local faceDir = f.posTueur and CFrame.lookAt(cM, Vector3.new(f.posTueur.X, cM.Y, f.posTueur.Z)) or CFrame.new(cM)
				f.masqueCF = faceDir
				f.masque = {
					base = nouvellePiece("WedgePart", Vector3.new(0.22, 1.5, 1.4), faceDir, f.col3, Enum.Material.SmoothPlastic, f.dossier, 0.05),
					oreilleG = nouvellePiece("WedgePart", Vector3.new(0.18, 0.95, 0.55), faceDir, f.col2, Enum.Material.Neon, f.dossier, 0.05),
					oreilleD = nouvellePiece("WedgePart", Vector3.new(0.18, 0.95, 0.55), faceDir, f.col2, Enum.Material.Neon, f.dossier, 0.05),
					oeilG = nouvellePiece("Part", Vector3.new(0.36, 0.12, 0.08), faceDir, f.col1, Enum.Material.Neon, f.dossier, 0),
					oeilD = nouvellePiece("Part", Vector3.new(0.36, 0.12, 0.08), faceDir, f.col1, Enum.Material.Neon, f.dossier, 0),
				}
				f.petales:Emit(48)
				for i = 1, 28 do
					local pos = f.centre + Vector3.new(hasard(-1.3, 1.3), hasard(-1.4, 1.8), hasard(-1.3, 1.3))
					local sz = Vector3.new(0.26, 0.04, 0.38) * hasard(0.7, 1.2)
					local col = (i % 3 == 0) and f.col3 or ((i % 2 == 0) and f.col1 or f.col2)
					local p = nouvellePiece("Part", sz, CFrame.new(pos), col, Enum.Material.Neon, f.dossier, 0.08)
					table.insert(f.debris, {
						p = p, pos = pos, taille = sz, t0 = t, vie = hasard(1.0, 1.55),
						v = Vector3.new(hasard(-5, 5), hasard(2.5, 7.5), hasard(-5, 5)),
						axe = dirHasard(), w = hasard(4, 9), rot = CFrame.new(), tourb = -1,
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 4.2 * (1 - out3(seg(tc, 0, 0.6)))
		if f.masque then
			local u = seg(tc, 0, 0.95)
			if u >= 1 then
				for _, p in pairs(f.masque) do p:Destroy() end
				f.masque = nil
			else
				local pop = outBack(seg(tc, 0, 0.22), 1.5)
				local fade = seg(tc, 0.55, 0.95)
				local cf = f.masqueCF * CFrame.new(0, 0.85 * out3(u), 0)
				local parts, cfs = {}, {}
				local M = f.masque
				M.base.Transparency = 0.05 + 0.95 * fade
				M.oreilleG.Transparency = 0.05 + 0.95 * fade
				M.oreilleD.Transparency = 0.05 + 0.95 * fade
				M.oeilG.Transparency = fade
				M.oeilD.Transparency = fade
				table.insert(parts, M.base); table.insert(cfs, cf * CFrame.Angles(0, math.pi * 0.5, math.pi))
				table.insert(parts, M.oreilleG); table.insert(cfs, cf * CFrame.new(-0.52 * pop, 0.95 * pop, 0) * CFrame.Angles(0, 0, math.rad(16)))
				table.insert(parts, M.oreilleD); table.insert(cfs, cf * CFrame.new(0.52 * pop, 0.95 * pop, 0) * CFrame.Angles(0, 0, math.rad(-16)))
				table.insert(parts, M.oeilG); table.insert(cfs, cf * CFrame.new(-0.34, 0.14, -0.14) * CFrame.Angles(0, 0, math.rad(-18)))
				table.insert(parts, M.oeilD); table.insert(cfs, cf * CFrame.new(0.34, 0.14, -0.14) * CFrame.Angles(0, 0, math.rad(18)))
				workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
			end
		end
		majDebrisPhysiques(f, t, dt, -1.5, 1.9, nil)
	end,
}

---------------------------------------------------------------------------
-- 7) KRAKEN — ABYSSAL GRASP (tourbillon + 5 tentacules articulés -> traction sous-marine)
---------------------------------------------------------------------------
HANDLERS.Kraken = {
	init = function(f)
		local TEAL = Color3.fromRGB(32, 74, 82)
		local BIO = Color3.fromRGB(28, 238, 224)
		local BRONZE = Color3.fromRGB(198, 148, 82)
		f.col1, f.col2, f.col3 = TEAL, BIO, BRONZE
		f.pool = nouvellePiece("Part", Vector3.new(0.08, 0.8, 0.8), CFrame.new(f.centre.X, f.solY + 0.03, f.centre.Z) * VERTICAL, Color3.fromRGB(16, 42, 50), Enum.Material.SmoothPlastic, f.dossier, 0.12)
		f.pool.Shape = Enum.PartType.Cylinder
		f.poolRim = creerAnneau(f.dossier, 12, BIO, Enum.Material.Neon, 0.2)
		-- 5 tentacules composés chacun de 6 segments fuselés qui s'enroulent autour de la victime
		f.tentacules = {}
		for i = 1, 5 do
			local segs = {}
			for j = 1, 6 do
				local r = 0.42 - j * 0.045
				local s = nouvellePiece("Part", Vector3.new(r, 0.92, r), CFrame.new(f.centre.X, f.solY - 2, f.centre.Z),
					(j % 3 == 0) and BRONZE or TEAL, (j % 3 == 0) and Enum.Material.Metal or Enum.Material.SmoothPlastic, f.dossier, 0)
				segs[j] = s
			end
			table.insert(f.tentacules, { a0 = (i - 1) * (math.pi * 2 / 5), segs = segs })
		end
		f.contour.OutlineColor = BIO
		f.contour.FillColor = TEAL
		f.lumiere.Color = BIO
		f.bulles = emetteur(f.ancre, {
			Color = ColorSequence.new(BLANC, BIO), LightEmission = 0.9,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.30), NumberSequenceKeypoint.new(1, 0.05) }),
			Lifetime = NumberRange.new(0.7, 1.4), Speed = NumberRange.new(4, 13), Drag = 2.5,
			Acceleration = Vector3.new(0, 10, 0), Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		local parts, cfs = {}, {}
		local uPool = t < cl + 0.4 and out3(seg(t, 0, 0.35)) or (1 - seg(t, cl + 0.4, f.fin))
		local dPool = 1.0 + 5.6 * out3(seg(t, 0, 0.40))
		if f.pool then
			f.pool.Size = Vector3.new(0.08, dPool * math.max(0.05, uPool), dPool * math.max(0.05, uPool))
			f.pool.Transparency = 1 - uPool * 0.88
		end
		if f.poolRim then
			poserAnneau(f.poolRim, CFrame.new(f.centre.X, f.solY + 0.06, f.centre.Z) * CFrame.Angles(0, t * 2.2, 0), dPool * 0.5 * math.max(0.08, uPool), 0.12, 0.06, 1 - uPool * 0.85, parts, cfs)
		end

		if not f.eclate then
			local uGrow = out3(seg(t, 0.12, 0.72))
			local uPull = in3(seg(t, 0.72, cl))
			local sinkY = -3.8 * uPull
			for _, tn in ipairs(f.tentacules) do
				for j, s in ipairs(tn.segs) do
					local frac = j / 6
					local a = tn.a0 + frac * 1.9 * uGrow + t * 0.8
					local r = (2.2 - 1.35 * frac) * (1 - 0.3 * uPull)
					local y = f.solY - 0.6 + (frac * 5.2 * uGrow) + sinkY * 1.15
					local pos = Vector3.new(f.centre.X + math.cos(a) * r, y, f.centre.Z + math.sin(a) * r)
					table.insert(parts, s)
					table.insert(cfs, CFrame.new(pos) * CFrame.Angles(0, -a, math.rad(28 * frac)))
				end
			end
			for _, e in ipairs(f.pieces) do
				if e.p and e.p:IsDescendantOf(workspace) then
					table.insert(parts, e.p)
					table.insert(cfs, e.cf0 + Vector3.new(0, sinkY, 0))
				end
			end
			f.contour.FillTransparency = 0.7 - 0.4 * uGrow
			f.lumiere.Brightness = 1.4 + 2.6 * uGrow
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, tn in ipairs(f.tentacules) do detruireListe(tn.segs) end
				f.tentacules = nil
				f.splash = nouvellePiece("Part", Vector3.new(0.12, 1.4, 1.4), CFrame.new(f.centre.X, f.solY + 0.12, f.centre.Z) * VERTICAL, f.col2, Enum.Material.Neon, f.dossier, 0.15)
				f.splash.Shape = Enum.PartType.Cylinder
				f.bulles:Emit(50)
				for i = 1, 24 do
					local a = hasard(0, math.pi * 2)
					local sz = Vector3.one * hasard(0.18, 0.44)
					local p = nouvellePiece("Part", sz, CFrame.new(f.centre.X, f.solY + 0.3, f.centre.Z), (i % 2 == 0) and f.col2 or BLANC, Enum.Material.Neon, f.dossier, 0.14)
					p.Shape = Enum.PartType.Ball
					table.insert(f.debris, {
						p = p, pos = Vector3.new(f.centre.X + math.cos(a) * 0.6, f.solY + 0.3, f.centre.Z + math.sin(a) * 0.6),
						taille = sz, t0 = t, vie = hasard(0.95, 1.50),
						v = Vector3.new(math.cos(a) * hasard(3, 8), hasard(8, 16), math.sin(a) * hasard(3, 8)),
						axe = dirHasard(), w = 2, rot = CFrame.new(), tourb = 1,
					})
				end
			end
			return
		end
		if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
		local tc = t - cl
		f.lumiere.Brightness = 4.4 * (1 - out3(seg(tc, 0, 0.55)))
		if f.splash then
			local u = seg(tc, 0, 0.65)
			if u >= 1 then f.splash:Destroy(); f.splash = nil
			else local d = 1.4 + 11.5 * out3(u); f.splash.Size = Vector3.new(0.12, d, d); f.splash.Transparency = 0.15 + 0.85 * u end
		end
		majDebrisPhysiques(f, t, dt, 18, 1.8, 0.25)
	end,
}

---------------------------------------------------------------------------
-- 8) TITAN — SEISMIC DROP (4 balises chantier + bélier hydraulique tombant du ciel)
---------------------------------------------------------------------------
HANDLERS.Titan = {
	init = function(f)
		local AMBRE = Color3.fromRGB(255, 174, 34)
		local ACIER = Color3.fromRGB(86, 92, 102)
		local JAUNE = Color3.fromRGB(234, 170, 44)
		f.col1, f.col2, f.col3 = ACIER, AMBRE, JAUNE
		f.balises = {}
		for i = 1, 4 do
			local a = (i - 1) * (math.pi * 0.5) + math.pi * 0.25
			local pos = Vector3.new(f.centre.X + math.cos(a) * 2.4, f.solY + 0.35, f.centre.Z + math.sin(a) * 2.4)
			local p = nouvellePiece("Part", Vector3.new(0.32, 0.70, 0.32), CFrame.new(pos), JAUNE, Enum.Material.Metal, f.dossier, 0)
			local top = nouvellePiece("Part", Vector3.new(0.24, 0.18, 0.24), CFrame.new(pos + Vector3.new(0, 0.42, 0)), AMBRE, Enum.Material.Neon, f.dossier, 0)
			table.insert(f.balises, { p = p, top = top })
		end
		-- Bélier cinétique industriel (tête octogonale + vérin chrome + bande ambre)
		local ramY = f.solY + 22
		f.ramTete = nouvellePiece("Part", Vector3.new(2.6, 2.2, 2.6), CFrame.new(f.centre.X, ramY, f.centre.Z), ACIER, Enum.Material.Metal, f.dossier, 0)
		f.ramBande = nouvellePiece("Part", Vector3.new(2.74, 0.45, 2.74), CFrame.new(f.centre.X, ramY, f.centre.Z), JAUNE, Enum.Material.SmoothPlastic, f.dossier, 0)
		f.ramTige = nouvellePiece("Part", Vector3.new(1.0, 9.0, 1.0), CFrame.new(f.centre.X, ramY + 5.5, f.centre.Z), Color3.fromRGB(196, 202, 210), Enum.Material.Metal, f.dossier, 0)
		f.contour.OutlineColor = AMBRE
		f.contour.FillColor = JAUNE
		f.lumiere.Color = AMBRE
		f.vapeur = emetteur(f.ancre, {
			Color = ColorSequence.new(BLANC, Color3.fromRGB(200, 205, 215)), LightEmission = 0.2,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.2), NumberSequenceKeypoint.new(1, 3.8) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
			Lifetime = NumberRange.new(0.55, 1.1), Speed = NumberRange.new(8, 18), Drag = 4,
			Shape = Enum.ParticleEmitterShape.Cylinder,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		local parts, cfs = {}, {}
		-- Clignotement balises ambre
		if f.balises then
			local clign = (math.floor(t * 14) % 2 == 0) and 0.05 or 0.45
			for _, b in ipairs(f.balises) do b.top.Transparency = clign end
		end
		if not f.eclate then
			local uDrop = in3(seg(t, 0.42, cl))
			local yRam = (f.solY + 22) * (1 - uDrop) + (f.solY + 1.1) * uDrop
			table.insert(parts, f.ramTete); table.insert(cfs, CFrame.new(f.centre.X, yRam, f.centre.Z))
			table.insert(parts, f.ramBande); table.insert(cfs, CFrame.new(f.centre.X, yRam + 0.2, f.centre.Z))
			table.insert(parts, f.ramTige); table.insert(cfs, CFrame.new(f.centre.X, yRam + 5.6, f.centre.Z))
			f.contour.FillTransparency = 0.72 - 0.42 * seg(t, 0, cl)
			f.lumiere.Brightness = 1.0 + 3.0 * uDrop
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				f.onde1 = nouvellePiece("Part", Vector3.new(0.14, 2.2, 2.2), CFrame.new(f.centre.X, f.solY + 0.06, f.centre.Z) * VERTICAL, f.col2, Enum.Material.Neon, f.dossier, 0.1)
				f.onde1.Shape = Enum.PartType.Cylinder
				f.vapeur:Emit(32)
				for i = 1, 26 do
					local estEtin = (i % 3 == 0)
					local a = hasard(0, math.pi * 2)
					local sz = estEtin and Vector3.new(0.12, 0.12, 0.42) or Vector3.new(hasard(0.24, 0.52), hasard(0.22, 0.44), hasard(0.24, 0.52))
					local pos = Vector3.new(f.centre.X + math.cos(a) * 1.1, f.solY + 0.4, f.centre.Z + math.sin(a) * 1.1)
					local p = nouvellePiece("Part", sz, CFrame.new(pos), estEtin and f.col2 or f.col1,
						estEtin and Enum.Material.Neon or Enum.Material.Concrete, f.dossier, 0)
					table.insert(f.debris, {
						p = p, pos = pos, taille = sz, t0 = t, vie = hasard(0.95, 1.45),
						v = Vector3.new(math.cos(a) * hasard(10, 20), hasard(7, 16), math.sin(a) * hasard(10, 20)),
						axe = dirHasard(), w = hasard(7, 15), rot = CFrame.new(),
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 5.0 * (1 - out3(seg(tc, 0, 0.45)))
		if f.onde1 then
			local u = seg(tc, 0, 0.65)
			if u >= 1 then f.onde1:Destroy(); f.onde1 = nil
			else local d = 2.2 + 13.5 * out3(u); f.onde1.Size = Vector3.new(0.14, d, d); f.onde1.Transparency = 0.1 + 0.9 * u end
		end
		-- Rétractation propre du bélier vers le ciel (0.85 s -> 1.65 s après impact)
		if f.ramTete then
			local uRet = in2(seg(tc, 0.80, 1.55))
			local yRam = (f.solY + 1.1) + 24 * uRet
			local tr = seg(tc, 1.25, 1.58)
			f.ramTete.Transparency = tr; f.ramBande.Transparency = tr; f.ramTige.Transparency = tr
			table.insert(parts, f.ramTete); table.insert(cfs, CFrame.new(f.centre.X, yRam, f.centre.Z))
			table.insert(parts, f.ramBande); table.insert(cfs, CFrame.new(f.centre.X, yRam + 0.2, f.centre.Z))
			table.insert(parts, f.ramTige); table.insert(cfs, CFrame.new(f.centre.X, yRam + 5.6, f.centre.Z))
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
			if f.balises and tc > 0.9 then
				for _, b in ipairs(f.balises) do b.p.Transparency = tr; b.top.Transparency = tr end
			end
		end
		majDebrisPhysiques(f, t, dt, 44, 0.9, 0.35)
	end,
}

---------------------------------------------------------------------------
-- 9) NOVA — SUPERNOVA COLLAPSE (aspiration des rubans lumineux -> supernova prismatique)
---------------------------------------------------------------------------
HANDLERS.Nova = {
	init = function(f)
		local MAGENTA = Color3.fromRGB(255, 76, 224)
		local PLATINE = Color3.fromRGB(224, 230, 244)
		local VIOLET = Color3.fromRGB(132, 82, 226)
		f.col1, f.col2, f.col3 = MAGENTA, PLATINE, VIOLET
		f.coeur = nouvellePiece("Part", Vector3.one * 0.3, CFrame.new(f.centre), blancOu(f.col1), Enum.Material.Neon, f.dossier, 0.05)
		f.coeur.Shape = Enum.PartType.Ball
		f.rubans = {}
		for i = 1, 14 do
			local d = dirHasard()
			local p = nouvellePiece("Part", Vector3.new(0.08, 0.08, 1.6), CFrame.new(f.centre + d * 5), (i % 2 == 0) and MAGENTA or PLATINE, Enum.Material.Neon, f.dossier, 0.15)
			table.insert(f.rubans, { p = p, dir = d, r0 = hasard(4.5, 6.2) })
		end
		f.contour.OutlineColor = MAGENTA
		f.contour.FillColor = PLATINE
		f.lumiere.Color = MAGENTA
		f.nebuleuse = emetteur(f.ancre, {
			Color = ColorSequence.new(PLATINE, MAGENTA), LightEmission = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.9, 1.55), Speed = NumberRange.new(3, 12), Drag = 3.2,
			Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		if not f.eclate then
			local uPull = in2(seg(t, 0.05, cl - 0.12))
			local uPinch = seg(t, cl - 0.12, cl)
			local sCoeur = (0.35 + 1.25 * uPull) * (1 - 0.80 * uPinch)
			f.coeur.Size = Vector3.one * math.max(0.14, sCoeur)
			f.coeur.Color = f.col1:Lerp(BLANC, VARIANTE and 0.12 or 0.4 + 0.6 * uPinch)
			local parts, cfs = {}, {}
			for _, rb in ipairs(f.rubans) do
				local dist = rb.r0 * (1 - uPull) + 0.3
				local pos = f.centre + rb.dir * dist
				rb.p.Size = Vector3.new(0.07, 0.07, 1.5 * (1 - 0.7 * uPinch))
				table.insert(parts, rb.p)
				table.insert(cfs, CFrame.lookAt(pos, f.centre))
			end
			f.contour.FillTransparency = 0.70 - 0.60 * uPull
			f.lumiere.Brightness = (1.5 + 2.8 * uPull) * (1 - 0.65 * uPinch)
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, rb in ipairs(f.rubans) do rb.p:Destroy() end; f.rubans = nil
				f.eq1 = creerAnneau(f.dossier, 14, f.col2, Enum.Material.Neon, 0.06)
				f.eq2 = creerAnneau(f.dossier, 14, f.col1, Enum.Material.Neon, 0.10)
				f.eqCF1 = CFrame.new(f.centre) * CFrame.Angles(math.rad(20), hasard(0, 6), math.rad(-14))
				f.eqCF2 = CFrame.new(f.centre) * CFrame.Angles(math.rad(-28), hasard(0, 6), math.rad(24))
				f.nebuleuse:Emit(50)
				-- 14 rayons starburst + 18 poussières nébuleuse en apesanteur
				for i = 1, 14 do
					local d = dirHasard()
					local sz = Vector3.new(0.07, 0.07, hasard(2.2, 3.6))
					local p = nouvellePiece("Part", sz, CFrame.lookAt(f.centre + d * 1.4, f.centre + d * 4), (i % 2 == 0) and BLANC or f.col1, Enum.Material.Neon, f.dossier, 0.05)
					table.insert(f.debris, {
						p = p, pos = f.centre + d * 1.4, taille = sz, t0 = t, vie = hasard(0.45, 0.85),
						v = d * hasard(12, 20), axe = d, w = 2, rot = CFrame.lookAt(Vector3.zero, d),
					})
				end
				for i = 1, 18 do
					local d = dirHasard()
					local sz = Vector3.one * hasard(0.14, 0.28)
					local col = (i % 3 == 0) and f.col2 or ((i % 2 == 0) and f.col1 or f.col3)
					local p = nouvellePiece("Part", sz, CFrame.new(f.centre), col, Enum.Material.Neon, f.dossier, 0.06)
					p.Shape = Enum.PartType.Ball
					table.insert(f.debris, {
						p = p, pos = f.centre + d * 0.5, taille = sz, t0 = t, vie = hasard(1.1, 1.55),
						v = d * hasard(3, 8), axe = dirHasard(), w = 3, rot = CFrame.new(),
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 5.4 * (1 - out3(seg(tc, 0, 0.55)))
		if f.coeur then
			local u = seg(tc, 0, 0.30)
			if u >= 1 then f.coeur:Destroy(); f.coeur = nil
			else f.coeur.Size = Vector3.one * (0.4 + 4.8 * out3(u)); f.coeur.Transparency = 0.05 + 0.95 * u end
		end
		local parts, cfs = {}, {}
		if f.eq1 then
			local u = seg(tc, 0, 0.72)
			if u >= 1 then detruireListe(f.eq1); f.eq1 = nil
			else poserAnneau(f.eq1, f.eqCF1 * CFrame.Angles(0, tc * 2.5, 0), 0.7 + 7.2 * out3(u), 0.14 * (1 - u * 0.6), 0.10, 0.06 + 0.94 * u, parts, cfs) end
		end
		if f.eq2 then
			local u = seg(tc, 0, 0.85)
			if u >= 1 then detruireListe(f.eq2); f.eq2 = nil
			else poserAnneau(f.eq2, f.eqCF2 * CFrame.Angles(0, -tc * 2.0, 0), 0.5 + 5.8 * out3(u), 0.12 * (1 - u * 0.6), 0.08, 0.10 + 0.90 * u, parts, cfs) end
		end
		if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
		majDebrisPhysiques(f, t, dt, 0.0, 2.2, nil)
	end,
}

---------------------------------------------------------------------------
-- 10) FROSTWYRM — GLACIAL SHATTER (gel rampant + 8 pics de glacier -> éclatement cristallin)
---------------------------------------------------------------------------
HANDLERS.Frostwyrm = {
	init = function(f)
		local GLACE = Color3.fromRGB(168, 224, 255)
		local CRYO = Color3.fromRGB(84, 198, 255)
		f.col1, f.col2 = GLACE, CRYO
		f.givreSol = nouvellePiece("Part", Vector3.new(0.06, 0.8, 0.8), CFrame.new(f.centre.X, f.solY + 0.03, f.centre.Z) * VERTICAL, GLACE, Enum.Material.Ice, f.dossier, 0.15)
		f.givreSol.Shape = Enum.PartType.Cylinder
		f.pics = {}
		for i = 1, 8 do
			local a = (i - 1) * (math.pi / 4) + hasard(-0.12, 0.12)
			local dist = hasard(1.15, 1.95)
			local hMax = hasard(2.2, 4.4)
			local p = nouvellePiece("WedgePart", Vector3.new(0.42, 0.2, 0.68), CFrame.new(f.centre.X, f.solY, f.centre.Z), (i % 2 == 0) and GLACE or CRYO, Enum.Material.Ice, f.dossier, 0.18)
			table.insert(f.pics, { p = p, a = a, dist = dist, hMax = hMax, tilt = math.rad(hasard(16, 30)), t0 = (i - 1) * 0.045 })
		end
		f.contour.OutlineColor = CRYO
		f.contour.FillColor = GLACE
		f.lumiere.Color = CRYO
		f.neige = emetteur(f.ancre, {
			Color = ColorSequence.new(BLANC, GLACE), LightEmission = 0.65,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.30), NumberSequenceKeypoint.new(1, 0) }),
			Lifetime = NumberRange.new(0.8, 1.5), Speed = NumberRange.new(5, 14), Drag = 3.2,
			Acceleration = Vector3.new(0, -5, 0), Shape = Enum.ParticleEmitterShape.Sphere,
		})
	end,
	maj = function(f, t, dt)
		local cl = f.climax
		if not f.eclate then
			local uGel = io3(seg(t, 0, 0.62))
			local hGel = f.bas + (f.haut - f.bas) * uGel
			local shiver = seg(t, 0.72, cl) * 0.035
			local parts, cfs = {}, {}
			for _, e in ipairs(f.pieces) do
				if e.p and e.p:IsDescendantOf(workspace) then
					if not e.gele and e.cf0.Position.Y <= hGel then
						e.gele = true
						pcall(function()
							e.p.Material = Enum.Material.Ice
							e.p.Color = f.col1
							e.p.Transparency = 0.22
						end)
					end
					if shiver > 0 then
						table.insert(parts, e.p)
						table.insert(cfs, e.cf0 + Vector3.new(hasard(-shiver, shiver), 0, hasard(-shiver, shiver)))
					end
				end
			end
			for _, pc in ipairs(f.pics) do
				local u = outBack(seg(t, pc.t0, pc.t0 + 0.30), 1.3)
				local h = math.max(0.12, pc.hMax * u)
				pc.p.Size = Vector3.new(0.40, h, 0.65)
				local px = f.centre.X + math.cos(pc.a) * pc.dist
				local pz = f.centre.Z + math.sin(pc.a) * pc.dist
				table.insert(parts, pc.p)
				table.insert(cfs, CFrame.new(px, f.solY + h * 0.42, pz) * CFrame.Angles(0, -pc.a, 0) * CFrame.Angles(0, 0, -pc.tilt))
			end
			if f.givreSol then
				local d = 0.8 + 5.6 * out3(seg(t, 0, 0.55))
				f.givreSol.Size = Vector3.new(0.06, d, d)
			end
			f.contour.FillTransparency = 0.72 - 0.48 * uGel
			f.lumiere.Brightness = 1.0 + 2.8 * uGel
			if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
			if t >= cl then
				f.eclate = true
				cacherCorps(f.modele)
				f.contour:Destroy()
				for _, pc in ipairs(f.pics) do pc.p:Destroy() end; f.pics = nil
				f.neige:Emit(50)
				for i = 1, 34 do
					local pos = f.centre + Vector3.new(hasard(-1.2, 1.2), hasard(-1.8, 1.8), hasard(-1.2, 1.2))
					local sz = Vector3.new(hasard(0.16, 0.38), hasard(0.22, 0.55), hasard(0.18, 0.48))
					local estBril = (i % 4 == 0)
					local p = nouvellePiece("WedgePart", sz, CFrame.new(pos), estBril and BLANC or ((i % 2 == 0) and f.col1 or f.col2),
						estBril and Enum.Material.Neon or Enum.Material.Ice, f.dossier, estBril and 0.08 or 0.18)
					local dir = ((pos - f.centre) * Vector3.new(1, 0, 1))
					dir = dir.Magnitude > 0.05 and dir.Unit or dirHasard()
					table.insert(f.debris, {
						p = p, pos = pos, taille = sz, t0 = t, vie = hasard(0.95, 1.52), baseT = 0.18,
						v = dir * hasard(8, 17) + Vector3.new(0, hasard(5, 13), 0) + f.dirBalle * 4,
						axe = dirHasard(), w = hasard(7, 16), rot = CFrame.fromOrientation(hasard(0, 6), hasard(0, 6), hasard(0, 6)),
					})
				end
			end
			return
		end
		local tc = t - cl
		f.lumiere.Brightness = 4.4 * (1 - out3(seg(tc, 0, 0.45)))
		if f.givreSol then
			local u = seg(tc, 0.15, 1.45)
			if u >= 1 then f.givreSol:Destroy(); f.givreSol = nil
			else f.givreSol.Transparency = 0.18 + 0.82 * u end
		end
		majDebrisPhysiques(f, t, dt, 38, 1.0, 0.40)
	end,
}

---------------------------------------------------------------------------
-- POINT D'ENTRÉE UNIFIÉ (appelé par Finishers.client.lua)
---------------------------------------------------------------------------
local function majCommun(f, t, dt)
	majAudioSecours(f, t)
	local h = HANDLERS[f.cle]
	if h and h.maj then h.maj(f, t, dt) end
end

function M.demarrer(nomFinisher, modele, impact, posTueur, tete, couleur, tueur, serie, dossierEffets)
	-- Compatibilité ancienne signature (si 1er arg = Instance modele)
	if typeof(nomFinisher) == "Instance" then
		dossierEffets = serie
		serie = tueur
		tueur = couleur
		couleur = tete
		tete = posTueur
		posTueur = impact
		impact = modele
		modele = nomFinisher
		nomFinisher = "Epic_Astral"
	end
	local cle = M.cleDe(nomFinisher)
	local h = HANDLERS[cle] or HANDLERS.Astral
	local tim = TIMINGS[cle] or TIMINGS.Astral
	local torse = torseDe(modele)
	if not torse then return nil end

	local centre = torse.Position
	local estTueur = (tueur == joueur)
	local volAudible = volumeEffets() * attenDistance(centre, estTueur)

	local dossier = Instance.new("Folder")
	dossier.Name = "FinisherEpic_" .. cle
	dossier.Parent = dossierEffets

	local pieces = {}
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
	local bas = minY < math.huge and minY or (centre.Y - 2.6)
	local haut = maxY > -math.huge and maxY or (centre.Y + 2.4)

	local dir = posTueur and (centre - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	local dirBalle = dir.Magnitude > 0.01 and dir.Unit or Vector3.zero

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
	local solY = sol and (sol.Position.Y + 0.05) or (bas + 0.05)

	local contour = Instance.new("Highlight")
	contour.Adornee = modele
	contour.DepthMode = Enum.HighlightDepthMode.Occluded
	contour.OutlineTransparency = 0.06
	contour.FillTransparency = 0.65
	contour.Parent = dossier

	local ancre = nouvellePiece("Part", Vector3.new(1.8, 3.8, 1.8), CFrame.new(centre), BLANC, Enum.Material.SmoothPlastic, dossier, 1)
	local lumiere = Instance.new("PointLight")
	lumiere.Range = 13
	lumiere.Brightness = 1.2
	lumiere.Shadows = false
	lumiere.Parent = ancre

	local f = {
		cle = cle,
		t0 = os.clock(),
		vitesse = math.clamp(tonumber(joueur and joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		climax = tim.climax,
		fin = tim.fin,
		maj = majCommun,
		dossier = dossier,
		modele = modele,
		pieces = pieces,
		debris = {},
		centre = centre,
		cfTorse = torse.CFrame,
		posTueur = posTueur,
		bas = bas,
		haut = haut,
		solY = solY,
		dirBalle = dirBalle,
		volAudible = volAudible,
		contour = contour,
		ancre = ancre,
		lumiere = lumiere,
		eclate = false,
	}

	if h and h.init then h.init(f) end
	lancerAudio(f)
	return f
end

return M
