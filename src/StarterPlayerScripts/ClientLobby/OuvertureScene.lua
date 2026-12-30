--[[
	SIX SHOTS — LOBBY v5 : LA SCÈNE 3D DE L'OUVERTURE DES CAISSES (ModuleScript, enfant du LocalScript ClientLobby,
	frère d'Ouverture ; c'est Ouverture qui le charge). 2026-12-13, agent OUVERTURE (docs/lobby_v5/CONTRAT_OUVERTURE.md).

	Une petite scène privée, locale, loin de la carte (comme la vitrine d'armes), fermée (le soleil n'entre pas), dans
	la DA « Winter Lounge » (graphite, liseré champagne, LED chaudes) : 1 à 5 socles, la VRAIE caisse 3D sur chacun,
	un projecteur par-dessus (cône de lumière), un fond qui prend la couleur de la rareté (halo + rayons qui tournent),
	lumières de la rareté, gerbes d'étincelles, rayons qui fuient de la caisse, pilier de lumière, ondes de choc,
	étoiles, pluie de confettis 3D, neige (LIMITED), post-effets À ELLE (ColorCorrection + Bloom sous la caméra : on
	ne touche JAMAIS à Lighting, que Lumiere.lua surveille), secousses de caméra.
	L'objet gagné en vrai 3D : copie du modèle du match (ReplicatedStorage.ArenaModeles, mis à la bonne taille),
	HOLLYQUILL = Sheriff + couteau côte à côte ; lots : pièce d'or géante, médaille d'XP, la caisse gagnée en 3D.

	Rien ne décide ici de QUAND les choses arrivent : c'est le déroulé d'Ouverture (temps de scène, accéléré quand on
	passe, ralenti au moment fort). Ici : construire, montrer, animer une image (Sc.etape), tout détruire.
	Coût : tout est créé à l'ouverture (rien pendant le spectacle sauf des effets en réserve), tout est détruit à la
	fermeture ; rien ne tourne quand la scène est fermée.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Sc = {}
local C, S, Out, Caisse, Fx -- Fx = OuvertureEffets (v6, 2026-12-30)

-- GÉOMÉTRIE (studs) et réglages visuels
local ORIGINE = Vector3.new(5200, 2600, 5200)
local GEO = {
	HAUT_SOCLE = 1.1,          -- hauteur du socle
	RAYON_SOCLE = 3.3,         -- une caisse
	RAYON_SOCLE_LOT = 2.75,    -- OPEN ALL
	PAS = 6.4,                 -- OPEN ALL : écart entre deux socles
	HAUT_CHUTE = 12,           -- la caisse tombe de là
	CHUTE = 0.42,              -- s de chute (temps de scène)
	LACET = math.rad(-14),     -- la caisse tournée : on voit sa face et un côté
	LONGUEUR = 5.0,            -- longueur de l'arme gagnée (une caisse)
	LONGUEUR_LOT = 3.2,        -- OPEN ALL
	ECHELLE_GAGNEE = 0.75,     -- une caisse GAGNÉE (lot) qui flotte : plus petite
	ECHELLE_GAGNEE_LOT = 0.5,
	FOV = 40,
	FOND_Z = -22,              -- le fond (dégradé, halo, rayons)
	PLAFOND = 26,
	NB_CONFETTIS = 80,
	NB_ETOILES = 10,
	NB_ONDES = 4,
	-- (OUVERTURE v2, 2026-12-18) image finale : l'objet ENTIER dans le haut de l'écran, les textes dessous, sans
	-- rien derrière eux (la caisse ouverte s'en va en étincelles) ; fractions de l'écran
	ZONE_HAUT = 0.10,          -- haut de la zone de l'objet (PC)
	ZONE_HAUT_TACTILE = 0.13,  -- téléphone : les boutons de Roblox en haut
	ZONE_BAS = 0.565,          -- bas de la zone de l'objet ; le bloc des textes commence juste dessous
	DEMI_LARGEUR = 0.33,       -- l'objet tient dans +-33 % de la largeur autour du centre
	-- petit écran en paysage (téléphone : moins de PETIT_ECRAN px de haut) : l'objet à GAUCHE, les textes à DROITE
	-- (en dessous, ils passaient sous les boutons : tampon LIMITED coupé, vu sur Galaxy A06)
	PETIT_ECRAN = 560,
	COTE = { haut = 0.13, bas = 0.80, xc = 0.30, demiL = 0.2, texteX = 0.71, texteY = 0.46, texteL = 0.52 },
	POOF = 0.38,               -- s de scène après le saut : la caisse vide disparaît en étincelles (avant les textes)
	-- lumières une fois l'objet présenté (mesurées en Play : au-delà, le blanc de GAIA brûle)
	LUM_PRES = { cle = 0.5, douche = 0.25, contre = 0.7, bloom = 0.05, seuil = 1.2 },
}
local PARC = ORIGINE - Vector3.new(0, 80, 0) -- là où attend ce qui n'est pas encore montré
local TEX_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds"
local TEX_FUMEE = "rbxasset://textures/particles/smoke_main.dds"
local TEX_FEU = "rbxasset://textures/particles/fire_main.dds"

local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local GRAPHITE = Color3.fromRGB(40, 44, 54)
local SOL = Color3.fromRGB(20, 22, 30)
local MUR = Color3.fromRGB(24, 26, 36)
local CHAMPAGNE = Color3.fromRGB(205, 175, 125)
local LED_CHAUD = Color3.fromRGB(255, 214, 170)
local LED_GLACE = Color3.fromRGB(140, 220, 255)
local OR = Color3.fromRGB(255, 196, 70)

---------------------------------------------------------------------------
-- PETITS OUTILS
---------------------------------------------------------------------------
local function nsq(...) return Out.nsq(...) end

local function csq(c1, c2)
	return ColorSequence.new(c1, c2 or c1)
end

local function piece(parent, props)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in pairs(props) do p[k] = v end
	p.Parent = parent
	return p
end

-- cylindre debout (l'axe d'un cylindre Roblox est X : on le couche sur Y)
local function cylindre(parent, centre, rayon, hauteur, props)
	props.Shape = Enum.PartType.Cylinder
	props.Size = Vector3.new(hauteur, rayon * 2, rayon * 2)
	props.CFrame = CFrame.new(centre) * CFrame.Angles(0, 0, math.pi / 2)
	return piece(parent, props)
end

local function surface(part, face, ppS)
	local sg = Instance.new("SurfaceGui")
	sg.Face = face
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = ppS
	sg.LightInfluence = 0
	sg.Brightness = 1
	sg.ClipsDescendants = true
	sg.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	sg.Parent = part
	return sg
end

local function rond(f)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = f
	return f
end

-- point d'attache dans le monde (l'ancre ne tourne pas : Position = décalage monde)
local function attache(st, pos)
	local a = Instance.new("Attachment")
	a.Position = pos - st.ancrePos
	a.Parent = st.ancre
	return a
end

local function placerAttache(st, a, pos)
	a.Position = pos - st.ancrePos
end

local function emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Texture = TEX_ETINCELLE
	e.Rate = 0
	e.LightEmission = 1
	e.LightInfluence = 0
	for k, v in pairs(props) do
		pcall(function() e[k] = v end)
	end
	e.Parent = parent
	return e
end

local function faisceau(st, a0, a1, props)
	local b = Instance.new("Beam")
	b.Attachment0 = a0
	b.Attachment1 = a1
	b.Texture = Fx.TEX.halo -- (v6) étiré le long du faisceau : des bords doux au lieu d'un trapèze net
	b.TextureMode = Enum.TextureMode.Stretch
	b.TextureLength = 1
	b.TextureSpeed = 0
	b.FaceCamera = true
	b.Segments = 1
	b.LightEmission = 1
	b.LightInfluence = 0
	for k, v in pairs(props) do b[k] = v end
	b.Parent = st.ancre
	return b
end

local function lumiere(parent, pos, vise, classe, props)
	local p = piece(parent, { Name = "Lumiere", Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1, CFrame = CFrame.lookAt(pos, vise) })
	local l = Instance.new(classe)
	for k, v in pairs(props) do l[k] = v end
	l.Parent = p
	return l, p
end

local function outCubic(k) return 1 - (1 - k) ^ 3 end
local function inOut(k) return k < 0.5 and 4 * k * k * k or 1 - (-2 * k + 2) ^ 3 / 2 end

-- couleurs d'une rareté pour les effets : { principale, ... } (dégradé si elle en a un)
local function couleursDe(r)
	if r and r.degrade then return r.degrade end
	local c = Out.lumiere(r)
	return { c, c:Lerp(BLANC, 0.45), BLANC }
end
Sc.couleursDe = couleursDe

local function sequenceCouleurs(liste)
	if #liste == 1 then return csq(liste[1]) end
	local pts = {}
	for i, c in ipairs(liste) do table.insert(pts, ColorSequenceKeypoint.new((i - 1) / (#liste - 1), c)) end
	return ColorSequence.new(pts)
end

---------------------------------------------------------------------------
-- LA SALLE (sol, murs, fond, lumières, ambiance)
---------------------------------------------------------------------------
local function construireSalle(st)
	local o = ORIGINE
	local d = st.dossier
	piece(d, { Name = "Sol", Size = Vector3.new(140, 1, 110), CFrame = CFrame.new(o + Vector3.new(0, -0.5, 6)), Color = SOL, Reflectance = 0.03 })
	piece(d, { Name = "Plafond", Size = Vector3.new(140, 1, 110), CFrame = CFrame.new(o + Vector3.new(0, GEO.PLAFOND, 6)), Color = Color3.fromRGB(12, 13, 18) })
	piece(d, { Name = "MurG", Size = Vector3.new(1, 40, 110), CFrame = CFrame.new(o + Vector3.new(-62, 13, 6)), Color = MUR })
	piece(d, { Name = "MurD", Size = Vector3.new(1, 40, 110), CFrame = CFrame.new(o + Vector3.new(62, 13, 6)), Color = MUR })
	piece(d, { Name = "Dos", Size = Vector3.new(140, 40, 1), CFrame = CFrame.new(o + Vector3.new(0, 13, 52)), Color = MUR })
	-- le fond : dégradé (couleur de la rareté en haut -> encre en bas), halo et rayons derrière l'objet, éclairé par lui-même
	local fond = piece(d, { Name = "Fond", Size = Vector3.new(124, 40, 1), Color = MUR,
		CFrame = CFrame.lookAt(o + Vector3.new(0, 13, GEO.FOND_Z), o + Vector3.new(0, 13, 0)) })
	local sg = surface(fond, Enum.NormalId.Front, 8)
	local base = S.cadre(sg, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, ZIndex = 1 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Parent = base
	local F = { part = fond, sg = sg, gradient = g, couleur = CHAMPAGNE, force = 0.35, angle = 0 }
	-- halo et rayons : centrés sur l'endroit du fond qui est DERRIÈRE l'objet vu de la caméra (Sc.etape)
	local centre = S.cadre(sg, { Name = "Centre", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 2 })
	F.centre = centre
	-- (v6, 2026-12-30) textures douces : plus de bandes ni de ronds à bords durs
	F.cadreRayons = Fx.image(centre, "soleil", 1500, 2)
	F.halo = Fx.image(centre, "halo", 1100, 3)
	F.coeur = Fx.image(centre, "halo", 420, 4)
	st.fond = F
	-- lumières : clé (haut gauche devant, ombres), contre-jour couleur, appoint froid côté caméra, douche du projecteur
	st.cle = lumiere(d, o + Vector3.new(-9, 15, 10), o + Vector3.new(0, 2, 0), "SpotLight",
		{ Brightness = st.n > 1 and 0.6 or 0.75, Range = 40, Angle = 62, Shadows = true, Face = Enum.NormalId.Front, Color = Color3.fromRGB(255, 240, 226) })
	st.contre = lumiere(d, o + Vector3.new(0, 6, -6), o + Vector3.new(0, 2, 0), "PointLight", { Brightness = 1.2, Range = 16, Color = CHAMPAGNE })
	st.appoint = lumiere(d, o + Vector3.new(0, 7, 16), o, "PointLight", { Brightness = 0.55, Range = 40, Color = Color3.fromRGB(190, 205, 255) })
	st.douche = lumiere(d, o + Vector3.new(0, GEO.PLAFOND - 1, 0), o, "SpotLight",
		{ Brightness = 0, Range = 34, Angle = st.n > 1 and 95 or 42, Face = Enum.NormalId.Front, Color = LED_CHAUD })
	-- ambiance : poussière lumineuse qui flotte (couleur de la caisse), braises, neige
	local volume = piece(d, { Name = "Ambiance", Size = Vector3.new(30, 12, 14), Transparency = 1, CFrame = CFrame.new(o + Vector3.new(0, 6, 0)) })
	st.poussiere = emetteur(volume, { Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Rate = 6,
		Lifetime = NumberRange.new(4, 7), Speed = NumberRange.new(0.1, 0.5), SpreadAngle = Vector2.new(180, 180), Size = nsq(0, 0, 0.2, 0.12, 0.8, 0.12, 1, 0),
		Transparency = nsq(0, 1, 0.2, 0.45, 0.8, 0.45, 1, 1), Color = csq(st.fx.secondaire), Brightness = 1.5 })
	if st.fx.braises then
		st.braises = emetteur(volume, { Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Rate = 7,
			Texture = TEX_FEU, Lifetime = NumberRange.new(2, 3.5), Speed = NumberRange.new(0.8, 1.6), Acceleration = Vector3.new(0, 1.2, 0),
			Size = nsq(0, 0.18, 1, 0), Color = ColorSequence.new(Color3.fromRGB(255, 160, 50), Color3.fromRGB(255, 80, 30)) })
	end
	local ciel = piece(d, { Name = "Neige", Size = Vector3.new(44, 1, 26), Transparency = 1, CFrame = CFrame.new(o + Vector3.new(0, GEO.PLAFOND - 3, 2)) })
	st.neige = emetteur(ciel, { Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		EmissionDirection = Enum.NormalId.Bottom, Rate = 0, Lifetime = NumberRange.new(6, 8), Speed = NumberRange.new(2.5, 4),
		SpreadAngle = Vector2.new(15, 15), Size = NumberSequence.new(0.22), Transparency = nsq(0, 1, 0.1, 0.15, 0.85, 0.15, 1, 1),
		Color = csq(BLANC), LightEmission = 0.4, LightInfluence = 0.3, RotSpeed = NumberRange.new(-40, 40) })
	if st.fx.neige then st.neige.Rate = 14 end
end

-- teinte du fond (et du contre-jour) ; force 0..1 ; rayons 0..1 (visibilité des rayons qui tournent)
function Sc.fond(st, couleur, force, rayons)
	local F = st.fond
	F.couleur = couleur or F.couleur
	F.force = force or F.force
	F.rayonsVoulus = rayons or 0
	F.aPeindre = true
end

local function peindreFond(st, couleur)
	local F = st.fond
	local f = math.clamp(F.force, 0, 1)
	F.gradient.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, couleur:Lerp(NOIR, 0.82 - 0.3 * f)),
		ColorSequenceKeypoint.new(0.5, couleur:Lerp(MUR, 0.84 - 0.34 * f)),
		ColorSequenceKeypoint.new(1, couleur:Lerp(NOIR, 0.8 - 0.3 * f)), -- (v6) le bas rejoint la lueur du sol
	})
	F.halo.ImageColor3 = couleur
	F.halo.ImageTransparency = 1 - (0.2 + 0.5 * f)
	F.coeur.ImageColor3 = couleur:Lerp(BLANC, 0.3)
	F.coeur.ImageTransparency = 1 - (0.1 + 0.3 * f)
	F.cadreRayons.ImageColor3 = couleur
	F.cadreRayons.ImageTransparency = 1 - 0.4 * math.clamp(F.rayonsVoulus or 0, 0, 1)
	Fx.lueurSol(st, couleur:Lerp(MUR, 0.84 - 0.34 * f):Lerp(couleur:Lerp(NOIR, 0.8 - 0.3 * f), 0.65), couleur, f) -- (la couleur du mur à hauteur du sol)
	st.contre.Color = couleur
end

---------------------------------------------------------------------------
-- LES SOCLES ET LES CAISSES
---------------------------------------------------------------------------
local function construireSocle(st, slot, rayon)
	local d = st.dossier
	local P = slot.x
	local h = GEO.HAUT_SOCLE
	local s1 = cylindre(d, P - Vector3.new(0, h / 2 + 0.06, 0), rayon, h - 0.12, { Name = "Socle", Color = GRAPHITE, CastShadow = true })
	local s2 = cylindre(d, P - Vector3.new(0, 0.2, 0), rayon + 0.05, 0.14, { Name = "Liseré", Color = CHAMPAGNE, Material = Enum.Material.Metal, Reflectance = 0.1 })
	slot.led = cylindre(d, P - Vector3.new(0, 0.07, 0), rayon + 0.08, 0.06, { Name = "LED", Color = LED_CHAUD, Material = Enum.Material.Neon })
	local s3 = cylindre(d, P - Vector3.new(0, 0.02, 0), rayon - 0.1, 0.06, { Name = "Dessus", Color = Color3.fromRGB(30, 33, 42), Reflectance = 0.05 })
	slot.socle = { s1, s2, s3, slot.led }
	-- lueur au sol autour du socle
	local plaque = piece(d, { Name = "Lueur", Size = Vector3.new(rayon * 5, 0.05, rayon * 5), Transparency = 1,
		CFrame = CFrame.new(Vector3.new(P.X, ORIGINE.Y + 0.03, P.Z)) })
	local sg = surface(plaque, Enum.NormalId.Top, 12)
	slot.cercles = {}
	for i, def in ipairs({ { 1, 0.93 }, { 0.72, 0.88 }, { 0.5, 0.8 } }) do
		local c = rond(S.cadre(sg, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(def[1], def[1]),
			BackgroundColor3 = LED_CHAUD, BackgroundTransparency = def[2], ZIndex = i }))
		table.insert(slot.cercles, { cadre = c, transp = def[2] })
	end
	-- points d'attache des effets de la caisse (replacés à chaque image)
	slot.aJail = attache(st, P + Vector3.new(0, 1.5, 0))
	slot.aSol = attache(st, P + Vector3.new(0, 0.1, 0))
	slot.lueur = Instance.new("PointLight")
	slot.lueur.Brightness = 0
	slot.lueur.Range = st.n > 1 and 9 or 12
	slot.lueur.Color = BLANC
	slot.lueur.Parent = slot.aJail
	slot.gerbe = emetteur(slot.aJail, { EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(0.7, 1.5), Speed = NumberRange.new(14, 30),
		SpreadAngle = Vector2.new(58, 58), Acceleration = Vector3.new(0, -22, 0), Drag = 2.2, Size = nsq(0, 0.55, 0.3, 0.42, 1, 0),
		Transparency = nsq(0, 0, 0.8, 0.2, 1, 1), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-180, 180), ZOffset = 1 })
	slot.fuite = emetteur(slot.aJail, { EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(3, 7),
		SpreadAngle = Vector2.new(70, 70), Acceleration = Vector3.new(0, 4, 0), Size = nsq(0, 0.3, 1, 0), Transparency = nsq(0, 0.1, 1, 1) })
	slot.poussiere = emetteur(slot.aSol, { Texture = TEX_FUMEE, EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(0.6, 1.1),
		Speed = NumberRange.new(3, 6), SpreadAngle = Vector2.new(85, 85), Acceleration = Vector3.new(0, -2, 0), Drag = 4,
		Size = nsq(0, 0.8, 1, 2.4), Transparency = nsq(0, 0.7, 1, 1), Color = csq(Color3.fromRGB(190, 184, 176)), LightEmission = 0, LightInfluence = 1 })
