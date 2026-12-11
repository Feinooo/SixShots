--[[
	SIX SHOTS — LOBBY : OUVERTURE D'UNE CAISSE (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11,
	mission LOBBY. Contrat : docs/lobby/CONTRAT_UI.md (agent E2). Notes : docs/lobby/UI_E2.md.

	LE grand moment du jeu, en plein écran par-dessus les menus (ce n'est pas un panneau) :
	  1. la caisse (modèle 3D ReplicatedStorage.LobbyCaisses.<id> : Corps / Couvercle / Serrure / Neon_* / marqueurs,
	     voir docs/lobby/CONTRAT_CAISSES_ICONES.md ; sinon son image S.img("caisse_<id>") ; sinon une caisse dessinée)
	     tremble 3 fois, de plus en plus fort (son Caisse_Secousse) ;
	  2. ses néons, d'abord blancs, montent l'échelle des raretés couleur par couleur (Roulette_Tic) et s'arrêtent
	     sur la vraie couleur au dernier moment ;
	  3. le couvercle saute (Caisse_Ouverture), la serrure s'envole, éclat de lumière de la couleur de la rareté ;
	  4. l'objet jaillit en grand et tourne (aperçu 3D), sa rareté, son nom (Revele_<Rareté>), « NEW! » ou
	     « DUPLICATE +220 COINS » (Doublon). Plus c'est rare, plus c'est grand : rayons, particules, tremblement.
	     HOLLYQUILL : écran LIMITED (dégradé rouge / or / vert, neige, étincelles sur les carillons, et la marque
	     « CHRISTMAS 2026  #37 / 100 » qui tombe sur la grosse cloche finale du son).
	  On passe l'animation en touchant l'écran (ou Échap) après la 1re seconde. Boutons EQUIP, OPEN ANOTHER (+ ODDS
	  quand c'est payant), CLOSE.
	Sons calés sur les instants mesurés dans audio/lobby/SONS.md : Standard à Epic, l'objet apparaît sur la 1re note ;
	Legendary : son lancé 0,23 s avant (le « TAAA ») ; Mythic : 0,61 s avant (l'explosion) ; Limited : 0,80 s avant
	(l'accord), grosse cloche à 2,45 s.
	+ le bandeau doré « maya2093 unboxed HOLLYQUILL #37 / 100! » pour tout le serveur (événement « annonce »).

	API : M.jouer(res, opts) ; res = résultat de l'action Ouvrir { caisse, id, rarete, doublon, pieces, numero } ;
	      opts = { mode = "pieces" | "gratuite" } (facultatif). Pendant un match (ou si une autre ouverture est à
	      l'écran), l'ouverture attend son tour. M.enCours() -> vrai si une ouverture est à l'écran.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et, P, T

---------------------------------------------------------------------------
-- RÉGLAGES DE LA MISE EN SCÈNE
---------------------------------------------------------------------------
local Z_SCENE = 70          -- au-dessus des panneaux (30-33), sous la confirmation (80) et le toast (90)
local Z_BANDEAU = 74        -- bandeau d'annonce d'un HOLLYQUILL
local Y_ANNONCE_LOBBY = 194 -- sous le bloc PLAY / RANKED du Hud et sous le bandeau de file du classé
local Y_ANNONCE_MATCH = 196 -- sous le classement du haut et le bandeau du HUD de combat
local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local BLANC_NEON = Color3.fromRGB(236, 242, 255)
local OR = Color3.fromRGB(255, 196, 70)
-- néons posés sur le couvercle (ils tournent avec lui) : « suit » des fiche.json de blender/lobby/caisses/<Id>/.
-- Un néon enfant du Couvercle, ou avec l'attribut Suit = "Couvercle", le suit aussi.
local SUIT_COUVERCLE = { Neon_Gemme = true, Neon_Bandes_C = true }
local SON_REVELE = {
	STANDARD = "Revele_Standard", UNCOMMON = "Revele_Uncommon", RARE = "Revele_Rare", EPIC = "Revele_Epic",
	LEGENDARY = "Revele_Legendary", MYTHIC = "Revele_Mythic", LIMITED = "Revele_Limited",
}
-- avance du son de révélation sur l'apparition de l'objet (s) : sa montée joue avant (audio/lobby/SONS.md)
local AVANCE_SON = { LEGENDARY = 0.23, MYTHIC = 0.61, LIMITED = 0.80 }
-- par rang de rareté (1 = STANDARD ... 7 = LIMITED)
local NB_RAYONS = { 0, 0, 6, 8, 10, 12, 14 }
local TREMBLEMENT = { 0, 2, 4, 7, 11, 15, 20 }
local DELAI_BOUTONS = { 1.1, 1.0, 1.0, 1.15, 1.35, 1.6, 2.3 }
-- échelle des couleurs (suspense) : 1er tic, puis écart qui grandit (une roue qui ralentit)
local ECHELLE_DEBUT, ECHELLE_PAS, ECHELLE_FREIN = 1.7, 0.16, 0.02
-- instants du son LIMITED (depuis son début) : carillons et grosse cloche finale
local CARILLONS_LIMITED = { 1.094, 1.249, 1.388, 1.522, 1.700, 1.881, 2.061 }
local CLOCHE_LIMITED = 2.453
-- centre de la scène (hauteur, en fraction de l'écran) : la caisse, puis l'objet
local Y_CENTRE = 0.43

local scene = nil      -- la mise en scène à l'écran (une seule à la fois)
local attente = {}     -- ouvertures en attente : { res, opts }
local mesNumeros = {}  -- numéros d'exemplaires sortis de MES caisses (pas de bandeau d'annonce pour moi)
local bandeauActuel = nil
local fermer           -- (déclarée plus bas)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- joue un son sans jamais casser l'animation (son absent, erreur...) ; renvoie le Sound ou nil
local function son(nom, vitesse, volume)
	local ok, s = pcall(S.son, nom, vitesse, volume)
	return ok and s or nil
end

local function infoRarete(id)
	return C.RARETE[id or ""] or C.RARETES[1]
end

-- couleur de la lumière d'une rareté (LIMITED : or ; son dégradé est peint à part)
local function lumiere(r)
	return r.degrade and OR or r.couleur
end

local function outBack(k)
	local c1 = 1.70158
	local c3 = c1 + 1
	return 1 + c3 * (k - 1) ^ 3 + c1 * (k - 1) ^ 2
end

-- rouge / or / vert sapin qui défilent (néons du LIMITED)
local function couleurDegrade(t)
	local d = C.RARETE.LIMITED and C.RARETE.LIMITED.degrade
	if not d then return OR end
	local x = (t * 1.3) % #d
	local i = math.floor(x)
	return d[i + 1]:Lerp(d[(i + 1) % #d + 1], x - i)
end

---------------------------------------------------------------------------
-- PARTICULES 2D
---------------------------------------------------------------------------
-- o = { depart, arrivee (UDim2), couleur, taille, rond, duree, tour, fin (taille finale, x), transp, style }
local function particule(sc, o)
	if sc.fini or sc.nbPart > 180 then return end
	sc.nbPart += 1
	local taille = o.taille or 10
	local p = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = o.depart, Size = UDim2.fromOffset(taille, taille),
		BackgroundColor3 = o.couleur or BLANC, BackgroundTransparency = o.transp or 0, Rotation = math.random(0, 89) })
	if o.rond then S.arrondi(p, taille) end
	local duree = o.duree or 0.9
	local fin = o.fin or 0.3
	S.tween(p, duree, { Position = o.arrivee, BackgroundTransparency = 1, Rotation = p.Rotation + (o.tour or 180),
		Size = UDim2.fromOffset(taille * fin, taille * fin) }, o.style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.delay(duree + 0.05, function()
		p:Destroy()
		sc.nbPart -= 1
	end)
end

-- gerbe de n particules qui partent du point (cx, cy) (fractions de l'écran)
local function eclat(sc, n, couleurs, force, cx, cy)
	cx, cy = cx or 0.5, cy or Y_CENTRE
	for i = 1, n do
		local a = math.random() * math.pi * 2
		local d = (130 + math.random() * 330) * (force or 1)
		particule(sc, {
			depart = UDim2.fromScale(cx, cy), arrivee = UDim2.new(cx, math.cos(a) * d, cy, math.sin(a) * d),
			couleur = couleurs[(i % #couleurs) + 1], taille = math.random(6, 15), rond = (i % 3 == 0),
			duree = 0.55 + math.random() * 0.75, tour = math.random(-240, 240),
		})
	end
end

-- petite étincelle qui brille autour de l'objet (raretés LEGENDARY et plus)
local function etincelle(sc)
	local a = math.random() * math.pi * 2
	local d = 120 + math.random() * 280
	local x, y = math.cos(a) * d, math.sin(a) * d * 0.62
	particule(sc, { depart = UDim2.new(0.5, x, Y_CENTRE, y), arrivee = UDim2.new(0.5, x * 1.12, Y_CENTRE, y * 1.12 - 24),
		couleur = (math.random() < 0.5) and BLANC or sc.couleurEtincelle, taille = math.random(5, 11), duree = 0.75, tour = 90, fin = 0.1 })
end

-- flocon de neige (LIMITED)
local function flocon(sc)
	local x = math.random()
	particule(sc, { depart = UDim2.new(x, 0, 0, -12), arrivee = UDim2.new(x, math.random(-70, 70), 1, 12), couleur = BLANC,
		transp = 0.1, taille = math.random(4, 10), rond = true, duree = 2.4 + math.random() * 1.8, tour = 0, fin = 0.9,
		style = Enum.EasingStyle.Linear })
end

---------------------------------------------------------------------------
-- LUMIÈRE : halo (cercles concentriques), rayons qui tournent, éclair plein écran
---------------------------------------------------------------------------
local function creerHalo(sc)
	local h = S.cadre(sc.monde, { Name = "Halo", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE),
		Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 2 })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.75
	ech.Parent = h
	sc.halo, sc.haloEch, sc.haloCercles = h, ech, {}
	for i, def in ipairs({ { 820, 0.95 }, { 600, 0.91 }, { 430, 0.87 }, { 280, 0.82 } }) do
		local c = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(def[1], def[1]), BackgroundColor3 = BLANC_NEON, BackgroundTransparency = 1, ZIndex = i })
		S.arrondi(c, def[1])
		table.insert(sc.haloCercles, { cadre = c, transp = def[2] })
	end
end

local function teinterHalo(sc, couleur, force, duree)
	for _, e in ipairs(sc.haloCercles) do
		local tr = 1 - (1 - e.transp) * (force or 1)
		S.tween(e.cadre, duree or 0.15, { BackgroundColor3 = couleur, BackgroundTransparency = math.clamp(tr, 0, 1) })
	end
end

local function creerRayons(sc, n, couleur)
	sc.rayons = {}
	if n <= 0 then return end
	local conteneur = S.cadre(sc.monde, { Name = "Rayons", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE),
		Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 1 })
	for i = 1, n do
		local base = (i - 1) * 180 / n
		local r = S.cadre(conteneur, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(2200, (i % 2 == 0) and 30 or 64), BackgroundColor3 = couleur, BackgroundTransparency = 1, Rotation = base })
		local g = Instance.new("UIGradient")
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.15), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = r
		table.insert(sc.rayons, { cadre = r, base = base })
	end
end

local function allumerRayons(sc, transparence, duree, couleur)
	for _, r in ipairs(sc.rayons) do
		local props = { BackgroundTransparency = transparence }
		if couleur then props.BackgroundColor3 = couleur end
		S.tween(r.cadre, duree or 0.3, props)
	end
end

local function flash(sc, couleur, force, duree)
	sc.flash.BackgroundColor3 = couleur
	sc.flash.BackgroundTransparency = 1 - (force or 0.8)
	S.tween(sc.flash, duree or 0.5, { BackgroundTransparency = 1 })
end

---------------------------------------------------------------------------
-- LA CAISSE EN 3D (ReplicatedStorage.LobbyCaisses.<id>)
---------------------------------------------------------------------------
local function modeleSource(id)
	local dossier = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	return dossier and dossier:FindFirstChild(id or "") or nil
end

local function sousNomme(d, racine, nom)
	local a = d.Parent
	while a and a ~= racine do
		if a.Name == nom then return true end
		a = a.Parent
	end
	return false
end

-- longueur d'une boîte (cf, taille) le long d'une direction
local function etendue(cf, taille, dir)
	return math.abs(cf.RightVector:Dot(dir)) * taille.X + math.abs(cf.UpVector:Dot(dir)) * taille.Y + math.abs(cf.LookVector:Dot(dir)) * taille.Z
end

-- copie la caisse et range ses pièces : corps (fixe), couvercle (tourne), serrure (s'envole), néons, marqueurs
local function copierCaisse(src)
	local m = Instance.new("Model")
	for _, ch in ipairs(src:GetChildren()) do
		local ok, copie = pcall(function() return ch:Clone() end)
		if ok and copie then copie.Parent = m end
	end
	local d3 = { modele = m, corps = {}, couvercle = {}, serrure = {}, neons = {}, marqueurs = {} }
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("ProximityPrompt") or d:IsA("Sound") or d:IsA("ParticleEmitter")
			or d:IsA("JointInstance") or d:IsA("WeldConstraint") then
			-- (soudures enlevées : chaque pièce est placée à la main, le couvercle ne doit pas entraîner le corps)
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			local nom = d.Name
			if string.sub(nom, 1, 8) == "Marqueur" then
				d.Transparency = 1
				d3.marqueurs[nom] = d
			elseif d.Transparency < 0.99 then
				local e = { part = d, base = d.CFrame }
				if nom == "Serrure" or sousNomme(d, m, "Serrure") then
					table.insert(d3.serrure, e)
				elseif nom == "Couvercle" or sousNomme(d, m, "Couvercle") or SUIT_COUVERCLE[nom] or d:GetAttribute("Suit") == "Couvercle" then
					table.insert(d3.couvercle, e)
				else
					table.insert(d3.corps, e)
				end
				if string.sub(nom, 1, 5) == "Neon_" then
					d.Material = Enum.Material.Neon
					d.Color = BLANC_NEON
					table.insert(d3.neons, d)
				end
			end
		end
	end
	return d3
end

-- repère de la caisse (centre, haut, avant, bas), charnière du couvercle (et son sens) et caméra 3/4
local function cadrerCaisse(d3, vp)
	local mk = d3.marqueurs
	local cfB, tailleB = d3.modele:GetBoundingBox()
	local centre = mk.Marqueur_Centre and mk.Marqueur_Centre.Position or cfB.Position
	local haut = Vector3.yAxis
	if mk.Marqueur_Dessous then
		local v = centre - mk.Marqueur_Dessous.Position
		if v.Magnitude > 0.05 then haut = v.Unit end
	end
	local avant = Vector3.zAxis -- (l'avant des caisses regarde +Z dans Roblox : fiche.json)
	if mk.Marqueur_Avant then
		local v = mk.Marqueur_Avant.Position - centre
		v -= haut * v:Dot(haut)
		if v.Magnitude > 0.05 then avant = v.Unit end
	end
	local lateral = haut:Cross(avant)
	local hauteur = math.max(0.5, etendue(cfB, tailleB, haut))
	local profondeur = math.max(0.5, etendue(cfB, tailleB, avant))
	d3.centre, d3.haut, d3.avant, d3.lateral, d3.hauteur = centre, haut, avant, lateral, hauteur
	d3.bas = mk.Marqueur_Dessous and mk.Marqueur_Dessous.Position or (centre - haut * (hauteur / 2))
	-- charnière : Marqueur_Charniere_A -> _B (sinon le bord arrière du haut)
	local A, B = mk.Marqueur_Charniere_A, mk.Marqueur_Charniere_B
	if A and B and (B.Position - A.Position).Magnitude > 0.05 then
		d3.pivot, d3.axe = A.Position, (B.Position - A.Position).Unit
	else
		d3.pivot, d3.axe = centre - avant * (profondeur / 2) + haut * (hauteur * 0.25), lateral
	end
	-- sens d'ouverture : le bord avant du couvercle doit MONTER (vérifié, quel que soit le sens de l'axe)
	local cc = centre + haut * (hauteur / 2) + avant * (profondeur * 0.25)
	if #d3.couvercle > 0 then
		local s = Vector3.zero
		for _, e in ipairs(d3.couvercle) do s += e.base.Position end
		cc = s / #d3.couvercle
	end
	local essai = (CFrame.new(d3.pivot) * CFrame.fromAxisAngle(d3.axe, math.rad(25)) * CFrame.new(-d3.pivot)) * cc
	d3.signe = ((essai - cc):Dot(haut) >= 0) and 1 or -1
	-- caméra : 3/4 face, un peu plongeante (on voit l'intérieur s'allumer) ; la caisse ~ la moitié de l'écran
	local cam = Instance.new("Camera")
	cam.FieldOfView = 34
	local d = (tailleB.Magnitude / 2) / math.tan(math.rad(17)) * 1.6
	local dir = (avant + lateral * 0.42 + haut * 0.5).Unit
	local cible = centre + haut * (hauteur * 0.1)
	cam.CFrame = CFrame.lookAt(cible + dir * d, cible, haut)
	cam.Parent = vp
	vp.CurrentCamera = cam
end

local function preparerCaisse3D(vp, id)
	local src = modeleSource(id)
	if not src then return nil end
	local d3 = copierCaisse(src)
	if #d3.corps + #d3.couvercle == 0 then
		d3.modele:Destroy()
		return nil
	end
	cadrerCaisse(d3, vp)
	d3.modele.Parent = vp
	d3.vp = vp
	return d3
end

-- w = roulis de la secousse (radians), saut = petit bond (0..1)
local function majCaisse3D(sc, t, w, saut)
	local d3 = sc.c3
	local glob = CFrame.new(d3.bas) * CFrame.fromAxisAngle(d3.avant, w) * CFrame.fromAxisAngle(d3.haut, w * 0.6)
		* CFrame.new(d3.haut * (saut * d3.hauteur * 0.14)) * CFrame.new(-d3.bas)
	local ang
	if sc.tPop then
		ang = math.rad(106) * outBack(math.clamp((t - sc.tPop) / 0.34, 0, 1))
	else
		ang = math.abs(w) * 0.9 -- le couvercle se soulève un peu à chaque secousse
	end
	local rotC = CFrame.new(d3.pivot) * CFrame.fromAxisAngle(d3.axe, ang * d3.signe) * CFrame.new(-d3.pivot)
	local globC = glob * rotC
	for _, e in ipairs(d3.corps) do e.part.CFrame = glob * e.base end
	for _, e in ipairs(d3.couvercle) do e.part.CFrame = globC * e.base end
	for _, e in ipairs(d3.serrure) do
		if sc.tPop then
			local s = t - sc.tPop
			if s < 0.7 then
				local p0 = e.base.Position
				local dep = d3.haut * (d3.hauteur * (2.6 * s - 4 * s * s)) + d3.avant * (d3.hauteur * 1.5 * s)
				local tour = CFrame.new(p0) * CFrame.fromAxisAngle(d3.lateral, s * 11) * CFrame.new(-p0)
				e.part.CFrame = glob * CFrame.new(dep) * tour * e.base
				e.part.Transparency = math.clamp((s - 0.2) / 0.3, 0, 1)
			end
		else
			e.part.CFrame = globC * e.base
		end
	end
end

---------------------------------------------------------------------------
-- LA CAISSE EN 2D (secours : son image, sinon une caisse dessinée)
---------------------------------------------------------------------------
local function creerCaisse2D(sc, c)
	local racine = Instance.new("CanvasGroup")
	racine.Name = "Caisse2D"
	racine.AnchorPoint = Vector2.new(0.5, 0.75)
	racine.Position = UDim2.fromScale(0.5, 0.5)
	racine.Size = UDim2.fromOffset(380, 600)
	racine.BackgroundTransparency = 1
	racine.Parent = sc.caisseCadre
	local d2 = { racine = racine }
	sc.c2 = d2
	d2.lueur = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 460), Size = UDim2.fromOffset(330, 330),
		BackgroundColor3 = BLANC_NEON, BackgroundTransparency = 0.82, ZIndex = 1 })
	S.arrondi(d2.lueur, 330)
	local couleur = c and c.couleur or T.accent
	local img = c and S.img("caisse_" .. c.id)
	if img then
		d2.image = S.image(racine, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 450),
			Size = UDim2.fromOffset(320, 320), ZIndex = 2 })
		d2.imageEch = Instance.new("UIScale")
		d2.imageEch.Parent = d2.image
		return
	end
	-- caisse dessinée : corps, planches, coins de métal, bande de néon, couvercle, serrure
	local corps = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 560), Size = UDim2.fromOffset(290, 170),
		BackgroundColor3 = couleur:Lerp(NOIR, 0.38), ZIndex = 2 })
	S.arrondi(corps, 12)
	S.contour(corps, 3, NOIR, 0)
	for i = 1, 2 do
		S.cadre(corps, { Position = UDim2.new(0, 0, i / 3, -2), Size = UDim2.new(1, 0, 0, 4), BackgroundColor3 = NOIR, BackgroundTransparency = 0.6, ZIndex = 3 })
	end
	for _, x in ipairs({ 0, 1 }) do
		local coin = S.cadre(corps, { AnchorPoint = Vector2.new(x, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.new(0, 24, 1, 0),
			BackgroundColor3 = Color3.fromRGB(72, 78, 96), ZIndex = 4 })
		S.arrondi(coin, 8)
	end
	d2.neon = S.cadre(corps, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 16), Size = UDim2.new(1, -64, 0, 12),
		BackgroundColor3 = BLANC_NEON, ZIndex = 5 })
	S.arrondi(d2.neon, 6)
	d2.couvercle = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 396), Size = UDim2.fromOffset(312, 64),
		BackgroundColor3 = couleur, ZIndex = 6 })
	S.arrondi(d2.couvercle, 12)
	S.contour(d2.couvercle, 3, NOIR, 0)
	S.cadre(d2.couvercle, { Position = UDim2.new(0, 0, 1, -14), Size = UDim2.new(1, 0, 0, 14), BackgroundColor3 = NOIR, BackgroundTransparency = 0.62, ZIndex = 7 })
	d2.serrure = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 396), Size = UDim2.fromOffset(46, 52),
		BackgroundColor3 = OR, ZIndex = 8 })
	S.arrondi(d2.serrure, 9)
	S.contour(d2.serrure, 3, NOIR, 0)
	local trou = S.cadre(d2.serrure, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.56), Size = UDim2.fromOffset(10, 20),
		BackgroundColor3 = Color3.fromRGB(46, 32, 10), ZIndex = 9 })
	S.arrondi(trou, 5)
