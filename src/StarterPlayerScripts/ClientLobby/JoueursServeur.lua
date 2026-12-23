--[[
	SIX SHOTS — LOBBY : TABLEAU DES JOUEURS DU SERVEUR (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23
	Demande du user, d'après sa capture d'Arène des revolvers : en haut à droite du lobby, tous les joueurs du serveur, du plus haut
	niveau au plus bas. Une ligne = pseudo, icône de l'appareil (ordinateur, téléphone, manette) et étoile du niveau (le palier du
	passe) dont la couleur change par tranche ; la sienne est surlignée. La croix rouge le ferme, la petite pilule le rouvre.
	Un clic sur un joueur ouvre son profil (Echanges.ouvrirProfil).
	- VRAIS joueurs seulement : les bots du lobby n'ont ni niveau ni appareil, rien n'est inventé pour eux.
	- Attributs lus : « Niveau » (ArenaServer) et « Appareil » (Economie, action Appareil envoyée par chaque client, ici).
	- Caché en match, et quand un menu est ouvert.
	Icônes : images_ui/serveur/icones_serveur.py.
]]

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local M = {}
local joueur = Players.LocalPlayer
local ctx, S
local U = {}

local IMAGES = {
	etoile = "rbxassetid://93913480889364", joueurs = "rbxassetid://77325949827519",
	pc = "rbxassetid://108164288663884", tel = "rbxassetid://120868689060400", manette = "rbxassetid://104937740671318",
}
-- couleur de l'étoile : { à partir du niveau, couleur }
local TRANCHES = {
	{ 50, Color3.fromRGB(255, 70, 90) }, { 40, Color3.fromRGB(255, 176, 34) }, { 30, Color3.fromRGB(168, 88, 255) },
	{ 20, Color3.fromRGB(52, 140, 255) }, { 10, Color3.fromRGB(74, 200, 80) }, { 0, Color3.fromRGB(128, 136, 154) },
}
local PC = { l = 268, ligne = 34, max = 9, nom = 18, titre = 17, etoile = 32, icone = 18, croix = 26 }
local TEL = { l = 226, ligne = 28, max = 5, nom = 15, titre = 14, etoile = 27, icone = 15, croix = 32 }
local lignes = {} -- [Player] = { cadre, nom, icone, etoile, niveau, conns }
local ouvert = true
-- écrans qui prennent toute la place (attributs locaux) : le tableau s'efface
local ECRANS = { "UIOuverte", "VitrineOuverte", "OuvertureCaisse", "ChoixDepartOuvert", "ReglagesLobby" }

