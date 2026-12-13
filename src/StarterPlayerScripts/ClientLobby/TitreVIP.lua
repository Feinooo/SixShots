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
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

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

local titres = {}     -- [Player] = { bb, hum, ancien (DisplayDistanceType d'avant), anim = { ... } }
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

local function construire(pl)
	local bb = nouveau("BillboardGui", {
		Name = "TitreVIP", Size = REG.TAILLE, SizeOffset = Vector2.new(0, 0.5), -- le BAS du titre est au point d'attache
		StudsOffsetWorldSpace = Vector3.new(0, REG.AU_DESSUS, 0), MaxDistance = REG.DISTANCE_MAX, AlwaysOnTop = false,
		LightInfluence = 0, Brightness = 1.15, ResetOnSpawn = false, AutoLocalize = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	-- halo doux derrière la plaque (il respire)
	local halo = nouveau("Frame", { Name = "Halo", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31),
		Size = UDim2.fromScale(0.74, 0.7), BackgroundColor3 = OR_MOYEN, BackgroundTransparency = 0.82, BorderSizePixel = 0, ZIndex = 1 }, bb)
	arrondi(halo, UDim.new(0.45, 0))
	-- la plaque : laiton champagne, bande claire en haut et en bas (reflet métallique)
	local plaque = nouveau("Frame", { Name = "Plaque", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31),
		Size = UDim2.fromScale(0.62, 0.52), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, ZIndex = 2 }, bb)
	arrondi(plaque, UDim.new(0.3, 0))
	nouveau("UIGradient", { Rotation = 90, Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, OR_CLAIR), ColorSequenceKeypoint.new(0.42, OR_MOYEN),
		ColorSequenceKeypoint.new(0.58, OR_FONCE), ColorSequenceKeypoint.new(1, Color3.fromRGB(240, 214, 152)) }) }, plaque)
	-- le liseré : une lumière blanche court tout autour (dégradé du contour qui tourne)
	local lisere = nouveau("UIStroke", { Thickness = 2, Color = Color3.new(1, 1, 1), ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		LineJoinMode = Enum.LineJoinMode.Round }, plaque)
	local gLisere = nouveau("UIGradient", { Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(150, 108, 44)), ColorSequenceKeypoint.new(0.4, Color3.fromRGB(205, 165, 98)),
		ColorSequenceKeypoint.new(0.5, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(0.6, Color3.fromRGB(205, 165, 98)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(150, 108, 44)) }) }, lisere)
	-- « VIP » gravé, entre deux losanges
	local texte = nouveau("TextLabel", { Name = "Texte", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.53),
		Size = UDim2.fromScale(0.56, 0.74), BackgroundTransparency = 1, Text = "VIP", TextScaled = true, TextColor3 = GRAVURE,
		FontFace = police(Enum.FontWeight.Heavy, Enum.Font.GothamBlack), AutoLocalize = false, ZIndex = 4 }, plaque)
	nouveau("UITextSizeConstraint", { MaxTextSize = 48, MinTextSize = 8 }, texte)
	for _, x in ipairs({ 0.13, 0.87 }) do
		local l = nouveau("Frame", { Name = "Losange", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, 0.53),
			Size = UDim2.fromScale(0.2, 0.2), Rotation = 45, BackgroundColor3 = GRAVURE, BorderSizePixel = 0, ZIndex = 4 }, plaque)
		nouveau("UIAspectRatioConstraint", { AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height }, l)
	end
	-- le reflet qui passe (bande blanche en biais, par-dessus le texte comme sur du métal poli)
	local reflet = nouveau("Frame", { Name = "Reflet", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1),
		BackgroundTransparency = 0, BorderSizePixel = 0, ZIndex = 5 }, plaque)
	arrondi(reflet, UDim.new(0.3, 0))
	local gReflet = nouveau("UIGradient", { Rotation = 22, Offset = Vector2.new(-1.3, 0), Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.5, 0.42),
		NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(1, 1) }) }, reflet)
	-- deux éclats aux coins de la plaque
	local e1, b1 = eclat(bb, UDim2.fromScale(0.21, 0.07), 0.2)
	local e2, b2 = eclat(bb, UDim2.fromScale(0.8, 0.55), 0.16)
	-- le pseudo (nom affiché Roblox), juste sous la plaque
	local nom = nouveau("TextLabel", { Name = "Pseudo", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.fromScale(1, 0.4), BackgroundTransparency = 1, Text = pl.DisplayName, TextScaled = true, TextColor3 = NOM,
		TextStrokeColor3 = ENCRE, TextStrokeTransparency = 0.3, FontFace = police(Enum.FontWeight.Bold, Enum.Font.GothamBold),
		AutoLocalize = false, ZIndex = 3 }, bb)
	nouveau("UITextSizeConstraint", { MaxTextSize = 28, MinTextSize = 9 }, nom)
	-- départ décalé par joueur : les titres ne scintillent pas tous ensemble
	local phase = (math.abs(pl.UserId) % 997) / 997 * REG.PERIODE_REFLET
	return bb, { halo = halo, gLisere = gLisere, gReflet = gReflet, eclats = { { e1, b1, 0 }, { e2, b2, 2.1 } }, phase = phase }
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
		local a = ti.anim
		if a and ti.bb.Parent then
			-- lumière du liseré qui fait le tour
			a.gLisere.Rotation = (t / REG.TOUR_LISERE * 360) % 360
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

local function doitAvoir(pl)
	if not actif or not pl.Parent then return false end
	if pl:GetAttribute("VIP") ~= true or pl:GetAttribute("EnArene") == true then return false end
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
		local bb, anim = construire(pl)
		bb.Adornee = tete
		bb.Parent = tete
		local ti = { bb = bb, hum = hum, anim = anim }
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
	table.insert(c, pl:GetAttributeChangedSignal("VIP"):Connect(function() poser(pl) end))
	table.insert(c, pl:GetAttributeChangedSignal("EnArene"):Connect(function() poser(pl) end))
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
-- INIT / ARRÊT
---------------------------------------------------------------------------
function M.init(ctx)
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