end

local function majCaisse2D(sc, w, saut)
	local d2 = sc.c2
	d2.racine.Rotation = math.deg(w) * 1.2
	d2.racine.Position = UDim2.new(0.5, 0, 0.5, -saut * 40)
end

local function ouvrirCaisse2D(sc)
	local d2 = sc.c2
	S.tween(d2.lueur, 0.25, { BackgroundTransparency = 0.45, Size = UDim2.fromOffset(420, 420) })
	if d2.imageEch then
		d2.imageEch.Scale = 1.15
		S.tween(d2.imageEch, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	end
	if d2.couvercle then
		S.tween(d2.couvercle, 0.4, { Position = UDim2.new(0.5, 50, 0, 160), Rotation = 32 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		task.delay(0.4, function() if d2.couvercle.Parent then d2.couvercle.Visible = false end end)
	end
	if d2.serrure then
		S.tween(d2.serrure, 0.45, { Position = UDim2.new(0.5, -90, 0, 560), Rotation = -170 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.45, function() if d2.serrure.Parent then d2.serrure.Visible = false end end)
	end
	-- colonne de lumière qui sort de la caisse
	local colonne = S.cadre(d2.racine, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 400), Size = UDim2.fromOffset(240, 0),
		BackgroundColor3 = sc.couleurEtincelle, BackgroundTransparency = 0.25, ZIndex = 5 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0) })
	g.Parent = colonne
	S.tween(colonne, 0.3, { Size = UDim2.fromOffset(240, 380) })
end

-- couleur des néons (3D) / de la bande et de la lueur (2D)
local function majNeons(sc, couleur)
	if sc.c3 then
		for _, n in ipairs(sc.c3.neons) do n.Color = couleur end
	end
	if sc.c2 then
		sc.c2.lueur.BackgroundColor3 = couleur
		if sc.c2.neon then sc.c2.neon.BackgroundColor3 = couleur end
	end
end

---------------------------------------------------------------------------
-- L'OBJET (aperçu 3D qui tourne ; + son couteau assorti pour les skins de Sheriff qui en ont un)
---------------------------------------------------------------------------
local function creerObjet(sc)
	local o = sc.objet
	local r = sc.rareteInfo
	local cadreObj = S.cadre(sc.monde, { Name = "Objet", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE),
		Size = UDim2.fromScale(0.64, 0.42), BackgroundTransparency = 1, ZIndex = 4, Visible = false })
	local ech = Instance.new("UIScale")
	ech.Parent = cadreObj
	sc.objetCadre, sc.objetEch = cadreObj, ech
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = cadreObj
	local genre = (o and o.type == "couteau") and "Knife" or "Sheriff"
	local ap = o and S.apercuArme(vp, genre, o.id, { recul = 1.02 }) or nil
	if ap then
		vp.Ambient = Color3.fromRGB(190, 190, 200)
		sc.apercu = ap
	else
		-- secours (modèle pas encore installé) : une plaque de la couleur de la rareté
		vp:Destroy()
		local plaque = S.cadre(cadreObj, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(240, 240) })
		S.arrondi(plaque, 28)
		S.contour(plaque, 4, NOIR, 0)
		S.peindreRarete(plaque, r.id)
		local dedans = S.cadre(plaque, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -28, 1, -28),
			BackgroundColor3 = T.fond, BackgroundTransparency = 0.15 })
		S.arrondi(dedans, 20)
		local t = S.texte(dedans, { Size = UDim2.fromScale(1, 1), Text = genre == "Knife" and "KNIFE" or "SHERIFF", Font = S.F.titre, TextSize = 30 })
		S.contourTexte(t, 2, NOIR, 0)
	end
	-- couteau assorti (skins de Sheriff qui viennent avec leur couteau : bundle, Noël, passe)
	if o and o.type == "sheriff" and o.couteau and S.modeleArme("Knife", o.id) then
		local petit = S.cadre(cadreObj, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1), Size = UDim2.fromScale(0.3, 0.36),
			BackgroundColor3 = T.fond, BackgroundTransparency = 0.2, ZIndex = 2 })
		S.arrondi(petit, 12)
		S.contour(petit, 2, lumiere(r), 0.2)
		local vp2 = Instance.new("ViewportFrame")
		vp2.Position = UDim2.fromOffset(4, 4)
		vp2.Size = UDim2.new(1, -8, 1, -30)
		vp2.BackgroundTransparency = 1
		vp2.Parent = petit
		sc.apercuK = S.apercuArme(vp2, "Knife", o.id, { angle = 15 })
		local lbl = S.texte(petit, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.new(1, -8, 0, 22),
			Text = "+ MATCHING KNIFE", Font = S.F.titre, TextSize = 14, TextColor3 = T.accent, TextScaled = true })
		S.contourTexte(lbl, 1.5, NOIR, 0)
		local lim = Instance.new("UITextSizeConstraint")
		lim.MaxTextSize = 14
		lim.Parent = lbl
	end
