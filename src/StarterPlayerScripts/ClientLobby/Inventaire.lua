--[[
	SIX SHOTS — LOBBY : INVENTAIRE (ModuleScript, enfant du LocalScript ClientLobby)
	v2 du 2026-12-12 (mission LOBBY v2, lot UI-B) : DA d'Arène, « juste milieu ». Contrats : docs/lobby/CONTRAT_UI.md,
	docs/lobby_v2/CONTRAT_UI_V2.md. Compte rendu : docs/lobby_v2/UI_B.md.
	Panneau « inventaire » (INVENTORY) : UNE chose principale = l'arme choisie.
	  - onglets SHERIFF / KNIFE / CRATES (S.onglets ; pastille = nombre de caisses gagnées pas encore ouvertes) ;
	  - à gauche, le HÉROS : l'arme choisie en grand, qui tourne (on la fait tourner au doigt / à la souris), son nom,
	    sa rareté et UN bouton : EQUIP (vert) / EQUIPPED (gris) / où l'avoir (bleu : SEE CRATES, OPEN BATTLE PASS...).
	    Le détail n'apparaît que pour la carte choisie : HOW TO GET (pas possédée), marque d'exemplaire du HOLLYQUILL,
	    « BUNDLE: SHERIFF + KNIFE » + EQUIP BOTH (le HOLLYQUILL = Sheriff ET couteau) ;
	  - à droite, la grille de cartes (S.carteObjet) : l'équipée, les possédées (de la plus rare à la plus commune),
	    puis les autres, verrouillées. Les objets pas installés (Et.global.manquants) sont cachés ;
	  - onglet CRATES : le héros = la caisse choisie (grande image, YOU HAVE 2, OPEN -> panneau « caisses »), la grille =
	    les caisses gagnées pas ouvertes (dont la CHRISTMAS CRATE X2 « NoelX2 »). Rien à ouvrir : un message + 2 boutons.
	Le serveur décide de tout (action Equiper) : ce panneau n'affiche que Et.etat.
	Arguments d'ouverture (facultatifs) : ctx.ouvrir("inventaire", { onglet = "sheriff" | "couteau" | "caisses",
	id = "<id d'objet à montrer>" }).
	(2026-12-12, LOBBY v4, agent VITRINE) : un CLIC SUR UNE ARME ouvre la VITRINE (Vitrine.lua, « comme sur Valorant » :
	l'arme en grand, ses animations, ses sons, ses finishers ; EQUIP / GET IT dedans) ; BACK y ramène ici, sur cette
	arme. Les 5 RGX ne font plus qu'UNE carte (pastilles de couleur en haut à gauche ; elle montre le RGX équipé, sinon
	celui choisi, sinon un possédé) : on change de couleur dans la vitrine. Bouton PREVIEW (et un simple tap sur l'arme
	qui tourne) dans le héros ; « OWNED x / y » en haut à droite. M.commentObtenir(id, genre) sert aussi à la vitrine.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local M = {}

local C, S, Et, P, ctx
local U = {}                                                  -- éléments d'interface
local GENRES = { "sheriff", "couteau", "caisses" }            -- ordre des onglets
local NOMS_ONGLETS = { "SHERIFF", "KNIFE", "CRATES" }
local cartes = { sheriff = {}, couteau = {} }                 -- [genre][id] = carte de la grille (créées une fois)
local cartesCaisses = {}                                      -- cartes de l'onglet CRATES (refaites si les nombres changent)
local IDS = { sheriff = {}, couteau = {} }                    -- ids montrables par onglet (ordre du catalogue)
local onglet = "sheriff"
local selection = {}                                          -- [genre] = id choisi dans cet onglet
local construit = false
local occupe = false                                          -- une action Equiper est en cours
local synchro = false                                         -- on change l'onglet de la barre nous-mêmes
local tourne = { angle = 25, glisse = false, x = 0, conn = nil, etat = nil, cle = nil } -- rotation du héros
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local BLEU = Color3.fromRGB(60, 140, 255)
local VERT = Color3.fromRGB(110, 215, 45)
-- (LOBBY v4) les 5 RGX = UNE carte (clé = le 1er RGX du catalogue) ; couleurs des pastilles si le modèle n'a pas AccentRGX
local RGX_COULEURS = {
	RGX_Green = Color3.fromRGB(43, 255, 110), RGX_Crimson = Color3.fromRGB(255, 36, 66), RGX_Cobalt = Color3.fromRGB(30, 144, 255),
	RGX_Gold = Color3.fromRGB(255, 208, 38), RGX_Violet = Color3.fromRGB(184, 51, 255),
}
local rgxCle = nil

local selectionner, changerOnglet, majTout -- (déclarées plus bas)

---------------------------------------------------------------------------
-- STYLE (Style.lua du lot UI-A : S.titre, S.panneauSombre, S.boutonVert... ; petit secours si une fonction manque)
---------------------------------------------------------------------------
local function encre() return S.ENCRE or Color3.fromRGB(22, 24, 38) end
local function police() return S.POLICE or Enum.Font.FredokaOne end
local function hBouton() return S.tactile() and 48 or 42 end

local function tailleMax(t, max, min)
	local c = t:FindFirstChildOfClass("UITextSizeConstraint") or Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = min or 8
	c.Parent = t
	return t
end

local function rond(o)
	local c = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = o
	return o
end

