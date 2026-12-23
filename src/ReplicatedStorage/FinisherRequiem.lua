--[[
	SIX SHOTS — FINISHER LÉGENDAIRE « REQUIEM » (Reliquaire Gothique Maudit)
	ModuleScript « FinisherRequiem » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers
	(nom = "Requiem") et par ClientLobby/Vitrine (MODULE_SPECIAL.Requiem = "FinisherRequiem").

	Tout est 100 % LOCAL, visuel, CanCollide/CanQuery/CanTouch = false (aucun blocage gameplay),
	Highlight DepthMode.Occluded, nettoyage garanti à la fin.

	FINISHER NORMAL (3,10 s) — « VERDICT DES ÂMES » (calé sur RQ_Finisher.wav) :
	  0,00       Sceau octogonal d'obsidienne & étoile gothique au sol + étreinte spectrale sur la victime
	  0,12-0,92  6 serres-arches gothiques d'obsidienne et d'argent surgissent en voûte autour de la victime
	  0,92-1,58  Lévitation de la victime + 3 anneaux d'argent contrarotatifs ; suspension dramatique avant le coup
	  1,62       GLAS : les 6 arches claquent vers l'intérieur, onde de choc, la victime est engloutie dans le sceau
	             tandis qu'une gerbe d'âmes améthyste s'élève dans l'air (1,62 -> 3,10 s)

	FINISHER SPÉCIAL 5+ (3,90 s) — « CATHÉDRALE DU REQUIEM » (calé sur RQ_Finisher_Special.wav) :
	  0,00-0,85  Sanctuaire octogonal géant + 8 piliers cathédrale d'obsidienne et d'argent surgissent autour
	  0,55-1,06  La grande Cloche Sépulcrale 3D (`ReplicatedStorage.RequiemCloche`) descend de la brume au-dessus
	  1,10 / 1,50 / 1,90  TROIS GLAS SOLENNELS : la cloche et son battant oscillent, 3 ondes de choc améthyste !
	  2,25       GRAND EFFONDREMENT ABYSSAL : rayon d'abysse, disparition de la victime, constellation d'âmes (2,25-3,90 s)
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")

local joueur = Players.LocalPlayer

-- Palette gothique sépulcrale Requiem
local OBSIDIENNE   = Color3.fromRGB(28, 25, 38)
local FER_SOMBRE   = Color3.fromRGB(46, 42, 60)
local ARGENT_VIEIL = Color3.fromRGB(168, 172, 194)
local AME_SOMBRE   = Color3.fromRGB(82, 20, 198)
local AME_ROYALE   = Color3.fromRGB(130, 42, 255)
local AME_VIVE     = Color3.fromRGB(196, 128, 255)
local AME_BLANCHE  = Color3.fromRGB(242, 224, 255)
local BRUME_NOIRE  = Color3.fromRGB(22, 14, 36)
local LOIN         = CFrame.new(0, -5000, 0)
local HAUT         = Vector3.yAxis

-- Instants clés (verrouillés sur audio/requiem/requiem_sons.py)
local NORMAL = {
	special = false,
	ARCHES = { 0.06, 0.56 },
	LEVITE = { 0.50, 1.04 },
	GLAS = 1.08,
	FIN = 2.15,
	SON = "rbxassetid://114840765631889", -- RQ_Finisher.wav (2,15 s)
}
local SPECIAL = {
	special = true,
	PILIERS = { 0.03, 0.52 },
	DESCENTE = { 0.36, 0.72 },
	GLAS = { 0.76, 1.06, 1.36 },
	EFFONDRE = 1.62,
	FIN = 2.80,
	SON = "rbxassetid://134646282061555", -- RQ_Finisher_Special.wav (2,80 s)
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL
M.SERIE_SPECIAL = 5

local SECOURS = {
	WHOOSH = "rbxassetid://9119467553",
	CLUNK = "rbxassetid://9125626478",
	CLAC = "rbxassetid://16480551554",
}
local function sonsSecours(C)
	if not C.special then
		return {
			{ 0.00, SECOURS.CLUNK, 0.45, 0.52, 0.6 },
			{ 0.18, SECOURS.WHOOSH, 0.40, 0.48, 1.1 },
			{ C.GLAS, SECOURS.CLUNK, 0.72, 0.44, 1.0 },
			{ C.GLAS + 0.02, SECOURS.CLAC, 0.55, 0.62, 0.5 },
		}
	end
	local l = {
		{ 0.00, SECOURS.CLUNK, 0.52, 0.45, 0.7 },
		{ 0.55, SECOURS.WHOOSH, 0.45, 0.42, 0.8 },
		{ C.EFFONDRE, SECOURS.CLUNK, 0.80, 0.40, 1.2 },
		{ C.EFFONDRE + 0.02, SECOURS.WHOOSH, 0.55, 0.58, 1.0 },
	}
	for i, tg in ipairs(C.GLAS) do
		table.insert(l, { tg, SECOURS.CLUNK, 0.55 + 0.06 * i, 0.58 - 0.05 * i, 0.55 })
	end
	table.sort(l, function(a, b) return a[1] < b[1] end)
	return l
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function outBack(x, s) s = s or 1.4 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end
local function pic(x, m, d)
	if x <= 0 then return 0 end
	if x < m then return out3(x / m) end
	return 1 - doux(math.clamp((x - m) / d, 0, 1))
end
local function hasard(a, b) return a + math.random() * (b - a) end
local function nombre(a, b) return NumberRange.new(a, b) end
local function suite(...)
	local pts, args = {}, { ... }
	for i = 1, #args, 2 do table.insert(pts, NumberSequenceKeypoint.new(args[i], args[i + 1])) end
	return NumberSequence.new(pts)
end

local function piece(taille, cf, couleur, matiere, parent, forme)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = matiere
	if forme == "cyl" then
		p.Shape = Enum.PartType.Cylinder
	elseif forme == "ball" then
		p.Shape = Enum.PartType.Ball
	elseif forme == "wedge" then
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Wedge
		sm.Parent = p
	end
	p.Parent = parent
	return p
end

local function hote(cf, taille, parent)
	local p = piece(taille or Vector3.one * 0.2, cf, AME_ROYALE, Enum.Material.SmoothPlastic, parent)
	p.Transparency = 1
	return p
end

local function emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end

---------------------------------------------------------------------------
-- SONS (2D plein pour le tueur, atténué avec la distance pour les autres)
---------------------------------------------------------------------------
local dossierSons = SoundService:FindFirstChild("FinisherRequiemCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "FinisherRequiemCache"
	dossierSons.Parent = SoundService
end
local modeles = {}
local function modeleSon(id)
	local m = modeles[id]
	if not (m and m.Parent) then
		m = Instance.new("Sound")
		m.SoundId = id
		m.Volume = 0
		m.Parent = dossierSons
		modeles[id] = m
	end
	return m
end
task.spawn(function()
	local liste = {}
	for _, id in ipairs({ NORMAL.SON, SPECIAL.SON }) do
		if id ~= "rbxassetid://0" then table.insert(liste, modeleSon(id)) end
	end
	for _, id in pairs(SECOURS) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)
local function jouerSon(id, volume, vitesse, duree)
	local s = modeleSon(id):Clone()
	s.Name = "FinisherRequiem"
	s.Volume = volume
	s.PlaybackSpeed = vitesse or 1
	s.Parent = SoundService
	s:Play()
	if duree then
		task.delay(math.max(0, duree - 0.25), function()
			if s.Parent then TweenService:Create(s, TweenInfo.new(0.25), { Volume = 0 }):Play() end
		end)
	end
	Debris:AddItem(s, (duree or 5.0) + 0.15)
	return s
end
local function volumeEffets()
	local brut = joueur and joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return game:GetService("HttpService"):JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

function M.estSpecial(serie)
	return (tonumber(serie) or 0) >= M.SERIE_SPECIAL
end
function M.eclat(serie)
	return M.estSpecial(serie) and SPECIAL.EFFONDRE or NORMAL.GLAS
end

---------------------------------------------------------------------------
-- CORPS DE LA VICTIME : lévitation hypnotique, teinte obsidienne/améthyste, disparition abyssale
---------------------------------------------------------------------------
local function preparerCorps(f, modele)
	local membres, decals, vetements = {}, {}, {}
	local bas, haut = math.huge, -math.huge
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
			d.Anchored = true
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			table.insert(membres, { p = d, cf0 = d.CFrame, t0 = d.Transparency, c0 = d.Color })
		elseif d:IsA("Decal") and d.Transparency < 0.95 then
			table.insert(decals, { p = d, t0 = d.Transparency })
		elseif d:IsA("Clothing") then
			table.insert(vetements, { p = d, c0 = d.Color3 })
		end
	end
	if bas == math.huge then return false end
	f.membres, f.decals, f.vetements = membres, decals, vetements
	f.bas, f.haut = bas, haut

	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = AME_SOMBRE
	hl.OutlineColor = AME_VIVE
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.voile = hl
	return true
end

local function majCorps(f, t, levY, tiltRad, dispT, secousse)
	if f.disparu then return end
	if t >= dispT then
		f.disparu = true
		for _, m in ipairs(f.membres) do m.p.Transparency = 1 end
		for _, d in ipairs(f.decals) do d.p.Transparency = 1 end
		if f.voile then f.voile.FillTransparency = 1; f.voile.OutlineTransparency = 1 end
		return
	end
	-- Lévitation rigide de tout le corps autour de son centre + légère inclinaison vers l'arrière (comme saisi par l'abysse)
	local pivot = CFrame.new(f.centre)
	local depl = CFrame.new(0, levY, 0) * CFrame.Angles(tiltRad, math.sin(t * 2.4) * 0.08, math.cos(t * 1.9) * 0.05)
	if secousse and secousse > 0.001 then
		depl = depl * CFrame.new(hasard(-secousse, secousse), hasard(-secousse, secousse), hasard(-secousse, secousse))
	end
	local matCorps = pivot * depl * pivot:Inverse()

	local sombre = doux(seg(t, 0.15, dispT - 0.15))
	for _, m in ipairs(f.membres) do
		table.insert(f.bulkP, m.p)
		table.insert(f.bulkC, matCorps * m.cf0)
		m.p.Color = m.c0:Lerp(OBSIDIENNE, sombre * 0.85)
	end
	for _, v in ipairs(f.vetements) do
		v.p.Color3 = v.c0:Lerp(OBSIDIENNE, sombre * 0.85)
	end
	if f.voile then
		local a = out3(seg(t, 0, 0.22))
		local pulse = 0.5 + 0.5 * math.sin(t * 9.5)
		local preDrop = seg(t, dispT - 0.25, dispT)
		f.voile.FillColor = AME_SOMBRE:Lerp(AME_ROYALE, 0.30 * pulse + 0.55 * preDrop)
		f.voile.FillTransparency = 1 - (0.30 + 0.24 * preDrop) * a
		f.voile.OutlineColor = AME_ROYALE:Lerp(AME_VIVE, 0.35 * pulse + 0.55 * preDrop)
		f.voile.OutlineTransparency = 1 - (0.82 + 0.16 * preDrop) * a
	end
end

---------------------------------------------------------------------------
-- ÉLÉMENTS ARCHITECTURAUX GOTHIQUES COMMUNS (Sceau octogonal, Onde, Éclats d'âmes)
---------------------------------------------------------------------------
local function construireSceau(f, rayon)
	local sc = { r = rayon, barres = {}, etoile = {} }
	-- 8 segments d'obsidienne + bordure intérieure améthyste formant un octogone cathédrale
	local n = 8
	local corde = 2 * rayon * math.sin(math.pi / n) * 1.04
	for i = 1, n do
		local a = (i - 1) / n * math.pi * 2
		local obs = piece(Vector3.new(corde, 0.14, 0.42), LOIN, OBSIDIENNE, Enum.Material.Metal, f.dossier)
		local lueur = piece(Vector3.new(corde * 0.92, 0.17, 0.14), LOIN, AME_ROYALE, Enum.Material.Neon, f.dossier)
		table.insert(sc.barres, { obs = obs, lueur = lueur, a = a })
	end
	-- Étoile gothique 4 pointes au cœur du sceau (écho direct à Ame_Sceau du Sheriff Requiem !)
	for i = 1, 4 do
		local a = (i - 1) * math.pi / 2
		local br = piece(Vector3.new(0.26, 0.16, rayon * 1.45), LOIN, AME_ROYALE, Enum.Material.Neon, f.dossier)
		table.insert(sc.etoile, { p = br, a = a })
	end
	-- Disque d'abysse sombre au centre du sceau
	sc.abysse = piece(Vector3.new(0.06, rayon * 1.75, rayon * 1.75), LOIN, Color3.fromRGB(10, 6, 18), Enum.Material.SmoothPlastic, f.dossier, "cyl")
	sc.abysse.Transparency = 1
	return sc
end

local function majSceau(f, sc, t, alpha, rot, eclat)
	local r = sc.r * math.max(0.05, alpha)
	local cy = f.ySol + 0.04
	local colN = AME_ROYALE:Lerp(AME_BLANCHE, math.clamp(eclat, 0, 1))
	local tr = 1 - math.clamp(alpha, 0, 1)
	for _, b in ipairs(sc.barres) do
		local ang = b.a + rot
		local pos = Vector3.new(f.centre.X + math.cos(ang) * r, cy, f.centre.Z + math.sin(ang) * r)
		local cf = CFrame.new(pos) * CFrame.Angles(0, -ang + math.pi / 2, 0)
		b.obs.Transparency = tr
		b.lueur.Transparency = tr
		b.lueur.Color = colN
		table.insert(f.bulkP, b.obs); table.insert(f.bulkC, cf)
		table.insert(f.bulkP, b.lueur); table.insert(f.bulkC, cf * CFrame.new(0, 0.02, -0.18))
	end
	for _, e in ipairs(sc.etoile) do
		local ang = e.a - rot * 1.35
		e.p.Transparency = tr
		e.p.Color = colN
		e.p.Size = Vector3.new(0.22 + 0.18 * eclat, 0.15, math.max(0.1, r * 1.48))
		table.insert(f.bulkP, e.p)
		table.insert(f.bulkC, CFrame.new(f.centre.X, cy + 0.03, f.centre.Z) * CFrame.Angles(0, ang, 0))
	end
	sc.abysse.Transparency = 1 - 0.88 * math.clamp(alpha, 0, 1)
	sc.abysse.Size = Vector3.new(0.06, math.max(0.2, r * 1.82), math.max(0.2, r * 1.82))
	table.insert(f.bulkP, sc.abysse)
	table.insert(f.bulkC, CFrame.new(f.centre.X, cy - 0.01, f.centre.Z) * CFrame.Angles(0, 0, math.pi / 2))
end

-- Onde de choc CREUSE (anneau dodécagonal net en améthyste royale, ne masque JAMAIS la cloche ni le sol)
local ONDE_SEGS = 12
local function creerOnde(f)
	local segs = {}
	for i = 1, ONDE_SEGS do
		local a = (i - 1) / ONDE_SEGS * math.pi * 2
		local p = piece(Vector3.new(0.4, 0.14, 0.24), LOIN, AME_ROYALE, Enum.Material.Neon, f.dossier)
		p.Transparency = 1
		table.insert(segs, { p = p, a = a })
	end
	return { segs = segs, cache = true }
end
local function majOnde(f, o, dtOnde, rMax, duree, yPos)
	if dtOnde < 0 or dtOnde > duree then
		if not o.cache then
			o.cache = true
			for _, s in ipairs(o.segs) do s.p.Transparency = 1 end
		end
		return
	end
	o.cache = false
	local u = dtOnde / duree
	local r = 0.9 + rMax * out3(u)
	local corde = 2 * r * math.sin(math.pi / ONDE_SEGS) * 1.07
	local h = 0.16 * (1 - u * 0.45)
	local ep = 0.28 * (1 - u * 0.40)
	local col = AME_VIVE:Lerp(AME_SOMBRE, out3(u))
	local tr = 0.26 + 0.74 * (u ^ 0.85)
	for _, s in ipairs(o.segs) do
		local px = f.centre.X + math.cos(s.a) * r
		local pz = f.centre.Z + math.sin(s.a) * r
		s.p.Size = Vector3.new(corde, h, ep)
		s.p.Color = col
		s.p.Transparency = tr
		table.insert(f.bulkP, s.p)
		table.insert(f.bulkC, CFrame.new(px, yPos, pz) * CFrame.Angles(0, -s.a + math.pi / 2, 0))
	end
end

---------------------------------------------------------------------------
-- CLOCHE SÉPULCRALE 3D (`ReplicatedStorage.RequiemCloche`, Finisher Spécial 5+)
---------------------------------------------------------------------------
local function preparerCloche(f, echelle)
	local modeleSrc = ReplicatedStorage:FindFirstChild("RequiemCloche")
	if not modeleSrc then return nil end
	local cl = modeleSrc:Clone()
	cl.Name = "ClocheRequiemFx"
	for _, p in ipairs(cl:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		end
	end
	-- Redimensionner proprement autour de Marqueur_Pivot
	local mPivot = cl:FindFirstChild("Marqueur_Pivot")
	local mAxeB = cl:FindFirstChild("Marqueur_AxeBattant")
	local mBouche = cl:FindFirstChild("Marqueur_Bouche")
	local p0 = mPivot and mPivot.Position or cl:GetPivot().Position
	local hautMesure = (mPivot and mBouche) and math.max((mPivot.Position - mBouche.Position).Magnitude, 0.2) or 1.0
	local k = echelle / hautMesure

	local corps, battant, runes = {}, {}, {}
	local pAxeB = mAxeB and ((mAxeB.Position - p0) * k) or Vector3.new(0, -0.26 * echelle, 0)
	local pBouche = mBouche and ((mBouche.Position - p0) * k) or Vector3.new(0, -0.92 * echelle, 0)

	for _, d in ipairs(cl:GetDescendants()) do
		if d:IsA("BasePart") then
			if d.Name:sub(1, 9) == "Marqueur_" then
				d.Transparency = 1
			else
				local relPos = (d.Position - p0) * k
				d.Size = d.Size * k
				local cfRel = CFrame.new(relPos) * d.CFrame.Rotation
				local rec = { p = d, cfRel = cfRel }
				if d.Name == "Cloche_Battant" then
					rec.cfRelB = CFrame.new(relPos - pAxeB) * d.CFrame.Rotation
					table.insert(battant, rec)
					table.insert(runes, d)
				else
					table.insert(corps, rec)
					if d.Name == "Cloche_Runes" then table.insert(runes, d) end
				end
			end
		end
	end
	cl.Parent = f.dossier
	-- Chaîne spectrale d'argent reliant la cloche au ciel
	local chaine = piece(Vector3.new(0.28, 22, 0.28), LOIN, ARGENT_VIEIL, Enum.Material.Metal, f.dossier)
	return { modele = cl, corps = corps, battant = battant, runes = runes, pAxeB = pAxeB, pBouche = pBouche, chaine = chaine }
end

local function majCloche(f, cl, cfPivot, angleCloche, angleBattant, transp, eclat)
	if not cl then return end
	local rotC = cfPivot * CFrame.Angles(0, 0, angleCloche)
	local colR = AME_ROYALE:Lerp(AME_VIVE, math.clamp(eclat * 0.78, 0, 1))
	for _, r in ipairs(cl.corps) do
		r.p.Transparency = transp
		table.insert(f.bulkP, r.p)
		table.insert(f.bulkC, rotC * r.cfRel)
	end
	local pivB = rotC * CFrame.new(cl.pAxeB) * CFrame.Angles(0, 0, angleBattant)
	for _, r in ipairs(cl.battant) do
		r.p.Transparency = transp
		table.insert(f.bulkP, r.p)
		table.insert(f.bulkC, pivB * r.cfRelB)
	end
	for _, p in ipairs(cl.runes) do p.Color = colR end
	cl.chaine.Transparency = math.clamp(transp + 0.15, 0, 1)
	table.insert(f.bulkP, cl.chaine)
	table.insert(f.bulkC, cfPivot * CFrame.new(0, 11, 0))
end

---------------------------------------------------------------------------
-- BOUCLE NORMAL : « VERDICT DES ÂMES » (3,10 s)
---------------------------------------------------------------------------
local function majNormal(f, t)
	local C = f.C
	local appar = out3(seg(t, 0.0, 0.18))
	local dispar = doux(seg(t, C.FIN - 0.40, C.FIN))
	local alphaSceau = appar * (1 - dispar)
	local eclatGlas = pic(t - C.GLAS, 0.025, 0.42)

	-- 1) Sceau octogonal au sol
	majSceau(f, f.sceau, t, alphaSceau, t * 0.65, eclatGlas * 0.72)

	-- 2) 6 serres-arches gothiques d'obsidienne ancrées au bord du sceau : s'ouvrent puis se referment en voûte au Glas !
	local rBase = 5.0 * f.force
	local claque = outBack(seg(t, C.GLAS - 0.04, C.GLAS + 0.06), 1.15)
	local retrait = in2(seg(t, C.GLAS + 0.34, C.FIN - 0.12))
	for i, ar in ipairs(f.arches) do
		local tDeb = C.ARCHES[1] + (i - 1) * 0.055
		local pMont = outBack(seg(t, tDeb, tDeb + 0.24), 1.05) * (1 - retrait)
		local h = (6.6 * f.force) * math.max(0.05, pMont)
		-- Pivot au pied de chaque serre : inclinée vers l'extérieur (-10°), puis s'abat vers le centre (+42°) en cage reliquaire
		local incl = math.rad(-10 + 52 * claque)
		local pied = Vector3.new(f.centre.X + math.cos(ar.a) * rBase, f.ySol - 2.6 * retrait, f.centre.Z + math.sin(ar.a) * rBase)
		local piedCF = CFrame.lookAt(pied, Vector3.new(f.centre.X, pied.Y, f.centre.Z)) * CFrame.Angles(-incl, 0, 0)
		local baseCF = piedCF * CFrame.new(0, h * 0.5, 0)
		local trA = 1 - math.clamp(pMont * 1.4, 0, 1)
		ar.corps.Size = Vector3.new(0.56, h, 0.76)
		ar.corps.Transparency = trA
		ar.veine.Size = Vector3.new(0.12, h * 0.86, 0.14)
		ar.veine.Color = AME_ROYALE:Lerp(AME_VIVE, eclatGlas * 0.75)
		ar.veine.Transparency = trA
		ar.pointe.Transparency = trA
		table.insert(f.bulkP, ar.corps); table.insert(f.bulkC, baseCF)
		table.insert(f.bulkP, ar.veine); table.insert(f.bulkC, baseCF * CFrame.new(0, 0, -0.36))
		table.insert(f.bulkP, ar.pointe); table.insert(f.bulkC, baseCF * CFrame.new(0, h * 0.50 + 0.55, -0.14) * CFrame.Angles(math.rad(-26), 0, 0))
	end

	-- 3) 3 anneaux continus d'argent vieilli & obsidienne contrarotatifs (astrolabe reliquaire)
	local levP = out3(seg(t, C.LEVITE[1], C.LEVITE[2] - 0.10))
	local resserre = in2(seg(t, C.GLAS - 0.18, C.GLAS))
	local levY = 3.1 * levP * (1 - in2(seg(t, C.GLAS - 0.05, C.GLAS)))
	local yC = f.centre.Y + levY
	local alphaAnn = out3(seg(t, 0.28, 0.56)) * (1 - out3(seg(t, C.GLAS, C.GLAS + 0.18)))
	for i, an in ipairs(f.anneaux) do
		local rAn = (2.55 + 0.42 * i) * (1 - 0.62 * resserre) * math.max(0.12, alphaAnn)
		local corde = 2 * rAn * math.sin(math.pi / #an.segs) * 1.07
		local vit = (i % 2 == 0 and -1 or 1) * (2.8 + 0.85 * i) * (1 - 0.65 * seg(t, C.GLAS - 0.22, C.GLAS - 0.04))
		local rotA = CFrame.Angles(an.tx + t * vit * 0.42, t * vit, an.tz)
		local cfA = CFrame.new(f.centre.X, yC, f.centre.Z) * rotA
		for _, segP in ipairs(an.segs) do
			segP.p.Size = Vector3.new(corde, segP.neon and 0.13 or 0.11, segP.neon and 0.14 or 0.12)
			segP.p.Transparency = 1 - alphaAnn * 0.96
			segP.p.Color = segP.neon and AME_ROYALE:Lerp(AME_VIVE, eclatGlas * 0.7) or ARGENT_VIEIL
			table.insert(f.bulkP, segP.p)
			table.insert(f.bulkC, cfA * CFrame.Angles(0, segP.a, 0) * CFrame.new(0, 0, -rAn))
		end
	end

	-- 4) Corps en lévitation -> englouti au Glas (1,08 s)
	majCorps(f, t, levY, math.rad(-18 * levP), C.GLAS, 0.10 * resserre)

	-- 5) Climax à 1,08 s : onde creuse améthyste + double colonne d'abysse (ombre externe + cœur royal) + gerbe d'âmes
	majOnde(f, f.onde1, t - C.GLAS, 12.5 * f.force, 0.62, f.ySol + 0.14)
	local dG = t - C.GLAS
	if dG >= 0 and dG < 0.88 then
		if not f.glasBurst then
			f.glasBurst = true
			f.amesBurst:Emit(math.floor(46 * f.lod))
			f.brumeBurst:Emit(math.floor(24 * f.lod))
		end
		local hP = 18 * f.force * out3(seg(dG, 0, 0.14))
		local rCore = (0.58 * (1 - 0.72 * seg(dG, 0.06, 0.62))) * f.force
		local rOmb = (1.55 * (1 - 0.65 * seg(dG, 0.06, 0.68))) * f.force
		local cfPil = CFrame.new(f.centre.X, f.ySol + hP * 0.5, f.centre.Z) * CFrame.Angles(0, 0, math.pi / 2)
		f.pilierAme.Size = Vector3.new(math.max(hP, 0.2), math.max(rCore * 2, 0.08), math.max(rCore * 2, 0.08))
		f.pilierAme.Color = AME_VIVE:Lerp(AME_ROYALE, seg(dG, 0.03, 0.34))
		f.pilierAme.Transparency = 0.28 + 0.72 * seg(dG, 0.08, 0.68)
		f.pilierOmbre.Size = Vector3.new(math.max(hP, 0.2), math.max(rOmb * 2, 0.1), math.max(rOmb * 2, 0.1))
		f.pilierOmbre.Transparency = 0.44 + 0.56 * seg(dG, 0.10, 0.72)
		table.insert(f.bulkP, f.pilierAme); table.insert(f.bulkC, cfPil)
		table.insert(f.bulkP, f.pilierOmbre); table.insert(f.bulkC, cfPil)
	elseif f.pilierAme.Transparency < 1 then
		f.pilierAme.Transparency = 1
		f.pilierOmbre.Transparency = 1
	end
	f.brumeSol.Enabled = t < C.FIN - 0.35
	f.lumiere.Brightness = (1.6 + 3.2 * eclatGlas) * alphaSceau
end

---------------------------------------------------------------------------
-- BOUCLE SPÉCIAL 5+ : « CATHÉDRALE DU REQUIEM » (2,80 s)
---------------------------------------------------------------------------
local function majSpecial(f, t)
	local C = f.C
	local appar = out3(seg(t, 0.0, 0.20))
	local dispar = doux(seg(t, C.FIN - 0.45, C.FIN))
	local alphaSceau = appar * (1 - dispar)

	-- Impulsions des 3 glas (0,76 / 1,06 / 1,36 s) + grand effondrement (1,62 s)
	local eclat = pic(t - C.EFFONDRE, 0.03, 0.55)
	for i, tg in ipairs(C.GLAS) do
		eclat = math.max(eclat, (0.65 + 0.12 * i) * pic(t - tg, 0.02, 0.24))
	end

	-- 1) Sanctuaire octogonal géant
	majSceau(f, f.sceau, t, alphaSceau, t * 0.52, eclat * 0.72)

	-- 2) 8 piliers cathédrale surgissant autour de l'arène (0,03 -> 0,52 s) puis se dissolvant après 1,76 s
	local rPil = 9.0 * f.force
	local dissPil = in2(seg(t, C.EFFONDRE + 0.14, C.FIN - 0.18))
	for i, pl in ipairs(f.piliers) do
		local t0 = C.PILIERS[1] + (i - 1) * 0.045
		local m = outBack(seg(t, t0, t0 + 0.26), 1.0) * (1 - dissPil)
		local h = (12.8 * f.force) * math.max(0.05, m)
		local pos = Vector3.new(f.centre.X + math.cos(pl.a) * rPil, f.ySol + h * 0.5 + 4.5 * dissPil, f.centre.Z + math.sin(pl.a) * rPil)
		local cf = CFrame.lookAt(pos, Vector3.new(f.centre.X, pos.Y, f.centre.Z))
		local tr = 1 - math.clamp(m * 1.4, 0, 1)
		pl.fust.Size = Vector3.new(1.10, h, 1.10)
		pl.fust.Transparency = tr
		pl.veine.Size = Vector3.new(0.16, h * 0.80, 0.16)
		pl.veine.Color = AME_ROYALE:Lerp(AME_VIVE, eclat * 0.72)
		pl.veine.Transparency = tr
		pl.fleche.Transparency = tr
		table.insert(f.bulkP, pl.fust); table.insert(f.bulkC, cf)
		table.insert(f.bulkP, pl.veine); table.insert(f.bulkC, cf * CFrame.new(0, 0, -0.50))
		table.insert(f.bulkP, pl.fleche); table.insert(f.bulkC, cf * CFrame.new(0, h * 0.5 + 1.0, 0))
	end

	-- 3) Descente et 3 glas solennels de la grande Cloche Sépulcrale 3D (`RequiemCloche`, 100 % cadrée au-dessus de la victime)
	local desc = out3(seg(t, C.DESCENTE[1], C.DESCENTE[2]))
	local remonte = in2(seg(t, C.EFFONDRE + 0.18, C.FIN - 0.15))
	-- Pivot couronne à ySol + 11,4 (bouche à ySol + 6,0) : cloche, étoiles gothiques et battant 100 % visibles à l'écran !
	local yCloche = f.ySol + 23.5 - 12.1 * desc + 14.5 * remonte
	-- Balancement réaliste de la cloche et du battant sur les 3 coups (0,76 / 1,06 / 1,36 s)
	local angC, angB = 0, 0
	for i, tg in ipairs(C.GLAS) do
		local signe = (i % 2 == 1) and 1 or -1
		local w = pic(t - (tg - 0.10), 0.10, 0.22)
		angC += signe * math.rad(16 + 4 * i) * w
		angB -= signe * math.rad(28 + 6 * i) * pic(t - (tg - 0.06), 0.06, 0.18)
		-- Déclencher onde creuse au niveau de la bouche + burst d'âmes à chaque glas
		if t >= tg and not f.glasFaits[i] then
			f.glasFaits[i] = true
			f.amesBurst:Emit(math.floor((20 + 6 * i) * f.lod))
		end
		majOnde(f, f.ondes[i], t - tg, (9.5 + 2.2 * i) * f.force, 0.48, f.ySol + 6.1)
	end
	local trCloche = 1 - out3(seg(t, C.DESCENTE[1], C.DESCENTE[1] + 0.18)) * (1 - remonte)
	majCloche(f, f.cloche, CFrame.new(f.centre.X, yCloche, f.centre.Z), angC, angB, trCloche, eclat)

	-- 4) Victime en lévitation progressive sous la bouche de la cloche -> engloutie à 1,62 s
	local levBase = 2.6 * out3(seg(t, 0.16, 1.40))
	local sec = 0.08 * eclat
	majCorps(f, t, levBase + 0.40 * eclat, math.rad(-20 * out3(seg(t, 0.22, 1.45))), C.EFFONDRE, sec)

	-- 5) Grand Effondrement Abyssal à 1,62 s : vortex d'abysse double couche + onde creuse au sol + constellation d'âmes
	local dE = t - C.EFFONDRE
	majOnde(f, f.ondeFinale, dE, 18.5 * f.force, 0.82, f.ySol + 0.18)
	if dE >= 0 and dE < 1.00 then
		if not f.effondreBurst then
			f.effondreBurst = true
			f.amesBurst:Emit(math.floor(72 * f.lod))
			f.brumeBurst:Emit(math.floor(36 * f.lod))
		end
		local hB = 24 * f.force * out3(seg(dE, 0, 0.12))
		local rCore = (0.92 * (1 - 0.78 * seg(dE, 0.06, 0.74))) * f.force
		local rOmb = (2.15 * (1 - 0.68 * seg(dE, 0.06, 0.78))) * f.force
		local cfPil = CFrame.new(f.centre.X, f.ySol + hB * 0.5, f.centre.Z) * CFrame.Angles(0, 0, math.pi / 2)
		f.pilierAme.Size = Vector3.new(math.max(hB, 0.2), math.max(rCore * 2, 0.08), math.max(rCore * 2, 0.08))
		f.pilierAme.Color = AME_VIVE:Lerp(AME_ROYALE, seg(dE, 0.04, 0.38))
		f.pilierAme.Transparency = 0.24 + 0.76 * seg(dE, 0.09, 0.80)
		f.pilierOmbre.Size = Vector3.new(math.max(hB, 0.2), math.max(rOmb * 2, 0.12), math.max(rOmb * 2, 0.12))
		f.pilierOmbre.Transparency = 0.40 + 0.60 * seg(dE, 0.11, 0.84)
		table.insert(f.bulkP, f.pilierAme); table.insert(f.bulkC, cfPil)
		table.insert(f.bulkP, f.pilierOmbre); table.insert(f.bulkC, cfPil)
	elseif f.pilierAme.Transparency < 1 then
		f.pilierAme.Transparency = 1
		f.pilierOmbre.Transparency = 1
	end
	f.brumeSol.Enabled = t < C.FIN - 0.35
	f.lumiere.Brightness = (2.0 + 3.8 * eclat) * alphaSceau
