--[[
	SIX SHOTS — FINISHER « HOLLYQUILL » (bundle exclusif Noël 2026, Sheriff « hérisson de Noël »).
	ModuleScript « FinisherHollyquill » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers (nom
	"Hollyquill", champ `finisher` de la fiche du skin) : M.demarrer(...) renvoie un effet { t0, vitesse, maj, fin,
	dossier, modele } que la boucle de Finishers fait avancer chaque image, puis détruit. Tout est LOCAL et purement
	visuel : aucun contrôle bloqué, le corps (figé et fantôme côté serveur) ne gêne personne.

	Direction artistique : docs/hollyquill/DIRECTION_ARTISTIQUE.md (piquants givrés, guirlande, or, houx).

	FINISHER NORMAL (2,6 s) — « la boule de piquants » :
	  0.00  le corps GÈLE (voile bleu glacé, éclair de givre, cristaux qui scintillent)
	  0.10  il se roule en boule comme un hérisson : une boule châtaigne grossit sur le torse et des PIQUANTS givrés en
	        sortent un par un, en tournant (le corps s'efface derrière, 0.25 -> 0.45)
	  0.80  la boule décolle un peu et tourne sur elle-même ; ses petites LUMIÈRES (rouge, vert, or) clignotent
	  1.38  elle se contracte (élan)...
	  1.50  POP : éclair, les piquants partent dans tous les sens, bouffée de NEIGE, paillettes d'or, boules de Noël
	  1.50-2.6  la neige retombe doucement, les paillettes s'éteignent
	PALIER SPÉCIAL (série de 5 kills et plus, 3,6 s) — « YULE STORM » :
	  0.00  éclair de givre + anneau de givre qui court au sol
	  0.15  un SAPIN de piquants givrés jaillit en spirale autour de la victime (étage par étage, du bas vers le haut)
	  1.20  une GUIRLANDE de lumières monte le long de la spirale, ampoule par ampoule
	  2.10  l'ÉTOILE s'allume au sommet (éclair doré)
	  2.45  le sapin éclate en TEMPÊTE DE NEIGE (piquants, ampoules et étoile projetés, rafale de neige, onde au sol)
	  -> 3.6  tourbillon de neige qui retombe
	  Au-delà de 5 : chaque kill de plus grandit le sapin et l'éclat (jusqu'à 10).
	Le SON de chaque finisher est un seul fichier fait maison calé sur ces moments (audio/hollyquill : HQ_Finisher,
	HQ_Finisher_Special ; moments du contrat docs/hollyquill/CONTRAT_SONS.md).
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")

local joueur = Players.LocalPlayer

-- palette (DIRECTION_ARTISTIQUE §2)
local CHATAIGNE = Color3.fromRGB(122, 80, 52)
local CHATAIGNE_F = Color3.fromRGB(92, 60, 40)
local GIVRE = Color3.fromRGB(236, 246, 255)
local GLACE = Color3.fromRGB(176, 224, 255)
local OR = Color3.fromRGB(255, 196, 70)
local ROUGE = Color3.fromRGB(255, 54, 54)
local VERT = Color3.fromRGB(60, 230, 110)
local SAPIN = Color3.fromRGB(34, 120, 72)
local TRONC = Color3.fromRGB(96, 62, 40)
local BLANC = Color3.new(1, 1, 1)
local LUMIERES = { ROUGE, VERT, OR }
local GRAVITE = 62
local VERTICAL = CFrame.Angles(0, 0, math.pi / 2) -- un cylindre Roblox (axe X) debout

-- moments (s) : les mêmes que HQ_Finisher / HQ_Finisher_Special (docs/hollyquill/CONTRAT_SONS.md)
local NORMAL = {
	special = false, BOULE = { 0.10, 0.80 }, FONDU = { 0.25, 0.45 }, TOURNE = 0.80, ELAN = 1.38, POP = 1.50, FIN = 2.6,
	R = 1.45, PIQUANTS = 46, LONG = 2.3, LUMIERES = 10, NEIGE = { 0.0, 1.0 },
	SON = "rbxassetid://92681078527197", -- HQ_Finisher (fait maison)
}
local SPECIAL = {
	special = true, SAPIN = { 0.15, 1.20 }, FONDU = { 0.35, 0.60 }, GUIRLANDE = { 1.20, 2.05 }, ETOILE = 2.10, POP = 2.45,
	FIN = 3.6, ETAGES = 7, HAUTEUR = 11.5, RAYON = 4.8, LUMIERES = 26, NEIGE = { 0.0, 1.1 },
	SON = "rbxassetid://115501266207307", -- HQ_Finisher_Special (fait maison)
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL
M.SERIE_SPECIAL = 5

-- secours si le fichier son n'est pas (encore) jouable : sons sous licence déjà utilisés par le jeu
local SECOURS = {
	CARILLON = "rbxassetid://97831431233822", WHOOSH = "rbxassetid://9125517884", VERRE = "rbxassetid://9114604477",
	ESPRIT = "rbxassetid://9119467553",
}
local function secours(C)
	local p = C.POP
	local l = {
		{ 0.00, SECOURS.VERRE, 0.25, 1.6, 0.4 },
		{ C.special and 0.15 or 0.10, SECOURS.WHOOSH, 0.35, C.special and 0.8 or 1.1, 0.8 },
		{ p, SECOURS.CARILLON, 0.6, 1.0, 1.6 },
		{ p, SECOURS.VERRE, 0.35, 1.1, 0.8 },
		{ p + 0.05, SECOURS.ESPRIT, 0.35, 1.3, 1.2 },
	}
	if C.special then table.insert(l, { C.ETOILE, SECOURS.CARILLON, 0.45, 1.5, 1.0 }) end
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
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function hasard(a, b) return a + math.random() * (b - a) end
local function dirHasard()
	local z = hasard(-1, 1)
	local a = hasard(0, math.pi * 2)
	local r = math.sqrt(1 - z * z)
	return Vector3.new(r * math.cos(a), z, r * math.sin(a))
end
local LOIN = CFrame.new(0, -5000, 0)

local function piece(taille, cf, couleur, matiere, parent, forme)
	local p = Instance.new("Part")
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
	if forme == "boule" then
		-- (bloc + SpecialMesh : une sphère étirable en ellipsoïde -> un piquant fin et pointu)
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	elseif forme == "cyl" then
		p.Shape = Enum.PartType.Cylinder
	end
	p.Parent = parent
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

-- CERCLE LUMINEUX au sol : 4 Beams en quarts de cercle (comme FinisherEau)
local K_CERCLE = 0.5523
local function cercle(porteur, couleur, largeur)
	local c = { att = {}, beams = {} }
	for i = 1, 4 do
		local a = Instance.new("Attachment")
		a.Parent = porteur
		c.att[i] = a
	end
	for i = 1, 4 do
		local b = Instance.new("Beam")
		b.Attachment0 = c.att[i]
		b.Attachment1 = c.att[i % 4 + 1]
		b.FaceCamera = true
		b.Width0, b.Width1 = largeur, largeur
		b.Color = ColorSequence.new(couleur)
		b.LightEmission = 1
		b.LightInfluence = 0
		b.Segments = 14
		b.Transparency = NumberSequence.new(1)
		b.Parent = porteur
		c.beams[i] = b
	end
	return c
end
local function majCercle(c, rayon, transp)
	for i = 1, 4 do
		local ang = (i - 1) * math.pi / 2
		local radial = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local tang = Vector3.new(-math.sin(ang), 0, math.cos(ang))
		c.att[i].CFrame = CFrame.fromMatrix(radial * rayon, tang, radial)
	end
	local ts = NumberSequence.new(math.clamp(transp, 0, 1))
	for _, b in ipairs(c.beams) do
		b.CurveSize0, b.CurveSize1 = K_CERCLE * rayon, K_CERCLE * rayon
		b.Transparency = ts
	end
end

---------------------------------------------------------------------------
-- SONS (2D, plein pour le tueur, plus bas avec la distance pour les autres : comme FinisherEau)
---------------------------------------------------------------------------
local dossierSons = SoundService:FindFirstChild("FinisherHollyquillCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "FinisherHollyquillCache"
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
	s.Volume = volume
	s.PlaybackSpeed = vitesse or 1
	s.Parent = SoundService
	s:Play()
	if duree then
		task.delay(math.max(0, duree - 0.25), function()
			if s.Parent then TweenService:Create(s, TweenInfo.new(0.25), { Volume = 0 }):Play() end
		end)
	end
	Debris:AddItem(s, (duree or 4.5) + 0.1)
	return s
end

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return game:GetService("HttpService"):JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

function M.estSpecial(serie)
	return (tonumber(serie) or 0) >= M.SERIE_SPECIAL
end
-- moment où le corps disparaît (pour Finishers, quand l'effet n'est pas joué : trop loin ou trop d'effets)
function M.eclat(serie)
	return M.estSpecial(serie) and SPECIAL.FONDU[2] or NORMAL.FONDU[2]
end

---------------------------------------------------------------------------
-- MORCEAUX
---------------------------------------------------------------------------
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

-- un piquant = un fuseau châtaigne (ellipsoïde très fin) + sa pointe de givre ; dirL = direction dans le repère
-- de la boule (normal) ou dans le monde (spécial) ; L = longueur finale ; ti = moment où il sort
local function nouveauPiquant(f, dirL, L, ti, epaisseur)
	local e = epaisseur or 0.2
	local q = {
		dir = dirL, L = L, ti = ti, e = e,
		corps = piece(Vector3.new(e, e, 0.05), LOIN, CHATAIGNE:Lerp(CHATAIGNE_F, math.random()), Enum.Material.SmoothPlastic, f.dossier, "boule"),
		pointe = piece(Vector3.new(e * 1.15, e * 1.15, 0.05), LOIN, GIVRE, Enum.Material.SmoothPlastic, f.dossier, "boule"),
		-- éclat : vitesse et rotation propres (POP)
		v = Vector3.zero, axe = dirHasard(), tourne = hasard(6, 14),
	}
	table.insert(f.piquants, q)
	return q
end

-- place un piquant de base `base` (monde), direction `d` (monde, unitaire), longueur `l`
local function placerPiquant(f, q, base, d, l)
	if l < 0.04 then
		table.insert(f.bulkP, q.corps); table.insert(f.bulkC, LOIN)
		table.insert(f.bulkP, q.pointe); table.insert(f.bulkC, LOIN)
		return
	end
	local lp = math.min(l * 0.32, 0.8)
	local cCorps = base + d * (l * 0.5)
	local cPointe = base + d * (l - lp * 0.5)
	local haut = math.abs(d.Y) > 0.98 and Vector3.xAxis or Vector3.yAxis
	local rot = CFrame.lookAt(Vector3.zero, d, haut)
	if q.corps.Size.Z ~= l then q.corps.Size = Vector3.new(q.e, q.e, l) end
	if q.pointe.Size.Z ~= lp then q.pointe.Size = Vector3.new(q.e * 1.15, q.e * 1.15, lp) end
	table.insert(f.bulkP, q.corps); table.insert(f.bulkC, rot + cCorps)
	table.insert(f.bulkP, q.pointe); table.insert(f.bulkC, rot + cPointe)
end

local function nouvelleLumiere(f, couleur, taille)
	local p = piece(Vector3.one * (taille or 0.42), LOIN, couleur, Enum.Material.Neon, f.dossier, "boule")
	p.Transparency = 1
	local l = { p = p, couleur = couleur, v = Vector3.zero }
	table.insert(f.lumieres, l)
	return l
end

-- POP : projection de tout ce qui est sur la boule / le sapin (vitesses tirées une fois)
local function preparerEclat(f, centre, force)
	f.eclate = true
	for _, q in ipairs(f.piquants) do
		local d = q.dirMonde or q.dir or dirHasard()
		q.v = (d * hasard(22, 40) + Vector3.new(0, hasard(8, 18), 0) + dirHasard() * 6) * force
		q.p0 = q.posPop or centre
		q.dPop = d
	end
	for _, l in ipairs(f.lumieres) do
		local d = l.posPop and (l.posPop - centre) or dirHasard()
		d = d.Magnitude > 0.01 and d.Unit or dirHasard()
		l.v = (d * hasard(16, 30) + Vector3.new(0, hasard(10, 20), 0)) * force
		l.p0 = l.posPop or centre
	end
	for _, b in ipairs(f.boules) do
		b.v = (dirHasard() * hasard(12, 22) + Vector3.new(0, hasard(12, 22), 0)) * force
		b.p0 = centre
		b.p.Transparency = 0
	end
	-- éclair, neige, paillettes
	f.neige:Emit(math.floor((f.C.special and 70 or 40) * f.lod * force))
	f.paillettes:Emit(math.floor((f.C.special and 110 or 60) * f.lod * force))
	f.cristaux:Emit(math.floor((f.C.special and 40 or 24) * f.lod))
	f.chute.Enabled = true
	if f.blizzard then f.blizzard.Enabled = true end
end

-- position balistique (déterministe en t : les captures figées montrent la même image)
local function balistique(p0, v, tau)
	return p0 + v * tau + Vector3.new(0, -0.5 * GRAVITE * tau * tau, 0)
end

---------------------------------------------------------------------------
-- MISE À JOUR (chaque image)
---------------------------------------------------------------------------
local function majCommun(f, t)
	local C = f.C
	-- son de secours
	if f.secours then
		while f.iSon <= #f.secours and t >= f.secours[f.iSon][1] do
			local s = f.secours[f.iSon]
			jouerSon(s[2], s[3] * f.volume, s[4], s[5])
			f.iSon += 1
		end
	end
	-- le corps gèle puis s'efface derrière la boule / le sapin
	local fondu = seg(t, C.FONDU[1], C.FONDU[2])
	if f.corps then
		for _, e in ipairs(f.corps) do
			local tr = e.t0 + (1 - e.t0) * fondu
			if e.p.Transparency ~= tr then e.p.Transparency = tr end
		end
		if fondu >= 1 then
			cacherCorps(f.modele)
			f.corps = nil
		end
	end
	f.gel.FillTransparency = 1 - 0.55 * out3(seg(t, 0, 0.12)) * (1 - fondu)
	f.gel.OutlineTransparency = 0.15 + 0.85 * fondu
	-- éclair de givre au départ
	local e0 = seg(t, 0, 0.16)
	f.givre.Size = Vector3.one * (0.4 + 5.5 * out3(e0))
	f.givre.Transparency = 0.25 + 0.75 * e0
	table.insert(f.bulkP, f.givre); table.insert(f.bulkC, CFrame.new(f.centre))
	if not f.cristauxPartis and t >= 0.02 then
		f.cristauxPartis = true
		f.cristaux:Emit(math.floor(18 * f.lod))
	end
	-- éclair du POP
	local dp = t - C.POP
	if dp >= 0 and dp < 0.45 then
		local k = seg(dp, 0, 0.12)
		f.flash.Size = Vector3.one * ((C.special and 9 or 6) * f.force * out3(k))
		f.flash.Transparency = 0.1 + 0.9 * seg(dp, 0.08, 0.42)
		table.insert(f.bulkP, f.flash); table.insert(f.bulkC, CFrame.new(f.centrePop or f.centre))
	elseif f.flash.Transparency < 1 then
		f.flash.Transparency = 1
	end
	f.lumiere.Brightness = (dp >= 0) and (6 * (1 - seg(dp, 0, 0.5))) or 0
	if f.chute.Enabled and t >= C.FIN - 0.55 then f.chute.Enabled = false end
	if f.blizzard and f.blizzard.Enabled and t >= C.FIN - 0.8 then f.blizzard.Enabled = false end
end

-- projections après le POP (piquants, lumières, boules de Noël), communes aux deux finishers
local function majEclats(f, t)
	local C = f.C
	local tau = t - C.POP
	local fondu = seg(t, C.FIN - 0.75, C.FIN - 0.1)
	for _, q in ipairs(f.piquants) do
		local p = balistique(q.p0, q.v, tau)
		local d = (CFrame.fromAxisAngle(q.axe, q.tourne * tau) * CFrame.new()).LookVector
		d = (q.dPop:Lerp(d, math.min(1, tau * 3))).Unit
		local l = q.L * (1 - 0.35 * seg(tau, 0, 0.8))
		if p.Y < f.ySol + 0.1 then p = Vector3.new(p.X, f.ySol + 0.1, p.Z) end
		placerPiquant(f, q, p - d * (l * 0.5), d, l)
		local tr = fondu
		if q.corps.Transparency ~= tr then q.corps.Transparency = tr; q.pointe.Transparency = tr end
	end
	for _, l in ipairs(f.lumieres) do
		local p = balistique(l.p0, l.v, tau)
		if p.Y < f.ySol + 0.2 then p = Vector3.new(p.X, f.ySol + 0.2, p.Z) end
		table.insert(f.bulkP, l.p); table.insert(f.bulkC, CFrame.new(p))
		local tr = math.max(fondu, seg(tau, 0.5, 1.0) * 0.6)
		if l.p.Transparency ~= tr then l.p.Transparency = tr end
	end
	for _, b in ipairs(f.boules) do
		local p = balistique(b.p0, b.v, tau)
		local r = b.p.Size.Y * 0.5
		if p.Y < f.ySol + r then p = Vector3.new(p.X, f.ySol + r, p.Z) end
		table.insert(f.bulkP, b.p); table.insert(f.bulkC, CFrame.new(p) * CFrame.Angles(tau * 5, tau * 3, 0))
		if b.p.Transparency ~= fondu then b.p.Transparency = fondu end
	end
end

local function majNormal(f, t)
	local C = f.C
	-- la boule : grossit, décolle, tourne
	local monte = 1.3 * out3(seg(t, C.TOURNE, C.TOURNE + 0.4))
	local centre = f.centre + Vector3.new(0, monte, 0)
	local ang = 2.2 * t + 6 * in2(seg(t, C.TOURNE, C.POP))
	local rot = CFrame.Angles(0, ang, 0) * CFrame.Angles(0.35 * math.sin(t * 2.3), 0, 0.25 * math.sin(t * 1.7))
	local elan = math.sin(math.pi * seg(t, C.ELAN, C.POP + 0.02))
	local rCoeur = C.R * f.k * out3(seg(t, C.BOULE[1], C.BOULE[1] + 0.35)) * (1 - 0.12 * elan)
	f.centrePop = centre
	if t < C.POP then
		f.coeur.Size = Vector3.one * (rCoeur * 2)
		table.insert(f.bulkP, f.coeur); table.insert(f.bulkC, rot + centre)
		for _, q in ipairs(f.piquants) do
			local d = rot:VectorToWorldSpace(q.dir)
			local pousse = outBack(seg(t, q.ti, q.ti + 0.22), 1.4)
			local l = q.L * f.k * pousse * (1 - 0.15 * elan)
			local base = centre + d * (rCoeur * 0.85)
			placerPiquant(f, q, base, d, l)
			q.dirMonde = d
			q.posPop = base + d * (l * 0.5)
			q.L = q.L -- (longueur finale gardée pour l'éclat)
		end
		-- lumières au bout de quelques piquants : clignotent en cascade
		for i, l in ipairs(f.lumieres) do
			local q = f.piquants[l.iPiquant]
			local d = rot:VectorToWorldSpace(q.dir)
			local pos = centre + d * (rCoeur * 0.85 + q.L * f.k * outBack(seg(t, q.ti, q.ti + 0.22), 1.4) + 0.12)
			l.posPop = pos
			table.insert(f.bulkP, l.p); table.insert(f.bulkC, CFrame.new(pos))
			local allume = t >= 0.62 + i * 0.03 and ((math.floor(t * 7 + i * 0.5) % 3) ~= 0 or t > C.ELAN)
			local tr = allume and 0 or 0.85
			if l.p.Transparency ~= tr then l.p.Transparency = tr end
		end
	else
		if not f.eclate then
			f.coeur.Transparency = 1
			for _, q in ipairs(f.piquants) do q.L = q.L * f.k end
			preparerEclat(f, centre, f.force)
		end
		majEclats(f, t)
	end
end

local function majSpecial(f, t)
	local C = f.C
	local H, Rb = C.HAUTEUR * f.taille, C.RAYON * f.taille
	local base = Vector3.new(f.centre.X, f.ySol, f.centre.Z)
	local tourne = 0.6 * t
	f.centrePop = base + Vector3.new(0, H * 0.45, 0)
	if t < C.POP then
		-- tronc
		local ht = H * 0.92 * out3(seg(t, C.SAPIN[1], C.SAPIN[2]))
		if ht > 0.05 then
			f.tronc.Size = Vector3.new(ht, 0.9 * f.taille, 0.9 * f.taille)
			table.insert(f.bulkP, f.tronc); table.insert(f.bulkC, CFrame.new(base + Vector3.new(0, ht * 0.5, 0)) * VERTICAL)
		end
		-- branches de piquants, en spirale du bas vers le haut
		for _, q in ipairs(f.piquants) do
			local a = q.angle + tourne
			local radial = Vector3.new(math.cos(a), 0, math.sin(a))
			local d = (radial * math.cos(q.pente) + Vector3.new(0, -math.sin(q.pente), 0)).Unit
			local pousse = outBack(seg(t, q.ti, q.ti + 0.2), 1.3)
			local l = q.L * pousse
			local b = base + Vector3.new(0, q.y, 0) + radial * 0.3
			placerPiquant(f, q, b, d, l)
			q.dirMonde = d
			q.posPop = b + d * (l * 0.5)
		end
		-- la guirlande monte le long de la spirale
		for i, l in ipairs(f.lumieres) do
			local a = l.angle + tourne
			local pos = base + Vector3.new(math.cos(a) * l.r, l.y, math.sin(a) * l.r)
			l.posPop = pos
			table.insert(f.bulkP, l.p); table.insert(f.bulkC, CFrame.new(pos))
			local on = t >= l.ti
			local clign = (t > C.GUIRLANDE[2] + 0.1) and ((math.floor(t * 8 + i) % 4) == 0) or false
			local tr = on and (clign and 0.5 or 0) or 1
			if l.p.Transparency ~= tr then l.p.Transparency = tr end
			if on and not l.pop then
				l.pop = true
				l.p.Size = Vector3.one * 0.6
			elseif on and l.p.Size.X > 0.45 then
				l.p.Size = Vector3.one * math.max(0.45, l.p.Size.X - 0.02)
			end
		end
		-- l'étoile
		local ke = seg(t, C.ETOILE, C.ETOILE + 0.22)
		if ke > 0 then
			local cam = workspace.CurrentCamera
			local haut = base + Vector3.new(0, H + 0.6 * f.taille, 0)
			local face = cam and (cam.CFrame.Position - haut) or Vector3.zAxis
			face = Vector3.new(face.X, 0, face.Z)
			face = face.Magnitude > 0.01 and face.Unit or Vector3.zAxis
			local cfE = CFrame.lookAt(haut, haut + face) * CFrame.Angles(0, 0, 0.4 * math.sin(t * 3))
			local s = outBack(ke, 2.2) * f.taille
			for k, br in ipairs(f.etoile) do
				local ang = math.rad(90 + 72 * (k - 1))
				local dir = Vector3.new(math.cos(ang), math.sin(ang), 0)
				local cfB = cfE * CFrame.new(dir * 0.75 * s) * CFrame.lookAt(Vector3.zero, dir)
				br.Size = Vector3.new(0.5 * s, 0.5 * s, 1.7 * s)
				table.insert(f.bulkP, br); table.insert(f.bulkC, cfB)
				if br.Transparency ~= 0 then br.Transparency = 0 end
			end
			f.coeurEtoile.Size = Vector3.one * 0.9 * s
			table.insert(f.bulkP, f.coeurEtoile); table.insert(f.bulkC, cfE)
			f.coeurEtoile.Transparency = 0
			f.lumiereEtoile.Brightness = 3 + 5 * (1 - seg(t, C.ETOILE, C.ETOILE + 0.35))
			f.hoteEtoile.CFrame = cfE
			f.etoilePos = haut
		end
		-- anneau de givre au sol
		local ka = seg(t, 0, 0.7)
		majCercle(f.anneau, 1 + 9 * out3(ka) * f.taille, 0.2 + 0.8 * ka)
	else
		if not f.eclate then
			f.tronc.Transparency = 1
			for _, br in ipairs(f.etoile) do
				table.insert(f.boules, { p = br })
			end
			table.insert(f.boules, { p = f.coeurEtoile })
			f.lumiereEtoile.Brightness = 0
			preparerEclat(f, f.centrePop, f.force)
			-- l'étoile monte au lieu de tomber
			for _, b in ipairs(f.boules) do
				if b.p.Material == Enum.Material.Neon then
					b.p0 = f.etoilePos or f.centrePop
					b.v = Vector3.new(hasard(-6, 6), hasard(24, 34), hasard(-6, 6))
				end
			end
		end
		majEclats(f, t)
		local ka = seg(t, C.POP, C.POP + 0.8)
		majCercle(f.anneau, (2 + 16 * out3(ka)) * f.taille, 0.1 + 0.9 * ka)
	end
end

local function maj(f, t, dt)
	f.bulkP, f.bulkC = {}, {}
	majCommun(f, t)
	if f.C.special then majSpecial(f, t) else majNormal(f, t) end
	if #f.bulkP > 0 then workspace:BulkMoveTo(f.bulkP, f.bulkC, Enum.BulkMoveMode.FireCFrameChanged) end
end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
-- modele = corps de la victime, impact = point touché, posTueur = position du tueur, serie = série de kills du tueur
-- (ce kill compris), dossierParent = dossier des effets, charge = nombre de finishers qui tournent déjà
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if typeof(modele) ~= "Instance" then return nil end
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso") or modele:FindFirstChild("HumanoidRootPart")
	if not torse then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local C = M.estSpecial(serie) and SPECIAL or NORMAL
	local bas, haut = math.huge, -math.huge
	local corps = {}
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
			table.insert(corps, { p = d, t0 = d.Transparency })
		elseif d:IsA("Decal") and d.Transparency < 0.95 then
			table.insert(corps, { p = d, t0 = d.Transparency })
		end
	end
	if bas == math.huge then return nil end
	local centreT = torse.Position
	local cam = workspace.CurrentCamera
	local distance = cam and (cam.CFrame.Position - centreT).Magnitude or 0
	local plus = C.special and math.clamp(serie - 5, 0, 5) or 0
	local lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1)
	local f = {
		t0 = os.clock(), modele = modele, C = C, serie = serie,
		force = 1 + 0.06 * plus, taille = 1 + 0.04 * plus, lod = lod,
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		fin = C.FIN, maj = maj, corps = corps,
		volume = volumeEffets() * ((typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8) and 1
			or math.clamp(1 - (distance - 25) / 250, 0.25, 0.85)),
		piquants = {}, lumieres = {}, boules = {}, iSon = 1, bulkP = {}, bulkC = {},
	}
	f.centre = Vector3.new(centreT.X, (bas + haut) / 2 + 0.2, centreT.Z)
	f.k = math.clamp((haut - bas) / 5.5, 0.8, 1.3)
	local params = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { cartes }
	else
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { modele, dossierParent }
	end
	local sol = workspace:Raycast(centreT, Vector3.new(0, -9, 0), params)
	f.ySol = sol and (sol.Position.Y + 0.02) or bas

	f.dossier = Instance.new("Folder")
	f.dossier.Name = C.special and "FinisherHollyquillSpecial" or "FinisherHollyquill"
	f.dossier.Parent = dossierParent or workspace

	-- le corps GÈLE : voile bleu glacé (caché derrière les murs, comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = GLACE
	hl.OutlineColor = GIVRE
	hl.FillTransparency = 1
	hl.OutlineTransparency = 0.15
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.gel = hl

	-- éclair de givre (départ) et éclair du POP
	f.givre = piece(Vector3.one * 0.4, CFrame.new(f.centre), GIVRE, Enum.Material.Neon, f.dossier, "boule")
	f.givre.Transparency = 1
	f.flash = piece(Vector3.one * 0.4, LOIN, C.special and OR or GIVRE, Enum.Material.Neon, f.dossier, "boule")
	f.flash.Transparency = 1

	-- hôte des particules et de la lumière
	f.hote = piece(Vector3.one * 0.2, CFrame.new(C.special and (f.centre + Vector3.new(0, 3, 0)) or f.centre), GIVRE, Enum.Material.SmoothPlastic, f.dossier)
	f.hote.Transparency = 1
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = C.special and OR or GLACE
	f.lumiere.Range = C.special and 18 or 12
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = f.hote
	f.cristaux = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(GIVRE, GLACE), LightEmission = 0.8,
		Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(180, 180),
		Drag = 2, Acceleration = Vector3.new(0, 2, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.05) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05), NumberSequenceKeypoint.new(1, 1) }),
	})
	f.neige = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new(Color3.fromRGB(244, 249, 255)), LightEmission = 0.35,
		Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(10, 26), SpreadAngle = Vector2.new(180, 180),
		Drag = 3.5, Acceleration = Vector3.new(0, -4, 0), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.3), NumberSequenceKeypoint.new(1, 4.2) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) }),
	})
	f.paillettes = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(OR, Color3.fromRGB(255, 236, 170)), LightEmission = 1,
		Lifetime = NumberRange.new(0.7, 1.3), Speed = NumberRange.new(14, 32), SpreadAngle = Vector2.new(180, 180),
		Drag = 1.6, Acceleration = Vector3.new(0, -26, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0.06) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
	})
	-- neige qui retombe doucement après le POP (flocons)
	local ciel = piece(Vector3.new(14, 0.1, 14) * (C.special and 1.5 or 1), CFrame.new(f.centre + Vector3.new(0, C.special and 13 or 7, 0)), GIVRE, Enum.Material.SmoothPlastic, f.dossier)
	ciel.Transparency = 1
	f.chute = emetteur(ciel, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(BLANC), LightEmission = 0.3,
		Lifetime = NumberRange.new(1.4, 2.2), Speed = NumberRange.new(2, 4), SpreadAngle = Vector2.new(25, 25),
		EmissionDirection = Enum.NormalId.Bottom, Acceleration = Vector3.new(0, -3, 0), Drag = 0.5,
		RotSpeed = NumberRange.new(-90, 90), Rotation = NumberRange.new(0, 360),
		Rate = math.floor((C.special and 70 or 40) * lod),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(1, 0.18) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.8, 0.3), NumberSequenceKeypoint.new(1, 1) }),
	})

	-- 3 petites boules de Noël (normal) / 6 (spécial) qui volent au POP
	for i = 1, (C.special and 6 or 3) do
		local b = piece(Vector3.one * hasard(0.5, 0.7), LOIN, LUMIERES[(i - 1) % 3 + 1], Enum.Material.SmoothPlastic, f.dossier, "boule")
		b.Reflectance = 0.25
		b.Transparency = 1
		table.insert(f.boules, { p = b })
	end

	if not C.special then
		-- LA BOULE DE PIQUANTS : cœur châtaigne + piquants répartis sur la sphère (spirale de Fibonacci), qui sortent
		-- un par un en tournant
		f.coeur = piece(Vector3.one * 0.1, LOIN, CHATAIGNE_F, Enum.Material.SmoothPlastic, f.dossier, "boule")
		local n = math.max(18, math.floor(C.PIQUANTS * lod))
		local ordre = {}
		for i = 1, n do ordre[i] = i end
		for i = n, 2, -1 do
			local j = math.random(1, i)
			ordre[i], ordre[j] = ordre[j], ordre[i]
		end
		for i = 1, n do
			local y = 1 - 2 * (i - 0.5) / n
			local r = math.sqrt(1 - y * y)
			local a = i * 2.39996
			local d = Vector3.new(math.cos(a) * r, y, math.sin(a) * r)
			local ti = C.BOULE[1] + 0.05 + (C.BOULE[2] - C.BOULE[1] - 0.25) * (ordre[i] - 1) / n
			nouveauPiquant(f, d, C.LONG * hasard(0.85, 1.12), ti, 0.2)
		end
		for i = 1, math.max(5, math.floor(C.LUMIERES * lod)) do
			local l = nouvelleLumiere(f, LUMIERES[(i - 1) % 3 + 1], 0.42)
			l.iPiquant = math.floor((i - 1) * n / C.LUMIERES) + 1
		end
	else
		-- LE SAPIN DE PIQUANTS : étages du bas vers le haut, branches = piquants penchés vers le bas
		local H, Rb = C.HAUTEUR * f.taille, C.RAYON * f.taille
		f.tronc = piece(Vector3.new(0.1, 0.9, 0.9), LOIN, TRONC, Enum.Material.SmoothPlastic, f.dossier, "cyl")
		local liste = {}
		for k = 1, C.ETAGES do
			local u = (k - 1) / (C.ETAGES - 1)
			local y = 1.0 + u * (H - 2.0)
			local r = Rb * (1 - 0.88 * u)
			local nb = math.max(5, math.floor(14 * (r / Rb) * lod + 0.5))
			for j = 1, nb do
				local a = (j - 1) / nb * math.pi * 2 + k * 0.45
				table.insert(liste, { y = y, r = r, a = a, k = k })
			end
		end
		-- ordre d'apparition : la spirale (étage puis angle)
		table.sort(liste, function(a, b) return a.k + a.a / (math.pi * 2) < b.k + b.a / (math.pi * 2) end)
		for i, e in ipairs(liste) do
			local ti = C.SAPIN[1] + (C.SAPIN[2] - C.SAPIN[1] - 0.22) * (i - 1) / #liste
			local q = nouveauPiquant(f, nil, e.r * hasard(0.9, 1.08) + 0.4, ti, 0.3)
			q.y, q.angle, q.pente = e.y, e.a, math.rad(hasard(14, 24))
			-- quelques branches vert sapin, la plupart châtaigne (le hérisson) : un sapin de hérisson
			if (i % 3) == 0 then q.corps.Color = SAPIN end
		end
		-- la guirlande : spirale de 3 tours du bas vers le haut
		local nb = math.max(10, math.floor(C.LUMIERES * lod))
		for i = 1, nb do
			local u = (i - 1) / (nb - 1)
			local l = nouvelleLumiere(f, LUMIERES[(i - 1) % 3 + 1], 0.45)
			l.y = 1.2 + u * (H - 2.6)
			l.r = Rb * (1 - 0.88 * (l.y - 1.0) / (H - 2.0)) * 0.78 + 0.3
			l.angle = u * math.pi * 6
			l.ti = C.GUIRLANDE[1] + (C.GUIRLANDE[2] - C.GUIRLANDE[1]) * u
		end
		-- l'étoile : 5 branches dorées + cœur, et sa lumière
		f.etoile = {}
		for k = 1, 5 do
			local br = piece(Vector3.new(0.5, 0.5, 1.7), LOIN, OR, Enum.Material.Neon, f.dossier, "boule")
			br.Transparency = 1
			f.etoile[k] = br
		end
		f.coeurEtoile = piece(Vector3.one, LOIN, Color3.fromRGB(255, 236, 170), Enum.Material.Neon, f.dossier, "boule")
		f.coeurEtoile.Transparency = 1
		f.hoteEtoile = piece(Vector3.one * 0.2, LOIN, OR, Enum.Material.SmoothPlastic, f.dossier)
		f.hoteEtoile.Transparency = 1
		f.lumiereEtoile = Instance.new("PointLight")
		f.lumiereEtoile.Color = OR
		f.lumiereEtoile.Range = 16
		f.lumiereEtoile.Brightness = 0
		f.lumiereEtoile.Shadows = false
		f.lumiereEtoile.Parent = f.hoteEtoile
		-- anneau de givre au sol + rafale de neige de la tempête
		f.porteurSol = piece(Vector3.one * 0.2, CFrame.new(f.centre.X, f.ySol + 0.06, f.centre.Z), GLACE, Enum.Material.SmoothPlastic, f.dossier)
		f.porteurSol.Transparency = 1
		f.anneau = cercle(f.porteurSol, GLACE, 0.35)
		f.blizzard = emetteur(f.porteurSol, {
			Texture = "rbxasset://textures/particles/smoke_main.dds",
			Color = ColorSequence.new(Color3.fromRGB(240, 247, 255)), LightEmission = 0.3,
			Lifetime = NumberRange.new(0.9, 1.5), Speed = NumberRange.new(14, 28), SpreadAngle = Vector2.new(70, 70),
			EmissionDirection = Enum.NormalId.Top, Drag = 2.2, Acceleration = Vector3.new(0, -3, 0),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-160, 160),
			Rate = math.floor(55 * lod),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.6), NumberSequenceKeypoint.new(1, 5) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
		})
	end

	-- le son : un seul fichier calé sur les moments (secours : sons sous licence du jeu)
	-- (pas de Sound avec l'id 0 : il écrirait une erreur de chargement dans la console)
	local m = (C.SON ~= "rbxassetid://0") and modeleSon(C.SON) or nil
	if m and m.IsLoaded and m.TimeLength > 0 then
		jouerSon(C.SON, 1.05 * f.volume, f.vitesse, C.FIN / f.vitesse + 1)
	else
		f.secours = secours(C)
	end
	return f
end

---------------------------------------------------------------------------
-- (2026-12-11, v2) FINISHER DU COUTEAU HOLLYQUILL : « LA BOÎTE À SURPRISE ». Le user trouvait la coupe givrée (la coupe
-- du couteau de base + des particules) « trop basique » : il veut un finisher UNIQUE au bundle, en rapport avec le
-- Sheriff hérisson. Ici rien n'est repris du couteau de base : le corps ne se coupe pas, il est EMBALLÉ.
--   0.00  le corps GÈLE (voile bleu glacé, éclair de givre, cristaux : comme le Sheriff)
--   0.44-0.54  la lame du tueur passe (sa coupe horizontale, inchangée) : elle laisse un RUBAN DORÉ en travers de la
--         taille, qui pousse de gauche à droite avec la lame (paillettes d'or)
--   0.54-0.98  le ruban S'ENROULE en spirale autour du corps, des pieds à la tête, et le serre
--   0.84-1.12  les 4 parois d'une BOÎTE CADEAU (laque rouge, ruban d'or) se lèvent du sol l'une après l'autre ; le
--         corps s'efface dans le ruban, petite bouffée de neige quand la boîte se ferme
--   1.10-1.24  le COUVERCLE tombe du ciel en tournant (nœud doré + brin de houx) : boum
--   1.28-1.86  la boîte TREMBLE de plus en plus, le couvercle saute deux fois, des PIQUANTS givrés percent les parois
--         (il y a un hérisson dedans !)
--   1.90  POP : le couvercle s'envole, les parois tombent à plat, et un petit HÉRISSON DE NOËL (bonnet rouge, nez baie de
--         houx, piquants givrés, guirlande) jaillit sur un RESSORT doré, comme un diable en boîte ; il oscille, regarde
--         le tueur, cligne des yeux (2.30)
--   2.50-2.74  il se roule en BOULE de piquants en tournant (le finisher du Sheriff)...
--   2.76  ... et ÉCLATE : piquants, lumières, boules de Noël, neige, paillettes d'or ; les flocons retombent -> 3.5
--   À 5 KILLS ET PLUS : boîte DORÉE au ruban rouge, plus grande, une ÉTOILE dorée au bout du bonnet, un anneau de givre
--   qui court au sol à l'éclat, plus de tout et plus fort à chaque kill (jusqu'à 10).
-- Son : HQK_Finisher / HQK_Finisher_Special (faits maison, audio/hollyquill), calés sur ces moments (BS ci-dessous).
---------------------------------------------------------------------------
local BS = {
	RUBAN = { 0.44, 0.54 }, ENROULE = { 0.54, 0.98 }, SERRE = { 0.84, 1.04 }, FONDU = { 0.86, 1.00 },
	MURS = { 0.84, 1.12 }, COUVERCLE = { 1.10, 1.24 }, SECOUE = { 1.28, 1.86 }, SAUTS = { 1.50, 1.70 },
	POP = 1.90, CLIN = 2.30, ROULE = { 2.50, 2.74 }, ECLAT = 2.76, FIN = 3.5,
	SEGMENTS = 48, TOURS = 3.2, SPIRES = 7, RESSORT = 46, PIQUANTS = 58, POINTES = 12, LUMIERES = 7,
	SON = "rbxassetid://87736518353972", -- HQK_Finisher (fait maison)
	SON_SPECIAL = "rbxassetid://72744950450417", -- HQK_Finisher_Special (fait maison)
}
M.BOITE = BS
local LAQUE = Color3.fromRGB(196, 32, 46)
local OR_RUBAN = Color3.fromRGB(226, 172, 62)
local BEIGE = Color3.fromRGB(238, 214, 182)
local BAIE = Color3.fromRGB(214, 26, 40)
local HOUX = Color3.fromRGB(30, 112, 62)
local NOIR = Color3.fromRGB(22, 18, 20)
local DEMI_PI = math.pi / 2