-- petit texte blanc, police unique, contour sombre (ep = 0 : sans contour)
local function texte(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = police()
	if ep ~= 0 then S.contourTexte(t, ep or 1.5, encre(), 0) end
	return t
end

-- gros texte (titres, gros chiffres)
local function titre(parent, txt, props)
	if S.titre then return S.titre(parent, txt, props) end
	local t = texte(parent, { Text = txt, TextSize = 28 }, 2)
	for k, v in pairs(props or {}) do t[k] = v end
	return t
end

local function panneau(parent, props)
	if S.panneauSombre then return S.panneauSombre(parent, props) end
	local f = S.cadre(parent, { BackgroundColor3 = Color3.fromRGB(26, 30, 44), BackgroundTransparency = 0.1 })
	for k, v in pairs(props or {}) do f[k] = v end
	S.arrondi(f, 16)
	return f
end

-- bouton « 3D » : sorte = "Vert" | "Bleu" | "Or" | "Gris" ; props : Size, Position, AnchorPoint, LayoutOrder, TextSize...
local function bouton(sorte, parent, txt, props)
	local f = S["bouton" .. sorte]
	if f then return f(parent, txt, props) end
	local coul = ({ Vert = VERT, Bleu = BLEU, Or = OR, Gris = Color3.fromRGB(70, 76, 96) })[sorte]
	local b = S.boutonAction(parent, txt, coul, props)
	b.Font = police()
	return b
end

-- bouton dans un support à nous (on bouge / cache le support : l'ombre éventuelle du bouton suit)
local function boutonDans(sorte, parent, txt, propsSupport, taille)
	local sup = S.cadre(parent, { BackgroundTransparency = 1 })
	for k, v in pairs(propsSupport or {}) do sup[k] = v end
	local b = bouton(sorte, sup, txt, { Size = UDim2.fromScale(1, 1), TextSize = taille or 20 })
	-- texte qui rétrécit s'il est trop long (prix, traductions), jamais plus grand que « taille »
	b.TextScaled = true
	tailleMax(b, taille or 20, 9)
	S.marge(b, 0, 8, 0, 8)
	return b, sup
end

-- grise (oui = true) / dégrise un bouton, et change son texte si donné
local function desactiver(b, oui, txt)
	if S.desactiver then
		S.desactiver(b, oui, txt)
		return
	end
	if txt then b.Text = txt end
	b.AutoButtonColor = false
	b.BackgroundTransparency = oui and 0.45 or 0
	b.TextTransparency = oui and 0.35 or 0
end

local function badge(parent, txt, couleur, props)
	if S.badge then return S.badge(parent, txt, couleur, props) end
	local f = S.cadre(parent, { Size = UDim2.fromOffset(26, 26), BackgroundColor3 = couleur or Color3.fromRGB(255, 70, 80), ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 2, encre(), 0)
	texte(f, { Size = UDim2.fromScale(1, 1), Text = txt, TextSize = 14, ZIndex = f.ZIndex + 1 }, 1.2)
	return f
end

-- petite pilule de couleur avec un texte (EQUIPPED, TESTER MODE...)
local function etiquette(parent, txt, couleur, props)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = couleur, ZIndex = 20 })
	for k, v in pairs(props or {}) do f[k] = v end
	rond(f)
	S.contour(f, 1.5, encre(), 0)
	S.marge(f, 0, 9, 0, 9)
	local t = texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = txt, TextSize = 13, ZIndex = f.ZIndex + 1 }, 1.2)
	return f, t
end

-- barre d'onglets (S.onglets ; secours : pilules simples) -> { cadre, choisir(i), badge(i, texte|nil) }
local function barreOnglets(parent, liste, surChoix, props)
	if S.onglets then return S.onglets(parent, liste, surChoix, props) end
	local hB = hBouton()
	local cadre = S.cadre(parent, { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, hB) })
	for k, v in pairs(props or {}) do cadre[k] = v end
	local l = S.liste(cadre, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local boutons, badges = {}, {}
	local api = { cadre = cadre }
	function api.choisir(i)
		for k, b in ipairs(boutons) do
			b.BackgroundColor3 = (k == i) and VERT or Color3.fromRGB(40, 46, 66)
		end
	end
	function api.badge(i, txt)
		if badges[i] then
			badges[i]:Destroy()
			badges[i] = nil
		end
		if txt and boutons[i] then
			badges[i] = badge(boutons[i], txt, Color3.fromRGB(255, 70, 80), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -4, 0, 2) })
		end
	end
	for i, nom in ipairs(liste) do
		local b = S.bouton(cadre, { LayoutOrder = i, Size = UDim2.fromOffset(0, hB), AutomaticSize = Enum.AutomaticSize.X, Text = nom, TextSize = 18,
			AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(40, 46, 66) })
		b.Font = police()
		S.marge(b, 0, 20, 0, 20)
		rond(b)
		b.Activated:Connect(function()
			S.son("clic")
			api.choisir(i)
			surChoix(i, nom)
		end)
		boutons[i] = b
	end
	api.choisir(1)
	return api
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- « STARTER CRATE » -> « Starter Crate »
local function joli(s)
	s = string.lower(tostring(s or ""))
	return (string.gsub(s, "(%a)(%w*)", function(a, b) return string.upper(a) .. b end))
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

-- (LOBBY v4) RGX : les 5 couleurs installées, dans l'ordre du catalogue
local function estRGX(id) return type(id) == "string" and string.sub(id, 1, 4) == "RGX_" end

local function listeRGX()
	local res = {}
	for _, o in ipairs(C.OBJETS) do
		if o.type == "sheriff" and estRGX(o.id) and Et.installe(o.id) then table.insert(res, o.id) end
	end
	return res
end