end

---------------------------------------------------------------------------
-- TEXTES
---------------------------------------------------------------------------
local function etiquetteRarete(parent, rid, props)
	local r = infoRarete(rid)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 34), AutomaticSize = Enum.AutomaticSize.X })
	for k, v in pairs(props or {}) do f[k] = v end
	S.arrondi(f, 8)
	S.contour(f, 2.5, NOIR, 0)
	S.peindreRarete(f, r.id)
	S.marge(f, 0, 16, 0, 16)
	local t = S.texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = r.nom, Font = S.F.titre, TextSize = 20, TextColor3 = BLANC })
	S.contourTexte(t, 2, NOIR, 0)
	return f
end

local function pilule(parent, texte, fond, couleurTexte, ordre)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 38), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = fond, LayoutOrder = ordre or 1 })
	S.arrondi(f, 10)
	S.contour(f, 2.5, NOIR, 0)
	S.marge(f, 0, 16, 0, 16)
	S.texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = texte, Font = S.F.titre, TextSize = 22, TextColor3 = couleurTexte or T.noir })
	return f
end

local function creerTextes(sc)
	local r = sc.rareteInfo
	local c = sc.caisse
	local o = sc.objet
	local textes = S.cadre(sc.fond, { Name = "Textes", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4 })
	sc.textes = textes
	-- nom de la caisse en haut
	local titre = S.texte(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.075), Size = UDim2.new(1, -40, 0, 36),
		Text = c and c.nom or "CRATE", Font = S.F.titre, TextSize = 30, TextColor3 = c and c.couleur:Lerp(BLANC, 0.3) or T.texte })
	S.contourTexte(titre, 2.5, NOIR, 0)
	sc.titre = titre
	-- ligne « SHERIFF [EPIC] »
	local ligne = S.cadre(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.645), Size = UDim2.fromOffset(0, 36),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, Visible = false })
	local l = S.liste(ligne, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local genre = (o and o.type == "couteau") and "KNIFE" or ((o and o.bundle) and "SHERIFF + KNIFE" or "SHERIFF")
	local genreTxt = S.texte(ligne, { Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X, Text = genre, Font = S.F.titre, TextSize = 18,
		TextColor3 = T.gris, LayoutOrder = 1 })
	S.contourTexte(genreTxt, 2, NOIR, 0.2)
	etiquetteRarete(ligne, r.id, { LayoutOrder = 2 })
	sc.ligne = ligne
	sc.ligneEch = Instance.new("UIScale")
	sc.ligneEch.Parent = ligne
	-- nom de l'objet (plus c'est rare, plus c'est grand)
	local nom = S.texte(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.718), Size = UDim2.new(1, -40, 0, 66),
		Text = o and string.upper(o.nom) or tostring(sc.res.id), Font = S.F.titre, TextSize = 44 + r.rang * 3, Visible = false })
	S.contourTexte(nom, 3, NOIR, 0)
	if r.degrade then
		S.peindreRarete(nom, r.id, "TextColor3")
	elseif r.rang >= 3 then
		nom.TextColor3 = r.couleur:Lerp(BLANC, 0.45)
	end
	sc.nom = nom
	sc.nomEch = Instance.new("UIScale")
	sc.nomEch.Parent = nom
	-- « NEW! » ou « DUPLICATE +220 COINS »
	local sous = S.cadre(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.795), Size = UDim2.fromOffset(0, 40),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, Visible = false })
	local ls = S.liste(sous, 8, true)
	ls.VerticalAlignment = Enum.VerticalAlignment.Center
	sc.sous = sous
	sc.sousEch = Instance.new("UIScale")
	sc.sousEch.Parent = sous
	-- LIMITED : la marque de l'exemplaire (« CHRISTMAS 2026  #37 / 100 »)
	if r.degrade then
		local marque = S.texte(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.79), Size = UDim2.new(1, -40, 0, 42),
			Text = "", Font = S.F.titre, TextSize = 34, TextColor3 = T.premium, Visible = false })
		S.contourTexte(marque, 3, NOIR, 0)
		local me = Instance.new("UIScale")
		me.Parent = marque
		local ms = S.texte(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.838), Size = UDim2.new(1, -40, 0, 24),
			Text = "Only " .. tostring(C.NOEL.LIMITE) .. " in the whole game!", Font = S.F.titre, TextSize = 18, Visible = false })
		S.contourTexte(ms, 2, NOIR, 0)
		sc.marque, sc.marqueEch, sc.marqueSous = marque, me, ms
	end
	-- « TAP TO SKIP »
	sc.indice = S.texte(textes, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -16), Size = UDim2.new(1, 0, 0, 22),
		Text = S.tactile() and "TAP TO SKIP" or "CLICK TO SKIP", Font = S.F.titre, TextSize = 15, TextColor3 = T.gris, TextTransparency = 1 })
