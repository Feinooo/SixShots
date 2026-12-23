--[[
	SIX SHOTS — FINISHER « WYRMFIRE » (le revolver dragon, MYTHIC).
	ModuleScript « FinisherWyrmfire » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers (nom "Wyrmfire",
	champ `finisher` de la fiche du skin) : M.demarrer(...) renvoie un effet { t0, vitesse, maj, fin, dossier, modele }
	que la boucle de Finishers fait avancer chaque image, puis détruit. Tout est LOCAL et purement visuel.

	Direction artistique : docs/wyrmfire/DIRECTION_ARTISTIQUE.md. Rien du Hollyquill (règle du user) : ici, du FEU, du
	CHARBON et des CENDRES, et une tête de dragon.

	FINISHER NORMAL (2,6 s) — « INCINÉRATION » :
	  0.00  embrasement : éclair orange au point touché, le feu prend membre par membre en partant de l'impact
	  0.05-0.80  le corps brûle (flammes sur chaque membre, voile de braise), il noircit peu à peu
	  0.85  CHARBON : les flammes tombent, le corps est une statue de charbon fendue de lave qui rougeoie, il fume
	  1.50  il S'EFFONDRE en cendres, du haut vers le bas : morceaux de charbon qui tombent et s'émiettent, bouffées de
	        cendre, braises qui montent ; un petit tas de cendres rougeoyant reste au sol et s'éteint
	PALIER SPÉCIAL (série de 5 kills et plus, 3,6 s) — « WYRM'S MAW » :
	  0.00  le sol se FEND sous la victime : fissures de lave, une mare de lave s'ouvre juste derrière elle ; elle prend feu
	        par les pieds et devient charbon (0.95)
	  0.50-1.10  une TÊTE DE DRAGON de feu (ReplicatedStorage.WyrmfireTete) jaillit de la mare, se dresse au-dessus d'elle
	  1.20 / 1.40 / 1.60  trois coups de TAMBOUR : la tête tressaille, ses yeux et la lave battent
	  1.80  RUGISSEMENT : elle se cabre, gueule grande ouverte, souffle un jet de feu vers le ciel
	  2.05-2.25  elle PLONGE sur la victime et CLAQUE des mâchoires (2.25 : la victime disparaît dans sa gueule)
	  2.40  COLONNE DE FEU à l'endroit de la victime ; la tête replonge dans le sol ; les cendres montent dans la chaleur
	  -> 3.6  les fissures refroidissent et s'éteignent
	  Au-delà de 5 : chaque kill de plus grandit la tête et le feu (jusqu'à 10).
	Le SON de chaque finisher est un seul fichier fait maison calé sur ces moments (audio/wyrmfire : WF_Finisher,
	WF_Finisher_Special ; moments du contrat docs/wyrmfire/CONTRAT_SONS.md).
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

-- palette (DIRECTION_ARTISTIQUE §2)
local BRAISE = Color3.fromRGB(255, 110, 30)
local FEU_JAUNE = Color3.fromRGB(255, 206, 96)
local BLANC_CHAUD = Color3.fromRGB(255, 240, 200)
local LAVE = Color3.fromRGB(255, 92, 14)
local LAVE_SOMBRE = Color3.fromRGB(120, 24, 8)
local BRAISE_MORCEAU = Color3.fromRGB(255, 120, 30) -- morceaux de braise (en néon : un orange qui ne vire pas au rouge pur)
local TETE = Color3.fromRGB(205, 52, 10)      -- tête de dragon du finisher spécial (néon : rouge-orange, sinon il vire au jaune)
local TETE_VIVE = Color3.fromRGB(225, 66, 14)  -- ... quand elle bat (tambours, rugissement, claquement)
local CHARBON = Color3.fromRGB(32, 26, 24)
local CENDRE = Color3.fromRGB(86, 80, 76)
local FUMEE = Color3.fromRGB(46, 40, 38)
local ROCHE = Color3.fromRGB(28, 22, 20)
local GRAVITE = 62
local LOIN = CFrame.new(0, -5000, 0)
local HAUT = Vector3.yAxis

-- moments (s) : les mêmes que WF_Finisher / WF_Finisher_Special (docs/wyrmfire/CONTRAT_SONS.md)
local NORMAL = {
	special = false, EMBRASE = { 0.00, 0.30 }, FEU = { 0.05, 0.80 }, CHARBON = 0.85, EFFONDRE = { 1.50, 1.70 }, FIN = 2.6,
	MEMBRES = 10,
	SON = "rbxassetid://93658706932507", -- WF_Finisher (fait maison)
}
local SPECIAL = {
	special = true, FISSURES = { 0.00, 0.40 }, EMBRASE = { 0.05, 0.40 }, FEU = { 0.10, 0.90 }, CHARBON = 0.95,
	SURGIT = { 0.50, 1.10 }, TAMBOURS = { 1.20, 1.40, 1.60 }, RUGIT = 1.80, PLONGE = { 2.05, 2.22 }, CHOMP = 2.25,
	COLONNE = 2.40, REPLONGE = { 2.45, 3.10 }, FIN = 3.6, MEMBRES = 8, LONGUEUR = 10.5, FISSURES_NB = 11,
	SON = "rbxassetid://86789060695790", -- WF_Finisher_Special (fait maison)
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL
M.SERIE_SPECIAL = 5

-- secours si le fichier son n'est pas (encore) jouable : sons sous licence déjà utilisés par le jeu
local SECOURS = {
	WHOOSH = "rbxassetid://9119467553", CLUNK = "rbxassetid://9125626478", CLAC = "rbxassetid://16480551554",
}
local function secours(C)
	if not C.special then
		return {
			{ 0.00, SECOURS.WHOOSH, 0.4, 0.55, 0.9 },
			{ C.EFFONDRE[1], SECOURS.CLUNK, 0.35, 0.55, 0.7 },
		}
	end
	local l = {
		{ 0.00, SECOURS.CLUNK, 0.4, 0.5, 0.6 },
		{ C.SURGIT[1], SECOURS.WHOOSH, 0.5, 0.45, 1.0 },
		{ C.RUGIT, SECOURS.WHOOSH, 0.6, 0.38, 1.0 },
		{ C.CHOMP, SECOURS.CLAC, 0.7, 0.55, 0.4 },
		{ C.COLONNE, SECOURS.WHOOSH, 0.5, 0.7, 1.0 },
	}
	for _, td in ipairs(C.TAMBOURS) do table.insert(l, { td, SECOURS.CLUNK, 0.4, 0.42, 0.45 }) end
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
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end
local function cloche(x, a, b) return math.sin(math.pi * seg(x, a, b)) end
local function hasard(a, b) return a + math.random() * (b - a) end
local function pic(x, m, d)
	if x <= 0 then return 0 end
	if x < m then return out3(x / m) end
	return 1 - doux(math.clamp((x - m) / d, 0, 1))
end
local function autour(p, rot) return CFrame.new(p) * rot * CFrame.new(-p) end
local function nombre(a, b) return NumberRange.new(a, b) end
local function suite(...)
	local pts, args = {}, { ... }
	for i = 1, #args, 2 do table.insert(pts, NumberSequenceKeypoint.new(args[i], args[i + 1])) end
	return NumberSequence.new(pts)
end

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
	if forme == "cyl" then
		p.Shape = Enum.PartType.Cylinder
	elseif forme == "coin" then
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Wedge
		m.Parent = p
	elseif forme == "dome" then
		-- ellipsoïde à la taille de la pièce (posée à moitié dans le sol : un dôme)
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	end
	p.Parent = parent
	return p
end
local function hote(cf, taille, parent)
	local p = piece(taille or Vector3.one * 0.2, cf, BRAISE, Enum.Material.SmoothPlastic, parent)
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

-- les émetteurs du feu (les mêmes textures que le reste du jeu, réglages à lui)
-- (réglés à l'écran : de grosses flammes orange bien pleines, lisibles de loin et en plein jour)
local function flammes(parent, k, props)
	local base = {
		Texture = "rbxasset://textures/particles/fire_main.dds", EmissionDirection = Enum.NormalId.Top,
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 214, 120)),
			ColorSequenceKeypoint.new(0.25, Color3.fromRGB(255, 140, 40)), ColorSequenceKeypoint.new(0.7, Color3.fromRGB(230, 70, 14)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(120, 30, 10)) }),
		LightEmission = 0.85, Lifetime = nombre(0.35, 0.65), Speed = nombre(2 * k, 5 * k), SpreadAngle = Vector2.new(20, 20),
		Acceleration = Vector3.new(0, 9 * k, 0), Drag = 1.5, Rotation = nombre(0, 360), RotSpeed = nombre(-120, 120),
		Size = suite(0, 1.4 * k, 0.35, 2.2 * k, 1, 0.4 * k),
		Transparency = suite(0, 0.35, 0.15, 0.1, 0.7, 0.35, 1, 1),
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
	}
	for c, v in pairs(props or {}) do base[c] = v end
	local e = emetteur(parent, base)
	pcall(function() e.Brightness = 2.2 end)
	return e
end
local function braises(parent, k, props)
	local base = {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Top,
		Color = ColorSequence.new(FEU_JAUNE, BRAISE), LightEmission = 1,
		Lifetime = nombre(0.6, 1.4), Speed = nombre(2 * k, 6 * k), SpreadAngle = Vector2.new(50, 50),
		Acceleration = Vector3.new(0, 4 * k, 0), Drag = 1.2, Rotation = nombre(0, 360),
		Size = suite(0, 0.16 * k, 1, 0),
		Transparency = suite(0, 0, 0.7, 0.25, 1, 1),
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
	}
	for c, v in pairs(props or {}) do base[c] = v end
	return emetteur(parent, base)
end
local function fumee(parent, k, props)
	local base = {
		Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Top,
		Color = ColorSequence.new(FUMEE), LightEmission = 0,
		Lifetime = nombre(0.9, 1.6), Speed = nombre(1 * k, 3 * k), SpreadAngle = Vector2.new(30, 30),
		Acceleration = Vector3.new(0, 2 * k, 0), Drag = 1, Rotation = nombre(0, 360), RotSpeed = nombre(-40, 40),
		Size = suite(0, 0.8 * k, 1, 2.6 * k),
		Transparency = suite(0, 0.55, 0.4, 0.65, 1, 1),
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
	}
	for c, v in pairs(props or {}) do base[c] = v end
	return emetteur(parent, base)
end

---------------------------------------------------------------------------
-- SONS (2D, plein pour le tueur, plus bas avec la distance pour les autres : comme les autres finishers)
---------------------------------------------------------------------------
local dossierSons = SoundService:FindFirstChild("FinisherWyrmfireCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "FinisherWyrmfireCache"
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
-- moment où le corps disparaît (pour Finishers, quand l'effet n'est pas joué : trop loin ou trop d'effets)
function M.eclat(serie)
	return M.estSpecial(serie) and SPECIAL.CHOMP or NORMAL.EFFONDRE[1]
end

---------------------------------------------------------------------------
-- LE CORPS : membres qui brûlent, noircissent, puis tombent en cendres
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

local function preparerCorps(f, modele, impact)
	local membres, decals, vetements = {}, {}, {}
	local bas, haut = math.huge, -math.huge
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
			table.insert(membres, { p = d, t0 = d.Transparency, c0 = d.Color, volume = d.Size.X * d.Size.Y * d.Size.Z })
		elseif d:IsA("Decal") and d.Transparency < 0.95 then
			table.insert(decals, { p = d, t0 = d.Transparency })
		elseif d:IsA("Clothing") then
			table.insert(vetements, { p = d, c0 = d.Color3 })
		end
	end
	if bas == math.huge then return false end
	f.membres, f.decals, f.vetements = membres, decals, vetements
	f.bas, f.haut = bas, haut
	-- ordre du feu : depuis le point touché (normal) ou depuis les pieds (spécial : le sol s'ouvre)
	local source = (typeof(impact) == "Vector3") and impact or f.centre
	local loin = 0.01
	for _, m in ipairs(membres) do
		m.dist = f.C.special and (m.p.Position.Y - bas) or (m.p.Position - source).Magnitude
		loin = math.max(loin, m.dist)
	end
	local E = f.C.EMBRASE
	for _, m in ipairs(membres) do
		m.ti = E[1] + (E[2] - E[1]) * (m.dist / loin)
		-- effondrement : du haut vers le bas
		local h = (m.p.Position.Y - bas) / math.max(haut - bas, 0.1)
		m.te = f.C.special and f.C.CHOMP or (f.C.EFFONDRE[1] + (f.C.EFFONDRE[2] - f.C.EFFONDRE[1]) * (1 - h))
	end
	-- les plus gros membres portent le feu (un hôte invisible à leur place : le corps est figé)
	local tries = table.clone(membres)
	table.sort(tries, function(a, b) return a.volume > b.volume end)
	local n = math.max(4, math.floor(f.C.MEMBRES * f.lod))
	f.foyers = {}
	for i = 1, math.min(n, #tries) do
		local m = tries[i]
		local taille = Vector3.new(math.max(m.p.Size.X, 0.5), math.max(m.p.Size.Y, 0.5), math.max(m.p.Size.Z, 0.5))
		local h = hote(m.p.CFrame, taille, f.dossier)
		local k = math.clamp(taille.Magnitude / 2.2, 0.6, 1.2) * f.taille
		m.foyer = {
			hote = h,
			feu = flammes(h, k),
			braises = braises(h, k * 0.8),
			fumee = fumee(h, k * 0.8),
			-- bouffée de cendre quand le membre s'effondre : un vrai nuage gris qui cache la chute des morceaux
			cendre = fumee(h, k, {
				Color = ColorSequence.new(Color3.fromRGB(78, 72, 68), Color3.fromRGB(52, 48, 46)), Lifetime = nombre(0.9, 1.5),
				Speed = nombre(2 * k, 6 * k), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -3 * k, 0), Drag = 3,
				Size = suite(0, 1.2 * k, 0.4, 2.6 * k, 1, 3.4 * k), Transparency = suite(0, 0.12, 0.5, 0.45, 1, 1),
			}),
		}
		table.insert(f.foyers, m)
	end
	-- voile : braise pendant le feu, charbon fendu de lave ensuite (caché derrière les murs, comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = BRAISE
	hl.OutlineColor = LAVE
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.voile = hl
	return true
end

-- morceaux de charbon qui tombent et s'émiettent quand un membre s'effondre
local function morceaux(f, m)
	local p = m.p
	local nb = math.max(1, math.floor(3 * f.lod + 0.5))
	for _ = 1, nb do
		local s = Vector3.new(hasard(0.2, 0.45), hasard(0.2, 0.45), hasard(0.2, 0.45)) * math.clamp(p.Size.Magnitude / 2, 0.6, 1.3)
		local local0 = Vector3.new(hasard(-0.4, 0.4) * p.Size.X, hasard(-0.4, 0.4) * p.Size.Y, hasard(-0.4, 0.4) * p.Size.Z)
		local pos = p.CFrame:PointToWorldSpace(local0)
		local braise = math.random() < 0.25
		local q = piece(s, CFrame.new(pos), braise and BRAISE_MORCEAU or CHARBON, braise and Enum.Material.Neon or Enum.Material.Slate,
			f.dossier, (math.random() < 0.5) and "coin" or nil)
		local ecart = Vector3.new(pos.X - f.centre.X, 0, pos.Z - f.centre.Z)
		ecart = (ecart.Magnitude > 1e-3) and ecart.Unit or Vector3.xAxis
		table.insert(f.morceaux, {
			p = q, p0 = pos, t0 = m.te, s0 = s, braise = braise,
			v = ecart * hasard(1.5, 4.5) + Vector3.new(hasard(-1, 1), hasard(0, 3), hasard(-1, 1)),
			axe = Vector3.new(hasard(-1, 1), hasard(-1, 1), hasard(-1, 1)).Unit, tourne = hasard(4, 10),
		})
	end
end

local function majCorps(f, t, dt)
	local C = f.C
	-- membres : ils noircissent après avoir pris feu, puis tombent en cendres
	local tch = C.CHARBON
	for _, m in ipairs(f.membres) do
		if not m.tombe then
			local noir = doux(seg(t, m.ti + 0.08, tch))
			if noir > 0 then
				m.p.Color = m.c0:Lerp(CHARBON, noir)
				if noir > 0.55 and not m.lave then
					m.lave = true
					m.p.Material = Enum.Material.CrackedLava
				end
			end
			if t >= m.te then
				m.tombe = true
				m.p.Transparency = 1
				if not C.special then morceaux(f, m) end
				local fo = m.foyer
				if fo then
					fo.cendre:Emit(math.floor(12 * f.lod))
					fo.braises:Emit(math.floor(16 * f.lod))
				end
			end
		end
	end
	local noirGlobal = doux(seg(t, C.EMBRASE[2], tch))
	for _, v in ipairs(f.vetements) do v.p.Color3 = v.c0:Lerp(CHARBON, noirGlobal) end
	if not f.visageBrule and t >= tch then
		f.visageBrule = true
		for _, d in ipairs(f.decals) do d.p.Transparency = 1 end
	end
	-- foyers : flammes (feu), puis braises et fumée (charbon)
	for _, m in ipairs(f.foyers) do
		local fo = m.foyer
		local allume = t >= m.ti and not m.tombe
		local feu = allume and (seg(t, m.ti, m.ti + 0.08) * (1 - seg(t, C.FEU[2] - 0.1, tch))) or 0
		local rougeoie = allume and seg(t, C.FEU[2] - 0.1, tch) or 0
		local rf = math.floor(46 * f.lod * feu)
		fo.feu.Rate = rf
		fo.feu.Enabled = rf > 0
		local rb = math.floor((12 * feu + 8 * rougeoie) * f.lod)
		fo.braises.Rate = rb
		fo.braises.Enabled = rb > 0
		local rs = math.floor((5 * feu + 9 * rougeoie) * f.lod)
		fo.fumee.Rate = rs
		fo.fumee.Enabled = rs > 0
		if allume and not m.allumage then
			m.allumage = true
			fo.braises:Emit(math.floor(6 * f.lod))
		end
	end
	-- voile : braise vive pendant le feu, puis charbon dont les fissures battent
	local v = f.voile
	if v then
		if t < tch then
			local a = out3(seg(t, 0, 0.18))
			v.FillColor = BRAISE:Lerp(CHARBON, doux(seg(t, C.FEU[1] + 0.2, tch)))
			v.FillTransparency = 1 - 0.5 * a
			v.OutlineColor = FEU_JAUNE
			v.OutlineTransparency = 1 - 0.8 * a
		else
			-- charbon qui rougeoie : un voile rouge lave qui bat sur le corps noirci (vu à l'écran : la matière
			-- CrackedLava seule ne rougeoie pas sur un corps aussi sombre)
			local bat = 0.5 + 0.5 * math.sin((t - tch) * 9)
			local r = doux(seg(t, tch, tch + 0.25))
			v.FillColor = CHARBON:Lerp(Color3.fromRGB(120, 20, 6):Lerp(Color3.fromRGB(230, 60, 12), bat), r)
			v.FillTransparency = 0.5 + ((0.9 - 0.18 * bat) - 0.5) * r
			v.OutlineColor = Color3.fromRGB(255, 120, 30):Lerp(FEU_JAUNE, 0.3 * bat)
			v.OutlineTransparency = 0.2 + 0.2 * (1 - bat)
		end
		local fini = C.special and C.CHOMP or C.EFFONDRE[2]
		if t >= fini then
			v.FillTransparency = 1
			v.OutlineTransparency = 1
		end
	end
	-- morceaux de charbon (normal)
	for i = #f.morceaux, 1, -1 do
		local q = f.morceaux[i]
		local tau = t - q.t0
		if tau >= 0 then
			local p = q.p0 + q.v * tau + Vector3.new(0, -0.5 * GRAVITE * tau * tau, 0)
			local r = q.s0.Y * 0.5
			local pose = p.Y <= f.ySol + r
			if pose then
				p = Vector3.new(q.pose and q.pose.X or p.X, f.ySol + r, q.pose and q.pose.Z or p.Z)
				if not q.pose then q.pose = p; q.tPose = tau end
			end
			-- au sol, il s'émiette (rétrécit) ; les braises s'éteignent
			local miette = q.tPose and seg(tau - q.tPose, 0.15, 0.75) or 0
			local s = q.s0 * (1 - 0.85 * miette)
			if q.p.Size ~= s then q.p.Size = s end
			if q.braise then q.p.Color = BRAISE_MORCEAU:Lerp(CHARBON, seg(tau, 0.2, 0.9)) end
			local rot = q.tPose and CFrame.fromAxisAngle(q.axe, q.tourne * q.tPose) or CFrame.fromAxisAngle(q.axe, q.tourne * tau)
			table.insert(f.bulkP, q.p); table.insert(f.bulkC, CFrame.new(p) * rot)
			local tr = seg(tau - (q.tPose or 99), 0.5, 0.85)
			if q.p.Transparency ~= tr then q.p.Transparency = tr end
			if tr >= 1 then
				q.p:Destroy()
				table.remove(f.morceaux, i)
			end
		end
	end
end

---------------------------------------------------------------------------
-- NORMAL : éclair d'embrasement, lumière, tas de cendres
---------------------------------------------------------------------------
local function majNormal(f, t)
	local C = f.C
	-- éclair orange au point touché
	local e0 = seg(t, 0, 0.18)
	if e0 < 1 then
		f.eclair.Size = Vector3.one * (0.3 + 3.2 * out3(e0))
		f.eclair.Transparency = 0.15 + 0.85 * e0
		table.insert(f.bulkP, f.eclair); table.insert(f.bulkC, CFrame.new(f.impact))
	elseif f.eclair.Transparency < 1 then
		f.eclair.Transparency = 1
	end
	-- lumière du feu
	local feu = seg(t, 0, 0.1) * (1 - 0.6 * seg(t, C.FEU[2], C.CHARBON)) * (1 - seg(t, C.EFFONDRE[2], C.FIN - 0.3))
	f.lumiere.Brightness = 2.6 * feu * (0.85 + 0.15 * math.sin(t * 31))
	-- petit tas de cendres bombé (vu à l'écran : un disque plat faisait « assiette »), des braises qui rougeoient
	-- dedans puis s'éteignent
	local tas = out3(seg(t, C.EFFONDRE[1] + 0.05, C.EFFONDRE[2] + 0.2))
	if tas > 0 then
		local r = 1.5 * f.taille * tas
		local tr = 0.05 + 0.95 * seg(t, C.FIN - 0.5, C.FIN - 0.05)
		local pos = CFrame.new(f.centre.X, f.ySol, f.centre.Z)
		f.tas.Size = Vector3.new(r * 2, 0.9 * tas, r * 2)
		f.tas.Transparency = tr
		table.insert(f.bulkP, f.tas); table.insert(f.bulkC, pos)
		local eteint = seg(t, C.EFFONDRE[2], C.FIN - 0.45)
		f.tasBraise.Size = Vector3.new(r * 1.5, 1.0 * tas, r * 1.5)
		f.tasBraise.Color = BRAISE_MORCEAU:Lerp(CHARBON, eteint)
		f.tasBraise.Transparency = math.max(tr, 0.1 + 0.9 * eteint)
		table.insert(f.bulkP, f.tasBraise); table.insert(f.bulkC, pos * CFrame.Angles(0, 0.7, 0))
	end
	f.fumeeTas.Enabled = t >= C.EFFONDRE[1] and t < C.FIN - 0.6
	f.braisesTas.Enabled = t >= C.EFFONDRE[2] and t < C.FIN - 0.8
end

---------------------------------------------------------------------------
-- SPÉCIAL : la tête de dragon
---------------------------------------------------------------------------
-- prépare une copie de ReplicatedStorage.WyrmfireTete (pièces Tete_*, repères Marqueur_*) ; nil si absente
local function preparerTete(f)
	local src = ReplicatedStorage:FindFirstChild("WyrmfireTete")
	local crane = src and src:FindFirstChild("Tete_Crane", true)
	if not (crane and crane:IsA("BasePart")) then return nil end
	local ref = crane.CFrame
	local function repere(nom)
		local m = src:FindFirstChild(nom, true)
		return m and m:IsA("BasePart") and ref:PointToObjectSpace(m.Position) or nil
	end
	local axe, gueule, base = repere("Marqueur_AxeMachoire"), repere("Marqueur_Gueule"), repere("Marqueur_Base")
	if not (axe and gueule and base) then return nil end
	-- axes de la tête dans son repère (installés avec le modèle ; sinon ceux de l'export : museau +Y, dessus +Z)
	local museau = src:GetAttribute("Museau")
	museau = (typeof(museau) == "Vector3" and museau.Magnitude > 0.1) and museau.Unit or Vector3.yAxis
	local dos = src:GetAttribute("Dos")
	dos = (typeof(dos) == "Vector3" and dos.Magnitude > 0.1) and dos.Unit or Vector3.zAxis
	dos = (dos - museau * dos:Dot(museau)).Unit
	local longueur = tonumber(src:GetAttribute("Longueur")) or math.max(crane.Size.X, crane.Size.Y, crane.Size.Z)
	local k = (SPECIAL.LONGUEUR * f.taille) / math.max(longueur, 0.05)
	local h = {
		pieces = {}, k = k, L = SPECIAL.LONGUEUR * f.taille,
		axe = axe * k, gueule = gueule * k, base = base * k,
		ouvert = math.rad(tonumber(src:GetAttribute("AngleOuvert")) or 38),
		Rl = CFrame.fromMatrix(Vector3.zero, museau:Cross(dos), museau, dos),
	}
	for _, d in ipairs(src:GetDescendants()) do
		if d:IsA("BasePart") and string.sub(d.Name, 1, 5) == "Tete_" then
			local c = d:Clone()
			for _, x in ipairs(c:GetChildren()) do x:Destroy() end
			c.Anchored = true
			c.CanCollide = false
			c.CanQuery = false
			c.CanTouch = false
			c.CastShadow = false
			c.Material = Enum.Material.Neon
			c.Size = d.Size * k
			local rel = ref:ToObjectSpace(d.CFrame)
			local e = { p = c, rel = CFrame.new(rel.Position * k) * rel.Rotation, nom = d.Name }
			if d.Name == "Tete_Machoire" then
				e.machoire = true
				c.Color = TETE
				e.t0 = 0.12
				h.machoire = c
			elseif d.Name == "Tete_Yeux" then
				c.Color = BLANC_CHAUD
				e.t0 = 0
				h.yeux = c
			elseif d.Name == "Tete_Gorge" then
				c.Color = FEU_JAUNE
				e.t0 = 0
				h.gorge = c
			else
				c.Color = TETE
				e.t0 = 0.12
				if d.Name == "Tete_Crane" then h.crane = c end
			end
			c.Transparency = 1
			c.CFrame = LOIN
			c.Parent = f.dossier
			table.insert(h.pieces, e)
		end
	end
	if not h.crane then return nil end
	-- feu qui lèche la tête, traînée de flammes au cou, souffle par la gueule
	local kk = h.L / 10
	h.feu = flammes(h.crane, kk, { Rate = math.floor(34 * f.lod), Lifetime = nombre(0.2, 0.4),
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Speed = nombre(1 * kk, 3 * kk) })
	local aBase = Instance.new("Attachment")
	aBase.Position = h.base
	aBase.Parent = h.crane
	h.traine = flammes(aBase, kk * 1.6, { Rate = math.floor(40 * f.lod), Lifetime = nombre(0.35, 0.7),
		Shape = Enum.ParticleEmitterShape.Sphere, SpreadAngle = Vector2.new(180, 180), Speed = nombre(0.5, 2) })
	local aGueule = Instance.new("Attachment")
	aGueule.Position = h.gueule
	aGueule.Parent = h.crane
	h.aGueule = aGueule
	-- (le souffle part le long du museau : l'attachment regarde vers le museau)
	aGueule.CFrame = CFrame.lookAt(h.gueule, h.gueule + museau)
	h.souffle = flammes(aGueule, kk * 1.8, { EmissionDirection = Enum.NormalId.Front, Shape = Enum.ParticleEmitterShape.Sphere,
		Speed = nombre(22 * kk, 36 * kk), SpreadAngle = Vector2.new(12, 12), Lifetime = nombre(0.3, 0.5), Drag = 2.5,
		Acceleration = Vector3.new(0, 4, 0) })
	h.braisesGueule = braises(aGueule, kk * 1.4, { Shape = Enum.ParticleEmitterShape.Sphere, SpreadAngle = Vector2.new(180, 180),
		Speed = nombre(6 * kk, 16 * kk) })
	h.lumiere = Instance.new("PointLight")
	h.lumiere.Color = BRAISE
	h.lumiere.Range = 20
	h.lumiere.Brightness = 0
	h.lumiere.Shadows = false
	h.lumiere.Parent = aGueule
	return h
end

-- repère monde de la tête : angle `theta` (0 = museau au ciel, 90° = museau à l'horizontale vers la victime, plus =
-- piqué vers le bas) ; contrainte : le bas du cou en `pBase`, ou la gueule en `pGueule` (mélange `lambda`)
-- (la tête sort À CÔTÉ de la victime et se tourne vers elle : le tueur la voit DE PROFIL ; vu à l'écran, une tête
-- juste derrière la victime était cachée par elle et ne se lisait pas)
local function poseTete(f, h, theta, roulis, pBase, pGueule, lambda)
	local v = f.versVictime
	local museau = HAUT * math.cos(theta) + v * math.sin(theta)
	local dos = -v * math.cos(theta) + HAUT * math.sin(theta)
	local Rw = CFrame.fromMatrix(Vector3.zero, museau:Cross(dos), museau, dos)
	Rw = CFrame.fromAxisAngle(museau, roulis) * Rw
	local R = Rw * h.Rl:Inverse()
	local posB = pBase - R:VectorToWorldSpace(h.base)
	if lambda and lambda > 0 then
		local posG = pGueule - R:VectorToWorldSpace(h.gueule)
		posB = posB:Lerp(posG, lambda)
	end
	return CFrame.new(posB) * R
end

local function majTete(f, h, t)
	local C = f.C
	local L = h.L
	local A = f.ancre
	local rad = math.rad
	-- 1) pose
	local theta, roulis, y, lambda = 0, 0, -1.25 * L, 0
	local monte = seg(t, C.SURGIT[1], C.SURGIT[2])
	if t < C.SURGIT[1] then
		y = -1.25 * L
	else
		-- elle jaillit museau au ciel, puis se penche au-dessus de la victime (40°) et la regarde
		y = -1.25 * L + (1.40 * L) * outBack(monte, 1.25)
		theta = rad(40) * doux(seg(t, C.SURGIT[1] + 0.3, C.SURGIT[2] + 0.15))
		-- respiration et tambours (elle hoche la tête vers sa proie à chaque coup)
		theta += rad(4) * math.sin((t - C.SURGIT[2]) * 5) * seg(t, C.SURGIT[2], C.SURGIT[2] + 0.2)
		for _, td in ipairs(C.TAMBOURS) do
			local p = pic(t - td, 0.04, 0.16)
			theta += rad(7) * p
			y -= 0.035 * L * p
		end
		roulis = rad(5) * math.sin(t * 2.3)
		-- rugissement : elle se cabre, museau au ciel
		local cabre = doux(seg(t, C.RUGIT - 0.1, C.RUGIT + 0.04)) * (1 - doux(seg(t, C.PLONGE[1] - 0.05, C.PLONGE[1] + 0.05)))
		theta = theta * (1 - cabre) + rad(-8) * cabre
		-- plongée sur la victime
		local plonge = seg(t, C.PLONGE[1], C.PLONGE[2])
		if plonge > 0 then
			local u = in2(plonge) * (3 - 2 * plonge) -- démarre doucement, arrive vite
			theta = theta * (1 - u) + rad(112) * u
			lambda = math.min(1, u * 1.15)
			roulis *= (1 - u)
		end
		-- tient sa proie (petites secousses), puis replonge dans le sol
		if t >= C.CHOMP then
			theta = rad(112) + rad(3) * math.sin((t - C.CHOMP) * 40) * (1 - seg(t, C.CHOMP, C.REPLONGE[1] + 0.1))
			lambda = 1
		end
	end
	local cf = poseTete(f, h, theta, roulis, A + HAUT * y, f.centre, lambda)
	if t >= C.REPLONGE[1] then
		local d = in2(seg(t, C.REPLONGE[1], C.REPLONGE[2]))
		cf = CFrame.new(-HAUT * (1.35 * L * d)) * cf
	end
	-- 2) mâchoire : un peu ouverte en montant, GRANDE OUVERTE au rugissement et pendant la plongée, CLAC à 2,25 s
	local ouvre = 0.18 * seg(t, C.SURGIT[1] + 0.2, C.SURGIT[2])
	for _, td in ipairs(C.TAMBOURS) do ouvre += 0.12 * pic(t - td, 0.03, 0.12) end
	local grande = outBack(seg(t, C.RUGIT - 0.04, C.RUGIT + 0.08), 1.4)
	ouvre = math.max(ouvre, grande)
	if t >= C.CHOMP - 0.05 then ouvre *= (1 - in2(seg(t, C.CHOMP - 0.05, C.CHOMP))) end
	local cfMach = autour(h.axe, CFrame.Angles(h.ouvert * ouvre, 0, 0))
	-- 3) apparition / disparition, couleurs qui battent
	local visible = seg(t, C.SURGIT[1], C.SURGIT[1] + 0.12) * (1 - seg(t, C.REPLONGE[2] - 0.35, C.REPLONGE[2]))
	local bat = 0
	for _, td in ipairs(C.TAMBOURS) do bat = math.max(bat, pic(t - td, 0.03, 0.2)) end
	bat = math.max(bat, pic(t - C.RUGIT, 0.05, 0.5), pic(t - C.CHOMP, 0.03, 0.3))
	for _, e in ipairs(h.pieces) do
		local tr = 1 - visible * (1 - e.t0)
		if e.p.Transparency ~= tr then e.p.Transparency = tr end
		table.insert(f.bulkP, e.p)
		table.insert(f.bulkC, visible > 0 and (cf * (e.machoire and cfMach or CFrame.identity) * e.rel) or LOIN)
	end
	-- (vu à l'écran : en néon jaune la tête n'était qu'une tache ; en orange profond on lit l'œil, les crocs, la collerette)
	local couleurTete = TETE:Lerp(TETE_VIVE, bat)
	h.crane.Color = couleurTete
	if h.machoire then h.machoire.Color = couleurTete end
	if h.gorge then h.gorge.Color = FEU_JAUNE:Lerp(BLANC_CHAUD, bat) end
	if h.yeux then h.yeux.Color = FEU_JAUNE:Lerp(BLANC_CHAUD, 0.4 + 0.6 * bat) end
	-- 4) feu
	local allume = visible > 0.05
	h.feu.Enabled = allume
	h.traine.Enabled = allume and t < C.REPLONGE[2] - 0.2
	local souffle = t >= C.RUGIT + 0.02 and t < C.PLONGE[1] - 0.02
	h.souffle.Rate = souffle and math.floor(90 * f.lod) or 0
	h.souffle.Enabled = souffle
	if t >= C.CHOMP and not f.chompFait then
		f.chompFait = true
		h.braisesGueule:Emit(math.floor(40 * f.lod))
	end
	h.lumiere.Brightness = allume and (1.5 + 4 * bat) or 0
end

local function majSpecial(f, t)
	local C = f.C
	-- fissures de lave sous la victime, mare de lave derrière elle
	local pousse = seg(t, C.FISSURES[1], C.FISSURES[2])
	local froid = seg(t, C.FIN - 1.1, C.FIN - 0.1)
	local bat = 0
	for _, td in ipairs(C.TAMBOURS) do bat = math.max(bat, pic(t - td, 0.03, 0.22)) end
	bat = math.max(bat, pic(t - C.RUGIT, 0.05, 0.5), pic(t - C.COLONNE, 0.05, 0.6))
	local couleur = LAVE_SOMBRE:Lerp(LAVE, math.min(1, 0.55 + 0.45 * bat + 0.3 * seg(t, 0, 0.2))):Lerp(ROCHE, froid)
	for _, fi in ipairs(f.fissures) do
		local l = fi.L * out3(seg(pousse, fi.retard, math.min(1, fi.retard + 0.6)))
		if l > 0.01 then
			fi.p.Size = Vector3.new(fi.largeur, 0.06, l)
			fi.p.Color = couleur
			local tr = froid
			if fi.p.Transparency ~= tr then fi.p.Transparency = tr end
			table.insert(f.bulkP, fi.p)
			table.insert(f.bulkC, CFrame.new(fi.o + fi.d * (l * 0.5)) * CFrame.lookAt(Vector3.zero, fi.d))
		end
	end
	local mare = out3(seg(t, 0.15, C.SURGIT[1] + 0.05)) * (1 - seg(t, C.REPLONGE[2], C.FIN - 0.2))
	local rMare = 0.33 * f.tete_L * mare
	f.mare.Size = Vector3.new(0.08, math.max(rMare * 2, 0.05), math.max(rMare * 2, 0.05))
	f.mare.Color = couleur:Lerp(FEU_JAUNE, 0.35 * bat)
	f.mare.Transparency = (mare > 0.01) and (0.05 + 0.95 * froid) or 1
	table.insert(f.bulkP, f.mare); table.insert(f.bulkC, CFrame.new(f.ancre + HAUT * 0.05) * CFrame.Angles(0, 0, math.pi / 2))
	f.braisesSol.Enabled = t > 0.2 and t < C.FIN - 0.8
	f.fumeeSol.Enabled = t > 0.3 and t < C.FIN - 0.9
	-- la tête
	if f.tete then majTete(f, f.tete, t) end
	-- colonne de feu
	local dc = t - C.COLONNE
	if dc >= 0 and dc < 1.0 then
		if not f.colonneFaite then
			f.colonneFaite = true
			f.colonneFeu:Emit(math.floor(70 * f.lod))
			f.colonneBraises:Emit(math.floor(50 * f.lod))
		end
		-- (vu à l'écran : un cylindre plein faisait « laser » ; ce sont les FLAMMES qui font la colonne, le cylindre
		-- n'est plus qu'un cœur fin et translucide, orange, qui s'amincit)
		local rf = math.floor(150 * f.lod * (1 - seg(dc, 0.3, 0.55)))
		f.colonneFeu.Rate = rf
		f.colonneFeu.Enabled = rf > 0
		local hgt = 20 * f.force * out3(seg(dc, 0, 0.16))
		local r = (1.0 - 0.7 * seg(dc, 0.08, 0.6)) * f.force
		f.colonne.Size = Vector3.new(math.max(hgt, 0.1), r * 2, r * 2)
		f.colonne.Color = FEU_JAUNE:Lerp(BRAISE, seg(dc, 0.05, 0.4))
		f.colonne.Transparency = 0.4 + 0.6 * seg(dc, 0.08, 0.6)
		table.insert(f.bulkP, f.colonne)
		table.insert(f.bulkC, CFrame.new(f.centre.X, f.ySol + hgt * 0.5, f.centre.Z) * CFrame.Angles(0, 0, math.pi / 2))
	elseif f.colonne.Transparency < 1 and dc >= 1.0 then
		f.colonne.Transparency = 1
		f.colonneFeu.Enabled = false
	end
	f.cendresMontent.Enabled = dc >= 0.05 and t < C.FIN - 0.5
	-- lumière
	f.lumiere.Brightness = (1.2 + 3 * bat) * seg(t, 0, 0.15) * (1 - froid)
end

local function maj(f, t, dt)
	f.bulkP, f.bulkC = {}, {}
	-- son de secours
	if f.secours then
		while f.iSon <= #f.secours and t >= f.secours[f.iSon][1] do
			local s = f.secours[f.iSon]
			jouerSon(s[2], s[3] * f.volume, s[4], s[5])
			f.iSon += 1
		end
	end
	majCorps(f, t, dt)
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
	local cam = workspace.CurrentCamera
	local centreT = torse.Position
	local distance = cam and (cam.CFrame.Position - centreT).Magnitude or 0
	local plus = C.special and math.clamp(serie - 5, 0, 5) or 0
	local lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1)
	local f = {
		t0 = os.clock(), modele = modele, C = C, serie = serie,
		force = 1 + 0.06 * plus, taille = 1 + 0.04 * plus, lod = lod,
		vitesse = math.clamp(tonumber(joueur and joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		fin = C.FIN, maj = maj, morceaux = {}, iSon = 1, bulkP = {}, bulkC = {},
		volume = volumeEffets() * ((typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8) and 1
			or math.clamp(1 - (distance - 25) / 250, 0.25, 0.85)),
	}
	f.dossier = Instance.new("Folder")
	f.dossier.Name = C.special and "FinisherWyrmfireSpecial" or "FinisherWyrmfire"
	f.dossier.Parent = dossierParent or workspace
	f.centre = centreT
	if not preparerCorps(f, modele, impact) then
		f.dossier:Destroy()
		return nil
	end
	f.centre = Vector3.new(centreT.X, (f.bas + f.haut) / 2, centreT.Z)
	f.impact = (typeof(impact) == "Vector3") and impact or f.centre
	local params = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { cartes }
	else
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { modele, f.dossier }
	end
	local sol = workspace:Raycast(centreT, Vector3.new(0, -9, 0), params)
	f.ySol = sol and (sol.Position.Y + 0.02) or f.bas
	-- « derrière » la victime, vu du tueur
	local away = Vector3.new(0, 0, 1)
	if typeof(posTueur) == "Vector3" then
		local d = Vector3.new(centreT.X - posTueur.X, 0, centreT.Z - posTueur.Z)
		if d.Magnitude > 0.1 then away = d.Unit end
	elseif cam then
		local d = cam.CFrame.LookVector * Vector3.new(1, 0, 1)
		if d.Magnitude > 0.1 then away = d.Unit end
	end
	f.away = away

	-- lumière du feu
	f.hoteLumiere = hote(CFrame.new(f.centre + HAUT * 0.5), nil, f.dossier)
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = BRAISE
	f.lumiere.Range = C.special and 22 or 14
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = f.hoteLumiere

	if not C.special then
		f.eclair = piece(Vector3.one * 0.3, CFrame.new(f.impact), FEU_JAUNE, Enum.Material.Neon, f.dossier)
		f.eclair.Shape = Enum.PartType.Ball
		f.eclair.Transparency = 1
		f.tas = piece(Vector3.new(0.1, 0.1, 0.1), LOIN, CENDRE, Enum.Material.Slate, f.dossier, "dome")
		f.tas.Transparency = 1
		f.tasBraise = piece(Vector3.new(0.1, 0.1, 0.1), LOIN, BRAISE_MORCEAU, Enum.Material.Neon, f.dossier, "dome")
		f.tasBraise.Transparency = 1
		local hTas = hote(CFrame.new(f.centre.X, f.ySol + 0.3, f.centre.Z), Vector3.new(2.6, 0.4, 2.6), f.dossier)
		f.fumeeTas = fumee(hTas, 0.9, { Rate = math.floor(10 * lod), Speed = nombre(0.8, 2.2) })
		f.braisesTas = braises(hTas, 0.7, { Rate = math.floor(8 * lod), Speed = nombre(1, 3), Lifetime = nombre(0.5, 1.0) })
	else
		local L = SPECIAL.LONGUEUR * f.taille
		f.tete_L = L
		-- la mare (et la tête) : un peu derrière la victime et SUR LE CÔTÉ (au hasard à gauche ou à droite), vu du tueur
		local cote = away:Cross(HAUT).Unit * ((math.random() < 0.5) and -1 or 1)
		f.ancre = Vector3.new(centreT.X, f.ySol, centreT.Z) + away * (0.2 * L) + cote * (0.5 * L)
		local vers = Vector3.new(centreT.X - f.ancre.X, 0, centreT.Z - f.ancre.Z)
		f.versVictime = (vers.Magnitude > 0.1) and vers.Unit or -away
		-- fissures : en étoile depuis les pieds de la victime (quelques-unes filent vers la mare)
		f.fissures = {}
		local pied = Vector3.new(centreT.X, f.ySol + 0.03, centreT.Z)
		local n = math.max(6, math.floor(C.FISSURES_NB * lod))
		for i = 1, n do
			local a = (i - 1) / n * math.pi * 2 + hasard(-0.25, 0.25)
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			if i <= 2 then d = (-f.versVictime + Vector3.new(hasard(-0.3, 0.3), 0, hasard(-0.3, 0.3))).Unit * Vector3.new(1, 0, 1) end
			d = d.Unit
			local L1 = hasard(3.2, 6.2) * f.force
			local p1 = piece(Vector3.new(0.2, 0.06, 0.1), LOIN, LAVE, Enum.Material.Neon, f.dossier)
			table.insert(f.fissures, { p = p1, o = pied, d = d, L = L1, largeur = hasard(0.16, 0.32), retard = hasard(0, 0.3) })
			-- un coude : la fissure repart un peu de travers
			local d2 = (CFrame.Angles(0, hasard(-0.6, 0.6), 0) * CFrame.new()).LookVector
			d2 = (d + d2 * 0.6).Unit * Vector3.new(1, 0, 1)
			d2 = d2.Unit
			local p2 = piece(Vector3.new(0.16, 0.06, 0.1), LOIN, LAVE, Enum.Material.Neon, f.dossier)
			table.insert(f.fissures, { p = p2, o = pied + d * L1, d = d2, L = hasard(1.2, 2.6) * f.force, largeur = hasard(0.1, 0.2),
				retard = math.min(0.65, hasard(0.3, 0.45)) })
		end
		f.mare = piece(Vector3.new(0.08, 0.1, 0.1), LOIN, LAVE, Enum.Material.Neon, f.dossier, "cyl")
		f.mare.Transparency = 1
		local hSol = hote(CFrame.new(f.ancre + HAUT * 0.3), Vector3.new(0.33 * L * 1.6, 0.3, 0.33 * L * 1.6), f.dossier)
		f.braisesSol = braises(hSol, 1.3, { Rate = math.floor(30 * lod), Speed = nombre(4, 11), SpreadAngle = Vector2.new(25, 25) })
		f.fumeeSol = fumee(hSol, 1.4, { Rate = math.floor(10 * lod) })
		-- colonne de feu (2,40 s) et cendres qui montent dans la chaleur
		f.colonne = piece(Vector3.new(0.1, 0.1, 0.1), LOIN, FEU_JAUNE, Enum.Material.Neon, f.dossier, "cyl")
		f.colonne.Transparency = 1
		local hCol = hote(CFrame.new(f.centre.X, f.ySol + 0.5, f.centre.Z), Vector3.new(3, 0.5, 3) * f.force, f.dossier)
		f.colonneFeu = flammes(hCol, 3 * f.force, { Speed = nombre(24, 46), SpreadAngle = Vector2.new(8, 8),
			Lifetime = nombre(0.4, 0.8), Drag = 1.2 })
		f.colonneBraises = braises(hCol, 1.8 * f.force, { Speed = nombre(18, 40), SpreadAngle = Vector2.new(20, 20),
			Lifetime = nombre(0.8, 1.6) })
		f.cendresMontent = braises(hCol, 1.2, {
			Color = ColorSequence.new(CENDRE, ROCHE), LightEmission = 0, Rate = math.floor(26 * lod),
			Speed = nombre(3, 8), SpreadAngle = Vector2.new(35, 35), Acceleration = Vector3.new(0, 2.5, 0),
			Lifetime = nombre(1.0, 1.8), Drag = 0.6, RotSpeed = nombre(-120, 120),
			Size = suite(0, 0.22, 1, 0.12), Transparency = suite(0, 0.15, 0.8, 0.4, 1, 1),
		})
		f.tete = preparerTete(f)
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

return M
