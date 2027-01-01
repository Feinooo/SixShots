--[[
	SIX SHOTS — OUTILS DES SKINS « PREMIUM » (2026-12-22 : Dawnlotus, Reckoning).
	ModuleScript « OutilsPremium » dans ReplicatedStorage. Ce que les deux skins ont en commun, écrit une seule fois :
	  - petites courbes d'animation ;
	  - pièces, émetteurs, clones des objets d'effets (ReplicatedStorage.<Skin>Effets) ;
	  - banque de sons (fichiers maison + secours sous licence) ;
	  - mécanique du revolver en vue FPS (barillet indexé, 6 cartouches, détente) ;
	  - base d'un finisher (corps de la victime, sol, murs autour, volume selon la distance).
	Rien ici ne touche au jeu : tout est local et purement visuel ou sonore.
]]
local M = {}

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local Debris = game:GetService("Debris")

local joueur = Players.LocalPlayer

---------------------------------------------------------------------------
-- COURBES
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function doux(x) return x * x * (3 - 2 * x) end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function cloche(x, a, b) return math.sin(math.pi * seg(x, a, b)) end
-- impulsion : monte en `m` s, redescend en `d` s ; x = temps depuis le départ
local function pic(x, m, d)
	if x <= 0 then return 0 end
	if x < m then return out3(x / m) end
	return 1 - doux(math.clamp((x - m) / d, 0, 1))
end
local function autour(p, rot) return CFrame.new(p) * rot * CFrame.new(-p) end
local function hasard(a, b) return a + math.random() * (b - a) end
local function nombre(a, b) return NumberRange.new(a, b) end
local function suite(...)
	local pts, args = {}, { ... }
	for i = 1, #args, 2 do table.insert(pts, NumberSequenceKeypoint.new(args[i], args[i + 1])) end
	return NumberSequence.new(pts)
end
local function couleurs(...)
	local pts, args = {}, { ... }
	for i = 1, #args, 2 do table.insert(pts, ColorSequenceKeypoint.new(args[i], args[i + 1])) end
	return ColorSequence.new(pts)
end
M.seg, M.out3, M.in2, M.doux, M.outBack, M.cloche, M.pic, M.autour = seg, out3, in2, doux, outBack, cloche, pic, autour
M.hasard, M.nombre, M.suite, M.couleurs = hasard, nombre, suite, couleurs

-- vrai une seule fois par valeur (« ce tir », « cette recharge »...)
function M.unique(w, cle, valeur)
	if valeur == nil or w.faits[cle] == valeur then return false end
	w.faits[cle] = valeur
	return true
end
function M.emettre(e, n)
	if e and n and n >= 1 then e:Emit(math.floor(n)) end
end
function M.regler(e, rate)
	if not e then return end
	rate = math.floor(rate or 0)
	if e.Rate ~= rate then e.Rate = rate end
	local actif = rate > 0
	if e.Enabled ~= actif then e.Enabled = actif end
end

---------------------------------------------------------------------------
-- PIÈCES ET ÉMETTEURS
---------------------------------------------------------------------------
local function inerte(p)
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	return p
end
M.inerte = inerte
function M.piece(taille, cf, couleur, matiere, parent, forme)
	local p = inerte(Instance.new("Part"))
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = matiere or Enum.Material.Neon
	p.Parent = parent
	return p
end
function M.hote(cf, taille, parent)
	local p = M.piece(taille or Vector3.one * 0.2, cf, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic, parent)
	p.Transparency = 1
	return p
end
function M.emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end
function M.lumiere(parent, couleur, portee)
	local l = Instance.new("PointLight")
	l.Color = couleur
	l.Range = portee
	l.Brightness = 0
	l.Shadows = false
	l.Parent = parent
	return l
end

