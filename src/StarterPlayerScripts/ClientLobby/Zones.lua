--[[
	SIX SHOTS — LOBBY : ZONES (ModuleScript, enfant de ClientLobby)
	2026-12-11 (mission LOBBY) ; 2026-12-12 (LOBBY v2, lot UI-A) ; 2026-12-12 (LOBBY v3, agent MONDE) : plus d'invites.
	Contrat : docs/lobby_v3/CONTRAT_MONDE_V3.md (§1 à §3) ; marqueurs : docs/lobby_v3/CONTRAT_LOBBY_V3.md (§3).

	Plus AUCUNE invite « E » : on marche, c'est tout.
	  - 4 RONDS AU SOL (Rond_Boutique / _Inventaire / _Passe / _Caisses ; secours : un rond de 7,5 studs posé sur
	    Marqueur_Zone_<Zone>) : anneau lumineux à la couleur de la zone qui respire, reflet et motif qui tournent, icône
	    + nom du menu au sol, petites particules qui montent, flèche qui flotte au-dessus. Marcher dessus (ou glisser
	    dessus) ouvre le menu, UNE fois par passage : rester dessus ne rouvre rien, il faut sortir puis revenir.
	  - PORTAIL PLAY : tourbillon animé sur Portail_Jouer_Vortex (secours : la face du volume Portail_Jouer côté
	    place), orange / jaune / blanc, VERT vif quand un match tourne (on le rejoint en entrant). Entrer dans
	    Portail_Jouer = Hud.entrerPortail() + aspiration du tourbillon, flash plein écran, son « Portail ».
	  - PORTAIL RANKED : même tourbillon en violet + or ; presque éteint derrière la grille tant que le classé est
	    fermé. Entrer = menu « classe » (comme avant).
	  - ÉCRAN D'ÉTAT du portail PLAY (Portail_Jouer_Ecran ; secours : un bandeau au-dessus de Enseigne_Jouer) :
	    « JUMP IN! / Match live on SANDBAR / 2:31 », « MAP VOTE », « NEXT MATCH SOON », « PLAY ».
	Les ProximityPrompt « Panneau » que le serveur poserait encore sont coupées chez ce joueur (Enabled = false).
	Tout ce qui est dessiné ici est rangé dans workspace.LobbyZonesClient, retiré du monde pendant un match.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local RONDS_AU_SOL = true        -- les 4 ronds qui ouvrent les menus
local DIAMETRE_SECOURS = 7.5     -- (studs) rond de secours posé sur Marqueur_Zone_<Zone> (lobby v2)
local MARGE_SORTIE = 1.2         -- (studs) il faut sortir de cette marge pour qu'un retour rouvre le menu
local DESSUS_MIN, DESSUS_MAX = -1.5, 7 -- (studs) hauteur du HumanoidRootPart au-dessus du rond pour être « dessus »
local PPS_ROND = 30              -- pixels par stud de l'image au sol
local FLECHE_RONDS = true        -- petite flèche qui flotte au-dessus de chaque rond
local PPS_VORTEX = 18            -- pixels par stud du tourbillon
local PPS_ECRAN = 40             -- écran d'état du portail PLAY
local FLASH_PORTAIL = true       -- aspiration + flash plein écran en entrant dans un portail
local IMAGES_PAR_S = 30          -- les dessins animés (ronds, tourbillons) sont redessinés au plus 30 fois par seconde
local DISTANCE_ANIM = 180        -- (studs) plus loin de la caméra, un rond / un tourbillon ne s'anime plus
local TEXTURE_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds" -- texture du moteur Roblox

-- les ronds : zone (marqueurs), menu (Panneaux), nom affiché, couleur (celle des enseignes de la zone ; un attribut
-- Color3 « Couleur » posé sur le marqueur Rond_<Zone> la remplace)
local RONDS = {
	{ zone = "Boutique", menu = "boutique", nom = "SHOP", couleur = Color3.fromRGB(40, 225, 105) },
	{ zone = "Inventaire", menu = "inventaire", nom = "INVENTORY", couleur = Color3.fromRGB(56, 204, 255) },
	{ zone = "Passe", menu = "passe", nom = "BATTLE PASS", couleur = Color3.fromRGB(255, 196, 60) },
	{ zone = "Caisses", menu = "caisses", nom = "CRATES", couleur = Color3.fromRGB(255, 202, 24) },
}

-- couleurs des tourbillons : { fond, principale, claire, coeur }
local PALETTES = {
	jouer = { Color3.fromRGB(196, 62, 14), Color3.fromRGB(255, 121, 38), Color3.fromRGB(255, 206, 64), Color3.fromRGB(255, 250, 228) },
	direct = { Color3.fromRGB(34, 128, 20), Color3.fromRGB(140, 230, 50), Color3.fromRGB(212, 255, 140), Color3.fromRGB(246, 255, 232) },
	classe = { Color3.fromRGB(76, 32, 176), Color3.fromRGB(150, 80, 255), Color3.fromRGB(255, 206, 90), Color3.fromRGB(255, 246, 222) },
	ferme = { Color3.fromRGB(24, 18, 40), Color3.fromRGB(64, 48, 104), Color3.fromRGB(104, 88, 136), Color3.fromRGB(140, 128, 162) },
}

-- écran d'état : couleur du titre et du bord selon ce qui se passe
local THEMES = {
	direct = Color3.fromRGB(140, 230, 50), vote = Color3.fromRGB(255, 202, 24), jouer = Color3.fromRGB(255, 132, 0),
	classe = Color3.fromRGB(176, 120, 255),
}
local ROUGE_DIRECT = Color3.fromRGB(255, 56, 72)
local FOND = Color3.fromRGB(18, 22, 34)
local BLANC = Color3.new(1, 1, 1)
local ENCRE = Color3.fromRGB(22, 24, 38)
local POLICE = Enum.Font.FredokaOne

local ctx, S, P
local hasard = Random.new()
local dossier = nil              -- workspace.LobbyZonesClient
local ronds = {}                 -- les ronds posés
local portails = {}              -- [« jouer » | « classe »] = un portail
local ecran = nil                -- l'écran d'état du portail PLAY
local ecrits = setmetatable({}, { __mode = "k" }) -- dernier texte (anglais) écrit dans chaque label
local amorce = true              -- vrai : le prochain tour note où l'on est SANS rien déclencher (apparition, retour)
local persoVu = nil
local dernierePos = nil

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function NSK(t, v) return NumberSequenceKeypoint.new(t, v) end
local function CSK(t, c) return ColorSequenceKeypoint.new(t, c) end

-- disque (Frame ronde centrée)
local function disque(parent, taille, couleur, transp, z)
	local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(taille, taille),
		BackgroundColor3 = couleur, BackgroundTransparency = transp or 0, BorderSizePixel = 0, ZIndex = z or 1 }, parent)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	return f
