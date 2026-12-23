--[[
	SIX SHOTS — LOBBY : TITRE VIP (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-13, LOBBY v5, agent ÉCONOMIE
	Le user : « la personne qui possède un passe VIP, dans le lobby, au-dessus de son pseudo, ce soit indiqué, vraiment
	stylé ». Chaque client dessine, au-dessus de la tête de CHAQUE joueur VIP qui est au lobby (attribut joueur « VIP »
	posé par le serveur : Economie, game pass VIP), une plaque « VIP » en laiton champagne (la signature du lobby v5) :
	liseré où court une lumière, reflet qui passe, deux petits éclats qui scintillent, halo doux ; et son pseudo juste en
	dessous (le nom Roblox par défaut est caché chez nous pour ne pas l'avoir deux fois).
	- Caché en match (attribut EnArene du joueur VIP) : rien qui aide à gagner, rien par-dessus la barre de vie du match.
	- Le joueur LOCAL en match : tout est retiré (et l'animation s'arrête) ; tout revient à son retour au lobby.
	- Le BillboardGui est rangé dans la tête du perso (objet local à ce client) : ClientTraduction ne le traduit pas
	  (il ignore les persos) et AutoLocalize = false (le pseudo et « VIP » ne se traduisent jamais).
	- Une seule boucle (Heartbeat, ~30 images/s) anime tous les titres ; elle s'arrête quand il n'y en a aucun.
	init(ctx) est appelé par ClientLobby (ctx.surMode) ; M.arreter() retire tout.
	(2026-12-23, demande du user) TROIS TITRES et UN BADGE :
	- attribut « Titre » (posé par le serveur, ArenaServer) = « OWNER » (laque noire et rubis, double liseré d'or) ou « ADMIN »
	  (bleu nuit, platine, lumière glacée) ; et « VIP ». TOUS ceux qu'il a et n'a pas retirés, côte à côte (OWNER ou ADMIN à gauche,
	  VIP à droite) : C.titresMontres ; il les met ou les retire dans INVENTORY > TITLES (module Titres).
	  M.plaque(parent, id, hauteur, props) : la même plaque animée dans un menu.
	- attribut « BadgeSaison » = n : le badge « VIP SEASON n » (image C.BADGES_VIP[n]), petit, à gauche du pseudo. Un joueur qui
	  n'a que le badge : badge + pseudo, sans plaque.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Commun = require(game:GetService("ReplicatedStorage"):WaitForChild("LobbyCommun"))

local M = {}
local joueur = Players.LocalPlayer

-- RÉGLAGES
local REG = {
	MONTRER_LE_SIEN = true,          -- le joueur VIP voit aussi son propre titre (il l'a acheté : il doit le voir)
	TAILLE = UDim2.new(4.2, 30, 1.9, 14), -- en studs (rétrécit avec la distance comme un vrai objet) + un minimum en pixels
	AU_DESSUS = 0.95,                -- studs entre le centre de la tête et le bas du titre (juste au-dessus des cheveux)
	DISTANCE_MAX = 70,               -- au-delà, rien n'est dessiné (le lobby fait ~100 studs de large)
	PERIODE_REFLET = 2.8,            -- s entre deux reflets qui passent sur la plaque
	DUREE_REFLET = 0.85,             -- s que met le reflet à traverser la plaque
	TOUR_LISERE = 3.6,               -- s pour que la lumière du liseré fasse le tour
	IMAGES_PAR_SECONDE = 30,         -- fréquence de l'animation (suffisant, léger sur téléphone)
}
-- couleurs : laiton champagne (DA du lobby v5 : liserés champagne 205, 175, 125), texte gravé brun très foncé
local OR_CLAIR = Color3.fromRGB(255, 241, 204)
local OR_MOYEN = Color3.fromRGB(226, 192, 124)
local OR_FONCE = Color3.fromRGB(196, 156, 92)
local GRAVURE = Color3.fromRGB(56, 37, 12)
local NOM = Color3.fromRGB(255, 246, 226)
local ENCRE = Color3.fromRGB(20, 22, 30)
local BLANC = Color3.new(1, 1, 1)

-- dégradé : { { position, couleur }, ... }
local function suite(l)
	local k = {}
	for i, e in ipairs(l) do k[i] = ColorSequenceKeypoint.new(e[1], e[2]) end
	return ColorSequence.new(k)
end
local rgb = Color3.fromRGB
-- (2026-12-23) les titres : l, h = taille de la plaque (part du titre) ; fond et texte = dégradés du haut vers le bas ; lisere =
-- { sombre, moyen, lumière } ; interieur = second liseré fin ; gemme = pierre des deux bouts (nil = losanges gravés)
local STYLES = {
	VIP = { texte = "VIP", l = 0.62, h = 0.52, tour = REG.TOUR_LISERE, epais = 2, halo = OR_MOYEN, nom = NOM, reflet = 0.42,
		fond = suite({ { 0, OR_CLAIR }, { 0.42, OR_MOYEN }, { 0.58, OR_FONCE }, { 1, rgb(240, 214, 152) } }),
		lisere = { rgb(150, 108, 44), rgb(205, 165, 98), BLANC }, lettres = suite({ { 0, GRAVURE }, { 1, GRAVURE } }) },
	ADMIN = { texte = "ADMIN", l = 0.84, h = 0.54, tour = 3, epais = 2.5, halo = rgb(120, 175, 255), nom = rgb(228, 240, 255), reflet = 0.62,
		fond = suite({ { 0, rgb(44, 66, 116) }, { 0.46, rgb(20, 32, 66) }, { 0.54, rgb(11, 18, 42) }, { 1, rgb(28, 46, 90) } }),
		lisere = { rgb(112, 124, 148), rgb(188, 200, 220), rgb(225, 247, 255) },
		lettres = suite({ { 0, BLANC }, { 0.5, rgb(206, 220, 240) }, { 1, rgb(150, 178, 220) } }),
		gemme = suite({ { 0, rgb(190, 232, 255) }, { 0.5, rgb(72, 146, 255) }, { 1, rgb(24, 66, 170) } }) },
	OWNER = { texte = "OWNER", l = 0.94, h = 0.6, tour = 2.4, epais = 3, halo = rgb(255, 70, 70), nom = rgb(255, 232, 178), reflet = 0.6,
		fond = suite({ { 0, rgb(120, 14, 26) }, { 0.4, rgb(58, 6, 14) }, { 0.56, rgb(16, 4, 8) }, { 1, rgb(84, 10, 20) } }),
		lisere = { rgb(168, 112, 28), rgb(244, 196, 92), rgb(255, 252, 228) }, interieur = rgb(236, 186, 88),
		lettres = suite({ { 0, rgb(255, 250, 222) }, { 0.48, rgb(255, 214, 118) }, { 0.56, rgb(226, 160, 52) }, { 1, rgb(255, 224, 146) } }),
		gemme = suite({ { 0, rgb(255, 178, 178) }, { 0.45, rgb(238, 30, 56) }, { 1, rgb(120, 4, 22) } }) },
}
local ECART = 0.05 -- entre deux plaques côte à côte (part de la largeur normale d'un titre)
local PROPORTION = REG.TAILLE.X.Scale / REG.TAILLE.Y.Scale -- largeur / hauteur du cadre d'un titre
local badges = {} -- [n] = image du badge de la saison n (LobbyCommun.BADGES_VIP), donné par init

local titres = {}     -- [Player ou cadre d'un menu] = { bb, hum, ancien (DisplayDistanceType d'avant), anims = { une par plaque } }
local connexions = {} -- [Player] = { connexions de ce joueur }
local versions = {}   -- [Player] = n : une pose en attente (tête pas encore là) est abandonnée si n a changé
local generales = {}  -- connexions générales (PlayerAdded / PlayerRemoving)
local boucle = nil    -- connexion Heartbeat (seulement s'il y a au moins un titre)
local actif = false   -- le joueur LOCAL est au lobby (sinon : aucun titre)
local cumul = 0

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function arrondi(parent, rayon)
	return nouveau("UICorner", { CornerRadius = rayon or UDim.new(0.5, 0) }, parent)
end
local function police(poids, secours)
	local ok, f = pcall(function() return Font.new("rbxasset://fonts/families/Montserrat.json", poids) end)
	if ok and f then return f end
	return Font.fromEnum(secours)
end

---------------------------------------------------------------------------
-- LA PLAQUE
---------------------------------------------------------------------------
-- un petit éclat à 4 branches (deux barres croisées) qui scintille
local function eclat(parent, pos, taille)
	local e = nouveau("Frame", { Name = "Eclat", AnchorPoint = Vector2.new(0.5, 0.5), Position = pos, Size = UDim2.fromScale(taille, taille),
		BackgroundTransparency = 1, ZIndex = 6 }, parent)
	nouveau("UIAspectRatioConstraint", { AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height }, e)
	local barres = {}
	for _, s in ipairs({ UDim2.fromScale(0.2, 1), UDim2.fromScale(1, 0.2) }) do
		local b = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = s,
			BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, ZIndex = 6 }, e)
		arrondi(b)
		table.insert(barres, b)
	end
	return e, barres
end

-- largeur / hauteur d'un pseudo (pour coller le badge juste devant)
local function proportion(texte, fonte)
	local ok, v = pcall(function()
		local p = Instance.new("GetTextBoundsParams")
		p.Text, p.Font, p.Size, p.Width = texte, fonte, 40, 4000
		return game:GetService("TextService"):GetTextBoundsAsync(p)
	end)
	if ok and v and v.Y > 0 then return v.X / v.Y + 0.1 end
	return math.max(1, (utf8.len(texte) or #texte) * 0.52)
end

-- (2026-12-23) UNE plaque (halo, métal, mot, reflet, éclats) dans bb, un cadre aux proportions d'un titre ; st = un des STYLES,
-- cy = hauteur du milieu de la plaque (part du cadre), phase = décalage de l'animation. Renvoie ce que la boucle anime.
local function plaqueDe(bb, st, cy, phase)
	-- halo doux derrière la plaque (il respire)
	local halo = nouveau("Frame", { Name = "Halo", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, cy),
		Size = UDim2.fromScale(st.l + 0.12, st.h + 0.18), BackgroundColor3 = st.halo, BackgroundTransparency = 0.82, BorderSizePixel = 0, ZIndex = 1 }, bb)
	arrondi(halo, UDim.new(0.45, 0))
	-- la plaque : laiton champagne, bande claire en haut et en bas (reflet métallique)
	local plaque = nouveau("Frame", { Name = "Plaque", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, cy),
		Size = UDim2.fromScale(st.l, st.h), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, ZIndex = 2 }, bb)
	arrondi(plaque, UDim.new(0.3, 0))
	nouveau("UIGradient", { Rotation = 90, Color = st.fond }, plaque)
	if st.interieur then
		local dedans = nouveau("Frame", { Name = "Interieur", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.95, 0.78), BackgroundTransparency = 1, ZIndex = 3 }, plaque)
		arrondi(dedans, UDim.new(0.26, 0))
		nouveau("UIStroke", { Thickness = 1, Color = st.interieur, Transparency = 0.25, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, dedans)
	end
	-- le liseré : une lumière blanche court tout autour (dégradé du contour qui tourne)
	local lisere = nouveau("UIStroke", { Thickness = st.epais, Color = Color3.new(1, 1, 1), ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		LineJoinMode = Enum.LineJoinMode.Round }, plaque)
	local gLisere = nouveau("UIGradient", { Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, st.lisere[1]), ColorSequenceKeypoint.new(0.4, st.lisere[2]),
		ColorSequenceKeypoint.new(0.5, st.lisere[3]), ColorSequenceKeypoint.new(0.6, st.lisere[2]),
		ColorSequenceKeypoint.new(1, st.lisere[1]) }) }, lisere)
	-- le mot, entre deux losanges (gravés, ou deux pierres serties)
	local texte = nouveau("TextLabel", { Name = "Texte", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.53),
		Size = UDim2.fromScale(st.gemme and 0.68 or 0.56, 0.74), BackgroundTransparency = 1, Text = st.texte, TextScaled = true, TextColor3 = BLANC,
		FontFace = police(Enum.FontWeight.Heavy, Enum.Font.GothamBlack), AutoLocalize = false, ZIndex = 4 }, plaque)
	nouveau("UITextSizeConstraint", { MaxTextSize = 48, MinTextSize = 8 }, texte)
	nouveau("UIGradient", { Rotation = 90, Color = st.lettres }, texte)
	for _, x in ipairs(st.gemme and { 0.09, 0.91 } or { 0.13, 0.87 }) do
		local l = nouveau("Frame", { Name = "Losange", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, 0.53),
			Size = UDim2.fromScale(st.gemme and 0.3 or 0.2, st.gemme and 0.3 or 0.2), Rotation = 45, BackgroundColor3 = st.gemme and BLANC or GRAVURE,
			BorderSizePixel = 0, ZIndex = 4 }, plaque)
		nouveau("UIAspectRatioConstraint", { AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height }, l)
		if st.gemme then
			nouveau("UIGradient", { Rotation = 45, Color = st.gemme }, l)
			nouveau("UIStroke", { Thickness = 1.2, Color = st.lisere[2], ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, l)
		end
	end
	-- le reflet qui passe (bande blanche en biais, par-dessus le texte comme sur du métal poli)
	local reflet = nouveau("Frame", { Name = "Reflet", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1),
		BackgroundTransparency = 0, BorderSizePixel = 0, ZIndex = 5 }, plaque)
	arrondi(reflet, UDim.new(0.3, 0))
	local gReflet = nouveau("UIGradient", { Rotation = 22, Offset = Vector2.new(-1.3, 0), Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.5, st.reflet),
		NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) }) }, reflet)
	-- deux éclats aux coins de la plaque
	local e1, b1 = eclat(bb, UDim2.fromScale(0.5 - st.l * 0.47, cy + 0.02 - st.h * 0.5), 0.2)
	local e2, b2 = eclat(bb, UDim2.fromScale(0.5 + st.l * 0.48, cy - 0.02 + st.h * 0.5), 0.16)
	return { tour = st.tour, halo = halo, gLisere = gLisere, gReflet = gReflet, eclats = { { e1, b1, 0 }, { e2, b2, 2.1 } }, phase = phase }