local function couleurNiveau(n)
	for _, t in ipairs(TRANCHES) do
		if n >= t[1] then return t[2] end
	end
	return TRANCHES[#TRANCHES][2]
end
local function niveauDe(pl) return math.max(1, math.floor(tonumber(pl:GetAttribute("Niveau")) or 1)) end

-- ordre et hauteur : du plus haut niveau au plus bas, puis par pseudo
local function ranger()
	local l = {}
	for pl in pairs(lignes) do table.insert(l, pl) end
	table.sort(l, function(a, b)
		local na, nb = niveauDe(a), niveauDe(b)
		if na ~= nb then return na > nb end
		return string.lower(a.DisplayName) < string.lower(b.DisplayName)
	end)
	for i, pl in ipairs(l) do lignes[pl].cadre.LayoutOrder = i end
	local T = U.T
	local n = #l
	U.liste.Size = UDim2.new(1, 0, 0, math.min(n, T.max) * (T.ligne + 3))
	U.nombre.Text = tostring(n)
end

local function majLigne(pl)
	local li = lignes[pl]
	if not li then return end
	local n = niveauDe(pl)
	li.niveau.Text = tostring(n)
	li.etoile.ImageColor3 = couleurNiveau(n)
	local ap = pl:GetAttribute("Appareil")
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
	local l = S.liste(gauche, 7, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local nom = S.texte(gauche, { Name = "Pseudo", LayoutOrder = 1, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = pl.DisplayName, TextSize = T.nom,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(T.l - T.etoile - T.icone - 52, math.huge)
	lim.Parent = nom
	nom.AutoLocalize = false
	nom:SetAttribute("SansTraduction", true)
	S.contourTexte(nom, 1.4, S.ENCRE, 0.1)
	local icone = S.image(gauche, { Name = "Appareil", LayoutOrder = 2, Size = UDim2.fromOffset(T.icone, T.icone), ImageTransparency = 0.1 })
	local etoile = S.image(b, { Name = "Etoile", Image = IMAGES.etoile, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0.5, 0), Size = UDim2.fromOffset(T.etoile, T.etoile) })
	local niveau = S.texte(etoile, { Name = "Niveau", Position = UDim2.fromScale(0, 0.04), Size = UDim2.fromScale(1, 1), Text = "", TextSize = T.nom - 3 })
	niveau.AutoLocalize = false
	S.contourTexte(niveau, 1.4, S.ENCRE, 0.1)
	local li = { cadre = b, nom = nom, icone = icone, etoile = etoile, niveau = niveau, conns = {} }
	lignes[pl] = li
	table.insert(li.conns, pl:GetAttributeChangedSignal("Niveau"):Connect(function() majLigne(pl) ranger() end))
	table.insert(li.conns, pl:GetAttributeChangedSignal("Appareil"):Connect(function() majLigne(pl) end))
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

local function montrer()
	local voir = ctx.dansLobby()
	for _, a in ipairs(ECRANS) do voir = voir and joueur:GetAttribute(a) ~= true end
	U.cadre.Visible = voir and ouvert
	U.pilule.Visible = voir and not ouvert
	-- bas du tableau en pixels (attribut local) : ArenaJeu met la liste des kills du match en cours juste dessous
	local o = voir and (ouvert and U.cadre or U.pilule) or nil
	joueur:SetAttribute("BasTableau", o and math.ceil(o.AbsolutePosition.Y - ctx.gui.AbsolutePosition.Y + o.AbsoluteSize.Y) or nil)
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
		b.Activated:Connect(function()
			ouvert = false
			montrer()
		end)
	end
	local g = S.cadre(tete, { Position = UDim2.fromOffset(T.croix + 12, 0), Size = UDim2.new(0.5, 0, 1, 0), BackgroundTransparency = 1 })
	local lg = S.liste(g, 7, true)
	lg.VerticalAlignment = Enum.VerticalAlignment.Center
	local t1 = S.texte(g, { LayoutOrder = 1, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "SERVER", TextSize = T.titre })
	U.nombre = S.texte(g, { LayoutOrder = 2, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "1", TextSize = T.titre, TextColor3 = S.THEME.gris })
	local t2 = S.texte(tete, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 0), Size = UDim2.new(0.4, 0, 1, 0), Text = "LEVEL", TextSize = T.titre,
		TextXAlignment = Enum.TextXAlignment.Right })
	for _, t in ipairs({ t1, t2, U.nombre }) do S.contourTexte(t, 1.4, S.ENCRE, 0.1) end
	U.liste = S.defilante(f, { Name = "Liste", LayoutOrder = 2, Size = UDim2.new(1, 0, 0, T.ligne) })
	S.liste(U.liste, 3).SortOrder = Enum.SortOrder.LayoutOrder
	-- fermé : une petite pilule pour le rouvrir
	local p = S.bouton(ctx.gui, { Name = "JoueursServeurFerme", Text = "", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 12), Size = UDim2.fromOffset(T.croix + 28, T.croix + 14),
		BackgroundColor3 = Color3.fromRGB(14, 16, 24), BackgroundTransparency = 0.28, Visible = false, ZIndex = 5 })
	U.pilule = p
	S.arrondi(p, 14)
	S.image(p, { Image = IMAGES.joueurs, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(T.croix, T.croix), ZIndex = 6 })
	p.Activated:Connect(function()
		ouvert = true
		montrer()
	end)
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
	S = ctx.S
	U.T = S.Ecran.telephone() and TEL or PC
	construire()
	for _, pl in ipairs(Players:GetPlayers()) do ajouter(pl) end
	ranger()
	Players.PlayerAdded:Connect(function(pl) ajouter(pl) ranger() end)
	Players.PlayerRemoving:Connect(retirer)
	for _, a in ipairs(ECRANS) do joueur:GetAttributeChangedSignal(a):Connect(montrer) end
	U.cadre:GetPropertyChangedSignal("AbsoluteSize"):Connect(montrer)
	ctx.surMode(montrer)
	suivreAppareil()
end

return M
