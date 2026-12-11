--[[
	SIX SHOTS — LOBBY : INVENTAIRE (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY (E1)
	Panneau « inventaire » (INVENTORY), remplace l'ancien LOADOUT :
	  - onglets SHERIFF / KNIFE / CRATES (CRATES = caisses gagnées pas encore ouvertes -> panneau « caisses ») ;
	  - à gauche, la grande vue de l'arme choisie qui tourne doucement (on la fait tourner au doigt / à la souris),
	    son nom, sa rareté, sa marque d'exemplaire (HOLLYQUILL), et le gros bouton EQUIP / EQUIPPED (ou « où l'avoir ») ;
	  - à droite, la grille des cartes : l'arme équipée, puis les possédées (de la plus rare à la plus commune), puis
	    les autres en grisé avec « HOW TO GET » (caisses qui la contiennent, palier du passe, Christmas Crate, Starter
	    Pack). Les objets pas installés (Et.global.manquants) sont cachés ;
	  - en haut, « YOUR LOADOUT » : le Sheriff et le couteau équipés (clic = aller à son onglet).
	Le serveur décide de tout (action Equiper) : ce panneau n'affiche que Et.etat. Contrat : docs/lobby/CONTRAT_UI.md.
	Arguments d'ouverture (facultatifs) : ctx.ouvrir("inventaire", { onglet = "sheriff" | "couteau" | "caisses",
	id = "<id d'objet à montrer>" }).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local M = {}

local C, S, Et, P, ctx
local U = {}                                  -- éléments d'interface
local cartes = { sheriff = {}, couteau = {} } -- [genre][id] = carte de la grille (créées une seule fois)
local IDS = { sheriff = {}, couteau = {} }    -- ids montrables par onglet (dans l'ordre du catalogue)
local onglet = "sheriff"
local selection = {}                          -- [genre] = id choisi dans cet onglet
local construit = false
local occupe = false                          -- une action EQUIP est en cours
local tourne = { angle = 25, glisse = false, x = 0, conn = nil, etat = nil, cle = nil } -- rotation de la grande vue
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)

local selectionner, changerOnglet, majTout -- (déclarées plus bas)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function hBouton() return S.tactile() and 48 or 40 end

local function tailleMax(t, max, min)
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = min or 8
	c.Parent = t
	return t
end

local function rond(o)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = o
	return o
end

-- « STARTER CRATE » -> « Starter Crate »
local function joli(s)
	s = string.lower(tostring(s or ""))
	return (string.gsub(s, "(%a)(%w*)", function(a, b) return string.upper(a) .. b end))
end

-- repeint une barre de rareté (enlève l'ancien dégradé LIMITED s'il y en avait un)
local function peindre(objet, rarete)
	for _, ch in ipairs(objet:GetChildren()) do
		if ch:IsA("UIGradient") then ch:Destroy() end
	end
	S.peindreRarete(objet, rarete)
end

local function skinDepart()
	return ReplicatedStorage:GetAttribute("SkinDepart") or "Service"
end

local function genreModele(genre) return genre == "couteau" and "Knife" or "Sheriff" end

local function estClassic(genre, id) return genre == "couteau" and id == C.COUTEAU_CLASSIC end

local function nomObjet(genre, id)
	if genre == "couteau" then return C.nomCouteau(id) end
	local o = C.OBJET[id]
	return o and o.nom or tostring(id)
end

local function rareteDe(genre, id)
	if estClassic(genre, id) then return "STANDARD" end
	local o = C.OBJET[id]
	return o and o.rarete or "STANDARD"
end

local function equipe(genre)
	if genre == "couteau" then
		return type(Et.etat.eqK) == "string" and Et.etat.eqK or C.COUTEAU_CLASSIC
	end
	return type(Et.etat.eqS) == "string" and Et.etat.eqS or skinDepart()
end

-- possédé pour de vrai (le mode testeur ne compte pas)
local function possede(genre, id)
	if estClassic(genre, id) then return true end
	return Et.possede(id)
end

local function dansListeCouteaux(id)
	local l = Et.etat.couteaux
	if type(l) ~= "table" then return false end
	for _, x in ipairs(l) do
		if x == id then return true end
	end
	return false
end

-- peut-il l'équiper ? (possédé, mode testeur, ou couteau donné par le serveur dans « couteaux »)
local function equipable(genre, id)
	if possede(genre, id) or Et.etat.tout == true then return true end
	return genre == "couteau" and dansListeCouteaux(id)
end

-- marque d'un exemplaire numéroté possédé (HOLLYQUILL : « CHRISTMAS 2026  #37 / 100 ») ou nil
local function marque(id)
	local o = C.OBJET[id]
	if not o or not o.limite or not Et.possede(id) then return nil end
	local num = Et.exemplaire(o.limite)
	if not num then return nil end
	return C.texteExemplaire(num)
end