local function couleurRGX(id)
	local dossier = ReplicatedStorage:FindFirstChild("ArenaModeles")
	local m = dossier and dossier:FindFirstChild("Sheriff_" .. tostring(id))
	local c = m and m:GetAttribute("AccentRGX")
	return typeof(c) == "Color3" and c or RGX_COULEURS[id] or BLANC
end

-- l'id que montre une carte : la carte RGX montre le RGX équipé, sinon celui choisi, sinon un possédé, sinon le 1er
local function idMontre(genre, id)
	if genre ~= "sheriff" or id ~= rgxCle then return id end
	local eq = equipe("sheriff")
	if estRGX(eq) and Et.installe(eq) then return eq end
	local sel = selection.sheriff
	if estRGX(sel) and Et.installe(sel) then return sel end
	local liste = listeRGX()
	for _, x in ipairs(liste) do
		if possede("sheriff", x) then return x end
	end
	return liste[1] or id
end

-- (LOBBY v4) la vitrine d'armes (Vitrine.lua) ; BACK rouvre l'inventaire sur cette arme. false = pas de vitrine
local function vitrineDispo()
	local V = ctx.modules.Vitrine
	return V ~= nil and type(V.ouvrir) == "function"
end

local function ouvrirVitrine(genre, id)
	if not vitrineDispo() then return false end
	local ok, res = pcall(ctx.modules.Vitrine.ouvrir, id, { arme = genre, retour = "inventaire", retourArgs = { onglet = genre, id = id } })
	return ok and res == true
end

---------------------------------------------------------------------------
-- D'OÙ VIENT UN OBJET (« HOW TO GET », seulement dans le détail de la carte choisie)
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

-- caisses ACHETABLES qui contiennent cet objet (dans l'ordre du catalogue)
local function caissesDe(id)
	local res = {}
	for _, c in ipairs(C.CAISSES) do
		if not c.gagnable then
			for _, x in ipairs(c.objets) do
				if x == id then
					table.insert(res, c)
					break
				end
			end
		end
	end
	return res
end

-- texte court « où l'avoir » + bouton proposé ({ texte, nom du panneau, args }) ou nil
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

---------------------------------------------------------------------------
-- CAISSES (image : celle de sa caisse « base » pour la X2 ; secours = caisse dessinée à sa couleur)
---------------------------------------------------------------------------
local function dessinCaisse(parent, id)
	local cai = C.CAISSE[id]
	local base = (cai and cai.base) or id
	local img = S.img("caisse_" .. tostring(base))
	if img then
		return S.image(parent, { Image = img, Size = UDim2.fromScale(1, 1) })
	end
	local caiB = C.CAISSE[base] or cai
	local coul = caiB and caiB.couleur or Color3.fromRGB(125, 132, 146)
	local boite = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.84, 0.78), BackgroundColor3 = coul:Lerp(NOIR, 0.4) })
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 1.3
	ratio.Parent = boite
	S.arrondi(boite, 8)
	S.contour(boite, 2, encre(), 0)
	local couv = S.cadre(boite, { Size = UDim2.fromScale(1, 0.36), BackgroundColor3 = coul })
	S.arrondi(couv, 8)
	S.contour(couv, 2, encre(), 0)
	local sangle = (base == "Noel") and Color3.fromRGB(46, 214, 120) or coul:Lerp(NOIR, 0.62)
	for _, x in ipairs({ 0.22, 0.78 }) do
		S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(0.1, 1), BackgroundColor3 = sangle, ZIndex = 2 })
	end
	local serrure = S.cadre(boite, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.15, 0.26), BackgroundColor3 = OR, ZIndex = 3 })
	S.arrondi(serrure, 3)
	return boite
end

---------------------------------------------------------------------------
-- CARTES DE LA GRILLE (S.carteObjet ; secours maison si Style ne l'a pas)
---------------------------------------------------------------------------
local function carteSecours(parent, id, surClic)
	local f = panneau(parent, { Size = UDim2.fromOffset(148, 178) })
	local zone = S.cadre(f, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 1, -46), BackgroundTransparency = 1 })
	local nomTxt, rarete = "?", nil
	if type(id) == "table" then
		dessinCaisse(zone, id.id)
		local cai = C.CAISSE[id.id]
		nomTxt = cai and cai.nom or tostring(id.id)
	else
		local o = C.OBJET[id]
		local vp = Instance.new("ViewportFrame")
		vp.Size = UDim2.fromScale(1, 1)
		vp.BackgroundTransparency = 1
		vp.Parent = zone
		S.apercuArme(vp, (o and o.type == "couteau") and "Knife" or "Sheriff", id)
		nomTxt = o and string.upper(o.nom) or tostring(id)
		rarete = o and o.rarete
	end
	local n = texte(f, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 8, 1, -12), Size = UDim2.new(1, -16, 0, 22), Text = nomTxt, TextScaled = true })
	tailleMax(n, 16, 8)
	if rarete then
		local barre = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -5), Size = UDim2.new(1, -20, 0, 4) })
		S.arrondi(barre, 2)
		S.peindreRarete(barre, rarete)
	end
	local voile = S.cadre(f, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 0.5, Visible = false, ZIndex = 6 })
	S.arrondi(voile, 16)
	local b = S.bouton(f, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 7 })
	b.Activated:Connect(function()
		S.son("clic")
		if surClic then surClic() end
	end)
	local trait = S.contour(f, 3, BLANC, 0)
	trait.Enabled = false
	local api = { cadre = f }
	function api.maj(p)
		if type(p) ~= "table" then return end
		voile.Visible = p.etat == "verrouille"
		trait.Enabled = p.selection == true
	end
	return api
