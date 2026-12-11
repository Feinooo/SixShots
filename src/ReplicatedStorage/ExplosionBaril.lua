-- EXPLOSION DES BARILS, CÔTÉ CLIENT (2026-12-09, demande du user : « je veux entendre l'explosion au moment exact où
-- elle se produit, pas après que l'action soit déjà terminée » ; « distinguer le tir, l'impact et l'explosion »).
--
-- AVANT : le SERVEUR créait le son et les effets de l'explosion (des objets répliqués). Ils arrivaient donc chez
-- chaque joueur avec le ping, plus le temps de télécharger le son (jamais préchargé), et ce son montait lentement
-- (pic à ~150 ms, mesuré à l'AudioAnalyzer). Le serveur faisait aussi sauter le baril dès qu'il recevait le tir,
-- sans attendre que la balle visible arrive. Et la balle qui touchait le baril ne faisait aucun bruit.
--
-- MAINTENANT :
--  * le serveur attend le temps de vol de la balle + MECHE avant de faire sauter le baril (dégâts, propulsion,
--    réaction en chaîne) et prévient chaque client ; le client joue TOUT ici, à la réception, dans la même image :
--    sons préchargés (ils partent tout de suite) et effets locaux ;
--  * le TIREUR n'attend pas le serveur : quand SA balle visible touche le baril, il entend l'impact tout de suite,
--    puis l'explosion MECHE secondes après (prédiction, barils voisins compris). L'annonce du serveur qui arrive
--    ensuite est ignorée (déjà jouée) ; si elle ne vient jamais (le serveur n'a pas vu le baril touché), le baril
--    réapparaît ;
--  * 3 sons bien distincts : le TIR (l'arme, joué ailleurs), l'IMPACT (« tonk » creux et court du fût) et
--    l'EXPLOSION (un seul son rond dont l'attaque tombe à la 1re image) ; refaits le 2026-12-09, voir SONS.
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

local M = {}

local R = {
	MECHE = 0.07,        -- s entre l'impact de la balle et l'explosion : on entend « ting… BOUM » (2 sons séparés) sans
	                     -- retard perçu. Même valeur que CONFIG.BALLE.BARIL_MECHE du serveur (lue dans CFG.balle).
	CHAINE = 0.16,       -- s entre deux barils voisins (CONFIG.BALLE.BARIL_CHAINE du serveur)
	RAYON_CHAINE = 22,   -- studs, comme le serveur
	CONFIRMATION = 1.5,  -- s : explosion prédite que le serveur n'a pas confirmée -> le baril réapparaît
	SECOUSSE_RAYON = 55,
}

-- SONS, refaits de zéro le 2026-12-09 (le user : « les sons des barils sont vraiment mauvais » -> « une explosion
-- plus ronde, un impact profond mais doux, une attaque claire, une belle sensation de souffle, une résonance courte
-- et maîtrisée, une décroissance naturelle, rien d'agressif, pas de son métallique ») : synthèse maison
-- (audio/couteau_baril_sons.py), UN fichier complet par moment, attaque à la 1re image (aucun blanc au début) :
--  impact    = « tonk » creux et court du fût touché (pas de tintement de métal)
--  explosion = « thoum » rond + grondement (sur la même note : pas de battement) + corps + souffle + queue d'air,
--              rien au-dessus de 4,8 kHz (c'est là qu'une explosion devient agressive)
-- Volumes réglés au PlaybackLoudness : l'explosion garde la présence des 3 anciennes couches.
--  vol = volume, vit = hauteur, var = petite variation de hauteur au hasard (pas toujours le même son),
--  debut = s sautées au début, fin = s où le son s'éteint (fondu), debris = couche sautée si plusieurs barils
--  explosent en même temps (pour ne pas saturer)
local SONS = {
	impact = {
		{ id = "rbxassetid://128011660259250", vol = 2.0, vit = 1.0, var = 0.05 },
	},
	-- EXPLOSION = LE TOUT PREMIER BRUITAGE DES BARILS, remis à la demande du user (2026-12-09 soir : « je préfère le tout
	-- premier bruitage », « exactement ce premier bruitage, pas une approximation »). Retrouvé dans l'historique : posé
	-- par la session qui a créé les barils (commit dccd494, 2026-12-08 06:54, map Port Cargo) : « Explosion Blast Impact
	-- Boom » (Creator Store, 0FFZ3TI), asset 138533090376585, Volume 0.85 puis 0.95, PlaybackSpeed 1.0, joué par le
	-- serveur. Ici : MÊME fichier, MÊME hauteur (pas de variation au hasard), sans égaliseur de près (seul l'étouffement
	-- naturel de loin reste). Mesuré à l'AudioAnalyzer : son audible dès la 1re image (aucun blanc), pic à ~0,17 s,
	-- queue jusqu'à ~2,5 s -> il part à l'image du flash, sans rien couper. vol 2.9 : même présence en jeu que le
	-- réglage précédent (mesuré en jeu, PlaybackLoudness moyen sur 1,6 s : 93 à vol 2.6 contre 105 pour le son
	-- remplacé à vol 2.0 -> 2.9 ; vérifié en Play le 2026-12-09 : son et disparition du baril dans la même image).
	-- 2026-12-10 : le user veut « un son plus doux mais d'explosion quand même, pas trop fort, juste histoire
	-- d'entendre qu'un baril a explosé ». -> « Explosion Soft Crack 13 (SFX) », Pro Sound Effects (Creator Store, sous
	-- licence), asset 9114363540 : « Big Boomy Drum Like Impact, Soft Crack, Phasey Whooshy Trail Off » (4,7 s).
	-- Coupé en fondu à 1,8 s (la longue traînée de 4,7 s n'apporte rien en combat), aigus -4 dB (plus doux),
	-- petite variation de hauteur (pas toujours le même son), volume nettement plus bas que l'ancien (2.9).
	explosion = {
		{ id = "rbxassetid://9114363540", vol = 1.2, vit = 1.0, var = 0.03, fin = 1.8, aigus = -4, exact = true },
	},
}
-- (historique de l'explosion : 2026-12-08 « Explosion Blast Impact Boom » 138533090376585 joué par le serveur ;
-- 2026-12-09 matin 3 couches 120262852749960 / 134825578212679 / 120212342534790 (impact « ting » 93157546246483 +
-- fût creux 9118269934) ; 2026-12-09 après-midi synthèse maison 86869356196180 ; 2026-12-09 soir retour au 1er
-- (vol 2.9) ; 2026-12-10 « Explosion Soft Crack 13 » 9114363540, plus doux et moins fort)

M.REGLAGES = R

local dossier = workspace
local volumeEffets = function() return 0.8 end
local secousse = function() end
local reglagesServeur = function() return nil end

---------------------------------------------------------------------------
-- SONS
---------------------------------------------------------------------------
local modeles = {}
local function modele(id)
	local m = modeles[id]
	if not m then
		m = Instance.new("Sound")
		m.Name = "BarilModeleSon"
		m.SoundId = id
		m.Parent = SoundService
		modeles[id] = m
	end
	return m
end

local function hote(pos, duree)
	local p = Instance.new("Part")
	p.Name = "SonBaril"
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = CFrame.new(pos)
	p.Parent = dossier
	Debris:AddItem(p, duree)
	return p
end

local function jouer(c, parent, gain, rollMin, rollMax, bas, milieu, aigus)
	local s = modele(c.id):Clone() -- copie d'un son déjà chargé : il part dans la même image
	s.Volume = c.vol * gain
	s.PlaybackSpeed = (c.vit or 1) * (1 + (math.random() * 2 - 1) * (c.var or 0))
	if c.debut then s.TimePosition = c.debut end
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = rollMin
	s.RollOffMaxDistance = rollMax
	if bas then
		local eq = Instance.new("EqualizerSoundEffect")
		eq.LowGain = bas
		eq.MidGain = milieu or 0
		eq.HighGain = aigus or 0
		eq.Parent = s
	end
	s.Parent = parent
	s:Play()
	if c.fin then
		local vit = s.PlaybackSpeed
		task.delay(math.max(0, (c.fin - (c.debut or 0)) / vit - 0.25), function()
			if s.Parent then
				TweenService:Create(s, TweenInfo.new(0.25, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play()
			end
		end)
	end
end

local function distanceCamera(pos)
	local cam = workspace.CurrentCamera
	return cam and (cam.CFrame.Position - pos).Magnitude or 0
end

local recentes = {} -- heures des dernières explosions (plusieurs barils en même temps : on évite la saturation)
local function sonExplosion(centre)
	local dist = distanceCamera(centre)
	if dist > 900 then return end
	local maintenant = os.clock()
	local n = 0
	for i = #recentes, 1, -1 do
		if maintenant - recentes[i] > 0.4 then table.remove(recentes, i) else n += 1 end
	end
	table.insert(recentes, maintenant)
	-- 2e baril au même moment : ~-3 dB, 3e : ~-5 dB… (chacun reste net, l'ensemble ne sature pas)
	local gain = volumeEffets() / (1 + 0.45 * n)
	-- distance : tout près, plus de graves (on « sent » le souffle) ; de loin, son étouffé (les aigus partent d'abord)
	local proche = 1 - math.clamp(dist / 30, 0, 1)
	local sourd = math.clamp((dist - 40) / 220, 0, 1)
	sourd = sourd * (2 - sourd)
	local h = hote(centre, 6)
	for _, c in ipairs(SONS.explosion) do
		if not (c.debris and n >= 1) then
			if c.exact then
				-- son d'origine : intact de près (sauf réglage aigus du son) ; de loin, les aigus partent (étouffement naturel)
				jouer(c, h, gain, 32, 900, 0, -7 * sourd, (c.aigus or 0) - 20 * sourd)
			else
				-- (son de synthèse déjà riche en graves : +1 à +3 dB de près suffisent)
				jouer(c, h, gain, 32, 900, 1 + 2 * proche, -7 * sourd, -2 - 20 * sourd)
			end
		end
	end
end

local function sonImpact(point)
	if distanceCamera(point) > 300 then return end
	local h = hote(point, 2)
	for _, c in ipairs(SONS.impact) do
		jouer(c, h, volumeEffets(), 26, 300)
	end
end

---------------------------------------------------------------------------
-- EFFETS
---------------------------------------------------------------------------
local BALL, CYL, BLOC = Enum.PartType.Ball, Enum.PartType.Cylinder, Enum.PartType.Block

local function partie(forme, taille, cf, couleur, materiau)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Shape = forme
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = materiau or Enum.Material.Neon
	p.Parent = dossier
	return p
end

local function tw(o, duree, props, style, sens)
	TweenService:Create(o, TweenInfo.new(duree, style or Enum.EasingStyle.Quad, sens or Enum.EasingDirection.Out), props):Play()
end

local function axeHasard()
	local v = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
	return v.Magnitude > 0.01 and v.Unit or Vector3.yAxis
end

-- éclats du fût : vraies trajectoires (montent, retombent en tournant), animés ensemble par BulkMoveTo
local eclats = {}
local cxEclats = nil
local function majEclats()
	local maintenant = os.clock()
	local parts, cfs = {}, {}
	for i = #eclats, 1, -1 do
		local e = eclats[i]
		local t = maintenant - e.t0
		if t >= e.vie or not e.p.Parent then
			if e.p.Parent then e.p:Destroy() end
			table.remove(eclats, i)
		else
			local pos = e.p0 + e.v * t + Vector3.new(0, -35 * t * t, 0) -- gravité réduite (70) : arcs lisibles
			table.insert(parts, e.p)
			table.insert(cfs, CFrame.new(pos) * CFrame.fromAxisAngle(e.axe, e.spin * t) * e.r0)
			if t > e.vie - 0.25 then e.p.Transparency = math.clamp((t - (e.vie - 0.25)) / 0.25, 0, 1) end
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
	if #eclats == 0 and cxEclats then
		cxEclats:Disconnect()
		cxEclats = nil
	end
end

local paramsSol = RaycastParams.new()
paramsSol.FilterType = Enum.RaycastFilterType.Exclude
paramsSol.RespectCanCollide = true

local function etincelles(pos, nombre, vitesse, vie, taille)
	local p = partie(BALL, Vector3.new(0.6, 0.6, 0.6), CFrame.new(pos), Color3.new(1, 1, 1))
	p.Transparency = 1
	local pe = Instance.new("ParticleEmitter")
	pe.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	pe.Color = ColorSequence.new(Color3.fromRGB(255, 240, 170), Color3.fromRGB(255, 110, 30))
	pe.LightEmission = 1
	pe.LightInfluence = 0
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, taille), NumberSequenceKeypoint.new(1, 0) })
	pe.Lifetime = NumberRange.new(vie * 0.5, vie)
	pe.Speed = NumberRange.new(vitesse * 0.45, vitesse)
	pe.SpreadAngle = Vector2.new(180, 180)
	pe.Acceleration = Vector3.new(0, -60, 0)
	pe.Drag = 2.2
	pe.Rate = 0
	pe.Enabled = false
	pe.Parent = p
	pe:Emit(nombre)
	Debris:AddItem(p, vie + 0.2)
end

local function effetsExplosion(centre, mdl)
	local ref = mdl and (mdl.PrimaryPart or mdl:FindFirstChildWhichIsA("BasePart", true))
	local couleurFut = ref and ref.Color or Color3.fromRGB(196, 40, 40)

	-- 1. flash blanc : on VOIT l'explosion à l'image même où on l'entend
	local flash = partie(BALL, Vector3.one * 3, CFrame.new(centre), Color3.fromRGB(255, 250, 228))
	tw(flash, 0.14, { Size = Vector3.one * 17, Transparency = 1 })
	Debris:AddItem(flash, 0.2)

	-- 2. boule de feu : jaune -> orange -> rouge sombre en grossissant
	local feu = partie(BALL, Vector3.one * 3.6, CFrame.new(centre), Color3.fromRGB(255, 178, 56))
	tw(feu, 0.42, { Size = Vector3.one * 28, Transparency = 1, Color = Color3.fromRGB(212, 46, 24) })
	local lum = Instance.new("PointLight")
	lum.Color = Color3.fromRGB(255, 160, 60)
	lum.Range = 60
	lum.Brightness = 9
	lum.Shadows = false
	lum.Parent = feu
	tw(lum, 0.5, { Brightness = 0, Range = 28 })
	Debris:AddItem(feu, 0.6)

	-- 3. lobes de feu qui montent : du volume, pas une simple boule
	for i = 1, 3 do
		local a = i / 3 * math.pi * 2 + math.random() * 0.8
		local off = Vector3.new(math.cos(a) * 2.2, 1.2 + math.random() * 1.6, math.sin(a) * 2.2)
		local l = partie(BALL, Vector3.one * 2.6, CFrame.new(centre + off * 0.4), Color3.fromRGB(255, 136, 36))
		tw(l, 0.5, {
			Size = Vector3.one * (12 + math.random() * 5),
			CFrame = CFrame.new(centre + off * 2.4 + Vector3.new(0, 2.5, 0)),
			Transparency = 1, Color = Color3.fromRGB(150, 36, 22),
		})
		Debris:AddItem(l, 0.55)
	end

	-- 4. onde de choc au sol
	local onde = partie(CYL, Vector3.new(0.4, 3.2, 3.2), CFrame.new(centre - Vector3.new(0, 1.35, 0)) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(255, 205, 92))
	tw(onde, 0.38, { Size = Vector3.new(0.12, 40, 40), Transparency = 1 })
	Debris:AddItem(onde, 0.45)

	-- 5. gerbe d'étincelles
	etincelles(centre, 30, 60, 1.0, 0.35)

	-- 6. éclats du fût (couleur du baril, métal sombre, morceaux incandescents)
	local maintenant = os.clock()
	for k = 1, 8 do
		local ang = (k / 8) * math.pi * 2 + (math.random() - 0.5) * 0.6
		local vh = 16 + math.random() * 16
		local vy = 24 + math.random() * 20
		local chaud = (k % 3 == 0)
		local col = chaud and Color3.fromRGB(255, 190, 70) or ((k % 2 == 0) and couleurFut or Color3.fromRGB(58, 62, 72))
		local e = partie(BLOC, Vector3.new(0.5 + math.random() * 0.5, 0.12 + math.random() * 0.1, 0.4 + math.random() * 0.6),
			CFrame.new(centre), col, chaud and Enum.Material.Neon or Enum.Material.Metal)
		table.insert(eclats, {
			p = e, p0 = centre, v = Vector3.new(math.cos(ang) * vh, vy, math.sin(ang) * vh), t0 = maintenant,
			vie = 0.9 + math.random() * 0.5, axe = axeHasard(), spin = 8 + math.random() * 10,
			r0 = CFrame.fromAxisAngle(axeHasard(), math.random() * 6),
		})
	end
	if not cxEclats then cxEclats = RunService.Heartbeat:Connect(majEclats) end

	-- 7. fumée : 3 bouffées sombres qui montent et s'étalent lentement (on voit l'« après »)
	for i = 1, 3 do
		local off = Vector3.new((math.random() - 0.5) * 3, 1.5 + i * 0.9, (math.random() - 0.5) * 3)
		local f = partie(BALL, Vector3.one * 4, CFrame.new(centre + off), Color3.fromRGB(52, 50, 56), Enum.Material.SmoothPlastic)
		f.Transparency = 0.25
		local d = 1.1 + i * 0.2
		tw(f, d, { Size = Vector3.one * (13 + i * 2), CFrame = CFrame.new(centre + off * 1.6 + Vector3.new(0, 6 + i * 2, 0)), Transparency = 1 })
		Debris:AddItem(f, d + 0.1)
	end

	-- 8. trace brûlée au sol (reste quelques secondes)
	paramsSol.FilterDescendantsInstances = { dossier, mdl }
	local sol = workspace:Raycast(centre, Vector3.new(0, -8, 0), paramsSol)
	if sol then
		local n = sol.Normal
		local perp = math.abs(n.Y) < 0.95 and n:Cross(Vector3.yAxis).Unit or n:Cross(Vector3.xAxis).Unit
		local tache = partie(CYL, Vector3.new(0.05, 8.5, 8.5), CFrame.fromMatrix(sol.Position + n * 0.03, n, perp), Color3.fromRGB(24, 21, 19), Enum.Material.SmoothPlastic)
		tache.Transparency = 0.3
		task.delay(3, function()
			if tache.Parent then tw(tache, 3, { Transparency = 1 }, Enum.EasingStyle.Sine, Enum.EasingDirection.In) end
		end)
		Debris:AddItem(tache, 6.2)
	end
end

local function effetsImpact(point, normale)
	-- éclair blanc-orangé sur le métal + étincelles projetées (en plus de la poussière et du trou d'ArenaJeu)
	local f = partie(BALL, Vector3.one * 0.5, CFrame.new(point), Color3.fromRGB(255, 236, 190))
	tw(f, 0.09, { Size = Vector3.one * 2.2, Transparency = 1 })
	Debris:AddItem(f, 0.12)
	etincelles(point + (normale or Vector3.yAxis) * 0.1, 10, 34, 0.35, 0.18)
end

---------------------------------------------------------------------------
-- ÉTAT DES BARILS
---------------------------------------------------------------------------
local etat = {}     -- [modèle] = { confirme = bool } tant que le baril est explosé chez nous
local ecoutes = {}  -- [modèle] = connexion à l'attribut « Explose » (réapparition)

local function cacher(mdl, oui)
	for _, d in ipairs(mdl:GetDescendants()) do
		if d:IsA("BasePart") or d:IsA("Decal") then d.LocalTransparencyModifier = oui and 1 or 0 end
	end
end

local function centreDe(mdl)
	local ref = mdl.PrimaryPart or mdl:FindFirstChildWhichIsA("BasePart", true)
	return ref and (ref.Position + Vector3.new(0, 0.4, 0)) or nil -- même centre que le serveur
end

local function ecouter(mdl)
	if ecoutes[mdl] then return end
	ecoutes[mdl] = mdl:GetAttributeChangedSignal("Explose"):Connect(function()
		if mdl:GetAttribute("Explose") then
			local e = etat[mdl]
			if e then e.confirme = true end
		else
			-- le baril réapparaît (serveur, 10 s après)
			etat[mdl] = nil
			cacher(mdl, false)
		end
	end)
	mdl.Destroying:Connect(function()
		if ecoutes[mdl] then ecoutes[mdl]:Disconnect() end
		ecoutes[mdl] = nil
		etat[mdl] = nil
	end)
end

-- (2026-12-11) même règle que le serveur (souffleLibre) : la chaîne ne passe pas à travers un mur ou une maison
-- (rayon au milieu des fûts et un au-dessus ; les autres barils ne bloquent pas)
local paramsCartes = RaycastParams.new()
paramsCartes.FilterType = Enum.RaycastFilterType.Include
local function souffleLibre(centre, autre)
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if not cartes then return true end
	paramsCartes.FilterDescendantsInstances = { cartes }
	local cible = autre.PrimaryPart.Position + Vector3.new(0, 0.4, 0)
	for _, h in ipairs({ 0, 2.5 }) do
		local origine, b = centre + Vector3.new(0, h, 0), cible + Vector3.new(0, h, 0)
		for _ = 1, 6 do
			local d = b - origine
			if d.Magnitude < 0.1 then return true end
			local res = workspace:Raycast(origine, d, paramsCartes)
			if not res then return true end
			local m = res.Instance:FindFirstAncestorOfClass("Model")
			if not (res.Instance:GetAttribute("BarilExplosif") or (m and m:GetAttribute("BarilExplosif"))) then break end
			if m == autre then return true end
			origine = res.Position + d.Unit * 0.05
		end
	end
	return false
end

local exploser
local function reglage(nom)
	local c = reglagesServeur()
	local v = c and c["BARIL_" .. nom]
	return typeof(v) == "number" and v or R[nom]
end

exploser = function(mdl, centre, predit)
	local e = etat[mdl]
	if e then
		if not predit then e.confirme = true end
		return
	end
	centre = centre or centreDe(mdl)
	if not centre then return end
	e = { confirme = not predit }
	etat[mdl] = e
	ecouter(mdl)
	-- tout dans la même image : le baril disparaît, le son part, les effets apparaissent, la caméra tremble
	cacher(mdl, true)
	sonExplosion(centre)
	effetsExplosion(centre, mdl)
	pcall(secousse, centre, R.SECOUSSE_RAYON)
	if not predit then return end
	-- TIREUR : réaction en chaîne prédite (même règle et même délai que le serveur)
	local parent = mdl.Parent
	if parent then
		for _, autre in ipairs(parent:GetChildren()) do
			if autre ~= mdl and autre:IsA("Model") and autre:GetAttribute("BarilExplosif") and not autre:GetAttribute("Explose") and not etat[autre] then
				local pp = autre.PrimaryPart
				if pp and (pp.Position - centre).Magnitude <= R.RAYON_CHAINE and souffleLibre(centre, autre) then
					task.delay(reglage("CHAINE"), function()
						if autre.Parent and not etat[autre] and not autre:GetAttribute("Explose") then exploser(autre, nil, true) end
					end)
				end
			end
		end
	end
	-- pas confirmé par le serveur (il n'a pas vu ce baril touché) : le baril réapparaît
	task.delay(R.CONFIRMATION, function()
		if etat[mdl] == e and not e.confirme and not mdl:GetAttribute("Explose") then
			etat[mdl] = nil
			cacher(mdl, false)
		end
	end)
end

---------------------------------------------------------------------------
-- API (appelée par ArenaJeu)
---------------------------------------------------------------------------
-- opts = { dossier = Folder, volume = function() -> volume des effets, secousse = function(centre, rayon),
--          reglages = function() -> CFG.balle (BARIL_MECHE, BARIL_CHAINE du serveur) }
function M.init(opts)
	dossier = opts.dossier or dossier
	volumeEffets = opts.volume or volumeEffets
	secousse = opts.secousse or secousse
	reglagesServeur = opts.reglages or reglagesServeur
	task.spawn(function()
		local liste = {}
		for _, groupe in pairs(SONS) do
			for _, c in ipairs(groupe) do table.insert(liste, modele(c.id)) end
		end
		pcall(function() ContentProvider:PreloadAsync(liste) end)
	end)
end

-- ce baril a-t-il déjà sauté chez nous ? (une balle locale le traverse alors au lieu de s'y arrêter)
function M.dejaExplose(part)
	local mdl = part and part:FindFirstAncestorOfClass("Model")
	return mdl ~= nil and (etat[mdl] ~= nil or mdl:GetAttribute("Explose") == true)
end

-- une balle visible touche un baril (point, normale, partie touchée) ; locale = c'est NOTRE balle -> on prédit
-- l'explosion MECHE secondes après, sans attendre le serveur
function M.impact(point, normale, part, locale)
	local mdl = part and part:FindFirstAncestorOfClass("Model")
	if not mdl or etat[mdl] or mdl:GetAttribute("Explose") then return end
	sonImpact(point)
	effetsImpact(point, normale)
	if locale then
		task.delay(reglage("MECHE"), function()
			if mdl.Parent and not etat[mdl] and not mdl:GetAttribute("Explose") then exploser(mdl, nil, true) end
		end)
	end
end

-- le serveur annonce l'explosion (au moment exact où elle a lieu chez lui) : on la joue tout de suite, sauf si on
-- l'a déjà jouée (prédiction du tireur)
function M.serveur(mdl, centre)
	if typeof(mdl) ~= "Instance" or not mdl:IsA("Model") then return end
	exploser(mdl, typeof(centre) == "Vector3" and centre or nil, false)
end

return M