task.spawn(function()
	local liste = {}
	for _, id in ipairs({ BS.SON, BS.SON_SPECIAL }) do
		if id ~= "rbxassetid://0" then table.insert(liste, modeleSon(id)) end
	end
	if #liste > 0 then pcall(function() ContentProvider:PreloadAsync(liste) end) end
end)

local function secoursBoite()
	return {
		{ 0.00, SECOURS.VERRE, 0.22, 1.6, 0.4 },
		{ BS.RUBAN[1], SECOURS.WHOOSH, 0.35, 1.3, 0.6 },
		{ BS.ENROULE[1] + 0.05, SECOURS.WHOOSH, 0.25, 1.7, 0.5 },
		{ BS.COUVERCLE[2], SECOURS.VERRE, 0.2, 0.7, 0.4 },
		{ BS.POP, SECOURS.CARILLON, 0.5, 1.25, 1.0 },
		{ BS.ECLAT, SECOURS.CARILLON, 0.6, 1.0, 1.4 },
		{ BS.ECLAT, SECOURS.VERRE, 0.35, 1.1, 0.8 },
		{ BS.ECLAT + 0.05, SECOURS.ESPRIT, 0.35, 1.3, 1.2 },
	}
end

local function pose(f, p, cf)
	table.insert(f.bulkP, p); table.insert(f.bulkC, cf)