end

-- carte standard (S.carteObjet) ; couteau = true : le COUTEAU d'un skin de Sheriff (même id), ou le Classic
local function carteStandard(parent, id, surClic, couteau)
	if S.carteObjet then return S.carteObjet(parent, id, { surClic = surClic, genre = couteau and "Knife" or nil }) end
	return carteSecours(parent, id, surClic)
end

-- marques à nous sur une carte (refaites si la carte se reconstruit : carte RGX qui change de couleur)
local function ajouterMarques(c)
	-- pastille EQUIPPED (haut droite : le haut gauche est pris par la pastille BUNDLE du HOLLYQUILL)
	c.equipe = etiquette(c.cadre, "EQUIPPED", VERT, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 6), Visible = false, ZIndex = 30 })
	c.points = nil
	if c.genre ~= "sheriff" or c.id ~= rgxCle then return end
	-- carte RGX : une pastille par couleur (pleine = possédée ; contour blanc = celle montrée)
	local liste = listeRGX()
	if #liste < 2 then return end
	local f = S.cadre(c.cadre, { Name = "Variantes", Position = UDim2.fromOffset(9, 9), Size = UDim2.fromOffset(0, 14), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundTransparency = 1, ZIndex = 30 })
	local l = S.liste(f, 4, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	c.points = {}
	for i, x in ipairs(liste) do
		local pt = rond(S.cadre(f, { Name = x, LayoutOrder = i, Size = UDim2.fromOffset(12, 12), BackgroundColor3 = couleurRGX(x), ZIndex = 31 }))
		local tr = S.contour(pt, 1.5, encre(), 0)
		c.points[x] = { cadre = pt, trait = tr }
	end
end

local function majPoints(c, montre)
	if not c.points then return end
	for x, pt in pairs(c.points) do
		pt.cadre.BackgroundTransparency = equipable("sheriff", x) and 0 or 0.6
		pt.trait.Color = (x == montre) and BLANC or encre()
		pt.trait.Thickness = (x == montre) and 2 or 1.5
	end
end

local function creerCarte(genre, id, parent)
	local montre = idMontre(genre, id)
	local c = { genre = genre, id = id, idAff = montre, rarete = rareteDe(genre, montre), etat = nil, sel = nil }
	-- onglet KNIFE : le couteau assorti d'un skin de Sheriff (ou le Classic) a l'id du skin -> genre « Knife »
	-- (LOBBY v4) clic = la VITRINE de cette arme (sans module Vitrine : on la choisit seulement, comme avant)
	c.carte = carteStandard(parent, montre, function()
		local idC = c.idAff or id
		selection[genre] = idC
		if not ouvrirVitrine(genre, idC) then selectionner(genre, idC) end
	end, genre == "couteau")
	c.cadre = c.carte.cadre
	ajouterMarques(c)
	return c
end

local function majCarte(c, idChoisi)
	local genre = c.genre
	local id = idMontre(genre, c.id) -- (carte RGX : la couleur montrée)
	c.cadre.Visible = Et.installe(id)
	local estEquipe = equipe(genre) == id
	local aMoi = possede(genre, id)
	local peut = equipable(genre, id)
	local etat = (not peut) and "verrouille" or false
	local sel = idChoisi == id or (c.points ~= nil and estRGX(idChoisi))
	if c.idAff ~= id then
		-- carte RGX qui change de couleur : la carte se refait (et nos marques avec)
		c.idAff, c.rarete = id, rareteDe(genre, id)
		c.etat, c.sel = etat, sel
		if c.carte.maj then c.carte.maj({ id = id, etat = etat, selection = sel }) end
		if c.equipe then c.equipe:Destroy() end
		ajouterMarques(c)
	elseif c.etat ~= etat or c.sel ~= sel then
		-- maj de la carte : etat et selection ensemble (une clé absente = effacée), seulement quand l'un des deux change
		c.etat, c.sel = etat, sel
		if c.carte.maj then c.carte.maj({ etat = etat, selection = sel }) end
	end
	c.equipe.Visible = estEquipe
	majPoints(c, id)
	-- ordre : équipée, possédées, débloquées (testeur), autres ; puis de la plus rare à la plus commune ; puis le catalogue
	local o = C.OBJET[id]
	local r = C.RARETE[c.rarete] or C.RARETES[1]
	local groupe = estEquipe and 0 or (aMoi and 1 or (peut and 2 or 3))
	local ordre = estClassic(genre, id) and 0 or (o and o.ordre or 999)
	c.cadre.LayoutOrder = groupe * 100000 + (10 - r.rang) * 1000 + ordre
end

-- crée les cartes d'un onglet à sa première ouverture (les aperçus 3D coûtent un peu)
local function assurerCartes(genre)
	if next(cartes[genre]) ~= nil then return end
	for _, id in ipairs(IDS[genre]) do
		cartes[genre][id] = creerCarte(genre, id, U.grilles[genre])
	end
end

---------------------------------------------------------------------------
-- HÉROS : l'arme choisie (à gauche)
---------------------------------------------------------------------------
-- place un support de bouton : "plein", "gauche" ou "droite" de la rangée
local function placer(sup, ou)
	if ou == "gauche" then
		sup.Position, sup.Size = UDim2.new(), UDim2.new(0.5, -5, 1, 0)
	elseif ou == "droite" then
		sup.Position, sup.Size = UDim2.new(0.5, 5, 0, 0), UDim2.new(0.5, -5, 1, 0)
	else
		sup.Position, sup.Size = UDim2.new(), UDim2.fromScale(1, 1)
	end
end

local function equiper(genre, id)
	return Et.action("Equiper", genre == "couteau" and "couteau" or "sheriff", id)
end

-- halo de couleur en haut d'un héros (fondu du haut vers le bas) ; créé en premier pour rester derrière
local function creerHalo(parent)
	local f = S.cadre(parent, { Size = UDim2.fromScale(1, 0.6), BackgroundColor3 = Color3.fromRGB(125, 132, 146) })
	S.arrondi(f, 16)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
	g.Parent = f
	return f, g
end

local function construireHeros(zone)
	local hB = hBouton()
	local h = panneau(zone, { Size = UDim2.new(0.4, -8, 1, 0) })
	U.heros = h
	U.halo, U.haloDegrade = creerHalo(h)
	-- bas du héros (du bas vers le haut) : boutons, détail, rareté, nom ; la vue 3D prend le reste
	local yBoutons = 14
	U.rangee = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -yBoutons), Size = UDim2.new(1, -28, 0, hB + 8), BackgroundTransparency = 1 })
	local yDetail = yBoutons + hB + 8 + 8
	local hDetail = 44
	U.detail = S.cadre(h, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -yDetail), Size = UDim2.new(1, -32, 0, hDetail), BackgroundTransparency = 1 })
	U.commentTitre = texte(U.detail, { Size = UDim2.new(1, 0, 0, 16), Text = "HOW TO GET:", TextSize = 14, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left })
	U.comment = texte(U.detail, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 1, -18), Text = "", TextScaled = true, TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top })
	tailleMax(U.comment, 16, 8)
	U.marque = texte(U.detail, { Size = UDim2.new(1, 0, 0, 22), Text = "", TextScaled = true, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left }, 2)
	tailleMax(U.marque, 18, 9)
	local yLigne = yDetail + hDetail + 4
	U.ligne = S.cadre(h, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -yLigne), Size = UDim2.new(1, -32, 0, 22), BackgroundTransparency = 1 })
	local l = S.liste(U.ligne, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.bundle = texte(U.ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, Text = "BUNDLE: SHERIFF + KNIFE", TextSize = 15,
		TextColor3 = OR, Visible = false })
	local yNom = yLigne + 22 + 4
	U.nom = titre(h, "", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -yNom), Size = UDim2.new(1, -32, 0, 40), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.nom, 38, 14)
	local yVue = yNom + 40 + 4
	-- vue 3D qui tourne (glisser pour la tourner)
	local vp = Instance.new("ViewportFrame")
	vp.Position = UDim2.fromOffset(10, 30)
	vp.Size = UDim2.new(1, -20, 1, -(30 + yVue))
	vp.BackgroundTransparency = 1
	vp.Active = true
	vp.Parent = h
	U.vp = vp
	U.vpSecours = titre(h, "", { Position = UDim2.fromOffset(10, 30), Size = UDim2.new(1, -20, 1, -(30 + yVue)), TextScaled = true, Visible = false })
	tailleMax(U.vpSecours, 30, 10)
	local aide = texte(h, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 10), Size = UDim2.fromOffset(150, 16), Text = "DRAG TO SPIN", TextSize = 12,
		TextTransparency = 0.25, TextXAlignment = Enum.TextXAlignment.Right }, 1)
	aide.ZIndex = 3
	-- (LOBBY v4) la vitrine de l'arme choisie (animations, sons, finishers) : bouton PREVIEW, ou un simple tap sur l'arme
	U.bApercu = bouton("Bleu", h, "PREVIEW", { Name = "Apercu", Position = UDim2.fromOffset(12, 10), Size = UDim2.fromOffset(S.tactile() and 150 or 136, hB),
		TextSize = 19, ZIndex = 4 })
	U.bApercu.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if id and genre ~= "caisses" then ouvrirVitrine(genre, id) end
	end)
	-- boutons (un seul visible à la fois, sauf le HOLLYQUILL : EQUIP + EQUIP BOTH)
	local taille = S.tactile() and 20 or 22
	U.bEquiper, U.sEquiper = boutonDans("Vert", U.rangee, "EQUIP", nil, taille)
	U.bEquipe, U.sEquipe = boutonDans("Gris", U.rangee, "EQUIPPED", nil, taille)
	U.bAller, U.sAller = boutonDans("Bleu", U.rangee, "SEE CRATES", nil, taille)
	U.bVerrou, U.sVerrou = boutonDans("Gris", U.rangee, "LOCKED", nil, taille)
	U.bLesDeux, U.sLesDeux = boutonDans("Or", U.rangee, "EQUIP BOTH", nil, taille)
	desactiver(U.bEquipe, true, "EQUIPPED")
	desactiver(U.bVerrou, true, "LOCKED")
	U.bEquiper.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if occupe or not id or genre == "caisses" then return end
		if equipe(genre) == id or not equipable(genre, id) then return end
		occupe = true
		desactiver(U.bEquiper, true, "...")
		local ok, msg = equiper(genre, id)
		occupe = false
		if ok then
			P.toast("EQUIPPED: " .. string.upper(nomObjet(genre, id)), true)
		else
			P.toast(tostring(msg or "Error"), false)
		end
		majTout()
	end)
	-- HOLLYQUILL (bundle) : le Sheriff ET son couteau
	U.bLesDeux.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if occupe or not id or genre == "caisses" then return end
		occupe = true
		desactiver(U.bLesDeux, true, "...")
		local ok, msg = true, nil
		if equipe("sheriff") ~= id and equipable("sheriff", id) then ok, msg = equiper("sheriff", id) end
		if ok and equipe("couteau") ~= id and equipable("couteau", id) then ok, msg = equiper("couteau", id) end
		occupe = false
		if ok then
			P.toast("Sheriff and knife equipped!", true)
		else
			P.toast(tostring(msg or "Error"), false)
		end
		majTout()
	end)
	U.bAller.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if not id or genre == "caisses" then return end
		local _, aller = commentObtenir(id, genre)
		if aller then ctx.ouvrir(aller.nom, aller.args) end
	end)
	-- glisser pour tourner (souris ou doigt)
	vp.InputBegan:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			tourne.glisse = true
			tourne.x = input.Position.X
			tourne.chemin, tourne.t0 = 0, os.clock() -- (un tap court sans glisser = la vitrine)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not tourne.glisse then return end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseMovement or t == Enum.UserInputType.Touch then
			local dx = input.Position.X - tourne.x
			tourne.x = input.Position.X
			tourne.angle = (tourne.angle - dx * 0.7) % 360
			tourne.chemin = (tourne.chemin or 0) + math.abs(dx)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			local tap = tourne.glisse and (tourne.chemin or 0) < 8 and os.clock() - (tourne.t0 or 0) < 0.35
			tourne.glisse = false
			if tap and P.ouvert() == "inventaire" and onglet ~= "caisses" and selection[onglet] then ouvrirVitrine(onglet, selection[onglet]) end
		end
	end)