end

local function maj(f, t)
	f.bulkP, f.bulkC = {}, {}
	if f.secours then
		while f.iSon <= #f.secours and t >= f.secours[f.iSon][1] do
			local s = f.secours[f.iSon]
			jouerSon(s[2], s[3] * f.volume, s[4], s[5])
			f.iSon += 1
		end
	end
	if f.C.special then majSpecial(f, t) else majNormal(f, t) end
	if #f.bulkP > 0 then
		workspace:BulkMoveTo(f.bulkP, f.bulkC, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

---------------------------------------------------------------------------
-- DÉMARRAGE (`M.demarrer`)
---------------------------------------------------------------------------
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if typeof(modele) ~= "Instance" then return nil end
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso") or modele:FindFirstChild("HumanoidRootPart")
	if not torse then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local C = M.estSpecial(serie) and SPECIAL or NORMAL
	local cam = workspace.CurrentCamera
	local centreT = torse.Position
	local distance = cam and (cam.CFrame.Position - centreT).Magnitude or 0
	local plus = C.special and math.clamp(serie - 5, 0, 5) or 0
	local lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.45, 1) * ((distance > 140) and 0.55 or 1)

	local f = {
		t0 = os.clock(), modele = modele, C = C, serie = serie,
		force = 1 + 0.05 * plus, lod = lod,
		vitesse = math.clamp(tonumber(joueur and joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		fin = C.FIN, maj = maj, iSon = 1, bulkP = {}, bulkC = {}, glasFaits = {},
		volume = volumeEffets() * ((typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8) and 1
			or math.clamp(1 - (distance - 25) / 250, 0.28, 0.88)),
	}
	f.dossier = Instance.new("Folder")
	f.dossier.Name = C.special and "FinisherRequiemSpecial" or "FinisherRequiem"
	f.dossier.Parent = dossierParent or workspace
	f.centre = centreT

	if not preparerCorps(f, modele) then
		f.dossier:Destroy()
		return nil
	end
	f.centre = Vector3.new(centreT.X, (f.bas + f.haut) * 0.5, centreT.Z)

	-- Détection propre du sol (compatible arènes ET vitrine 3D)
	local params = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { cartes }
	else
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { modele, f.dossier }
	end
	local sol = workspace:Raycast(centreT, Vector3.new(0, -10, 0), params)
	f.ySol = sol and (sol.Position.Y + 0.03) or f.bas

	-- Lumière centrale améthyste
	local hLum = hote(CFrame.new(f.centre + HAUT * 2), nil, f.dossier)
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = AME_ROYALE
	f.lumiere.Range = C.special and 28 or 18
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = hLum

	-- Particules : brume sépulcrale au sol + gerbe d'âmes améthyste
	local hSol = hote(CFrame.new(f.centre.X, f.ySol + 0.35, f.centre.Z), Vector3.new(5.5, 0.4, 5.5) * f.force, f.dossier)
	f.brumeSol = emetteur(hSol, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		EmissionDirection = Enum.NormalId.Top,
		Color = ColorSequence.new(BRUME_NOIRE, Color3.fromRGB(72, 22, 146)),
		LightEmission = 0.25, Rate = math.floor(18 * lod),
		Lifetime = nombre(0.85, 1.5), Speed = nombre(1.2, 3.2), SpreadAngle = Vector2.new(35, 35),
		Acceleration = Vector3.new(0, 1.8, 0), Drag = 1.5, Rotation = nombre(0, 360), RotSpeed = nombre(-50, 50),
		Size = suite(0, 0.9 * f.force, 0.5, 2.2 * f.force, 1, 3.0 * f.force),
		Transparency = suite(0, 0.55, 0.4, 0.45, 1, 1),
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
	})
	f.brumeBurst = emetteur(hSol, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		EmissionDirection = Enum.NormalId.Top,
		Color = ColorSequence.new(Color3.fromRGB(54, 18, 112), BRUME_NOIRE),
		LightEmission = 0.3, Lifetime = nombre(0.9, 1.5),
		Speed = nombre(6 * f.force, 14 * f.force), SpreadAngle = Vector2.new(65, 65),
		Acceleration = Vector3.new(0, 4, 0), Drag = 2.6, Rotation = nombre(0, 360),
		Size = suite(0, 1.4 * f.force, 0.5, 3.2 * f.force, 1, 4.4 * f.force),
		Transparency = suite(0, 0.18, 0.5, 0.45, 1, 1),
	})
	f.amesBurst = emetteur(hSol, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		EmissionDirection = Enum.NormalId.Top,
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, AME_BLANCHE),
			ColorSequenceKeypoint.new(0.4, AME_VIVE),
			ColorSequenceKeypoint.new(1, AME_SOMBRE),
		}),
		LightEmission = 1, Lifetime = nombre(0.8, 1.65),
		Speed = nombre(8 * f.force, 22 * f.force), SpreadAngle = Vector2.new(42, 42),
		Acceleration = Vector3.new(0, 6 * f.force, 0), Drag = 1.8, Rotation = nombre(0, 360),
		Size = suite(0, 0.34 * f.force, 0.4, 0.24 * f.force, 1, 0),
		Transparency = suite(0, 0, 0.72, 0.25, 1, 1),
	})

	-- Double pilier d'abysse central (voile d'ombre externe + cœur améthyste royal)
	f.pilierAme = piece(Vector3.new(0.2, 0.2, 0.2), LOIN, AME_ROYALE, Enum.Material.Neon, f.dossier, "cyl")
	f.pilierAme.Transparency = 1
	f.pilierOmbre = piece(Vector3.new(0.2, 0.2, 0.2), LOIN, Color3.fromRGB(16, 8, 30), Enum.Material.SmoothPlastic, f.dossier, "cyl")
	f.pilierOmbre.Transparency = 1

	if not C.special then
		f.sceau = construireSceau(f, 5.0 * f.force)
		f.onde1 = creerOnde(f)
		-- 6 serres-arches gothiques d'obsidienne + pointe argentée + fine veine améthyste
		f.arches = {}
		for i = 1, 6 do
			local a = (i - 1) / 6 * math.pi * 2
			local corps = piece(Vector3.new(0.56, 6.5, 0.76), LOIN, OBSIDIENNE, Enum.Material.Metal, f.dossier)
			local veine = piece(Vector3.new(0.12, 5.8, 0.14), LOIN, AME_ROYALE, Enum.Material.Neon, f.dossier)
			local pointe = piece(Vector3.new(0.46, 1.5, 0.62), LOIN, ARGENT_VIEIL, Enum.Material.Metal, f.dossier, "wedge")
			table.insert(f.arches, { a = a, corps = corps, veine = veine, pointe = pointe })
		end
		-- 3 anneaux continus d'argent vieilli contrarotatifs (16 segments jointifs + 4 gemmes améthyste)
		f.anneaux = {}
		local tilts = { { 0.36, 0.22 }, { -0.40, 0.34 }, { 0.16, -0.44 } }
		for i = 1, 3 do
			local segs = {}
			for k = 1, 16 do
				local a = (k - 1) / 16 * math.pi * 2
				local neon = (k % 4 == 0)
				local sp = piece(Vector3.new(1.0, 0.11, 0.12), LOIN, neon and AME_ROYALE or ARGENT_VIEIL,
					neon and Enum.Material.Neon or Enum.Material.Metal, f.dossier)
				table.insert(segs, { p = sp, a = a, neon = neon })
			end
			table.insert(f.anneaux, { segs = segs, tx = tilts[i][1], tz = tilts[i][2] })
		end
	else
		f.sceau = construireSceau(f, 8.4 * f.force)
		f.ondes = { creerOnde(f), creerOnde(f), creerOnde(f) }
		f.ondeFinale = creerOnde(f)
		-- 8 piliers cathédrale d'obsidienne + flèches d'argent + fines lancettes améthyste
		f.piliers = {}
		for i = 1, 8 do
			local a = (i - 1) / 8 * math.pi * 2 + math.pi / 8
			local fust = piece(Vector3.new(1.10, 12.8, 1.10), LOIN, FER_SOMBRE, Enum.Material.Metal, f.dossier)
			local veine = piece(Vector3.new(0.16, 10.2, 0.16), LOIN, AME_ROYALE, Enum.Material.Neon, f.dossier)
			local fleche = piece(Vector3.new(0.82, 2.2, 0.82), LOIN, ARGENT_VIEIL, Enum.Material.Metal, f.dossier, "wedge")
			table.insert(f.piliers, { a = a, fust = fust, veine = veine, fleche = fleche })
		end
		f.cloche = preparerCloche(f, 5.4 * f.force)
	end

	-- Son dédié (ou secours sous licence si encore en modération)
	local m = (C.SON ~= "rbxassetid://0") and modeleSon(C.SON) or nil
	if m and m.IsLoaded and m.TimeLength > 0 then
		jouerSon(C.SON, 1.08 * f.volume, f.vitesse, C.FIN / f.vitesse + 1.0)
	else
		f.secours = sonsSecours(C)
	end
	return f
end

return M
