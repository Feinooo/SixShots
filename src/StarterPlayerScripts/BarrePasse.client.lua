--[[
	SIX SHOTS — BARRE DU PASSE EN MATCH (LocalScript « BarrePasse » dans StarterPlayerScripts) — 2026-12-12, LOBBY v3
	Demande du user : « en game, une interface en bas au milieu, de la progression dans le passe de combat et la
	prochaine récompense du prochain palier ». Contrat : docs/lobby_v3/CONTRAT_BARRE_PASSE.md ; notes :
	docs/lobby_v3/barre_passe/COMPTE_RENDU.md.

	CE QU'ELLE MONTRE : [ TIER 12 ====barre d'or====  350 / 975 XP ](médaillon) + le nom de la récompense dessous.
	  - le médaillon = la récompense du PROCHAIN palier (image de la caisse / des pièces, ou l'arme en 3D comme dans le
	    menu du passe), anneau de la couleur de sa rareté (dégradé animé pour LIMITED / SEASON 1), nom dessous ;
	  - QUELLE récompense : joueur PREMIUM = la plus belle des deux du prochain palier (il aura les deux ; à égalité la
	    premium), avec le petit badge du passe premium si c'est celle de la piste premium ; sinon = la GRATUITE, celle
	    qu'il aura vraiment (pas de pub pour le premium en plein combat) ;
	  - palier 50 : « MAX TIER », barre verte de bonus (C.ECO.XP_BONUS XP -> C.ECO.BONUS_PIECES pièces, comme le menu
	    du passe), médaillon = les pièces du bonus (« +100 COINS »).
	ANIMATIONS : XP gagnée = le morceau gagné s'allume en blanc, l'or le rattrape, « +15 XP » sort de la barre.
	  Passage de palier (1,5 s) = la barre se remplit jusqu'au bout, flash, reflet qui balaie, « TIER 13! », la
	  récompense saute (onde + éclats dorés) et la suivante arrive, son doux du lobby (« Reclamer », bas volume), puis
	  la barre repart de zéro. Le gros « LEVEL UP » du milieu de l'écran reste celui du HUD du combat.
	QUAND : seulement pendant un match où l'on joue (attribut EnArene, ReplicatedStorage.Etat == "Match", HUD du combat
	  affiché = pas mort) ; cachée au lobby, au vote, à l'écran de fin, menu pause / réglages ouverts (UIOuverte), et
	  tant que la touche du tableau des scores est tenue. Données : attribut « Lobby » du joueur (JSON : niv, xp, xpMax,
	  prem). Sans données : cachée.
	OÙ (calculé, pas deviné) : dans le MÊME repère que le HUD du combat (ArenaHUD : plein écran, même UIScale, mêmes
	  règles PC / téléphone), en évitant les rectangles des éléments du HUD (positions reprises de ArenaJeu.client.lua,
	  liste dans obstacles()) :
	  - PC : tout en bas au milieu (8 unités du bord), le MILIEU DE LA BARRE au milieu de l'écran, entre la vie (+ son
	    bouclier d'apparition) à gauche et les cartes d'armes / munitions à droite, sous les « Eliminated » ;
	  - téléphone (même règle que le HUD : TouchEnabled et pas de clavier) : juste au-dessus des cartes d'armes (qui
	    sont, elles, tout en bas au milieu), sous les « Eliminated », à gauche du bouton FIRE ; jamais sur le joystick
	    ni sur un bouton (elle ne prend aucun clic / toucher : que des Frame / TextLabel / ViewportFrame inactifs).
	  Si la place manque (petite fenêtre), elle rétrécit (UIScale) puis se décale un peu, jamais par-dessus le HUD.
	  Zone sûre : la barre est dans le même repère plein écran que le HUD (IgnoreGuiInset) pour coller à ses éléments
	  au pixel près, et la zone sûre de l'appareil (encoche, barre d'accueil) est MESURÉE par un petit ScreenGui vide
	  en ScreenInsets DeviceSafeInsets (« BarrePasseZoneSure ») : la barre ne va jamais dans ses marges.
	TEST (Studio) : attribut local BarrePasseTest = true -> visible même au lobby (Studio seulement) ; XP :
	  ReplicatedStorage.ArenaRemotes.Lobby:InvokeServer("Test", "xp", 500) ; palier : ("Test", "palier", 49) ;
	  premium : ("Test", "premium").
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")

local joueur = Players.LocalPlayer
local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local MAX = C.PASSE.PALIERS_MAX

---------------------------------------------------------------------------
-- STYLE DU LOBBY (ClientLobby.Style : police, encre, images, sons, aperçu 3D des armes). Son chargement ne crée
-- rien (que des tables et des fonctions). Facultatif : sans lui la barre marche (dessins de secours, pas de son).
---------------------------------------------------------------------------
local S = nil
do
	local ok, res = pcall(function()
		local dossier = script.Parent and script.Parent:WaitForChild("ClientLobby", 20)
		local m = dossier and dossier:WaitForChild("Style", 20)
		return m and require(m) or nil
	end)
	if ok and type(res) == "table" then
		S = res
	else
		warn("[BARRE PASSE] Style du lobby introuvable : dessins de secours (" .. tostring(res) .. ")")
	end
end

local POLICE = (S and S.POLICE) or Enum.Font.FredokaOne
local ENCRE = (S and S.ENCRE) or Color3.fromRGB(22, 24, 38)
local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local OR_CLAIR = Color3.fromRGB(255, 226, 110)
local CYAN = Color3.fromRGB(70, 190, 255)
local FOND_PISTE = Color3.fromRGB(16, 18, 30)
local FOND_MED = Color3.fromRGB(58, 66, 94)
local SEQ_OR = ColorSequence.new(Color3.fromRGB(255, 228, 110), Color3.fromRGB(245, 158, 20))  -- barre d'XP (comme le menu)
local SEQ_VERT = ColorSequence.new(Color3.fromRGB(170, 240, 90), Color3.fromRGB(70, 185, 30))  -- barre de bonus (palier 50)
local SEQ_RELIEF = ColorSequence.new({
	ColorSequenceKeypoint.new(0, BLANC),
	ColorSequenceKeypoint.new(0.55, Color3.fromRGB(225, 225, 225)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(150, 150, 150)),
})

-- GÉOMÉTRIE en unités du HUD du combat (1 unité = 1 px du HUD avant son UIScale). Origine : coin haut gauche du bloc.
local G = { BAR_L = 300, BAR_H = 24, BAR_Y = 22, D = 56, NOM_L = 132, NOM_H = 15 }
G.MED_X = G.BAR_L + 12                -- centre du médaillon : il recouvre le bout de la barre (comme la référence)
G.MED_Y = G.BAR_Y + G.BAR_H / 2 - 4   -- un peu plus haut que le milieu de la barre (il « sort » de la barre)
G.H = G.MED_Y + G.D / 2 + 1 + G.NOM_H -- 74 : du haut du médaillon au bas du nom
G.L = G.MED_X + G.NOM_L / 2           -- 378 : de la gauche de la barre à la droite du nom
G.A = G.BAR_L / 2                     -- le MILIEU DE LA BARRE va au milieu de l'écran

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function proprietes(o, props)
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end
local function cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = BLANC
	proprietes(f, props)
	f.Parent = parent
	return f
