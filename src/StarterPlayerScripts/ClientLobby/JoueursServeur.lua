--[[
	SIX SHOTS — LOBBY : TABLEAU DES JOUEURS DU SERVEUR (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23
	Demande du user, d'après sa capture d'Arène des revolvers : en haut à droite du lobby, tous les joueurs du serveur, du plus haut
	palier au plus bas. Une ligne = pseudo, icône de l'appareil (ordinateur, téléphone, manette), les titres qu'il PORTE (OWNER, VIP...)
	et étoile du palier du passe, dont la couleur change par tranche ; la sienne est surlignée. TAB (la touche « Scores » des réglages)
	l'ouvre et le ferme, comme la croix rouge et la petite pilule. Un clic sur un joueur ouvre son profil (Echanges.ouvrirProfil).
	- (2026-12-23, décision du user) les BOTS y sont aussi, avec un palier et un appareil au hasard (LobbyCommun.palierBot : toujours
	  les mêmes pour un même bot, et les mêmes que dans son profil), jamais de titre.
	- Attributs lus : « Niveau » = le palier (ArenaServer), « Appareil » (Economie, action Appareil envoyée par chaque client, ici),
	  « Titre » / « VIP » / « TitresCaches » (LobbyCommun.titresMontres), et « BotsServeur » de ReplicatedStorage (PartieAuto).
	- Caché en match, et quand un menu est ouvert.
	Icônes : images_ui/serveur/icones_serveur.py.
]]

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local M = {}
local joueur = Players.LocalPlayer
local ctx, S, C
local U = {}

local IMAGES = {
	etoile = "rbxassetid://93913480889364", joueurs = "rbxassetid://77325949827519",
	pc = "rbxassetid://108164288663884", tel = "rbxassetid://120868689060400", manette = "rbxassetid://104937740671318",
}
-- couleur de l'étoile : { à partir du palier, couleur }
local TRANCHES = {
	{ 50, Color3.fromRGB(255, 70, 90) }, { 40, Color3.fromRGB(255, 176, 34) }, { 30, Color3.fromRGB(168, 88, 255) },
	{ 20, Color3.fromRGB(52, 140, 255) }, { 10, Color3.fromRGB(74, 200, 80) }, { 0, Color3.fromRGB(128, 136, 154) },
}
local PC = { l = 376, ligne = 34, max = 9, nom = 18, titre = 17, etoile = 32, icone = 18, croix = 26, plaque = 22 }
local TEL = { l = 316, ligne = 28, max = 5, nom = 15, titre = 14, etoile = 27, icone = 15, croix = 32, plaque = 19 }
local lignes = {} -- [Player, ou pseudo d'un bot] = { cadre, gauche, lim, icone, etoile, niveau, plaques, titres, conns }
local ouvert = true
-- écrans qui prennent toute la place (attributs locaux) : le tableau s'efface
local ECRANS = { "UIOuverte", "VitrineOuverte", "OuvertureCaisse", "ChoixDepartOuvert", "ReglagesLobby" }

local function couleurNiveau(n)
	for _, t in ipairs(TRANCHES) do
		if n >= t[1] then return t[2] end
	end
	return TRANCHES[#TRANCHES][2]
end
-- pl = un Player, ou le pseudo d'un bot
local function estBot(pl) return type(pl) == "string" end
local function nomDe(pl) return estBot(pl) and pl or pl.DisplayName end
local function niveauDe(pl) return estBot(pl) and C.palierBot(pl) or math.max(1, math.floor(tonumber(pl:GetAttribute("Niveau")) or 1)) end

-- ordre et hauteur : du plus haut palier au plus bas, puis par pseudo
local function ranger()
	local l = {}
	for pl in pairs(lignes) do table.insert(l, pl) end
	table.sort(l, function(a, b)
		local na, nb = niveauDe(a), niveauDe(b)
		if na ~= nb then return na > nb end
		return string.lower(nomDe(a)) < string.lower(nomDe(b))
	end)
	for i, pl in ipairs(l) do lignes[pl].cadre.LayoutOrder = i end
	local T = U.T
	local n = #l
	-- trop de monde pour tout montrer : la liste défile, mais TA ligne reste toujours visible, tout en bas
	local deborde, moi = n > T.max, lignes[joueur]
	if moi then moi.cadre.Parent = deborde and U.moi or U.liste end
	U.moi.Visible = deborde and moi ~= nil
	U.liste.Size = UDim2.new(1, 0, 0, math.min(n, deborde and T.max - 1 or T.max) * (T.ligne + 3))
	U.nombre.Text = tostring(n)
end

-- les titres qu'il porte (vraies petites plaques, TitreVIP.plaque) ; le pseudo prend la place qui reste
local function majTitres(pl)
	local li, T = lignes[pl], U.T
	local montres = estBot(pl) and {} or C.titresMontres(pl)
	local cle = table.concat(montres, ",")
	if li.titres == cle then return end
	li.titres = cle
	for _, p in ipairs(li.plaques) do p:Destroy() end
	li.plaques = {}
	local large = 0
	local TV = ctx.modules.TitreVIP
	for i, id in ipairs(TV and TV.plaque and montres or {}) do
		local p = TV.plaque(li.gauche, id, T.plaque, { LayoutOrder = 2 + i })
		if p then
			table.insert(li.plaques, p)
			large += p.Size.X.Offset + 5
		end
	end
	li.lim.MaxSize = Vector2.new(math.max(50, T.l - T.etoile - T.icone - 48 - large), math.huge)
end

local function majLigne(pl)
	local li = lignes[pl]
	if not li then return end
	majTitres(pl)
	local n = niveauDe(pl)
	li.niveau.Text = tostring(n)
	li.etoile.ImageColor3 = couleurNiveau(n)
	local ap = estBot(pl) and C.appareilBot(pl) or (not estBot(pl) and pl:GetAttribute("Appareil"))
	li.icone.Image = IMAGES[ap] or ""
	li.icone.Visible = IMAGES[ap] ~= nil
end

local function ajouter(pl)
	if lignes[pl] then return end
	local T, moi = U.T, pl == joueur
	local b = Instance.new("TextButton")
	b.Name = "Joueur"
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.Size = UDim2.new(1, 0, 0, T.ligne)
	b.BackgroundColor3 = Color3.new(1, 1, 1)
	b.BackgroundTransparency = moi and 0.8 or 1
	S.arrondi(b, 8)
	local gauche = S.cadre(b, { Name = "Gauche", Position = UDim2.fromOffset(10, 0), Size = UDim2.new(1, -(T.etoile + 24), 1, 0), BackgroundTransparency = 1 })
	local l = S.liste(gauche, 5, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local nom = S.texte(gauche, { Name = "Pseudo", LayoutOrder = 1, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = nomDe(pl), TextSize = T.nom,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local lim = Instance.new("UISizeConstraint")
	lim.Parent = nom
	nom.AutoLocalize = false
	nom:SetAttribute("SansTraduction", true)
	S.contourTexte(nom, 1.4, S.ENCRE, 0.1)
	local icone = S.image(gauche, { Name = "Appareil", LayoutOrder = 2, Size = UDim2.fromOffset(T.icone, T.icone), ImageTransparency = 0.1 })
	local etoile = S.image(b, { Name = "Etoile", Image = IMAGES.etoile, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0.5, 0), Size = UDim2.fromOffset(T.etoile, T.etoile) })
	local niveau = S.texte(etoile, { Name = "Niveau", Position = UDim2.fromScale(0, 0.04), Size = UDim2.fromScale(1, 1), Text = "", TextSize = T.nom - 3 })
	niveau.AutoLocalize = false
	S.contourTexte(niveau, 1.4, S.ENCRE, 0.1)
	local li = { cadre = b, gauche = gauche, lim = lim, icone = icone, etoile = etoile, niveau = niveau, plaques = {}, conns = {} }
	lignes[pl] = li
	if not estBot(pl) then
		table.insert(li.conns, pl:GetAttributeChangedSignal("Niveau"):Connect(function() majLigne(pl) ranger() end))
		for _, a in ipairs({ "Appareil", "Titre", "VIP", "TitresCaches" }) do
			table.insert(li.conns, pl:GetAttributeChangedSignal(a):Connect(function() majLigne(pl) end))
		end
	end
	if not moi then
		b.MouseEnter:Connect(function() b.BackgroundTransparency = 0.9 end)
		b.MouseLeave:Connect(function() b.BackgroundTransparency = 1 end)
		b.Activated:Connect(function()
			local Ech = ctx.modules.Echanges
			if Ech and Ech.ouvrirProfil then Ech.ouvrirProfil(pl) end
		end)
	end
	majLigne(pl)
	b.Parent = U.liste
end
local function retirer(pl)
	local li = lignes[pl]
	if not li then return end
	lignes[pl] = nil
	for _, c in ipairs(li.conns) do c:Disconnect() end
	li.cadre:Destroy()
	ranger()
end

-- les bots du serveur (la liste change quand un vrai joueur arrive ou part)
local function majBots()
	local voulus = {}
	for _, nom in ipairs(C.botsServeur()) do voulus[nom] = true end
	local partis = {}
	for pl in pairs(lignes) do
		if estBot(pl) and not voulus[pl] then table.insert(partis, pl) end
	end
	for _, nom in ipairs(partis) do retirer(nom) end
	for nom in pairs(voulus) do ajouter(nom) end
	ranger()
end

local function montrer()
	local voir = ctx.dansLobby()
	for _, a in ipairs(ECRANS) do voir = voir and joueur:GetAttribute(a) ~= true end
	U.cadre.Visible = voir and ouvert
	U.pilule.Visible = voir and not ouvert
	if U.entrees then U.entrees.Enabled = voir end
	-- bas du tableau en pixels (attribut local) : ArenaJeu met la liste des kills du match en cours juste dessous
	local o = voir and (ouvert and U.cadre or U.pilule) or nil
	joueur:SetAttribute("BasTableau", o and math.ceil(o.AbsolutePosition.Y - ctx.gui.AbsolutePosition.Y + o.AbsoluteSize.Y) or nil)
end

local function basculer(oui)
	ouvert = oui
	montrer()
end

-- (2026-12-23, demande du user) TAB ouvre / ferme le tableau, au lobby seulement (en match, la même touche montre les scores du
-- match, ArenaJeu). La touche est celle de « Scores » dans les réglages (attribut local ReglagesActifs) ; un bouton de souris y est
-- ignoré (il fermerait le tableau à chaque clic dans le lobby) : TAB.
local function toucheScores()
	local ok, t = pcall(function() return HttpService:JSONDecode(joueur:GetAttribute("ReglagesActifs") or "{}") end)
	local nom = ok and type(t) == "table" and type(t.touches) == "table" and t.touches.Scores
	local ok2, kc = pcall(function() return Enum.KeyCode[nom] end)
	return ok2 and kc or Enum.KeyCode.Tab
end
local function majTouche()
	local kc = toucheScores()
	U.liaison.KeyCode = kc
	local clavier = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	for _, c in ipairs(U.touches) do
		c.texte.Text = string.upper(kc.Name)
		c.cadre.Visible = clavier
	end
	U.pilule.Size = UDim2.fromOffset(U.T.croix + 28 + (clavier and 44 or 0), U.T.croix + 14)
end
local function brancherTouche()
	local cx = Instance.new("InputContext")
	cx.Name = "TableauLobby"
	cx.Enabled = false
	local a = Instance.new("InputAction")
	a.Name = "Tableau"
	a.Type = Enum.InputActionType.Bool
	a.Parent = cx
	U.liaison = Instance.new("InputBinding")
	U.liaison.Name = "Clavier"
	U.liaison.Parent = a
	a.Pressed:Connect(function()
		if not UserInputService:GetFocusedTextBox() then basculer(not ouvert) end -- (pas pendant qu'il écrit)
	end)
	U.entrees = cx
	majTouche()
	cx.Parent = ReplicatedStorage
	joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(majTouche)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(majTouche)
end
-- le dessin de la touche, comme les aides du match : fond blanc, lettres noires
local function dessinTouche(parent, props)
	local c = S.cadre(parent, props)
	c.BackgroundColor3 = Color3.fromRGB(244, 246, 252)
	c:SetAttribute("SansTraduction", true)
	S.arrondi(c, 5)
	local t = S.texte(c, { Position = UDim2.fromOffset(3, 0), Size = UDim2.new(1, -6, 1, 0), Text = "TAB", TextScaled = true, TextColor3 = Color3.fromRGB(20, 24, 36), ZIndex = (props.ZIndex or 1) + 1 })
	t.AutoLocalize = false
	local m = Instance.new("UITextSizeConstraint")
	m.MaxTextSize = 13
	m.Parent = t
	table.insert(U.touches, { cadre = c, texte = t })
end

local function construire()
	local T = U.T
	local f = S.cadre(ctx.gui, { Name = "JoueursServeur", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 12), Size = UDim2.fromOffset(T.l, 0), AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundColor3 = Color3.fromRGB(14, 16, 24), BackgroundTransparency = 0.28, ZIndex = 5 })
	U.cadre = f
	S.arrondi(f, 14)
	S.marge(f, 6, 6, 6, 6)
	local lf = S.liste(f, 4)
	lf.SortOrder = Enum.SortOrder.LayoutOrder
	local tete = S.cadre(f, { Name = "Tete", LayoutOrder = 1, Size = UDim2.new(1, 0, 0, T.croix + 2), BackgroundTransparency = 1 })
	local croix = S.boutonRond(tete, "X", S.THEME.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 2, 0.5, 0), Size = UDim2.fromOffset(T.croix, T.croix), TextSize = 14 })
	-- toute la barre du haut le ferme aussi : la croix seule est trop petite pour un doigt
	local barre = Instance.new("TextButton")
	barre.Name = "FermerBarre"
	barre.Text = ""
	barre.AutoButtonColor = false
	barre.BackgroundTransparency = 1
	barre.Position, barre.Size = UDim2.fromOffset(-6, -6), UDim2.new(1, 12, 1, 10)
	barre.ZIndex = 0
	barre.Parent = tete
	for _, b in ipairs({ croix, barre }) do
		b.Activated:Connect(function() basculer(false) end)
	end
	local g = S.cadre(tete, { Position = UDim2.fromOffset(T.croix + 12, 0), Size = UDim2.new(0.5, 0, 1, 0), BackgroundTransparency = 1 })
	local lg = S.liste(g, 7, true)
	lg.VerticalAlignment = Enum.VerticalAlignment.Center
	local t1 = S.texte(g, { LayoutOrder = 1, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "SERVER", TextSize = T.titre })
	U.nombre = S.texte(g, { LayoutOrder = 2, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "1", TextSize = T.titre, TextColor3 = S.THEME.gris })
	dessinTouche(g, { LayoutOrder = 3, Size = UDim2.fromOffset(38, 20) })
	local t2 = S.texte(tete, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 0), Size = UDim2.new(0.4, 0, 1, 0), Text = "TIER", TextSize = T.titre,
		TextXAlignment = Enum.TextXAlignment.Right })
	for _, t in ipairs({ t1, t2, U.nombre }) do S.contourTexte(t, 1.4, S.ENCRE, 0.1) end
	U.liste = S.defilante(f, { Name = "Liste", LayoutOrder = 2, Size = UDim2.new(1, 0, 0, T.ligne) })
	S.liste(U.liste, 3).SortOrder = Enum.SortOrder.LayoutOrder
	U.moi = S.cadre(f, { Name = "Moi", LayoutOrder = 3, Size = UDim2.new(1, 0, 0, T.ligne), BackgroundTransparency = 1, Visible = false })
	-- fermé : une petite pilule pour le rouvrir
	local p = S.bouton(ctx.gui, { Name = "JoueursServeurFerme", Text = "", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 12), Size = UDim2.fromOffset(T.croix + 28, T.croix + 14),
		BackgroundColor3 = Color3.fromRGB(14, 16, 24), BackgroundTransparency = 0.28, Visible = false, ZIndex = 5 })
	U.pilule = p
	S.arrondi(p, 14)
	S.image(p, { Image = IMAGES.joueurs, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(T.croix, T.croix), ZIndex = 6 })
	dessinTouche(p, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 12, 0.5, 0), Size = UDim2.fromOffset(38, 20), ZIndex = 6 })
	p.Activated:Connect(function() basculer(true) end)