end

-- anneau (Frame ronde vide + trait) ; renvoie le cadre et le trait
local function anneau(parent, taille, ep, couleur, transp, z)
	local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(taille, taille),
		BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = z or 1 }, parent)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	local t = nouveau("UIStroke", { Thickness = ep, Color = couleur, Transparency = transp or 0, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	return f, t
end

-- pièce invisible, ancrée, qu'on ne touche pas (support d'un dessin, d'une lumière, de particules)
local function plaque(nom, cf, taille, parent)
	return nouveau("Part", { Name = nom, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false,
		Transparency = 1, Size = taille, CFrame = cf }, parent)
end

-- SurfaceGui sur la face avant d'une plaque (rangé DANS la plaque : il disparaît avec elle)
local function surface(part, pps, eclat)
	return nouveau("SurfaceGui", { Name = "Zones_" .. part.Name, Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
		PixelsPerStud = pps, LightInfluence = 0, Brightness = eclat or 1, AlwaysOnTop = false, MaxDistance = 400, Active = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling, ClipsDescendants = true, Adornee = part }, part)
end

local function texte(parent, props, ep)
	local t = nouveau("TextLabel", { BackgroundTransparency = 1, BorderSizePixel = 0, Font = POLICE, TextScaled = true, TextColor3 = BLANC, Text = "" })
	for k, v in pairs(props) do t[k] = v end
	if ep and ep > 0 then nouveau("UIStroke", { Thickness = ep, Color = ENCRE, LineJoinMode = Enum.LineJoinMode.Round }, t) end
	t.Parent = parent
	return t
end

-- n'écrit que si le texte (anglais) change : la traduction remplace label.Text, on ne compare donc pas à lui
local function ecrire(label, s)
	if ecrits[label] == s then return end
	ecrits[label] = s
	label.Text = s
end

-- vrai si le point p est dans la boîte (Part) b (un peu de marge en hauteur)
local function dedans(b, p)
	local loc = b.CFrame:PointToObjectSpace(p)
	local d = b.Size / 2
	return math.abs(loc.X) <= d.X and math.abs(loc.Y) <= d.Y + 3 and math.abs(loc.Z) <= d.Z
end

-- a-t-on traversé la boîte entre deux positions ? (glissade rapide entre deux tours)
local function traverse(b, a, c)
	local l = (c - a).Magnitude
	if l < 0.5 or l > 40 then return false end
	local n = math.ceil(l)
	for i = 1, n - 1 do
		if dedans(b, a:Lerp(c, i / n)) then return true end
	end
	return false
end

-- distance horizontale du point c au segment [a, b]
local function distSegment(a, b, c)
	local abx, abz = b.X - a.X, b.Z - a.Z
	local l2 = abx * abx + abz * abz
	local u = 0
	if l2 > 1e-6 then u = math.clamp(((c.X - a.X) * abx + (c.Z - a.Z) * abz) / l2, 0, 1) end
	local x, z = a.X + abx * u - c.X, a.Z + abz * u - c.Z
	return math.sqrt(x * x + z * z)
end

local function melanger(a, b, k)
	return { a[1]:Lerp(b[1], k), a[2]:Lerp(b[2], k), a[3]:Lerp(b[3], k), a[4]:Lerp(b[4], k) }
end

local function classeOuverte()
	local ok, r = pcall(S.classeOuverte)
	return ok and r == true
end

-- un marqueur « plan » (ou un volume) : position, normale tournée vers la place, largeur, hauteur, épaisseur
local function lirePlan(part, versOu)
	local cf, s = part.CFrame, part.Size
	local axes = { { s.X, cf.RightVector }, { s.Y, cf.UpVector }, { s.Z, cf.LookVector } }
	table.sort(axes, function(a, b) return a[1] < b[1] end)
	local fin, haut, large = axes[1], axes[2], axes[3]
	if math.abs(large[2].Y) > math.abs(haut[2].Y) then haut, large = large, haut end
	local n = fin[2]
	local vers = versOu - cf.Position
	vers = Vector3.new(vers.X, 0, vers.Z)
	if vers.Magnitude > 0.01 and n:Dot(vers) < 0 then n = -n end
	return cf.Position, n, large[1], haut[1], fin[1]
end

-- repère d'un dessin vertical : face avant tournée vers n, haut de l'image vers le ciel
local function repereVertical(pos, n)
	local haut = Vector3.yAxis
	if math.abs(n.Y) > 0.9 then haut = Vector3.zAxis end
	return CFrame.lookAt(pos, pos + n, haut)
end

-- repère d'un dessin posé au sol : face avant vers le ciel, haut de l'image vers le stand (lisible en arrivant)
local function repereSol(pos, versStand)
	local d = Vector3.new(versStand.X, 0, versStand.Z)
	if d.Magnitude < 0.01 then d = Vector3.zAxis end
	return CFrame.lookAt(pos, pos + Vector3.yAxis, d.Unit)
end

-- vaut-il la peine d'animer ce qui est là ? (assez près et à peu près devant la caméra)
local function visible(pos, rayon)
	local cam = workspace.CurrentCamera
	if not cam then return false end
	local d = pos - cam.CFrame.Position
	local dist = d.Magnitude
	if dist > DISTANCE_ANIM + rayon then return false end
	if dist < rayon + 6 then return true end
	return cam.CFrame.LookVector:Dot(d / dist) > 0.15
end

---------------------------------------------------------------------------
-- LES RONDS AU SOL
---------------------------------------------------------------------------
local function construireRond(r)
	local D, coul = r.R * 2, r.couleur
	local k = 1 / 1.36                        -- diamètre du rond dans l'image (le reste = le halo)
	local Dc = D / k
	local px = D * PPS_ROND                   -- diamètre du rond en pixels
	local plan = plaque("Rond_" .. r.def.zone, repereSol(r.centre + Vector3.new(0, 0.06, 0), r.versStand), Vector3.new(Dc, Dc, 0.05), dossier)
	local g = surface(plan, PPS_ROND, 1.2)
	r.gui, r.k = g, k
	-- halo doux (3 disques très transparents)
	r.halos = { disque(g, 1, coul, 0.94, 1), disque(g, 0.9, coul, 0.91, 1), disque(g, 0.8, coul, 0.87, 1) }
	-- centre teinté, vague qui s'élargit, anneau principal (avec un reflet blanc qui tourne), filet blanc intérieur
	r.fond = disque(g, k * 0.86, coul, 0.8, 2)
	r.vague, r.traitVague = anneau(g, k, math.max(2, px * 0.02), coul, 0.5, 3)
	local _, trait = anneau(g, k, math.max(4, px * 0.065), BLANC, 0, 4)
	r.trait = trait
	r.reflet = nouveau("UIGradient", { Color = ColorSequence.new({ CSK(0, coul), CSK(0.4, coul), CSK(0.5, coul:Lerp(BLANC, 0.85)), CSK(0.6, coul),
		CSK(1, coul) }) }, trait)
	anneau(g, k * 0.84, math.max(2, px * 0.012), BLANC, 0.35, 4)
	-- motif qui tourne : 12 tirets juste à l'intérieur de l'anneau
	local motif = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(k * 0.93, k * 0.93),
		BackgroundTransparency = 1, ZIndex = 5 }, g)
	local clair = coul:Lerp(BLANC, 0.45)
	for i = 0, 11 do
		local a = math.rad(i * 30)
		local tiret = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + 0.47 * math.cos(a), 0.5 + 0.47 * math.sin(a)),
			Size = UDim2.fromScale(0.1, 0.028), Rotation = i * 30 + 90, BackgroundColor3 = clair, BackgroundTransparency = 0.15, BorderSizePixel = 0,
			ZIndex = 5 }, motif)
		nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, tiret)
	end
	r.motif = motif
	-- icône + nom du menu (un groupe qui « saute » quand on marche dessus)
	local groupe = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1, ZIndex = 6 }, g)
	r.echelle = nouveau("UIScale", { Scale = 1 }, groupe)
	local okIcone = pcall(S.iconeMenu, groupe, r.def.menu, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.4),
		Size = UDim2.fromScale(k * 0.34, k * 0.34), ZIndex = 6 })
	texte(groupe, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, okIcone and 0.62 or 0.5), Size = UDim2.fromScale(k * 0.74, k * 0.16),
		Text = r.def.nom, ZIndex = 7 }, math.max(2, px * 0.012))
	-- petites étincelles qui montent du rond
	local base = plaque("Particules_" .. r.def.zone, CFrame.new(r.centre + Vector3.new(0, 0.12, 0)), Vector3.new(D * 0.72, 0.1, D * 0.72), dossier)
	r.emetteur = nouveau("ParticleEmitter", {
		Texture = TEXTURE_ETINCELLE, Rate = 4, Lifetime = NumberRange.new(1.3, 2.3), Speed = NumberRange.new(1.4, 2.8),
		SpreadAngle = Vector2.new(6, 6), EmissionDirection = Enum.NormalId.Top, Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Size = NumberSequence.new({ NSK(0, 0.05), NSK(0.25, 0.26), NSK(1, 0) }),
		Transparency = NumberSequence.new({ NSK(0, 0.2), NSK(0.7, 0.35), NSK(1, 1) }),
		Color = ColorSequence.new(coul:Lerp(BLANC, 0.35), coul), LightEmission = 1, LightInfluence = 0,
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-90, 90), Drag = 0.6, ZOffset = 0.2,
	}, base)
	-- flèche qui flotte au-dessus (un « V » à la couleur de la zone, sans bouton)
	if FLECHE_RONDS then
		local bb = nouveau("BillboardGui", { Name = "Fleche", Size = UDim2.fromScale(1.5, 1.5), StudsOffset = Vector3.new(0, 4.4, 0), LightInfluence = 0,
			Brightness = 1.3, MaxDistance = 140, AlwaysOnTop = false, Active = false, Adornee = base }, base)
		for _, sens in ipairs({ -1, 1 }) do
			local barre = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + sens * 0.16, 0.42),
				Size = UDim2.fromScale(0.5, 0.17), Rotation = -sens * 45, BackgroundColor3 = coul, BorderSizePixel = 0 }, bb)
			nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, barre)
			nouveau("UIStroke", { Thickness = 2, Color = ENCRE }, barre)
		end
		r.fleche = bb
	end