end
local function arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = r or UDim.new(1, 0)
	c.Parent = o
	return o
end
local function trait(o, ep, couleur, transp)
	local s = Instance.new("UIStroke")
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Thickness = ep
	s.Color = couleur or ENCRE
	s.Transparency = transp or 0
	s.Parent = o
	return s
end
-- texte Fredoka blanc à contour d'encre ; TextScaled jusqu'à tailleMax (une traduction plus longue rétrécit)
local function texte(parent, props, tailleMax, contour)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Font = POLICE
	t.TextColor3 = BLANC
	t.TextScaled = true
	t.Text = ""
	proprietes(t, props)
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = tailleMax or 16
	lim.MinTextSize = 6
	lim.Parent = t
	if contour and contour > 0 then
		local s = Instance.new("UIStroke")
		s.Name = "ContourTexte"
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Thickness = contour
		s.Color = ENCRE
		s.Parent = t
	end
	t.Parent = parent
	return t
end
local function echelleSur(o, depart)
	local e = Instance.new("UIScale")
	e.Scale = depart or 1
	e.Parent = o
	return e
end
local function ti(duree, style, sens, delai)
	return TweenInfo.new(duree, style or Enum.EasingStyle.Quad, sens or Enum.EasingDirection.Out, 0, false, delai or 0)
end
-- tweens de la barre et du médaillon (annulés d'un coup quand on repose l'état sans animation)
local actifs = {}
local function jouer(o, info, props)
	local tw = TweenService:Create(o, info, props)
	actifs[tw] = true
	tw.Completed:Connect(function() actifs[tw] = nil end)
	tw:Play()
	return tw
end
local function annulerTweens()
	local liste = actifs
	actifs = {}
	for tw in pairs(liste) do tw:Cancel() end
end
local function img(nom)
	if S and S.img then
		local ok, id = pcall(S.img, nom)
		if ok and type(id) == "string" and id ~= "" then return id end -- "" = image pas encore envoyée
	end
	return nil
end
local function son(nom, volume, vitesse)
	if S and S.son then pcall(S.son, nom, vitesse or 1, volume) end
end
local function eclaircir(c, k) return c:Lerp(BLANC, k or 0.22) end
-- dégradé d'une rareté (LIMITED, SEASON 1) en ColorSequence qui boucle (comme S.peindreRarete du lobby), ou nil
local function sequenceDegrade(liste)
	if type(liste) ~= "table" or #liste < 2 then return nil end
	local n = #liste
	local pts = {}
	for i = 0, n do table.insert(pts, ColorSequenceKeypoint.new(i / n, liste[(i % n) + 1])) end
	return ColorSequence.new(pts)
end

---------------------------------------------------------------------------
-- L'INTERFACE
---------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "BarrePasse"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true   -- même repère que le HUD du combat (ArenaHUD) : voir l'en-tête
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 2        -- juste au-dessus du HUD du combat (1), sous le lobby (6) et les menus (10)
-- (le ScreenGui reste actif pour que sa taille suive l'écran ; on cache / montre la racine)
local visible = false

-- ZONE SÛRE de l'appareil (encoche, barre d'accueil) : un ScreenGui vide en ScreenInsets DeviceSafeInsets ; la
-- différence entre sa taille et celle du nôtre (plein écran) = les marges à respecter (calculerPlace)
local sonde = Instance.new("ScreenGui")
sonde.Name = "BarrePasseZoneSure"
sonde.ResetOnSpawn = false
sonde.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
sonde.DisplayOrder = 0

local U = {}
-- racine : coin bas gauche placé par placer() ; son UIScale = échelle du HUD x rétrécissement si la place manque
local racine = cadre(gui, { Name = "Racine", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1),
	Size = UDim2.fromOffset(G.L, G.H), Position = UDim2.new(0.5, -G.A, 1, -8), Visible = false })
U.echelle = echelleSur(racine)
-- contenu : petite apparition (grossit depuis le bas)
local contenu = cadre(racine, { Name = "Contenu", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(1, 1) })
U.contenu = contenu
U.apparition = echelleSur(contenu)

-- LA BARRE : pilule à contour d'encre + lèvre sombre dessous (façon boutons « 3D » du lobby), remplissage d'or
-- (dégradé haut clair -> bas orangé) découpé à la forme de la pilule par un CanvasGroup, reflet en haut
do
	local barre = cadre(contenu, { Name = "Progression", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(G.BAR_L / 2, G.BAR_Y + G.BAR_H / 2), Size = UDim2.fromOffset(G.BAR_L, G.BAR_H), ZIndex = 1 })
	U.pouls = echelleSur(barre)
	arrondi(cadre(barre, { Name = "Epaisseur", Position = UDim2.fromOffset(0, 3), Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = ENCRE, BackgroundTransparency = 0.1, ZIndex = 1 }))
	local piste = Instance.new("CanvasGroup")
	piste.Name = "Piste"
	piste.Size = UDim2.fromScale(1, 1)
	piste.BackgroundColor3 = FOND_PISTE
	piste.BackgroundTransparency = 0.15
	piste.BorderSizePixel = 0
	piste.ZIndex = 2
	piste.Parent = barre
	arrondi(piste)
	-- le morceau qu'on vient de gagner (blanc, juste devant l'or qui le rattrape)
	U.fantome = cadre(piste, { Name = "Gagne", Size = UDim2.fromScale(0, 1), BackgroundTransparency = 1, ZIndex = 1 })
	U.plein = cadre(piste, { Name = "Plein", Size = UDim2.fromScale(0, 1), ZIndex = 2 })
	U.degrade = Instance.new("UIGradient")
	U.degrade.Rotation = 90
	U.degrade.Color = SEQ_OR
	U.degrade.Parent = U.plein
	local lustre = cadre(piste, { Name = "Lustre", Size = UDim2.new(1, 0, 0.45, 0), ZIndex = 3 })
	local gl = Instance.new("UIGradient")
	gl.Rotation = 90
	gl.Transparency = NumberSequence.new(0.62, 0.93)
	gl.Parent = lustre
	U.eclat = cadre(piste, { Name = "Eclat", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(-0.2, 0, 0.5, 0),
		Size = UDim2.new(0, 26, 3, 0), Rotation = 20, BackgroundTransparency = 0.3, ZIndex = 4 })
	U.flash = cadre(piste, { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 5 })
	U.bordTrait = trait(arrondi(cadre(barre, { Name = "Bord", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 3 })), 2.5, ENCRE, 0)
	-- « TIER 12 » à gauche, « 350 / 975 XP » à droite (s'arrête avant le médaillon)
	U.gauche = texte(barre, { Name = "Palier", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 12, 0.5, 0),
		Size = UDim2.new(0.42, -12, 1, -4), TextXAlignment = Enum.TextXAlignment.Left, Text = "TIER 1", ZIndex = 4 }, 17, 2)
	U.gaucheEch = echelleSur(U.gauche)
	U.droite = texte(barre, { Name = "Xp", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -28, 0.5, 0),
		Size = UDim2.new(0.58, -30, 1, -6), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 4 }, 15, 1.8)
