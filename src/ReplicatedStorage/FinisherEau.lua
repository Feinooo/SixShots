--[[
	SIX SHOTS — FINISHER « EAU » (Sheriff Water Gun) : LA BOULE D'EAU QUI ÉCLATE.
	ModuleScript « FinisherEau » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers (section « EAU ») :
	Finishers.demarrerEau -> M.demarrer(...) renvoie un effet { t0, vitesse, maj, fin, dossier, modele } que la boucle
	de Finishers fait avancer chaque image, puis détruit. Tout est LOCAL et purement visuel : aucun contrôle bloqué,
	le corps (figé et fantôme côté serveur) ne gêne personne.

	Rework du 2026-12-09 (le user : « faire exploser la boule d'eau », « plus long et plus visible », « une récompense
	spéciale à partir de 5 kills »). La boule reprend la boule-réservoir de l'arme : eau bleue translucide, plus
	profonde au centre, reflet de verre, anneau lumineux à l'équateur (= l'anneau de la boule du pistolet).

	FINISHER NORMAL (2,6 s) :
	  0.00  l'eau jaillit de l'impact et s'enroule : la boule se forme autour du corps (courants qui tournent dedans)
	  0.55  TENSION : la boule tremble et se déforme de plus en plus vite, l'anneau et la lumière pulsent
	  0.80  le verre se fissure (4 fissures lumineuses, 0.80 / 0.95 / 1.05 / 1.10), la boule gonfle d'un coup
	  1.15  ÉCLAT : flash, dôme d'eau qui s'étend, gerbe de grosses gouttes étirées, éclats de verre qui tournent et
	        rebondissent, couronne d'eau, onde et flaque au sol, brume ; le corps a disparu
	  1.15-2.6  l'eau retombe en pluie, chaque goutte fait un rond dans la flaque, la flaque brille puis s'efface
	(2026-12-23, demande du user) PLUS JOUÉ : le finisher « 5 kills et plus » est réservé aux skins MYTHIC, événement et saison, et le
	Water Gun est LEGENDARY. Ses sons de kill (5 et plus compris) ne changent pas. Gardé ici au cas où : M.SERIE_SPECIAL = 5.
	ANCIEN FINISHER SPÉCIAL (série de 5 kills et plus, 3,4 s) : « GEYSER » —
	  0.00  un tourbillon d'eau se lève du sol autour du corps
	  0.45  GEYSER : une colonne d'eau jaillit sous le corps (embruns en haut)
	  0.90  la colonne retombe dans une boule GÉANTE à deux anneaux croisés
	  1.35  fissures en rafale (5), la boule vibre très fort
	  1.82  TSUNAMI : explosion beaucoup plus grosse + une vague circulaire qui balaie le sol, deux ondes
	  -> 3.4  pluie plus longue
	  Au-delà de 5 : chaque kill de plus grossit l'explosion (jusqu'à 10 kills), à 8 et plus : une 3e onde au sol.
	Le SON de chaque finisher est un seul fichier calé sur ces moments (audio/watergun_sons.py : FIN et FIN_S).

	Coût : ~90 pièces (normal) / ~140 (spécial) pendant 1-2 s, déplacées en un seul BulkMoveTo par image ; moins de
	pièces si l'effet est loin ou si plusieurs finishers tournent déjà.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")

local joueur = Players.LocalPlayer

local CLAIR = Color3.fromRGB(205, 245, 255)
local AQUA = Color3.fromRGB(40, 200, 255)
local EAU = Color3.fromRGB(38, 132, 232)
local BLEU = Color3.fromRGB(22, 118, 222)
local PROFOND = Color3.fromRGB(10, 72, 190)
local BLANC = Color3.new(1, 1, 1)
local GRAVITE = 58
local VERTICAL = CFrame.Angles(0, 0, math.pi / 2) -- un cylindre Roblox (axe X) posé à plat

-- moments (s) : les mêmes que FIN / FIN_S dans audio/watergun_sons.py (changer les deux ensemble)
local NORMAL = {
	special = false, FORME = { 0, 0.55 }, TENSION = 0.55, FISSURES = { 0.80, 0.95, 1.05, 1.10 }, ECLAT = 1.15, FIN = 2.6,
	RAYON = 1, BLOBS = 46, ECLATS = 22, COURONNE = 14, PLUIE = { 0.25, 0.95 },
	SON = "rbxassetid://125012744107075",
}
local SPECIAL = {
	special = true, FORME = { 0.90, 1.22 }, TENSION = 1.22, FISSURES = { 1.35, 1.50, 1.62, 1.70, 1.76 }, ECLAT = 1.82, FIN = 3.4,
	GEYSER = { 0.45, 0.90 }, RAYON = 1.3, BLOBS = 70, ECLATS = 32, COURONNE = 20, VAGUE = 26, PLUIE = { 0.3, 1.3 },
	SON = "rbxassetid://89375866292398",
}
M.NORMAL, M.SPECIAL = NORMAL, SPECIAL
M.SERIE_SPECIAL = nil -- (2026-12-23) plus de version « 5 kills et plus » (skin LEGENDARY)