end

local function poserRond(def, marqueurs, versPlace)
	local m = marqueurs:FindFirstChild("Rond_" .. def.zone)
	local centre, D
	if m and m:IsA("BasePart") then
		centre = Vector3.new(m.Position.X, m.Position.Y + m.Size.Y / 2, m.Position.Z)
		D = math.max(m.Size.X, m.Size.Z)
	else
		-- secours (lobby v2) : un rond sur le marqueur de la zone (posé au sol, devant le stand)
		m = nil
		local z = marqueurs:FindFirstChild("Marqueur_Zone_" .. def.zone)
		if not (z and z:IsA("BasePart")) then return nil end
		centre = z.Position
		D = DIAMETRE_SECOURS
	end
	D = math.clamp(D, 4, 12)
	local c = m and m:GetAttribute("Couleur")
	local r = { def = def, centre = centre, R = D / 2, couleur = typeof(c) == "Color3" and c or def.couleur,
		versStand = centre - versPlace, dedans = false, allume = 0, salve = -10, phase = hasard:NextNumber(0, 6) }
	construireRond(r)
	return r
end

local function animerRond(r, t)
	local a = r.allume
	local s = 0.5 + 0.5 * math.sin(t * 2.4 + r.phase)
	r.trait.Transparency = math.max(0, (1 - a) * (0.22 - 0.2 * s))
	r.reflet.Rotation = (t * 80 + r.phase * 57) % 360
	r.motif.Rotation = (t * (18 + 40 * a)) % 360
	local hT = 0.94 - 0.03 * s - 0.06 * a
	r.halos[1].BackgroundTransparency = hT
	r.halos[2].BackgroundTransparency = hT - 0.03
	r.halos[3].BackgroundTransparency = hT - 0.07
	r.fond.BackgroundTransparency = 0.82 - 0.06 * s - 0.14 * a
	local p = (t * (0.5 + 0.7 * a) + r.phase) % 1
	local tv = r.k * (1 + 0.3 * p)
	r.vague.Size = UDim2.fromScale(tv, tv)
	r.traitVague.Transparency = 0.3 + 0.7 * p
	-- l'icône et le nom sautent un peu quand on vient de marcher dessus
	local u = (t - r.salve) / 0.4
	r.echelle.Scale = (u >= 0 and u < 1) and (1 + 0.2 * math.sin(math.pi * u)) or 1
	local br = 1.15 + 0.25 * s + 0.75 * a
	if math.abs(br - r.gui.Brightness) > 0.03 then r.gui.Brightness = br end
	if r.fleche then
		r.fleche.StudsOffset = Vector3.new(0, 4.3 + 0.35 * math.sin(t * 3 + r.phase), 0)
		r.fleche.Enabled = a < 0.5
	end
	local rate = 4 + 10 * a
	if math.abs(r.emetteur.Rate - rate) > 0.5 then r.emetteur.Rate = rate end