end

-- LE MÉDAILLON (la prochaine récompense) : anneau de la couleur de la rareté (relief), fond sombre, l'image qui
-- déborde un peu (elle « sort » du médaillon), badges : premium (haut gauche), « +500 » (bas gauche), « x2 »
do
	local med = cadre(contenu, { Name = "Recompense", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(G.MED_X, G.MED_Y), Size = UDim2.fromOffset(G.D, G.D), ZIndex = 2 })
	U.med = med
	U.saut = echelleSur(med)
	U.anneau = arrondi(cadre(med, { Name = "Anneau", Size = UDim2.fromScale(1, 1), BackgroundColor3 = OR, ZIndex = 1 }))
	trait(U.anneau, 3, ENCRE, 0)
	local fond = arrondi(cadre(med, { Name = "Fond", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, -12, 1, -12), BackgroundColor3 = FOND_MED, ZIndex = 2 }))
	local gf = Instance.new("UIGradient")
	gf.Rotation = 90
	gf.Color = ColorSequence.new(BLANC, Color3.fromRGB(100, 100, 110))
	gf.Parent = fond
	trait(fond, 1.5, ENCRE, 0.35)
	U.visuel = cadre(med, { Name = "Visuel", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, 0, 0.5, -1), Size = UDim2.fromScale(1.22, 1.22), ZIndex = 3 })
	U.visuelEch = echelleSur(U.visuel)
	local idPrem = img("passe_premium")
	if idPrem then
		local p = Instance.new("ImageLabel")
		p.Name = "Premium"
		p.BackgroundTransparency = 1
		p.Image = idPrem
		p.ScaleType = Enum.ScaleType.Fit
		p.AnchorPoint = Vector2.new(0.5, 0.5)
		p.Position = UDim2.fromOffset(5, 7)
		p.Size = UDim2.fromOffset(24, 24)
		p.Rotation = -12
		p.ZIndex = 6
		p.Visible = false
		p.Parent = med
		U.prem = p
	else
		U.prem = arrondi(cadre(med, { Name = "Premium", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(6, 8),
			Size = UDim2.fromOffset(15, 15), BackgroundColor3 = OR, ZIndex = 6, Visible = false }))
		trait(U.prem, 2, ENCRE, 0)
	end
	U.plus = arrondi(cadre(med, { Name = "PiecesEnPlus", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, -10, 1, 4),
		Size = UDim2.fromOffset(0, 16), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = OR, ZIndex = 6, Visible = false }))
	trait(U.plus, 1.5, ENCRE, 0)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 5)
	pad.PaddingRight = UDim.new(0, 5)
	pad.Parent = U.plus
	U.plusTexte = texte(U.plus, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false,
		TextSize = 12, ZIndex = 7 }, 12, 1.4)
	U.quantite = texte(med, { Name = "Quantite", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, 8, 1, 4),
		Size = UDim2.fromOffset(34, 18), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 6, Visible = false }, 16, 2)
end
U.nom = texte(contenu, { Name = "Nom", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(G.MED_X, G.MED_Y + G.D / 2 + 1),
	Size = UDim2.fromOffset(G.NOM_L, G.NOM_H), ZIndex = 3 }, 14, 1.6)

---------------------------------------------------------------------------
-- LA RÉCOMPENSE À MONTRER
---------------------------------------------------------------------------
-- intérêt d'une récompense pour un enfant : un objet (selon sa rareté) > une caisse (selon la caisse) > des pièces
local function interet(r)
	if type(r) ~= "table" then return 0 end
	if r.t == "objet" then
		local o = C.OBJET[r.id]
		local rar = o and C.RARETE[o.rarete]
		return 100 + (rar and rar.rang or 1) * 10
	elseif r.t == "caisse" then
		local c = C.CAISSE[r.id]
		return 50 + (c and c.ordre or 1) * 5 + math.max(0, (tonumber(r.n) or 1) - 1)
	elseif r.t == "lot" then
		local m = 0
		for _, x in ipairs(r.liste or {}) do m = math.max(m, interet(x)) end
		return m + 1
	elseif r.t == "pieces" then
		return math.min(40, (tonumber(r.n) or 0) / 25)
	elseif r.t == "xp" then
		return 1
	end
	return 0
end

-- récompense du prochain palier : premium -> la plus belle des deux (à égalité la premium) ; sinon la gratuite.
-- Palier 50 : le bonus en pièces. Renvoie r, estPremium
local function prochaineRecompense(niv, prem, sansCaisses)
	if niv >= MAX then
		return { t = "pieces", n = C.ECO.BONUS_PIECES, bonus = true }, false
	end
	local n = niv + 1
	local rF, rP = C.PASSE.GRATUIT[n], C.recompensePasse("P", n, nil, sansCaisses)
	if prem and rP and interet(rP) >= interet(rF) then return rP, true end
	return rF, false
end

local function imagePieces(n)
	n = tonumber(n) or 0
	if n < 200 then return "pieces_1" elseif n < 500 then return "pieces_2" elseif n < 1500 then return "pieces_3"
	elseif n < 5000 then return "pieces_4" end
	return "pieces_5"
end