end

-- liste = les STYLES à montrer, de gauche à droite (vide = seulement le badge et le pseudo) ; image = badge de saison (nil = aucun)
local function construire(pl, liste, image)
	local total = 0
	for i, st in ipairs(liste) do total += st.l + (i > 1 and ECART or 0) end
	local large = math.max(1, total) -- largeur du tout, en largeurs normales d'un titre
	local bb = nouveau("BillboardGui", {
		Name = "TitreVIP", Size = UDim2.new(REG.TAILLE.X.Scale * large, REG.TAILLE.X.Offset * large, REG.TAILLE.Y.Scale, REG.TAILLE.Y.Offset),
		SizeOffset = Vector2.new(0, 0.5), -- le BAS du titre est au point d'attache
		StudsOffsetWorldSpace = Vector3.new(0, REG.AU_DESSUS, 0), MaxDistance = REG.DISTANCE_MAX, AlwaysOnTop = false,
		LightInfluence = 0, Brightness = 1.15, ResetOnSpawn = false, AutoLocalize = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	-- départ décalé par joueur (et par plaque) : les titres ne scintillent pas tous ensemble
	local phase = (math.abs(pl.UserId) % 997) / 997 * REG.PERIODE_REFLET
	local anims, x = {}, 0.5 - total / large / 2
	for i, st in ipairs(liste) do
		local cadre = nouveau("Frame", { Name = "Titre" .. st.texte, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x + st.l / large / 2, 0),
			Size = UDim2.fromScale(1 / large, 1), BackgroundTransparency = 1, ZIndex = i }, bb)
		table.insert(anims, plaqueDe(cadre, st, 0.31, phase + (i - 1) * 0.45))
		x += (st.l + ECART) / large
	end
	-- le pseudo (nom affiché Roblox), juste sous la plaque ; le badge de saison collé devant lui (un seul bloc centré)
	local fonte = police(Enum.FontWeight.Bold, Enum.Font.GothamBold)
	local prop = image and proportion(pl.DisplayName, fonte) or 0
	-- hauteur de la ligne : 0.4 du titre, moins si le pseudo est long (l'ensemble tient dans 1,15 fois la largeur)
	local BADGE = 1.55 -- hauteur du badge par rapport au pseudo
	local parHauteur = PROPORTION * large
	local h = image and math.min(0.36, 1.15 * parHauteur / (prop + BADGE + 0.12)) or 0.4
	local ligne = nouveau("Frame", { Name = "Ligne", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.fromScale(1, h), BackgroundTransparency = 1, ZIndex = 8 }, bb)
	local nom = nouveau("TextLabel", { Name = "Pseudo", LayoutOrder = 2, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1,
		Text = pl.DisplayName, TextScaled = true, TextColor3 = liste[1] and liste[1].nom or BLANC,
		TextStrokeColor3 = ENCRE, TextStrokeTransparency = 0.3, FontFace = fonte, AutoLocalize = false, ZIndex = 3 }, ligne)
	nouveau("UITextSizeConstraint", { MaxTextSize = image and 60 or 28, MinTextSize = 9 }, nom)
	if image then
		nouveau("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
			VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0.012, 0) }, ligne)
		nouveau("UIAspectRatioConstraint", { AspectRatio = prop, DominantAxis = Enum.DominantAxis.Height, AspectType = Enum.AspectType.ScaleWithParentSize }, nom)
		local b = nouveau("ImageLabel", { Name = "BadgeSaison", LayoutOrder = 1, Size = UDim2.fromScale(BADGE, BADGE), BackgroundTransparency = 1,
			Image = image, ScaleType = Enum.ScaleType.Fit, ZIndex = 4 }, ligne)
		nouveau("UIAspectRatioConstraint", { AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height, AspectType = Enum.AspectType.ScaleWithParentSize }, b)
	end
	return bb, anims