-- OBJETS D'EFFETS (modèle Blender à couleurs de sommet) : chaque pièce est rangée avec sa place par rapport aux repères
-- Marqueur_Origine / _Haut / _Avant (avant = -Z ici). Renvoie { [nom] = { src, rel, taille } } et les autres repères
-- (positions dans ce même cadre), ou nil si le modèle n'est pas là.
function M.gabarits(modele)
	local function trouver(nom)
		local m = modele and modele:FindFirstChild(nom, true)
		return m and m:IsA("BasePart") and m.Position or nil
	end
	local o, h, a = trouver("Marqueur_Origine"), trouver("Marqueur_Haut"), trouver("Marqueur_Avant")
	if not (o and h and a) then return nil end
	local metre = (h - o).Magnitude
	local haut = (h - o).Unit
	local avant = a - o
	avant = (avant - haut * avant:Dot(haut)).Unit
	local cadre = CFrame.fromMatrix(o, avant:Cross(haut), haut, -avant)
	local pieces, reperes = {}, {}
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") then
			local rel = cadre:ToObjectSpace(d.CFrame)
			rel = CFrame.new(rel.Position / metre) * rel.Rotation
			if string.sub(d.Name, 1, 9) == "Marqueur_" then
				reperes[string.sub(d.Name, 10)] = rel.Position
			else
				pieces[d.Name] = { src = d, rel = rel, taille = d.Size / metre }
			end
		end
	end
	return pieces, reperes
end
-- charge d'avance les maillages d'un modèle et des images (sinon les pièces arrivent en retard au tout premier finisher)
function M.precharger(modele, images)
	local liste = { modele }
	for _, id in pairs(images or {}) do
		if type(id) == "string" then
			local d = Instance.new("Decal")
			d.Texture = id
			table.insert(liste, d)
		end
	end
	game:GetService("ContentProvider"):PreloadAsync(liste)
end
-- (2027-01-01) l'image est-elle vraiment là ? Posée trop tôt sur une pièce (TextureID), Roblox l'affiche toute grise
function M.prete(id)
	local ok, s = pcall(function() return game:GetService("ContentProvider"):GetAssetFetchStatus(id) end)
	return not ok or s == Enum.AssetFetchStatus.Success
end
-- clone une pièce d'effet : { p, g, k } ; M.pose la place (échelle k : nombre, ou Vector3 dans le cadre de l'objet)
function M.cloner(gabarits, nom, parent, props)
	local g = gabarits and gabarits[nom]
	if not g then return nil end
	local c = inerte(g.src:Clone())
	for _, x in ipairs(c:GetChildren()) do
		if not x:IsA("SurfaceAppearance") then x:Destroy() end
	end
	for k, v in pairs(props or {}) do c[k] = v end
	c.CFrame = CFrame.new(0, -5000, 0)
	c.Parent = parent
	return { p = c, g = g, k = nil }
end
-- (la taille n'est réécrite que si elle change : c'est ce qui coûte)
function M.pose(f, e, cf, k)
	if not e then return end
	k = math.max(k or 1, 0.001)
	if e.k == nil or math.abs(e.k - k) > 0.002 * k then
		e.k = k
		e.p.Size = e.g.taille * k
	end
	table.insert(f.bulkP, e.p)
	table.insert(f.bulkC, cf * CFrame.new(e.g.rel.Position * k) * e.g.rel.Rotation)
end
function M.voir(e, transparence)
	if e and e.p.Transparency ~= transparence then e.p.Transparency = transparence end
end