-- secours si le fichier son n'est pas (encore) jouable : sons Pro Sound Effects déjà utilisés par le jeu
local PSE = {
	BULLES = "rbxassetid://9120310416", PLOUF = "rbxassetid://9125703162", GERBE = "rbxassetid://9125702803",
	PRESSION = "rbxassetid://9113044832", VERRE = "rbxassetid://9114604477",
}
local function secours(C)
	local e = C.ECLAT
	return {
		{ 0.00, PSE.BULLES, 0.45, 0.9, 0.7 },
		{ C.FISSURES[1], PSE.VERRE, 0.18, 1.8, 0.2 },
		{ C.FISSURES[#C.FISSURES], PSE.VERRE, 0.22, 1.6, 0.25 },
		{ e, PSE.PLOUF, 0.75, 0.9, 1.2 },
		{ e, PSE.PRESSION, 0.4, 0.75, 0.5 },
		{ e, PSE.VERRE, 0.35, 1.2, 0.8 },
		{ e + 0.07, PSE.GERBE, 0.5, 1.2, 1.0 },
	}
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
local PRESQUE = Vector3.new(0.001, 0, 0.0013) -- évite un lookAt parfaitement vertical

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
		-- (bloc + SpecialMesh : une sphère qu'on peut déformer en ellipsoïde)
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

-- CERCLE LUMINEUX : 4 Beams en quarts de cercle (courbes de Bézier) sur des attachments d'un « porteur »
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
-- place le cercle : repère local (relatif au porteur ; son axe Y = l'axe du cercle), rayon, transparence, largeur
local function majCercle(c, cfLocal, rayon, transp, largeur)
	for i = 1, 4 do
		local ang = (i - 1) * math.pi / 2
		local radial = Vector3.new(math.cos(ang), 0, math.sin(ang))
		local tang = Vector3.new(-math.sin(ang), 0, math.cos(ang))
		c.att[i].CFrame = CFrame.fromMatrix(cfLocal * (radial * rayon), cfLocal:VectorToWorldSpace(tang), cfLocal:VectorToWorldSpace(radial))
	end
	local ts = NumberSequence.new(math.clamp(transp, 0, 1))
	for _, b in ipairs(c.beams) do
		b.CurveSize0, b.CurveSize1 = K_CERCLE * rayon, K_CERCLE * rayon
		b.Transparency = ts
		if largeur then b.Width0, b.Width1 = largeur, largeur end
	end
end

---------------------------------------------------------------------------
-- SONS
---------------------------------------------------------------------------
local dossierSons = SoundService:FindFirstChild("FinisherEauCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "FinisherEauCache"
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
	local liste = { modeleSon(NORMAL.SON), modeleSon(SPECIAL.SON) }
	for _, id in pairs(PSE) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)
-- Les sons du finisher ne sont PAS spatialisés : mesuré en jeu le 2026-12-09, un Sound 3D est étouffé d'environ
-- 30 dB à 17 studs (15 dB à 5 studs) dans ce jeu, on n'entendait presque rien. Le TUEUR l'entend en plein (c'est sa
-- récompense), les autres joueurs de moins en moins fort avec la distance (« attenuation », voir M.demarrer).
local function son3D(hote, id, volume, vitesse, debut, duree)
	local s = modeleSon(id):Clone()
	s.Volume = volume
	s.PlaybackSpeed = vitesse or 1
	if debut then s.TimePosition = debut end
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
	return M.SERIE_SPECIAL ~= nil and (tonumber(serie) or 0) >= M.SERIE_SPECIAL
end
-- moment où le corps disparaît (pour Finishers, quand l'effet n'est pas joué : trop loin ou trop d'effets)
function M.eclat(serie)
	return M.estSpecial(serie) and SPECIAL.ECLAT or NORMAL.ECLAT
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

local function nouvelleFissure(f, camPos)
	-- une fissure = une ligne brisée de 5 points sur la sphère, de préférence sur la face tournée vers nous
	local versCam = (camPos - f.centre)
	versCam = versCam.Magnitude > 0.01 and versCam.Unit or Vector3.zAxis
	local d = (dirHasard() + versCam * 1.3).Unit
	local tang = d:Cross(dirHasard())
	tang = tang.Magnitude > 0.01 and tang.Unit or Vector3.xAxis
	local pts = { d }
	for _ = 1, 4 do
		tang = tang + dirHasard() * 0.8
		tang = (tang - d * tang:Dot(d))
		tang = tang.Magnitude > 0.01 and tang.Unit or Vector3.yAxis
		d = (d + tang * 0.3).Unit
		table.insert(pts, d)
	end
	-- une petite branche qui part du 3e point
	local b0 = pts[3]
	local bt = (b0:Cross(dirHasard()))
	bt = bt.Magnitude > 0.01 and bt.Unit or Vector3.xAxis
	local branche = { b0, (b0 + bt * 0.22).Unit, (b0 + bt * 0.36 + dirHasard() * 0.08).Unit }
	local fis = { lignes = {} }
	for _, liste in ipairs({ pts, branche }) do
		local atts = {}
		for j = 1, #liste do
			local a = Instance.new("Attachment")
			a.Parent = f.porteur
			atts[j] = a
		end
		for j = 1, #atts - 1 do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = atts[j], atts[j + 1]
			b.FaceCamera = true
			b.Width0, b.Width1 = 0.1 * f.k, 0.07 * f.k
			b.LightEmission = 1
			b.LightInfluence = 0
			b.Segments = 1
			b.Color = ColorSequence.new(BLANC, CLAIR)
			b.Transparency = NumberSequence.new(0)
			b.Parent = f.porteur
		end
		table.insert(fis.lignes, { pts = liste, atts = atts })
	end
	table.insert(f.fissures, fis)
end

local function nouveauRond(f, pos, taille)
	if f.nbRonds >= f.maxRonds then return end
	f.nbRonds += 1
	local p = piece(Vector3.new(0.05, 0.3, 0.3), CFrame.new(pos.X, f.ySol + 0.02, pos.Z) * VERTICAL, CLAIR, Enum.Material.SmoothPlastic, f.dossier, "cyl")
	p.Transparency = 0.3
	p.Reflectance = 0.3
	table.insert(f.ronds, { p = p, t0 = f.tc or 0, taille = taille or 1.6 })
end

-- RÉSERVE DE PIÈCES (2026-12-09) : créer ~170 pièces d'un coup au moment de l'éclat coûtait jusqu'à 10 ms sur cette
-- image (mesuré dans Studio), donc un petit à-coup pile au moment fort. Elles sont créées à l'avance, 16 par image
-- pendant la tension, cachées (Transparency 1) ; l'éclat ne fait plus que les régler et les montrer. S'il en manque
-- (machine très lente), pieceEclat les crée comme avant.
local PAR_IMAGE = 16
local function creerOndes(f)
	local ondes = {}
	local nb = (f.C.special and ((f.serie >= 8) and 3 or 2)) or 1
	for i = 1, nb do
		table.insert(ondes, { c = cercle(f.porteurSol, (i == 1) and CLAIR or AQUA, 0.35 * f.k), retard = (i - 1) * 0.16 })
	end
	return ondes
end
local function preparerEclat(f)
	local C = f.C
	if not f.reserve then
		f.reserve = { boule = {}, bloc = {}, cyl = {} }
		-- (mêmes comptes que dans eclater)
		f.besoins = {
			boule = 2 + (C.special and 1 or 0) + math.floor(C.BLOBS * f.force * f.lod + 0.5) + math.floor(C.COURONNE * f.lod + 0.5)
				+ (C.VAGUE and math.floor(C.VAGUE * f.lod + 0.5) or 0),
			bloc = math.floor(C.ECLATS * f.lod + 0.5),
			cyl = 1,
		}
		f.ondesPretes = creerOndes(f) -- (les Beams naissent invisibles)
		return
	end
	local fait = 0
	for forme, n in pairs(f.besoins) do
		local liste = f.reserve[forme]
		while #liste < n and fait < PAR_IMAGE do
			local p = piece(Vector3.one * 0.1, CFrame.new(f.centre), CLAIR, Enum.Material.SmoothPlastic, f.dossier, (forme ~= "bloc") and forme or nil)
			p.Transparency = 1
			liste[#liste + 1] = p
			fait += 1
		end
	end
end
local function pieceEclat(f, taille, cf, couleur, matiere, forme)
	local liste = f.reserve and f.reserve[forme or "bloc"]
	local p = liste and table.remove(liste)
	if not p then return piece(taille, cf, couleur, matiere, f.dossier, forme) end
	p.Size, p.CFrame, p.Color, p.Material = taille, cf, couleur, matiere
	return p
end

-- l'éclatement : tout ce qui part au moment de l'ÉCLAT
local function eclater(f)
	local C = f.C
	f.eclate = true
	cacherCorps(f.modele)
	f.contour.Enabled = false
	for _, x in ipairs({ f.coque, f.coeur, f.reflet1, f.reflet2, f.colonne }) do
		if x then x:Destroy() end
	end
	for _, tr in ipairs(f.courants) do tr.trail.Enabled = false end
	for _, fis in ipairs(f.fissures) do
		for _, l in ipairs(fis.lignes) do
			for _, a in ipairs(l.atts) do a:Destroy() end
		end
	end
	f.fissures = {}
	for _, c in ipairs(f.anneaux) do majCercle(c, CFrame.new(), 0.1, 1) end
	if f.embruns then f.embruns.Enabled = false end

	local R, force, centre = f.R, f.force, f.centre
	-- flash + dôme d'eau qui s'étend (le « volume » de l'explosion)
	f.flash = pieceEclat(f, Vector3.one * (R * 1.2), CFrame.new(centre), CLAIR, Enum.Material.Neon, "boule")
	f.flash.Transparency = 0.55
	f.dome = pieceEclat(f, Vector3.one * (R * 2), CFrame.new(centre), EAU, Enum.Material.SmoothPlastic, "boule")
	f.dome.Transparency = 0.55
	f.dome.Reflectance = 0.25
	if C.special then
		f.dome2 = pieceEclat(f, Vector3.one * (R * 1.6), CFrame.new(centre), CLAIR, Enum.Material.SmoothPlastic, "boule")
		f.dome2.Transparency = 0.62
	end
	-- grosses gouttes : partent de la surface de la boule, étirées dans le sens de leur vitesse
	local n = math.floor(C.BLOBS * force * f.lod + 0.5)
	for i = 1, n do
		local d = dirHasard()
		d = Vector3.new(d.X, math.abs(d.Y) * 0.8 + 0.15, d.Z).Unit
		local vitesse = hasard(9, 22) * (C.special and 1.25 or 1) * math.sqrt(force)
		local v = d * vitesse + f.dirBalle * hasard(1, 5)
		local gros = i % 5 == 0
		local taille = gros and hasard(0.55, 0.9) or hasard(0.22, 0.5)
		local couleur = (i % 3 == 0) and CLAIR or ((i % 3 == 1) and AQUA or BLEU)
		local p = pieceEclat(f, Vector3.one * taille, CFrame.new(centre), couleur, Enum.Material.SmoothPlastic, "boule")
		p.Transparency = (i % 3 == 0) and 0.15 or 0.28
		p.Reflectance = 0.3
		table.insert(f.gouttes, { p = p, taille = taille, v = v, pos = centre + d * R * 0.85, vie = hasard(0.9, 1.4) * (C.special and 1.15 or 1), rond = gros or i % 2 == 0 })
	end
	-- couronne : gouttes au ras du sol qui partent en anneau
	local nc = math.floor(C.COURONNE * f.lod + 0.5)
	for i = 1, nc do
		local a = (i + hasard(0, 0.6)) / nc * math.pi * 2
		local h = Vector3.new(math.cos(a), 0, math.sin(a))
		local taille = hasard(0.3, 0.55)
		local p = pieceEclat(f, Vector3.one * taille, CFrame.new(centre), (i % 2 == 0) and AQUA or CLAIR, Enum.Material.SmoothPlastic, "boule")
		p.Transparency = 0.2
		p.Reflectance = 0.3
		table.insert(f.gouttes, {
			p = p, taille = taille, v = h * hasard(9, 15) * math.sqrt(force) + Vector3.new(0, hasard(12, 19), 0),
			pos = Vector3.new(centre.X, f.ySol + 0.3, centre.Z) + h * R * 0.55, vie = hasard(0.8, 1.1), rond = true,
		})
	end
	-- spécial : la VAGUE, un anneau de gouttes qui balaie le sol vers l'extérieur
	if C.VAGUE then
		local nv = math.floor(C.VAGUE * f.lod + 0.5)
		for i = 1, nv do
			local a = (i + hasard(0, 0.3)) / nv * math.pi * 2
			local h = Vector3.new(math.cos(a), 0, math.sin(a))
			local taille = hasard(0.7, 1.0) * math.sqrt(force)
			local p = pieceEclat(f, Vector3.new(taille, taille * 0.7, taille * 1.6), CFrame.new(centre), (i % 2 == 0) and EAU or AQUA, Enum.Material.SmoothPlastic, "boule")
			p.Transparency = 0.3
			p.Reflectance = 0.3
			table.insert(f.vague, { p = p, h = h, taille = p.Size })
		end
	end
	-- éclats de verre de la boule : plaques fines qui tournent, rebondissent une fois et s'effacent
	local ne = math.floor(C.ECLATS * f.lod + 0.5)
	for _ = 1, ne do
		local d = dirHasard()
		local p = pieceEclat(f, Vector3.new(hasard(0.35, 0.8), 0.04, hasard(0.3, 0.6)) * f.k, CFrame.new(centre), CLAIR, Enum.Material.SmoothPlastic)
		p.Transparency = 0.3
		p.Reflectance = 0.55
		local axe = dirHasard()
		table.insert(f.eclats, {
			p = p, pos = centre + d * R, v = d * hasard(10, 20) * math.sqrt(force) + Vector3.new(0, hasard(3, 9), 0),
			rot = CFrame.fromAxisAngle(dirHasard(), hasard(0, 6)), axe = axe, w = hasard(8, 20), vie = hasard(0.8, 1.2),
		})
	end
	-- sol : flaque brillante + ondes de choc (2 en spécial, 3 à partir de 8 kills de série)
	f.flaque = pieceEclat(f, Vector3.new(0.05, 1.5, 1.5), CFrame.new(centre.X, f.ySol + 0.01, centre.Z) * VERTICAL, BLEU, Enum.Material.SmoothPlastic, "cyl")
	f.flaque.Transparency = 0.3
	f.flaque.Reflectance = 0.4
	f.ondes = f.ondesPretes or creerOndes(f)
	f.brume:Emit(math.floor(18 * force * f.lod))
	f.giclee:Emit(math.floor(60 * force * f.lod))
	f.lumiere.Brightness = 5
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function maj(f, t, dt)
	local C = f.C
	-- sons de secours (si le fichier n'est pas jouable)
	while f.secours and f.secours[f.iSon] and t >= f.secours[f.iSon][1] do
		local s = f.secours[f.iSon]
		son3D(f.hoteSon, s[2], s[3] * f.volume * 1.6, s[4], nil, s[5])
		f.iSon += 1
	end
	local parts, cfs = {}, {}
	local function bouger(p, cf)
		parts[#parts + 1] = p
		cfs[#cfs + 1] = cf
	end
	local cam = workspace.CurrentCamera
	local camPos = cam and cam.CFrame.Position or f.centre + Vector3.new(0, 0, 10)
	local R = f.R

	if t < C.ECLAT then
		-- 1. AVANT L'ÉCLAT : la boule se forme, se tend, se fissure ------------------------------------
		preparerEclat(f) -- (les pièces de l'éclatement sont créées à l'avance, 16 par image)
		local g = outBack(seg(t, C.FORME[1], C.FORME[2]), 1.3)               -- 0 -> 1 : la boule se forme
		local k = seg(t, C.TENSION, C.ECLAT)                                -- 0 -> 1 : la tension monte
		local fin = in2(seg(t, C.ECLAT - 0.16, C.ECLAT))                    -- les derniers instants
		local w = 9 + 16 * k
		f.phase = (f.phase or 0) + w * dt
		local a = (0.035 + (C.special and 0.05 or 0.03) * k) * seg(t, C.FORME[2] - 0.1, C.FORME[2] + 0.1) + 0.06 * fin
		local gonfle = 1 + 0.13 * fin
		local sx = (1 + a * math.sin(f.phase)) * gonfle
		local sy = (1 - a * math.sin(f.phase)) * gonfle
		local sz = (1 + a * math.cos(f.phase * 0.7)) * gonfle
		local pos = C.special and f.centre or f.depart:Lerp(f.centre, out3(seg(t, 0, C.FORME[2] * 0.8)))
		local rg = R * math.max(g, 0.02)
		f.coque.Size = Vector3.new(2 * rg * sx, 2 * rg * sy, 2 * rg * sz)
		f.coeur.Size = f.coque.Size * 0.74
		bouger(f.coque, CFrame.new(pos))
		bouger(f.coeur, CFrame.new(pos))
		bouger(f.porteur, CFrame.new(pos))
		local visible = g > 0.05
		f.coque.Transparency = visible and (0.44 - 0.08 * k) or 1
		f.coeur.Transparency = visible and 0.5 or 1
		-- reflets de verre : toujours du côté de la caméra, en haut à gauche (+ un petit en bas à droite)
		local v = camPos - pos
		v = v.Magnitude > 0.01 and v.Unit or Vector3.zAxis
		local droite = v:Cross(Vector3.yAxis)
		droite = droite.Magnitude > 0.01 and droite.Unit or Vector3.xAxis
		local haut = droite:Cross(v).Unit
		local n1 = (v * 0.78 + haut * 0.48 + droite * 0.4).Unit
		local n2 = (v * 0.8 - haut * 0.45 - droite * 0.38).Unit
		local echelleR = Vector3.new(rg * sx, rg * sy, rg * sz)
		f.reflet1.Size = Vector3.new(0.6 * rg, 0.22 * rg, 0.05)
		f.reflet2.Size = Vector3.new(0.3 * rg, 0.1 * rg, 0.05)
		f.reflet1.Transparency = visible and 0.12 or 1
		f.reflet2.Transparency = visible and 0.45 or 1
		bouger(f.reflet1, CFrame.lookAt(pos + n1 * echelleR * 1.01, pos + n1 * echelleR * 2) * CFrame.Angles(0, 0, math.rad(-38)))
		bouger(f.reflet2, CFrame.lookAt(pos + n2 * echelleR * 1.01, pos + n2 * echelleR * 2) * CFrame.Angles(0, 0, math.rad(-38)))
		-- anneau(x) lumineux à l'équateur (= l'anneau de la boule de l'arme) ; il pulse avec la tension
		local pulse = 0.5 + 0.5 * math.sin(f.phase * 1.3)
		local transpA = visible and math.clamp(0.55 - 0.45 * k * pulse - 0.3 * seg(g, 0.6, 1), 0, 1) or 1
		for i, c in ipairs(f.anneaux) do
			local cfl = (i == 1) and CFrame.Angles(0.22 * math.sin(t * 1.4), t * 1.6, 0.16 * math.cos(t * 1.1))
				or CFrame.Angles(math.rad(70) + 0.2 * math.sin(t * 1.2), -t * 2.1, math.rad(25))
			majCercle(c, cfl, rg * 1.03 * sx, transpA, (0.16 + 0.1 * k * pulse) * f.k)
		end
		-- courants : 3 traînées qui tournent dans l'eau (le spécial : elles montent du sol en tourbillon avant la boule)
		for i, tr in ipairs(f.courants) do
			local ang = t * (7 + 9 * k) + i * 2.094
			local p0
			if C.special and t < C.FORME[1] then
				local fr = (t * 1.7 + i / 3) % 1
				local rr = R * (1.35 - 0.35 * seg(t, 0, C.FORME[1]))
				p0 = Vector3.new(math.cos(ang) * rr, (f.ySol - pos.Y + 0.2) + fr * (R * 1.9), math.sin(ang) * rr)
			else
				local h = math.sin(t * 2.3 + i * 1.3) * 0.62
				local rr = math.sqrt(1 - h * h) * 0.84
				p0 = Vector3.new(math.cos(ang) * rr * rg * sx, h * rg * sy, math.sin(ang) * rr * rg * sz)
			end
			tr.a0.Position = p0
			tr.a1.Position = p0 + Vector3.new(0, 0.28 * f.k, 0)
		end
		-- fissures : apparaissent aux moments prévus et suivent la déformation de la boule
		while C.FISSURES[#f.fissures + 1] and t >= C.FISSURES[#f.fissures + 1] do
			nouvelleFissure(f, camPos)
		end
		for _, fis in ipairs(f.fissures) do
			for _, l in ipairs(fis.lignes) do
				for j, pt in ipairs(l.pts) do
					l.atts[j].Position = Vector3.new(pt.X * rg * sx, pt.Y * rg * sy, pt.Z * rg * sz) * 1.015
				end
			end
		end
		-- spécial : tourbillon au sol puis GEYSER (colonne d'eau) qui retombe dans la boule
		if C.special then
			local gs = out3(seg(t, C.GEYSER[1], C.GEYSER[1] + 0.16)) * (1 - in2(seg(t, C.GEYSER[2], C.GEYSER[2] + 0.22)))
			local H = math.max(0.05, (f.haut - f.ySol + 4.5) * gs)
			local D = R * 1.05 * (0.75 + 0.25 * math.sin(t * 31)) * math.max(gs, 0.05)
			f.colonne.Size = Vector3.new(H, D, D)
			f.colonne.Transparency = gs > 0.02 and 0.38 or 1
			bouger(f.colonne, CFrame.new(f.centre.X, f.ySol + H / 2, f.centre.Z) * VERTICAL * CFrame.Angles(t * 6, 0, 0))
			bouger(f.porteurHaut, CFrame.new(f.centre.X, f.ySol + H, f.centre.Z))
			f.embruns.Enabled = gs > 0.3
			local rs = R * (2.0 - 0.9 * seg(t, 0, C.GEYSER[1]))
			majCercle(f.anneauSol, CFrame.new(0, 0.05, 0), rs, t < C.GEYSER[2] and (0.25 + 0.4 * seg(t, C.GEYSER[1], C.GEYSER[2])) or 1, 0.3 * f.k)
		end
		-- corps « dans l'eau » + lumière qui monte, vacille avant l'éclat
		f.contour.FillTransparency = 1 - 0.4 * seg(t, C.FORME[1], C.FORME[1] + 0.3)
		f.lumiere.Brightness = (1.4 * g + 3.2 * k) * (1 + 0.35 * k * math.sin(f.phase * 2.1))
		bouger(f.hote, CFrame.new(pos))
	else
		-- 2. L'ÉCLAT ET LA RETOMBÉE ------------------------------------------------------------------------
		if not f.eclate then eclater(f) end
		local tc = t - C.ECLAT
		f.tc = tc
		local reste = C.FIN - C.ECLAT
		f.lumiere.Brightness = 5 * (1 - out3(seg(tc, 0, 0.5)))
		f.flash.Size = Vector3.one * (R * (1.1 + 0.9 * out3(seg(tc, 0, 0.1))))
		f.flash.Transparency = 0.55 + 0.45 * seg(tc, 0, 0.1)
		local dd = R * 2 * (1 + (C.special and 1.4 or 1.1) * out3(seg(tc, 0, 0.3)) * math.sqrt(f.force))
		f.dome.Size = Vector3.new(dd, dd * 0.86, dd)
		f.dome.Transparency = 0.55 + 0.45 * seg(tc, 0.03, 0.28)
		if f.dome2 then
			local d2 = R * 1.6 * (1 + 2.2 * out3(seg(tc, 0.05, 0.45)))
			f.dome2.Size = Vector3.new(d2, d2 * 0.5, d2)
			f.dome2.Transparency = 0.62 + 0.38 * seg(tc, 0.1, 0.42)
		end
		-- grosses gouttes (gravité + un peu de frottement de l'air) : un rond dans la flaque quand elles touchent le sol
		for i = #f.gouttes, 1, -1 do
			local e = f.gouttes[i]
			e.v += Vector3.new(0, -GRAVITE * dt, 0)
			e.v *= (1 - 0.5 * dt)
			e.pos += e.v * dt
			local vie = 1 - seg(tc, e.vie * 0.65, e.vie)
			if vie <= 0 or e.pos.Y < f.ySol then
				if vie > 0 and e.rond then nouveauRond(f, e.pos, 1 + e.taille * 1.6) end
				e.p:Destroy()
				table.remove(f.gouttes, i)
			else
				local etire = 1 + math.min(e.v.Magnitude / 16, 1.8)
				local s = e.taille * math.max(0.12, vie)
				e.p.Size = Vector3.new(s / math.sqrt(etire), s / math.sqrt(etire), s * etire)
				bouger(e.p, CFrame.lookAt(e.pos, e.pos + e.v + PRESQUE))
			end
		end
		-- la vague (spécial) : roule au sol vers l'extérieur en montant puis en s'écrasant
		for i = #f.vague, 1, -1 do
			local e = f.vague[i]
			local x = seg(tc, 0, 0.9)
			if x >= 1 then
				e.p:Destroy()
				table.remove(f.vague, i)
			else
				local r = R * (0.6 + 4.2 * out3(x))
				local hh = math.sin(math.pi * math.min(1, x * 1.6)) * (1 - x)
				local p = Vector3.new(f.centre.X, f.ySol + 0.2, f.centre.Z) + e.h * r
				e.p.Size = e.taille * Vector3.new(1, 0.4 + 1.4 * hh, 1 + 0.6 * hh)
				e.p.Transparency = 0.3 + 0.7 * seg(x, 0.55, 1)
				bouger(e.p, CFrame.lookAt(p, p + e.h + PRESQUE) * CFrame.new(0, e.p.Size.Y * 0.35, 0))
			end
		end
		-- éclats de verre
		for i = #f.eclats, 1, -1 do
			local e = f.eclats[i]
			e.v += Vector3.new(0, -GRAVITE * dt, 0)
			e.pos += e.v * dt
			e.rot = CFrame.fromAxisAngle(e.axe, e.w * dt) * e.rot
			if e.pos.Y < f.ySol + 0.03 and e.v.Y < 0 then
				e.pos = Vector3.new(e.pos.X, f.ySol + 0.03, e.pos.Z)
				if not e.rebond then
					e.rebond = true
					e.v = Vector3.new(e.v.X * 0.45, -e.v.Y * 0.3, e.v.Z * 0.45)
					e.w *= 0.4
				else
					e.v = Vector3.new(e.v.X * 0.85, 0, e.v.Z * 0.85)
					e.w *= 0.9
				end
			end
			local fondu = seg(tc, e.vie * 0.6, e.vie)
			if fondu >= 1 then
				e.p:Destroy()
				table.remove(f.eclats, i)
			else
				e.p.Transparency = 0.3 + 0.7 * fondu
				bouger(e.p, CFrame.new(e.pos) * e.rot)
			end
		end
		-- ronds dans la flaque
		for i = #f.ronds, 1, -1 do
			local e = f.ronds[i]
			local x = seg(tc - e.t0, 0, 0.4)
			if x >= 1 then
				e.p:Destroy()
				table.remove(f.ronds, i)
			else
				local d = 0.3 + e.taille * out3(x)
				e.p.Size = Vector3.new(0.05, d, d)
				e.p.Transparency = 0.3 + 0.7 * x
			end
		end
		-- flaque : s'étend vite, brille, puis s'efface à la fin
		local df = 1.5 + (R * (C.special and 5.2 or 4.2) - 1.5) * out3(seg(tc, 0, 0.45))
		f.flaque.Size = Vector3.new(0.05, df, df)
		f.flaque.Transparency = 0.3 + 0.7 * seg(tc, reste - 0.6, reste - 0.05)
		-- ondes de choc au sol
		for _, o in ipairs(f.ondes) do
			local x = seg(tc - o.retard, 0, 0.5)
			majCercle(o.c, CFrame.new(0, 0.06, 0), R * (0.9 + (C.special and 4.4 or 3.4) * out3(x)), (x <= 0 or x >= 1) and 1 or (0.05 + 0.95 * x))
		end
		-- la pluie qui retombe
		f.pluie.Enabled = tc >= C.PLUIE[1] and tc < C.PLUIE[2]
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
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
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
		end
	end
	if bas == math.huge then return nil end
	local centreT = torse.Position
	local cam = workspace.CurrentCamera
	local distance = cam and (cam.CFrame.Position - centreT).Magnitude or 0
	-- au-delà de 5 kills, chaque kill de plus grossit l'explosion (jusqu'à 10)
	local force = C.special and (1 + 0.08 * math.clamp(serie - 5, 0, 5)) or 1
	local f = {
		t0 = os.clock(), modele = modele, C = C, serie = serie, force = force,
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		fin = C.FIN, maj = maj,
		-- volume : plein pour le tueur (sa caméra est à côté de posTueur), puis baisse avec la distance pour les autres
		volume = volumeEffets() * ((typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8) and 1
			or math.clamp(1 - (distance - 25) / 250, 0.25, 0.85)),
		gouttes = {}, eclats = {}, vague = {}, ronds = {}, fissures = {}, courants = {}, anneaux = {},
		nbRonds = 0, iSon = 1,
		-- moins de pièces si c'est loin ou si d'autres finishers tournent déjà
		lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1),
		haut = haut,
	}
	f.maxRonds = math.floor(12 * f.lod)
	f.centre = Vector3.new(centreT.X, (bas + haut) / 2, centreT.Z)
	f.R = math.clamp((haut - bas) / 2 + 0.6, 2.4, 4.2) * C.RAYON * (C.special and (1 + 0.03 * math.clamp(serie - 5, 0, 5)) or 1)
	f.k = f.R / 3
	f.depart = typeof(impact) == "Vector3" and impact or f.centre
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
	f.ySol = sol and (sol.Position.Y + 0.05) or bas
	local dir = posTueur and (centreT - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	f.dirBalle = dir.Magnitude > 0.01 and dir.Unit or Vector3.zero

	f.dossier = Instance.new("Folder")
	f.dossier.Name = C.special and "FinisherEauSpecial" or "FinisherEau"
	f.dossier.Parent = dossierParent or workspace

	-- le corps « dans l'eau » : teinte bleue (cachée derrière les murs, comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = BLEU
	hl.OutlineColor = CLAIR
	hl.FillTransparency = 1
	hl.OutlineTransparency = 0.25
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.contour = hl

	-- LA BOULE : eau translucide (plus profonde au centre : un 2e volume plus foncé dedans), deux reflets de verre
	f.coque = piece(Vector3.one * 0.1, CFrame.new(f.depart), EAU, Enum.Material.SmoothPlastic, f.dossier, "boule")
	f.coque.Reflectance = 0.3
	f.coque.Transparency = 1
	f.coeur = piece(Vector3.one * 0.1, CFrame.new(f.depart), PROFOND, Enum.Material.SmoothPlastic, f.dossier, "boule")
	f.coeur.Transparency = 1
	f.reflet1 = piece(Vector3.one * 0.1, CFrame.new(f.depart), BLANC, Enum.Material.Neon, f.dossier, "boule")
	f.reflet1.Transparency = 1
	f.reflet2 = piece(Vector3.one * 0.1, CFrame.new(f.depart), BLANC, Enum.Material.Neon, f.dossier, "boule")
	f.reflet2.Transparency = 1
	-- porteur des attachments (anneaux, courants, fissures) : suit le centre de la boule
	f.porteur = piece(Vector3.one * 0.2, CFrame.new(f.depart), AQUA, Enum.Material.SmoothPlastic, f.dossier)
	f.porteur.Transparency = 1
	f.porteurSol = piece(Vector3.one * 0.2, CFrame.new(f.centre.X, f.ySol, f.centre.Z), AQUA, Enum.Material.SmoothPlastic, f.dossier)
	f.porteurSol.Transparency = 1
	table.insert(f.anneaux, cercle(f.porteur, AQUA, 0.16 * f.k))
	if C.special then table.insert(f.anneaux, cercle(f.porteur, CLAIR, 0.12 * f.k)) end
	for i = 1, 3 do
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Parent, a1.Parent = f.porteur, f.porteur
		local tr = Instance.new("Trail")
		tr.Attachment0, tr.Attachment1 = a0, a1
		tr.Lifetime = 0.24
		tr.MinLength = 0.02
		tr.FaceCamera = true
		tr.LightEmission = 0.7
		tr.LightInfluence = 0
		tr.Color = ColorSequence.new(CLAIR, AQUA)
		tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 1) })
		tr.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.3) })
		tr.Parent = f.porteur
		f.courants[i] = { a0 = a0, a1 = a1, trail = tr }
	end
	-- spécial : la colonne du geyser, ses embruns, le cercle du tourbillon au sol
	if C.special then
		f.colonne = piece(Vector3.new(0.05, 0.1, 0.1), CFrame.new(f.centre), EAU, Enum.Material.SmoothPlastic, f.dossier, "cyl")
		f.colonne.Transparency = 1
		f.colonne.Reflectance = 0.25
		f.porteurHaut = piece(Vector3.one * 0.2, CFrame.new(f.centre), AQUA, Enum.Material.SmoothPlastic, f.dossier)
		f.porteurHaut.Transparency = 1
		f.embruns = emetteur(f.porteurHaut, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			Color = ColorSequence.new(CLAIR, AQUA), LightEmission = 0.5,
			Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(8, 16), SpreadAngle = Vector2.new(70, 70),
			EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -50, 0), Rate = 90, Drag = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.05) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) }),
		})
		f.anneauSol = cercle(f.porteurSol, AQUA, 0.3 * f.k)
	end
	-- lumière, brume, gouttelettes (particules), pluie
	f.hote = piece(Vector3.one * 0.2, CFrame.new(f.centre), AQUA, Enum.Material.SmoothPlastic, f.dossier)
	f.hote.Transparency = 1
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = AQUA
	f.lumiere.Range = 16 * (C.special and 1.3 or 1)
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = f.hote
	f.brume = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new(Color3.fromRGB(225, 248, 255)), LightEmission = 0.85,
		Lifetime = NumberRange.new(0.4, 0.75), Speed = NumberRange.new(6, 14), SpreadAngle = Vector2.new(180, 180),
		Rate = 0, Drag = 4, Acceleration = Vector3.new(0, -6, 0), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.2), NumberSequenceKeypoint.new(1, 3.4) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 1) }),
	})
	f.giclee = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(CLAIR, AQUA), LightEmission = 0.45,
		Lifetime = NumberRange.new(0.5, 1.0), Speed = NumberRange.new(14, 30), SpreadAngle = Vector2.new(180, 180),
		Rate = 0, Drag = 1.2, Acceleration = Vector3.new(0, -55, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0.05) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) }),
	})
	local ciel = piece(Vector3.new(f.R * 2.4, 0.1, f.R * 2.4), CFrame.new(f.centre + Vector3.new(0, f.R * 1.8, 0)), AQUA, Enum.Material.SmoothPlastic, f.dossier)
	ciel.Transparency = 1
	f.pluie = emetteur(ciel, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(CLAIR), LightEmission = 0.35,
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(4, 9), SpreadAngle = Vector2.new(8, 8),
		EmissionDirection = Enum.NormalId.Bottom, Acceleration = Vector3.new(0, -50, 0),
		Rate = math.floor((C.special and 80 or 55) * f.lod),
		Size = NumberSequence.new(0.14), Squash = NumberSequence.new(1.6),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0.7) }),
	})
	-- le son : support à part, il finit de sonner après la fin du visuel
	local hoteSon = piece(Vector3.one * 0.2, CFrame.new(f.centre), AQUA, Enum.Material.SmoothPlastic, dossierParent or workspace)
	hoteSon.Transparency = 1
	f.hoteSon = hoteSon
	Debris:AddItem(hoteSon, C.FIN / f.vitesse + 2)
	local m = modeleSon(C.SON)
	if m.IsLoaded and m.TimeLength > 0 then
		son3D(hoteSon, C.SON, 1.05 * f.volume, f.vitesse, nil, C.FIN / f.vitesse + 1)
	else
		f.secours = secours(C)
	end
	return f
end

return M