end

-- on vient de marcher (ou de glisser) sur un rond : son menu s'ouvre
local function entrerRond(r)
	r.salve = os.clock()
	if r.emetteur then r.emetteur:Emit(14) end
	if not ctx.dansLobby() then return end
	-- inscrit et vote en cours : l'écran du vote passe devant, pas de menu
	if ctx.enAttente() and ReplicatedStorage:GetAttribute("Etat") == "Vote" then return end
	-- une ouverture de caisse est à l'écran : on ne la coupe pas
	local ouv = ctx.modules.Ouverture
	if ouv and type(ouv.enCours) == "function" then
		local ok, oc = pcall(ouv.enCours)
		if ok and oc then return end
	end
	if P.ouvert() == r.def.menu then return end
	if type(P.existe) == "function" and not P.existe(r.def.menu) then return end
	ctx.ouvrir(r.def.menu) -- (Panneaux joue le petit son « Ouvrir »)
end

---------------------------------------------------------------------------
-- LES TOURBILLONS DES PORTAILS
---------------------------------------------------------------------------
local function peindreVortex(v, pal)
	local cb = { pal[1], pal[1]:Lerp(pal[2], 0.6), pal[2], pal[2]:Lerp(pal[3], 0.6), pal[3] }
	for i, b in ipairs(v.bandes) do b.cadre.BackgroundColor3 = cb[i] end
	for _, sg in ipairs(v.segments) do sg.cadre.BackgroundColor3 = pal[3]:Lerp(pal[4], sg.u) end
	v.traitHalo.Color = pal[2]
	v.reflet.Color = ColorSequence.new({ CSK(0, pal[2]), CSK(0.4, pal[2]), CSK(0.5, pal[4]), CSK(0.6, pal[2]), CSK(1, pal[2]) })
	for _, c in ipairs(v.cercles) do c.trait.Color = pal[4] end
	for _, gr in ipairs(v.grains) do gr.cadre.BackgroundColor3 = pal[4] end
	v.lueur.BackgroundColor3 = pal[3]
	v.coeur.BackgroundColor3 = pal[4]
	v.flash.BackgroundColor3 = pal[4]
	v.lumiere.Color = pal[2]
	v.emetteur.Color = ColorSequence.new(pal[3], pal[4])
end

local function construireVortex(v)
	local D = v.D
	local plan = plaque("Vortex_" .. v.cle, repereVertical(v.centre, v.n), Vector3.new(D, D, 0.05), dossier)
	local g = surface(plan, PPS_VORTEX, 1.3)
	local px = D * PPS_VORTEX
	v.gui = g
	-- le tunnel : 5 disques du bord (sombre) au centre (clair), chacun avec une ombre qui tourne
	v.bandes = {}
	for i, tl in ipairs({ 1, 0.8, 0.62, 0.45, 0.3 }) do
		local b = disque(g, tl, BLANC, 0.08, 1)
		local gr = nouveau("UIGradient", { Color = ColorSequence.new({ CSK(0, BLANC), CSK(0.5, Color3.fromRGB(196, 196, 196)), CSK(1, BLANC) }) }, b)
		v.bandes[i] = { cadre = b, grad = gr }
	end
	-- les bras de la spirale (2 couches qui tournent à des vitesses différentes)
	v.couches, v.segments = {}, {}
	for c = 1, 2 do
		local couche = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1, ZIndex = 2 }, g)
		v.couches[c] = couche
		for b = 0, 2 do
			for j = 1, 10 do
				local u = j / 11
				local rayon = 0.47 * (1 - u) ^ 0.8
				local ang = b * (2 * math.pi / 3) + u * 4.4 + (c - 1) * 1.05
				local long = (c == 1 and 0.11 or 0.075) * (1 - 0.55 * u)
				local seg = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromScale(0.5 + rayon * math.cos(ang), 0.5 + rayon * math.sin(ang)),
					Size = UDim2.fromScale(long, (c == 1 and 0.024 or 0.016) * (1 - 0.4 * u)),
					Rotation = math.deg(ang) + 122, BackgroundColor3 = BLANC, BackgroundTransparency = 0.6 - 0.45 * u, BorderSizePixel = 0,
					ZIndex = 2 }, couche)
				nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, seg)
				table.insert(v.segments, { cadre = seg, u = u })
			end
		end
	end
	-- le bord : une lueur + un liseré avec un reflet qui fait le tour
	v.halo, v.traitHalo = anneau(g, 0.93, math.max(3, px * 0.035), BLANC, 0.55, 3)
	local _, rim = anneau(g, 0.93, math.max(2, px * 0.022), BLANC, 0, 3)
	v.reflet = nouveau("UIGradient", {}, rim)
	-- 2 cercles aspirés vers le centre
	v.cercles = {}
	for i = 1, 2 do
		local f, tr = anneau(g, 0.9, math.max(2, px * 0.012), BLANC, 1, 4)
		v.cercles[i] = { cadre = f, trait = tr, decal = (i - 1) * 0.5 }
	end
	-- 16 grains qui tournent en tombant vers le centre
	v.grains = {}
	for i = 1, 16 do
		v.grains[i] = { cadre = disque(g, 0.03, BLANC, 1, 5), a0 = hasard:NextNumber(0, math.pi * 2), ph = hasard:NextNumber(), vit = hasard:NextNumber(0.45, 0.85) }
	end
	-- le coeur lumineux qui bat, et l'éclair blanc quand quelqu'un entre
	v.lueur = disque(g, 0.42, BLANC, 0.55, 6)
	v.coeur = disque(g, 0.2, BLANC, 0.05, 6)
	v.flash = disque(g, 1, BLANC, 1, 7)
	-- en 3D : une lumière, et des étincelles aspirées dans le tourbillon
	v.lumiere = nouveau("PointLight", { Range = math.min(24, D * 1.5), Brightness = 1.6, Shadows = false }, plan)
	local aspi = plaque("Aspiration_" .. v.cle, repereVertical(v.centre + v.n * 0.7, v.n), Vector3.new(D * 0.95, D * 0.95, 0.5), dossier)
	v.emetteur = nouveau("ParticleEmitter", {
		Texture = TEXTURE_ETINCELLE, Rate = 10, Lifetime = NumberRange.new(1.2, 1.6), Speed = NumberRange.new(D * 0.26, D * 0.34),
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
		Size = NumberSequence.new({ NSK(0, 0.1), NSK(0.3, 0.32), NSK(1, 0.04) }),
		Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.2, 0.1), NSK(1, 0.7) }),
		LightEmission = 1, LightInfluence = 0, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), ZOffset = 0.3,
	}, aspi)
	v.pal = PALETTES[v.cle == "jouer" and "jouer" or "ferme"]
	peindreVortex(v, v.pal)