end

---------------------------------------------------------------------------
-- ANIMATION (une boucle pour tous les titres)
---------------------------------------------------------------------------
local function animer(dt)
	cumul += dt
	if cumul < 1 / REG.IMAGES_PAR_SECONDE then return end
	cumul = 0
	local t = os.clock()
	for _, ti in pairs(titres) do
		for _, a in ipairs(ti.bb.Parent and ti.anims or {}) do
			-- lumière du liseré qui fait le tour
			a.gLisere.Rotation = (t / a.tour * 360) % 360
			-- reflet : traverse la plaque en DUREE_REFLET, puis attend la fin de la période
			local k = ((t + a.phase) % REG.PERIODE_REFLET) / REG.DUREE_REFLET
			a.gReflet.Offset = Vector2.new(k <= 1 and (-1.3 + 2.6 * k) or 1.3, 0)
			-- halo qui respire doucement
			a.halo.BackgroundTransparency = 0.8 + 0.08 * math.sin(t * 2.2 + a.phase)
			-- éclats : brefs scintillements (visibles ~20 % du temps), qui tournent un peu
			for _, e in ipairs(a.eclats) do
				local s = math.max(0, math.sin(t * 1.7 + a.phase + e[3]))
				local alpha = 1 - s ^ 6
				e[1].Rotation = (t * 40 + e[3] * 50) % 90
				for _, b in ipairs(e[2]) do b.BackgroundTransparency = alpha end
			end
		end
	end