end

---------------------------------------------------------------------------
-- BOUTONS : EQUIP / OPEN ANOTHER (+ ODDS) / CLOSE
---------------------------------------------------------------------------
-- peut-on rouvrir la même caisse ? "gratuite" (il en a une), "pieces" (assez de pièces), ou nil
local function modeEncore(caisseId)
	local c = C.CAISSE[caisseId or ""]
	if not c then return nil end
	if Et.caisses(c.id) > 0 then return "gratuite" end
	if Et.restreint() or Et.etat.p == nil then return nil end
	if c.evenement == "noel" and not Et.noelActif() then return nil end
	if Et.pieces() >= c.prix then return "pieces" end
	return nil
end

local function estEquipe(sc)
	local o = sc.objet
	if not o then return false end
	if sc.equipeLocal then return true end
	if o.type == "couteau" then return Et.etat.eqK == o.id end
	return Et.etat.eqS == o.id
end

local function majBoutons(sc)
	if sc.fini or not sc.bEquip then return end
	local equipe = estEquipe(sc)
	sc.bEquip.Visible = sc.objet ~= nil
	sc.bEquip.Text = equipe and "EQUIPPED" or "EQUIP"
	sc.bEquip.BackgroundColor3 = equipe and T.carte2 or T.cyan
	sc.bEquip.TextColor3 = equipe and T.gris or T.noir
	local c = sc.caisse
	local mode = modeEncore(c and c.id)
	sc.bEncore.Visible = mode ~= nil
	sc.bCotes.Visible = mode == "pieces"
	if mode == "gratuite" then
		sc.bEncore.Text = "OPEN ANOTHER  -  FREE (" .. tostring(Et.caisses(c.id)) .. ")"
	elseif mode == "pieces" then
		sc.bEncore.Text = "OPEN ANOTHER  -  " .. C.formater(c.prix) .. " COINS"
	end