---------------------------------------------------------------------------
-- D'OÙ VIENT UN OBJET (« HOW TO GET »)
---------------------------------------------------------------------------
-- palier du passe qui donne cet objet : n, piste ("F" gratuit / "P" premium), ou nil
local function chercherPasse(id)
	local function contient(r)
		if type(r) ~= "table" then return false end
		if r.t == "objet" and r.id == id then return true end
		if r.t == "lot" then
			for _, x in ipairs(r.liste or {}) do
				if contient(x) then return true end
			end
		end
		return false
	end
	for n, r in ipairs(C.PASSE.GRATUIT) do
		if contient(r) then return n, "F" end
	end
	for n, r in ipairs(C.PASSE.PREMIUM) do
		if contient(r) then return n, "P" end
	end
	return nil
end

-- caisses qui contiennent cet objet (dans l'ordre du catalogue)
local function caissesDe(id)
	local res = {}
	for _, c in ipairs(C.CAISSES) do
		for _, x in ipairs(c.objets) do
			if x == id then
				table.insert(res, c)
				break
			end
		end
	end
	return res
end

-- texte court « où l'avoir » + bouton proposé dans la grande vue ({ texte, nom du panneau, args }) ou nil
local function commentObtenir(id, genre)
	if estClassic(genre, id) then return "Everyone has it", nil end
	local o = C.OBJET[id]
	if not o then return "", nil end
	local avant = ""
	if genre == "couteau" and o.type == "sheriff" then
		avant = "Comes with the " .. o.nom .. " Sheriff. "
	end
	if o.source == "depart" then
		return avant .. "Everyone has it", nil
	end
	if o.source == "passe" then
		local aller = { texte = "OPEN BATTLE PASS", nom = "passe" }
		local n, piste = chercherPasse(o.id)
		if n then
			return avant .. "Battle Pass tier " .. n .. (piste == "P" and " (Premium)" or ""), aller
		end
		return avant .. "Battle Pass", aller
	end
	if o.source == "caisse" then
		local noms, premiere = {}, nil
		for _, c in ipairs(caissesDe(o.id)) do
			table.insert(noms, joli(c.nom))
			premiere = premiere or c.id
		end
		local t = #noms > 0 and table.concat(noms, ", ") or "Crates"
		if Et.restreint() then
			return avant .. t .. " or the Skin Shop", { texte = "OPEN SKIN SHOP", nom = "boutique", args = { onglet = "skins" } }
		end
		return avant .. t, { texte = "SEE CRATES", nom = "caisses", args = premiere and { caisse = premiere } or nil }
	end
	if o.source == "noel" then
		if not Et.noelActif() then
			return avant .. "Christmas Crate (event over)", nil
		end
		if Et.restreint() and not o.limite then
			return avant .. "Christmas Crate or the Skin Shop", { texte = "OPEN SKIN SHOP", nom = "boutique", args = { onglet = "skins" } }
		end
		return avant .. "Christmas Crate", { texte = "SEE CRATES", nom = "caisses", args = { caisse = "Noel" } }
	end
	if o.source == "offre" then
		return avant .. "Starter Pack (Shop)", { texte = "GO TO SHOP", nom = "boutique", args = { onglet = "offres" } }
	end
	return avant, nil
end

-- type d'arme écrit sous le nom
local function texteType(genre, id)
	local o = C.OBJET[id]
	if genre == "couteau" then
		if estClassic(genre, id) then return "KNIFE" end
		if o and o.type == "sheriff" then return "MATCHING KNIFE" end
		return "KNIFE SKIN"
	end
	if o and o.bundle then return "SHERIFF + KNIFE BUNDLE" end
	if o and o.couteau then return "SHERIFF + MATCHING KNIFE" end
	return "SHERIFF SKIN"
end

---------------------------------------------------------------------------
-- DESSINS (secours quand une image n'est pas encore envoyée)
---------------------------------------------------------------------------
-- petit cadenas dessiné (taille en pixels)
local function cadenas(parent, taille, couleur, props)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1 })
	local anse = rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.02), Size = UDim2.fromScale(0.58, 0.66), BackgroundTransparency = 1 }))
	local trait = Instance.new("UIStroke")
	trait.Thickness = math.max(2, math.floor(taille * 0.14))
	trait.Color = couleur
	trait.Parent = anse
	local corps = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.9, 0.58), BackgroundColor3 = couleur, ZIndex = 2 })
	S.arrondi(corps, math.max(2, math.floor(taille * 0.14)))
	S.contour(corps, 1.5, NOIR, 0.1)
	local trou = S.cadre(corps, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.18, 0.42), BackgroundColor3 = Color3.fromRGB(24, 26, 36) })
	S.arrondi(trou, 2)
	for k, v in pairs(props or {}) do f[k] = v end
	return f
end