end

local function construireCaisse(st, slot)
	local d3 = Caisse.monde(st.dossier, st.caisse, st.fx)
	slot.d3 = d3
	if not d3 then return end
	local Fb = CFrame.fromMatrix(d3.bas, d3.lateral, d3.haut)
	slot.racine0 = CFrame.new(slot.x) * CFrame.Angles(0, GEO.LACET, 0) * Fb:Inverse()
	slot.h = d3.hauteur
	Caisse.neons(d3, st.fx.neons)
	slot.q = { tau = 0, racine = CFrame.new(0, 40, 0) * slot.racine0 }
	Caisse.poser(d3, slot.q)
end

---------------------------------------------------------------------------
-- L'OBJET GAGNÉ (vrai 3D) : arme(s), pièce d'or, médaille d'XP, caisse gagnée, ou une plaque de secours
---------------------------------------------------------------------------
local function modeleArme(genre, id)
	return require(ReplicatedStorage:WaitForChild("CouleursSkins")).modele(genre, tostring(id)) -- (2026-12-23 : + couleurs à 10 Robux)
end

-- copie du modèle du match, à la longueur voulue ; -> élément { modele, parts, rels, cfs, L, inc } ou nil
local function copierArme(st, genre, id, longueur)
	local src = modeleArme(genre, id)
	if not src then return nil end
	local copie = src:Clone()
	local m = Instance.new("Model")
	m.Name = "Objet_" .. genre
	for _, d in ipairs(copie:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("Sound") or d:IsA("ProximityPrompt") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = true
		end
	end
	for _, ch in ipairs(copie:GetChildren()) do ch.Parent = m end
	copie:Destroy()
	local poignee = m:FindFirstChild("Handle", true)
	if poignee and poignee:IsA("BasePart") then m.WorldPivot = poignee.CFrame end
	local _, taille = m:GetBoundingBox()
	local L = math.max(taille.X, taille.Y, taille.Z)
	if L > 0.05 then pcall(function() m:ScaleTo(m:GetScale() * longueur / L) end) end
	-- repère comme la vitrine : canon / lame à DROITE, dessus en HAUT, vu de profil
	local cf, taille2 = m:GetBoundingBox()
	local B = CFrame.fromMatrix(cf.Position, cf.LookVector, cf.UpVector)
	local inv = B:Inverse()
	local el = { modele = m, parts = {}, rels = {}, cfs = {}, L = math.max(taille2.X, taille2.Z, 0.5), inc = (genre == "Knife") and 0.32 or 0.1 }
	-- hauteur vue de face, inclinaison comprise (cadrage de l'image finale)
	el.H = taille2.Y * math.cos(el.inc) + el.L * math.sin(el.inc)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			table.insert(el.parts, d)
			table.insert(el.rels, inv * d.CFrame)
			table.insert(el.cfs, d.CFrame)
		end
	end
	if #el.parts == 0 then
		m:Destroy()
		return nil
	end
	m.Parent = st.dossier
	return el
end

-- élément fait d'UNE pièce (pièce d'or, médaille, plaque) : base = orientation propre
local function elementPart(p, base)
	return { parts = { p }, rels = { base }, cfs = { p.CFrame }, L = 2, inc = 0, modele = p }
end

local function faceTexte(part, face, texte, couleurTexte, taille)
	local sg = surface(part, face, 60)
	sg.LightInfluence = 0.4
	local t = S.texte(sg, { Size = UDim2.fromScale(1, 1), Text = texte, TextScaled = true, TextColor3 = couleurTexte or BLANC, BackgroundTransparency = 1 })
	t.Font = Out.POLICE
	Out.trait(t, taille or 4)
	return sg
end

local function piecesOr(st, obj, rayon)
	local p = piece(st.dossier, { Name = "PieceOr", Shape = Enum.PartType.Cylinder, Size = Vector3.new(rayon * 0.16, rayon * 2, rayon * 2),
		Color = Color3.fromRGB(255, 192, 56), Material = Enum.Material.Metal, Reflectance = 0.15, CastShadow = true, CFrame = CFrame.new(PARC) })
	local img = S.img and S.img("piece")
	for _, face in ipairs({ Enum.NormalId.Left, Enum.NormalId.Right }) do
		local sg = surface(p, face, 50)
		sg.LightInfluence = 0.5
		if img then
			S.image(sg, { Image = img, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit })
		else
			local t = S.texte(sg, { Size = UDim2.fromScale(1, 1), Text = "$", TextScaled = true, TextColor3 = Color3.fromRGB(255, 236, 160), BackgroundTransparency = 1 })
			t.Font = Out.POLICE
		end
	end
	table.insert(obj.elements, elementPart(p, CFrame.Angles(0, math.pi / 2, 0)))
	-- 6 petites pièces qui tournent autour
	obj.orbite = {}
	for i = 1, 6 do
		local q = piece(st.dossier, { Name = "PetitePiece", Shape = Enum.PartType.Cylinder, Size = Vector3.new(rayon * 0.07, rayon * 0.6, rayon * 0.6),
			Color = Color3.fromRGB(255, 200, 70), Material = Enum.Material.Metal, Reflectance = 0.2, CFrame = CFrame.new(PARC) })
		table.insert(obj.orbite, { part = q, phase = (i - 1) / 6 * math.pi * 2, h = (i % 2 == 0) and 0.35 or -0.3 })
	end
end

-- prépare l'objet d'une case (caché jusqu'à la révélation) ; desc = Lots.decrire(res) ; r = rareté
function Sc.objet(st, slot, desc, r)
	local lotMode = st.n > 1
	local longueur = lotMode and GEO.LONGUEUR_LOT or GEO.LONGUEUR
	local obj = { elements = {}, mode = "cache", angle = 0, osc = 25, largeur = longueur, hauteur = longueur * 0.7 }
	slot.obj = obj
	local o = desc.objet
	local lot = desc.lot
	if lot and lot.t == "pieces" then
		obj.genre = "pieces"
		local rayon = lotMode and 1.1 or 1.55
		piecesOr(st, obj, rayon)
		obj.osc = 35
		obj.largeur = 2 * 2.6 + rayon * 0.6
		obj.hauteur = rayon * 2 + 0.6
	elseif lot and lot.t == "xp" then
		obj.genre = "xp"
		local rayon = lotMode and 1.1 or 1.55
		obj.largeur, obj.hauteur = rayon * 2 + 0.8, rayon * 2 + 0.8
		local p = piece(st.dossier, { Name = "Medaille", Shape = Enum.PartType.Cylinder, Size = Vector3.new(rayon * 0.2, rayon * 2, rayon * 2),
			Color = Out.CYAN:Lerp(NOIR, 0.3), Material = Enum.Material.SmoothPlastic, CastShadow = true, CFrame = CFrame.new(PARC) })
		faceTexte(p, Enum.NormalId.Left, "XP", BLANC, 6)
		faceTexte(p, Enum.NormalId.Right, "XP", BLANC, 6)
		table.insert(obj.elements, elementPart(p, CFrame.Angles(0, math.pi / 2, 0)))
		obj.osc = 35
	elseif lot and lot.t == "caisse" and C.CAISSE[lot.id or ""] then
		local cg = C.CAISSE[lot.id]
		local fxg = Caisse.lireEffets(Caisse.modeleSource(cg), cg)
		local d3 = Caisse.monde(st.dossier, cg, fxg, lotMode and GEO.ECHELLE_GAGNEE_LOT or GEO.ECHELLE_GAGNEE)
		if d3 then
			obj.genre = "caisse"
			obj.d3 = d3
			obj.fc = CFrame.fromMatrix(d3.centre, d3.lateral, d3.haut):Inverse()
			obj.q = { tau = 0, racine = CFrame.new(PARC) * obj.fc }
			Caisse.poser(d3, obj.q)
			obj.osc = 30
			-- (v2) vue d'en haut et tournée : sa boîte à l'écran est plus grande que sa hauteur
			obj.largeur = d3.largeur * 1.15
			obj.hauteur = d3.hauteur * 1.35
		end
	elseif o then
		obj.genre = "arme"
		if o.bundle then
			local s1 = copierArme(st, "Sheriff", o.id, longueur * 0.92)
			local k1 = copierArme(st, "Knife", o.id, longueur * 0.78)
			local ecart = lotMode and 0.35 or 0.7
			if s1 and k1 then
				local total = s1.L + ecart + k1.L
				s1.decal = -total / 2 + s1.L / 2
				k1.decal = total / 2 - k1.L / 2
				table.insert(obj.elements, s1)
				table.insert(obj.elements, k1)
				obj.largeur = total
				obj.hauteur = math.max(s1.H, k1.H)
			elseif s1 or k1 then
				table.insert(obj.elements, s1 or k1)
				obj.largeur, obj.hauteur = (s1 or k1).L, (s1 or k1).H
			end
		else
			local el = copierArme(st, o.type == "couteau" and "Knife" or "Sheriff", o.id, longueur)
			if el then
				table.insert(obj.elements, el)
				obj.largeur = el.L
				obj.hauteur = el.H
			end
		end
	end
	if #obj.elements == 0 and not obj.d3 then
		-- secours : une plaque de la couleur de la rareté (SHERIFF / KNIFE / le nom du lot)
		obj.genre = "plaque"
		obj.largeur, obj.hauteur = lotMode and 2.2 or 3.4, lotMode and 2.8 or 4.2
		local coul = Out.lumiere(r)
		local p = piece(st.dossier, { Name = "Plaque", Size = Vector3.new(lotMode and 2.2 or 3.4, lotMode and 2.8 or 4.2, 0.18), Color = coul,
			Material = Enum.Material.SmoothPlastic, CastShadow = true, CFrame = CFrame.new(PARC) })
		local mot = (o and o.type == "couteau") and "KNIFE" or (o and "SHERIFF" or (desc.nom or "?"))
		faceTexte(p, Enum.NormalId.Front, mot, BLANC, 5)
		faceTexte(p, Enum.NormalId.Back, mot, BLANC, 5)
		table.insert(obj.elements, elementPart(p, CFrame.identity))
	end
	-- tout attend hors de la vue
	Sc.poserObjet(st, slot, PARC, 0)
end

-- pose l'objet au point p, tourné de « angle » degrés autour de la verticale
function Sc.poserObjet(st, slot, p, angle)
	local obj = slot.obj
	if not obj then return end
	local rot = CFrame.Angles(0, math.rad(angle), 0)
	if obj.d3 then
		obj.q.racine = CFrame.new(p) * rot * CFrame.Angles(0, GEO.LACET, 0) * obj.fc
		obj.q.tau = st.t
		Caisse.poser(obj.d3, obj.q)
		return
	end
	local parts, cfs = {}, {}
	for _, el in ipairs(obj.elements) do
		local D = CFrame.new(p + Vector3.new(el.decal or 0, 0, 0)) * rot * CFrame.Angles(0, 0, el.inc)
		for i, rel in ipairs(el.rels) do
			el.cfs[i] = D * rel
			table.insert(parts, el.parts[i])
			table.insert(cfs, el.cfs[i])
		end
	end
	if obj.orbite then
		local t = st.t
		for _, q in ipairs(obj.orbite) do
			local a = q.phase + t * 2.2
			local pos = p + Vector3.new(math.cos(a) * 2.6, q.h + math.sin(a * 2) * 0.15, math.sin(a) * 2.6)
			if p.Y < ORIGINE.Y - 10 then pos = PARC end
			table.insert(parts, q.part)
			table.insert(cfs, CFrame.new(pos) * CFrame.Angles(0, a * 3, 0) * CFrame.Angles(0, math.pi / 2, 0))
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

---------------------------------------------------------------------------
-- RÉSERVES D'EFFETS : étoiles, ondes de choc, confettis (créés une fois, réutilisés)
---------------------------------------------------------------------------
local function construireReserves(st)
	st.etoiles, st.ondes = {}, {}
	for i = 1, GEO.NB_ETOILES do
		local a = attache(st, PARC)
		local bb = Instance.new("BillboardGui")
		bb.Size = UDim2.fromScale(2.4, 2.4)
		bb.LightInfluence = 0
		bb.AlwaysOnTop = false
		bb.Enabled = false
		bb.Parent = a
		local f = S.cadre(bb, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
		local img = Fx.image(f, "etoile", nil, 1) -- (v6) une vraie étoile de lumière
		img.Size = UDim2.fromScale(1.3, 1.3)
		local ech = Instance.new("UIScale")
		ech.Scale = 0
		ech.Parent = f
		st.etoiles[i] = { a = a, bb = bb, f = f, ech = ech, img = img, libre = true }
	end
	for i = 1, GEO.NB_ONDES do
		local a = attache(st, PARC)
		local bb = Instance.new("BillboardGui")
		bb.Size = UDim2.fromScale(1, 1)
		bb.LightInfluence = 0
		bb.Enabled = false
		bb.Parent = a
		st.ondes[i] = { a = a, bb = bb, img = Fx.image(bb, "onde", nil, 1), actif = false } -- (v6) un anneau doux
	end
	st.conf = { libres = {}, actifs = {} }
	for _ = 1, GEO.NB_CONFETTIS do
		local p = piece(st.dossier, { Name = "Confetti", Size = Vector3.new(0.34, 0.03, 0.2), CFrame = CFrame.new(PARC), Material = Enum.Material.SmoothPlastic })
		table.insert(st.conf.libres, p)
	end
end

-- étoile à 4 branches qui scintille (temps réel)
function Sc.etoile(st, pos, couleur, taille, duree)
	if not pos then return end
	local e
	for _, x in ipairs(st.etoiles) do
		if x.libre then
			e = x
			break
		end
	end
	if not e then return end
	e.libre = false
	duree = duree or 0.55
	placerAttache(st, e.a, pos)
	e.bb.Size = UDim2.fromScale(taille or 2.4, taille or 2.4)
	e.img.ImageColor3 = couleur or BLANC
	e.bb.Enabled = true
	e.ech.Scale = 0.1
	e.f.Rotation = math.random(-40, 0)
	TweenService:Create(e.ech, TweenInfo.new(duree * 0.35, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	TweenService:Create(e.f, TweenInfo.new(duree), { Rotation = e.f.Rotation + 90 }):Play()
	task.delay(duree * 0.35, function()
		if st.fini then return end
		TweenService:Create(e.ech, TweenInfo.new(duree * 0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 }):Play()
	end)
	task.delay(duree + 0.05, function()
		if st.fini then return end
		e.bb.Enabled = false
		e.libre = true
	end)
end

-- onde de choc : un anneau face caméra qui grandit et s'efface (temps de scène)
function Sc.onde(st, pos, couleur, taille, duree)
	for _, o in ipairs(st.ondes) do
		if not o.actif then
			o.actif = true
			o.t0 = st.t
			o.duree = duree or 0.55
			o.taille = taille or 12
			placerAttache(st, o.a, pos)
			o.img.ImageColor3 = couleur or BLANC
			o.img.ImageTransparency = 0
			o.bb.Size = UDim2.fromScale(1, 1)
			o.bb.Enabled = true
			return
		end
	end
end

-- n confettis lancés depuis pos (cône vers le haut), couleurs au hasard dans la liste
function Sc.confettis(st, pos, n, couleurs, force)
	local L = st.conf
	force = force or 1
	for i = 1, n do
		local p = table.remove(L.libres)
		if not p then break end
		local az = math.random() * math.pi * 2
		local el = math.rad(50 + math.random() * 35)
		local v = (12 + math.random() * 12) * force
		p.Color = couleurs[(i % #couleurs) + 1]
		table.insert(L.actifs, {
			part = p, p = pos + Vector3.new((math.random() - 0.5) * 0.6, 0, (math.random() - 0.5) * 0.6),
			v = Vector3.new(math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)) * v,
			rot = CFrame.Angles(math.random() * 6.28, math.random() * 6.28, math.random() * 6.28),
			axe = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5).Unit,
			vr = 6 + math.random() * 10, ph = math.random() * 6.28, vie = 2.6 + math.random() * 1.2,
		})
	end
end

local function majConfettis(st, dt)
	local L = st.conf
	if #L.actifs == 0 then return end
	local parts, cfs = {}, {}
	local sol = ORIGINE.Y + 0.03
	for i = #L.actifs, 1, -1 do
		local c = L.actifs[i]
		c.vie -= dt
		if c.vie <= 0 then
			table.remove(L.actifs, i)
			table.insert(L.libres, c.part)
			table.insert(parts, c.part)
			table.insert(cfs, CFrame.new(PARC))
		else
			if c.p.Y > sol then
				c.ph += dt * 7
				c.v = Vector3.new(c.v.X * math.exp(-dt * 1.6), math.max(c.v.Y - 30 * dt, -4.5), c.v.Z * math.exp(-dt * 1.6))
				c.p += (c.v + Vector3.new(math.sin(c.ph) * 1.2, 0, math.cos(c.ph * 0.8) * 1.2)) * dt
				c.rot = c.rot * CFrame.fromAxisAngle(c.axe, c.vr * dt)
			else
				-- posé au sol, à plat
				c.p = Vector3.new(c.p.X, sol, c.p.Z)
				c.rot = CFrame.Angles(0, c.ph, 0)
			end
			table.insert(parts, c.part)
			table.insert(cfs, CFrame.new(c.p) * c.rot)
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

local function majOndes(st)
	for _, o in ipairs(st.ondes) do
		if o.actif then
			local k = math.clamp((st.t - o.t0) / o.duree, 0, 1)
			local s = 1 + (o.taille - 1) * outCubic(k)
			o.bb.Size = UDim2.fromScale(s, s)
			o.img.ImageTransparency = k
			if k >= 1 then
				o.actif = false
				o.bb.Enabled = false
			end
		end
	end
end

---------------------------------------------------------------------------
-- CRÉER / DÉTRUIRE
---------------------------------------------------------------------------
function Sc.init(ctx, outils, effets)
	C, S = ctx.C, ctx.S
	Out = outils
	Caisse = outils.Caisse
	Fx = effets
	Fx.init(outils, { piece = piece, attache = attache, placerAttache = placerAttache, emetteur = emetteur })
end

-- opts = { n (1..5), caisse (C.CAISSE[...]), fx (Effets de la caisse) } -> scène
function Sc.creer(opts)
	local n = math.clamp(opts.n or 1, 1, 5)
	local st = { n = n, caisse = opts.caisse, fx = opts.fx, slots = {}, t = 0, tr = 0, trauma = 0, flash = 0, flashCouleur = BLANC,
		sombre = 0, sombreCible = 0, bloomBonus = 0, limited = false, fini = false }
	st.ivoire = type(opts.caisse) == "table" and opts.caisse.premiere == true -- (2026-12-23) la première caisse est très claire
	local reste = workspace:FindFirstChild("OuvertureCaisses")
	if reste then reste:Destroy() end
	local dossier = Instance.new("Folder")
	dossier.Name = "OuvertureCaisses"
	st.dossier = dossier
	st.ancre = piece(dossier, { Name = "Ancre", Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1, CFrame = CFrame.new(ORIGINE) })
	st.ancrePos = ORIGINE
	construireSalle(st)
	for k = 1, n do
		local x = ORIGINE + Vector3.new((k - (n + 1) / 2) * GEO.PAS, GEO.HAUT_SOCLE, 0)
		local slot = { k = k, x = x, I = 0, Ibase = 0, vibre = 0, couleur = st.fx.neons, h = 3.4 }
		st.slots[k] = slot
		construireSocle(st, slot, n > 1 and GEO.RAYON_SOCLE_LOT or GEO.RAYON_SOCLE)
		construireCaisse(st, slot)
		local h = slot.h
		slot.survol = x + Vector3.new(0, h + 1.9, 0)
		slot.pres = x + Vector3.new(0, h + 2.7, 0.4)
		slot.recap = Vector3.new(x.X, ORIGINE.Y + GEO.HAUT_SOCLE + 2.2, ORIGINE.Z)
	end
	construireReserves(st)
	Fx.creer(st, ORIGINE, GEO.FOND_Z, PARC) -- (v6)
	-- post-effets À LA SCÈNE (sous la caméra ; Lighting n'est jamais touché)
	local cam = workspace.CurrentCamera
	st.cc = Instance.new("ColorCorrectionEffect")
	st.cc.Name = "OuvertureCouleurs"
	st.cc.Contrast = 0.08
	st.cc.Saturation = 0.08
	st.cc.Parent = cam
	st.bloom = Instance.new("BloomEffect")
	st.bloom.Name = "OuvertureBloom"
	st.bloom.Intensity = 0.35
	st.bloom.Size = 28
	st.bloom.Threshold = 0.95
	st.bloom.Parent = cam
	-- caméra : vue d'arrivée
	st.cam = { fov = GEO.FOV, fovCible = GEO.FOV, raideur = 3 }
	st.cam.cible = Sc.vue(st, "intro", st.slots[1])
	st.cam.cf = st.cam.cible * CFrame.new(0, 1.2, 3)
	Sc.fond(st, st.fx.signature, 0.3, 0)
	dossier.Parent = workspace
	return st
end

function Sc.detruire(st)
	if not st or st.fini then return end
	st.fini = true
	pcall(function() st.cc:Destroy() end)
	pcall(function() st.bloom:Destroy() end)
	pcall(function() st.dossier:Destroy() end)
	st.slots, st.conf, st.etoiles, st.ondes = {}, { libres = {}, actifs = {} }, {}, {}
end

---------------------------------------------------------------------------
-- LA CAMÉRA
---------------------------------------------------------------------------
local function demiChamps()
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize or Vector2.new(1600, 900)
	local aspect = vs.X / math.max(1, vs.Y)
	local tv = math.tan(math.rad(GEO.FOV / 2))
	return tv, tv * aspect
end

-- (OUVERTURE v2) mise en page de l'image finale (Sc.vue « presente » ET le bloc des textes d'Ouverture) :
-- PC / tablette = l'objet en haut (zone haut..bas), les textes dessous ; téléphone en paysage = côte à côte
function Sc.miseEnPage()
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize or Vector2.new(1600, 900)
	if vs.Y < GEO.PETIT_ECRAN and vs.X / math.max(1, vs.Y) >= 1.5 then
		local c = GEO.COTE
		return { cote = true, haut = c.haut, bas = c.bas, xc = c.xc, demiL = c.demiL, texteX = c.texteX, texteY = c.texteY, texteL = c.texteL }
	end
	local haut = (S and S.tactile and S.tactile()) and GEO.ZONE_HAUT_TACTILE or GEO.ZONE_HAUT
	return { cote = false, haut = haut, bas = GEO.ZONE_BAS, xc = 0.5, demiL = GEO.DEMI_LARGEUR }
end

-- vue voulue (CFrame) : "intro", "caisse", "tenue" (+ proche), "presente" (l'objet), "rangee", "recap"
function Sc.vue(st, mode, slot, proche)
	local tv, th = demiChamps()
	local P = slot and slot.x or (ORIGINE + Vector3.new(0, GEO.HAUT_SOCLE, 0))
	local h = slot and slot.h or 3.4
	if mode == "intro" and st.n == 1 then
		return CFrame.lookAt(P + Vector3.new(0, 5.2, 15.5), P + Vector3.new(0, h * 0.55, 0))
	elseif mode == "caisse" then
		return CFrame.lookAt(P + Vector3.new(0, 4.4, 12), P + Vector3.new(0, h * 0.52, 0))
	elseif mode == "tenue" then
		local d = 10.4 - 1.6 * (proche or 0)
		return CFrame.lookAt(P + Vector3.new(0, 3.2 + 0.9 * d / 10, d), P + Vector3.new(0, h * 0.55, 0))
	elseif mode == "presente" then
		-- (OUVERTURE v2) l'objet ENTIER, au centre de sa zone (Sc.miseEnPage) : distance pour qu'il y tienne en
		-- largeur et en hauteur, puis la caméra tourne (téléphone : objet à gauche) et s'incline pour l'y poser
		local Q = slot.pres
		local obj = slot.obj
		local w = (obj and obj.largeur) or 5
		local hg = (obj and obj.hauteur) or 3.6
		local mp = Sc.miseEnPage()
		local d = math.max((w * 0.5 + 0.3) / (2 * mp.demiL * th), (hg + 0.35) / (2 * (mp.bas - mp.haut) * tv), st.n > 1 and 6.5 or 8)
		local alpha = math.atan(2 * tv * (0.5 - (mp.haut + mp.bas) / 2))
		-- objet décalé à gauche (téléphone) : la caméra glisse sur le côté au lieu de tourner (le fond reste de face,
		-- l'horizon reste droit), puis s'incline vers le bas
		local dx = (0.5 - mp.xc) * 2 * th * d
		local pos = Q + Vector3.new(dx, 0.12 * d, d)
		local tangage = math.atan2(Q.Y - pos.Y, d) - alpha
		return CFrame.new(pos) * CFrame.Angles(tangage, 0, 0)
	end
	-- la rangée (OPEN ALL) et le récapitulatif
	local demi = (st.n - 1) * GEO.PAS / 2 + 3.4
	local d = math.max(demi / th, 5.6 / tv)
	if mode == "recap" then
		local R = Vector3.new(ORIGINE.X, ORIGINE.Y + GEO.HAUT_SOCLE + 2.2, ORIGINE.Z)
		return CFrame.lookAt(R + Vector3.new(0, 0.12 * d, d), R - Vector3.new(0, 0.3 * d * tv, 0))
	end
	local R = Vector3.new(ORIGINE.X, ORIGINE.Y + GEO.HAUT_SOCLE + 1.9, ORIGINE.Z)
	if mode == "intro" then d *= 1.12 end
	return CFrame.lookAt(R + Vector3.new(0, 0.3 * d, d), R + Vector3.new(0, 0.5, 0))
end

function Sc.cadrer(st, mode, slot, raideur, proche)
	st.cam.cible = Sc.vue(st, mode, slot, proche)
	st.cam.raideur = raideur or 3
	st.cam.mode, st.cam.slot, st.cam.proche = mode, slot, proche
end

function Sc.secousseEcran(st, trauma)
	st.trauma = math.clamp(math.max(st.trauma, trauma), 0, 1)
end

function Sc.flash(st, couleur, force)
	st.flash = math.max(st.flash, force or 0.5)
	st.flashCouleur = couleur or BLANC
end

function Sc.assombrir(st, v)
	st.sombreCible = v or 0
end

-- caméra appliquée (appelée à chaque image, après l'étape)
function Sc.appliquerCamera(st, dtr)
	local cam = workspace.CurrentCamera
	if not cam or st.fini then return end
	-- (la cible suit l'écran : un téléphone qui tourne, une fenêtre redimensionnée)
	if st.cam.mode then st.cam.cible = Sc.vue(st, st.cam.mode, st.cam.slot, st.cam.proche) end
	local a = 1 - math.exp(-dtr * st.cam.raideur)
	st.cam.cf = st.cam.cf:Lerp(st.cam.cible, a)
	st.cam.fov += (st.cam.fovCible - st.cam.fov) * a
	local tr = st.trauma * st.trauma
	local cf = st.cam.cf
	if tr > 0.0005 then
		local t = st.tr * 22
		local ox = math.noise(t, 1.3) * 0.32 * tr
		local oy = math.noise(t, 7.7) * 0.32 * tr
		local rz = math.noise(t, 13.1) * math.rad(2.2) * tr
		local rx = math.noise(t, 21.9) * math.rad(1.2) * tr
		cf = cf * CFrame.new(ox, oy, 0) * CFrame.Angles(rx, 0, rz)
	end
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = cf
	cam.FieldOfView = st.cam.fov
end

-- position à l'écran (fractions de l'écran) d'un point du monde ; nil si derrière la caméra
function Sc.projeter(st, pos)
	local cam = workspace.CurrentCamera
	if not cam or not pos then return nil end
	local v, devant = cam:WorldToViewportPoint(pos)
	if not devant then return nil end
	local vs = cam.ViewportSize
	if vs.X < 2 or vs.Y < 2 then return nil end
	return Vector2.new(v.X / vs.X, v.Y / vs.Y)
end

---------------------------------------------------------------------------
-- LE DÉROULÉ, VU D'ICI (appelé par Ouverture, en temps de scène)
---------------------------------------------------------------------------
-- le projecteur s'allume (« clonk »)
function Sc.allumer(st)
	-- (v2) OPEN ALL : 5 caisses claires sous un projecteur large, plus doux (elles finissaient toutes blanches)
	-- (2026-12-23) la première caisse est en ivoire : même douceur, sinon elle devient un bloc blanc sans détail
	-- (v6, 2026-12-30) mesuré image arrêtée : au-delà, l'or de la caisse devient jaune fluo et son bois rose
	st.douche.Brightness = st.n > 1 and 0.45 or (st.ivoire and 0.25 or 0.6)
	-- (v6) plus de cône de lumière : presque invisible, et ses bords nets apparaissaient d'un coup le temps d'une image
	st.allume = true
end

-- la caisse tombe (retard en s de scène)
function Sc.chuter(st, slot, retard)
	slot.tChute = st.t + (retard or 0)
end

-- une secousse (toutes les caisses posées) ; force 0..1 ; lumière NEUTRE (la couleur de la caisse, jamais la rareté)
function Sc.secouer(st, force)
	for _, slot in ipairs(st.slots) do
		if slot.pose and not slot.tPop then
			slot.choc = { t = st.t + math.random() * 0.04, f = 0.03 + 0.05 * force }
			slot.Ibase = math.max(slot.Ibase, 0.2 + 0.3 * force)
			slot.I = math.max(slot.I, 0.55 + 0.5 * force)
			if slot.d3 then Caisse.neons(slot.d3, st.fx.neons:Lerp(BLANC, 0.25 + 0.35 * force), "fente") end
		end
	end
	Sc.secousseEcran(st, (st.n > 1 and 0.12 or 0.16) + 0.14 * force)
end

-- (v6, 2026-12-30) LA MONTÉE : un coup, et la caisse passe à la couleur de cette rareté (r). On part de la rareté la plus
-- basse de la caisse et on s'arrête à la vraie : ce qu'on voit n'est JAMAIS mieux que ce qui sort. k = marches déjà montées.
function Sc.palier(st, slot, r, k, gros)
	if slot.tPop then return end
	slot.palier = true
	slot.couleur = Out.lumiere(r)
	slot.choc = { t = st.t, f = 0.045 + 0.012 * k }
	slot.Ibase = 0.3 + 0.08 * k
	slot.I = 0.9 + 0.15 * k
	if slot.d3 then Caisse.neons(slot.d3, slot.couleur:Lerp(NOIR, (r.rang <= 1 and 0.3 or 0) + (st.n > 1 and 0.2 or 0))) end
	Fx.palier(st, slot, Sc.posCaisse(slot), slot.couleur, k, gros)
end

-- un coup de caméra : elle se rapproche d'un coup, puis revient (force 0..1)
function Sc.coupZoom(st, force)
	st.cam.fov = math.max(st.cam.fov - 5 * force, GEO.FOV - 9)
end

-- la serrure cède : la VRAIE couleur de la rareté envahit la caisse (toujours la bonne)
function Sc.declic(st, slot, r, fort)
	slot.r = r
	slot.degrade = r.degrade ~= nil
	slot.couleur = Out.lumiere(r)
	slot.declique = true
	slot.I = 1.25
	slot.Ibase = 0.75
	-- (v2) néons de la caisse à la couleur de la rareté, un peu assombris (le gris clair de COMMON brûlait en blanc)
	local cn = slot.couleur:Lerp(NOIR, ((r.rang or 1) <= 1 and 0.3 or 0) + (st.n > 1 and 0.2 or 0))
	if slot.d3 then Caisse.neons(slot.d3, slot.degrade and Out.couleurDegrade(st.t, r) or cn) end
	slot.gerbe.Color = sequenceCouleurs(couleursDe(r))
	slot.fuite.Color = slot.gerbe.Color
	slot.gerbe:Emit(fort and 12 or 6)
	-- rayons qui fuient de la caisse (la grande : plus la rareté est haute, plus il y en a)
	local nb = fort and math.clamp((r.rang - 2) * 2, 0, 10) or 0
	slot.rayons = {}
	for i = 1, nb do
		local a1 = attache(st, slot.x)
		local b = faisceau(st, slot.aJail, a1, { Width0 = 0.5, Width1 = 2.6, Color = csq(slot.couleur), Transparency = nsq(0, 0.25, 1, 1), Enabled = true })
		local az = (i / nb) * math.pi * 2 + math.random() * 0.4
		local el = math.rad(30 + math.random() * 45)
		table.insert(slot.rayons, { a = a1, b = b, dir = Vector3.new(math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)) })
	end
	if fort then
		Fx.aspirer(st, Sc.posCaisse(slot), slot.couleur, r.rang) -- (v6) la lumière est aspirée dedans
		Sc.fond(st, slot.couleur, 0.45 + 0.06 * r.rang, 0)
		Sc.etoile(st, Sc.posCaisse(slot), slot.couleur:Lerp(BLANC, 0.4), 3.2, 0.5)
	end
end

-- la caisse se retient : elle tremble de plus en plus, sa lumière monte (force 0..1, sur « duree » s de scène)
function Sc.tenir(st, slot, force, duree)
	slot.tenue = { t0 = st.t, duree = math.max(0.05, duree), force = force }
end

-- position du cœur de la caisse (monde)
function Sc.posCaisse(slot)
	local d3 = slot.d3
	if d3 and d3.glob then return d3.glob * d3.jaillissement end
	return slot.x + Vector3.new(0, 1.5, 0)
end

-- p = { eclats, confettis, onde, pilier, couleurs, trauma, flash } : le couvercle saute
function Sc.ouvrir(st, slot, p)
	slot.tPop = st.t
	slot.tenue = nil
	slot.vibre = 0
	slot.I = 2.4
	slot.Ibase = 0.4 -- (v2 : 0.9 éclairait l'objet par en dessous, couleur de la rareté, et le brûlait)
	local pos = Sc.posCaisse(slot)
	local couleurs = p.couleurs or { slot.couleur or BLANC }
	if p.rang then Fx.exploser(st, slot, pos, couleurs, p.rang, p.gros) else Fx.aspirerFin(st) end -- (v6)
	if p.gros and p.rang then st.cam.fov = GEO.FOV + 4 + 1.6 * p.rang end -- (la caméra recule d'un coup, puis revient)
	slot.gerbe:Emit(p.eclats or 20)
	slot.fuite.Rate = 0
	if (p.confettis or 0) > 0 then Sc.confettis(st, pos + Vector3.new(0, 0.6, 0), p.confettis, couleurs, p.forceConfettis or 1) end
	if p.onde then
		Sc.onde(st, pos, (slot.couleur or BLANC):Lerp(BLANC, 0.3), p.onde, 0.55)
		if p.onde > 14 then
			task.delay(0.1, function()
				if not st.fini then Sc.onde(st, pos, slot.couleur or BLANC, p.onde * 1.6, 0.75) end
			end)
		end
	end
	if p.trauma then Sc.secousseEcran(st, p.trauma) end
	if p.flash then Sc.flash(st, slot.couleur, p.flash) end
	-- étoiles aux points d'éclat de la caisse (marqueurs Marqueur_Eclat_*)
	local d3 = slot.d3
	if d3 and d3.glob and p.etoiles ~= false then
		for i, e in ipairs(d3.eclats or {}) do
			if i > 5 then break end
			local w = (e.couvercle and d3.globC or d3.glob) * e.pos
			task.delay(0.03 * i, function()
				if not st.fini then Sc.etoile(st, w, (i % 2 == 0) and BLANC or couleurs[1], 2.2, 0.5) end
			end)
		end
	end
	-- pilier de lumière jusqu'au plafond
	if p.pilier then
		local a1 = attache(st, pos + Vector3.new(0, 30, 0))
		slot.pilier = faisceau(st, slot.aJail, a1, { Width0 = 5, Width1 = 9, Color = csq(slot.couleur or BLANC), Transparency = NumberSequence.new(0.1) })
		slot.tPilier = st.t
	end
	slot.tRayons = st.t
end

-- l'objet jaillit de la caisse et monte à « vers » en tournant (tours = nombre de tours)
function Sc.jaillir(st, slot, vers, duree, tours)
	local obj = slot.obj
	if not obj then return end
	obj.mode = "vol"
	obj.de = Sc.posCaisse(slot) + Vector3.new(0, 0.3, 0)
	obj.vers = vers
	obj.t0 = st.t
	obj.duree = duree or 0.75
	obj.a0 = 0
	obj.tours = tours or 2
	obj.saut = true
end

-- l'objet glisse jusqu'à « vers » (rangé au-dessus de sa caisse, récapitulatif)
function Sc.deplacer(st, slot, vers, duree)
	local obj = slot.obj
	if not obj or obj.mode == "cache" then return end
	obj.mode = "vol"
	obj.de = obj.pos or vers
	obj.vers = vers
	obj.t0 = st.t
	obj.duree = duree or 0.5
	obj.a0 = obj.angle or 0
	obj.tours = 0
	obj.saut = false
end

-- (OUVERTURE v2) l'objet se présente (slot) ou le récapitulatif d'OPEN ALL (slot = nil) : les lumières passent en
-- douceur au réglage « studio » (LUM_PRES : les matières se lisent, le blanc ne brûle plus), la clé vise l'objet ;
-- la caisse ouverte, vide, s'en va en étincelles POOF s plus tard (rien derrière l'objet ni derrière les textes)
function Sc.presenter(st, slot)
	if st.fini then return end
	st.presente = { slot = slot, t0 = st.t, cle = st.cle.Brightness, douche = st.douche.Brightness,
		contreDe = st.contre.Parent.Position }
	local q = slot and slot.pres or Vector3.new(ORIGINE.X, ORIGINE.Y + GEO.HAUT_SOCLE + 2.2, ORIGINE.Z)
	st.cle.Parent.CFrame = CFrame.lookAt(q + Vector3.new(-7, 6, 11), q)
	if slot and not slot.parti then slot.tPoof = st.t + GEO.POOF end
end

-- la caisse disparaît dans une gerbe d'étincelles (récapitulatif d'OPEN ALL ; une caisse : après le saut)
function Sc.poof(st, slot)
	if slot.parti then return end
	slot.parti = true
	slot.tPoof = nil
	slot.gerbe:Emit(14)
	slot.poussiere:Emit(8)
	if slot.d3 and st.n == 1 then
		local pos = Sc.posCaisse(slot)
		Sc.etoile(st, pos + Vector3.new(0, 0.4, 0.6), (slot.couleur or BLANC):Lerp(BLANC, 0.5), 2.4, 0.4)
		Sc.onde(st, pos, slot.couleur or BLANC, 7, 0.45)
	end
	if slot.d3 then slot.d3.modele.Parent = nil end
	if st.n == 1 then -- (v6) le socle vide passait derrière les textes et les boutons
		for _, p in ipairs(slot.socle) do TweenService:Create(p, TweenInfo.new(0.35), { Transparency = 1 }):Play() end
		for _, c in ipairs(slot.cercles) do c.cadre.BackgroundTransparency = 1 end
	end
	slot.lueur.Brightness = 0
	for _, r in ipairs(slot.rayons or {}) do r.b.Enabled = false end
end

-- LIMITED : le fond et le contre-jour défilent rouge / or / vert, il neige
function Sc.limited(st, actif, r)
	st.limited = actif and (r or C.RARETE.LIMITED) or false
	st.neige.Rate = actif and 40 or (st.fx.neige and 14 or 0)
end

---------------------------------------------------------------------------
-- UNE IMAGE
---------------------------------------------------------------------------
local function majCaisse(st, slot, dt)
	if slot.tPoof and st.t >= slot.tPoof then Sc.poof(st, slot) end
	local d3 = slot.d3
	local t = st.t
	-- chute
	local off = 40
	if slot.tChute then
		local s = t - slot.tChute
		if s >= 0 then
			local k = math.clamp(s / GEO.CHUTE, 0, 1)
			off = GEO.HAUT_CHUTE * (1 - k * k)
			if k >= 1 and not slot.pose then
				slot.pose = true
				slot.choc = { t = t, f = 0.05 }
				slot.poussiere:Emit(st.n > 1 and 6 or 10)
				Sc.secousseEcran(st, st.n > 1 and 0.12 or 0.2)
				slot.Ibase = 0.12
			end
		end
	end
	-- secousse, tremblement de la tenue
	local w, saut = 0, 0
	if slot.choc then
		local s = t - slot.choc.t
		if s >= 0 then
			w = slot.choc.f * math.sin(s * 40) * math.exp(-s * 6.5)
			if s < 0.2 then saut = math.sin(s / 0.2 * math.pi) * slot.choc.f * 6 end
		end
	end
	local te = slot.tenue
	if te then
		local k = math.clamp((t - te.t0) / te.duree, 0, 1)
		slot.vibre = 0.004 + te.force * 0.03 * k ^ 1.5
		slot.Ibase = 0.75 + 0.8 * k * te.force
		slot.fuite.Rate = (8 + 70 * k * te.force)
		if te.force > 0.6 then Sc.secousseEcran(st, math.min(0.3, st.trauma + dt * 0.5 * k * te.force)) end
	end
	if slot.vibre > 0 then w += (math.random() * 2 - 1) * slot.vibre end
	-- lumière de la fente / de l'intérieur
	slot.I = math.max(slot.Ibase, slot.I * math.exp(-dt * 3.2))
	local coul = slot.couleur or st.fx.neons
	if slot.degrade and slot.r then
		coul = Out.couleurDegrade(t, slot.r)
		if d3 and not slot.parti then Caisse.neons(d3, coul) end
	end
	slot.lueur.Color = coul
	local kL = (st.n > 1 and 0.1) or (st.ivoire and 0.08) or 0.14 -- (v6 : 0.5 et 1 brûlaient la caisse en jaune) (v2) OPEN ALL : 5 lueurs côte à côte, chacune plus douce
	slot.lueur.Brightness = slot.parti and 0 or (slot.I * (slot.declique and 3.2 or 2.2) * kL * (0.9 + 0.1 * math.sin(t * 23)))
	-- pilier de lumière : il s'efface en 1,4 s, MÊME caisse partie (v2 : sinon il restait figé à l'écran)
	if slot.pilier then
		local k = math.clamp((t - slot.tPilier) / 1.4, 0, 1)
		slot.pilier.Width0 = 5 + 4 * k
		slot.pilier.Width1 = 9 + 6 * k
		slot.pilier.Transparency = NumberSequence.new(0.1 + 0.9 * k)
		if slot.degrade then slot.pilier.Color = csq(coul) end
		if k >= 1 then
			slot.pilier:Destroy()
			slot.pilier = nil
		end
	end
	if not d3 or slot.parti then return end
	-- pose de la caisse (le couvercle claque pendant les secousses, s'ouvre au saut)
	local ang
	if slot.tPop then
		ang = math.rad(106) * Out.outBack(math.clamp((t - slot.tPop) / 0.34, 0, 1))
	else
		ang = math.abs(w) * 0.9
	end
	local q = slot.q
	q.w, q.saut, q.ang = w, saut, ang
	q.racine = CFrame.new(0, off, 0) * slot.racine0
	q.sP = slot.tPop and (t - slot.tPop) or nil
	q.sS = (st.tSecousses and t >= st.tSecousses) and (t - st.tSecousses) or nil
	q.instants = st.instantsSecousses
	if st.tSecousses and t >= st.tSecousses then q.tauGel = q.tauGel or q.tau end
	q.tau = (q.tau or 0) + dt * ((st.tSecousses and t >= st.tSecousses and not slot.tPop) and 2.2 or 1)
	Caisse.poser(d3, q)
	placerAttache(st, slot.aJail, Sc.posCaisse(slot))
	-- rayons qui fuient (tenue : ils grandissent ; au saut : ils jaillissent loin et s'effacent)
	if slot.rayons and #slot.rayons > 0 then
		local src = Sc.posCaisse(slot)
		local L, tr
		if slot.tRayons then
			local k = math.clamp((t - slot.tRayons) / 0.8, 0, 1)
			L, tr = 4 + 14 * outCubic(k), 0.2 + 0.8 * k
			if k >= 1 then
				for _, r in ipairs(slot.rayons) do r.b:Destroy() end
				slot.rayons = {}
			end
		else
			L, tr = 1.2 + 3.2 * math.clamp(slot.I - 0.6, 0, 1.2), 0.3
		end
		local rot = CFrame.Angles(0, t * 0.5, 0)
		for _, r in ipairs(slot.rayons) do
			placerAttache(st, r.a, src + rot:VectorToWorldSpace(r.dir) * L)
			r.b.Transparency = nsq(0, tr, 1, 1)
			if slot.degrade then r.b.Color = csq(coul) end
		end
	end
end

local function majObjet(st, slot)
	local obj = slot.obj
	if not obj or obj.mode == "cache" then return end
	local t = st.t
	local p
	if obj.mode == "vol" then
		local k = math.clamp((t - obj.t0) / obj.duree, 0, 1)
		local e = obj.saut and Out.outBack(k) or inOut(k)
		p = obj.de:Lerp(obj.vers, e)
		obj.angle = obj.a0 + 360 * obj.tours * outCubic(k)
		if k >= 1 then
			obj.mode = "flotte"
			obj.tFlotte = t
			obj.base = obj.vers
			obj.aBase = obj.angle % 360
			if obj.aBase > 180 then obj.aBase -= 360 end
		end
	else
		local s = t - (obj.tFlotte or t)
		local amort = math.min(1, s / 0.6)
		p = obj.base + Vector3.new(0, math.sin(s * 1.7) * 0.12 * amort, 0)
		obj.angle = obj.aBase * (1 - amort) + obj.osc * math.sin(s * 0.9) * amort
	end
	obj.pos = p
	Sc.poserObjet(st, slot, p, obj.angle)
end

local function majFond(st, dtr)
	local F = st.fond
	-- le centre du halo : là où le rayon caméra -> objet regardé touche le fond
	local cam = workspace.CurrentCamera
	local slot = st.focus
	local cible = slot and ((slot.obj and slot.obj.pos and slot.obj.mode ~= "cache") and slot.obj.pos or Sc.posCaisse(slot))
		or (ORIGINE + Vector3.new(0, 3, 0))
	if cam then
		local o = cam.CFrame.Position
		local dz = cible.Z - o.Z
		if math.abs(dz) > 0.01 then
			local k = (ORIGINE.Z + GEO.FOND_Z + 0.5 - o.Z) / dz
			if k > 0 then
				local P = o + (cible - o) * k
				local ctr = F.part.Position
				F.centre.Position = UDim2.fromScale(0.5 + (P.X - ctr.X) / F.part.Size.X, 0.5 - (P.Y - ctr.Y) / F.part.Size.Y)
			end
		end
	end
	F.angle = (F.angle + dtr * 9) % 360
	F.cadreRayons.Rotation = F.angle
	if st.limited then
		local c = Out.couleurDegrade(st.tr * 0.6, st.limited)
		F.couleur = c
		F.aPeindre = true
	end
	if F.aPeindre then
		F.aPeindre = false
		peindreFond(st, F.couleur)
	end
end

local function majPost(st, dtr)
	st.flash *= math.exp(-dtr * 4.2)
	if st.flash < 0.003 then st.flash = 0 end
	st.sombre += (st.sombreCible - st.sombre) * (1 - math.exp(-dtr * 3))
	st.trauma = math.max(0, st.trauma - dtr * 1.5)
	local f, s = st.flash, st.sombre
	st.cc.Brightness = f * 0.32 - s * 0.14
	st.cc.Contrast = 0.08 + s * 0.16
	st.cc.Saturation = 0.08 + f * 0.25
	st.cc.TintColor = BLANC:Lerp(st.flashCouleur, math.min(0.5, f * 0.55))
	-- (OUVERTURE v2) une fois l'objet présenté (Sc.presenter), tout glisse en 0,6 s vers le réglage « studio »
	local pr = st.presente
	local kP = pr and outCubic(math.clamp((st.t - pr.t0) / 0.6, 0, 1)) or 0
	local LP = GEO.LUM_PRES
	local b0, s0 = 0.22, 1.1 -- (v6 : 0.35 / 0.95)
	if st.n > 1 then b0, s0 = 0.12, 1.15 end -- (v2) OPEN ALL : moins de halo sur la rangée
	if st.ivoire then b0, s0 = 0.18, 1.1 end -- (2026-12-23) caisse en ivoire : même chose
	st.bloom.Intensity = (b0 + st.bloomBonus) * (1 - kP) + LP.bloom * kP + f * 1.1
	st.bloom.Threshold = s0 * (1 - kP) + LP.seuil * kP - f * 0.25
	-- lumières de la salle
	local P = st.focus and st.focus.x or ORIGINE
	local posContre = P + Vector3.new(0, 5, -5)
	if pr then
		local q = pr.slot and pr.slot.pres or Vector3.new(ORIGINE.X, ORIGINE.Y + GEO.HAUT_SOCLE + 2.2, ORIGINE.Z)
		posContre = pr.contreDe:Lerp(q + Vector3.new(0, 1.8, -3.4), kP)
		st.cle.Brightness = pr.cle + (LP.cle - pr.cle) * kP
		st.douche.Brightness = pr.douche + (LP.douche - pr.douche) * kP
	end
	st.contre.Parent.CFrame = CFrame.new(posContre)
	local contre0 = 1.1 + (st.focus and st.focus.declique and 1.6 or 0)
	st.contre.Brightness = contre0 * (1 - kP) + LP.contre * kP + f * 3 * (1 - 0.6 * kP)
	for _, slot in ipairs(st.slots) do
		local coul = slot.couleur or st.fx.neons
		if slot.degrade and slot.r then coul = Out.couleurDegrade(st.t, slot.r) end
		if slot.coulLed ~= coul then
			slot.coulLed = coul
			slot.led.Color = (slot.declique or slot.palier) and coul or LED_CHAUD:Lerp(coul, 0.35)
			for _, c in ipairs(slot.cercles) do c.cadre.BackgroundColor3 = coul end
		end
	end
end

-- dt = temps de scène (accéléré / ralenti), dtr = temps réel
function Sc.etape(st, dt, dtr)
	if st.fini then return end
	st.t += dt
	st.tr += dtr
	for _, slot in ipairs(st.slots) do
		majCaisse(st, slot, dt)
		majObjet(st, slot)
	end
	majConfettis(st, dt)
	majOndes(st)
	Fx.etape(st, dt, dtr)
	majPost(st, dtr)
	Sc.appliquerCamera(st, dtr)
	majFond(st, dtr)
end

Sc.GEO = GEO
Sc.LED_GLACE, Sc.CHAMPAGNE, Sc.OR = LED_GLACE, CHAMPAGNE, OR

return Sc