end
local function majBoucle()
	local un = next(titres) ~= nil
	if un and not boucle then
		boucle = RunService.Heartbeat:Connect(animer)
	elseif not un and boucle then
		boucle:Disconnect()
		boucle = nil
	end
end

---------------------------------------------------------------------------
-- POSE / RETRAIT
---------------------------------------------------------------------------
local function retirer(pl)
	versions[pl] = (versions[pl] or 0) + 1
	local ti = titres[pl]
	if not ti then return end
	titres[pl] = nil
	if ti.bb then ti.bb:Destroy() end
	-- le nom Roblox par défaut revient (seulement si c'est nous qui l'avions caché, et sur ce même perso)
	if ti.hum and ti.hum.Parent and ti.ancien ~= nil then
		pcall(function() ti.hum.DisplayDistanceType = ti.ancien end)
	end
	majBoucle()
end

-- (2026-12-23) les plaques qu'il montre (liste de STYLES, peut être vide) et l'image de son badge (nil = aucun)
local function titresDe(pl)
	local n = tonumber(pl:GetAttribute("BadgeSaison"))
	local liste = {}
	for _, id in ipairs(Commun.titresMontres(pl)) do
		if STYLES[id] then table.insert(liste, STYLES[id]) end
	end
	return liste, n and badges[n] or nil