end

-- montre un seul support de bouton (ou deux pour le HOLLYQUILL)
local function montrerBoutons(gauche, droite)
	for _, s in ipairs({ U.sEquiper, U.sEquipe, U.sAller, U.sVerrou, U.sLesDeux }) do
		s.Visible = (s == gauche or s == droite)
	end
	if droite then
		placer(gauche, "gauche")
		placer(droite, "droite")
	elseif gauche then
		placer(gauche, "plein")
	end
end

local function majHeros()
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
		tourne.etat = S.apercuArme(U.vp, genreModele(genre), id, { recul = 1.04, angle = tourne.angle })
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
		U.pastille = S.pastilleRarete(U.ligne, rarete, { LayoutOrder = 1 })
	end
	local o = C.OBJET[id]
	local estEquipe = equipe(genre) == id
	local peut = equipable(genre, id)
	local bundle = o ~= nil and o.bundle == true
	U.bApercu.Visible = vitrineDispo()
	U.nom.Text = string.upper(nomObjet(genre, id))
	U.bundle.Visible = bundle
	-- détail de la carte choisie : marque d'exemplaire (HOLLYQUILL possédé) ou HOW TO GET (pas à lui)
	local m = marque(id)
	U.marque.Visible = m ~= nil
	U.marque.Text = m or ""
	local comment, aller = "", nil
	if not peut then comment, aller = commentObtenir(id, genre) end
	U.commentTitre.Visible = (not peut) and m == nil
	U.comment.Visible = (not peut) and m == nil
	U.comment.Text = comment
	-- boutons
	if bundle and peut then
		local autre = genre == "couteau" and "sheriff" or "couteau"
		local autreFait = equipe(autre) == id or not equipable(autre, id)
		if estEquipe and autreFait then
			montrerBoutons(U.sEquipe)
		elseif estEquipe then
			montrerBoutons(U.sEquipe, U.sLesDeux)
		else
			montrerBoutons(U.sEquiper, U.sLesDeux)
		end
		desactiver(U.bLesDeux, occupe, occupe and "..." or "EQUIP BOTH")
		desactiver(U.bEquiper, occupe, occupe and "..." or "EQUIP")
	elseif estEquipe then
		montrerBoutons(U.sEquipe)
	elseif peut then
		montrerBoutons(U.sEquiper)
		desactiver(U.bEquiper, occupe, occupe and "..." or "EQUIP")
	elseif aller then
		montrerBoutons(U.sAller)
		desactiver(U.bAller, false, aller.texte)
	else
		montrerBoutons(U.sVerrou)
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
local function construireHerosCaisse(zone)
	local hB = hBouton()
	local h = panneau(zone, { Size = UDim2.new(0.4, -8, 1, 0), Visible = false })
	U.herosCaisse = h
	U.haloC, U.haloCDegrade = creerHalo(h)
	U.caisseOuvrir, U.sCaisseOuvrir = boutonDans("Vert", h, "OPEN", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14),
		Size = UDim2.new(1, -28, 0, hB + 8) }, 24)
	U.caisseOuvrir.Activated:Connect(function()
		local id = selection.caisses
		if id and Et.caisses(id) > 0 then ctx.ouvrir("caisses", { caisse = id }) end
	end)
	local y = 14 + hB + 8 + 10
	local nb = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -32, 0, 28), BackgroundTransparency = 1 })
	local l = S.liste(nb, 0, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local _, nbTxt = etiquette(nb, "YOU HAVE 1", OR, { Size = UDim2.fromOffset(0, 26), ZIndex = 2 })
	U.caisseNb = nbTxt
	U.caisseNb.TextSize = 15
	y += 28 + 6
	U.caisseAcc = texte(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -32, 0, 20), Text = "", TextScaled = true,
		TextColor3 = Color3.fromRGB(200, 208, 228) }, 1)
	tailleMax(U.caisseAcc, 16, 8)
	y += 20 + 4
	U.caisseNom = titre(h, "", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -y), Size = UDim2.new(1, -32, 0, 40), TextScaled = true })
	tailleMax(U.caisseNom, 36, 12)
	y += 40 + 6
	U.caisseImg = S.cadre(h, { Position = UDim2.fromOffset(18, 16), Size = UDim2.new(1, -36, 1, -(16 + y)), BackgroundTransparency = 1 })
	U.caisseImgId = nil
