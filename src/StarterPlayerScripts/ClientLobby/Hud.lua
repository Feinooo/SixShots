--[[
	SIX SHOTS — LOBBY : HUD (ModuleScript, enfant de ClientLobby)
	2026-12-11 (mission LOBBY) ; 2026-12-12 (LOBBY v2 « façon Arène », lot UI-A) : ce qu'on voit en marchant, avec
	BEAUCOUP D'AIR AU MILIEU (le centre de l'écran reste libre) :
	  - haut centre : les pièces (pilule : pièce + nombre + « + » vers la boutique) et le palier du passe (TIER 12 +
	    mini barre d'XP), compacts ;
	  - à gauche : UN seul petit panneau sombre, l'objectif du moment (BATTLE PASS : palier / 50 + barre + le WYRMFIRE
	    du palier 50 qui tourne) ;
	  - bas centre : le gros bouton vert PLAY (son état dessus : « Finding a match... »...), à sa droite le bouton RANKED
	    (cadenas + « OPENS IN » + compte à rebours tant que le classé est fermé) ; dessous, UNE rangée de 9 icônes avec
	    leur nom (INVENTORY, CRATES, QUESTS (2026-12-23), REWARDS, PASS, RANKED, SHOP, LEADERBOARDS, SETTINGS) et leurs pastilles.
	2026-12-12 (LOBBY v4, agent MENUS) : noms de la rangée tous à la même taille (largeur du nom traduit), barre d'XP
	de la pilule visible même vide, panneau de gauche plus lisible. Règle du portail du pilote (M.portailFerme,
	M.entrerPortail) et rôles de PLAY (PLAY, JOIN MATCH, CANCEL, RANKED DUEL) inchangés.
	Téléphone (tenu à l'horizontale) : rien sous le joystick (bas gauche) ni sous le bouton SAUTER (bas droite).
	Un panneau ouvert : PLAY et le panneau de gauche s'effacent (et la rangée au doigt) ; tout disparaît en match.
	Les mêmes menus s'ouvrent aussi en marchant jusqu'aux zones du lobby (module Zones).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local joueur = Players.LocalPlayer

local M = {}

-- rangée du bas : { panneau, nom affiché } ; (LOBBY v4) « PASS » au lieu de « BATTLE PASS » : un mot court comme les
-- autres (« PASSE » en français, au lieu de « PASSE DE COMBAT » écrit tout petit)
local MENUS = {
	{ "inventaire", "INVENTORY" },
	{ "caisses", "CRATES" },
	{ "quetes", "QUESTS" }, -- (2026-12-23) sa pastille vient du module Quetes
	{ "connexion", "REWARDS" },
	{ "passe", "PASS" },
	{ "classe", "RANKED" },
	{ "boutique", "SHOP" },
	{ "classements", "LEADERBOARDS" },
	{ "reglages", "SETTINGS" },
}
-- cases de la rangée : largeur MINIMALE, hauteur, écart, taille de l'icône, taille du nom (la même pour tous), marge
-- autour du nom, largeur maxi de la rangée (au-delà, tous les noms rétrécissent ensemble). Au doigt un peu plus
-- compacte : la rangée ne va pas sous le joystick (bas gauche) ni sous le bouton SAUTER (bas droite).
local RANGEE_PC = { lMin = 84, h = 86, ecart = 4, icone = 60, nom = 15, marge = 14, max = 1080 }
local RANGEE_DOIGT = { lMin = 74, h = 80, ecart = 2, icone = 54, nom = 14, marge = 8, max = 780 }
-- (2026-12-21) TÉLÉPHONE : bien plus petit (le user : « beaucoup trop gros »), pour voir le lobby entre les menus
local RANGEE_TEL = { lMin = 66, h = 66, ecart = 2, icone = 43, nom = 13, marge = 8, max = 640 }
local MARGE_BAS = 8
-- PLAY (largeur, hauteur, texte) et RANKED à sa droite (largeur, hauteur, cadenas, début du texte, textes)
local JOUER = { l = 300, h = 66, texte = 38, ecart = 14, clL = 178, clH = 56, cadenas = 26, xCadenas = 12, x = 46, y1 = 6, y2 = 30, nom = 21, ouvre = 13, rebours = 15 }
local JOUER_TEL = { l = 232, h = 60, texte = 32, ecart = 10, clL = 150, clH = 50, cadenas = 22, xCadenas = 9, x = 36, y1 = 4, y2 = 26, nom = 18, ouvre = 12, rebours = 13 }

-- bouton transparent qui couvre tout son parent (pour rendre un cadre cliquable)
local function zoneClic(S, parent, surClic)
	local b = Instance.new("TextButton")
	b.Name = "Clic"
	b.Text = ""
	b.BackgroundTransparency = 1
	b.AutoButtonColor = false
	b.Size = UDim2.fromScale(1, 1)
	b.ZIndex = 20
	b.Parent = parent
	b.Activated:Connect(function()
		S.son("clic")
		surClic()
	end)
	return b
end

-- pilule cliquable (même look que S.pill, mais c'est un bouton : tout le cadre se touche au doigt)
local function pilule(S, parent, props)
	local b = Instance.new("TextButton")
	b.Name = "Pilule"
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.pilule
	b.BackgroundTransparency = 0.2
	b.AutomaticSize = Enum.AutomaticSize.X
	S.appliquer(b, props)
	local coin = Instance.new("UICorner")
	coin.CornerRadius = UDim.new(1, 0)
	coin.Parent = b
	S.contour(b, 1.5, Color3.new(1, 1, 1), 0.88)
	S.marge(b, 0, 8, 0, 12)
	local l = S.liste(b, 8, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.survol(b, 1.04)
	b.Parent = parent
	return b
end

-- petite barre de progression (fond + remplissage) ; renvoie le fond et le remplissage. (LOBBY v4) fond un peu plus
-- clair que les pilules et panneaux sombres : la barre se voit aussi vide (avant : invisible à 0 XP dans la pilule)
local function barre(S, parent, props, couleur)
	local fond = S.cadre(parent, { BackgroundColor3 = Color3.fromRGB(52, 60, 86), BackgroundTransparency = 0.1 })
	S.appliquer(fond, props)
	S.arrondi(fond, 6)
	S.contour(fond, 1.5, S.ENCRE, 0.2)
	local plein = S.cadre(fond, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = couleur })
	S.arrondi(plein, 6)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(190, 190, 190))
	g.Parent = plein
	return fond, plein
end

---------------------------------------------------------------------------
-- HAUT CENTRE : pièces + palier
---------------------------------------------------------------------------
local function construireHaut(ctx, U)
	local S = ctx.S
	local T = S.THEME
	local h = U.tactile and 44 or 42
	local haut = S.cadre(U.racine, { Name = "Haut", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 12),
		Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local l = S.liste(haut, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.haut = haut
	-- pièces : tout se touche, et le « + » vert dit « en acheter »
	local pPieces = pilule(S, haut, { Name = "Pieces", LayoutOrder = 1, Size = UDim2.fromOffset(130, h) })
	S.icPiece(pPieces, 30, { LayoutOrder = 1 })
	U.pieces = S.texte(pPieces, { Name = "Nombre", LayoutOrder = 2, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		Text = "0", TextSize = 24, TextColor3 = T.piece })
	S.contourTexte(U.pieces, 2, S.ENCRE, 0)
	local plus = S.cadre(pPieces, { Name = "Plus", LayoutOrder = 3, Size = UDim2.fromOffset(h - 12, h - 12), BackgroundColor3 = T.vertHaut })
	local cp = Instance.new("UICorner")
	cp.CornerRadius = UDim.new(0, 8)
	cp.Parent = plus
	local gp = Instance.new("UIGradient")
	gp.Rotation = 90
	gp.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(0.8, Color3.fromRGB(205, 205, 205)),
		ColorSequenceKeypoint.new(0.82, Color3.fromRGB(150, 150, 150)), ColorSequenceKeypoint.new(1, Color3.fromRGB(140, 140, 140)) })
	gp.Parent = plus
	S.contour(plus, 2, T.vertFonce, 0)
	local tPlus = S.texte(plus, { Size = UDim2.fromScale(1, 1), Text = "+", TextSize = 24 })
	S.contourTexte(tPlus, 2, T.vertFonce, 0)
	pPieces.Activated:Connect(function()
		S.son("clic")
		ctx.ouvrir("boutique", { onglet = "pieces" })
	end)
	-- palier du passe : « TIER 12 » + mini barre d'XP
	local pPalier = pilule(S, haut, { Name = "Palier", LayoutOrder = 2, Size = UDim2.fromOffset(150, h) })
	U.palier = S.texte(pPalier, { Name = "Palier", LayoutOrder = 1, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
		Text = "TIER 1", TextSize = 20 })
	S.contourTexte(U.palier, 2, S.ENCRE, 0)
	local _, plein = barre(S, pPalier, { Name = "Xp", LayoutOrder = 2, Size = UDim2.fromOffset(72, 10) }, T.dore)
	U.barreXp = plein
	pPalier.Activated:Connect(function()
		S.son("clic")
		ctx.ouvrir("passe")
	end)
end

---------------------------------------------------------------------------
-- GAUCHE : l'objectif du moment (le passe, et le WYRMFIRE du palier 50)
---------------------------------------------------------------------------
local function construireObjectif(ctx, U)
	local S, C = ctx.S, ctx.C
	local T = S.THEME
	if U.tel then
		-- (2026-12-21) téléphone : une petite carte (icône, titre sur UNE ligne, palier, barre, l'arme en petit à droite)
		local p = S.panneauSombre(U.racine, { Name = "Objectif", AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.new(0, 14, 0.34, 0), Size = UDim2.fromOffset(236, 78) })
		U.objectif = p
		S.iconeMenu(p, "menu_passe", { Position = UDim2.fromOffset(8, 7), Size = UDim2.fromOffset(28, 28), ZIndex = 2 })
		local titre = S.texte(p, { Position = UDim2.fromOffset(41, 9), Size = UDim2.new(1, -50, 0, 22), Text = "BATTLE PASS", TextSize = 17,
			TextColor3 = T.dore, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
		if S.uneLigne then S.uneLigne(titre, 17, 11) end
		S.contourTexte(titre, 1.6, S.ENCRE, 0)
		U.objPalier = S.texte(p, { Position = UDim2.fromOffset(12, 36), Size = UDim2.new(1, -112, 0, 18), Text = "TIER 1 / 50", TextSize = 14,
			TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
		if S.uneLigne then S.uneLigne(U.objPalier, 14, 10) end
		S.contourTexte(U.objPalier, 1.4, S.ENCRE, 0)
		local _, plein = barre(S, p, { Position = UDim2.fromOffset(12, 58), Size = UDim2.new(1, -116, 0, 10), ZIndex = 2 }, T.violet)
		U.objBarre = plein
		local o = C.OBJET[(C.PASSE.OBJECTIF or { id = "Wyrmfire" }).id or ""]
		local vp = Instance.new("ViewportFrame")
		vp.Name = "Objectif3D"
		vp.AnchorPoint = Vector2.new(1, 1)
		vp.Position = UDim2.new(1, -5, 1, -2)
		vp.Size = UDim2.fromOffset(90, 46)
		vp.BackgroundTransparency = 1
		vp.ZIndex = 2
		vp.Parent = p
		U.objApercu = o and S.apercuArme(vp, "Sheriff", o.id, { angle = 20, recul = 1.0 }) or nil
		if not U.objApercu then vp:Destroy() end
		zoneClic(S, p, function() ctx.ouvrir("passe") end)
		return
	end
	-- (LOBBY v4) un peu plus grand et plus lisible (titre 20, palier 17, barre 14) ; l'arme a plus de place
	local p = S.panneauSombre(U.racine, { Name = "Objectif", AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 14, U.tactile and 0.36 or 0.42, 0), Size = UDim2.fromOffset(330, 110) })
	U.objectif = p
	S.iconeMenu(p, "menu_passe", { Position = UDim2.fromOffset(12, 10), Size = UDim2.fromOffset(40, 40), ZIndex = 2 })
	local titre = S.texte(p, { Position = UDim2.fromOffset(58, 10), Size = UDim2.new(1, -184, 0, 24), Text = "BATTLE PASS", TextSize = 20,
		TextColor3 = T.dore, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
	if S.uneLigne then S.uneLigne(titre, 20, 11) end
	S.contourTexte(titre, 1.8, S.ENCRE, 0)
	U.objPalier = S.texte(p, { Position = UDim2.fromOffset(58, 36), Size = UDim2.new(1, -184, 0, 22), Text = "TIER 1 / 50", TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
	S.contourTexte(U.objPalier, 1.5, S.ENCRE, 0)
	local _, plein = barre(S, p, { Position = UDim2.fromOffset(14, 74), Size = UDim2.new(1, -150, 0, 14), ZIndex = 2 }, T.violet)
	U.objBarre = plein
	-- la grande récompense : le WYRMFIRE (palier 50 premium), en 3D, qui tourne doucement
	local but = C.PASSE.OBJECTIF or { id = "Wyrmfire", palier = 50 }
	local o = C.OBJET[but.id or ""]
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Objectif3D"
	vp.AnchorPoint = Vector2.new(1, 0)
	vp.Position = UDim2.new(1, -6, 0, 4)
	vp.Size = UDim2.fromOffset(122, 78)
	vp.BackgroundTransparency = 1
	vp.ZIndex = 2
	vp.Parent = p
	U.objApercu = o and S.apercuArme(vp, "Sheriff", o.id, { angle = 20, recul = 1.0 }) or nil
	if U.objApercu then
		local nom = S.texte(p, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -8, 1, -8), Size = UDim2.fromOffset(118, 18),
			Text = string.upper(o.nom), TextScaled = true, TextColor3 = S.couleurRarete(o.rarete), ZIndex = 3 })
		local lim2 = Instance.new("UITextSizeConstraint")
		lim2.MaxTextSize = 14
		lim2.Parent = nom
		S.contourTexte(nom, 1.5, S.ENCRE, 0)
	else
		-- pas de modèle : l'icône du passe premium à la place
		vp:Destroy()
		S.iconeMenu(p, "passe_premium", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -18, 0.5, 0), Size = UDim2.fromOffset(70, 70), ZIndex = 2 })
	end
	zoneClic(S, p, function() ctx.ouvrir("passe") end)
end

---------------------------------------------------------------------------
-- BAS CENTRE : PLAY + RANKED, puis la rangée des menus
---------------------------------------------------------------------------
local function construireJouer(ctx, U)
	local S = ctx.S
	local T = S.THEME
	local J = U.dimJouer
	local zone = S.cadre(U.racine, { Name = "Jouer", AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -(MARGE_BAS + U.dim.h + J.ecart)), Size = UDim2.fromOffset(J.l, J.h), BackgroundTransparency = 1 })
	U.zoneJouer = zone
	U.jouer = S.boutonVert(zone, "PLAY", { Name = "Play", Size = UDim2.fromScale(1, 1), TextSize = J.texte })
	local coinJouer = U.jouer:FindFirstChild("Coin")
	if coinJouer then coinJouer.CornerRadius = UDim.new(0, 16) end
	-- état de la file, juste au-dessus de PLAY (caché quand il n'y a rien à dire)
	U.statut = S.pill(zone, { Name = "Statut", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, -10), Size = UDim2.fromOffset(0, 34), Visible = false })
	U.statutTexte = S.texte(U.statut, { Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 18 })
	S.contourTexte(U.statutTexte, 1.5, S.ENCRE, 0)
	-- RANKED, plus petit, à droite de PLAY
	local c = S.boutonAction(zone, "", T.violet, { Name = "Ranked", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(1, J.ecart, 0.5, 0),
		Size = UDim2.fromOffset(J.clL, J.clH) })
	U.classe = c
	U.cadenas = S.dessin(c, "cadenas", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, J.xCadenas, 0.5, 0), Size = UDim2.fromOffset(J.cadenas, J.cadenas), ZIndex = 2 })
	U.classeNom = S.texte(c, { Position = UDim2.fromOffset(J.x, J.y1), Size = UDim2.new(1, -J.x - 8, 0, 24), Text = "RANKED", TextSize = J.nom,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
	S.contourTexte(U.classeNom, 2, S.foncer(T.violet), 0)
	local ligne = S.cadre(c, { Name = "Rebours", Position = UDim2.fromOffset(J.x, J.y2), Size = UDim2.new(1, -J.x - 6, 0, 18), BackgroundTransparency = 1, ZIndex = 2 })
	local l = S.liste(ligne, 5, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.classeLigne = ligne
	local ouvre = S.texte(ligne, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 16), AutomaticSize = Enum.AutomaticSize.X, Text = "OPENS IN",
		TextSize = J.ouvre, TextColor3 = Color3.fromRGB(226, 214, 255), ZIndex = 2 })
	S.contourTexte(ouvre, 1.2, S.foncer(T.violet), 0)
	U.classeRebours = S.texte(ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 16), AutomaticSize = Enum.AutomaticSize.X, Text = "",
		TextSize = J.rebours, TextColor3 = T.dore, ZIndex = 2 })
	S.contourTexte(U.classeRebours, 1.5, S.ENCRE, 0)
	-- (2026-12-23) texte traduit plus long que le bouton (« OUVRE DANS 14H 32MIN » dépassait) : la ligne rétrécit pour tenir
	local ech = Instance.new("UIScale")
	ech.Parent = ligne
	local function ajuster()
		local large = l.AbsoluteContentSize.X / math.max(ech.Scale, 0.01)
		local place = c.AbsoluteSize.X * (J.clL - J.x - 8) / J.clL
		if large < 2 or place < 2 then return end
		local k = math.clamp(place / large, 0.5, 1)
		if math.abs(k - ech.Scale) > 0.03 or (k == 1 and ech.Scale ~= 1) then ech.Scale = k end
	end
	-- (une mesure à la fois, un peu plus tard : changer l'échelle change la largeur, qui rappelait aussitôt cette fonction
	-- jusqu'à « Maximum re-entrancy depth » au démarrage)
	local prevu = false
	l:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
		if prevu then return end
		prevu = true
		task.delay(0.1, function()
			prevu = false
			ajuster()
		end)
	end)
	task.defer(ajuster)
	c.Activated:Connect(function() ctx.ouvrir("classe") end)
end

local function construireRangee(ctx, U)
	local S, P = ctx.S, ctx.P
	local D = U.dim
	-- (LOBBY v4) les noms ont TOUS la même taille (avant : TextScaled, et en français « RÉCOMPENSES » sortait bien
	-- plus petit que « CAISSES ») : chaque case prend la largeur de son nom TRADUIT (recalculée quand le traducteur
	-- change le texte) ; si la rangée dépasse D.max, tous les noms rétrécissent ensemble. Les noms grandissent tout
	-- seuls (AutomaticSize X) : le traducteur ne les fait pas rétrécir un par un.
	-- bande sombre discrète derrière les icônes (comme chez Arène)
	local fond = S.panneauSombre(U.racine, { Name = "Menus", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -MARGE_BAS),
		Size = UDim2.fromOffset(D.lMin * #MENUS + 16, D.h), BackgroundTransparency = 0.45 })
	U.rangee = fond
	local rangee = S.cadre(fond, { Name = "Rangee", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local l = S.liste(rangee, D.ecart, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.pastilles, U.nomsMenus = {}, {}
	local cases = {}
	local function largeurTexte(txt, taille)
		local ok, t = pcall(function()
			return TextService:GetTextSize(txt, taille, S.POLICE, Vector2.new(4000, 200)).X
		end)
		return (ok and t) or (#txt * taille * 0.62)
	end
	local prevu = false
	local function disposer()
		prevu = false
		local larg, total = {}, 0
		for i, c in ipairs(cases) do
			larg[i] = largeurTexte(c.nom.Text, D.nom)
			total += math.max(D.lMin, larg[i] + D.marge)
		end
		total += D.ecart * math.max(0, #cases - 1)
		local taille = D.nom
		if total > D.max then taille = math.max(11, math.floor(D.nom * D.max / total)) end
		local somme = 0
		for i, c in ipairs(cases) do
			local w = math.max(D.lMin, math.ceil(larg[i] * taille / D.nom + D.marge))
			c.bouton.Size = UDim2.fromOffset(w, D.h)
			c.nom.TextSize = taille
			somme += w
		end
		fond.Size = UDim2.fromOffset(somme + D.ecart * math.max(0, #cases - 1) + 16, D.h)
	end
	local function plusTard()
		if prevu then return end
		prevu = true
		task.defer(disposer)
	end
	for i, def in ipairs(MENUS) do
		local b = Instance.new("TextButton")
		b.Name = "Menu_" .. def[1]
		b.Text = ""
		b.AutoButtonColor = false
		b.BackgroundTransparency = 1
		b.LayoutOrder = i
		b.Size = UDim2.fromOffset(D.lMin, D.h)
		b.Parent = rangee
		S.iconeMenu(b, def[1], { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 1), Size = UDim2.fromOffset(D.icone, D.icone) })
		local nom = S.texte(b, { Name = "Nom", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -4), Size = UDim2.fromOffset(0, D.nom + 3),
			AutomaticSize = Enum.AutomaticSize.X, Text = def[2], TextSize = D.nom, ZIndex = 2 })
		S.contourTexte(nom, 1.6, S.ENCRE, 0)
		nom:GetPropertyChangedSignal("Text"):Connect(plusTard)
		table.insert(cases, { bouton = b, nom = nom })
		U.nomsMenus[def[1]] = nom
		U.pastilles[def[1]] = S.badge(b, "!", S.THEME.rouge, { Position = UDim2.new(0.5, math.floor(D.icone / 2) - 4, 0, 8), Visible = false })
		S.survol(b, 1.1)
		b.Activated:Connect(function()
			S.son("clic")
			if def[1] == "reglages" then
				P.fermer(true)
				joueur:SetAttribute("DemandeReglages", os.clock())
			else
				P.basculer(def[1])
			end
		end)
	end
	disposer()
end

---------------------------------------------------------------------------
-- MISE EN PLACE
---------------------------------------------------------------------------
function M.init(ctx)
	local S, Et, P, C = ctx.S, ctx.Et, ctx.P, ctx.C
	local T = S.THEME
	-- ZIndex 30 : au-dessus du voile (29) mais sous les panneaux (31) -> un panneau ouvert, un clic sur un autre menu
	-- de la rangée l'ouvre directement
	local racine = S.cadre(ctx.gui, { Name = "Hud", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 30 })
	M.racine = racine
	local U = { racine = racine, tactile = S.tactile(), tel = S.Ecran.telephone() }
	U.dim = U.tel and RANGEE_TEL or U.tactile and RANGEE_DOIGT or RANGEE_PC
	U.dimJouer = U.tel and JOUER_TEL or JOUER
	construireHaut(ctx, U)
	construireObjectif(ctx, U)
	construireJouer(ctx, U)
	construireRangee(ctx, U)

	local remJouer = ReplicatedStorage:WaitForChild("ArenaRemotes"):WaitForChild("Jouer")
	-- inscrit à la partie mais encore au lobby pendant un match (ex. inscrit pendant l'écran de fin)
	local function inscritAuLobbyPendantMatch()
		return joueur:GetAttribute("Pret") == true and ReplicatedStorage:GetAttribute("Etat") == "Match"
			and not joueur:GetAttribute("EnArene")
	end
	function M.jouer(veut)
		if ReplicatedStorage:GetAttribute("ServeurClasse") then return end
		-- (2026-12-18, FIN DE PARTIE) partie automatique, hors match : seul PLAY NOW (pendant le compte à rebours) sert
		if ReplicatedStorage:GetAttribute("PartieAuto") == true and ReplicatedStorage:GetAttribute("Etat") ~= "Match" then
			if ReplicatedStorage:GetAttribute("Etat") == "Vote" and joueur:GetAttribute("PartirVite") ~= true then remJouer:FireServer(true) end
			return
		end
		if veut == nil then
			-- (2026-12-12, LOBBY v3) inscrit mais encore au lobby pendant un match : PLAY le fait ENTRER (avant : CANCEL)
			if inscritAuLobbyPendantMatch() then veut = true else veut = not joueur:GetAttribute("Pret") end
		end
		remJouer:FireServer(veut == true)
	end
	-- (2026-12-12, LOBBY v3) le joueur passe le PORTAIL PLAY (appelé par Zones.lua) : match en cours = il entre tout
	-- de suite ; vote / attente / écran de fin = il est inscrit à la prochaine (un message clair dit ce qui se passe)
	local dernierPortail = 0
	-- (2026-12-12, LOBBY v4) le portail est FERMÉ tant qu'aucune partie n'est lancée (demande du user) : y entrer ne
	-- lance rien ; un petit message dit de cliquer sur PLAY (le bouton PLAY reste LE moyen de lancer une partie)
	local dernierFerme = 0
	function M.portailFerme()
		if os.clock() - dernierFerme < 2.5 then return end
		dernierFerme = os.clock()
		S.son("Refus")
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		-- (2026-12-18, FIN DE PARTIE) partie automatique : le match part tout seul, le portail s'ouvre à ce moment-là
		if ReplicatedStorage:GetAttribute("PartieAuto") == true then
			ctx.toast(etat == "Vote" and "Vote for the map! The portal opens when the match starts." or "Next match starts soon...", true)
			return
		end
		if joueur:GetAttribute("Pret") == true then
			ctx.toast(etat == "Vote" and "Vote for the map! The portal opens when the match starts." or "You're in! The portal opens when the match starts.", true)
		else
			ctx.toast("The portal opens when a match starts. Press PLAY!", false)
		end
	end

	function M.entrerPortail()
		if ReplicatedStorage:GetAttribute("ServeurClasse") then return end
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		if etat ~= "Match" then M.portailFerme() return end
		if os.clock() - dernierPortail < 1.5 then return end
		dernierPortail = os.clock()
		M.jouer(true)
		ctx.toast("Jumping into the match!", true)
	end
	U.jouer.Activated:Connect(function() M.jouer() end)

	-- pastille : texte (nombre) ou nil pour la cacher ; les autres modules peuvent s'en servir
	function M.pastille(nom, texte)
		local p = U.pastilles[nom]
		if not p then return end
		p.Visible = texte ~= nil
		if texte ~= nil then p.Text = tostring(texte) end
	end

	-- un panneau ouvert : on dégage PLAY et le panneau de gauche (et la rangée au doigt) ; le nom du menu ouvert en or
	local panneauOuvert = nil
	local function degager(nomOuvert)
		panneauOuvert = nomOuvert
		-- (2026-12-21) téléphone : les réglages (ArenaMenu) cachent aussi les menus du lobby, qui dépassaient derrière
		local ouvert = nomOuvert ~= nil or (U.tel and joueur:GetAttribute("ReglagesLobby") == true)
		U.zoneJouer.Visible = not ouvert
		U.objectif.Visible = not ouvert
		U.rangee.Visible = not (ouvert and U.tactile)
		for nom, lbl in pairs(U.nomsMenus) do
			lbl.TextColor3 = (nom == nomOuvert) and T.dore or Color3.new(1, 1, 1)
		end
	end
	P.surChange(degager)
	if U.tel then
		joueur:GetAttributeChangedSignal("ReglagesLobby"):Connect(function() degager(panneauOuvert) end)
	end

	-----------------------------------------------------------------------
	-- MISES À JOUR (état du joueur)
	-----------------------------------------------------------------------
	local function majProfil(etat)
		etat = type(etat) == "table" and etat or {}
		local maxi = C.PASSE.PALIERS_MAX
		local niv = math.clamp(tonumber(etat.niv) or (joueur:GetAttribute("Niveau") or 1), 1, maxi)
		local xp, xpMax = tonumber(etat.xp) or 0, math.max(1, tonumber(etat.xpMax) or 100)
		U.pieces.Text = S.formater(tonumber(etat.p) or (joueur:GetAttribute("Pieces") or 0))
		U.palier.Text = "TIER " .. niv
		U.barreXp.Size = UDim2.fromScale(math.clamp(xp / xpMax, 0, 1), 1)
		U.objPalier.Text = (niv >= maxi) and "TIER 50  -  MAX" or ("TIER " .. niv .. " / " .. maxi)
		U.objBarre.Size = UDim2.fromScale(math.clamp(niv / maxi, 0, 1), 1)
		local n = Et.aReclamer()
		M.pastille("passe", n > 0 and n or nil)
		local cai = 0
		for _, k in pairs(type(etat.cai) == "table" and etat.cai or {}) do cai += tonumber(k) or 0 end
		M.pastille("caisses", cai > 0 and cai or nil)
		M.pastille("connexion", (type(etat.cx) == "table" and etat.cx.vu == false) and "!" or nil)
	end
	Et.surChange(function(etat) majProfil(etat) end)

	-- textes changés seulement quand ils changent (le traducteur n'a pas à repasser toutes les 0,25 s)
	local dernier = {}
	local function ecrire(lbl, cle, texte)
		if dernier[cle] == texte then return end
		dernier[cle] = texte
		lbl.Text = texte
	end
	local function majJouer(mode, texte)
		if dernier.mode ~= mode then
			dernier.mode = mode
			-- (2026-12-18, FIN DE PARTIE) « pret » = READY grisé (partie automatique : on part tout seul)
			U.jouer.BackgroundColor3 = (mode == "annuler") and T.rouge or (mode == "duel") and T.violet or (mode == "pret") and T.grisBouton or T.vertHaut
			-- (LOBBY v3) CANCEL joue le son « retour » (SonsBoutons)
			U.jouer:SetAttribute("SonBouton", (mode == "annuler") and "Retour" or nil)
		end
		ecrire(U.jouer, "jouer", texte)
	end

	-- état de la file (PLAY) et compte à rebours du classé : toutes les 0,25 s
	task.spawn(function()
		while true do
			local pret = joueur:GetAttribute("Pret") == true
			local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
			local fin = ReplicatedStorage:GetAttribute("Fin") or 0
			local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
			local mmss = string.format("%d:%02d", reste // 60, reste % 60)
			local serveurClasse = ReplicatedStorage:GetAttribute("ServeurClasse") == true
			local statut = ""
			if serveurClasse then
				majJouer("duel", "RANKED DUEL")
				statut = (etat == "Match") and "Duel live!" or "Waiting for your opponent..."
			elseif ReplicatedStorage:GetAttribute("PartieAuto") == true and etat ~= "Match" then
				-- (2026-12-18, FIN DE PARTIE) PARTIE AUTOMATIQUE : le match part tout seul à la fin du compte à rebours.
				-- PLAY NOW = « je suis prêt » (tout le monde prêt : départ dans 5 s), puis READY grisé
				if etat == "Vote" and joueur:GetAttribute("PartirVite") ~= true then
					majJouer("jouer", "PLAY NOW")
				else
					majJouer("pret", "READY")
				end
				if etat == "Vote" then
					statut = (ReplicatedStorage:GetAttribute("DepartRetenu") == true) and "Waiting for players..." or ("Next match in " .. mmss)
				else
					statut = "Next match starts soon..."
				end
			elseif pret and inscritAuLobbyPendantMatch() then
				-- (2026-12-12, LOBBY v3) inscrit mais encore au lobby pendant le match : un clic et il entre
				majJouer("jouer", "JOIN MATCH")
				statut = "Match live on " .. tostring(ReplicatedStorage:GetAttribute("Carte") or "") .. ((fin > 0) and ("  -  " .. mmss) or "")
			elseif pret then
				majJouer("annuler", "CANCEL")
				if etat == "Vote" then
					statut = "Vote for the map!"
				elseif etat == "Match" then
					statut = "Joining the match..."
				elseif etat == "Fin" then
					statut = "Next match starts soon..."
				else
					statut = "Finding a match..."
				end
			else
				-- (2026-12-12, LOBBY v3) match en cours : le bouton dit clairement qu'on le rejoint tout de suite
				majJouer("jouer", (etat == "Match") and "JOIN MATCH" or "PLAY")
				if etat == "Match" then
					statut = "Match live on " .. tostring(ReplicatedStorage:GetAttribute("Carte") or "") .. ((fin > 0) and ("  -  " .. mmss) or "")
				elseif etat == "Vote" then
					statut = "Map vote in progress"
				end
			end
			ecrire(U.statutTexte, "statut", statut)
			U.statut.Visible = statut ~= ""
			-- RANKED : caché sur un serveur de duel ; cadenas + compte à rebours tant que c'est fermé
			U.classe.Visible = not serveurClasse
			local ouvert = S.classeOuverte()
			U.cadenas.Visible = not ouvert
			U.classeLigne.Visible = not ouvert
			if ouvert then
				U.classeNom.Position = UDim2.fromOffset(0, 0)
				U.classeNom.Size = UDim2.fromScale(1, 1)
				U.classeNom.TextXAlignment = Enum.TextXAlignment.Center
				U.classeNom.TextSize = U.dimJouer.nom + 3
			else
				local J = U.dimJouer
				U.classeNom.Position = UDim2.fromOffset(J.x, J.y1)
				U.classeNom.Size = UDim2.new(1, -J.x - 8, 0, 24)
				U.classeNom.TextXAlignment = Enum.TextXAlignment.Left
				U.classeNom.TextSize = J.nom
				local d = S.dateOuvertureClasse() or 0
				ecrire(U.classeRebours, "rebours", S.compteARebours(d - workspace:GetServerTimeNow()))
			end
			task.wait(0.25)
		end
	end)

	-- le Wyrmfire du panneau de gauche tourne doucement (seulement quand on le voit)
	if U.objApercu then
		task.spawn(function()
			local angle = 20
			while true do
				task.wait(1 / 20)
				if racine.Visible and U.objectif.Visible then
					angle = (angle + 1.6) % 360
					U.objApercu.placer(angle)
				end
			end
		end)
	end

	ctx.surMode(function(enLobby)
		racine.Visible = enLobby
	end)
end

return M