-- caisse : son image (S.img("caisse_<id>")) ou une caisse dessinée à sa couleur
local function dessinCaisse(parent, id)
	local img = S.img("caisse_" .. tostring(id))
	if img then
		return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) })
	end
	local cai = C.CAISSE[id]
	local coul = cai and cai.couleur or S.THEME.gris
	local boite = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.84, 0.78), BackgroundColor3 = coul:Lerp(NOIR, 0.4) })
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 1.3
	ratio.Parent = boite
	S.arrondi(boite, 6)
	S.contour(boite, 2, NOIR, 0)
	local couv = S.cadre(boite, { Size = UDim2.fromScale(1, 0.36), BackgroundColor3 = coul })
	S.arrondi(couv, 6)
	S.contour(couv, 2, NOIR, 0)
	S.arrondi(S.cadre(couv, { Position = UDim2.fromScale(0.06, 0.18), Size = UDim2.fromScale(0.88, 0.14), BackgroundColor3 = BLANC, BackgroundTransparency = 0.65 }), 2)
	local sangle = (id == "Noel") and Color3.fromRGB(46, 214, 120) or coul:Lerp(NOIR, 0.62)
	for _, x in ipairs({ 0.22, 0.78 }) do
		S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(0.1, 1), BackgroundColor3 = sangle, ZIndex = 2 })
	end
	local serrure = S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.15, 0.26), BackgroundColor3 = S.THEME.accent, ZIndex = 3 })
	S.arrondi(serrure, 3)
	S.contour(serrure, 1.5, NOIR, 0)
	return boite
end