end

local function construireVide(zone)
	local hB = hBouton()
	local v = S.cadre(zone, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	U.vide = v
	local bloc = S.cadre(v, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.new(0.9, 0, 0, 150 + 60 + hB + 8), BackgroundTransparency = 1 })
	local img = S.cadre(bloc, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromOffset(190, 140), BackgroundTransparency = 1 })
	dessinCaisse(img, "Starter")
	local t = titre(bloc, "NO CRATES TO OPEN YET", { Position = UDim2.fromOffset(0, 146), Size = UDim2.new(1, 0, 0, 34), TextScaled = true })
	tailleMax(t, 30, 12)
	local st = texte(bloc, { Position = UDim2.fromOffset(0, 182), Size = UDim2.new(1, 0, 0, 22), Text = "Earn free crates in the Battle Pass and with Daily Rewards!",
		TextScaled = true, TextColor3 = Color3.fromRGB(200, 208, 228) }, 1)
	tailleMax(st, 18, 9)
	local rang = S.cadre(bloc, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(0, 452, 0, hB + 8), BackgroundTransparency = 1 })
	local b1 = boutonDans("Or", rang, "BATTLE PASS", { Size = UDim2.new(0.5, -6, 1, 0) }, 20)
	local b2 = boutonDans("Bleu", rang, "SEE CRATES", { Position = UDim2.new(0.5, 6, 0, 0), Size = UDim2.new(0.5, -6, 1, 0) }, 20)
	b1.Activated:Connect(function() ctx.ouvrir("passe") end)
	b2.Activated:Connect(function() ctx.ouvrir("caisses") end)