---------------------------------------------------------------------------
-- SONS : une banque par skin. ids = { cle = "rbxassetid://...", kills = {...} } ; secours = { cle = { { moment, id, volume,
-- hauteur, durée } ... } } joué tant que le fichier maison n'est pas chargé (sons sous licence déjà dans le jeu)
---------------------------------------------------------------------------
M.PSE = {
	CLUNK = "rbxassetid://9125626478", CLAC = "rbxassetid://16480551554", CLIC = "rbxassetid://9116785204",
	WHOOSH = "rbxassetid://9119467553",
}
local function valide(id) return type(id) == "string" and id ~= "" and id ~= "rbxassetid://0" end
local partages = {} -- (2026-12-23) un son chargé sert à toutes les couleurs du skin : pas de premier essai muet
function M.banque(nom, ids, vol, secours)
	local B = { ids = ids }
	local dossier = SoundService:FindFirstChild(nom .. "Cache")
	if not dossier then
		dossier = Instance.new("Folder")
		dossier.Name = nom .. "Cache"
		dossier.Parent = SoundService
	end
	local modeles = partages[nom] or {}
	partages[nom] = modeles
	local function modele(id)
		local m = modeles[id]
		if not (m and m.Parent) then
			m = Instance.new("Sound")
			m.SoundId = id
			m.Volume = 0
			m.Parent = dossier
			modeles[id] = m
		end
		return m
	end
	task.spawn(function()
		local liste = {}
		for _, id in pairs(ids) do
			for _, x in ipairs(type(id) == "table" and id or { id }) do
				if valide(x) then table.insert(liste, modele(x)) end
			end
		end
		for _, id in pairs(M.PSE) do table.insert(liste, modele(id)) end
		pcall(function() ContentProvider:PreloadAsync(liste) end)
	end)
	function B.pret(id)
		if not valide(id) then return false end
		local m = modele(id)
		return m.IsLoaded and m.TimeLength > 0
	end
	-- (parent : le dossier d'un finisher, pour que le son s'arrête avec lui si le serveur refuse le kill)
	function B.jouer(id, volume, vitesse, vie, parent)
		local s = modele(id):Clone()
		s.Name = nom
		s.Volume = volume
		s.PlaybackSpeed = vitesse or 1
		s.Parent = parent or SoundService
		s:Play()
		Debris:AddItem(s, vie or 4)
		return s
	end
	function B.couper(s, fondu)
		if s and s.Parent then
			TweenService:Create(s, TweenInfo.new(fondu or 0.08), { Volume = 0 }):Play()
			Debris:AddItem(s, (fondu or 0.08) + 0.05)
		end
	end
	-- son d'une animation (sortie, recharge, inspection, attente) : coupé avec elle
	function B.anim(w, cle, volume, vitesse, vie)
		if w.pistes[cle] then
			for _, s in ipairs(w.pistes[cle]) do B.couper(s, 0.05) end
		end
		local pistes = {}
		w.pistes[cle] = pistes
		if B.pret(ids[cle]) then
			table.insert(pistes, B.jouer(ids[cle], (vol[cle] or 1) * volume, vitesse, vie))
			return
		end
		-- (2026-12-23) pas encore chargé et rien pour le remplacer : il part dès qu'il arrive, calé sur le geste (avant : silence)
		if not secours[cle] and valide(ids[cle]) then
			task.spawn(function()
				local t0 = os.clock()
				pcall(function() ContentProvider:PreloadAsync({ modele(ids[cle]) }) end)
				local retard = (os.clock() - t0) * (vitesse or 1)
				if w.pistes[cle] ~= pistes or retard > 1.2 or not B.pret(ids[cle]) then return end
				local son = B.jouer(ids[cle], (vol[cle] or 1) * volume, vitesse, vie)
				son.TimePosition = retard
				table.insert(pistes, son)
			end)
			return
		end
		for _, s in ipairs(secours[cle] or {}) do
			task.delay(s[1] / (vitesse or 1), function()
				if w.pistes[cle] ~= pistes then return end -- animation coupée entre-temps
				local son = B.jouer(s[2], s[3] * volume, s[4], s[5] + 0.3)
				task.delay(s[5], B.couper, son, 0.12)
				table.insert(pistes, son)
			end)
		end
	end
	function B.arreter(w, cle, fondu)
		if w.pistes[cle] then
			for _, s in ipairs(w.pistes[cle]) do B.couper(s, fondu or 0.1) end
			w.pistes[cle] = nil
		end
	end
	-- son ponctuel (tir à vide...)
	function B.son(cle, volume, vitesse)
		if B.pret(ids[cle]) then
			B.jouer(ids[cle], (vol[cle] or 1) * (volume or 0.8), vitesse or 1, 3)
			return true
		end
		for _, s in ipairs(secours[cle] or {}) do
			task.delay(s[1], function() B.jouer(s[2], s[3] * (volume or 0.8), s[4], s[5] + 0.3) end)
		end
		return secours[cle] ~= nil
	end
	-- série de kills de la partie : 1 -> 5, puis le 5e un cran plus haut à chaque kill (retombe à chaque palier de 5) ;
	-- jamais deux sons de kill l'un sur l'autre
	local pisteKill
	function B.kill(rang, volume)
		local n = math.max(1, math.floor(tonumber(rang) or 1))
		local id = ids.kills and ids.kills[math.min(n, 5)]
		if pisteKill then B.couper(pisteKill, 0.05) end
		if B.pret(id) then
			pisteKill = B.jouer(id, (vol.kill or 1.25) * (n >= 5 and 1.15 or 1) * (volume or 0.8), (n <= 5 or n % 5 == 0) and 1 or (1 + 0.03 * (n % 5)), 3)
		else
			pisteKill = B.jouer(M.PSE.CLUNK, 0.7 * (volume or 0.8), 0.75 + 0.08 * math.min(n, 6), 1.6)
		end
		return true
	end
	-- le même son en 3D (tir d'un autre joueur)
	function B.distant(cle, position, volume)
		if not B.pret(ids[cle]) then return false end
		local a = Instance.new("Attachment")
		a.WorldPosition = position
		a.Parent = workspace.Terrain
		local s = modele(ids[cle]):Clone()
		s.Name = nom .. "Distant"
		s.Volume = volume
		s.PlaybackSpeed = 0.98 + math.random() * 0.04
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = 18
		s.RollOffMaxDistance = 300
		s.Parent = a
		s:Play()
		Debris:AddItem(a, 1.6)
		return true
	end
	return B
end
-- réglage « effets » du joueur (0..1), pour les sons joués hors de ClientJeu
function M.volumeEffets()
	local brut = joueur and joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

---------------------------------------------------------------------------
-- MÉCANIQUE DU REVOLVER (vue FPS) : la même que les autres revolvers du jeu, purement visuelle
---------------------------------------------------------------------------
-- barillet indexé de 60° à chaque tir (petit dépassement puis calage) ; renvoie son angle
function M.barillet(w, etat, t)
	w.angle = w.angle or 0
	if etat.tir and etat.tir > 0 and etat.tir ~= w.tirIndex then
		w.tirIndex = etat.tir
		w.anglePrec = w.angle
		w.angle += math.rad(60)
	end
	if w.tirIndex then
		local d = t - w.tirIndex
		if d >= 0 and d < 0.16 then
			return w.anglePrec + (w.angle - w.anglePrec) * outBack(seg(d, 0.015, 0.135), 1.15)
		end
	end
	return w.angle
end
-- détente tirée puis relâchée (degrés)
function M.detente(dt)
	if dt < 0 or dt > 0.34 then return 0 end
	local f = dt * 60
	return 26 * seg(f, 0, 1.2) * (1 - out3(seg(f, 2.8, 10)))
end
-- range les 6 pièces « <prefixe>1..6 » par chambre (0 = en haut, dans le sens du barillet) ; false si elles n'y sont pas
function M.chambres(info, centre, prefixe)
	local chambres, n = {}, 0
	for i = 1, 6 do
		local piece = info.pieces[prefixe .. i]
		if not (piece and piece.p and piece.o) then return false end
		local d = piece.o.Position - centre
		local plan = Vector3.new(d.X, d.Y, 0)
		if plan.Magnitude < 1e-4 then return false end
		local k = math.floor((90 - math.deg(math.atan2(d.Y, d.X))) / 60 + 0.5) % 6
		if chambres[k] then return false end
		chambres[k] = { piece = piece, c0 = piece.o.Position, radial = plan.Unit, r = plan.Magnitude }
		n += 1
	end
	return n == 6 and chambres or false
end
-- chambre k : combien de tirs avant elle ? (0 = la prochaine à tirer) ; tirée si >= balles restantes
function M.tiree(w, etat, k)
	local n = math.floor((w.angle or 0) / math.rad(60) + 0.5)
	local tirees = math.clamp(6 - math.floor(tonumber(etat.balles) or 6), 0, 6)
	return ((n - 1 - k) % 6) < tirees, (k - n) % 6
end
-- CARTOUCHES : visibles tant qu'elles ne sont pas tirées ; à la recharge elles sortent (R.ejection -> R.cache) puis les 6
-- neuves rentrent une par une (R.chargement + j x R.pas). sortie(ch, k, tau) -> décalage, rotation, transparence
local ARRIERE = Vector3.new(0, 0, 1)
function M.cartouches(w, etat, t, cfBar, ex, R, sortie)
	local duree = etat.rechargeDuree or 2
	local p = etat.recharge and math.clamp((t - etat.recharge) / duree, 0, 1) or nil
	for k = 0, 5 do
		local ch = w.cartouches[k]
		local tiree, rang = M.tiree(w, etat, k)
		local tr, decal, tourne = 0, nil, nil
		if p and p >= R.ejection then
			if p < R.cache then
				decal, tourne, tr = sortie(ch, k, (p - R.ejection) * duree)
			else
				local cale = R.chargement + rang * R.pas
				if p < cale - R.glisse then
					tr = 1
				elseif p < cale then
					decal = ARRIERE * (ch.r * 2.4 * (1 - out3((p - (cale - R.glisse)) / R.glisse)))
				end
			end
		elseif tiree then
			tr = 1
		end
		if ch.piece.p.Transparency ~= tr then ch.piece.p.Transparency = tr end
		if decal or tourne then
			ex[ch.piece.nom] = cfBar * CFrame.new(ch.c0 + (decal or Vector3.zero)) * (tourne or CFrame.identity) * CFrame.new(-ch.c0)
		end
	end
end
-- ajoute une pièce à la vue FPS : la boucle de ClientJeu la place comme les autres (o = place dans le repère de l'outil,
-- déplacée ensuite par la table renvoyée par offsets, sous son nom)
function M.ajouterPiece(vue, p, nom, o)
	inerte(p)
	p.Parent = vue.modele
	local piece = { p = p, o = o or CFrame.new(), nom = nom, role = "arme" }
	table.insert(vue.parts, piece)
	return piece
end
-- repère d'effet posé sur la copie de la poignée (son cadre = celui de l'outil, réduit par l'échelle de la vue FPS)
function M.repere(info, nom, pos)
	local poignee = info.pieces.Handle and info.pieces.Handle.p
	if not poignee then return nil, 1 end
	local ech = poignee.Size.X / 0.25 -- (la poignée de l'outil fait 0,25 stud)
	local a = Instance.new("Attachment")
	a.Name = nom
	a.Position = pos * ech
	a.Parent = poignee
	return a, ech
end

---------------------------------------------------------------------------
-- FINISHERS
---------------------------------------------------------------------------
-- rayons contre la map seulement (jamais les joueurs ni les effets)
local function paramsMap(modele, dossier, horsMap)
	local params = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes and not horsMap then
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { cartes }
	else
		params.FilterType = Enum.RaycastFilterType.Exclude
		local exclus = { modele, dossier, workspace.CurrentCamera }
		for _, j in ipairs(game:GetService("Players"):GetPlayers()) do table.insert(exclus, j.Character) end
		params.FilterDescendantsInstances = exclus
	end
	return params
end
function M.cacherCorps(modele)
	if not modele then return end
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Transparency = 1
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
		elseif d:IsA("Decal") then
			d.Transparency = 1
		elseif d:IsA("BillboardGui") then
			d.Enabled = false
		end
	end
end
-- le corps figé, prêt à être soulevé : membres (place de départ), visage, vêtements
local function lireCorps(modele)
	local corps = { membres = {}, decals = {}, bas = math.huge, haut = -math.huge }
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			corps.bas = math.min(corps.bas, d.Position.Y - d.Size.Y / 2)
			corps.haut = math.max(corps.haut, d.Position.Y + d.Size.Y / 2)
			table.insert(corps.membres, { p = d, cf0 = d.CFrame, t0 = d.Transparency, c0 = d.Color })
		elseif d:IsA("Decal") and d.Transparency < 0.95 then
			table.insert(corps.decals, { p = d, t0 = d.Transparency })
		end
	end
	return #corps.membres > 0 and corps or nil
end
-- déplace tout le corps d'un bloc (cf = déplacement appliqué autour de son centre)
function M.bougerCorps(f, cf)
	local c = CFrame.new(f.centre)
	local d = c * cf * c:Inverse()
	for _, m in ipairs(f.corps.membres) do
		if m.p.Parent then
			table.insert(f.bulkP, m.p)
			table.insert(f.bulkC, d * m.cf0)
		end
	end
end
function M.voile(f, couleur, contour)
	local hl = Instance.new("Highlight")
	hl.Adornee = f.modele
	hl.FillColor = couleur
	hl.OutlineColor = contour or couleur
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded -- jamais à travers un mur
	hl.Parent = f.dossier
	return hl
end
-- la map est-elle libre entre deux points ? (un décor caché par un mur n'est pas posé : rien ne dépasse derrière)
function M.libre(f, a, b)
	local d = b - a
	if d.Magnitude < 0.05 then return true end
	return workspace:Raycast(a, d, f.params) == nil
end
-- (2027-01-02) ÉQUITÉ : l'effet cache-t-il un adversaire VIVANT que cet écran verrait sans lui ? `passe(p)` dit si le trait de l'oeil (f.cam) au
-- point p traverse l'effet. Un rayon contre la map seulement dans ce cas : celui qui est déjà caché par un mur ne compte pas, l'effet ne trahit
-- donc personne. Un corps invisible ne compte pas non plus : chez le tireur, la victime d'une mort prédite (Finishers) est cachée mais
-- « vivante » jusqu'à la réponse du serveur.
local VISIBLES = { "UpperTorso", "LowerTorso", "Head", "Torso" }
function M.adversaireDerriere(f, passe)
	local function cache(perso)
		if not perso or perso == f.modele then return false end
		local h, racine = perso:FindFirstChildWhichIsA("Humanoid"), perso:FindFirstChild("HumanoidRootPart")
		if not racine or (h and h.Health <= 0) then return false end
		local vu = false
		for _, nom in ipairs(VISIBLES) do
			local p = perso:FindFirstChild(nom)
			vu = vu or (p ~= nil and p:IsA("BasePart") and p.Transparency < 1)
		end
		if not vu then return false end
		for _, y in ipairs({ 1.5, -0.5 }) do
			local p = racine.Position + Vector3.new(0, y, 0)
			if passe(p) and M.libre(f, f.cam, p) then return true end
		end
		return false
	end
	for _, j in ipairs(Players:GetPlayers()) do
		if j ~= joueur and cache(j.Character) then return true end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	for _, b in ipairs(bots and bots:GetChildren() or {}) do
		if b:IsA("Model") and cache(b) then return true end
	end
	return false
end
local DIRECTIONS = {}
for i = 0, 15 do
	local a = i / 16 * math.pi * 2
	DIRECTIONS[i + 1] = Vector3.new(math.cos(a), 0, math.sin(a))
end
-- un cercle posé au sol (étang, balance...) : on l'écarte des murs et des bords, puis on réduit son rayon à ce qui tient
-- vraiment. Renvoie son centre (au sol), son rayon et la distance libre dans chacune des 16 directions.
function M.placerCercle(f, centre, rayon, ecartMax)
	local y = f.ySol + 0.6
	local function distances(c, portee)
		local l, mini = {}, portee
		for i, d in ipairs(DIRECTIONS) do
			local r = portee
			for _, h in ipairs({ 0, 2.4 }) do
				local res = workspace:Raycast(Vector3.new(c.X, y + h, c.Z), d * portee, f.params)
				if res then r = math.min(r, res.Distance) end
			end
			-- un vide ou une marche sous le bord : le cercle s'arrête avant
			while r > 1 do
				local s = workspace:Raycast(Vector3.new(c.X, y, c.Z) + d * (r - 0.15), Vector3.new(0, -1.6, 0), f.params)
				if s and math.abs(s.Position.Y - f.ySol) < 0.5 then break end
				r -= 1
			end
			r = math.max(r, 0.5)
			l[i] = r
			mini = math.min(mini, r)
		end
		return l, mini
	end
	local c = Vector3.new(centre.X, f.ySol, centre.Z)
	local l, mini = distances(c, rayon)
	if mini < rayon - 0.05 then
		local pousse = Vector3.zero
		for i, d in ipairs(DIRECTIONS) do pousse -= d * (rayon - l[i]) end
		pousse = pousse / 5
		if pousse.Magnitude > (ecartMax or 2) then pousse = pousse.Unit * (ecartMax or 2) end
		if pousse.Magnitude > 0.1 and M.libre(f, c + Vector3.new(0, 0.6, 0), c + pousse + Vector3.new(0, 0.6, 0)) then
			local l2, mini2 = distances(c + pousse, rayon)
			if mini2 > mini then c, l, mini = c + pousse, l2, mini2 end
		end
	end
	return c, math.max(mini - 0.1, 1.2), l
end
-- distance libre dans une direction à plat, d'après la liste rendue par placerCercle (la plus petite des 2 voisines)
function M.libreVers(l, d)
	local i = math.atan2(d.Z, d.X) / (math.pi * 2) * 16 % 16
	local a = math.floor(i)
	return math.min(l[a % 16 + 1], l[(a + 1) % 16 + 1])
end
-- LUMIÈRE d'un finisher : sa portée s'arrête au mur (ou plafond) le plus proche, sinon elle éclaire l'autre face et trahit
-- le kill (les ombres ne l'arrêtent pas sur nos maps : vérifié sur GRIDLOCK). Mesurée au-dessus des caisses.
function M.lumiereFinisher(f, hote, couleur, portee)
	local l = M.lumiere(hote, couleur, portee)
	local p = hote.Position
	local haut = workspace:Raycast(p, Vector3.new(0, portee, 0), f.params)
	local proche = haut and haut.Distance or portee
	if f.creux then proche = math.min(proche, p.Y - f.creux) end -- (elle éclairait le plafond de l'étage du dessous)
	p += Vector3.new(0, math.min(2.5, proche * 0.6), 0)
	for _, d in ipairs(DIRECTIONS) do
		local r = workspace:Raycast(p, d * proche, f.params)
		if r then proche = math.min(proche, r.Distance) end
	end
	l.Range = math.clamp(proche + 0.6, 2.5, portee)
	return l
end
-- 1 si le point est à l'ombre d'un décor de la map (hangar, couloir) : le finisher s'éclaire alors plus fort ; 0 sinon
function M.ombre(f, p)
	if f.horsMap then return 0 end
	local d = game:GetService("Lighting"):GetSunDirection()
	for _ = 1, 8 do
		local r = workspace:Raycast(p, d * 400, f.params)
		if not r then return 0 end
		-- (les murs invisibles des maps ne font pas d'ombre : on passe au travers)
		if not r.Instance:IsA("BasePart") or (r.Instance.Transparency < 0.5 and r.Instance.CastShadow) then return 1 end
		p = r.Position + d * 0.1
	end
	return 0
end
-- s'il y a un étage vide sous le sol (p = un point du sol) : la hauteur du dessous du plancher, sinon false. Rien ne doit
-- alors se voir en dessous (à ranger dans f.creux AVANT lumiereFinisher)
function M.creux(f, p)
	local bas = workspace:Raycast(p - Vector3.new(0, 0.3, 0), Vector3.new(0, -80, 0), f.params)
	if not bas then return false end
	local dessous = workspace:Raycast(bas.Position + Vector3.new(0, 0.05, 0), Vector3.new(0, 80, 0), f.params)
	return dessous ~= nil and dessous.Distance > 1.2 and dessous.Position.Y
end
-- ... et les particules ne traversent pas le plancher : elles partent vers le haut et retombent à peine
function M.retenir(f)
	if not f.creux then return end
	for _, e in ipairs(f.dossier:GetDescendants()) do
		if e:IsA("ParticleEmitter") then
			if e.SpreadAngle.X > 80 then e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Top, Vector2.new(70, 70) end
			if e.Acceleration.Y < 0 then e.Acceleration *= 0.3 end
		end
	end
end
-- hauteur libre au-dessus d'un point (plafond), plafonnée à `portee`
function M.plafond(f, p, portee)
	local r = workspace:Raycast(p, Vector3.new(0, portee, 0), f.params)
	return r and r.Distance or portee
end

-- BASE d'un finisher : lit le corps, le sol, la direction du tueur, le niveau de détail et le volume. C = la fiche du
-- finisher (FIN, SON...). nil si le corps n'est pas utilisable (Finishers cache alors le corps lui-même).
function M.finisher(nom, C, modele, impact, posTueur, serie, dossierParent, charge)
	if typeof(modele) ~= "Instance" then return nil end
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso") or modele:FindFirstChild("HumanoidRootPart")
	local corps = torse and lireCorps(modele)
	if not corps then return nil end
	local cam = workspace.CurrentCamera
	local pT = torse.Position
	local distance = cam and (cam.CFrame.Position - pT).Magnitude or 0
	local tueurIci = typeof(posTueur) == "Vector3" and cam and (cam.CFrame.Position - posTueur).Magnitude < 8
	local f = {
		t0 = os.clock(), modele = modele, C = C, serie = serie, corps = corps, fin = C.FIN,
		plus = math.clamp(serie - 5, 0, 5), -- chaque kill après le 5e agrandit un peu l'effet
		lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1),
		vitesse = math.clamp(tonumber(joueur and joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		volume = M.volumeEffets() * (tueurIci and 1 or math.clamp(1 - (distance - 25) / 250, 0.25, 0.85)),
		bas = corps.bas, haut = corps.haut, centre = Vector3.new(pT.X, (corps.bas + corps.haut) / 2, pT.Z),
		bulkP = {}, bulkC = {}, faits = {},
	}
	f.impact = (typeof(impact) == "Vector3") and impact or f.centre
	f.dossier = Instance.new("Folder")
	f.dossier.Name = nom
	f.dossier.Parent = dossierParent or workspace
	f.params = paramsMap(modele, f.dossier)
	local sol = workspace:Raycast(pT, Vector3.new(0, -14, 0), f.params)
	if not sol then
		-- pas de map dessous (vitrine du lobby) : le sol et les murs sont ceux du décor autour
		f.params = paramsMap(modele, f.dossier, true)
		f.horsMap = true
		sol = workspace:Raycast(pT, Vector3.new(0, -14, 0), f.params)
	end
	f.ySol = sol and sol.Position.Y or corps.bas
	-- direction tueur -> victime, à plat
	local away = Vector3.new(0, 0, 1)
	local d = (typeof(posTueur) == "Vector3") and Vector3.new(pT.X - posTueur.X, 0, pT.Z - posTueur.Z)
		or (cam and cam.CFrame.LookVector * Vector3.new(1, 0, 1)) or away
	if d.Magnitude > 0.1 then away = d.Unit end
	f.away, f.cote = away, away:Cross(Vector3.yAxis).Unit
	return f
end
-- une image : f.bulkP / f.bulkC sont vidés puis appliqués d'un coup
function M.image(f, dessiner, t, dt)
	table.clear(f.bulkP)
	table.clear(f.bulkC)
	dessiner(f, t, dt)
	if #f.bulkP > 0 then workspace:BulkMoveTo(f.bulkP, f.bulkC, Enum.BulkMoveMode.FireCFrameChanged) end
end

return M