end
local function transp(p, v)
	if p.Transparency ~= v then p.Transparency = v end
end

-- un point du ruban (s = 0..1 le long du ruban) : d'abord le trait de la lame, puis la spirale autour du corps
local function pointRuban(f, s, t)
	local ligne = f.debutTrait + f.droite * (s * f.longueurTrait)
	local w = out3(seg(t, BS.ENROULE[1] + 0.16 * s, BS.ENROULE[1] + 0.28 + 0.16 * s))
	if w <= 0 then return ligne end
	local serre = out3(seg(t, BS.SERRE[1], BS.SERRE[2]))
	local hauteur = f.hb - 0.5 + (f.H * 0.8 - (f.hb - 0.5)) * serre
	local r = f.rRuban + (f.W * 0.42 - f.rRuban) * serre
	local th = math.pi + s * math.pi * 2 * BS.TOURS + 5 * (t - BS.ENROULE[1])
	local helice = Vector3.new(f.cx, f.ySol + 0.3 + s * hauteur, f.cz) + (f.droite * math.cos(th) + f.dir * math.sin(th)) * r
	return ligne:Lerp(helice, w)
end

local function majBoite(f, t, dt)
	f.bulkP, f.bulkC = {}, {}
	local W, H = f.W, f.H
	-- son de secours (fichier pas encore chargé)
	if f.secours then
		while f.iSon <= #f.secours and t >= f.secours[f.iSon][1] do
			local s = f.secours[f.iSon]
			jouerSon(s[2], s[3] * f.volume, s[4], s[5])
			f.iSon += 1
		end
	end

	-- le corps GÈLE, puis s'efface dans le ruban qui le serre
	local fondu = seg(t, BS.FONDU[1], BS.FONDU[2])
	if f.corps then
		for _, e in ipairs(f.corps) do
			local tr = e.t0 + (1 - e.t0) * fondu
			if e.p.Transparency ~= tr then e.p.Transparency = tr end
		end
		if fondu >= 1 then
			cacherCorps(f.modele)
			f.corps = nil
			f.gel.Enabled = false
		end
	end
	if f.gel.Enabled then
		local g = out3(seg(t, 0, 0.12))
		f.gel.FillTransparency = 1 - 0.5 * g * (1 - fondu)
		f.gel.OutlineTransparency = 1 - 0.85 * g * (1 - fondu)
	end
	local e0 = seg(t, 0, 0.16)
	f.givre.Size = Vector3.one * (0.4 + 4.2 * out3(e0))
	transp(f.givre, 0.3 + 0.7 * e0)
	if e0 < 1 then pose(f, f.givre, CFrame.new(f.centre)) end
	if not f.cristauxPartis and t >= 0.02 then
		f.cristauxPartis = true
		f.cristaux:Emit(math.floor(18 * f.lod))
	end
	-- la lame passe : paillettes d'or le long du ruban
	if not f.coupeFaite and t >= 0.50 then
		f.coupeFaite = true
		f.hote.CFrame = CFrame.new(f.pointCoupe)
		f.paillettes:Emit(math.floor(16 * f.lod))
	end
	-- la boîte se ferme : petite bouffée de neige
	if not f.boiteFermee and t >= BS.MURS[2] then
		f.boiteFermee = true
		f.hote.CFrame = f.B * CFrame.new(0, H * 0.6, 0)
		f.neige:Emit(math.floor(8 * f.lod))
	end

	-- la BOÎTE : repère (secousses, sauts)
	local amp = 0
	if t >= BS.SECOUE[1] and t < BS.POP then amp = 0.03 + 0.08 * seg(t, BS.SECOUE[1], BS.SECOUE[2]) end
	local saut = 0
	for _, s in ipairs(BS.SAUTS) do saut += math.sin(math.pi * seg(t, s, s + 0.14)) end
	local R = f.B * CFrame.new(0, 0.12 + 0.22 * saut, 0) * CFrame.Angles(amp * math.sin(t * 46), 0, amp * math.sin(t * 37 + 1))
	local finBoite = seg(t, 2.9, 3.35)
	if t >= BS.MURS[1] - 0.06 then
		-- fond
		transp(f.fond, math.max(1 - seg(t, BS.MURS[1] - 0.06, BS.MURS[1] + 0.02), finBoite))
		pose(f, f.fond, R * CFrame.new(0, 0.1, 0))
		-- parois : à plat au sol, elles se lèvent l'une après l'autre (charnière en bas), retombent au POP
		for _, m in ipairs(f.murs) do
			local pli
			if t < BS.POP then
				pli = DEMI_PI * (1 - outBack(seg(t, m.ti, m.ti + 0.17), 1.6))
			else
				pli = DEMI_PI * in2(seg(t, m.tf, m.tf + 0.22)) - 0.14 * math.sin(math.pi * seg(t, m.tf + 0.22, m.tf + 0.38))
			end
			local tr = math.max(1 - seg(t, m.ti - 0.06, m.ti + 0.02), finBoite)
			local ch = R * CFrame.Angles(0, m.a, 0) * CFrame.new(0, 0, -W / 2) * CFrame.Angles(-pli, 0, 0)
			m.cf = ch * CFrame.new(0, H / 2, 0)
			pose(f, m.mur, m.cf)
			pose(f, m.bande, ch * CFrame.new(0, H / 2, -0.15))
			transp(m.mur, tr)
			transp(m.bande, tr)
		end
	end

	-- le COUVERCLE : tombe en tournant, saute pendant les secousses, s'envole au POP
	if t >= BS.COUVERCLE[1] then
		local cfL, tr = nil, 0
		if t < BS.POP then
			local u = seg(t, BS.COUVERCLE[1], BS.COUVERCLE[2])
			local hop = 0
			for _, s in ipairs(BS.SAUTS) do hop += math.sin(math.pi * seg(t, s + 0.02, s + 0.2)) end
			cfL = R * CFrame.new(0, H + 0.35 + 7 * (1 - in2(u)) + 0.6 * hop, 0)
				* CFrame.Angles(0.12 * hop + 1.5 * amp * math.sin(t * 53), (1 - u) * 2.2, 0.1 * hop)
			f.cfCouvercle = cfL
		else
			local tau = t - BS.POP
			if not f.vCouvercle then
				f.vCouvercle = Vector3.new(0, 34, 0) + f.dir * 9 + f.droite * ((math.random() < 0.5 and -1 or 1) * hasard(6, 9)) -- (sur le côté : pas devant le hérisson)
			end
			local c0 = f.cfCouvercle or (R * CFrame.new(0, H + 0.35, 0))
			cfL = CFrame.new(balistique(c0.Position, f.vCouvercle, tau)) * c0.Rotation * CFrame.Angles(tau * 6, tau * 2, tau * 3)
			tr = seg(tau, 0.45, 0.9)
		end
		if tr < 1 then
			for _, e in ipairs(f.couvercle) do
				pose(f, e.p, cfL * e.rel)
				transp(e.p, tr)
			end
		elseif not f.couvercleCache then
			f.couvercleCache = true
			for _, e in ipairs(f.couvercle) do transp(e.p, 1) end
		end
	end

	-- le RUBAN : le trait de la lame, puis la spirale
	local visibleRuban = t >= BS.RUBAN[1] and t < BS.MURS[2] + 0.04
	if visibleRuban then
		local u = out3(seg(t, BS.RUBAN[1], BS.RUBAN[2]))
		local n = #f.ruban
		local a = pointRuban(f, 0, t)
		for i, p in ipairs(f.ruban) do
			local s0, s1 = (i - 1) / n, i / n
			if s0 >= u then
				pose(f, p, LOIN)
			else
				local b = pointRuban(f, math.min(s1, u), t)
				local d = b - a
				local len = d.Magnitude
				if len < 0.02 then
					pose(f, p, LOIN)
				else
					local x = d / len
					local haut = Vector3.yAxis - x * x.Y
					haut = haut.Magnitude > 0.1 and haut.Unit or f.dir
					local largeur = f.largeurRuban * (1 - 0.35 * fondu)
					p.Size = Vector3.new(len + 0.05, largeur, 0.06)
					pose(f, p, CFrame.fromMatrix((a + b) / 2, x, haut, x:Cross(haut)))
				end
				a = b
			end
		end
	elseif not f.rubanCache and t >= BS.MURS[2] then
		f.rubanCache = true
		for _, p in ipairs(f.ruban) do pose(f, p, LOIN) end
	end

	-- PIQUANTS qui percent les parois pendant les secousses
	if t >= BS.SECOUE[1] and t < BS.POP then
		for _, pt in ipairs(f.pointes) do
			local m = f.murs[pt.k]
			local l = pt.L * outBack(seg(t, pt.ti, pt.ti + 0.1), 1.8) * (0.85 + 0.15 * math.sin(t * 25 + pt.ph))
			placerPiquant(f, pt.q, m.cf * Vector3.new(pt.u, pt.v, 0.25), m.cf:VectorToWorldSpace(pt.d), l)
		end
	elseif t >= BS.POP and not f.pointesCachees then
		f.pointesCachees = true
		for _, pt in ipairs(f.pointes) do placerPiquant(f, pt.q, Vector3.zero, Vector3.yAxis, 0) end
	end

	-- le HÉRISSON sur son ressort
	if t >= BS.POP and t < BS.ECLAT then
		local tau = t - BS.POP
		local hs = f.Hs * (1 - math.exp(-7 * tau) * math.cos(16 * tau))
		local roule = out3(seg(t, BS.ROULE[1], BS.ROULE[2]))
		local yC = f.Y0 + hs
		local bal = math.exp(-1.6 * tau)
		-- il sort de trois quarts (on voit son museau pointu et ses piquants), puis tourne la tête vers le tueur
		local regard = 0.62 - 0.45 * out3(seg(t, BS.CLIN - 0.18, BS.CLIN - 0.04))
		local cfH = R * CFrame.new(0, yC, 0) * CFrame.Angles(0, regard + 7 * in2(roule), 0)
			* CFrame.Angles(0.18 * math.sin(tau * 10) * bal, 0, 0.3 * math.sin(tau * 7.5) * bal + 0.08 * math.sin(tau * 3) * (1 - roule))
		f.centreH = cfH.Position
		local clin = t >= BS.CLIN and t < BS.CLIN + 0.13
		local k = 1 - roule
		for _, e in ipairs(f.hParts) do
			if e.visage then
				local s = e.taille0 * math.max(k, 0.02)
				if e.oeil and clin then s = Vector3.new(s.X, s.Y * 0.12, s.Z) end
				if e.p.Size ~= s then e.p.Size = s end
				pose(f, e.p, cfH * (CFrame.new(e.rel.Position * (0.45 + 0.55 * k)) * e.rel.Rotation))
			else
				local s = e.taille0 * (1 + 0.08 * roule)
				if e.p.Size ~= s then e.p.Size = s end
				pose(f, e.p, cfH * e.rel)
			end
		end
		-- piquants : se hérissent au POP, puis tout autour quand il se roule en boule
		local herisse = outBack(seg(tau, 0, 0.28), 1.5)
		for _, q in ipairs(f.piquants) do
			local dl = q.dir:Lerp(q.dirBoule, roule).Unit
			local d = cfH:VectorToWorldSpace(dl)
			local base = cfH * q.base:Lerp(q.baseBoule, roule)
			local l = q.L * (0.35 + 0.65 * herisse) * (1 + 0.2 * roule)
			placerPiquant(f, q, base, d, l)
			q.dirMonde = d
			q.posPop = base + d * (l * 0.5)
		end
		-- la guirlande au bout de quelques piquants
		for i, l in ipairs(f.lumieres) do
			local q = f.piquants[l.iPiquant]
			if q and q.posPop then
				local pos = q.posPop + q.dirMonde * (q.L * 0.55 + 0.1)
				l.posPop = pos
				pose(f, l.p, CFrame.new(pos))
				transp(l.p, ((math.floor(t * 7 + i * 0.7) % 3) ~= 0 or roule > 0) and 0 or 0.8)
			end
		end
		-- le ressort doré (de fond de la boîte jusque sous le hérisson)
		local y0, y1 = 0.25, yC - 1.0 * f.taille
		local n = #f.ressort
		local rr = 0.5 * f.taille
		local a = R * Vector3.new(rr, y0, 0)
		for i, p in ipairs(f.ressort) do
			local s = i / n
			local ang = s * BS.SPIRES * math.pi * 2
			local b = R * Vector3.new(math.cos(ang) * rr, y0 + s * (y1 - y0), math.sin(ang) * rr)
			local d = b - a
			local len = d.Magnitude
			if len > 0.01 then
				p.Size = Vector3.new(len + 0.03, 0.15, 0.15)
				pose(f, p, CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, DEMI_PI, 0))
			end
			a = b
		end
	end
	-- POP : confettis d'or + neige qui sortent de la boîte
	if not f.boiteOuverte and t >= BS.POP then
		f.boiteOuverte = true
		f.hote.CFrame = f.B * CFrame.new(0, H, 0)
		f.paillettes:Emit(math.floor(28 * f.lod))
		f.neige:Emit(math.floor(10 * f.lod))
	end

	-- ÉCLAT : la boule de piquants éclate (comme le Sheriff)
	if t >= BS.ECLAT then
		if not f.eclate then
			for _, e in ipairs(f.hParts) do e.p.Transparency = 1 end
			for _, p in ipairs(f.ressort) do p.Transparency = 1 end
			local c = f.centreH or (f.B * Vector3.new(0, f.Y0 + f.Hs, 0))
			f.centrePop = c
			f.hote.CFrame = CFrame.new(c)
			preparerEclat(f, c, f.force)
			-- (vu en jeu : ce qui partait vers le tueur passait en énorme devant sa caméra) -> sur les côtés et vers l'arrière
			local vers = -f.dir
			for _, liste in ipairs({ f.piquants, f.lumieres, f.boules }) do
				for _, o in ipairs(liste) do
					local k = o.v:Dot(vers)
					if k > 0 then o.v -= vers * (k * 1.4) end
				end
			end
		end
		majEclats(f, t)
		if f.anneau then
			local dp = t - BS.ECLAT
			majCercle(f.anneau, (1 + 12 * out3(seg(dp, 0, 0.7))) * f.taille, 0.1 + 0.9 * seg(dp, 0.25, 0.8))
		end
	end
	-- éclairs (POP de la boîte, éclat du hérisson) et lumière
	local dpE = t - BS.ECLAT
	if dpE >= 0 and dpE < 0.45 then
		f.flash.Size = Vector3.one * ((f.special and 4.4 or 3.2) * f.force * out3(seg(dpE, 0, 0.12)))
		transp(f.flash, 0.3 + 0.7 * seg(dpE, 0.06, 0.36))
		pose(f, f.flash, CFrame.new(f.centrePop or f.centre))
	elseif f.flash.Transparency < 1 then
		f.flash.Transparency = 1
	end
	local dpP = t - BS.POP
	f.lumiere.Brightness = math.max((dpP >= 0) and (3 * (1 - seg(dpP, 0, 0.4))) or 0, (dpE >= 0) and (5 * (1 - seg(dpE, 0, 0.5))) or 0)
	if f.chute.Enabled and t >= BS.FIN - 0.55 then f.chute.Enabled = false end

	if #f.bulkP > 0 then workspace:BulkMoveTo(f.bulkP, f.bulkC, Enum.BulkMoveMode.FireCFrameChanged) end