end

local function poserPortail(cle, marqueurs, versPlace)
	local volume = marqueurs:FindFirstChild(cle == "jouer" and "Portail_Jouer" or "Portail_Classe")
	local mv = marqueurs:FindFirstChild(cle == "jouer" and "Portail_Jouer_Vortex" or "Portail_Classe_Vortex")
	local v = { cle = cle, volume = (volume and volume:IsA("BasePart")) and volume or nil, dedans = false, dernier = -10, flashT = -10,
		phase = hasard:NextNumber(0, 10), temps = 0 }
	if mv and mv:IsA("BasePart") then
		-- lobby v3 : le plan du vortex couvre l'ouverture
		local pos, n, w, h = lirePlan(mv, versPlace)
		v.D, v.n, v.centre = math.min(w, h), n, pos + n * 0.12
	elseif v.volume then
		-- secours (lobby v2) : un rond posé sur la face du volume côté place, le bas au niveau du bas du volume
		local pos, n, w, h, ep = lirePlan(v.volume, versPlace)
		local D = math.min(w * 0.96, h * 1.75)
		v.D, v.n, v.centre = D, n, pos + n * (ep / 2 + 0.06) + Vector3.new(0, (D - h) / 2, 0)
	else
		return nil
	end
	if v.D >= 1 then construireVortex(v) end
	return v
end

local function animerVortex(v, t, dt)
	-- couleurs : fondu doux vers la palette voulue
	if v.melange then
		local u = math.min(1, (t - v.melange.t0) / 0.8)
		v.pal = melanger(v.melange.de, v.melange.vers, u)
		peindreVortex(v, v.pal)
		if u >= 1 then v.melange = nil end
	end
	local ferme = v.cible == "ferme"
	-- temps propre : le tourbillon accélère (match en cours) ou ralentit (fermé) sans à-coup
	v.temps += dt * (ferme and 0.2 or (v.cible == "direct" and 1.5 or 1))
	local tp = v.temps + v.phase
	for i, b in ipairs(v.bandes) do
		b.grad.Rotation = (tp * (i % 2 == 0 and -50 or 35) * (1 + i * 0.15)) % 360
	end
	v.couches[1].Rotation = -(tp * 40) % 360
	v.couches[2].Rotation = -(tp * 75) % 360
	v.reflet.Rotation = (tp * 120) % 360
	for _, c in ipairs(v.cercles) do
		local p = (tp * 0.6 + c.decal) % 1
		local tl = 0.9 - 0.82 * p
		c.cadre.Size = UDim2.fromScale(tl, tl)
		c.trait.Transparency = ferme and 1 or (1 - 0.75 * math.sin(math.pi * p))
	end
	for _, gr in ipairs(v.grains) do
		if ferme then
			gr.cadre.Visible = false
		else
			local p = (tp * gr.vit + gr.ph) % 1
			local rayon = 0.46 * (1 - p) ^ 1.25
			local ang = gr.a0 - p * 2.6
			local tl = 0.034 * (1 - 0.55 * p)
			gr.cadre.Visible = true
			gr.cadre.Position = UDim2.fromScale(0.5 + rayon * math.cos(ang), 0.5 + rayon * math.sin(ang))
			gr.cadre.Size = UDim2.fromScale(tl, tl)
			gr.cadre.BackgroundTransparency = p < 0.15 and (1 - p / 0.15 * 0.8) or (0.2 + 0.8 * ((p - 0.15) / 0.85) ^ 2)
		end
	end
	local s = 0.5 + 0.5 * math.sin(tp * 3.2)
	local tc = 0.18 + 0.05 * s
	v.coeur.Size = UDim2.fromScale(tc, tc)
	local tl = 0.38 + 0.08 * s
	v.lueur.Size = UDim2.fromScale(tl, tl)
	-- éclair quand on entre
	local u = (t - v.flashT) / 0.55
	local enFlash = u >= 0 and u < 1
	v.flash.BackgroundTransparency = enFlash and (0.1 + 0.9 * u) or 1
	if not ferme then
		v.lumiere.Brightness = 1.3 + 0.5 * s + (enFlash and (1 - u) * 5 or 0)
	end
end