---------------------------------------------------------------------------
-- CARTES DE LA GRILLE
---------------------------------------------------------------------------
local function creerCarte(genre, id, parent)
	local rarete = rareteDe(genre, id)
	local couleur = S.couleurRarete(rarete)
	local c = { genre = genre, id = id, rarete = rarete, couleur = couleur }
	local b = S.bouton(parent, { Text = "", AutoButtonColor = false, BackgroundColor3 = S.THEME.carte, Visible = false })
	S.arrondi(b, 10)
	c.trait = S.contour(b, 2, NOIR, 0.25)
	c.bouton = b
	-- aperçu 3D sur un fond teinté par la rareté
	c.fondVp = S.cadre(b, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0, 104), BackgroundColor3 = couleur:Lerp(S.THEME.carte2, 0.7) })
	S.arrondi(c.fondVp, 8)
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = c.fondVp
	c.vp = vp
	if not S.apercuArme(vp, genreModele(genre), id) then
		local t = S.texte(c.fondVp, { Size = UDim2.fromScale(1, 1), Text = string.upper(nomObjet(genre, id)), Font = S.F.titre, TextScaled = true, TextWrapped = true, TextColor3 = couleur })
		tailleMax(t, 16, 8)
	end
	-- pastille EQUIPPED (haut gauche) et cadenas (haut droite)
	c.badge = S.cadre(b, { Position = UDim2.fromOffset(13, 13), Size = UDim2.fromOffset(78, 18), BackgroundColor3 = S.THEME.cyan, Visible = false, ZIndex = 2 })
	S.arrondi(c.badge, 5)
	S.contour(c.badge, 1.5, NOIR, 0.1)
	S.texte(c.badge, { Size = UDim2.fromScale(1, 1), Text = "EQUIPPED", Font = S.F.titre, TextSize = 11, TextColor3 = S.THEME.noir })
	c.cadenas = cadenas(b, 20, S.THEME.gris, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 14), Visible = false, ZIndex = 2 })
	-- nom, rareté, ligne d'état
	c.nom = S.texte(b, { Position = UDim2.fromOffset(10, 118), Size = UDim2.new(1, -20, 0, 20), Text = string.upper(nomObjet(genre, id)),
		Font = S.F.titre, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(c.nom, 16, 9)
	S.contourTexte(c.nom, 1.5, NOIR, 0.2)
	S.pastilleRarete(b, rarete, { Position = UDim2.fromOffset(10, 142) })
	c.info = S.texte(b, { Position = UDim2.fromOffset(10, 166), Size = UDim2.new(1, -20, 0, 28), Text = "", Font = S.F.gras, TextScaled = true, TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextColor3 = S.THEME.gris })
	tailleMax(c.info, 12, 8)
	-- barre de rareté en bas (même code couleur que la carte d'arme du HUD)
	local barre = S.cadre(b, { Position = UDim2.new(0, 10, 1, -7), Size = UDim2.new(1, -20, 0, rarete == "LIMITED" and 4 or 3) })
	S.arrondi(barre, 2)
	S.peindreRarete(barre, rarete)
	b.Activated:Connect(function()
		S.son("clic")
		selectionner(genre, id)
	end)
	return c
end

local function majCarte(c, idChoisi)
	local id, genre = c.id, c.genre
	c.bouton.Visible = Et.installe(id)
	local estEquipe = equipe(genre) == id
	local aMoi = possede(genre, id)
	local peut = equipable(genre, id)
	c.badge.Visible = estEquipe
	c.cadenas.Visible = not peut
	c.vp.ImageColor3 = peut and BLANC or Color3.fromRGB(105, 110, 125)
	c.vp.ImageTransparency = peut and 0 or 0.2
	c.fondVp.BackgroundColor3 = peut and c.couleur:Lerp(S.THEME.carte2, 0.7) or S.THEME.carte2:Lerp(NOIR, 0.3)
	c.nom.TextColor3 = peut and S.THEME.texte or S.THEME.gris
	c.bouton.BackgroundColor3 = peut and S.THEME.carte or Color3.fromRGB(22, 26, 38)
	local m = marque(id)
	if m then
		c.info.Text, c.info.TextColor3 = m, S.THEME.accent
	elseif estEquipe then
		c.info.Text, c.info.TextColor3 = "IN YOUR LOADOUT", S.THEME.cyan
	elseif aMoi then
		c.info.Text, c.info.TextColor3 = "OWNED", S.THEME.vert
	elseif peut then
		c.info.Text, c.info.TextColor3 = "TESTER MODE", S.THEME.orange
	else
		c.info.Text, c.info.TextColor3 = (commentObtenir(id, genre)), S.THEME.gris
	end
	-- contour : doré = choisi, cyan = équipé
	if idChoisi == id then
		c.trait.Color, c.trait.Transparency, c.trait.Thickness = S.THEME.accent, 0, 3
	elseif estEquipe then
		c.trait.Color, c.trait.Transparency, c.trait.Thickness = S.THEME.cyan, 0, 2.5
	else
		c.trait.Color, c.trait.Transparency, c.trait.Thickness = NOIR, 0.25, 2
	end
	-- ordre : équipé, possédés, débloqués (testeur), autres ; puis du plus rare au plus commun ; puis le catalogue
	local o = C.OBJET[id]
	local r = C.RARETE[c.rarete] or C.RARETES[1]
	local groupe = estEquipe and 0 or (aMoi and 1 or (peut and 2 or 3))
	local ordre = estClassic(genre, id) and 0 or (o and o.ordre or 999)
	c.bouton.LayoutOrder = groupe * 100000 + (10 - r.rang) * 1000 + ordre
end

-- crée les cartes d'un onglet à sa première ouverture (les aperçus 3D coûtent un peu)
local function assurerCartes(genre)
	if next(cartes[genre]) ~= nil then return end
	for _, id in ipairs(IDS[genre]) do
		cartes[genre][id] = creerCarte(genre, id, U.grilles[genre])
	end
end

---------------------------------------------------------------------------
-- GRANDE VUE (à gauche)
---------------------------------------------------------------------------
local function construireApercu(zone)
	local hB = hBouton()
	local a = S.cadre(zone, { Size = UDim2.new(0.36, -6, 1, 0), BackgroundColor3 = S.THEME.carte })
	S.arrondi(a, 12)
	S.contour(a, 2, NOIR, 0.1)
	U.apercu = a
	-- halo de la rareté (fondu du haut vers le bas)
	U.halo = S.cadre(a, { Size = UDim2.fromScale(1, 0.62), BackgroundColor3 = S.THEME.gris })
	S.arrondi(U.halo, 12)
	U.haloDegrade = Instance.new("UIGradient")
	U.haloDegrade.Rotation = 90
	U.haloDegrade.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1) })
	U.haloDegrade.Parent = U.halo
	-- ombre ovale sous l'arme
	rond(S.cadre(a, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, -10), Size = UDim2.new(0.62, 0, 0, 14), BackgroundColor3 = NOIR, BackgroundTransparency = 0.65 }))
	-- vue 3D qui tourne (glisser pour la tourner)
	local vp = Instance.new("ViewportFrame")
	vp.Position = UDim2.fromOffset(10, 30)
	vp.Size = UDim2.new(1, -20, 0.5, -34)
	vp.BackgroundTransparency = 1
	vp.Active = true
	vp.Parent = a
	U.vpGrand = vp
	U.vpSecours = S.texte(a, { Position = UDim2.fromOffset(10, 30), Size = UDim2.new(1, -20, 0.5, -34), Text = "", Font = S.F.titre, TextSize = 22, TextColor3 = S.THEME.gris, Visible = false })
	local aide = S.texte(a, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 8), Size = UDim2.fromOffset(120, 16), Text = "DRAG TO SPIN",
		Font = S.F.gras, TextSize = 11, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })
	S.contourTexte(aide, 1, NOIR, 0.4)
	-- mode testeur
	U.testeur = S.cadre(a, { Position = UDim2.fromOffset(10, 8), Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = S.THEME.orange, Visible = false })
	S.arrondi(U.testeur, 6)
	S.contour(U.testeur, 1.5, NOIR, 0.1)
	S.marge(U.testeur, 0, 8, 0, 8)
	S.texte(U.testeur, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "TESTER MODE: everything unlocked", Font = S.F.titre, TextSize = 11, TextColor3 = S.THEME.noir })
	-- nom
	U.nom = S.texte(a, { Position = UDim2.new(0, 16, 0.5, 6), Size = UDim2.new(1, -32, 0, 38), Text = "", Font = S.F.titre, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.nom, 34, 14)
	S.contourTexte(U.nom, 2.5, NOIR, 0)
	-- rareté + type d'arme
	U.ligneRarete = S.cadre(a, { Position = UDim2.new(0, 16, 0.5, 48), Size = UDim2.new(1, -32, 0, 22), BackgroundTransparency = 1 })
	local l = S.liste(U.ligneRarete, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.typeArme = S.texte(U.ligneRarete, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, Text = "", Font = S.F.titre, TextSize = 13, TextColor3 = S.THEME.gris })
	-- marque d'exemplaire (HOLLYQUILL)
	U.marque = S.texte(a, { Position = UDim2.new(0, 16, 0.5, 76), Size = UDim2.new(1, -32, 0, 20), Text = "", Font = S.F.titre, TextScaled = true,
		TextColor3 = S.THEME.accent, TextXAlignment = Enum.TextXAlignment.Left, Visible = false })
	tailleMax(U.marque, 16, 10)
	S.contourTexte(U.marque, 1.5, NOIR, 0.1)
	-- informations (possédé / comment l'obtenir)
	U.info = S.texte(a, { Position = UDim2.new(0, 16, 0.5, 100), Size = UDim2.new(1, -32, 0.5, -(128 + hB)), Text = "", Font = S.F.gras, TextScaled = true,
		TextWrapped = true, RichText = true, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextColor3 = S.THEME.gris })
	tailleMax(U.info, 16, 9)
	-- gros bouton
	U.bouton = S.boutonAction(a, "EQUIP", S.THEME.accent, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -14), Size = UDim2.new(1, -28, 0, hB + 8), TextSize = 22 })
	U.bouton.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if occupe or not id or genre == "caisses" then return end
		if equipe(genre) == id then return end
		if equipable(genre, id) then
			occupe = true
			U.bouton.Text = "..."
			local ok, msg = Et.action("Equiper", genre == "couteau" and "couteau" or "sheriff", id)
			occupe = false
			if ok then
				P.toast("EQUIPPED: " .. string.upper(nomObjet(genre, id)), true)
			else
				P.toast(tostring(msg or "Error"), false)
			end
			majTout()
		else
			local _, aller = commentObtenir(id, genre)
			if aller then ctx.ouvrir(aller.nom, aller.args) end
		end
	end)
	-- glisser pour tourner (souris ou doigt)
	vp.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			tourne.glisse = true
			tourne.x = input.Position.X
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not tourne.glisse then return end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseMovement or t == Enum.UserInputType.Touch then
			local dx = input.Position.X - tourne.x
			tourne.x = input.Position.X
			tourne.angle = (tourne.angle - dx * 0.7) % 360
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			tourne.glisse = false
		end
	end)