end

local function doitAvoir(pl)
	if not actif or not pl.Parent then return false end
	local liste, image = titresDe(pl)
	if (#liste == 0 and not image) or pl:GetAttribute("EnArene") == true then return false end
	if pl == joueur and not REG.MONTRER_LE_SIEN then return false end
	return pl.Character ~= nil
end

local function poser(pl)
	retirer(pl)
	if not doitAvoir(pl) then return end
	local v = versions[pl]
	local perso = pl.Character
	task.spawn(function()
		-- la tête peut arriver après le perso (chargement, streaming)
		local tete = perso:FindFirstChild("Head") or perso:WaitForChild("Head", 10)
		if versions[pl] ~= v or not tete or not doitAvoir(pl) or pl.Character ~= perso then return end
		local hum = perso:FindFirstChildOfClass("Humanoid")
		local liste, image = titresDe(pl)
		local bb, anims = construire(pl, liste, image)
		-- (mesurer le pseudo peut attendre la police : rien n'a dû changer entre-temps)
		if versions[pl] ~= v or not tete.Parent or not doitAvoir(pl) then
			bb:Destroy()
			return
		end
		bb.Adornee = tete
		bb.Parent = tete
		local ti = { bb = bb, hum = hum, anims = anims }
		if hum then
			ti.ancien = hum.DisplayDistanceType
			pcall(function() hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end)
		end
		titres[pl] = ti
		majBoucle()
	end)
end

local function suivre(pl)
	if connexions[pl] then return end
	local c = { perso = nil } -- c.perso = la connexion « tête re-créée » du perso actuel (une seule à la fois)
	connexions[pl] = c
	local function surPerso(perso)
		if c.perso then c.perso:Disconnect() end
		-- tête re-créée (streaming) : on repose le titre dessus
		c.perso = perso.ChildAdded:Connect(function(o)
			if o.Name == "Head" and o:IsA("BasePart") and pl.Character == perso then poser(pl) end
		end)
	end
	for _, a in ipairs({ "VIP", "Titre", "TitresCaches", "BadgeSaison", "EnArene" }) do
		table.insert(c, pl:GetAttributeChangedSignal(a):Connect(function() poser(pl) end))
	end
	table.insert(c, pl.CharacterAdded:Connect(function(perso)
		surPerso(perso)
		poser(pl)
	end))
	table.insert(c, pl.CharacterRemoving:Connect(function() retirer(pl) end))
	if pl.Character then surPerso(pl.Character) end
	poser(pl)
end

local function oublier(pl)
	retirer(pl)
	local c = connexions[pl]
	if c then
		for _, cx in ipairs(c) do cx:Disconnect() end
		if c.perso then c.perso:Disconnect() end
	end
	connexions[pl] = nil
	versions[pl] = nil
end

-- le joueur LOCAL passe du lobby au match (et inversement)
local function majMode(enLobby)
	actif = enLobby == true
	for _, pl in ipairs(Players:GetPlayers()) do
		if actif then poser(pl) else retirer(pl) end
	end
end

---------------------------------------------------------------------------
-- (2026-12-23) LA MÊME PLAQUE DANS UN MENU (INVENTORY > TITLES) : id = "OWNER" | "ADMIN" | "VIP", hauteur en unités du menu.
-- Elle s'anime avec les autres et s'oublie toute seule quand le menu la détruit.
---------------------------------------------------------------------------
function M.plaque(parent, id, hauteur, props)
	local st = STYLES[id]
	if not st then return nil end
	local f = nouveau("Frame", { Name = "Titre" .. id, Size = UDim2.fromOffset(hauteur * st.l * PROPORTION / st.h, hauteur), BackgroundTransparency = 1 })
	for k, v in pairs(props or {}) do f[k] = v end
	local cadre = nouveau("Frame", { Name = "Cadre", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1 / st.l, 1 / st.h),
		BackgroundTransparency = 1 }, f)
	titres[f] = { bb = f, anims = { plaqueDe(cadre, st, 0.5, math.random() * REG.PERIODE_REFLET) } }
	f.Destroying:Connect(function()
		titres[f] = nil
		majBoucle()
	end)
	f.Parent = parent
	majBoucle()
	return f
end

---------------------------------------------------------------------------
-- INIT / ARRÊT
---------------------------------------------------------------------------
function M.init(ctx)
	local C = ctx and ctx.C or {}
	for _, t in ipairs({ C.BADGES_VIP or {}, C.BADGES_VIP_PETIT or {} }) do -- (la petite version passe devant)
		for n, id in pairs(t) do badges[n] = type(id) == "number" and ("rbxassetid://" .. id) or id end
	end
	actif = not joueur:GetAttribute("EnArene")
	table.insert(generales, Players.PlayerAdded:Connect(suivre))
	table.insert(generales, Players.PlayerRemoving:Connect(oublier))
	for _, pl in ipairs(Players:GetPlayers()) do suivre(pl) end
	if ctx and ctx.surMode then
		ctx.surMode(majMode)
	else
		table.insert(generales, joueur:GetAttributeChangedSignal("EnArene"):Connect(function()
			majMode(not joueur:GetAttribute("EnArene"))
		end))
	end
end

function M.arreter()
	for _, cx in ipairs(generales) do cx:Disconnect() end
	generales = {}
	for pl in pairs(connexions) do oublier(pl) end
	for pl in pairs(titres) do retirer(pl) end
	actif = false
	majBoucle()
end

return M