end

local function equiper(sc)
	local o = sc.objet
	if sc.occupe or sc.fini or not o or estEquipe(sc) then return end
	sc.occupe = true
	local genre = o.type == "couteau" and "couteau" or "sheriff"
	local ok, msg = Et.action("Equiper", genre, o.id)
	if ok and o.bundle then Et.action("Equiper", "couteau", o.id) end
	sc.occupe = false
	if sc.fini then return end
	if ok then
		sc.equipeLocal = true
		P.toast(o.bundle and "Sheriff and knife equipped!" or "Equipped!", true)
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
	end
	majBoutons(sc)
end

local function encore(sc)
	if sc.occupe or sc.fini then return end
	local c = sc.caisse
	local mode = modeEncore(c and c.id)
	if not c or not mode then
		P.toast("No crate to open", false)
		majBoutons(sc)
		return
	end
	-- règle Roblox : on n'achète pas sans avoir vu les chances. Ouverture lancée d'ailleurs que le panneau CRATES
	-- (achat Robux, cadeau) : on y passe d'abord, chances en évidence, le bouton OPEN est juste au-dessus.
	local cotesVues = sc.opts.cotesVues == true
	if mode == "pieces" and not cotesVues then
		fermer(sc, true)
		ctx.ouvrir("caisses", { caisse = c.id, cotes = true })
		return
	end
	local function lancer()
		if sc.occupe or sc.fini then return end
		sc.occupe = true
		local ok, res = Et.action("Ouvrir", c.id, mode)
		sc.occupe = false
		if ok and type(res) == "table" then
			fermer(sc, true)
			M.jouer(res, { mode = mode, cotesVues = cotesVues })
		else
			P.toast(type(res) == "string" and res or "Try again", false)
			majBoutons(sc)
		end
	end
	if mode == "pieces" then
		P.confirmer("OPEN ANOTHER?", "Spend " .. C.formater(c.prix) .. " coins to open another " .. c.nom .. "?", "OPEN", lancer)
	else
		lancer()
	end
end