-- toutes les 0,25 s : la couleur voulue de chaque tourbillon (vert = match en cours ; violet = classé ouvert)
local function majPortails()
	for cle, v in pairs(portails) do
		if v.gui then
			local cible
			if cle == "jouer" then
				-- (2026-12-12, LOBBY v4) FERMÉ tant qu'aucune partie n'est lancée (attente, vote, fin) ; ouvert et vert
				-- pendant le match (demande du user). Le serveur rend la barrière solide hors match (LobbyMonde).
				local direct = ReplicatedStorage:GetAttribute("Etat") == "Match" and ReplicatedStorage:GetAttribute("ServeurClasse") ~= true
				cible = direct and "direct" or "ferme"
			else
				cible = classeOuverte() and "classe" or "ferme"
			end
			if cible ~= v.cible then
				local premier = v.cible == nil
				v.cible = cible
				if premier then
					v.pal = PALETTES[cible]
					v.melange = nil
					peindreVortex(v, v.pal)
				else
					v.melange = { t0 = os.clock(), de = v.pal, vers = PALETTES[cible] }
				end
				v.emetteur.Enabled = cible ~= "ferme"
				v.lumiere.Enabled = cible ~= "ferme"
				v.gui.Brightness = cible == "ferme" and 0.45 or 1.3
			end
		end
	end
end

---------------------------------------------------------------------------
-- FLASH PLEIN ÉCRAN (aspiration puis éclair)
---------------------------------------------------------------------------
local flashGui, flashJeton = nil, 0
local function flashEcran(couleur, fort)
	if not FLASH_PORTAIL then return end
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	if not pg then return end
	if not (flashGui and flashGui.Parent) then
		flashGui = nouveau("ScreenGui", { Name = "LobbyPortailFlash", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 20,
			ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
	end
	flashJeton += 1
	local jeton = flashJeton
	flashGui:ClearAllChildren()
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize or Vector2.new(1280, 720)
	local clair = couleur:Lerp(BLANC, 0.55)
	local function tw(o, duree, props, sens)
		local t = TweenService:Create(o, TweenInfo.new(duree, Enum.EasingStyle.Quad, sens or Enum.EasingDirection.In), props)
		t:Play()
		return t
	end
	local duree = 0.3
	if fort then
		-- un anneau épais de la couleur du portail qui part des bords et file au centre de l'écran
		local iris = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			Size = UDim2.fromScale(2.8, 2.8), BackgroundTransparency = 1 }, flashGui)
		nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, iris)
		local trait = nouveau("UIStroke", { Thickness = vs.Y * 0.3, Color = couleur, Transparency = 0.5 }, iris)
		tw(iris, duree, { Size = UDim2.fromScale(0.04, 0.04) })
		tw(trait, duree, { Thickness = vs.Y * 0.03, Transparency = 0.15 })
		-- des traînées qui filent vers le centre
		local rayon = vs.Magnitude * 0.55
		for i = 1, 10 do
			local a = (i / 10) * math.pi * 2 + hasard:NextNumber(-0.2, 0.2)
			local trainee = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Rotation = math.deg(a),
				Position = UDim2.new(0.5, math.cos(a) * rayon, 0.5, math.sin(a) * rayon), Size = UDim2.fromOffset(vs.Y * 0.35, math.max(3, vs.Y * 0.012)),
				BackgroundColor3 = clair, BackgroundTransparency = 0.25, BorderSizePixel = 0 }, flashGui)
			tw(trainee, duree, { Position = UDim2.new(0.5, math.cos(a) * vs.Y * 0.04, 0.5, math.sin(a) * vs.Y * 0.04),
				Size = UDim2.fromOffset(vs.Y * 0.05, math.max(2, vs.Y * 0.006)), BackgroundTransparency = 0.6 })
		end
	end
	-- l'éclair
	local eclair = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = clair, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 5 }, flashGui)
	task.delay(fort and duree * 0.85 or 0, function()
		if jeton ~= flashJeton or not eclair.Parent then return end
		eclair.BackgroundTransparency = fort and 0.05 or 0.5
		tw(eclair, fort and 0.5 or 0.35, { BackgroundTransparency = 1 }, Enum.EasingDirection.Out)
	end)
	task.delay(1.2, function()
		if jeton == flashJeton and flashGui then flashGui:ClearAllChildren() end
	end)
end

-- on vient d'entrer dans un portail
local function entrerPortail(v)
	local maintenant = os.clock()
	if maintenant - v.dernier < 1.5 then return end
	if v.cle == "jouer" then
		if ReplicatedStorage:GetAttribute("ServeurClasse") == true then return end
		-- (2026-12-12, LOBBY v4) portail fermé (aucune partie lancée) : rien ne se lance, un petit message dit quoi faire
		if ReplicatedStorage:GetAttribute("Etat") ~= "Match" then
			v.dernier = maintenant
			local hud = ctx.modules.Hud
			if hud and type(hud.portailFerme) == "function" then
				pcall(hud.portailFerme)
			else
				S.son("Refus")
				P.toast("The portal opens when a match starts. Press PLAY!", false)
			end
			return
		end
		v.dernier = maintenant
		S.son("Portail")
		v.flashT = maintenant
		if v.emetteur then v.emetteur:Emit(30) end
		flashEcran((v.pal or PALETTES.jouer)[2], true)
		local hud = ctx.modules.Hud
		if hud and type(hud.entrerPortail) == "function" then
			local ok, err = pcall(hud.entrerPortail)
			if not ok then warn("[LOBBY] portail : " .. tostring(err)) end
		elseif hud and type(hud.jouer) == "function" and not joueur:GetAttribute("Pret") then
			-- (ancien Hud sans entrerPortail) : comme avant, on s'inscrit à la prochaine partie
			pcall(hud.jouer, true)
			P.toast("Joining the next match!", true)
		end
	else
		if ctx.enAttente() and ReplicatedStorage:GetAttribute("Etat") == "Vote" then return end
		v.dernier = maintenant
		S.son("Portail")
		if classeOuverte() then
			v.flashT = maintenant
			if v.emetteur then v.emetteur:Emit(20) end
			flashEcran(PALETTES.classe[2], false)
		end
		ctx.ouvrir("classe")
	end
end