-- ce que montre le médaillon : { nom, couleur, couleurNom, rarete, degrade, genre + id (arme 3D), image, pieces, xp,
-- caisse, quantite, plus (pièces en plus d'un lot) }
local function decrire(r)
	local d = { nom = "", couleur = OR, couleurNom = BLANC }
	if type(r) ~= "table" then return d end
	if r.t == "objet" then
		local o = C.OBJET[r.id]
		local rar = o and C.RARETE[o.rarete]
		local couteau = o ~= nil and o.type == "couteau"
		d.genre = couteau and "Knife" or "Sheriff"
		d.id = r.id
		d.nom = string.upper(couteau and C.nomCouteau(r.id) or (o and o.nom) or tostring(r.id))
		d.rarete = o and o.rarete
		d.couleur = rar and rar.couleur or Color3.fromRGB(125, 132, 146)
		d.degrade = rar and sequenceDegrade(rar.degrade) or nil
		d.couleurNom = (rar and rar.rang > 1) and eclaircir(d.couleur) or BLANC
	elseif r.t == "caisse" then
		local c = C.CAISSE[r.id]
		d.nom = c and c.nom or tostring(r.id)
		d.couleur = c and c.couleur or OR
		d.couleurNom = eclaircir(d.couleur)
		d.image = img("caisse_" .. tostring(c and c.base or r.id))
		d.caisse = true
		local n = tonumber(r.n) or 1
		if n > 1 then d.quantite = n end
	elseif r.t == "pieces" then
		d.nom = C.formater(r.n) .. " COINS"
		d.couleurNom = OR_CLAIR
		d.image = img(imagePieces(r.n))
		d.pieces = true
	elseif r.t == "xp" then
		d.nom = "+" .. C.formater(r.n) .. " XP"
		d.couleur = CYAN
		d.couleurNom = eclaircir(CYAN)
		d.xp = true
	elseif r.t == "lot" then
		-- comme le menu du passe : l'objet d'abord, sinon la caisse ; les pièces du lot en pastille « +500 »
		local liste = r.liste or {}
		local principal = nil
		for _, x in ipairs(liste) do
			if x.t == "objet" then principal = x break end
		end
		if not principal then
			for _, x in ipairs(liste) do
				if x.t == "caisse" then principal = x break end
			end
		end
		principal = principal or liste[1]
		local d2 = decrire(principal)
		local plus = 0
		if type(principal) == "table" and principal.t ~= "pieces" then
			for _, x in ipairs(liste) do
				if x.t == "pieces" then plus += tonumber(x.n) or 0 end
			end
		end
		d2.plus = plus
		return d2
	end
	return d
end

-- dessins de secours (image pas encore envoyée, Style absent, arme pas installée)
local function forme(parent, props, rayon)
	local f = cadre(parent, props)
	if rayon then arrondi(f, rayon) end
	return f
end
local function secours(d)
	local z = U.visuel
	if d.pieces then
		local p = forme(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.58, 0.58),
			BackgroundColor3 = OR, ZIndex = 3 }, UDim.new(1, 0))
		trait(p, 2.5, Color3.fromRGB(206, 104, 24), 0)
		forme(p, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.6, 0.6),
			BackgroundColor3 = OR_CLAIR, ZIndex = 4 }, UDim.new(1, 0))
	elseif d.xp then
		local p = forme(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.58, 0.58),
			BackgroundColor3 = CYAN, ZIndex = 3 }, UDim.new(1, 0))
		trait(p, 2.5, ENCRE, 0)
		texte(p, { Size = UDim2.fromScale(1, 1), Text = "XP", ZIndex = 4 }, 18, 2)
	elseif d.caisse then
		local b = forme(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.56), Size = UDim2.fromScale(0.62, 0.48),
			BackgroundColor3 = d.couleur, ZIndex = 3 }, UDim.new(0, 6))
		trait(b, 2.5, ENCRE, 0)
		forme(b, { Size = UDim2.new(1, 0, 0.32, 0), BackgroundColor3 = d.couleur:Lerp(ENCRE, 0.35), ZIndex = 4 }, UDim.new(0, 6))
	else
		-- une gemme de la couleur de la rareté
		local g = forme(z, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.42, 0.42),
			Rotation = 45, BackgroundColor3 = d.degrade and BLANC or d.couleur, ZIndex = 3 }, UDim.new(0.22, 0))
		trait(g, 2.5, ENCRE, 0)
		local gr = Instance.new("UIGradient")
		gr.Rotation = 45
		gr.Color = d.degrade or ColorSequence.new(BLANC, Color3.fromRGB(170, 170, 170))
		gr.Parent = g
	end
end

-- dégradé qui défile (LIMITED, SEASON 1 : même look et même vitesse que S.peindreRarete du lobby) sur l'anneau et
-- le nom ; un seul fil pour tous, qui ne travaille que barre affichée
local degradesAnimes = {}
local function arreterDegrades()
	for _, g in ipairs(degradesAnimes) do
		if g.Parent then g:Destroy() end
	end
	degradesAnimes = {}
end
local function poserDegrade(o, seq)
	local g = Instance.new("UIGradient")
	g.Name = "Rarete"
	g.Color = seq
	g.Parent = o
	table.insert(degradesAnimes, g)
	return g
end
task.spawn(function()
	while true do
		if visible and #degradesAnimes > 0 then
			local dec = ((os.clock() * 0.25) % 2) - 1
			for _, g in ipairs(degradesAnimes) do g.Offset = Vector2.new(dec, 0) end
		end
		task.wait(1 / 30)
	end
end)

