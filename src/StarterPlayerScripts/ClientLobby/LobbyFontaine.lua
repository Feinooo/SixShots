--[[
	SIX SHOTS — LOBBY v5 : LA FONTAINE QUI VIT (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-13, agent FONTAINE
	« La Source des six coups » : mur d'eau, bassin à débordement, couronne de 6 jets qui sort d'un médaillon en barillet.
	Le modèle (FBX de blender/lobby/v5_fontaine/) n'a que l'architecture ; ICI on fait vivre l'eau, chez ce joueur
	seulement, avec les outils de Roblox, d'après les marqueurs Marqueur_Fontaine_* (et rien d'autre) :
	  - surface du bassin et de la rigole : Parts transparentes à 2 couches de Texture d'ondes qui défilent + reflet ;
	  - caustiques qui dansent au fond du bassin (Texture qui défile sous la surface) ;
	  - lame du mur d'eau et nappe du débordement : Parts transparentes, Textures de filets qui défilent vers le bas ;
	  - 6 jets laminaires : Beam (face à la caméra) à texture qui défile, arcs de Bézier = paraboles exactes ;
	    toutes les ~14 s une SALVE : les jets se coupent, puis repartent un par un dans l'ordre du barillet (la chambre
	    s'allume, l'eau part, gerbe à l'arrivée), puis bouquet des six (plus haut, brume, éclat de lumière) ;
	  - particules : écume et brume au pied de la lame, gouttes qui brillent dans la lame, gerbes des jets, écume de la
	    rigole, éclaboussures sous les pieds de qui marche dans le bassin (et « plouf » quand on y saute) ;
	  - 4 lumières qui ondulent doucement (celles posées par l'installeur dans les marqueurs, sinon les nôtres) ;
	  - son d'eau doux en boucle placé dans le monde (AudioPlayer -> AudioEmitter, entendu par notre AudioListener sur
	    la caméra ; secours : Sound 3D).
	Tout s'arrête en match (attribut joueur EnArene) et reprend au retour. Léger au doigt (moins de particules).
	Interface (docs/lobby_v5/INTERFACES.md §5) : M.demarrer(lobby, outils), M.arreter().
	À REMPLIR PAR LE PILOTE après envoi : IMAGES (7 images faites maison) et SONS.eau (son fait maison ou sous licence).
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local UserInputService = game:GetService("UserInputService")
local SoundService = game:GetService("SoundService")

local M = {}

-- images faites maison (blender/lobby/v5_fontaine/textures/*.png, type Image) : « rbxassetid://<id> »
local IMAGES = {
	ondes = "rbxassetid://76409803382275",       -- eau_ondes.png
	caustiques = "rbxassetid://74933504361349",  -- eau_caustiques.png
	lame = "rbxassetid://105784939415686",        -- eau_lame.png
	jet = "rbxassetid://109096178459833",         -- eau_jet.png
	goutte = "rbxassetid://76375155087684",      -- goutte.png
	ecume = "rbxassetid://125320960969095",       -- ecume.png
	brume = "rbxassetid://81515222917728",       -- brume.png
}
-- son d'eau en boucle (blender/lobby/v5_fontaine/son/fontaine_eau.wav, fait maison) ; l'attribut « SonId » du
-- marqueur Marqueur_Fontaine_Son passe devant s'il est rempli
local SONS = { eau = "rbxassetid://73228481779035" } -- fontaine_eau.wav (INSTALLATION 2026-12-18)

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local COULEUR_EAU = Color3.fromRGB(64, 170, 225)
local TRANSPARENCE_EAU = 0.45
local REFLET_EAU = 0.12
local SENS_CHUTE = -1         -- (INSTALLATION 2026-12-18, vérifié en jeu) OffsetStudsV qui augmente fait MONTER la texture d'une face Front : -1 = l'eau descend
local VOLUME = 0.10           -- multiplié par le volume des effets du joueur (0.55 -> 0.22 -> 0.10 le 2026-12-19 : cascade trop forte, demande du user)
local GROUPE_AUDIO = "FontaineLobby"
local PERIODE_SALVE = 14      -- secondes entre deux salves
local DISTANCE_MAX = 170      -- au-delà (caméra), plus rien ne bouge
local NOM_DOSSIER = "LobbyFontaineClient"
-- tailles des marqueurs (fontaine_donnees.json) : servent si l'attribut « Taille » manque (un marqueur importé du FBX
-- est un cube posé de biais : sa Size ne dit rien)
local TAILLES = {
	Marqueur_Fontaine_Eau = Vector3.new(15, 0.05, 7.7),
	Marqueur_Fontaine_Rigole = Vector3.new(15, 0.05, 1),
	Marqueur_Fontaine_Lame = Vector3.new(7.2, 13.42, 0.05),
	Marqueur_Fontaine_Debord = Vector3.new(15, 0.79, 0.05),
	Marqueur_Fontaine_Couronne = Vector3.new(6.6, 0.1, 6.6),
}

-- couches de textures : image, face, tuile (studs U, V), vitesse (studs/s U, V), transparence, couleur
local COUCHES = {
	surface = {
		{ image = "ondes", face = Enum.NormalId.Top, tuile = Vector2.new(7, 7), vitesse = Vector2.new(0.35, 0.22), transparence = 0.25, couleur = Color3.fromRGB(235, 250, 255) },
		{ image = "ondes", face = Enum.NormalId.Top, tuile = Vector2.new(11, 11), vitesse = Vector2.new(-0.24, 0.3), transparence = 0.5, couleur = Color3.fromRGB(210, 240, 255) },
	},
	fond = {
		{ image = "caustiques", face = Enum.NormalId.Top, tuile = Vector2.new(5.5, 5.5), vitesse = Vector2.new(0.18, 0.1), transparence = 0.3, couleur = Color3.fromRGB(225, 248, 255) },
		{ image = "caustiques", face = Enum.NormalId.Top, tuile = Vector2.new(8.5, 8.5), vitesse = Vector2.new(-0.12, 0.16), transparence = 0.6, couleur = Color3.fromRGB(200, 238, 255) },
	},
	lame = {
		{ image = "lame", face = Enum.NormalId.Front, tuile = Vector2.new(3, 6), vitesse = Vector2.new(0, 7), transparence = 0.1, couleur = Color3.fromRGB(240, 250, 255) },
		{ image = "lame", face = Enum.NormalId.Front, tuile = Vector2.new(2.2, 4.4), vitesse = Vector2.new(0, 9.5), transparence = 0.35, couleur = Color3.fromRGB(215, 240, 255) },
	},
	debord = {
		{ image = "lame", face = Enum.NormalId.Front, tuile = Vector2.new(2.5, 1.6), vitesse = Vector2.new(0, 2.2), transparence = 0.15, couleur = Color3.fromRGB(235, 250, 255) },
	},
	rigole = {
		{ image = "ondes", face = Enum.NormalId.Top, tuile = Vector2.new(4, 4), vitesse = Vector2.new(0.6, 0.1), transparence = 0.35, couleur = Color3.fromRGB(230, 248, 255) },
	},
}

-- jets (Beam)
local JET = {
	largeur0 = 0.26, largeur1 = 0.19, couleur = Color3.fromRGB(200, 240, 255), emission = 0.4, influence = 0.45, -- (2026-12-23) moins brillants (0.6 / 0.3 / 1.3 avant)
	brillance = 0.95, longueurTexture = 3, vitesseTexture = 1.2,
	halo = { largeur0 = 0.55, largeur1 = 0.42, transparence = 0.86 },
	dureeVol = 0.42,      -- temps pour que l'eau aille de la buse au point de chute (tir)
}
local CHAMBRE = { calme = Color3.fromRGB(66, 134, 162), eclat = Color3.fromRGB(170, 205, 220) } -- (2026-12-23) assombries

---------------------------------------------------------------------------
-- ÉTAT
---------------------------------------------------------------------------
local joueur = Players.LocalPlayer
local E = nil -- tout l'état d'une fontaine démarrée (nil = arrêtée)

local function nouvelleInstance(classe)
	local ok, o = pcall(Instance.new, classe)
	return ok and o or nil
end

local function lireVecteur(v)
	if typeof(v) == "Vector3" then return v end
	if type(v) ~= "string" then return nil end
	local n = {}
	for morceau in string.gmatch((string.gsub(v, "[%[%]%(%){}]", " ")), "[^,;%s]+") do
		local x = tonumber(morceau)
		if x then table.insert(n, x) end
	end
	if #n == 3 then return Vector3.new(n[1], n[2], n[3]) end
	return nil
end

local function lireCouleur(v, defaut)
	local c = lireVecteur(v)
	if c then return Color3.fromRGB(c.X, c.Y, c.Z) end
	return defaut
end

local function attr(mk, nom, defaut)
	local v = mk and mk:GetAttribute(nom)
	if v == nil then return defaut end
	if type(defaut) == "number" then return tonumber(v) or defaut end
	return v
end

-- repère d'un marqueur : CFrame tourné vers la place (LookVector), taille (X = le long du mur, Y = haut, Z = épaisseur)
local function repere(mk)
	local pos = mk.Position
	local regard = lireVecteur(mk:GetAttribute("Regard")) or (E and E.regard) or mk.CFrame.LookVector
	regard = Vector3.new(regard.X, 0, regard.Z)
	if regard.Magnitude < 1e-3 then regard = Vector3.new(0, 0, -1) end
	local cf = CFrame.lookAt(pos, pos + regard.Unit)
	local taille = lireVecteur(mk:GetAttribute("Taille")) or TAILLES[mk.Name] or mk.Size
	return cf, taille
end

-- regard de secours (vers la place) si les marqueurs n'ont pas l'attribut « Regard » : de la lame d'eau (contre le
-- mur) vers le barillet (au milieu du bassin), ou du son vers la surface de l'eau
local function regardDeSecours(lobby)
	local paires = { { "Marqueur_Fontaine_Lame", "Marqueur_Fontaine_Couronne" }, { "Marqueur_Fontaine_Son", "Marqueur_Fontaine_Eau" } }
	for _, p in ipairs(paires) do
		local a, b = lobby:FindFirstChild(p[1], true), lobby:FindFirstChild(p[2], true)
		if a and b and a:IsA("BasePart") and b:IsA("BasePart") then
			local d = b.Position - a.Position
			d = Vector3.new(d.X, 0, d.Z)
			if d.Magnitude > 0.5 then return d.Unit end
		end
	end
	return nil
end

-- point du repère « pan » (u = vers la droite vu de la place, w = vers la place, z = haut) autour d'un repère cf
local function pointPan(cf, du, dw, dz)
	return cf.Position - cf.RightVector * du + cf.LookVector * dw + cf.UpVector * dz
end

local function connecter(signal, f)
	local c = signal:Connect(f)
	table.insert(E.connexions, c)
	return c
end

local function nouvellePart(nom, taille, cf, props)
	local p = Instance.new("Part")
	p.Name = nom
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cf
	p.Transparency = 1
	for k, v in pairs(props or {}) do p[k] = v end
	p.Parent = E.dossier
	return p
end

local function auDoigt()
	local ok, doigt = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end)
	return ok and doigt == true
end

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and tonumber(t.volEffets) then return tonumber(t.volEffets) end
	end
	return 0.8
end

---------------------------------------------------------------------------
-- TEXTURES QUI DÉFILENT
---------------------------------------------------------------------------
local function poserCouches(part, couches)
	for _, c in ipairs(couches) do
		local id = IMAGES[c.image]
		if type(id) == "string" and id ~= "" then
			local t = Instance.new("Texture")
			t.Texture = id
			t.Face = c.face
			t.StudsPerTileU, t.StudsPerTileV = c.tuile.X, c.tuile.Y
			t.Transparency = c.transparence
			t.Color3 = c.couleur
			t.Parent = part
			table.insert(E.textures, { t = t, v = c.vitesse, tuile = c.tuile, u = math.random() * c.tuile.X, w = math.random() * c.tuile.Y })
		end
	end
end

local function avancerTextures(dt)
	for _, x in ipairs(E.textures) do
		x.u = (x.u + x.v.X * dt) % x.tuile.X
		x.w = (x.w + x.v.Y * dt * SENS_CHUTE) % x.tuile.Y
		x.t.OffsetStudsU = x.u
		x.t.OffsetStudsV = x.w
	end
end

---------------------------------------------------------------------------
-- PARTICULES
---------------------------------------------------------------------------
local function seq(points)
	local k = {}
	for _, p in ipairs(points) do table.insert(k, NumberSequenceKeypoint.new(p[1], p[2])) end
	return NumberSequence.new(k)
end

local function emetteur(parent, def)
	local e = Instance.new("ParticleEmitter")
	e.Name = def.nom
	if IMAGES[def.image] and IMAGES[def.image] ~= "" then e.Texture = IMAGES[def.image] end
	e.Rate = def.rate or 0
	e.Lifetime = NumberRange.new(def.vie[1], def.vie[2])
	e.Speed = NumberRange.new(def.vitesse[1], def.vitesse[2])
	e.SpreadAngle = def.ecart or Vector2.new(0, 0)
	e.EmissionDirection = def.direction or Enum.NormalId.Top
	e.Acceleration = def.acceleration or Vector3.zero
	e.Drag = def.frein or 0
	e.Size = def.taille
	e.Transparency = def.transparence
	e.Color = ColorSequence.new(def.couleur or Color3.new(1, 1, 1))
	e.LightEmission = def.emission or 0
	e.LightInfluence = def.influence or 1
	e.Rotation = NumberRange.new(0, 360)
	local rot = def.rotation or 0
	e.RotSpeed = NumberRange.new(-rot, rot)
	e.Orientation = Enum.ParticleOrientation.FacingCamera
	e.Parent = parent
	table.insert(E.emetteurs, { e = e, rate = e.Rate })
	return e
end

---------------------------------------------------------------------------
-- JETS (Beam)
---------------------------------------------------------------------------
local SEQ_PLEIN = seq({ { 0, 0.15 }, { 0.85, 0.1 }, { 1, 0.45 } })
local SEQ_RIEN = NumberSequence.new(1)

-- visible entre g (queue) et f (tête), en fraction de la longueur ; la tête est plus dense
local function seqVisible(g, f)
	if f - g < 0.02 then return SEQ_RIEN end
	if g <= 0.001 and f >= 0.999 then return SEQ_PLEIN end
	local pts = {}
	local function ajouter(t, v)
		t = math.clamp(t, 0, 1)
		local n = #pts
		if n > 0 and t <= pts[n].Time + 0.002 then
			-- trop près du point d'avant : ignoré, sauf la fin (temps 1) qui remplace le dernier point
			if t >= 1 then pts[n] = NumberSequenceKeypoint.new(1, v) end
			return
		end
		table.insert(pts, NumberSequenceKeypoint.new(t, v))
	end
	if g > 0.001 then
		ajouter(0, 1)
		ajouter(g, 1)
		ajouter(g + 0.015, 0.2) -- la queue de l'eau qui part
	else
		ajouter(0, 0.15)
	end
	if f < 0.999 then
		ajouter(f - 0.02, 0) -- la tête de l'eau, plus dense
		ajouter(f, 1)
		ajouter(1, 1)
	else
		ajouter(0.85, 0.1)
		ajouter(1, 0.45)
	end
	if #pts < 2 or pts[1].Time ~= 0 or pts[#pts].Time ~= 1 then return SEQ_RIEN end
	local ok, s = pcall(NumberSequence.new, pts)
	return ok and s or SEQ_PLEIN
end

-- pose les attachements d'un jet pour une flèche h (parabole exacte en Bézier cubique)
local function poserJet(j, h)
	local p0, p3, haut = j.p0, j.p3, E.haut
	local d = p3 - p0
	local p1 = p0 + d / 3 + haut * (4 * h / 3)
	local p2 = p3 - d / 3 + haut * (4 * h / 3)
	local x0, x1 = p1 - p0, p3 - p2
	local cote = haut:Cross(d)
	cote = cote.Magnitude > 1e-4 and cote.Unit or Vector3.xAxis
	local u0, u1 = x0.Unit, x1.Unit
	j.a0.WorldCFrame = CFrame.fromMatrix(p0, u0, cote:Cross(u0))
	j.a1.WorldCFrame = CFrame.fromMatrix(p3, u1, cote:Cross(u1))
	for _, b in ipairs(j.beams) do
		b.CurveSize0 = x0.Magnitude
		b.CurveSize1 = x1.Magnitude
	end
	j.h = h
end

local function montrerJet(j, g, f)
	if j.g == g and j.f == f then return end
	j.g, j.f = g, f
	local s = seqVisible(g, f)
	j.beams[1].Transparency = s
	if j.beams[2] then
		-- le halo suit le jet, beaucoup plus léger
		if s == SEQ_PLEIN then
			j.beams[2].Transparency = NumberSequence.new(JET.halo.transparence)
		elseif s == SEQ_RIEN then
			j.beams[2].Transparency = SEQ_RIEN
		else
			local k = {}
			for _, p in ipairs(s.Keypoints) do
				table.insert(k, NumberSequenceKeypoint.new(p.Time, 1 - (1 - p.Value) * (1 - JET.halo.transparence)))
			end
			j.beams[2].Transparency = NumberSequence.new(k)
		end
	end
end

local function creerJets(mk)
	local cf = repere(mk)
	local n = math.max(1, math.floor(attr(mk, "Nombre", 6)))
	local rBuse = attr(mk, "RayonBuse", 0.86)
	local rChute = attr(mk, "RayonChute", 3.3)
	local a0 = attr(mk, "AngleDepart", 30)
	local torsion = attr(mk, "Torsion", 35)
	local chZ = attr(mk, "ChambreZ", -0.46)
	local chR = attr(mk, "ChambreRayon", 0.19)
	E.hauteur = attr(mk, "Hauteur", 5)
	E.hauteurSalve = attr(mk, "HauteurSalve", 6.3)
	E.haut = cf.UpVector
	E.centreCouronne = cf.Position
	local ancre = nouvellePart("Ancre", Vector3.new(0.2, 0.2, 0.2), cf)
	E.ancre = ancre
	E.jets = {}
	for k = 1, n do
		local cap = math.rad(a0 + 360 / n * (k - 1))
		local capChute = cap + math.rad(torsion)
		local j = {
			k = k,
			p0 = pointPan(cf, rBuse * math.sin(cap), rBuse * math.cos(cap), 0),
			p3 = pointPan(cf, rChute * math.sin(capChute), rChute * math.cos(capChute), 0),
			a0 = Instance.new("Attachment"),
			a1 = Instance.new("Attachment"),
			beams = {},
			etat = "plein", g = -1, f = -1,
		}
		j.a0.Name, j.a1.Name = "Jet" .. k .. "_Buse", "Jet" .. k .. "_Chute"
		j.a0.Parent, j.a1.Parent = ancre, ancre
		local b = Instance.new("Beam")
		b.Name = "Jet" .. k
		b.Attachment0, b.Attachment1 = j.a0, j.a1
		b.FaceCamera = true
		b.Segments = 18
		b.Width0, b.Width1 = JET.largeur0, JET.largeur1
		b.Color = ColorSequence.new(JET.couleur)
		b.LightEmission, b.LightInfluence, b.Brightness = JET.emission, JET.influence, JET.brillance
		if IMAGES.jet ~= "" then
			b.Texture = IMAGES.jet
			b.TextureMode = Enum.TextureMode.Wrap
			b.TextureLength = JET.longueurTexture
			b.TextureSpeed = JET.vitesseTexture
		end
		b.Transparency = SEQ_PLEIN
		b.Parent = ancre
		table.insert(j.beams, b)
		if not E.leger then
			local h = Instance.new("Beam")
			h.Name = "Jet" .. k .. "_Halo"
			h.Attachment0, h.Attachment1 = j.a0, j.a1
			h.FaceCamera = true
			h.Segments = 14
			h.Width0, h.Width1 = JET.halo.largeur0, JET.halo.largeur1
			h.Color = ColorSequence.new(JET.couleur)
			h.LightEmission, h.LightInfluence = 1, 0
			if IMAGES.jet ~= "" then h.Texture = IMAGES.jet end
			h.Transparency = NumberSequence.new(JET.halo.transparence)
			h.Parent = ancre
			table.insert(j.beams, h)
		end
		-- la chambre lumineuse du barillet (au fond, sous l'eau)
		local pc = pointPan(cf, rBuse * math.sin(cap), rBuse * math.cos(cap), chZ)
		j.chambre = nouvellePart("Chambre" .. k, Vector3.new(0.04, chR * 2, chR * 2),
			CFrame.fromMatrix(pc, cf.UpVector, cf.LookVector), {
				Shape = Enum.PartType.Cylinder, Material = Enum.Material.Neon, Color = CHAMBRE.calme, Transparency = 0.1,
			})
		poserJet(j, E.hauteur)
		montrerJet(j, 0, 1)
		E.jets[k] = j
	end
	-- l'ordre de tir suit le barillet (sens horaire vu de haut, comme le cap)
	E.prochaineSalve = os.clock() + 6 + math.random() * 3
end

---------------------------------------------------------------------------
-- LA SALVE : coupure, tirs un par un, bouquet
---------------------------------------------------------------------------
local T_COUPE, T_SILENCE, T_ECART, T_BOUQUET, T_RETOUR = 0.45, 0.55, 0.28, 1.0, 1.3

local function lancerSalve(t)
	local s = { t0 = t }
	s.tTirs = t + T_COUPE + T_SILENCE
	s.tBouquet = s.tTirs + T_ECART * (#E.jets - 1) + JET.dureeVol + 0.15
	s.tFin = s.tBouquet + 0.35 + T_BOUQUET + T_RETOUR
	E.salve = s
	for _, j in ipairs(E.jets) do j.tire, j.arrive = false, false end
end

local function gerbe(pos, n)
	if not E.gerbes or n <= 0 then return end
	E.attGerbe.WorldPosition = pos + Vector3.new((math.random() - 0.5) * 0.3, 0.05, (math.random() - 0.5) * 0.3)
	E.gerbes:Emit(n)
end

local function animerSalve(t)
	local s = E.salve
	if not s then return end
	local leger = E.leger
	for i, j in ipairs(E.jets) do
		local tTir = s.tTirs + T_ECART * (i - 1)
		if t < s.t0 + T_COUPE then
			-- l'eau se détache de la buse et file jusqu'au point de chute
			montrerJet(j, math.clamp((t - s.t0) / T_COUPE, 0, 1), 1)
			j.chambre.Transparency = 0.1 + 0.5 * math.clamp((t - s.t0) / T_COUPE, 0, 1)
		elseif t < tTir then
			montrerJet(j, 0, 0)
		elseif t < tTir + JET.dureeVol then
			if not j.tire then
				j.tire = true
				j.chambre.Color = CHAMBRE.eclat
				j.chambre.Transparency = 0
				E.eclat = math.max(E.eclat, 0.8)
				gerbe(j.p0, leger and 2 or 4)
			end
			local u = (t - tTir) / JET.dureeVol
			montrerJet(j, 0, u * (2 - u)) -- part vite, ralentit (comme un jet qui monte)
		else
			if not j.arrive then
				j.arrive = true
				montrerJet(j, 0, 1)
				gerbe(j.p3, leger and 5 or 10)
				j.chambre.Color = CHAMBRE.calme
				j.chambre.Transparency = 0.1
			end
		end
	end
	-- bouquet : les six montent plus haut ensemble, puis redescendent
	if t >= s.tBouquet then
		local u = t - s.tBouquet
		local h
		if u < 0.35 then
			local x = u / 0.35
			h = E.hauteur + (E.hauteurSalve - E.hauteur) * x * (2 - x)
		elseif u < 0.35 + T_BOUQUET then
			h = E.hauteurSalve
		else
			local x = math.clamp((u - 0.35 - T_BOUQUET) / T_RETOUR, 0, 1)
			h = E.hauteurSalve + (E.hauteur - E.hauteurSalve) * x * x * (3 - 2 * x)
		end
		if not s.bouquetVu then
			s.bouquetVu = true
			E.eclat = 2
			for _, j in ipairs(E.jets) do
				j.chambre.Color = CHAMBRE.eclat
				j.chambre.Transparency = 0
			end
			if E.brumeSalve then E.brumeSalve:Emit(leger and 3 or 6) end
		end
		if u > 0.6 and not s.calmeVu then
			s.calmeVu = true
			for _, j in ipairs(E.jets) do
				j.chambre.Color = CHAMBRE.calme
				j.chambre.Transparency = 0.1
			end
		end
		for _, j in ipairs(E.jets) do
			if math.abs((j.h or 0) - h) > 0.01 then poserJet(j, h) end
		end
	end
	if t >= s.tFin then
		for _, j in ipairs(E.jets) do
			poserJet(j, E.hauteur)
			montrerJet(j, 0, 1)
		end
		E.salve = nil
		E.prochaineSalve = t + PERIODE_SALVE + math.random() * 2
	end
end

---------------------------------------------------------------------------
-- LUMIÈRES (celles de l'installeur dans les marqueurs ; sinon les nôtres)
---------------------------------------------------------------------------
local LUMIERES = {
	{ nom = "Marqueur_Fontaine_Lumiere_Source", mode = "source" },
	{ nom = "Marqueur_Fontaine_Lumiere_Bassin_G", mode = "bassin", phase = 0 },
	{ nom = "Marqueur_Fontaine_Lumiere_Bassin_D", mode = "bassin", phase = 2.1 },
	{ nom = "Marqueur_Fontaine_Lumiere_Couronne", mode = "couronne" },
}

local function brancherLumieres(lobby)
	E.lumieres = {}
	for _, def in ipairs(LUMIERES) do
		local mk = lobby:FindFirstChild(def.nom, true)
		if mk and mk:IsA("BasePart") then
			local l = mk:FindFirstChildWhichIsA("Light")
			local nous = false
			if not l then
				-- l'installeur ne l'a pas posée : la nôtre, d'après les attributs du marqueur
				local typ = attr(mk, "Type", def.mode == "source" and "SpotLight" or "PointLight")
				if typ ~= "SpotLight" and typ ~= "PointLight" and typ ~= "SurfaceLight" then typ = "PointLight" end
				l = nouvelleInstance(typ) or Instance.new("PointLight")
				l.Color = lireCouleur(mk:GetAttribute("Couleur"), Color3.fromRGB(150, 220, 255))
				l.Range = attr(mk, "Portee", 10)
				l.Brightness = attr(mk, "Luminosite", 1)
				if l:IsA("SpotLight") or l:IsA("SurfaceLight") then
					l.Angle = attr(mk, "Angle", 70)
					local okF, face = pcall(function() return Enum.NormalId[attr(mk, "Face", "Bottom")] end)
					l.Face = okF and face or Enum.NormalId.Bottom
				end
				l.Shadows = false
				local p = nouvellePart("Lumiere_" .. string.sub(def.nom, 26), Vector3.new(0.2, 0.2, 0.2), mk.CFrame)
				l.Parent = p
				nous = true
			end
			table.insert(E.lumieres, { l = l, base = l.Brightness, def = def, nous = nous, etait = l.Enabled })
		end
	end
end

local function animerLumieres(t)
	E.eclat = math.max(0, (E.eclat or 0) - (E.dt or 0) * 2.5)
	for _, x in ipairs(E.lumieres) do
		local b = x.base
		local m = x.def.mode
		if m == "source" then
			b = b * (1 + 0.05 * math.sin(t * 3.1) + 0.03 * math.sin(t * 7.3))
		elseif m == "bassin" then
			local p = x.def.phase or 0
			b = b * (1 + 0.14 * math.sin(t * 1.7 + p) + 0.08 * math.sin(t * 4.3 + 2 * p))
		else
			b = b * (0.88 + 0.12 * math.sin(t * 1.1)) + E.eclat
		end
		x.l.Brightness = b
	end
end

---------------------------------------------------------------------------
-- SON (AudioPlayer -> AudioEmitter, entendu par notre AudioListener ; secours : Sound 3D)
---------------------------------------------------------------------------
local function brancher(source, cible)
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = cible
	w.Parent = source
	return w
end

local function creerSon(lobby)
	local mk = lobby:FindFirstChild("Marqueur_Fontaine_Son", true)
	if not (mk and mk:IsA("BasePart")) then return end
	local id = mk:GetAttribute("SonId")
	if type(id) ~= "string" or id == "" then id = SONS.eau end
	if type(id) ~= "string" or id == "" then return end
	local part = nouvellePart("Son", Vector3.new(0.2, 0.2, 0.2), mk.CFrame)
	E.son = { part = part }
	local crees = {}
	local ok = pcall(function()
		local ap = Instance.new("AudioPlayer")
		table.insert(crees, ap)
		ap.Name = "Fontaine_Eau"
		ap.Asset = id
		ap.Looping = true
		ap.Volume = 0
		local em = Instance.new("AudioEmitter")
		em.AudioInteractionGroup = GROUPE_AUDIO
		em:SetDistanceAttenuation({ [0] = 1, [5] = 1, [12] = 0.45, [22] = 0.15, [32] = 0.04, [42] = 0 })
		em.Parent = part
		brancher(ap, em)
		ap.Parent = part
		table.insert(crees, em)
		local dossier = Instance.new("Folder")
		dossier.Name = "SixShotsFontaineLobby"
		table.insert(crees, dossier)
		local sortie = Instance.new("AudioDeviceOutput")
		sortie.Parent = dossier
		local ecoute = Instance.new("AudioListener")
		ecoute.Name = "SixShotsFontaine_Ecoute"
		ecoute.AudioInteractionGroup = GROUPE_AUDIO
		table.insert(crees, ecoute)
		brancher(ecoute, sortie)
		dossier.Parent = SoundService
		ecoute.Parent = workspace.CurrentCamera
		E.son.ap, E.son.dossierAudio, E.son.ecoute = ap, dossier, ecoute
	end)
	if not ok then
		for _, o in ipairs(crees) do pcall(function() o:Destroy() end) end
		E.son.ap, E.son.dossierAudio, E.son.ecoute = nil, nil, nil
		-- secours : Sound 3D classique dans la Part
		local s = Instance.new("Sound")
		s.Name = "Fontaine_Eau"
		s.SoundId = id
		s.Looped = true
		s.Volume = 0
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = 5
		s.RollOffMaxDistance = 42
		s.Parent = part
		E.son.sound = s
	end
end

local function majVolume()
	if not (E and E.son) then return end
	local v = VOLUME * volumeEffets()
	if E.son.ap then E.son.ap.Volume = v end
	if E.son.sound then E.son.sound.Volume = v end
end

local function jouerSon(oui)
	if not (E and E.son) then return end
	local o = E.son.ap or E.son.sound
	if not o then return end
	if E.son.ecoute and workspace.CurrentCamera and E.son.ecoute.Parent ~= workspace.CurrentCamera then
		E.son.ecoute.Parent = workspace.CurrentCamera
	end
	majVolume()
	pcall(function()
		if oui then
			if E.son.ap and not E.son.ap.IsReady then
				-- pas encore chargé : on le lance dès qu'il l'est
				local c
				c = E.son.ap:GetPropertyChangedSignal("IsReady"):Connect(function()
					if E and E.son and E.son.ap and E.son.ap.IsReady and E.actif then
						c:Disconnect()
						E.son.ap:Play()
					end
				end)
				table.insert(E.connexions, c)
			end
			o:Play()
		else
			o:Stop()
		end
	end)
end

---------------------------------------------------------------------------
-- CONSTRUCTION (tout ce que le code crée, chez ce joueur)
---------------------------------------------------------------------------
local function construire(lobby)
	local function mk(nom)
		local p = lobby:FindFirstChild(nom, true)
		return (p and p:IsA("BasePart")) and p or nil
	end
	E.textures, E.emetteurs = {}, {}
	E.regard = regardDeSecours(lobby)
	-- surface du bassin + caustiques du fond
	local mEau = mk("Marqueur_Fontaine_Eau")
	if mEau then
		local cf, t = repere(mEau)
		E.cfEau, E.tailleEau = cf, t
		local surf = nouvellePart("Surface", Vector3.new(t.X, 0.04, t.Z), cf * CFrame.new(0, -0.02, 0), {
			Transparency = TRANSPARENCE_EAU, Color = COULEUR_EAU, Reflectance = REFLET_EAU,
		})
		poserCouches(surf, COUCHES.surface)
		local fond = attr(mEau, "Fond", -0.89)
		local caus = nouvellePart("Caustiques", Vector3.new(t.X, 0.02, t.Z), cf * CFrame.new(0, fond, 0))
		poserCouches(caus, COUCHES.fond)
	end
	-- rigole
	local mRig = mk("Marqueur_Fontaine_Rigole")
	if mRig then
		local cf, t = repere(mRig)
		local p = nouvellePart("Rigole", Vector3.new(t.X, 0.04, t.Z), cf * CFrame.new(0, -0.02, 0), {
			Transparency = 0.4, Color = COULEUR_EAU, Reflectance = REFLET_EAU,
		})
		poserCouches(p, COUCHES.rigole)
	end
	-- lame du mur d'eau : filets qui tombent, gouttes qui brillent, écume et brume au pied
	local mLame = mk("Marqueur_Fontaine_Lame")
	if mLame then
		local cf, t = repere(mLame)
		local p = nouvellePart("Lame", Vector3.new(t.X, t.Y, 0.04), cf)
		poserCouches(p, COUCHES.lame)
		local pied = nouvellePart("PiedLame", Vector3.new(math.max(t.X - 0.3, 0.5), 0.2, 0.35), cf * CFrame.new(0, -t.Y / 2 + 0.12, -0.1))
		emetteur(pied, {
			nom = "Ecume", image = "ecume", rate = E.leger and 4 or 9, vie = { 0.5, 0.9 }, vitesse = { 0.8, 1.6 },
			ecart = Vector2.new(35, 20), direction = Enum.NormalId.Top, acceleration = Vector3.new(0, -3.5, 0), frein = 1.5,
			taille = seq({ { 0, 0.35 }, { 1, 0.8 } }), transparence = seq({ { 0, 0.35 }, { 0.7, 0.6 }, { 1, 1 } }),
			emission = 0.25, influence = 0.8, rotation = 40,
		})
		emetteur(pied, {
			nom = "Brume", image = "brume", rate = E.leger and 0.8 or 1.6, vie = { 2.5, 3.5 }, vitesse = { 0.2, 0.6 },
			ecart = Vector2.new(40, 25), direction = Enum.NormalId.Top, acceleration = Vector3.new(0, 0.25, 0), frein = 0.6,
			taille = seq({ { 0, 1.2 }, { 1, 3.2 } }), transparence = seq({ { 0, 0.88 }, { 0.3, 0.8 }, { 1, 1 } }),
			emission = 0.15, influence = 0.9, rotation = 15,
		})
		local voile = nouvellePart("GouttesLame", Vector3.new(math.max(t.X - 0.4, 0.5), t.Y * 0.8, 0.1), cf * CFrame.new(0, t.Y * 0.05, -0.12))
		emetteur(voile, {
			nom = "Gouttes", image = "goutte", rate = E.leger and 2 or 5, vie = { 0.9, 1.4 }, vitesse = { 2, 4 },
			ecart = Vector2.new(3, 3), direction = Enum.NormalId.Bottom, acceleration = Vector3.new(0, -25, 0),
			taille = seq({ { 0, 0.11 }, { 1, 0.07 } }), transparence = seq({ { 0, 0.2 }, { 1, 0.9 } }),
			emission = 0.7, influence = 0.5,
		})
	end
	-- nappe du débordement + écume de la rigole
	local mDeb = mk("Marqueur_Fontaine_Debord")
	if mDeb then
		local cf, t = repere(mDeb)
		local p = nouvellePart("Debord", Vector3.new(t.X, t.Y, 0.04), cf)
		poserCouches(p, COUCHES.debord)
		local pied = nouvellePart("PiedDebord", Vector3.new(math.max(t.X - 0.4, 0.5), 0.1, 0.4), cf * CFrame.new(0, -t.Y / 2 + 0.06, -0.25))
		emetteur(pied, {
			nom = "EcumeRigole", image = "ecume", rate = E.leger and 2 or 5, vie = { 0.6, 1.0 }, vitesse = { 0.2, 0.5 },
			ecart = Vector2.new(30, 30), direction = Enum.NormalId.Top,
			taille = seq({ { 0, 0.25 }, { 1, 0.5 } }), transparence = seq({ { 0, 0.5 }, { 1, 1 } }),
			emission = 0.2, influence = 0.8, rotation = 30,
		})
	end
	-- jets, chambres, gerbes (un seul émetteur, déplacé de point de chute en point de chute)
	local mCour = mk("Marqueur_Fontaine_Couronne")
	if mCour then
		creerJets(mCour)
		E.attGerbe = Instance.new("Attachment")
		E.attGerbe.Name = "Gerbe"
		E.attGerbe.Parent = E.ancre
		E.gerbes = emetteur(E.attGerbe, {
			nom = "Gerbes", image = "goutte", rate = 0, vie = { 0.35, 0.6 }, vitesse = { 3, 5 },
			ecart = Vector2.new(35, 35), direction = Enum.NormalId.Top, acceleration = Vector3.new(0, -30, 0),
			taille = seq({ { 0, 0.2 }, { 1, 0.1 } }), transparence = seq({ { 0, 0.1 }, { 1, 1 } }),
			emission = 0.5, influence = 0.6,
		})
		E.brumeSalve = emetteur(E.ancre, {
			nom = "BrumeSalve", image = "brume", rate = 0, vie = { 1.6, 2.4 }, vitesse = { 0.6, 1.4 },
			ecart = Vector2.new(70, 70), direction = Enum.NormalId.Top, acceleration = Vector3.new(0, 0.3, 0), frein = 1,
			taille = seq({ { 0, 1.5 }, { 1, 4 } }), transparence = seq({ { 0, 0.82 }, { 1, 1 } }),
			emission = 0.3, influence = 0.7, rotation = 20,
		})
	end
	-- éclaboussures sous les pieds de qui marche dans le bassin
	if E.cfEau then
		E.attPas = Instance.new("Attachment")
		E.attPas.Name = "Pas"
		E.attPas.Parent = E.ancre or nouvellePart("AncrePas", Vector3.new(0.2, 0.2, 0.2), E.cfEau)
		E.pas = emetteur(E.attPas, {
			nom = "Pas", image = "goutte", rate = 0, vie = { 0.3, 0.55 }, vitesse = { 2.5, 4.5 },
			ecart = Vector2.new(50, 50), direction = Enum.NormalId.Top, acceleration = Vector3.new(0, -32, 0),
			taille = seq({ { 0, 0.16 }, { 1, 0.08 } }), transparence = seq({ { 0, 0.15 }, { 1, 1 } }),
			emission = 0.4, influence = 0.7,
		})
		E.dansEau = {}
	end
	brancherLumieres(lobby)
	creerSon(lobby)
	return mEau ~= nil or mLame ~= nil or mCour ~= nil
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE
---------------------------------------------------------------------------
local tPas = 0
local function surveillerPas(t)
	if not E.pas or t - tPas < 0.15 then return end
	tPas = t
	local cf, taille = E.cfEau, E.tailleEau
	for _, pl in ipairs(Players:GetPlayers()) do
		local perso = pl.Character
		local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
		if hrp then
			local l = cf:PointToObjectSpace(hrp.Position)
			local dedans = math.abs(l.X) < taille.X / 2 and math.abs(l.Z) < taille.Z / 2 and l.Y > -1 and l.Y < 5
			local v = hrp.AssemblyLinearVelocity
			if dedans then
				local pos = cf:PointToWorldSpace(Vector3.new(l.X, 0.05, l.Z))
				E.attPas.WorldPosition = pos
				if not E.dansEau[pl] and v.Y < -8 then
					E.pas:Emit(E.leger and 8 or 16) -- plouf !
				elseif Vector3.new(v.X, 0, v.Z).Magnitude > 3 then
					E.pas:Emit(E.leger and 2 or 4)
				end
			end
			E.dansEau[pl] = dedans or nil
		end
	end
end

local tGerbe, iGerbe = 0, 0
local function chaqueImage(dt)
	if not E or not E.actif then return end
	local cam = workspace.CurrentCamera
	if cam and E.centreCouronne and (cam.CFrame.Position - E.centreCouronne).Magnitude > DISTANCE_MAX then return end
	local t = os.clock()
	E.dt = dt
	avancerTextures(dt)
	animerLumieres(t)
	if E.jets then
		if not E.salve and t >= (E.prochaineSalve or math.huge) then lancerSalve(t) end
		animerSalve(t)
		-- gerbes continues aux points de chute des jets pleins
		local pas = E.leger and 1 / 8 or 1 / 14
		if t - tGerbe >= pas then
			tGerbe = t
			for _ = 1, #E.jets do
				iGerbe = iGerbe % #E.jets + 1
				local j = E.jets[iGerbe]
				if j.f >= 0.999 and j.g <= 0.001 then
					gerbe(j.p3, E.leger and 1 or 2)
					break
				end
			end
		end
	end
	surveillerPas(t)
end

---------------------------------------------------------------------------
-- EN MATCH / AU LOBBY
---------------------------------------------------------------------------
local function activer(oui)
	if not E then return end
	if E.actif == oui then return end
	E.actif = oui
	E.dossier.Parent = oui and workspace or nil
	for _, x in ipairs(E.lumieres or {}) do
		if not x.nous then x.l.Enabled = oui and x.etait or false end
		if not oui then x.l.Brightness = x.base end
	end
	if E.boucle then
		E.boucle:Disconnect()
		E.boucle = nil
	end
	if oui then
		local ok, ev = pcall(function() return RunService.PreRender end)
		if not ok or not ev then ev = RunService.RenderStepped end
		E.boucle = ev:Connect(function(dt)
			local okI, err = pcall(chaqueImage, dt)
			if not okI and not E.erreurVue then
				E.erreurVue = true
				warn("[LOBBY] fontaine : " .. tostring(err))
			end
		end)
		E.prochaineSalve = os.clock() + 4 + math.random() * 3
	end
	jouerSon(oui)
end

local function enLobby()
	return not joueur:GetAttribute("EnArene")
end

function M.arreter()
	if not E then return end
	local etat = E
	E.actif = false
	if etat.boucle then etat.boucle:Disconnect() end
	for _, c in ipairs(etat.connexions or {}) do c:Disconnect() end
	for _, x in ipairs(etat.lumieres or {}) do
		if not x.nous and x.l.Parent then
			x.l.Brightness = x.base
			x.l.Enabled = x.etait
		end
	end
	if etat.son then
		pcall(function()
			if etat.son.ap then etat.son.ap:Stop() end
			if etat.son.sound then etat.son.sound:Stop() end
		end)
		if etat.son.ecoute then etat.son.ecoute:Destroy() end
		if etat.son.dossierAudio then etat.son.dossierAudio:Destroy() end
	end
	if etat.dossier then etat.dossier:Destroy() end
	E = nil
end

function M.demarrer(lobby, outils)
	M.arreter()
	if typeof(lobby) ~= "Instance" then return end
	E = { lobby = lobby, connexions = {}, actif = false, leger = auDoigt(), eclat = 0 }
	local monE = E
	E.dossier = Instance.new("Folder")
	E.dossier.Name = NOM_DOSSIER
	local function essayer()
		if E ~= monE or monE.construit then return true end
		if not lobby:FindFirstChild("Marqueur_Fontaine_Eau", true) and not lobby:FindFirstChild("Marqueur_Fontaine_Couronne", true) then
			return false
		end
		monE.construit = true
		local ok, err = pcall(construire, lobby)
		if not ok then
			warn("[LOBBY] fontaine (construction) : " .. tostring(err))
			return true
		end
		activer(enLobby())
		return true
	end
	-- les marqueurs peuvent arriver après (streaming) : on réessaie quand une pièce de la fontaine arrive
	task.defer(function()
		if essayer() then return end
		local prevu = false
		connecter(lobby.DescendantAdded, function(d)
			if prevu or E ~= monE or monE.construit then return end
			if string.sub(d.Name, 1, 18) ~= "Marqueur_Fontaine_" then return end
			prevu = true
			task.delay(0.5, function()
				prevu = false
				essayer()
			end)
		end)
	end)
	connecter(joueur:GetAttributeChangedSignal("EnArene"), function()
		if E == monE and monE.construit then activer(enLobby()) end
	end)
	connecter(joueur:GetAttributeChangedSignal("ReglagesActifs"), majVolume)
	connecter(Players.PlayerRemoving, function(pl)
		if E == monE and monE.dansEau then monE.dansEau[pl] = nil end
	end)
end

return M