---------------------------------------------------------------------------
-- ÉCRAN D'ÉTAT DU PORTAIL PLAY
---------------------------------------------------------------------------
local function construireEcran(cf, w, h)
	local plan = plaque("EcranJouer", cf, Vector3.new(w, h, 0.05), dossier)
	local g = surface(plan, PPS_ECRAN, 1.5)
	local bande = (w / h) >= 4.5
	local hpx = h * PPS_ECRAN
	local ep = math.max(3, hpx * 0.05)
	local e = { gui = g, bande = bande }
	-- fond sombre arrondi, bordé de la couleur de l'état (le trait est à l'extérieur : le fond est rentré d'autant)
	local fond = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -2 * ep, 1, -2 * ep),
		BackgroundColor3 = FOND, BackgroundTransparency = 0.04, BorderSizePixel = 0 }, g)
	nouveau("UICorner", { CornerRadius = UDim.new(bande and 0.3 or 0.14, 0) }, fond)
	e.bord = nouveau("UIStroke", { Thickness = ep, Color = THEMES.jouer, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, fond)
	local epT = math.max(2, hpx * (bande and 0.04 or 0.022))
	-- pastille rouge « LIVE » (match en cours)
	local pil = nouveau("Frame", { BackgroundColor3 = ROUGE_DIRECT, BorderSizePixel = 0, Visible = false,
		Position = bande and UDim2.fromScale(0.015, 0.18) or UDim2.fromScale(0.03, 0.1),
		Size = bande and UDim2.fromScale(0.11, 0.64) or UDim2.fromScale(0.16, 0.34) }, fond)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, pil)
	nouveau("UIStroke", { Thickness = 2, Color = ENCRE, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, pil)
	e.point = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.2, 0.5), Size = UDim2.fromScale(0.3, 0.3),
		BackgroundColor3 = BLANC, BorderSizePixel = 0 }, pil)
	nouveau("UIAspectRatioConstraint", { AspectRatio = 1 }, e.point)
	nouveau("UICorner", { CornerRadius = UDim.new(0.5, 0) }, e.point)
	texte(pil, { Position = UDim2.fromScale(0.32, 0.12), Size = UDim2.fromScale(0.62, 0.76), Text = "LIVE" }, 1.5)
	e.pilule = pil
	if bande then
		e.titre = texte(fond, { Position = UDim2.fromScale(0.03, 0.1), Size = UDim2.fromScale(0.43, 0.8), TextXAlignment = Enum.TextXAlignment.Left }, epT)
		e.ligne = texte(fond, { Position = UDim2.fromScale(0.47, 0.22), Size = UDim2.fromScale(0.38, 0.56), TextXAlignment = Enum.TextXAlignment.Left }, epT * 0.8)
		e.chrono = texte(fond, { Position = UDim2.fromScale(0.86, 0.15), Size = UDim2.fromScale(0.12, 0.7) }, epT)
	else
		e.titre = texte(fond, { Position = UDim2.fromScale(0.2, 0.04), Size = UDim2.fromScale(0.6, 0.5) }, epT * 1.4)
		e.chrono = texte(fond, { Position = UDim2.fromScale(0.81, 0.1), Size = UDim2.fromScale(0.16, 0.34) }, epT)
		e.ligne = texte(fond, { Position = UDim2.fromScale(0.04, 0.58), Size = UDim2.fromScale(0.92, 0.32) }, epT)
	end
	return e
end

local function poserEcran(marqueurs, versPlace)
	local m = marqueurs:FindFirstChild("Portail_Jouer_Ecran")
	if m and m:IsA("BasePart") then
		local pos, n, w, h = lirePlan(m, versPlace)
		return construireEcran(repereVertical(pos + n * 0.12, n), w, h)
	end
	-- secours (lobby v2) : un bandeau juste au-dessus de l'enseigne PLAY (sous le titre du jeu s'il y en a un)
	local ens = marqueurs:FindFirstChild("Enseigne_Jouer")
	if not (ens and ens:IsA("BasePart")) then return nil end
	local pos, n, w, h = lirePlan(ens, versPlace)
	local haut = pos.Y + h / 2
	local libre = 2.6
	local titre = marqueurs:FindFirstChild("Enseigne_Titre")
	if titre and titre:IsA("BasePart") then
		local tpos, _, _, th = lirePlan(titre, versPlace)
		local bas = tpos.Y - th / 2
		if bas > haut then libre = math.min(libre, bas - haut) end
	end
	local hb = math.clamp(libre - 0.3, 1.2, 2.4)
	return construireEcran(repereVertical(Vector3.new(pos.X, haut + 0.15 + hb / 2, pos.Z) + n * 0.06, n), w * 0.85, hb)
end