local function montrerRecompense(d)
	for _, ch in ipairs(U.visuel:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	arreterDegrades()
	-- l'anneau : couleur de la rareté / de la caisse / or, avec du relief ; dégradé animé pour LIMITED / SEASON 1
	local relief = U.anneau:FindFirstChild("Relief")
	if not relief then
		relief = Instance.new("UIGradient")
		relief.Name = "Relief"
		relief.Rotation = 90
		relief.Color = SEQ_RELIEF
		relief.Parent = U.anneau
	end
	if d.degrade then
		relief.Enabled = false
		U.anneau.BackgroundColor3 = BLANC
		poserDegrade(U.anneau, d.degrade)
	else
		relief.Enabled = true
		U.anneau.BackgroundColor3 = d.couleur or OR
	end
	-- l'image : arme en 3D (comme le menu du passe), image de caisse / de pièces, sinon un dessin
	local fait = false
	if d.genre and S and S.apercuArme then
		local vp = Instance.new("ViewportFrame")
		vp.Name = "Apercu"
		vp.BackgroundTransparency = 1
		vp.AnchorPoint = Vector2.new(0.5, 0.5)
		vp.Position = UDim2.fromScale(0.5, 0.52)
		vp.Size = UDim2.fromScale(1.06, 0.8)
		vp.ZIndex = 3
		vp.Parent = U.visuel
		local ok, res = pcall(S.apercuArme, vp, d.genre, d.id, { angle = d.genre == "Knife" and 12 or 18, recul = 1.0 })
		if ok and res then fait = true else vp:Destroy() end
	elseif d.image then
		local im = Instance.new("ImageLabel")
		im.Name = "Apercu"
		im.BackgroundTransparency = 1
		im.ScaleType = Enum.ScaleType.Fit
		im.Image = d.image
		im.Size = UDim2.fromScale(1, 1)
		im.ZIndex = 3
		im.Parent = U.visuel
		fait = true
	end
	if not fait then secours(d) end
	-- badges et nom
	U.prem.Visible = d.premium == true
	U.plus.Visible = (d.plus or 0) > 0
	U.plusTexte.Text = "+" .. C.formater(d.plus or 0)
	U.quantite.Visible = d.quantite ~= nil
	U.quantite.Text = "x" .. tostring(d.quantite or 1)
	U.nom.Text = d.nom or ""
	if d.degrade then
		U.nom.TextColor3 = BLANC
		poserDegrade(U.nom, d.degrade)
	else
		U.nom.TextColor3 = d.couleurNom or BLANC
	end
end

---------------------------------------------------------------------------
-- ÉTAT DU PASSE (attribut « Lobby » du joueur)
---------------------------------------------------------------------------
local etat = nil         -- dernier état reçu { niv, xp, xpMax, prem } (nil = pas de données : cachée)
local vu = nil           -- état affiché
local cleRecompense = nil
local occupe = false     -- passage de palier en cours
local aRefaire = false   -- un nouvel état est arrivé pendant le passage de palier
local jetonAnim = nil

local function lireEtat()
	local brut = joueur:GetAttribute("Lobby")
	if type(brut) ~= "string" or brut == "" then return nil end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" or tonumber(t.niv) == nil then return nil end
	local niv = math.clamp(math.floor(tonumber(t.niv)), 1, MAX)
	local xpMax = math.max(1, tonumber(t.xpMax) or (niv >= MAX and C.ECO.XP_BONUS or C.coutPalier(niv)))
	return { niv = niv, xp = math.max(0, math.floor(tonumber(t.xp) or 0)), xpMax = xpMax, prem = t.prem == true, sans = t.restr == true and t.pol == true }
end
local function copie(e) return { niv = e.niv, xp = e.xp, xpMax = e.xpMax, prem = e.prem, sans = e.sans } end
local function fraction(e) return math.clamp(e.xp / e.xpMax, 0, 1) end
local function xpTotal(e) return C.xpTotalPour(e.niv) + e.xp end

-- textes de la barre (fete = « TIER 13! » en or, le temps du passage de palier)
local function textes(e, fete)
	if e.niv >= MAX then
		U.gauche.Text = "MAX TIER"
		U.gauche.TextColor3 = OR_CLAIR
		U.degrade.Color = SEQ_VERT
	else
		U.gauche.Text = fete and ("TIER " .. e.niv .. "!") or ("TIER " .. e.niv)
		U.gauche.TextColor3 = fete and OR_CLAIR or BLANC
		U.degrade.Color = SEQ_OR
	end
	U.droite.Text = C.formater(e.xp) .. " / " .. C.formater(e.xpMax) .. " XP"
end

local function majRecompense(e, force)
	local r, premium = prochaineRecompense(e.niv, e.prem, e.sans)
	local cle = (e.niv >= MAX) and "max" or (tostring(e.niv + 1) .. (premium and "P" or "F"))
	if cle == cleRecompense and not force then return end
	cleRecompense = cle
	local d = decrire(r)
	if type(r) == "table" and r.bonus then d.nom = "+" .. C.formater(r.n) .. " COINS" end
	d.premium = premium
	local ok, err = pcall(montrerRecompense, d)
	if not ok then warn("[BARRE PASSE] récompense : " .. tostring(err)) end
end

---------------------------------------------------------------------------
-- ANIMATIONS
---------------------------------------------------------------------------
-- petit texte qui sort de la barre et monte en s'effaçant (« +15 XP », « +100 COINS »)
local function popTexte(txt, x, y, couleur, taille, monte, duree)
	local t = texte(contenu, { Name = "Pop", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(150, taille + 4), Text = txt, TextColor3 = couleur, ZIndex = 5 }, taille, 2)
	local ech = echelleSur(t, 0.6)
	TweenService:Create(ech, ti(0.18, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	TweenService:Create(t, ti(duree), { Position = UDim2.fromOffset(x, y - monte) }):Play()
	TweenService:Create(t, ti(duree * 0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In, duree * 0.55), { TextTransparency = 1 }):Play()
	local tr = t:FindFirstChild("ContourTexte")
	if tr then TweenService:Create(tr, ti(duree * 0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In, duree * 0.55), { Transparency = 1 }):Play() end
	Debris:AddItem(t, duree + 0.1)
end
local function popXp(gain, f)
	if (gain or 0) <= 0 then return end
	local x = math.clamp(G.BAR_L * f, 44, G.BAR_L - 56)
	popTexte("+" .. C.formater(gain) .. " XP", x, G.BAR_Y + 8, OR_CLAIR, 16, 16, 0.9)
end

-- double onde dorée autour du médaillon + 14 éclats / mini-confettis colorés (passage de palier)
local COULEURS_FETE = { OR_CLAIR, OR, CYAN, BLANC, Color3.fromRGB(255, 110, 210), Color3.fromRGB(130, 245, 95) }
local function onde()
	for idx, cfg in ipairs({ { col = BLANC, ep = 4.5, mult = 1.65, d = 0 }, { col = OR_CLAIR, ep = 3.5, mult = 2.0, d = 0.06 } }) do
		local o = arrondi(cadre(contenu, { Name = "Onde", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(G.MED_X, G.MED_Y),
			Size = UDim2.fromOffset(G.D, G.D), BackgroundTransparency = 1, ZIndex = 1 }))
		local s = trait(o, cfg.ep, cfg.col, 0)
		TweenService:Create(o, ti(0.45, nil, nil, cfg.d), { Size = UDim2.fromOffset(G.D * cfg.mult, G.D * cfg.mult) }):Play()
		TweenService:Create(s, ti(0.45, nil, nil, cfg.d), { Transparency = 1, Thickness = 1 }):Play()
		Debris:AddItem(o, 0.55)
	end
	for i = 1, 14 do
		local a = (i / 14) * math.pi * 2 + math.random() * 0.35
		local losange = (i % 2 == 0)
		local w = losange and math.random(6, 9) or math.random(4, 6)
		local h = losange and w or math.random(8, 12)
		local p = cadre(contenu, { Name = "Eclat", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(G.MED_X, G.MED_Y),
			Size = UDim2.fromOffset(w, h), Rotation = math.random(0, 180),
			BackgroundColor3 = COULEURS_FETE[(i % #COULEURS_FETE) + 1], ZIndex = 5 })
		arrondi(p, UDim.new(losange and 0.25 or 1, 0))
		trait(p, 1, ENCRE, 0.15)
		local dist = G.D * (0.72 + math.random() * 0.45)
		local duree = 0.42 + math.random() * 0.14
		TweenService:Create(p, ti(duree, Enum.EasingStyle.Quart), {
			Position = UDim2.fromOffset(G.MED_X + math.cos(a) * dist, G.MED_Y + math.sin(a) * dist * 0.85 - 6),
			Rotation = p.Rotation + math.random(-140, 140),
			Size = UDim2.fromOffset(2, 2),
		}):Play()
		TweenService:Create(p, ti(duree * 0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.In, duree * 0.6), { BackgroundTransparency = 1 }):Play()
		Debris:AddItem(p, duree + 0.05)
	end
end

-- petite pilule dorée « TIER 13 UNLOCKED! » qui surgit juste au-dessus de la barre (courte, compacte, jamais sur le viseur)
local function popPilulePalier(txt, bonus)
	local p = arrondi(cadre(contenu, { Name = "PilulePalier", AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromOffset(G.BAR_L / 2, G.BAR_Y - 6), Size = UDim2.fromOffset(0, 24),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = bonus and Color3.fromRGB(92, 205, 44) or OR, ZIndex = 6 }))
	trait(p, 2, ENCRE, 0)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.Parent = p
	local grad = Instance.new("UIGradient")
	grad.Rotation = 90
	grad.Color = bonus and SEQ_VERT or SEQ_OR
	grad.Parent = p
	local lbl = texte(p, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, TextScaled = false,
		TextSize = 14, Text = txt, TextColor3 = BLANC, ZIndex = 7 }, 14, 1.8)
	local ech = echelleSur(p, 0.35)
	TweenService:Create(ech, ti(0.24, Enum.EasingStyle.Back), { Scale = 1.08 }):Play()
	TweenService:Create(ech, ti(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0.24), { Scale = 1 }):Play()
	TweenService:Create(p, ti(0.95, Enum.EasingStyle.Quart), { Position = UDim2.fromOffset(G.BAR_L / 2, G.BAR_Y - 22) }):Play()
	TweenService:Create(p, ti(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.82), { BackgroundTransparency = 1 }):Play()
	TweenService:Create(lbl, ti(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.82), { TextTransparency = 1 }):Play()
	for _, d in ipairs(p:GetDescendants()) do
		if d:IsA("UIStroke") then
			TweenService:Create(d, ti(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.82), { Transparency = 1 }):Play()
		end
	end
	Debris:AddItem(p, 1.15)
end

-- la récompense gagnée saute avec petit tilt joyeux ; au sommet, auSommet() (la suivante prend sa place) puis elle retombe
local function sauter(jeton, auSommet)
	onde()
	jouer(U.saut, ti(0.11), { Scale = 1.38 })
	jouer(U.med, ti(0.11), { Rotation = -12 })
	task.delay(0.11, function()
		if jetonAnim ~= jeton then return end
		if auSommet then
			local ok, err = pcall(auSommet)
			if not ok then warn("[BARRE PASSE] " .. tostring(err)) end
		end
		U.visuelEch.Scale = 0.45
		jouer(U.visuelEch, ti(0.32, Enum.EasingStyle.Back), { Scale = 1 })
		jouer(U.saut, ti(0.3, Enum.EasingStyle.Back), { Scale = 1 })
		jouer(U.med, ti(0.16), { Rotation = 7 })
		task.delay(0.16, function()
			if jetonAnim ~= jeton then return end
			jouer(U.med, ti(0.18, Enum.EasingStyle.Back), { Rotation = 0 })
		end)
	end)
end

-- tout de suite, sans animation
local function poser(e)
	annulerTweens()
	jetonAnim = nil
	occupe = false
	aRefaire = false
	U.pouls.Scale = 1
	U.saut.Scale = 1
	U.med.Rotation = 0
	U.visuelEch.Scale = 1
	U.gaucheEch.Scale = 1
	U.flash.BackgroundTransparency = 1
	U.eclat.Position = UDim2.new(-0.2, 0, 0.5, 0)
	U.fantome.BackgroundTransparency = 1
	if U.bordTrait then U.bordTrait.Color = ENCRE end
	local f = fraction(e)
	U.plein.Size = UDim2.fromScale(f, 1)
	U.fantome.Size = UDim2.fromScale(f, 1)
	textes(e, false)
	majRecompense(e, false)
	vu = copie(e)
end

-- XP gagnée dans le même palier : le morceau gagné s'allume en blanc, l'or le rattrape vite, « +15 XP »
local tweenFantome = nil
local tweenPlein = nil
local function gagner(e, gain)
	local f = fraction(e)
	textes(e, false)
	if tweenFantome then tweenFantome:Cancel() end
	if tweenPlein then tweenPlein:Cancel() end
	U.fantome.BackgroundTransparency = 0.12
	U.fantome.Size = UDim2.fromScale(f, 1)
	tweenPlein = jouer(U.plein, ti(0.32, nil, nil, 0.06), { Size = UDim2.fromScale(f, 1) })
	tweenFantome = jouer(U.fantome, ti(0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0.4), { BackgroundTransparency = 1 })
	U.pouls.Scale = 1.055
	jouer(U.pouls, ti(0.2), { Scale = 1 })
	popXp(gain, f)
	vu = copie(e)
end

-- PASSAGE DE PALIER (bonus = palier 50 : une barre de bonus pleine = des pièces) ; 1,35 s, full dopamine et compact
local surLobby -- (plus bas)
local function feter(e, gain, bonus)
	local ancienMax = (vu and vu.xpMax) or e.xpMax
	occupe = true
	local jeton = {}
	jetonAnim = jeton
	annulerTweens()
	if tweenFantome then tweenFantome:Cancel() end
	if tweenPlein then tweenPlein:Cancel() end
	-- 1) la barre fonce jusqu'à 100 % avec 3 petits tics qui montent vite
	U.fantome.BackgroundTransparency = 0.1
	U.fantome.Size = UDim2.fromScale(1, 1)
	jouer(U.plein, ti(0.18, Enum.EasingStyle.Quint), { Size = UDim2.fromScale(1, 1) })
	popXp(gain, 1)
	for k, d in ipairs({ 0, 0.06, 0.12 }) do
		task.delay(d, function()
			if jetonAnim ~= jeton then return end
			son("Roulette_Tic", 0.26 + k * 0.04, 1.15 + k * 0.22)
		end)
	end
	task.delay(0.18, function()
		if jetonAnim ~= jeton then return end
		-- 2) DROP : flash + bordure or + reflet + pilule « TIER X UNLOCKED! » + confettis + combo sonore dopamine
		U.flash.BackgroundTransparency = 0
		jouer(U.flash, ti(0.4), { BackgroundTransparency = 1 })
		if U.bordTrait then
			U.bordTrait.Color = OR_CLAIR
			jouer(U.bordTrait, ti(0.55), { Color = ENCRE })
		end
		U.eclat.Position = UDim2.new(-0.2, 0, 0.5, 0)
		jouer(U.eclat, ti(0.42), { Position = UDim2.new(1.2, 0, 0.5, 0) })
		textes(e, true)
		U.droite.Text = C.formater(ancienMax) .. " / " .. C.formater(ancienMax) .. " XP"
		U.gaucheEch.Scale = 1.48
		jouer(U.gaucheEch, ti(0.36, Enum.EasingStyle.Back), { Scale = 1 })
		U.pouls.Scale = 1.12
		jouer(U.pouls, ti(0.3, Enum.EasingStyle.Back), { Scale = 1 })
		popPilulePalier(bonus and "MAX TIER BONUS!" or ("TIER " .. e.niv .. " UNLOCKED!"), bonus)
		sauter(jeton, function()
			if bonus then
				popTexte("+" .. C.formater(C.ECO.BONUS_PIECES) .. " COINS", G.MED_X, G.MED_Y - G.D / 2 + 4, OR_CLAIR, 17, 18, 1.1)
			else
				majRecompense(e, true)
			end
		end)
		-- combo sonore dopamine : pop sec + fanfare de palier + scintillement XP
		son("Caisse_Pop", 0.72, 1.16)
		son("Palier", 0.88, 1.04)
		son("Lot_XP", 0.65, 1.18)
	end)
	task.delay(0.32, function()
		if jetonAnim ~= jeton then return end
		-- 2b) queue scintillante façon arcade quand la récompense suivante arrive dans le médaillon
		son("Reclamer", 0.62, 1.14)
		son("achat", 0.36, 1.28)
		U.eclat.Position = UDim2.new(-0.2, 0, 0.5, 0)
		jouer(U.eclat, ti(0.38), { Position = UDim2.new(1.2, 0, 0.5, 0) })
	end)
	task.delay(0.55, function()
		if jetonAnim ~= jeton then return end
		-- 3) la barre repart de zéro vers l'XP du nouveau palier
		U.fantome.BackgroundTransparency = 1
		U.fantome.Size = UDim2.fromScale(0, 1)
		U.plein.Size = UDim2.fromScale(0, 1)
		textes(e, true)
		jouer(U.plein, ti(0.36), { Size = UDim2.fromScale(fraction(e), 1) })
	end)
	task.delay(1.35, function()
		if jetonAnim ~= jeton then return end
		textes(e, false)
		vu = copie(e)
		occupe = false
		jetonAnim = nil
		if aRefaire then
			aRefaire = false
			surLobby()
		end
	end)
end

---------------------------------------------------------------------------
-- PLACE À L'ÉCRAN (repère du HUD du combat)
---------------------------------------------------------------------------
local hudGui, echelleHud, combat = nil, nil, nil
local TACTILE_HUD = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled -- (règle d'ArenaJeu, ligne « local TACTILE »)

-- mise en page du HUD : celle qu'il a choisie (attribut « Tactile » de ArenaHUD s'il le publie), sinon sa règle
local function hudTactile()
	local a = hudGui and hudGui:GetAttribute("Tactile")
	if type(a) == "boolean" then return a end
	return TACTILE_HUD
end
-- le joueur joue au doigt : Roblox affiche alors son bouton de saut (en bas à droite)
local function auDoigt()
	local ok, v = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end)
	if ok then return v end
	return UserInputService.TouchEnabled
end
local function echelleDuHud(vs)
	if echelleHud and echelleHud.Parent then return echelleHud.Scale end
	return require(ReplicatedStorage:WaitForChild("EchelleEcran")).hud(vs) -- (la même que le HUD du combat)
end

-- rectangles { x1, y1, x2, y2 } (unités du HUD, depuis le coin haut gauche de l'écran) des éléments du HUD qui sont
-- sur les CÔTÉS de la barre. Les éléments du milieu (cartes d'armes au téléphone, « Eliminated ») fixent la bande
-- verticale (placer). passager = visible quelques secondes seulement (bouclier d'apparition).
local function obstacles(Wc, Hc, tactile, vs, s)
	local o = {}
	local function ajouter(x1, y1, x2, y2, passager)
		table.insert(o, { x1, y1, x2, y2, passager = passager })
	end
	if tactile then
		-- (2026-12-21) la place des VRAIS boutons ronds (EchelleEcran les pose autour du bouton saut de Roblox)
		for _, b in ipairs(combat and combat:GetChildren() or {}) do
			if b:GetAttribute("BoutonTactile") then
				local p, t = b.AbsolutePosition - hudGui.AbsolutePosition, b.AbsoluteSize
				ajouter(p.X / s, p.Y / s, (p.X + t.X) / s, (p.Y + t.Y) / s)
			end
		end
	else
		ajouter(32, Hc - 70, 332, Hc - 26)               -- vie (chiffre + barre)
		ajouter(346, Hc - 66, 470, Hc - 30, true)        -- bouclier d'apparition (à droite de la vie)
		ajouter(28, Hc - 386, 268, Hc - 86)              -- aides des touches
		ajouter(Wc - 268, Hc - 176, Wc - 28, Hc - 110)   -- munitions
		ajouter(Wc - 290, Hc - 102, Wc - 28, Hc - 20)    -- cartes d'armes
	end
	if auDoigt() then
		-- bouton de saut de Roblox (en pixels, comme le module TouchJump de Roblox le place)
		local x1, y1, x2, y2
		if math.min(vs.X, vs.Y) <= 500 then
			x1, y1, x2, y2 = vs.X - 95, vs.Y - 90, vs.X - 25, vs.Y - 20
		else
			x1, y1, x2, y2 = vs.X - 170, vs.Y - 210, vs.X - 50, vs.Y - 90
		end
		ajouter(x1 / s, y1 / s, x2 / s, y2 / s)
	end
	return o
end

-- marges de la zone sûre en pixels (gauche, droite, bas) ; 0 si pas mesurable
local function margesSures()
	local ok, g, d, b = pcall(function()
		local a, ta = gui.AbsolutePosition, gui.AbsoluteSize
		local c, tc = sonde.AbsolutePosition, sonde.AbsoluteSize
		if ta.X < 1 or tc.X < 1 then return 0, 0, 0 end
		return c.X - a.X, (a.X + ta.X) - (c.X + tc.X), (a.Y + ta.Y) - (c.Y + tc.Y)
	end)
	if not ok then return 0, 0, 0 end
	return math.clamp(g, 0, 200), math.clamp(d, 0, 200), math.clamp(b, 0, 200)
end

local MARGE = 12
local function calculerPlace()
	local cam = workspace.CurrentCamera
	if not cam then return nil end
	local vs = cam.ViewportSize
	if vs.X < 50 or vs.Y < 50 then return nil end
	local s = echelleDuHud(vs)
	local Wc, Hc = vs.X / s, vs.Y / s
	local tactile = hudTactile()
	-- bande verticale. PC : tout en bas, sous les « Eliminated » (bas à Hc - 120). Téléphone : au-dessus des cartes
	-- d'armes (haut à Hc - 82) et sous les « Eliminated » (bas à Hc - 156).
	local bas, plafond
	if tactile then
		bas, plafond = Hc - 88, Hc - 152
	else
		bas, plafond = Hc - 8, Hc - 124
	end
	-- zone sûre : jamais sous la barre d'accueil ni dans une encoche
	local mg, md, mb = margesSures()
	bas = math.min(bas, Hc - mb / s - 4)
	local kMax = math.clamp((bas - plafond) / G.H, 0.5, 1)
	local haut = bas - G.H * kMax -- (le plus haut possible : on garde tous les obstacles qui pourraient toucher)
	local liste = obstacles(Wc, Hc, tactile, vs, s)
	local function essai(avecPassagers)
		local xL, xR = math.max(MARGE, mg / s + 4), math.min(Wc - MARGE, Wc - md / s - 4)
		for _, o in ipairs(liste) do
			if (avecPassagers or not o.passager) and o[2] < bas and o[4] > haut then
				if (o[1] + o[3]) / 2 < Wc / 2 then
					xL = math.max(xL, o[3] + MARGE)
				else
					xR = math.min(xR, o[1] - MARGE)
				end
			end
		end
		return math.min(kMax, (xR - xL) / G.L), xL, xR
	end
	local k, xL, xR = essai(true)
	if k < 0.8 then
		-- toute petite fenêtre : on accepte de passer là où le bouclier d'apparition s'affiche quelques secondes
		local k2, xL2, xR2 = essai(false)
		if k2 > k then k, xL, xR = k2, xL2, xR2 end
	end
	k = math.max(k, 0.55)
	-- le milieu de la barre au milieu de l'écran, décalé seulement s'il le faut
	local gauche = Wc / 2 - G.A * k
	local maxi = xR - G.L * k
	if maxi >= xL then
		gauche = math.clamp(gauche, xL, maxi)
	else
		gauche = (xL + maxi) / 2
	end
	return { s = s, k = k, gauche = gauche, bas = bas }
end

local function placer()
	local p = calculerPlace()
	if not p then return end
	U.echelle.Scale = p.s * p.k
	racine.Position = UDim2.fromOffset(math.floor(p.gauche * p.s + 0.5), math.floor(p.bas * p.s + 0.5))
end

---------------------------------------------------------------------------
-- VISIBILITÉ
---------------------------------------------------------------------------
local scoresTenus = false
local cleScores = "Tab"

local function combatVisible()
	if combat and combat.Parent then return combat.Visible end
	-- secours (HUD du combat introuvable) : vivant ?
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end
local function testForce()
	return RunService:IsStudio() and joueur:GetAttribute("BarrePasseTest") == true
end

local function majVisible()
	local enMatch = joueur:GetAttribute("EnArene") == true and ReplicatedStorage:GetAttribute("Etat") == "Match"
		and combatVisible() and joueur:GetAttribute("UIOuverte") ~= true and not scoresTenus
	local voulu = etat ~= nil and (enMatch or testForce())
	if voulu == visible then return end
	visible = voulu
	if voulu then
		placer()
		poser(etat)
		U.apparition.Scale = 0.88
		TweenService:Create(U.apparition, ti(0.22, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		racine.Visible = true
	else
		racine.Visible = false
		annulerTweens()
		jetonAnim = nil
		occupe = false
		aRefaire = false
		vu = nil
	end
end

-- l'attribut « Lobby » a changé : animer ce qui a bougé (seulement si la barre est affichée)
surLobby = function()
	local e = lireEtat()
	etat = e
	if not e or not visible then
		majVisible()
		return
	end
	if occupe then
		aRefaire = true
		return
	end
	if not vu then
		poser(e)
		return
	end
	if e.prem ~= vu.prem then
		vu.prem = e.prem
		majRecompense(e, false)
	end
	if e.niv > vu.niv then
		feter(e, xpTotal(e) - xpTotal(vu), false)
	elseif e.niv == vu.niv and e.niv >= MAX and e.xp < vu.xp then
		feter(e, e.xp + C.ECO.XP_BONUS - vu.xp, true) -- barre de bonus pleine (des pièces), elle repart
	elseif e.niv == vu.niv and e.xp > vu.xp then
		gagner(e, e.xp - vu.xp)
	elseif e.niv ~= vu.niv or e.xp ~= vu.xp or e.xpMax ~= vu.xpMax then
		poser(e) -- recul (test, remise à zéro) : sans animation
	end
end

---------------------------------------------------------------------------
-- TABLEAU DES SCORES (touche tenue, comme ArenaJeu : réglage touches.Scores, « Tab » par défaut)
---------------------------------------------------------------------------
local function lireCle()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) ~= "string" or brut == "" then return end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if ok and type(t) == "table" and type(t.touches) == "table" and type(t.touches.Scores) == "string" then
		cleScores = t.touches.Scores
	end
end
local function correspond(input, b)
	if type(b) ~= "string" then return false end
	if input.UserInputType == Enum.UserInputType.Keyboard then return input.KeyCode.Name == b end
	return input.UserInputType.Name == b
end
-- true / false, ou nil si on ne sait pas lire cette touche (on se fie alors aux événements)
local function toucheTenue(b)
	if type(b) ~= "string" then return nil end
	local ok, v
	if string.sub(b, 1, 11) == "MouseButton" then
		ok, v = pcall(function() return UserInputService:IsMouseButtonPressed(Enum.UserInputType[b]) end)
	else
		ok, v = pcall(function() return UserInputService:IsKeyDown(Enum.KeyCode[b]) end)
	end
	if ok then return v == true end
	return nil
end

---------------------------------------------------------------------------
-- BRANCHEMENTS
---------------------------------------------------------------------------
lireCle()
etat = lireEtat()
local pgui = joueur:WaitForChild("PlayerGui")
sonde.Parent = pgui
gui.Parent = pgui

joueur:GetAttributeChangedSignal("Lobby"):Connect(surLobby)
joueur:GetAttributeChangedSignal("EnArene"):Connect(function()
	scoresTenus = false
	majVisible()
end)
joueur:GetAttributeChangedSignal("UIOuverte"):Connect(majVisible)
joueur:GetAttributeChangedSignal("BarrePasseTest"):Connect(majVisible)
joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(lireCle)
ReplicatedStorage:GetAttributeChangedSignal("Etat"):Connect(function()
	scoresTenus = false
	majVisible()
end)

UserInputService.InputBegan:Connect(function(input, gpe)
	if not gpe and correspond(input, cleScores) then
		scoresTenus = true
		majVisible()
	end
end)
UserInputService.InputEnded:Connect(function(input)
	if scoresTenus and correspond(input, cleScores) then
		scoresTenus = false
		majVisible()
	end
end)
UserInputService.WindowFocusReleased:Connect(function()
	if scoresTenus then
		scoresTenus = false
		majVisible()
	end
end)

-- taille de l'écran, échelle du HUD, façon de jouer (doigt / clavier) : on recalcule la place
local connCam = nil
local function brancherCam(cam)
	if connCam then connCam:Disconnect() connCam = nil end
	if not cam then return end
	connCam = cam:GetPropertyChangedSignal("ViewportSize"):Connect(placer)
	placer()
end
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() brancherCam(workspace.CurrentCamera) end)
brancherCam(workspace.CurrentCamera)
pcall(function()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(placer)
end)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(placer)
sonde:GetPropertyChangedSignal("AbsoluteSize"):Connect(placer)
sonde:GetPropertyChangedSignal("AbsolutePosition"):Connect(placer)

-- le HUD du combat (ArenaHUD) : son UIScale, son cadre « Combat » (caché quand on est mort)
task.spawn(function()
	local pg = joueur:WaitForChild("PlayerGui")
	local hud = pg:WaitForChild("ArenaHUD", 60)
	if not hud then
		warn("[BARRE PASSE] ArenaHUD introuvable : visibilité de secours (vivant / mort)")
		return
	end
	hudGui = hud
	hud:GetAttributeChangedSignal("Tactile"):Connect(placer)
	local e = hud:WaitForChild("UIScale", 10)
	if e and e:IsA("UIScale") then
		echelleHud = e
		e:GetPropertyChangedSignal("Scale"):Connect(placer)
	end
	local c = hud:WaitForChild("Combat", 30)
	if c and c:IsA("GuiObject") then
		combat = c
		c:GetPropertyChangedSignal("Visible"):Connect(majVisible)
		for _, b in ipairs(c:GetChildren()) do -- (un bouton tactile a bougé : on recalcule)
			if b:GetAttribute("BoutonTactile") then b:GetPropertyChangedSignal("Position"):Connect(function() task.defer(placer) end) end
		end
	end
	placer()
	majVisible()
end)

-- filet de sécurité (2 fois par seconde) : une touche relâchée hors de la fenêtre, un événement manqué
task.spawn(function()
	while true do
		task.wait(0.5)
		if scoresTenus and toucheTenue(cleScores) == false then scoresTenus = false end
		majVisible()
		if visible and not occupe then
			local cur = lireEtat()
			if cur and vu and (cur.niv ~= vu.niv or cur.xp ~= vu.xp or cur.xpMax ~= vu.xpMax) then
				surLobby()
			end
		end
	end
end)

placer()
majVisible()