end

local function majApercu()
	local genre = onglet
	if genre == "caisses" then return end
	local id = selection[genre] or equipe(genre)
	selection[genre] = id
	local rarete = rareteDe(genre, id)
	local r = C.RARETE[rarete] or C.RARETES[1]
	-- vue 3D, halo et pastille : refaits seulement quand l'arme change
	local cle = genre .. ":" .. tostring(id)
	if tourne.cle ~= cle then
		tourne.cle = cle
		tourne.angle = 25
		tourne.etat = S.apercuArme(U.vpGrand, genreModele(genre), id, { recul = 1.04, angle = tourne.angle })
		U.vpSecours.Visible = tourne.etat == nil
		U.vpSecours.Text = string.upper(nomObjet(genre, id))
		if r.degrade then
			local pts = {}
			for i, coul in ipairs(r.degrade) do
				table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #r.degrade - 1), coul))
			end
			U.halo.BackgroundColor3 = BLANC
			U.haloDegrade.Color = ColorSequence.new(pts)
		else
			U.halo.BackgroundColor3 = r.couleur
			U.haloDegrade.Color = ColorSequence.new(BLANC)
		end
		if U.pastille then U.pastille:Destroy() end
		U.pastille = S.pastilleRarete(U.ligneRarete, rarete, { LayoutOrder = 1 })
	end
	local estEquipe = equipe(genre) == id
	local aMoi = possede(genre, id)
	local peut = equipable(genre, id)
	U.nom.Text = string.upper(nomObjet(genre, id))
	U.nom.TextColor3 = r.couleur:Lerp(BLANC, 0.55)
	U.typeArme.Text = texteType(genre, id)
	local m = marque(id)
	U.marque.Visible = m ~= nil
	U.marque.Text = m or ""
	-- texte d'information
	local o = C.OBJET[id]
	local info
	if estEquipe then
		info = (genre == "couteau") and "This is your knife right now." or "This is your Sheriff right now."
	elseif aMoi then
		info = "You own it. Tap EQUIP to use it in your next match!"
	elseif peut then
		info = "Tester mode: you can use everything."
	else
		local t = commentObtenir(id, genre)
		info = '<font color="#FFCA18">HOW TO GET:</font> ' .. t
	end
	if genre == "sheriff" and o and o.couteau and (aMoi or peut) then
		info = info .. "\nIts matching knife is in the KNIFE tab."
	end
	U.info.Text = info
	-- bouton
	local b = U.bouton
	if occupe then
		b.Text = "..."
	elseif estEquipe then
		b.Text, b.BackgroundColor3, b.TextColor3 = "EQUIPPED", S.THEME.cyan, S.THEME.noir
	elseif peut then
		b.Text, b.BackgroundColor3, b.TextColor3 = "EQUIP", S.THEME.accent, S.THEME.noir
	else
		local _, aller = commentObtenir(id, genre)
		if aller then
			b.Text, b.BackgroundColor3, b.TextColor3 = aller.texte, S.THEME.texte, S.THEME.noir
		else
			b.Text, b.BackgroundColor3, b.TextColor3 = "LOCKED", S.THEME.carte2, S.THEME.gris
		end
	end