-- toutes les 0,25 s : ce qui se passe, dit simplement
local function majEcran()
	local e = ecran
	if not e then return end
	local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local reste = fin > 0 and math.max(0, math.ceil(fin - workspace:GetServerTimeNow())) or 0
	local chrono = reste > 0 and string.format("%d:%02d", reste // 60, reste % 60) or ""
	local pret = joueur:GetAttribute("Pret") == true
	local theme, titre, ligne, direct = "jouer", "PLAY", "", false
	if ReplicatedStorage:GetAttribute("ServeurClasse") == true then
		theme, titre, chrono = "classe", "RANKED DUEL", ""
		ligne = (etat == "Match") and "Duel live!" or "Waiting for your opponent..."
	elseif etat == "Match" then
		theme, titre, direct = "direct", "JUMP IN!", true
		local carte = tostring(ReplicatedStorage:GetAttribute("Carte") or "")
		ligne = (carte ~= "") and ("Match live on " .. string.upper(carte)) or "STEP IN TO PLAY!"
	elseif etat == "Vote" then
		-- (2026-12-12, LOBBY v4) hors match le portail est FERMÉ : on dit de cliquer sur PLAY
		theme, titre = "vote", "MAP VOTE"
		ligne = pret and "Vote for the map!" or "PRESS PLAY TO JOIN!"
	elseif etat == "Fin" then
		titre = "NEXT MATCH SOON"
		ligne = pret and "Next match starts soon..." or "PRESS PLAY TO JOIN!"
	else
		ligne = pret and "Finding a match..." or "PRESS PLAY TO START!"
	end
	local coul = THEMES[theme]
	ecrire(e.titre, titre)
	ecrire(e.ligne, ligne)
	ecrire(e.chrono, chrono)
	e.titre.TextColor3 = coul
	e.chrono.TextColor3 = coul
	e.bord.Color = coul
	if e.pilule.Visible ~= direct then
		e.pilule.Visible = direct
		if e.bande then
			-- en bandeau, le titre se pousse pour laisser la place à la pastille
			e.titre.Position = UDim2.fromScale(direct and 0.14 or 0.03, 0.1)
			e.titre.Size = UDim2.fromScale(direct and 0.32 or 0.43, 0.8)
		end
	end
	if direct then e.point.BackgroundTransparency = (os.clock() % 1 < 0.6) and 0 or 0.8 end
end

---------------------------------------------------------------------------
-- INSTALLATION, SURVEILLANCE, ANIMATION
---------------------------------------------------------------------------
-- plus d'invites « E » : une ProximityPrompt « Panneau » du serveur est coupée chez ce joueur
local function couperInvite(d)
	if not d:IsA("ProximityPrompt") then return end
	if type(d:GetAttribute("Panneau")) == "string" then
		d.Enabled = false
		return
	end
	local c
	c = d:GetAttributeChangedSignal("Panneau"):Connect(function()
		if type(d:GetAttribute("Panneau")) == "string" then
			c:Disconnect()
			d.Enabled = false
		end
	end)
end

local function installerTout(lobby, marqueurs)
	if dossier then dossier:ClearAllChildren() end
	ronds, portails, ecran = {}, {}, nil
	amorce = true
	local versPlace = lobby:GetPivot().Position
	if RONDS_AU_SOL then
		for _, def in ipairs(RONDS) do
			local ok, r = pcall(poserRond, def, marqueurs, versPlace)
			if ok and r then
				table.insert(ronds, r)
			elseif not ok then
				warn("[LOBBY] rond " .. def.zone .. " : " .. tostring(r))
			end
		end
	end
	for _, cle in ipairs({ "jouer", "classe" }) do
		local ok, v = pcall(poserPortail, cle, marqueurs, versPlace)
		if ok and v then
			portails[cle] = v
		elseif not ok then
			warn("[LOBBY] portail " .. cle .. " : " .. tostring(v))
		end
	end
	local ok, e = pcall(poserEcran, marqueurs, versPlace)
	if ok then ecran = e else warn("[LOBBY] écran du portail : " .. tostring(e)) end
	pcall(majPortails)
	pcall(majEcran)
end

-- toutes les 0,1 s : sur quel rond, dans quel portail ?
local function surveiller()
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if not hrp or not ctx.dansLobby() or not (dossier and dossier.Parent) then
		amorce = true
		dernierePos = nil
		return
	end
	if perso ~= persoVu then
		persoVu = perso
		amorce = true
	end
	local p = hrp.Position
	local avant = dernierePos
	dernierePos = p
	local premier = amorce
	amorce = false
	if premier then avant = nil end
	for _, r in ipairs(ronds) do
		local dx, dz = p.X - r.centre.X, p.Z - r.centre.Z
		local dist = math.sqrt(dx * dx + dz * dz)
		local dy = p.Y - r.centre.Y
		local hauteurOk = dy >= DESSUS_MIN and dy <= DESSUS_MAX
		if r.dedans then
			if dist > r.R + MARGE_SORTIE or dy < DESSUS_MIN - 2 or dy > DESSUS_MAX + 3 then r.dedans = false end
		elseif dist <= r.R and hauteurOk then
			r.dedans = true
			if not premier then entrerRond(r) end
		elseif avant and hauteurOk and (p - avant).Magnitude < 40 and distSegment(avant, p, r.centre) <= r.R then
			-- traversé en glissant entre deux tours : ça ouvre aussi (on est déjà ressorti)
			entrerRond(r)
		end
	end
	for _, v in pairs(portails) do
		local vol = v.volume
		local d = (vol ~= nil and vol.Parent ~= nil) and dedans(vol, p) or false
		if not premier and not v.dedans and (d or (avant and vol and vol.Parent and traverse(vol, avant, p))) then entrerPortail(v) end
		v.dedans = d
	end
end

local function animerTout(t, dt)
	for _, r in ipairs(ronds) do
		r.allume += ((r.dedans and 1 or 0) - r.allume) * math.min(1, dt * 6)
		if visible(r.centre, r.R) then animerRond(r, t) end
	end
	for _, v in pairs(portails) do
		if v.gui and visible(v.centre, v.D / 2) then animerVortex(v, t, dt) end
	end
end

local function demarrer()
	local cumul, erreurVue = 0, false
	RunService.Heartbeat:Connect(function(dt)
		if not (dossier and dossier.Parent) then return end
		cumul += dt
		if cumul < 1 / IMAGES_PAR_S then return end
		local pas = math.min(cumul, 0.25)
		cumul = 0
		local ok, err = pcall(animerTout, os.clock(), pas)
		if not ok and not erreurVue then
			erreurVue = true
			warn("[LOBBY] zones (animation) : " .. tostring(err))
		end
	end)
	task.spawn(function()
		local erreurs = 0
		while true do
			task.wait(0.1)
			local ok, err = pcall(surveiller)
			if not ok and erreurs < 3 then
				erreurs += 1
				warn("[LOBBY] zones : " .. tostring(err))
			end
		end
	end)
	task.spawn(function()
		while true do
			task.wait(0.25)
			if dossier and dossier.Parent then
				pcall(majPortails)
				pcall(majEcran)
			end
		end
	end)
end

function M.init(contexte)
	ctx = contexte
	S, P = ctx.S, ctx.P
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		for _, d in ipairs(lobby:GetDescendants()) do couperInvite(d) end
		lobby.DescendantAdded:Connect(couperInvite)
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if not marqueurs then return end
		dossier = nouveau("Folder", { Name = "LobbyZonesClient" }, workspace)
		installerTout(lobby, marqueurs)
		-- un marqueur utile arrive (ou part) plus tard (streaming) : on repose tout, une fois
		local prevu = false
		local function pertinent(nom)
			return string.match(nom, "^Rond_") ~= nil or string.match(nom, "^Portail_") ~= nil or string.match(nom, "^Marqueur_Zone_") ~= nil
				or nom == "Enseigne_Jouer" or nom == "Enseigne_Titre"
		end
		local function prevoir(c)
			if prevu or not pertinent(c.Name) then return end
			prevu = true
			task.delay(0.5, function()
				prevu = false
				local ok, err = pcall(installerTout, lobby, marqueurs)
				if not ok then warn("[LOBBY] zones : " .. tostring(err)) end
			end)
		end
		marqueurs.ChildAdded:Connect(prevoir)
		marqueurs.ChildRemoved:Connect(prevoir)
		-- en match : tout ce qui est dessiné ici sort du monde (plus rien ne tourne, plus rien ne brille)
		ctx.surMode(function(enLobby)
			if dossier then dossier.Parent = enLobby and workspace or nil end
		end)
		demarrer()
	end)
end

return M