end

-- sur quoi il joue : dit au serveur au début, puis à chaque changement (manette branchée...)
local function suivreAppareil()
	local dernier, attente = nil, false
	local function envoyer()
		if attente then return end
		attente = true
		task.delay(1, function()
			attente = false
			local e = UserInputService.PreferredInput
			local g = (e == Enum.PreferredInput.Touch and "tel") or (e == Enum.PreferredInput.Gamepad and "manette") or "pc"
			if g == dernier then return end
			if ctx.Et.action("Appareil", g) then dernier = g else task.delay(3, envoyer) end -- (profil pas encore chargé : on redemande)
		end)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(envoyer)
	envoyer()
end

function M.init(contexte)
	ctx = contexte
	S, C = ctx.S, ctx.C
	U.T = S.Ecran.telephone() and TEL or PC
	U.touches = {}
	construire()
	brancherTouche()
	for _, pl in ipairs(Players:GetPlayers()) do ajouter(pl) end
	majBots()
	ReplicatedStorage:GetAttributeChangedSignal("BotsServeur"):Connect(majBots)
	Players.PlayerAdded:Connect(function(pl) ajouter(pl) ranger() end)
	Players.PlayerRemoving:Connect(retirer)
	for _, a in ipairs(ECRANS) do joueur:GetAttributeChangedSignal(a):Connect(montrer) end
	U.cadre:GetPropertyChangedSignal("AbsoluteSize"):Connect(montrer)
	ctx.surMode(montrer)
	suivreAppareil()
end

return M