local function creerBoutons(sc)
	local h = S.tactile() and 56 or 52
	local barre = S.cadre(sc.fond, { Name = "Boutons", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.905),
		Size = UDim2.new(1, -40, 0, h + 8), BackgroundTransparency = 1, ZIndex = 5, Visible = false })
	local l = S.liste(barre, 12, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local function bouton(texte, couleur, ordre, couleurTexte)
		local b = S.boutonAction(barre, texte, couleur, { Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = ordre,
			TextSize = 19, TextColor3 = couleurTexte or T.noir })
		S.marge(b, 0, 20, 0, 20)
		return b
	end
	sc.bEquip = bouton("EQUIP", T.cyan, 1)
	sc.bEncore = bouton("OPEN ANOTHER", T.accent, 2)
	sc.bCotes = bouton("ODDS", T.carte2, 3, T.texte)
	sc.bFermer = bouton("CLOSE", T.carte2, 4, T.texte)
	sc.boutons = barre
	sc.bEquip.Activated:Connect(function() equiper(sc) end)
	sc.bEncore.Activated:Connect(function() encore(sc) end)
	sc.bCotes.Activated:Connect(function()
		local id = sc.caisse and sc.caisse.id
		fermer(sc, true)
		if id then ctx.ouvrir("caisses", { caisse = id, cotes = true }) end
	end)
	sc.bFermer.Activated:Connect(function() fermer(sc) end)
end

local function montrerBoutons(sc)
	if sc.fini or sc.boutonsVisibles then return end
	sc.boutonsVisibles = true
	majBoutons(sc)
	sc.boutons.Visible = true
	sc.boutons.Position = UDim2.new(0.5, 0, 0.905, 30)
	S.tween(sc.boutons, 0.3, { Position = UDim2.fromScale(0.5, 0.905) }, Enum.EasingStyle.Back)
end

---------------------------------------------------------------------------
-- LA RÉVÉLATION
---------------------------------------------------------------------------
local function afficherTextes(sc)
	local r = sc.rareteInfo
	sc.ligne.Visible = true
	sc.ligneEch.Scale = 1.7
	S.tween(sc.ligneEch, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	sc.nom.Visible = true
	sc.nomEch.Scale = 0.4
	S.tween(sc.nomEch, 0.4, { Scale = 1 }, Enum.EasingStyle.Back)
	if r.degrade then
		sc.titre.Text = "LIMITED EDITION"
		sc.titre.TextColor3 = T.premium
	elseif not sc.res.doublon then
		pilule(sc.sous, "NEW!", T.vert, T.noir, 1)
		sc.sous.Visible = true
		sc.sousEch.Scale = 0.3
		S.tween(sc.sousEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	end
end

-- doublon : « DUPLICATE +220 COINS », le montant qui défile et des pièces qui filent vers le compteur
local function doublonAnim(sc)
	if sc.fini then return end
	son("Doublon")
	local n = math.floor(tonumber(sc.res.pieces) or 0)
	pilule(sc.sous, "DUPLICATE", T.carte2, T.texte, 1)
	S.icPiece(sc.sous, 28, { LayoutOrder = 2 })
	local montant = S.texte(sc.sous, { Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X, Text = "+0 COINS", Font = S.F.titre,
		TextSize = 28, TextColor3 = T.piece, LayoutOrder = 3 })
	S.contourTexte(montant, 2.5, NOIR, 0)
	sc.sous.Visible = true
	sc.sousEch.Scale = 0.3
	S.tween(sc.sousEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	for i = 1, 12 do
		task.delay(i * 0.035, function()
			if sc.fini then return end
			local p = S.icPiece(sc.effets, 24, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, math.random(-70, 70), Y_CENTRE, math.random(-50, 50)) })
			S.tween(p, 0.65, { Position = UDim2.new(0, 150, 0, 34) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			task.delay(0.67, function() p:Destroy() end)
		end)
	end
	task.spawn(function()
		local t0 = os.clock()
		while not sc.fini do
			local k = math.clamp((os.clock() - t0) / 0.6, 0, 1)
			montant.Text = "+" .. C.formater(math.floor(n * k + 0.5)) .. " COINS"
			if k >= 1 then break end
			task.wait()
		end
	end)
end

-- LIMITED : la marque de l'exemplaire tombe sur la grosse cloche
local function marqueLimited(sc)
	if sc.fini or not sc.marque then return end
	local num = sc.res.numero or Et.exemplaire(sc.res.id)
	sc.marque.Text = num and C.texteExemplaire(num) or C.NOEL.MARQUE
	sc.marque.Visible = true
	sc.marqueEch.Scale = 2.6
	S.tween(sc.marqueEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	sc.marqueSous.Visible = true
	flash(sc, OR, 0.6, 0.7)
	sc.trem = math.max(sc.trem, 22)
	eclat(sc, 46, C.RARETE.LIMITED.degrade, 1.7)
	S.tween(sc.haloEch, 0.25, { Scale = 1.5 }, Enum.EasingStyle.Back)
end

local function planifierLimited(sc)
	local av = AVANCE_SON.LIMITED
	local d = C.RARETE.LIMITED.degrade
	local couleurs = { OR, BLANC, d[1], d[3] }
	for _, tc in ipairs(CARILLONS_LIMITED) do
		task.delay(math.max(0, tc - av), function()
			if sc.fini then return end
			eclat(sc, 9, couleurs, 0.55, 0.5 + (math.random() - 0.5) * 0.5, Y_CENTRE + (math.random() - 0.5) * 0.25)
		end)
	end
	task.delay(math.max(0, CLOCHE_LIMITED - av), function() marqueLimited(sc) end)
end

local function reveler(sc)
	if sc.revele or sc.fini then return end
	sc.revele = true
	sc.tRev = os.clock() - sc.t0
	local r = sc.rareteInfo
	local rang = r.rang
	local coul = lumiere(r)
	local limited = r.degrade ~= nil
	-- le son : lancé ici (Standard à Epic), ou déjà parti pendant la montée ; animation passée : on saute sa montée
	local av = AVANCE_SON[r.id]
	if not sc.sonJoue then
		sc.sonJoue = true
		local s = son(SON_REVELE[r.id] or "Revele_Standard")
		if s and av then pcall(function() s.TimePosition = av end) end
	elseif sc.saute and sc.sonRevele and av then
		local s = sc.sonRevele
		pcall(function()
			if s.TimePosition < av then s.TimePosition = av end
		end)
	end
	sc.vibre = 0
	sc.neonsDefilent = false
	majNeons(sc, limited and OR or r.couleur)
	-- la caisse s'efface, l'objet jaillit en tournant vite
	if sc.c3 then S.tween(sc.c3.vp, 0.3, { ImageTransparency = 1 }) end
	if sc.c2 then S.tween(sc.c2.racine, 0.25, { GroupTransparency = 1 }) end
	task.delay(0.35, function() sc.caisseFinie = true end)
	sc.objetCadre.Visible = true
	sc.objetEch.Scale = 0.25
	S.tween(sc.objetEch, 0.5, { Scale = 1 }, Enum.EasingStyle.Back)
	sc.vitesse = 720
	-- la lumière (plus c'est rare, plus c'est grand)
	flash(sc, coul, math.min(0.95, 0.5 + rang * 0.06), 0.45 + rang * 0.07)
	sc.trem = math.max(sc.trem, TREMBLEMENT[rang] or 0)
	teinterHalo(sc, coul, 1, 0.2)
	sc.haloEch.Scale = 0.55
	S.tween(sc.haloEch, 0.6, { Scale = 0.95 + rang * 0.06 }, Enum.EasingStyle.Back)
	allumerRayons(sc, limited and 0.25 or (0.62 - rang * 0.05), 0.4, coul)
	S.tween(sc.teinte, 0.4, { BackgroundColor3 = coul, BackgroundTransparency = math.clamp(0.9 - rang * 0.035, 0.6, 0.9) })
	if sc.fondLimited then S.tween(sc.fondLimited, 0.3, { BackgroundTransparency = 0.55 }) end
	local couleurs = limited and C.RARETE.LIMITED.degrade or { coul, BLANC, coul:Lerp(BLANC, 0.5) }
	eclat(sc, 8 + rang * 7, couleurs, 0.7 + rang * 0.14)
	sc.couleurEtincelle = coul
	sc.etincelles = rang >= 5
	if limited then sc.neige = true end
	afficherTextes(sc)
	task.delay(sc.saute and 0.5 or (DELAI_BOUTONS[rang] or 1), function() montrerBoutons(sc) end)
	if sc.res.doublon then task.delay(sc.saute and 0.45 or 0.95, function() doublonAnim(sc) end) end
	if limited then planifierLimited(sc) end
end

---------------------------------------------------------------------------
-- LE DÉROULÉ (secousses -> échelle des couleurs -> couvercle -> révélation)
---------------------------------------------------------------------------
-- attend l'instant (s depuis le début) ; faux si on a passé l'animation (ou fermé)
local function attendre(sc, instant)
	while not sc.saute and not sc.fini and (os.clock() - sc.t0) < instant do
		task.wait()
	end
	return not sc.saute and not sc.fini
end

local function choc(sc, force)
	sc.choc = { t = os.clock() - sc.t0, f = force }
	sc.trem = math.max(sc.trem, force * 70)
	eclat(sc, 5, { Color3.fromRGB(214, 204, 186), BLANC }, 0.35, 0.5, Y_CENTRE + 0.1)
	teinterHalo(sc, BLANC_NEON, 0.5 + force * 4, 0.05)
	task.delay(0.12, function()
		if not sc.fini and not sc.tPop then teinterHalo(sc, BLANC_NEON, 0.35, 0.3) end
	end)
end

local function ouvrirCouvercle(sc)
	sc.tPop = os.clock() - sc.t0
	son("Caisse_Ouverture")
	local r = sc.rareteInfo
	local coul = lumiere(r)
	flash(sc, coul, 0.42, 0.4)
	teinterHalo(sc, coul, 0.95, 0.18)
	S.tween(sc.haloEch, 0.3, { Scale = 1 })
	eclat(sc, 12 + r.rang * 3, { coul, BLANC }, 0.75, 0.5, Y_CENTRE)
	sc.trem = math.max(sc.trem, 6)
	if sc.c2 then ouvrirCaisse2D(sc) end
end

-- MYTHIC et LIMITED : pendant la montée du son, la caisse vibre, les rayons s'allument, la neige commence
local function monteeAvant(sc)
	local r = sc.rareteInfo
	if r.rang < 6 then return end
	allumerRayons(sc, 0.7, 0.6, lumiere(r))
	S.tween(sc.haloEch, 0.6, { Scale = 1.25 })
	if sc.fondLimited then S.tween(sc.fondLimited, 0.8, { BackgroundTransparency = 0.7 }) end
	if r.degrade then sc.neige = true end
	task.spawn(function()
		local t0 = os.clock()
		while not sc.revele and not sc.fini do
			sc.vibre = 0.012 + (os.clock() - t0) * 0.05
			if math.random() < 0.35 then etincelle(sc) end
			task.wait()
		end
		sc.vibre = 0
	end)
end

local function derouler(sc)
	local r = sc.rareteInfo
	-- la caisse arrive
	sc.caisseEch.Scale = 0.6
	S.tween(sc.caisseEch, 0.45, { Scale = 1 }, Enum.EasingStyle.Back)
	teinterHalo(sc, BLANC_NEON, 0.35, 0.4)
	-- 3 secousses de plus en plus fortes (calées sur le son : 0,00 / 0,45 / 0,85)
	if attendre(sc, 0.45) then
		son("Caisse_Secousse")
		choc(sc, 0.045)
	end
	if attendre(sc, 0.90) then choc(sc, 0.075) end
	if attendre(sc, 1.30) then choc(sc, 0.115) end
	-- suspense : les néons montent l'échelle des raretés et s'arrêtent sur la vraie
	local instant = ECHELLE_DEBUT
	for k = 1, r.rang do
		if not attendre(sc, instant) then break end
		local rk = C.RARETES[k]
		local coul = rk.degrade and rk.degrade[1] or rk.couleur
		majNeons(sc, coul)
		teinterHalo(sc, coul, 0.45 + k * 0.06, 0.06)
		son("Roulette_Tic", 0.95 + k * 0.03 + math.random() * 0.04)
		sc.choc = { t = os.clock() - sc.t0, f = 0.018 }
		instant += ECHELLE_PAS + k * ECHELLE_FREIN
	end
	if r.degrade and not sc.saute then sc.neonsDefilent = true end
	-- le couvercle saute
	local tOuv = instant + 0.16
	if attendre(sc, tOuv) then
		ouvrirCouvercle(sc)
		local av = AVANCE_SON[r.id]
		if av then
			sc.sonJoue = true
			sc.sonRevele = son(SON_REVELE[r.id])
			monteeAvant(sc)
		end
		attendre(sc, tOuv + (av or 0.2))
	end
	reveler(sc)
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE
---------------------------------------------------------------------------
local function etape(sc, dt)
	local t = os.clock() - sc.t0
	-- tremblement de l'écran
	if sc.trem > 0.4 then
		sc.monde.Position = UDim2.fromOffset((math.random() * 2 - 1) * sc.trem, (math.random() * 2 - 1) * sc.trem)
		sc.trem *= math.exp(-dt * 6)
	elseif sc.trem > 0 then
		sc.trem = 0
		sc.monde.Position = UDim2.new()
	end
	-- secousse de la caisse
	local w, saut = 0, 0
	if sc.choc then
		local s = t - sc.choc.t
		w = sc.choc.f * math.sin(s * 40) * math.exp(-s * 6.5)
		if s < 0.2 then saut = math.sin(s / 0.2 * math.pi) * sc.choc.f * 6 end
	end
	if sc.vibre > 0 then w += (math.random() * 2 - 1) * sc.vibre end
	if sc.tPop then
		local sp = t - sc.tPop
		if sp < 0.3 then saut += math.sin(sp / 0.3 * math.pi) * 0.5 end
	end
	if not sc.caisseFinie then
		if sc.c3 then majCaisse3D(sc, t, w, saut) end
		if sc.c2 then majCaisse2D(sc, w, saut) end
	end
	if sc.neonsDefilent then majNeons(sc, couleurDegrade(t)) end
	for _, r in ipairs(sc.rayons) do r.cadre.Rotation = r.base + t * 9 end
	if sc.degradeFond then sc.degradeFond.Rotation = (t * 30) % 360 end
	-- l'objet tourne (vite à l'apparition, puis doucement)
	if sc.revele and sc.apercu then
		sc.vitesse += (38 - sc.vitesse) * math.min(1, dt * 2.4)
		sc.angle = (sc.angle + sc.vitesse * dt) % 360
		sc.apercu.placer(sc.angle)
		if sc.apercuK then sc.apercuK.placer(20 - sc.angle * 0.6) end
	end
	if sc.etincelles and t - sc.tEtincelle > 0.07 then
		sc.tEtincelle = t
		etincelle(sc)
	end
	if sc.neige and t - sc.tNeige > 0.05 then
		sc.tNeige = t
		flocon(sc)
	end
	if sc.indice then
		local visible = (not sc.revele) and t >= 1
		sc.indice.TextTransparency = visible and (0.35 + 0.3 * math.sin(t * 4)) or 1
	end
end

---------------------------------------------------------------------------
-- CRÉATION / FERMETURE
---------------------------------------------------------------------------
local function creerScene(res, opts)
	local o = C.OBJET[res.id or ""]
	local r = infoRarete(res.rarete or (o and o.rarete))
	local c = C.CAISSE[res.caisse or ""]
	local sc = { res = res, opts = opts or {}, objet = o, rareteInfo = r, caisse = c, t0 = os.clock(), trem = 0, vibre = 0,
		nbPart = 0, angle = 0, vitesse = 38, tEtincelle = 0, tNeige = 0, rayons = {}, connexions = {} }
	sc.couleurEtincelle = lumiere(r)
	-- plein écran (il bloque les clics vers ce qu'il y a dessous)
	local fond = Instance.new("TextButton")
	fond.Name = "OuvertureCaisse"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(7, 9, 16)
	fond.BackgroundTransparency = 0.04
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = Z_SCENE
	fond.Parent = ctx.gui
	sc.fond = fond
	-- teinte de la rareté (bande plus claire au milieu de l'écran)
	sc.teinte = S.cadre(fond, { Name = "Teinte", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC_NEON, BackgroundTransparency = 1, ZIndex = 1 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(0.45, 0), NumberSequenceKeypoint.new(1, 0.8) })
	g.Parent = sc.teinte
	if r.degrade then
		-- LIMITED : fond rouge / or / vert sapin qui tourne
		local f = S.cadre(fond, { Name = "FondLimited", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 1 })
		local gl = Instance.new("UIGradient")
		local pts = {}
		for i, couleur in ipairs(r.degrade) do
			table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #r.degrade - 1), couleur))
		end
		gl.Color = ColorSequence.new(pts)
		gl.Parent = f
		sc.fondLimited, sc.degradeFond = f, gl
	end
	sc.monde = S.cadre(fond, { Name = "Monde", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 })
	sc.flash = S.cadre(fond, { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 3 })
	creerRayons(sc, NB_RAYONS[r.rang] or 0, lumiere(r))
	creerHalo(sc)
	-- la caisse : 3D si le modèle existe, sinon 2D
	sc.caisseCadre = S.cadre(sc.monde, { Name = "Caisse", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE + 0.03),
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 3 })
	sc.caisseEch = Instance.new("UIScale")
	sc.caisseEch.Parent = sc.caisseCadre
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Caisse3D"
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(165, 165, 178)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.35, -1, -0.55)
	vp.Parent = sc.caisseCadre
	sc.c3 = c and preparerCaisse3D(vp, c.id) or nil
	if not sc.c3 then
		vp:Destroy()
		creerCaisse2D(sc, c)
	end
	creerObjet(sc)
	sc.effets = S.cadre(sc.monde, { Name = "Effets", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 5 })
	creerTextes(sc)
	creerBoutons(sc)
	return sc
end

local function jouerSuivante()
	if scene or #attente == 0 or not ctx.dansLobby() then return end
	local e = table.remove(attente, 1)
	M.jouer(e.res, e.opts)
end

fermer = function(sc, immediat)
	if sc.fini then return end
	sc.fini = true
	for _, cx in ipairs(sc.connexions) do cx:Disconnect() end
	if scene == sc then scene = nil end
	if not immediat then son("Fermer") end
	sc.fond:Destroy()
	joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)
	-- le panneau des caisses recharge ses chances (objets possédés) et ses compteurs
	local Ca = ctx.modules.Caisses
	if Ca and Ca.apresOuverture and sc.caisse then task.spawn(Ca.apresOuverture, sc.caisse.id) end
	task.delay(0.35, jouerSuivante)
end

-- passer l'animation (après la 1re seconde)
local function passer(sc)
	if sc.revele or sc.fini then return end
	if os.clock() - sc.t0 < 1 then return end
	sc.saute = true
	task.delay(0.15, function()
		if not sc.revele and not sc.fini then pcall(reveler, sc) end
	end)
end

local function toucher(sc)
	if sc.fini then return end
	if not sc.revele then
		passer(sc)
	elseif not sc.boutonsVisibles and (os.clock() - sc.t0) - (sc.tRev or 0) > 0.3 then
		montrerBoutons(sc)
	end
end

function M.jouer(res, opts)
	if type(res) ~= "table" or type(res.id) ~= "string" then return end
	if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
	if scene or not ctx.dansLobby() then
		table.insert(attente, { res = res, opts = opts })
		return
	end
	local ok, sc = pcall(creerScene, res, opts)
	if not ok then
		warn("[LOBBY] ouverture : " .. tostring(sc))
		local reste = ctx.gui:FindFirstChild("OuvertureCaisse")
		if reste then reste:Destroy() end
		local o = C.OBJET[res.id]
		P.toast("You got " .. (o and string.upper(o.nom) or res.id) .. "!", true)
		return
	end
	scene = sc
	joueur:SetAttribute("UIOuverte", true)
	table.insert(sc.connexions, RunService.RenderStepped:Connect(function(dt)
		local okE, err = pcall(etape, sc, dt)
		if not okE and not sc.erreurVue then
			sc.erreurVue = true
			warn("[LOBBY] ouverture (image) : " .. tostring(err))
		end
	end))
	table.insert(sc.connexions, sc.fond.Activated:Connect(function() toucher(sc) end))
	table.insert(sc.connexions, UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB then
			if sc.boutonsVisibles then fermer(sc) else passer(sc) end
		end
	end))
	-- sécurité : les boutons finissent toujours par apparaître
	task.delay(14, function()
		if sc.fini or sc.boutonsVisibles then return end
		pcall(reveler, sc)
		montrerBoutons(sc)
	end)
	task.spawn(function()
		local okD, err = pcall(derouler, sc)
		if not okD then
			warn("[LOBBY] ouverture (animation) : " .. tostring(err))
			pcall(reveler, sc)
		end
	end)
end

function M.enCours()
	return scene ~= nil
end

---------------------------------------------------------------------------
-- BANDEAU D'ANNONCE : « maya2093 unboxed HOLLYQUILL #37 / 100! » (tout le serveur)
---------------------------------------------------------------------------
local function bandeauAnnonce(t)
	if type(t) ~= "table" then return end
	local numero = tonumber(t.numero)
	-- c'est moi : mon écran d'ouverture fait déjà la fête
	if numero and (mesNumeros[numero] or Et.exemplaire(t.id or "") == numero) then return end
	local o = C.OBJET[t.id or ""]
	local nomObjet = o and string.upper(o.nom) or "A LIMITED SKIN"
	local texte = tostring(t.nom or "Someone") .. " unboxed " .. nomObjet
		.. (numero and (" #" .. numero .. " / " .. tostring(C.NOEL.LIMITE)) or "") .. "!"
	if bandeauActuel then bandeauActuel:Destroy() end
	local y = ctx.dansLobby() and Y_ANNONCE_LOBBY or Y_ANNONCE_MATCH
	local b = S.cadre(ctx.gui, { Name = "AnnonceLimited", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -90),
		Size = UDim2.fromOffset(0, 52), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = T.fond, BackgroundTransparency = 0.04, ZIndex = Z_BANDEAU })
	S.arrondi(b, 12)
	local trait = S.contour(b, 3, BLANC, 0)
	local d = C.RARETE.LIMITED.degrade
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]), ColorSequenceKeypoint.new(1, d[3]) })
	g.Parent = trait
	S.marge(b, 0, 22, 0, 22)
	local l = S.liste(b, 12, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i = 1, 3, 2 do
		local losange = S.cadre(b, { Size = UDim2.fromOffset(14, 14), Rotation = 45, LayoutOrder = i })
		S.peindreRarete(losange, "LIMITED")
	end
	local txt = S.texte(b, { Size = UDim2.fromOffset(0, 52), AutomaticSize = Enum.AutomaticSize.X, Text = texte, Font = S.F.titre, TextSize = 20,
		TextColor3 = T.premium, LayoutOrder = 2 })
	S.contourTexte(txt, 2, NOIR, 0)
	bandeauActuel = b
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, y) }, Enum.EasingStyle.Back)
	son("Reclamer", 1.1, 0.4)
	task.delay(6.5, function()
		if not b.Parent then return end
		S.tween(b, 0.3, { Position = UDim2.new(0.5, 0, 0, -90) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.32, function()
			b:Destroy()
			if bandeauActuel == b then bandeauActuel = nil end
		end)
	end)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	T = S.THEME
	-- caisse achetée en Robux : le serveur l'a ouverte, on joue l'ouverture
	Et.surEvt("ouverture", function(t)
		if type(t.res) == "table" then M.jouer(t.res, nil) end
	end)
	Et.surEvt("annonce", function(t)
		local ok, err = pcall(bandeauAnnonce, t)
		if not ok then warn("[LOBBY] annonce : " .. tostring(err)) end
	end)
	-- pièces / caisses qui changent : le bouton OPEN ANOTHER suit
	Et.surChange(function()
		if scene and scene.boutonsVisibles then majBoutons(scene) end
	end)
	-- un match commence : l'ouverture pas encore révélée attend le retour au lobby
	ctx.surMode(function(enLobby)
		if not enLobby then
			local sc = scene
			if sc then
				if not sc.revele then table.insert(attente, 1, { res = sc.res, opts = sc.opts }) end
				fermer(sc, true)
			end
		elseif not scene and #attente > 0 then
			task.delay(0.8, jouerSuivante)
		end
	end)
end

return M