end

local function majHerosCaisse(id, n)
	local cai = C.CAISSE[id]
	if not cai then return end
	if U.caisseImgId ~= id then
		U.caisseImgId = id
		for _, ch in ipairs(U.caisseImg:GetChildren()) do ch:Destroy() end
		local zone = S.cadre(U.caisseImg, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
		local ratio = Instance.new("UIAspectRatioConstraint")
		ratio.AspectRatio = 1
		ratio.Parent = zone
		dessinCaisse(zone, id)
		if cai.x2 then
			badge(zone, "X2", OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -4, 0, 4), ZIndex = 6 })
		end
		-- halo de la couleur de la caisse
		U.haloC.BackgroundColor3 = cai.couleur or OR
		U.haloCDegrade.Color = ColorSequence.new(BLANC)
	end
	U.caisseNom.Text = cai.nom
	U.caisseAcc.Text = cai.accroche or ""
	U.caisseNb.Text = "YOU HAVE " .. tostring(n)
	desactiver(U.caisseOuvrir, false, "OPEN")
end

local function majCaisses()
	local liste = {}
	local morceaux = {}
	for _, cai in ipairs(C.CAISSES) do
		local n = Et.caisses(cai.id)
		if n > 0 then
			table.insert(liste, { cai = cai, n = n })
			table.insert(morceaux, cai.id .. "=" .. n)
		end
	end
	local vide = #liste == 0
	U.vide.Visible = vide
	U.herosCaisse.Visible = not vide
	U.grilles.caisses.Visible = not vide
	-- la sélection doit être une caisse qu'il a encore
	local sel = selection.caisses
	if sel and Et.caisses(sel) <= 0 then sel = nil end
	if not sel and not vide then sel = liste[1].cai.id end
	selection.caisses = sel
	-- cartes : refaites seulement si les nombres changent
	local sig = table.concat(morceaux, ",")
	if sig ~= U.sigCaisses then
		U.sigCaisses = sig
		for _, c in ipairs(cartesCaisses) do
			if c.cadre then c.cadre:Destroy() end
		end
		cartesCaisses = {}
		for i, e in ipairs(liste) do
			local id = e.cai.id
			-- (la carte standard écrit elle-même « x2 » s'il y en a plusieurs, et le badge X2 de la CHRISTMAS CRATE X2)
			local carte = carteStandard(U.grilles.caisses, { t = "caisse", id = id, n = e.n }, function()
				selection.caisses = id
				majCaisses()
			end)
			local c = { id = id, carte = carte, cadre = carte.cadre, sel = nil }
			c.cadre.LayoutOrder = i
			if not S.carteObjet and e.n > 1 then
				etiquette(c.cadre, "x" .. e.n, OR, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 6), ZIndex = 30 })
			end
			table.insert(cartesCaisses, c)
		end
	end
	for _, c in ipairs(cartesCaisses) do
		local s = c.id == sel
		if c.sel ~= s and c.carte.maj then
			c.sel = s
			c.carte.maj({ selection = s })
		end
	end
	if sel then majHerosCaisse(sel, Et.caisses(sel)) end
end