end

local function demarrerRotation()
	if tourne.conn then return end
	tourne.conn = RunService.Heartbeat:Connect(function(dt)
		if not tourne.etat then return end
		if not tourne.glisse then
			tourne.angle = (tourne.angle + dt * 28) % 360
		end
		tourne.etat.placer(tourne.angle)
	end)
end

local function arreterRotation()
	if tourne.conn then
		tourne.conn:Disconnect()
		tourne.conn = nil
	end
	tourne.glisse = false
end

---------------------------------------------------------------------------
-- ONGLET CRATES (caisses gagnées pas encore ouvertes)
---------------------------------------------------------------------------
local function carteCaisse(parent, cai, n, ordre)
	local f = S.cadre(parent, { LayoutOrder = ordre, BackgroundColor3 = S.THEME.carte })
	S.arrondi(f, 12)
	S.contour(f, 2, NOIR, 0.1)
	local fond = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0, 138), BackgroundColor3 = cai.couleur:Lerp(S.THEME.carte2, 0.65) })
	S.arrondi(fond, 10)
	dessinCaisse(fond, cai.id)
	local nb = S.cadre(f, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 14), Size = UDim2.fromOffset(54, 30), BackgroundColor3 = S.THEME.accent })
	S.arrondi(nb, 8)
	S.contour(nb, 2, NOIR, 0)
	S.texte(nb, { Size = UDim2.fromScale(1, 1), Text = "x" .. n, Font = S.F.titre, TextSize = 19, TextColor3 = S.THEME.noir })
	local nom = S.texte(f, { Position = UDim2.fromOffset(12, 152), Size = UDim2.new(1, -24, 0, 24), Text = cai.nom, Font = S.F.titre, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(nom, 20, 10)
	S.contourTexte(nom, 1.5, NOIR, 0.2)
	local acc = S.texte(f, { Position = UDim2.fromOffset(12, 178), Size = UDim2.new(1, -24, 0, 18), Text = cai.accroche or "", Font = S.F.gras, TextScaled = true,
		TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(acc, 13, 8)
	local b = S.boutonAction(f, "OPEN", S.THEME.accent, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 10, 1, -10), Size = UDim2.new(1, -20, 0, hBouton() + 6), TextSize = 21 })
	b.Activated:Connect(function() ctx.ouvrir("caisses", { caisse = cai.id }) end)
end

local function majCaisses()
	local z = U.zoneCaisses
	for _, ch in ipairs(z:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	local total = 0
	for i, cai in ipairs(C.CAISSES) do
		local n = Et.caisses(cai.id)
		if n > 0 then
			total += n
			carteCaisse(z, cai, n, i)
		end
	end
	U.caissesVide.Visible = total == 0
	z.Visible = total > 0
end

local function construireCaissesVide(zone)
	local v = S.cadre(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.new(0.9, 0, 0, 230), BackgroundTransparency = 1, Visible = false })
	U.caissesVide = v
	local zoneImg = S.cadre(v, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromOffset(150, 90), BackgroundTransparency = 1 })
	dessinCaisse(zoneImg, "Starter")
	local t = S.texte(v, { Position = UDim2.fromOffset(0, 96), Size = UDim2.new(1, 0, 0, 32), Text = "NO CRATES TO OPEN YET", Font = S.F.titre, TextSize = 26 })
	S.contourTexte(t, 2, NOIR, 0.1)
	S.texte(v, { Position = UDim2.fromOffset(0, 130), Size = UDim2.new(1, 0, 0, 22), Text = "Earn free crates in the Battle Pass and with Daily Rewards!",
		Font = S.F.gras, TextSize = 16, TextColor3 = S.THEME.gris, TextWrapped = true })
	local boutons = S.cadre(v, { Position = UDim2.fromOffset(0, 166), Size = UDim2.new(1, 0, 0, hBouton() + 8), BackgroundTransparency = 1 })
	S.liste(boutons, 12, true, Enum.HorizontalAlignment.Center)
	local b1 = S.boutonAction(boutons, "BATTLE PASS", S.THEME.premium, { LayoutOrder = 1, Size = UDim2.fromOffset(220, hBouton() + 8) })
	b1.Activated:Connect(function() ctx.ouvrir("passe") end)
	local b2 = S.boutonAction(boutons, "SEE CRATES", S.THEME.texte, { LayoutOrder = 2, Size = UDim2.fromOffset(220, hBouton() + 8) })
	b2.Activated:Connect(function() ctx.ouvrir("caisses") end)
end

---------------------------------------------------------------------------
-- HAUT : onglets + YOUR LOADOUT
---------------------------------------------------------------------------
local H_HAUT = 64

local function construireHaut(contenu)
	local haut = S.cadre(contenu, { Size = UDim2.new(1, 0, 0, H_HAUT), BackgroundTransparency = 1 })
	-- onglets
	local ong = S.cadre(haut, { Size = UDim2.new(0, 420, 1, 0), BackgroundTransparency = 1 })
	local l = S.liste(ong, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.onglets = {}
	for i, def in ipairs({ { "sheriff", "SHERIFF" }, { "couteau", "KNIFE" }, { "caisses", "CRATES" } }) do
		local b = S.bouton(ong, { LayoutOrder = i, Size = UDim2.fromOffset(128, hBouton()), Text = def[2], TextSize = 17, AutoButtonColor = false })
		S.arrondi(b, 10)
		S.contour(b, 2, NOIR, 0.1)
		S.survol(b)
		b.Activated:Connect(function()
			S.son("clic")
			changerOnglet(def[1])
		end)
		U.onglets[def[1]] = b
	end
	-- pastille du nombre de caisses à ouvrir
	U.nbCaisses = rond(S.cadre(U.onglets.caisses, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -6, 0, 4), Size = UDim2.fromOffset(26, 26),
		BackgroundColor3 = S.THEME.rouge, Visible = false }))
	S.contour(U.nbCaisses, 2, NOIR, 0)
	U.nbCaissesTxt = S.texte(U.nbCaisses, { Size = UDim2.fromScale(1, 1), Text = "0", Font = S.F.titre, TextSize = 13 })
	-- YOUR LOADOUT
	local lo = S.cadre(haut, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0, 600, 1, 0), BackgroundTransparency = 1 })
	local ll = S.liste(lo, 8, true, Enum.HorizontalAlignment.Right)
	ll.VerticalAlignment = Enum.VerticalAlignment.Center
	local titre = S.texte(lo, { LayoutOrder = 1, Size = UDim2.fromOffset(92, 40), Text = "YOUR\nLOADOUT", Font = S.F.titre, TextSize = 15,
		TextColor3 = S.THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
	S.contourTexte(titre, 1.5, NOIR, 0.1)
	U.mini = {}
	for i, genre in ipairs({ "sheriff", "couteau" }) do
		local b = S.bouton(lo, { LayoutOrder = i + 1, Size = UDim2.fromOffset(236, H_HAUT - 4), Text = "", AutoButtonColor = false, BackgroundColor3 = S.THEME.carte })
		S.arrondi(b, 10)
		S.contour(b, 2, NOIR, 0.1)
		S.survol(b, 1.03)
		local fond = S.cadre(b, { Position = UDim2.fromOffset(4, 4), Size = UDim2.new(0, 92, 1, -8), BackgroundColor3 = S.THEME.carte2 })
		S.arrondi(fond, 8)
		local vp = Instance.new("ViewportFrame")
		vp.Size = UDim2.fromScale(1, 1)
		vp.BackgroundTransparency = 1
		vp.Parent = fond
		S.texte(b, { Position = UDim2.fromOffset(104, 8), Size = UDim2.new(1, -110, 0, 14), Text = genre == "sheriff" and "SHERIFF" or "KNIFE",
			Font = S.F.titre, TextSize = 11, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
		local nom = S.texte(b, { Position = UDim2.fromOffset(104, 23), Size = UDim2.new(1, -110, 0, 24), Text = "", Font = S.F.titre, TextScaled = true,
			TextXAlignment = Enum.TextXAlignment.Left })
		tailleMax(nom, 18, 9)
		S.contourTexte(nom, 1.5, NOIR, 0.2)
		local barre = S.cadre(b, { Position = UDim2.new(0, 104, 1, -10), Size = UDim2.new(1, -114, 0, 3) })
		S.arrondi(barre, 2)
		b.Activated:Connect(function()
			S.son("clic")
			selection[genre] = equipe(genre)
			changerOnglet(genre)
		end)
		U.mini[genre] = { vp = vp, nom = nom, barre = barre, id = nil }
	end
end

local function majLoadout()
	for _, genre in ipairs({ "sheriff", "couteau" }) do
		local m = U.mini[genre]
		local id = equipe(genre)
		if m.id ~= id then
			m.id = id
			S.apercuArme(m.vp, genreModele(genre), id)
			local rarete = rareteDe(genre, id)
			peindre(m.barre, rarete)
			m.nom.TextColor3 = S.couleurRarete(rarete):Lerp(BLANC, 0.45)
		end
		m.nom.Text = string.upper(nomObjet(genre, id))
	end
end

---------------------------------------------------------------------------
-- CONSTRUCTION / MISE À JOUR
---------------------------------------------------------------------------
local function construire(contenu)
	construireHaut(contenu)
	local y = H_HAUT + 10
	local zone = S.cadre(contenu, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -y), BackgroundTransparency = 1 })
	construireApercu(zone)
	-- grilles (à droite)
	local droite = S.cadre(zone, { Position = UDim2.new(0.36, 6, 0, 0), Size = UDim2.new(0.64, -6, 1, 0), BackgroundColor3 = S.THEME.noir, BackgroundTransparency = 0.45 })
	S.arrondi(droite, 12)
	U.droite = droite
	U.grilles = {}
	for _, genre in ipairs({ "sheriff", "couteau" }) do
		local g = S.defilante(droite, { Size = UDim2.fromScale(1, 1), Visible = false })
		S.marge(g, 10, 10, 10, 10)
		local gl = S.grille(g, UDim2.fromOffset(156, 206), UDim2.fromOffset(10, 10))
		gl.HorizontalAlignment = Enum.HorizontalAlignment.Center
		U.grilles[genre] = g
	end
	-- onglet des caisses (toute la largeur)
	U.zoneCaissesFond = S.cadre(zone, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = S.THEME.noir, BackgroundTransparency = 0.45, Visible = false })
	S.arrondi(U.zoneCaissesFond, 12)
	U.zoneCaisses = S.defilante(U.zoneCaissesFond, { Size = UDim2.fromScale(1, 1) })
	S.marge(U.zoneCaisses, 12, 12, 12, 12)
	local gc = S.grille(U.zoneCaisses, UDim2.fromOffset(216, 268), UDim2.fromOffset(12, 12))
	gc.HorizontalAlignment = Enum.HorizontalAlignment.Center
	construireCaissesVide(U.zoneCaissesFond)
	construit = true
end

majTout = function()
	if not construit then return end
	-- pastille de l'onglet CRATES
	local total = 0
	for _, cai in ipairs(C.CAISSES) do total += Et.caisses(cai.id) end
	U.nbCaisses.Visible = total > 0
	U.nbCaissesTxt.Text = tostring(total)
	U.testeur.Visible = Et.etat.tout == true
	majLoadout()
	if onglet == "caisses" then
		majCaisses()
		return
	end
	-- la sélection doit être montrable (installée)
	local sel = selection[onglet]
	if not sel or not Et.installe(sel) then selection[onglet] = equipe(onglet) end
	for _, c in pairs(cartes[onglet]) do majCarte(c, selection[onglet]) end
	majApercu()
end

selectionner = function(genre, id)
	selection[genre] = id
	majTout()
end

changerOnglet = function(nom)
	if nom ~= "sheriff" and nom ~= "couteau" and nom ~= "caisses" then nom = "sheriff" end
	onglet = nom
	for k, b in pairs(U.onglets) do
		local actif = k == nom
		b.BackgroundColor3 = actif and S.THEME.accent or S.THEME.carte2
		b.TextColor3 = actif and S.THEME.noir or S.THEME.texte
	end
	local caisses = nom == "caisses"
	U.apercu.Visible = not caisses
	U.droite.Visible = not caisses
	U.zoneCaissesFond.Visible = caisses
	for genre, g in pairs(U.grilles) do g.Visible = (genre == nom) end
	if not caisses then assurerCartes(nom) end
	majTout()
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	-- ids montrables, dans l'ordre du catalogue (le Classic en premier pour les couteaux)
	IDS.sheriff, IDS.couteau = {}, { C.COUTEAU_CLASSIC }
	for _, o in ipairs(C.OBJETS) do
		if o.type == "sheriff" then table.insert(IDS.sheriff, o.id) end
		if o.type == "couteau" or (o.type == "sheriff" and o.couteau) then table.insert(IDS.couteau, o.id) end
	end
	P.enregistrer("inventaire", {
		titre = "INVENTORY", largeur = 1150, hauteur = 740, couleur = S.THEME.cyan,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function(args)
			args = type(args) == "table" and args or {}
			local cible = args.onglet
			local o = args.id and C.OBJET[args.id]
			if o and cible ~= "sheriff" and cible ~= "couteau" then
				cible = (o.type == "couteau") and "couteau" or "sheriff"
			end
			if o and (cible == "sheriff" or cible == "couteau") then selection[cible] = args.id end
			changerOnglet(cible or onglet)
			demarrerRotation()
		end,
		fermer = function() arreterRotation() end,
	})
	Et.surChange(function()
		if construit and P.ouvert() == "inventaire" then majTout() end
	end)
end

return M