end

-- une pièce du hérisson, dans son repère (-Z = vers le tueur)
local function pieceHerisson(f, taille, rel, couleur, visage, matiere)
	local p = piece(taille * f.taille, LOIN, couleur, matiere or Enum.Material.SmoothPlastic, f.dossier, "boule")
	local e = { p = p, rel = CFrame.new(rel.Position * f.taille) * rel.Rotation, taille0 = taille * f.taille, visage = visage }
	table.insert(f.hParts, e)
	return e
end

-- modele = corps de la victime, posTueur = position du tueur, serie = série de kills du tueur (ce kill compris)
function M.demarrerCouteau(modele, impact, posTueur, serie, dossierParent, charge)
	if typeof(modele) ~= "Instance" then return nil end
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso") or modele:FindFirstChild("HumanoidRootPart")
	if not torse then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local special = M.estSpecial(serie)
	local plus = special and math.clamp(serie - 5, 0, 5) or 0
	local bas, haut = math.huge, -math.huge
	local corps = {}
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
			table.insert(corps, { p = d, t0 = d.Transparency })
		elseif d:IsA("Decal") and d.Transparency < 0.95 then
			table.insert(corps, { p = d, t0 = d.Transparency })
		end
	end
	if bas == math.huge then return nil end
	local cam = workspace.CurrentCamera
	local centreT = torse.Position
	local distance = cam and (cam.CFrame.Position - centreT).Magnitude or 0
	local dir = typeof(posTueur) == "Vector3" and (centreT - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	dir = dir.Magnitude > 0.01 and dir.Unit or Vector3.new(0, 0, -1)
	local lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1)
	local taille = (special and 1.18 or 1) * (1 + 0.03 * plus)
	local f = {
		t0 = os.clock(), modele = modele, fin = BS.FIN, maj = majBoite, corps = corps, special = special, serie = serie,
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		volume = volumeEffets() * ((typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8) and 1
			or math.clamp(1 - (distance - 25) / 250, 0.25, 0.85)),
		lod = lod, taille = taille, force = (special and 1.2 or 1) * (1 + 0.05 * plus),
		C = { special = special, POP = BS.ECLAT, FIN = BS.FIN }, -- (pour preparerEclat / majEclats)
		dir = dir, droite = dir:Cross(Vector3.yAxis).Unit,
		piquants = {}, lumieres = {}, boules = {}, hParts = {}, couvercle = {}, murs = {}, ruban = {}, ressort = {},
		pointes = {}, iSon = 1, bulkP = {}, bulkC = {},
	}
	f.cx, f.cz = centreT.X, centreT.Z
	f.hb = haut - bas
	f.centre = Vector3.new(centreT.X, (bas + haut) / 2 + 0.2, centreT.Z)
	local params = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { cartes }
	else
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { modele, dossierParent }
	end
	local sol = workspace:Raycast(centreT, Vector3.new(0, -9, 0), params)
	f.ySol = sol and (sol.Position.Y + 0.02) or bas
	local pied = Vector3.new(f.cx, f.ySol, f.cz)
	f.B = CFrame.lookAt(pied, pied - dir) -- (-Z = vers le tueur)
	f.W = 3.8 * taille
	f.H = 3.8 * taille
	f.Y0 = 1.6 * taille
	f.Hs = f.H + 1.6 * taille - f.Y0
	local W, H = f.W, f.H

	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut) : la taille, un peu devant
	local lt = modele:FindFirstChild("LowerTorso")
	local yTaille = lt and (lt.Position.Y + lt.Size.Y * 0.5) or (centreT.Y - torse.Size.Y * 0.2)
	f.pointCoupe = Vector3.new(f.cx, yTaille, f.cz) - dir * 0.35
	pcall(function() modele:SetAttribute("CoupeCouteau", f.pointCoupe) end)
	f.longueurTrait = math.max(torse.Size.X, 2) + 3
	f.debutTrait = f.pointCoupe - dir * 0.45 - f.droite * (f.longueurTrait / 2) -- (devant le ventre)
	f.rRuban = math.max(torse.Size.X, 2) * 0.62
	f.largeurRuban = 0.42 * taille

	f.dossier = Instance.new("Folder")
	f.dossier.Name = special and "FinisherCouteauHollyquillSpecial" or "FinisherCouteauHollyquill"
	f.dossier.Parent = dossierParent or workspace

	-- le corps GÈLE (voile bleu glacé, caché derrière les murs)
	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = GLACE
	hl.OutlineColor = GIVRE
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.gel = hl
	f.givre = piece(Vector3.one * 0.4, CFrame.new(f.centre), GIVRE, Enum.Material.Neon, f.dossier, "boule")
	f.givre.Transparency = 1
	f.flash = piece(Vector3.one * 0.4, LOIN, special and OR or GIVRE, Enum.Material.Neon, f.dossier, "boule")
	f.flash.Transparency = 1

	-- particules et lumière (l'hôte se déplace : coupe, boîte, hérisson)
	f.hote = piece(Vector3.one * 0.2, CFrame.new(f.centre), GIVRE, Enum.Material.SmoothPlastic, f.dossier)
	f.hote.Transparency = 1
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = special and OR or Color3.fromRGB(255, 226, 170)
	f.lumiere.Range = special and 14 or 11
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = f.hote
	f.cristaux = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(GIVRE, GLACE), LightEmission = 0.8,
		Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(180, 180),
		Drag = 2, Acceleration = Vector3.new(0, 2, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.05) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05), NumberSequenceKeypoint.new(1, 1) }),
	})
	f.neige = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new(Color3.fromRGB(244, 249, 255)), LightEmission = 0.35,
		Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(9, 22), SpreadAngle = Vector2.new(180, 180),
		Drag = 3.5, Acceleration = Vector3.new(0, -4, 0), Rotation = NumberRange.new(0, 360),
		-- (un kill au couteau se voit de tout près : bouffées plus petites que celles du Sheriff)
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(1, 2.4) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(1, 1) }),
	})
	f.paillettes = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(OR, Color3.fromRGB(255, 236, 170)), LightEmission = 1,
		Lifetime = NumberRange.new(0.7, 1.3), Speed = NumberRange.new(12, 28), SpreadAngle = Vector2.new(180, 180),
		Drag = 1.6, Acceleration = Vector3.new(0, -26, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 0.06) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
	})
	local ciel = piece(Vector3.new(12, 0.1, 12) * taille, CFrame.new(pied + Vector3.new(0, 11 * taille, 0)), GIVRE, Enum.Material.SmoothPlastic, f.dossier)
	ciel.Transparency = 1
	f.chute = emetteur(ciel, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(BLANC), LightEmission = 0.3,
		Lifetime = NumberRange.new(1.2, 1.9), Speed = NumberRange.new(2, 4), SpreadAngle = Vector2.new(25, 25),
		EmissionDirection = Enum.NormalId.Bottom, Acceleration = Vector3.new(0, -3, 0), Drag = 0.5,
		RotSpeed = NumberRange.new(-90, 90), Rotation = NumberRange.new(0, 360),
		Rate = math.floor((special and 60 or 35) * lod),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.26), NumberSequenceKeypoint.new(1, 0.16) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.8, 0.3), NumberSequenceKeypoint.new(1, 1) }),
	})

	-- LA BOÎTE : rouge laqué au ruban d'or (dorée au ruban rouge à 5 kills et plus)
	local cBoite = special and Color3.fromRGB(248, 200, 88) or LAQUE -- (l'or du ruban paraissait olive sur une grande surface)
	local cRuban = special and LAQUE or OR_RUBAN
	local mBoite = special and Enum.Material.Foil or Enum.Material.SmoothPlastic
	local mRuban = special and Enum.Material.SmoothPlastic or Enum.Material.Foil
	f.fond = piece(Vector3.new(W, 0.2, W), LOIN, cBoite, mBoite, f.dossier)
	f.fond.Transparency = 1
	for k = 0, 3 do
		local mur = piece(Vector3.new(W + 0.24, H, 0.24), LOIN, cBoite, mBoite, f.dossier)
		mur.Reflectance = special and 0 or 0.08
		mur.Transparency = 1
		local bande = piece(Vector3.new(0.85 * taille, H, 0.1), LOIN, cRuban, mRuban, f.dossier)
		bande.Transparency = 1
		table.insert(f.murs, { mur = mur, bande = bande, a = k * DEMI_PI, ti = BS.MURS[1] + 0.055 * k, tf = BS.POP + 0.03 * k })
	end
	-- le couvercle : plaque, ruban en croix, nœud doré (2 boucles, 2 pans), brin de houx
	local function couv(taillePiece, rel, couleur, matiere, forme)
		local p = piece(taillePiece, LOIN, couleur, matiere, f.dossier, forme)
		table.insert(f.couvercle, { p = p, rel = rel })
		return p
	end
	local tz = taille
	couv(Vector3.new(W + 0.5, 0.7, W + 0.5), CFrame.new(), cBoite, mBoite)
	couv(Vector3.new(0.86 * tz, 0.74, W + 0.54), CFrame.new(), cRuban, mRuban)
	couv(Vector3.new(W + 0.54, 0.74, 0.86 * tz), CFrame.new(), cRuban, mRuban)
	couv(Vector3.new(0.75, 0.65, 0.75) * tz, CFrame.new(0, 0.5 * tz, 0), cRuban, mRuban, "boule")
	for _, c in ipairs({ -1, 1 }) do
		couv(Vector3.new(0.45, 1.0, 1.35) * tz, CFrame.new(c * 0.62 * tz, 0.78 * tz, 0) * CFrame.Angles(0, 0, -c * 0.75), cRuban, mRuban, "boule")
		couv(Vector3.new(0.5 * tz, 0.06, 1.5 * tz), CFrame.new(c * 0.32 * tz, 0.4, -0.85 * tz) * CFrame.Angles(0.15, c * 0.35, 0), cRuban, mRuban)
	end
	local brin = CFrame.new(0.95 * tz, 0.45, 0.8 * tz) * CFrame.Angles(0, 0.7, 0)
	couv(Vector3.new(0.5, 0.12, 1.25) * tz, brin * CFrame.new(-0.3 * tz, 0, 0) * CFrame.Angles(0, 0.5, 0.15), HOUX, Enum.Material.SmoothPlastic, "boule")
	couv(Vector3.new(0.5, 0.12, 1.25) * tz, brin * CFrame.new(0.3 * tz, 0, 0) * CFrame.Angles(0, -0.5, -0.15), HOUX, Enum.Material.SmoothPlastic, "boule")
	for i, o in ipairs({ Vector3.new(0, 0.18, -0.45), Vector3.new(0.2, 0.2, -0.3), Vector3.new(-0.18, 0.2, -0.28) }) do
		local b = couv(Vector3.one * 0.3 * tz, brin * CFrame.new(o * tz), BAIE, Enum.Material.SmoothPlastic, "boule")
		b.Reflectance = 0.3
	end
	-- le ruban qui emballe (segments)
	for i = 1, math.max(18, math.floor(BS.SEGMENTS * lod)) do
		local p = piece(Vector3.new(0.3, f.largeurRuban, 0.06), LOIN, cRuban, mRuban, f.dossier)
		table.insert(f.ruban, p)
	end
	-- les piquants qui percent les parois (le hérisson dedans s'impatiente)
	local pk = { dossier = f.dossier, piquants = {} }
	for i = 1, math.max(6, math.floor(BS.POINTES * lod)) do
		local q = nouveauPiquant(pk, nil, hasard(0.9, 1.5) * taille, 0, 0.22)
		table.insert(f.pointes, {
			q = q, k = (i - 1) % 4 + 1, u = hasard(-0.36, 0.36) * W, v = hasard(-0.28, 0.32) * H,
			d = Vector3.new(hasard(-0.35, 0.35), hasard(-0.1, 0.45), -1).Unit, L = q.L, ph = hasard(0, 6),
			ti = BS.SECOUE[1] + 0.05 + (BS.SECOUE[2] - BS.SECOUE[1] - 0.12) * (i - 1) / math.max(6, math.floor(BS.POINTES * lod)),
		})
	end

	-- LE HÉRISSON DE NOËL (original : bonnet rouge, nez « baie de houx », piquants givrés) ; -Z = vers le tueur
	pieceHerisson(f, Vector3.new(2.5, 2.3, 2.6), CFrame.new(0, 0, 0.15), CHATAIGNE, false)
	pieceHerisson(f, Vector3.new(1.65, 1.55, 1.05), CFrame.new(0, -0.2, -0.78), BEIGE, true)
	pieceHerisson(f, Vector3.new(0.8, 0.68, 1.45), CFrame.new(0, -0.32, -1.38) * CFrame.Angles(0.12, 0, 0), BEIGE, true)
	pieceHerisson(f, Vector3.new(0.4, 0.36, 0.34), CFrame.new(0, -0.22, -2.1), NOIR, true) -- (truffe noire de hérisson ; sans reflet : elle renvoyait le ciel en bleu)
	for _, c in ipairs({ -1, 1 }) do -- joues roses
		pieceHerisson(f, Vector3.new(0.34, 0.24, 0.12), CFrame.new(c * 0.55, -0.12, -1.2) * CFrame.Angles(0, c * 0.5, 0), Color3.fromRGB(250, 170, 170), true)
	end
	for _, c in ipairs({ -1, 1 }) do
		pieceHerisson(f, Vector3.new(0.36, 0.44, 0.24), CFrame.new(c * 0.42, 0.24, -1.2), NOIR, true).oeil = true
		pieceHerisson(f, Vector3.new(0.12, 0.12, 0.06), CFrame.new(c * 0.37, 0.35, -1.33), BLANC, true).oeil = true
		pieceHerisson(f, Vector3.new(0.5, 0.55, 0.25), CFrame.new(c * 0.78, 0.8, -0.5) * CFrame.Angles(0, -c * 0.3, c * 0.25), CHATAIGNE_F, true)
	end
	local bonnet = CFrame.new(0.2, 1.45, 0.1) * CFrame.Angles(0, 0, -0.45)
	pieceHerisson(f, Vector3.new(1.0, 1.6, 1.0), bonnet, LAQUE, true)
	pieceHerisson(f, Vector3.new(1.55, 0.42, 1.55), CFrame.new(0, 1.0, 0.05), BLANC, true)
	-- brin de houx sur le bonnet (comme le Sheriff)
	pieceHerisson(f, Vector3.new(0.5, 0.1, 0.22), CFrame.new(-0.3, 1.12, -0.68) * CFrame.Angles(0.4, 0.3, 0.35), HOUX, true)
	pieceHerisson(f, Vector3.new(0.5, 0.1, 0.22), CFrame.new(-0.7, 1.08, -0.55) * CFrame.Angles(0.4, -0.4, -0.3), HOUX, true)
	pieceHerisson(f, Vector3.one * 0.2, CFrame.new(-0.5, 1.16, -0.74), BAIE, true)
	pieceHerisson(f, Vector3.one * 0.2, CFrame.new(-0.36, 1.24, -0.7), BAIE, true)
	if special then
		pieceHerisson(f, Vector3.one * 0.62, bonnet * CFrame.new(0, 0.85, 0), OR, true, Enum.Material.Neon)
	else
		pieceHerisson(f, Vector3.one * 0.5, bonnet * CFrame.new(0, 0.82, 0), BLANC, true)
	end
	-- ses piquants : sur le dos et le dessus (couchés vers l'arrière), qui passent tout autour en boule
	local n = math.floor(BS.PIQUANTS * 2.2)
	local garde = math.max(16, math.floor(BS.PIQUANTS * lod))
	local pris = 0
	for i = 1, n do
		if pris >= garde then break end
		local y = 1 - 2 * (i - 0.5) / n
		local r = math.sqrt(1 - y * y)
		local a = i * 2.39996
		local d = Vector3.new(math.cos(a) * r, y, math.sin(a) * r)
		local surBonnet = d.Y > 0.7 and d.Z < 0.3
		if d.Z > -0.32 and d.Y > -0.55 and not surBonnet then
			pris += 1
			local q = nouveauPiquant(f, (d + Vector3.new(0, 0.15, 0.7)).Unit, hasard(1.15, 1.65) * taille, 0, 0.23)
			q.dirBoule = d
			q.base = Vector3.new(d.X * 1.1, d.Y * 1.0, d.Z * 1.15 + 0.15) * taille
			q.baseBoule = d * 1.05 * taille
			if (pris % 5) == 0 then q.corps.Color = SAPIN end
		end
	end
	-- sa guirlande (rouge, vert, or) au bout de quelques piquants
	local nl = math.max(4, math.floor((BS.LUMIERES + (special and 5 or 0)) * lod))
	for i = 1, nl do
		local l = nouvelleLumiere(f, LUMIERES[(i - 1) % 3 + 1], 0.34)
		l.iPiquant = math.floor((i - 1) * #f.piquants / nl) + 1
	end
	-- le ressort doré
	for i = 1, math.max(16, math.floor(BS.RESSORT * lod)) do
		table.insert(f.ressort, piece(Vector3.new(0.3, 0.15, 0.15), LOIN, OR_RUBAN, Enum.Material.Foil, f.dossier))
	end
	-- boules de Noël qui volent à l'éclat
	for i = 1, special and 6 or 3 do
		local b = piece(Vector3.one * hasard(0.5, 0.7), LOIN, LUMIERES[(i - 1) % 3 + 1], Enum.Material.SmoothPlastic, f.dossier, "boule")
		b.Reflectance = 0.25
		b.Transparency = 1
		table.insert(f.boules, { p = b })
	end
	-- 5 kills et plus : l'anneau de givre au sol
	if special then
		f.porteurSol = piece(Vector3.one * 0.2, CFrame.new(pied + Vector3.new(0, 0.06, 0)), GLACE, Enum.Material.SmoothPlastic, f.dossier)
		f.porteurSol.Transparency = 1
		f.anneau = cercle(f.porteurSol, GLACE, 0.35)
		majCercle(f.anneau, 0.5, 1)
	end

	-- le son : un seul fichier calé sur les moments (secours : sons sous licence du jeu)
	local id = special and BS.SON_SPECIAL or BS.SON
	local m = (id ~= "rbxassetid://0") and modeleSon(id) or nil
	if m and m.IsLoaded and m.TimeLength > 0 then
		jouerSon(id, 1.05 * f.volume, f.vitesse, BS.FIN / f.vitesse + 1)
	else
		f.secours = secoursBoite()
	end
	majBoite(f, 0, 0)
	return f
end

return M