---------------------------------------------------------------------------
-- CONSTRUCTION / MISE À JOUR
---------------------------------------------------------------------------
local function construire(contenu)
	local hB = hBouton()
	local hHaut = hB + 8
	-- onglets (haut gauche) ; mention TESTER MODE (haut droite, seulement en mode testeur)
	U.barre = barreOnglets(contenu, NOMS_ONGLETS, function(i)
		if synchro or not construit then return end
		changerOnglet(GENRES[i], true)
	end, { Position = UDim2.new(), Size = UDim2.new(1, -260, 0, hHaut) })
	-- (LOBBY v4) en haut à droite : TESTER MODE (seulement en mode testeur) puis « OWNED 5 / 14 » de l'onglet
	local coin = S.cadre(contenu, { Name = "CoinHaut", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 0, 0, hHaut / 2), Size = UDim2.fromOffset(0, 28),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, ZIndex = 5 })
	local lc = S.liste(coin, 10, true, Enum.HorizontalAlignment.Right)
	lc.VerticalAlignment = Enum.VerticalAlignment.Center
	U.testeur = etiquette(coin, "TESTER MODE: everything unlocked", Color3.fromRGB(255, 132, 0), { LayoutOrder = 1, Visible = false, ZIndex = 5 })
	U.compte = S.cadre(coin, { Name = "Compte", LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, ZIndex = 5 })
	local lcc = S.liste(U.compte, 6, true)
	lcc.VerticalAlignment = Enum.VerticalAlignment.Center
	texte(U.compte, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Text = "OWNED", TextSize = 16,
		TextColor3 = Color3.fromRGB(176, 186, 210), ZIndex = 5 }, 1.2)
	U.compteNb = texte(U.compte, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 20, ZIndex = 5 }, 1.5)
	local y = hHaut + 12
	local zone = S.cadre(contenu, { Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 1, -y), BackgroundTransparency = 1 })
	construireHeros(zone)
	construireHerosCaisse(zone)
	-- grilles (à droite) : pas de cadre autour, juste les cartes sur le fond du panneau
	U.grilles = {}
	for _, genre in ipairs(GENRES) do
		local g = S.defilante(zone, { Position = UDim2.new(0.4, 8, 0, 0), Size = UDim2.new(0.6, -8, 1, 0), Visible = false })
		S.marge(g, 6, 8, 10, 8)
		local gl = S.grille(g, UDim2.fromOffset(148, 178), UDim2.fromOffset(12, 12))
		gl.HorizontalAlignment = Enum.HorizontalAlignment.Center
		U.grilles[genre] = g
	end
	construireVide(zone)
	construit = true
end

majTout = function()
	if not construit then return end
	-- pastille de l'onglet CRATES (seulement quand le nombre change)
	local total = 0
	for _, cai in ipairs(C.CAISSES) do total += Et.caisses(cai.id) end
	if U.totalCaisses ~= total then
		U.totalCaisses = total
		U.barre.badge(3, total > 0 and tostring(total) or nil)
	end
	U.testeur.Visible = Et.etat.tout == true
	U.compte.Visible = onglet ~= "caisses"
	if onglet == "caisses" then
		majCaisses()
		return
	end
	-- « OWNED x / y » : chaque skin compte (les 5 RGX aussi), seulement ceux qui sont installés
	local total, aMoi = 0, 0
	local liste = (onglet == "sheriff") and {} or IDS.couteau
	if onglet == "sheriff" then
		for _, o in ipairs(C.OBJETS) do
			if o.type == "sheriff" then table.insert(liste, o.id) end
		end
	end
	for _, x in ipairs(liste) do
		if Et.installe(x) then
			total += 1
			if possede(onglet, x) then aMoi += 1 end
		end
	end
	U.compteNb.Text = tostring(aMoi) .. " / " .. tostring(total)
	-- la sélection doit être montrable (installée)
	local sel = selection[onglet]
	if not sel or not Et.installe(sel) then selection[onglet] = equipe(onglet) end
	for _, c in pairs(cartes[onglet]) do majCarte(c, selection[onglet]) end
	majHeros()
end

selectionner = function(genre, id)
	selection[genre] = id
	majTout()
end

changerOnglet = function(nom, depuisBarre)
	if nom ~= "sheriff" and nom ~= "couteau" and nom ~= "caisses" then nom = "sheriff" end
	onglet = nom
	if not depuisBarre then
		synchro = true
		U.barre.choisir(table.find(GENRES, nom) or 1)
		synchro = false
	end
	local caisses = nom == "caisses"
	U.heros.Visible = not caisses
	U.vide.Visible = false
	U.herosCaisse.Visible = caisses
	if caisses then
		-- la vue 3D du héros d'arme sera refaite au retour sur SHERIFF / KNIFE
		tourne.cle = nil
		tourne.etat = nil
	end
	for genre, g in pairs(U.grilles) do g.Visible = (genre == nom) end
	if not caisses then assurerCartes(nom) end
	majTout()
end

-- (LOBBY v4) « où l'avoir » d'un objet (texte, { texte, nom du panneau, args } ou nil) : la vitrine s'en sert aussi
M.commentObtenir = commentObtenir

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	-- ids montrables, dans l'ordre du catalogue (le Classic en premier pour les couteaux)
	IDS.sheriff, IDS.couteau = {}, { C.COUTEAU_CLASSIC }
	rgxCle = nil
	for _, o in ipairs(C.OBJETS) do
		if o.type == "sheriff" then
			-- (LOBBY v4) les 5 RGX : une seule carte, à la place du 1er
			if estRGX(o.id) then
				if not rgxCle then
					rgxCle = o.id
					table.insert(IDS.sheriff, o.id)
				end
			else
				table.insert(IDS.sheriff, o.id)
			end
		end
		if o.type == "couteau" or (o.type == "sheriff" and o.couteau) then table.insert(IDS.couteau, o.id) end
	end
	P.enregistrer("inventaire", {
		titre = "INVENTORY", icone = "menu_inventaire", largeur = 1180, hauteur = 720, couleur = Color3.fromRGB(56, 204, 255),
		construire = function(contenu) construire(contenu) end,
		ouvrir = function(args)
			if not construit then return end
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
