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
	(2026-12-13, LOBBY v5, agent INVENTAIRE ; contrat docs/lobby_v5/CONTRAT_INVENTAIRE.md, compte rendu
	docs/lobby_v5/inventaire/COMPTE_RENDU.md) :
	  - un CLIC SUR UNE ARME LA CHOISIT (elle s'affiche en grand dans le héros, avec EQUIP) : on l'équipe sans entrer
	    dans la vitrine. Le bouton PREVIEW (« APERÇU ») est le SEUL chemin vers la vitrine (plus de clic sur la carte ni
	    de tap sur l'arme qui tourne). BACK dans la vitrine ramène ici, sur l'arme regardée ;
	  - COULEURS DE SKIN (génériques, plus de « RGX_ » codé en dur) : un skin de base et ses couleurs (C.baseDe /
	    C.couleursDe de LobbyCommun) = UNE carte ; dans le héros, des PASTILLES cliquables : cliquer une couleur l'affiche
	    sur l'arme (aperçu, même sans rien posséder) ; pas à lui : son prix « R$ 10 » et BUY (Et.acheter « COULEUR_<id> »),
	    ou « GET <BASE> FIRST » s'il n'a pas le skin de base ; à lui (avec la base) : EQUIP. En MODE TESTEUR, le vrai
	    parcours d'achat reste visible, avec un EQUIP en plus ;
	  - la même règle sert à la vitrine (et à qui veut : Boutique...) : M.famille(id), M.couleur(id), M.acheterCouleur(id),
	    M.couleurPastille(id, genre), M.baseDe(id), M.commentObtenir(id, genre).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local M = {}

local C, S, Et, P, ctx
local U = {}                                                  -- éléments d'interface
-- (2026-12-23, demande du user) + TITLES : mettre ou retirer ses titres (OWNER, ADMIN, VIP) et son badge (module Titres)
local GENRES = { "sheriff", "couteau", "caisses", "titres" }  -- ordre des onglets
local NOMS_ONGLETS = { "SHERIFF", "KNIFE", "CRATES", "TITLES" }
local cartes = { sheriff = {}, couteau = {} }                 -- [genre][clé] = carte de la grille (créées une fois)
local cartesCaisses = {}                                      -- cartes de l'onglet CRATES (refaites si les nombres changent)
local IDS = { sheriff = {}, couteau = {} }                    -- clés des cartes par onglet (ordre du catalogue)
-- (LOBBY v5) couleurs de skin : un skin de base et ses couleurs = UNE carte (clé = l'id de la base)
local FAM = { sheriff = {}, couteau = {} }                    -- [genre][clé] = { base, couleur1, couleur2... } (2 et plus)
local CARTE_DE = { sheriff = {}, couteau = {} }               -- [genre][id] = clé de la carte qui le montre
local onglet = "sheriff"
local selection = {}                                          -- [genre] = id choisi dans cet onglet (une couleur aussi)
local construit = false
local occupe = false                                          -- une vente de doublon est en cours
local enRoute = {}                                            -- (2026-12-23) genre -> skin en train d'être équipé (cliquer vite)
local synchro = false                                         -- on change l'onglet de la barre nous-mêmes
local achat = { jusqua = 0 }                                  -- (LOBBY v5) BUY d'une couleur : « ... » jusqu'à cet instant
local baseConnue = false                                      -- un objet du catalogue a un champ « base » (sinon : repli RGX)
local cachePastilles = {}                                     -- [genre:id] = couleur de sa pastille
local tourne = { angle = 25, glisse = false, x = 0, conn = nil, etat = nil, cle = nil } -- rotation du héros
local Quetes = require(ReplicatedStorage:WaitForChild("QuetesCommun")) -- (2026-12-23) les Sheriffs COMMON
local Pret = require(ReplicatedStorage:WaitForChild("PretChargement")) -- (2026-12-23, textures_v7) textures d'avance
local NOIR = Color3.new(0, 0, 0)
local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 196, 40)
local BLEU = Color3.fromRGB(60, 140, 255)
local VERT = Color3.fromRGB(110, 215, 45)
local ORANGE = Color3.fromRGB(255, 132, 0)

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
	if estClassic(genre, id) then return "COMMON" end
	local o = C.OBJET[id]
	return o and o.rarete or "COMMON"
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
	-- (2026-12-19, échanges) le couteau d'un bundle (HOLLYQUILL) compte à part : il s'échange sans son Sheriff
	if genre == "couteau" and Et.possedeCouteau then return Et.possedeCouteau(id) end
	return Et.possede(id)
end

-- (2026-12-19, DOUBLONS ET ÉCHANGES) partie d'objet de cet onglet : « K » (couteau) ou « S » (Sheriff)
local function partie(genre, id)
	if genre == "couteau" then return "K" end
	return C.partiePrincipale(id) or "S"
end
-- exemplaires possédés de l'arme de cet onglet (0 : pas à lui)
local function nombre(genre, id)
	if estClassic(genre, id) then return 1 end
	if not Et.nombre then return possede(genre, id) and 1 or 0 end
	return Et.nombre(partie(genre, id), id)
end

local function dansListeCouteaux(id)
	local l = Et.etat.couteaux
	if type(l) ~= "table" then return false end
	for _, x in ipairs(l) do
		if x == id then return true end
	end
	return false
end

---------------------------------------------------------------------------
-- (LOBBY v5) COULEURS DE SKIN (« variantes » à 10 Robux, docs/lobby_v5/INTERFACES.md §2). Une seule règle, ici, pour
-- l'inventaire, la vitrine et qui veut (M.couleur, M.famille...). Elle lit les aides de LobbyCommun (agent ÉCONOMIE,
-- docs/lobby_v5/economie/API.md §1) : C.baseDe(id), C.couleursDe(baseId), C.peutAcheterCouleur(possede, id),
-- objet.produit = "COULEUR_<id>", objet.teinte (couleur de la pastille), Lobby.ca (couleurs gardées d'avant la v5).
---------------------------------------------------------------------------
-- id du skin de base d'une couleur, ou nil (pas une couleur)
local function baseDe(id)
	if type(id) ~= "string" then return nil end
	local b = nil
	if type(C.baseDe) == "function" then
		local ok, r = pcall(C.baseDe, id)
		if ok then b = r end
	else
		local o = C.OBJET[id]
		if o and type(o.base) == "string" then
			b = o.base
		elseif not baseConnue and string.sub(id, 1, 4) == "RGX_" and id ~= "RGX_Green" and C.OBJET.RGX_Green then
			-- REPLI tant que LobbyCommun n'a pas les couleurs génériques : les 4 couleurs du RGX, base RGX Cyber
			b = "RGX_Green"
		end
	end
	if type(b) ~= "string" or b == id or not C.OBJET[b] then return nil end
	return b
end

-- les couleurs d'un skin de base (ids, dans l'ordre voulu par le catalogue), sans la base
local function couleursDe(base, genre)
	local res = {}
	if type(base) ~= "string" then return res end
	if type(C.couleursDe) == "function" then
		local ok, l = pcall(C.couleursDe, base, genre)
		if ok and type(l) == "table" then
			for _, e in ipairs(l) do
				local x = type(e) == "table" and e.id or e
				if type(x) == "string" and x ~= base and C.OBJET[x] and not table.find(res, x) then table.insert(res, x) end
			end
			return res
		end
	end
	for _, o in ipairs(C.OBJETS) do
		if o.id ~= base and baseDe(o.id) == base then table.insert(res, o.id) end
	end
	return res
end

-- la famille d'un skin (sa base puis ses couleurs, celles qui sont installées) ; { id } s'il n'a pas de couleurs. (2026-12-31)
-- genre = "couteau" pour le Classic et ses camouflages (le Classic a le même id que le Sheriff Service)
local function famille(id, genre)
	if type(id) ~= "string" then return {} end
	local base = baseDe(id) or id
	local o = C.OBJET[id]
	local res = {}
	if Et.installe(base) then table.insert(res, base) end
	for _, x in ipairs(couleursDe(base, (o and o.base and o.type) or genre)) do
		if Et.installe(x) then table.insert(res, x) end
	end
	if #res < 2 then return { id } end
	return res
end

-- clé du produit Robux d'une couleur et son prix (10 R$ si le produit n'est pas encore dans le catalogue)
local function produitCouleur(id)
	local o = C.OBJET[id]
	local cle = (o and type(o.produit) == "string" and o.produit ~= "") and o.produit or ("COULEUR_" .. tostring(id))
	local p = type(C.PRODUIT) == "table" and C.PRODUIT[cle] or nil
	return cle, (p and tonumber(p.robux)) or 10
end

-- couleur gardée d'avant la v5 (gagnée comme un skin entier dans une caisse) : équipable même sans la base
-- (Lobby.ca = liste d'ids, agent ÉCONOMIE, docs/lobby_v5/economie/API.md §1)
local function couleurAncienne(id)
	local l = Et.etat.ca
	return type(l) == "table" and table.find(l, id) ~= nil
end

-- ce qu'il faut savoir pour acheter / équiper une couleur ; nil si ce n'est pas une couleur. Possession RÉELLE (le mode
-- testeur ne compte pas) : aMoi (la couleur), aBase (le skin de base), ok (il peut l'équiper : la couleur et la base,
-- ou une couleur gardée d'avant la v5)
local function infoCouleur(id)
	local base = baseDe(id)
	if not base then return nil end
	local ob = C.OBJET[base]
	local couteau = C.OBJET[id].type == "couteau" -- (2026-12-31) couleur de couteau, ou camouflage du Classic (tout le monde l'a)
	local cle, prix = produitCouleur(id)
	local aMoi, aBase = Et.possede(id), C.possedeBase(Et.possede, C.OBJET[id])
	local peutAcheter = aBase and not aMoi
	if type(C.peutAcheterCouleur) == "function" then
		local ok, r = pcall(C.peutAcheterCouleur, Et.possede, id)
		if ok and type(r) == "boolean" then peutAcheter = r end
	end
	return { id = id, base = base, nomBase = (C.paireDe(base) and C.nomPrecis(base)) or (couteau and C.nomCouteau(base)) or (ob and ob.nom) or base, camo = couteau and base == C.COUTEAU_CLASSIC, produit = cle, prix = prix, aMoi = aMoi, aBase = aBase,
		ok = aMoi and (aBase or couleurAncienne(id)), peutAcheter = peutAcheter }
end

-- couleur dominante (vive) d'un modèle : la teinte qui pèse le plus (taille x saturation ; néons x 4), ou nil
local function couleurDominante(m)
	local seaux = {}
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.9 then
			local c = p.Color
			local h, s, v = c:ToHSV()
			if s > 0.3 and v > 0.25 then
				local poids = math.max(p.Size.X * p.Size.Y * p.Size.Z, 0.001) * s * v * (p.Material == Enum.Material.Neon and 4 or 1)
				local k = math.floor(h * 12) % 12
				local e = seaux[k] or { poids = 0, r = 0, g = 0, b = 0 }
				e.poids += poids
				e.r += c.R * poids
				e.g += c.G * poids
				e.b += c.B * poids
				seaux[k] = e
			end
		end
	end
	local meilleur = nil
	for _, e in pairs(seaux) do
		if not meilleur or e.poids > meilleur.poids then meilleur = e end
	end
	if not meilleur or meilleur.poids <= 0 then return nil end
	return Color3.new(meilleur.r / meilleur.poids, meilleur.g / meilleur.poids, meilleur.b / meilleur.poids)
end

-- couleur de la pastille d'un skin : champ « teinte » de l'objet, sinon attribut Teinte / AccentRGX du modèle, sinon
-- sa couleur dominante (calculée une fois), sinon la couleur de sa rareté
local function couleurPastille(id, genre)
	if estClassic(genre, id) then return Color3.fromRGB(150, 158, 172) end -- (2026-12-31) l'acier du couteau de base
	local o = C.OBJET[id]
	if o and typeof(o.teinte) == "Color3" then return o.teinte end
	local cle = tostring(genre) .. ":" .. tostring(id)
	if cachePastilles[cle] then return cachePastilles[cle] end
	local m = S.modeleArme(genreModele(genre), id) or S.modeleArme("Sheriff", id)
	local c = m and (m:GetAttribute("Teinte") or m:GetAttribute("AccentRGX"))
	if typeof(c) ~= "Color3" and m then c = couleurDominante(m) end
	if typeof(c) ~= "Color3" then c = S.couleurRarete((o and o.rarete) or "COMMON") end
	cachePastilles[cle] = c
	return c
end

-- peut-il l'équiper ? (possédé — une couleur : avec son skin de base, sauf couleur gardée d'avant la v5 —, mode
-- testeur, ou couteau donné par le serveur dans « couteaux »)
local function equipable(genre, id)
	if Et.etat.tout == true then return true end
	if not (possede(genre, id) or (genre == "couteau" and dansListeCouteaux(id))) then return false end
	local base = baseDe(id)
	return base == nil or C.possedeBase(Et.possede, C.OBJET[id]) or couleurAncienne(id)
end

-- (2027-01-01, mission BUNDLES) l'AUTRE MOITIÉ d'un bundle en deux objets (le couteau de ce Sheriff, le Sheriff de ce couteau), dans la
-- même couleur s'il peut l'équiper, sinon son skin de base ; nil si cette arme n'en a pas
local function autreGenre(genre) return genre == "couteau" and "sheriff" or "couteau" end
local function autreMoitie(genre, id)
	if estClassic(genre, id) then return nil end
	local g = autreGenre(genre)
	local x = C.paireDe(id, function(c) return Et.installe(c) and equipable(g, c) end)
	return x ~= nil and Et.installe(x) and x or nil
end

-- marque d'un exemplaire numéroté possédé (HOLLYQUILL : « #37 », (2026-12-22, demande du user) juste le numéro) ou nil
-- (2026-12-19) le numéro de LA partie montrée (Sheriff ou couteau : ils peuvent venir de deux exemplaires) ; plusieurs
-- exemplaires numérotés : le plus petit, « +N » pour les autres
local function marque(id, genre)
	if not possede(genre or "sheriff", id) then return nil end
	id = C.baseDe(id) or id -- (2026-12-23) une couleur garde le numéro de son exemplaire
	local o = C.OBJET[id]
	if not o or not o.limite then return nil end
	local nums = Et.numeros and Et.numeros(partie(genre or "sheriff", id), id) or {}
	local num = nums[1] or Et.exemplaire(o.limite)
	if not num then return nil end
	return C.texteNumero(num) .. ((#nums > 1) and ("  +" .. (#nums - 1)) or "")
end

-- les membres INSTALLÉS de la famille d'une carte (nil si la carte n'est pas une famille de couleurs)
local function membres(genre, cle)
	local fam = FAM[genre] and FAM[genre][cle]
	if not fam then return nil end
	local res = {}
	for _, x in ipairs(fam) do
		if Et.installe(x) then table.insert(res, x) end
	end
	return res
end

-- l'id que montre une carte : une famille de couleurs montre celle choisie (la même que le héros), sinon celle
-- équipée, sinon une possédée, sinon la 1re (la base)
local function idMontre(genre, cle)
	local liste = membres(genre, cle)
	if not liste then return cle end
	local sel = selection[genre]
	if sel and table.find(liste, sel) then return sel end
	local eq = equipe(genre)
	if table.find(liste, eq) then return eq end
	for _, x in ipairs(liste) do
		if possede(genre, x) then return x end
	end
	return liste[1] or cle
end

-- range les ids de chaque onglet en cartes : un skin de base et ses couleurs (du même onglet) = une carte
local function construireIds()
	baseConnue = false
	for _, o in ipairs(C.OBJETS) do
		if type(o.base) == "string" then
			baseConnue = true
			break
		end
	end
	for _, genre in ipairs({ "sheriff", "couteau" }) do
		-- ids montrables, dans l'ordre du catalogue (le Classic en premier pour les couteaux)
		local candidats, dans = {}, {}
		if genre == "couteau" then
			table.insert(candidats, C.COUTEAU_CLASSIC)
			dans[C.COUTEAU_CLASSIC] = true
		end
		for _, o in ipairs(C.OBJETS) do
			local montrable = (genre == "sheriff" and o.type == "sheriff")
				or (genre == "couteau" and (o.type == "couteau" or (o.type == "sheriff" and o.couteau == true)))
			if montrable and not dans[o.id] then
				table.insert(candidats, o.id)
				dans[o.id] = true
			end
		end
		local ids, fam, carteDe = {}, {}, {}
		for _, id in ipairs(candidats) do
			local base = baseDe(id)
			if base and dans[base] and not (genre == "couteau" and id == C.COUTEAU_CLASSIC) then
				carteDe[id] = base
				fam[base] = fam[base] or { base }
				table.insert(fam[base], id)
			else
				carteDe[id] = id
				table.insert(ids, id)
			end
		end
		-- ordre des couleurs : celui de C.couleursDe (la base d'abord)
		for base, liste in pairs(fam) do
			local rangees = { base }
			for _, x in ipairs(couleursDe(base, genre)) do
				if table.find(liste, x) then table.insert(rangees, x) end
			end
			for _, x in ipairs(liste) do
				if not table.find(rangees, x) then table.insert(rangees, x) end
			end
			fam[base] = rangees
		end
		IDS[genre], FAM[genre], CARTE_DE[genre] = ids, fam, carteDe
	end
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
	for n = 1, #C.PASSE.GRATUIT do
		local r = C.recompensePasse and C.recompensePasse("F", n, Et.etat.st) or C.PASSE.GRATUIT[n]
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
		if not c.gagnable and (c.id ~= "Noel" or Et.noelActif()) then -- (2026-12-31 : la caisse de Noël seulement pendant l'événement)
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

-- texte court « où l'avoir » + bouton proposé ({ texte, nom du panneau, args }) ou nil.
-- (LOBBY v5) une COULEUR : « A color of RGX Cyber » (utilisable), « Buy this color for R$ 10 » (il a la base ; le bouton
-- est BUY, pas de menu), « You need RGX Cyber first: <où avoir la base> » (bouton = celui de la base, ou { base = id }
-- pour montrer la base quand elle n'a pas de menu). interne = true : appel pour la base (pas de 2e niveau).
local function commentObtenir(id, genre, interne)
	if estClassic(genre, id) then return "Everyone has it", nil end
	local o = C.OBJET[id]
	if not o then return "", nil end
	local avant = ""
	if genre == "couteau" and o.type == "sheriff" then
		avant = "Comes with the " .. o.nom .. " Sheriff. "
	end
	local coul = (not interne) and infoCouleur(id) or nil
	if coul then
		if coul.camo then return coul.ok and "A look for the Classic knife" or "Buy this look for R$ " .. tostring(coul.prix), nil end
		if coul.ok then return avant .. "A color of " .. coul.nomBase, nil end
		if coul.aBase then return avant .. "Buy this color for R$ " .. tostring(coul.prix), nil end
		local ob = C.OBJET[coul.base]
		local t, aller = commentObtenir(coul.base, (ob and ob.type == "couteau") and "couteau" or "sheriff", true)
		local texte = (t ~= nil and t ~= "") and ("You need " .. coul.nomBase .. " first: " .. t) or ("You need " .. coul.nomBase .. " first")
		return avant .. texte, aller or { texte = "", base = coul.base }
	end
	if C.estStarter and C.estStarter(o.id) then
		if o.id == Et.etat.st then return avant .. "Starter weapon", nil end
		-- (2026-12-23) les 4 autres Sheriffs COMMON se gagnent dans les quêtes (avant : le passe)
		local x = Quetes.PAR_ARME[o.id]
		if x and Et.etat.st then return avant .. Quetes.texte(x), { texte = "OPEN QUESTS", nom = "quetes", args = { onglet = "a" } } end
		return avant .. "Starter weapon", nil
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
			-- (2026-12-23) le passe premium donne des CHRISTMAS CRATE toute la saison, même après Noël
			local g = Et.global.noel
			if type(g) == "table" and (tonumber(g.restants) or 0) > 0 then
				return avant .. "Premium Pass (Christmas Crate)", { texte = "OPEN BATTLE PASS", nom = "passe" }
			end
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
	if o.source == "bientot" then return avant .. "Coming soon", nil end -- (2026-12-22) skin fini, obtention pas encore décidée
	return avant, nil
end

-- (LOBBY v5) BUY d'une couleur (10 R$) : la fenêtre d'achat de Roblox (Et.acheter « COULEUR_<id> »). Jamais sans le skin
-- de base, jamais deux fois de suite (le bouton affiche « ... » 1,5 s). Renvoie ok, message (message nil = rien à dire).
-- Peut attendre (Et.acheter peut demander au serveur) : à appeler dans un task.spawn.
local function acheterCouleur(id)
	local info = infoCouleur(id)
	if not info then return false, "Error" end
	if info.aMoi or not info.aBase then return false, nil end
	if not info.peutAcheter then return false, "Not available" end
	if os.clock() < achat.jusqua then return false, nil end
	achat.jusqua = os.clock() + 1.5
	if construit and P.ouvert() == "inventaire" then majTout() end
	task.delay(1.55, function()
		if construit and P.ouvert() == "inventaire" then majTout() end
	end)
	local ok, msg = Et.acheter(info.produit)
	if not ok then
		achat.jusqua = 0
		if construit and P.ouvert() == "inventaire" then majTout() end
	end
	return ok == true, msg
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

-- marques à nous sur une carte (refaites si la carte se reconstruit : carte d'une famille qui change de couleur)
local function ajouterMarques(c)
	-- pastille EQUIPPED (haut droite : le haut gauche est pris par la pastille BUNDLE du HOLLYQUILL)
	c.equipe = etiquette(c.cadre, "EQUIPPED", VERT, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -6, 0, 6), Visible = false, ZIndex = 30 })
	-- (2026-12-19, DOUBLONS ET ÉCHANGES) nombre d'exemplaires (« x2 ») sous la pastille EQUIPPED
	c.qte, c.qteTxt = etiquette(c.cadre, "x2", Color3.fromRGB(40, 46, 66), { Name = "Quantite", AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -6, 0, 6), Visible = false, ZIndex = 30 })
	c.points = nil
	-- (LOBBY v5) famille de couleurs : un petit point par couleur (plein = possédée ; contour blanc = celle montrée)
	local liste = membres(c.genre, c.id)
	if not liste or #liste < 2 then return end
	-- (2026-12-23) au centre, juste au-dessus du nom : en haut, EQUIPPED et BUNDLE les recouvraient
	local f = S.cadre(c.cadre, { Name = "Variantes", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -37), Size = UDim2.fromOffset(0, 14), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundTransparency = 1, ZIndex = 30 })
	local l = S.liste(f, 4, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	c.points = {}
	for i, x in ipairs(liste) do
		local pt = rond(S.cadre(f, { Name = x, LayoutOrder = i, Size = UDim2.fromOffset(12, 12), BackgroundColor3 = couleurPastille(x, c.genre), ZIndex = 31 }))
		local tr = S.contour(pt, 1.5, encre(), 0)
		c.points[x] = { cadre = pt, trait = tr }
	end
end

local function majPoints(c, montre)
	if not c.points then return end
	-- (2026-12-23) carte numérotée (« #37 » sous le nom) : le nom est plus haut, les points aussi
	-- (2026-12-31) nom sur deux lignes (« LAST TRAIN TURQUOISE ») : les points montent encore, ils cachaient la première ligne
	local f, nom = c.cadre:FindFirstChild("Variantes"), c.cadre:FindFirstChild("Nom")
	local deux = nom and nom:IsA("TextLabel") and nom.Size.Y.Offset > 24
	if f then f.Position = UDim2.new(0.5, 0, 1, (c.cadre:FindFirstChild("Marque") and -51 or -37) - (deux and 12 or 0)) end
	for x, pt in pairs(c.points) do
		pt.cadre.BackgroundTransparency = possede(c.genre, x) and 0 or 0.6
		pt.trait.Color = (x == montre) and BLANC or encre()
		pt.trait.Thickness = (x == montre) and 2 or 1.5
	end
end

local function creerCarte(genre, id, parent)
	local montre = idMontre(genre, id)
	local c = { genre = genre, id = id, idAff = montre, rarete = rareteDe(genre, montre), etat = nil, sel = nil }
	-- onglet KNIFE : le couteau assorti d'un skin de Sheriff (ou le Classic) a l'id du skin -> genre « Knife »
	-- (LOBBY v5) clic = CHOISIR cette arme (le héros la montre, avec EQUIP) ; la vitrine ne s'ouvre que par PREVIEW
	c.carte = carteStandard(parent, montre, function()
		selectionner(genre, c.idAff or id)
	end, genre == "couteau")
	c.cadre = c.carte.cadre
	ajouterMarques(c)
	return c
end

local function majCarte(c, idChoisi)
	local genre = c.genre
	local id = idMontre(genre, c.id) -- (famille de couleurs : la couleur montrée)
	c.cadre.Visible = Et.installe(id)
	local estEquipe = equipe(genre) == id
	local aMoi = possede(genre, id)
	local peut = equipable(genre, id)
	local etat = (not peut) and "verrouille" or false
	-- choisie : l'arme du héros est cette carte (ou une couleur de sa famille)
	local sel = idChoisi ~= nil and CARTE_DE[genre][idChoisi] == c.id
	if c.idAff ~= id then
		-- carte d'une famille qui change de couleur : la carte se refait (et nos marques avec)
		c.idAff, c.rarete = id, rareteDe(genre, id)
		c.etat, c.sel = etat, sel
		if c.carte.maj then c.carte.maj({ id = id, etat = etat, selection = sel }) end
		if c.equipe then c.equipe:Destroy() end
		if c.qte then c.qte:Destroy() end
		ajouterMarques(c)
	elseif c.etat ~= etat or c.sel ~= sel then
		-- maj de la carte : etat et selection ensemble (une clé absente = effacée), seulement quand l'un des deux change
		c.etat, c.sel = etat, sel
		if c.carte.maj then c.carte.maj({ etat = etat, selection = sel }) end
	end
	c.equipe.Visible = estEquipe
	local n = nombre(genre, id)
	c.qte.Visible = n >= 2
	if n >= 2 then
		c.qteTxt.Text = "x" .. n
		c.qte.Position = UDim2.new(1, -6, 0, estEquipe and 34 or 6)
	end
	majPoints(c, id)
	-- ordre : équipée, possédées, débloquées (testeur), autres ; puis de la plus rare à la plus commune ; puis le catalogue.
	-- (LOBBY v5) une famille de couleurs compte pour tous ses membres et garde l'ordre de sa base : la carte ne saute
	-- pas ailleurs dans la grille quand on clique une autre couleur
	local eqG, aMoiG, peutG = estEquipe, aMoi, peut
	local fam = c.points and membres(genre, c.id)
	if fam then
		local eq = equipe(genre)
		for _, x in ipairs(fam) do
			eqG = eqG or x == eq
			aMoiG = aMoiG or possede(genre, x)
			peutG = peutG or equipable(genre, x)
		end
	end
	local o = C.OBJET[fam and c.id or id]
	local r = C.RARETE[c.rarete] or C.RARETES[1]
	local groupe = eqG and 0 or (aMoiG and 1 or (peutG and 2 or 3))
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

-- (LOBBY v5) la vue 3D du héros laisse la place à la rangée des couleurs quand l'arme en a
-- (2026-12-23) TÉLÉPHONE (U.court) : avec la rangée des couleurs il ne restait que 15 pixels pour l'arme. L'arme passe à droite de
-- PREVIEW, la ligne du détail ne prend de la place que si elle sert, et l'arme remplit sa vue (cadrerArme)
local function cadrerArme()
	local e, a = tourne.etat, U.vp.AbsoluteSize
	if not (U.court and e and e.taille and a.X > 4 and a.Y > 4) then return end
	local tan = math.tan(math.rad(e.cam.FieldOfView / 2))
	local long = math.max(e.taille.X, e.taille.Z)
	e.d = math.max(e.taille.Y * 0.5 / tan, long * 0.5 / (tan * a.X / a.Y)) * 1.12 + long * 0.15
end
local function placerVue(avecCouleurs, avecDetail)
	if U.court then
		local y = U.yDetail + (avecDetail and 28 or 0)
		U.ligne.Position = UDim2.new(0, 16, 1, -y)
		U.nom.Position = UDim2.new(0, 16, 1, -(y + 24))
		U.autre.Position = UDim2.new(1, -14, 1, -y)
		U.couleurs.Position = UDim2.new(0, 12, 1, -(y + 24 + 32 + 2))
		y += 24 + 32 + 2 + (avecCouleurs and (U.hCouleurs + 6) or 0)
		U.vp.Position = UDim2.fromOffset(166, 6)
		U.vp.Size = UDim2.new(1, -176, 1, -(6 + y))
		U.vpSecours.Position, U.vpSecours.Size = U.vp.Position, U.vp.Size
		task.defer(cadrerArme)
		return
	end
	local bas = U.yVue + (avecCouleurs and (U.hCouleurs + 10) or 0)
	U.vp.Size = UDim2.new(1, -20, 1, -(30 + bas))
	U.vpSecours.Size = U.vp.Size
end

local function construireHeros(zone)
	local hB = hBouton()
	local h = panneau(zone, { Size = UDim2.new(0.4, -8, 1, 0) })
	U.heros = h
	U.halo, U.haloDegrade = creerHalo(h)
	-- bas du héros (du bas vers le haut) : boutons, détail, rareté (+ prix d'une couleur), nom, couleurs ; la vue 3D
	-- prend le reste
	local yBoutons = 14
	U.rangee = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -yBoutons), Size = UDim2.new(1, -28, 0, hB + 8), BackgroundTransparency = 1 })
	local yDetail = yBoutons + hB + 8 + 8
	local cam = workspace.CurrentCamera
	U.court = S.tactile() and cam ~= nil and S.Ecran.telephone(cam.ViewportSize) -- (2026-12-23) voir placerVue
	U.yDetail = yDetail
	local hDetail = U.court and 24 or 44
	U.detail = S.cadre(h, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -yDetail), Size = UDim2.new(1, -32, 0, hDetail), BackgroundTransparency = 1 })
	U.commentTitre = texte(U.detail, { Size = UDim2.new(1, 0, 0, 16), Text = "HOW TO GET:", TextSize = 14, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left })
	U.comment = texte(U.detail, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 1, -18), Text = "", TextScaled = true, TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top })
	tailleMax(U.comment, 16, 8)
	if U.court then U.comment.Position, U.comment.Size = UDim2.new(), UDim2.fromScale(1, 1) end
	U.marque = texte(U.detail, { Size = UDim2.new(1, 0, 0, 22), Text = "", TextScaled = true, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left }, 2)
	tailleMax(U.marque, 18, 9)
	local yLigne = yDetail + hDetail + 4
	U.ligne = S.cadre(h, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -yLigne), Size = UDim2.new(1, -32, 0, 22), BackgroundTransparency = 1 })
	local l = S.liste(U.ligne, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.bundle = texte(U.ligne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, Text = "BUNDLE: SHERIFF + KNIFE", TextSize = 15,
		TextColor3 = OR, Visible = false })
	-- (2027-01-01, mission BUNDLES) bundle en deux objets : « BUNDLE » et combien de moitiés il a (« 1/2 »)
	U.bundleNb = texte(U.ligne, { LayoutOrder = 3, Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 15, Visible = false })
	-- (LOBBY v5) le prix d'une couleur qui n'est pas à lui (« R$ 10 »), à côté de sa rareté
	U.prix, U.prixTxt = etiquette(U.ligne, "R$ 10", S.THEME.vertHaut or VERT, { Name = "Prix", LayoutOrder = 4, Visible = false, ZIndex = 3 })
	U.prixTxt.TextSize = 14
	-- (2026-12-19, DOUBLONS ET ÉCHANGES) exemplaires possédés (« x3 »), à côté de la rareté
	U.qte, U.qteTxt = etiquette(U.ligne, "x2", Color3.fromRGB(40, 46, 66), { Name = "Quantite", LayoutOrder = 5, Visible = false, ZIndex = 3 })
	U.qteTxt.TextSize = 14
	local yNom = yLigne + 22 + 4
	U.nom = titre(h, "", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -yNom), Size = UDim2.new(1, -32, 0, U.court and 32 or 40), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left })
	tailleMax(U.nom, U.court and 30 or 38, 14)
	-- (2027-01-01, mission BUNDLES) l'AUTRE MOITIÉ du bundle, en petit à droite du nom : son arme, KNIFE ou SHERIFF, un cadenas si elle
	-- n'est pas à lui. Un clic la montre (l'onglet change avec elle)
	U.lAutre = U.court and 92 or 112
	U.autre = S.bouton(h, { Name = "AutreMoitie", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -14, 1, -yLigne),
		Size = UDim2.fromOffset(U.lAutre, 22 + 4 + (U.court and 32 or 40)), Text = "", AutoButtonColor = false, BackgroundColor3 = encre(),
		BackgroundTransparency = 0.15, Visible = false, ZIndex = 4 })
	S.arrondi(U.autre, 12)
	U.autreTrait = S.contour(U.autre, 2, OR, 0)
	U.autreVp = Instance.new("ViewportFrame")
	U.autreVp.BackgroundTransparency = 1
	U.autreVp.Position, U.autreVp.Size = UDim2.fromOffset(4, 2), UDim2.new(1, -8, 1, -16)
	U.autreVp.ZIndex = 5
	U.autreVp.Parent = U.autre
	U.autreTxt = texte(U.autre, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 4, 1, -2), Size = UDim2.new(1, -8, 0, 15), Text = "KNIFE", TextScaled = true, ZIndex = 6 }, 1.2)
	tailleMax(U.autreTxt, 13, 7)
	U.autreCadenas = S.dessin(U.autre, "cadenas", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -5, 0, 5), Size = UDim2.fromOffset(18, 18), ZIndex = 6, Visible = false })
	U.autre.Activated:Connect(function()
		local genre, x = onglet, U.autreId
		if not x or genre == "caisses" or genre == "titres" then return end
		local g = autreGenre(genre)
		selection[g] = x
		changerOnglet(g)
	end)
	-- (LOBBY v5) les COULEURS du skin, sous l'arme : pastilles cliquables (aperçu sur l'arme, même sans la posséder) ;
	-- elles défilent de côté s'il y en a beaucoup (le user en fera pour tous les skins)
	U.hCouleurs = U.court and 42 or (S.tactile() and 46 or 38)
	U.couleurs = S.defilante(h, { Name = "CouleursSkin", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, -(yNom + 40 + 6)),
		Size = UDim2.new(1, -24, 0, U.hCouleurs + 6), Visible = false, ZIndex = 3, ScrollBarThickness = 0 }, true)
	S.marge(U.couleurs, 3, 4, 3, 4)
	local lc = S.liste(U.couleurs, 10, true)
	lc.VerticalAlignment = Enum.VerticalAlignment.Center
	U.sigCouleurs = ""
	U.yVue = yNom + 40 + 4
	-- vue 3D qui tourne (glisser pour la tourner)
	local vp = Instance.new("ViewportFrame")
	vp.Position = UDim2.fromOffset(10, 30)
	vp.BackgroundTransparency = 1
	vp.Active = true
	vp.Parent = h
	U.vp = vp
	U.vpSecours = titre(h, "", { Position = UDim2.fromOffset(10, 30), TextScaled = true, Visible = false })
	tailleMax(U.vpSecours, 30, 10)
	placerVue(false)
	local aide = texte(h, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 10), Size = UDim2.fromOffset(150, 16), Text = "DRAG TO SPIN", TextSize = 12,
		TextTransparency = 0.25, TextXAlignment = Enum.TextXAlignment.Right }, 1)
	aide.ZIndex = 3
	aide.Visible = not U.court
	-- la vitrine de l'arme choisie (animations, sons, finishers) : bouton PREVIEW (« APERÇU »). (LOBBY v5) C'est le SEUL
	-- chemin vers la vitrine depuis l'inventaire (un clic sur une carte la choisit, un tap sur l'arme la fait tourner)
	U.bApercu = bouton("Bleu", h, "PREVIEW", { Name = "Apercu", Position = UDim2.fromOffset(12, 10), Size = UDim2.fromOffset(S.tactile() and 150 or 136, hB),
		TextSize = 19, ZIndex = 4 })
	U.bApercu.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if id and genre ~= "caisses" then ouvrirVitrine(genre, id) end
	end)
	-- (2026-12-19, DOUBLONS ET ÉCHANGES) VENDRE un doublon (on en garde toujours un) ; prix : LobbyCommun C.prixVente
	U.bVendre = bouton("Or", h, "SELL", { Name = "Vendre", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -12, 0, 32),
		Size = UDim2.fromOffset(S.tactile() and 170 or 150, hB), TextSize = 18, ZIndex = 4, Visible = false })
	if U.court then -- (téléphone) à droite d'EQUIP : en haut il recouvrait PREVIEW et l'arme
		U.bVendre.Parent = U.rangee
		U.bVendre.AnchorPoint, U.bVendre.Position, U.bVendre.Size = Vector2.zero, UDim2.new(0.5, 5, 0, 0), UDim2.new(0.5, -5, 1, 0)
		U.bVendre.TextScaled = true
		tailleMax(U.bVendre, 18, 9)
	end
	U.bVendre.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if occupe or not id or genre == "caisses" then return end
		local g = partie(genre, id)
		local prix = C.prixVente(g, id)
		local n = nombre(genre, id)
		if not prix or n < 2 or n - Et.lies(g, id) < 1 then return end
		P.confirmer("SELL A DUPLICATE?", "Sell 1 " .. string.upper(nomObjet(genre, id)) .. " for " .. C.formater(prix) .. " coins?\nYou will keep " .. (n - 1) .. ".",
			"SELL", function()
				task.spawn(function()
					while occupe do task.wait() end -- (2026-12-23) une vente confirmée n'est jamais perdue : elle attend la précédente
					occupe = true
					desactiver(U.bVendre, true, "...")
					local ok, res = Et.action("VendreDoublon", g, id)
					occupe = false
					if ok then
						S.son("Lot_Pieces")
						P.toast("+" .. C.formater(prix) .. " COINS", true)
					else
						P.toast(tostring(res or "Error"), false)
					end
					majTout()
				end)
			end)
	end)
	-- boutons (un seul visible à la fois, sauf le HOLLYQUILL : EQUIP + EQUIP BOTH, et une couleur en mode testeur :
	-- BUY / GET <BASE> FIRST + EQUIP)
	local taille = S.tactile() and 20 or 22
	U.bEquiper, U.sEquiper = boutonDans("Vert", U.rangee, "EQUIP", nil, taille)
	U.bEquipe, U.sEquipe = boutonDans("Gris", U.rangee, "EQUIPPED", nil, taille)
	U.bAller, U.sAller = boutonDans("Bleu", U.rangee, "SEE CRATES", nil, taille)
	U.bVerrou, U.sVerrou = boutonDans("Gris", U.rangee, "LOCKED", nil, taille)
	U.bLesDeux, U.sLesDeux = boutonDans("Or", U.rangee, "EQUIP BOTH", nil, taille)
	-- (LOBBY v5) couleur pas à lui : BUY  R$ 10 (il a le skin de base) ou GET <BASE> FIRST (il ne l'a pas)
	U.bAcheter, U.sAcheter = boutonDans("Vert", U.rangee, "BUY  R$ 10", nil, taille)
	U.bBase, U.sBase = boutonDans("Bleu", U.rangee, "GET IT", nil, taille)
	desactiver(U.bEquipe, true, "EQUIPPED")
	desactiver(U.bVerrou, true, "LOCKED")
	U.bEquiper.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if not id or genre == "caisses" then return end
		-- (2026-12-23) cliquer vite : le dernier skin choisi gagne toujours (le serveur traite les demandes dans l'ordre) ;
		-- un double clic sur le même skin ne compte qu'une fois
		if (enRoute[genre] or equipe(genre)) == id or not equipable(genre, id) then return end
		enRoute[genre] = id
		desactiver(U.bEquiper, true, "...")
		local ok, msg = equiper(genre, id)
		if enRoute[genre] ~= id then return end -- un autre choix est parti depuis
		enRoute[genre] = nil
		if ok then
			P.toast("EQUIPPED: " .. string.upper(nomObjet(genre, id)), true)
		else
			P.toast(tostring(msg or "Error"), false)
		end
		majTout()
	end)
	-- HOLLYQUILL (bundle) : le Sheriff ET son couteau ; (2027-01-01) bundle en deux objets : cette arme ET son autre moitié
	U.bLesDeux.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if not id or genre == "caisses" then return end
		local veut = { [genre] = id, [autreGenre(genre)] = autreMoitie(genre, id) or id }
		if enRoute.sheriff == veut.sheriff and enRoute.couteau == veut.couteau then return end
		enRoute.sheriff, enRoute.couteau = veut.sheriff, veut.couteau
		desactiver(U.bLesDeux, true, "...")
		local ok, msg = true, nil
		for _, g in ipairs({ "sheriff", "couteau" }) do
			if ok and enRoute[g] == veut[g] and equipe(g) ~= veut[g] and equipable(g, veut[g]) then ok, msg = equiper(g, veut[g]) end
		end
		local remplace = enRoute.sheriff ~= veut.sheriff or enRoute.couteau ~= veut.couteau -- un autre choix est parti depuis
		if enRoute.sheriff == veut.sheriff then enRoute.sheriff = nil end
		if enRoute.couteau == veut.couteau then enRoute.couteau = nil end
		if remplace then return end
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
		if aller and aller.nom then ctx.ouvrir(aller.nom, aller.args) end
	end)
	-- (LOBBY v5) BUY d'une couleur : la fenêtre d'achat de Roblox (le serveur la livre ; le héros passe tout seul à EQUIP)
	U.bAcheter.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if not id or genre == "caisses" or U.bAcheter:GetAttribute("Desactive") == true then return end
		task.spawn(function()
			local ok, msg = acheterCouleur(id)
			if not ok and msg then P.toast(tostring(msg), false) end
		end)
	end)
	-- (LOBBY v5) GET <BASE> FIRST : là où on obtient le skin de base (caisses, passe...) ; sinon on montre la base
	U.bBase.Activated:Connect(function()
		local genre = onglet
		local id = selection[genre]
		if not id or genre == "caisses" then return end
		local info = infoCouleur(id)
		if not info then return end
		local _, aller = commentObtenir(id, genre)
		if aller and aller.nom then
			ctx.ouvrir(aller.nom, aller.args)
		else
			selectionner(genre, info.base)
		end
	end)
	-- glisser pour tourner (souris ou doigt) ; (LOBBY v5) un simple tap n'ouvre plus la vitrine (bouton PREVIEW)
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

-- montre un seul support de bouton (ou deux : HOLLYQUILL, couleur en mode testeur)
local function montrerBoutons(gauche, droite)
	-- (2027-01-01) au téléphone il n'y a la place que de deux boutons : un doublon à vendre passe avant EQUIP BOTH
	if U.court and droite == U.sLesDeux and U.bVendre.Visible then droite = nil end
	for _, s in ipairs({ U.sEquiper, U.sEquipe, U.sAller, U.sVerrou, U.sLesDeux, U.sAcheter, U.sBase }) do
		s.Visible = (s == gauche or s == droite)
	end
	if droite then
		placer(gauche, "gauche")
		placer(droite, "droite")
	elseif gauche then
		placer(gauche, (U.court and U.bVendre.Visible) and "gauche" or "plein")
	end
	if U.court and droite then U.bVendre.Visible = false end
end

-- (LOBBY v5) les pastilles de couleur du héros : pleine = à lui ; voilée + cadenas = pas à lui ; contour blanc = celle
-- montrée ; point vert = l'équipée. Les boutons ne sont REFAITS que si la famille change (clic sur une autre carte) ;
-- sinon (couleur choisie, équipée, possédée) ils sont mis à jour SUR PLACE. (2026-12-13, retour du pilote) Détruire
-- la pastille cliquée pendant son propre clic laissait le clic « traverser » jusqu'au voile du panneau, qui fermait
-- l'inventaire : la pastille cliquée ne doit jamais disparaître sous le doigt.
local function majEtatPastillesHeros(genre, id)
	local eq = equipe(genre)
	for x, e in pairs(U.pastillesHeros or {}) do
		local choisi = x == id
		local aLui = possede(genre, x)
		e.trait.Thickness = choisi and 3 or 2
		e.trait.Color = choisi and BLANC or Color3.fromRGB(84, 94, 128)
		e.interieur.BackgroundTransparency = aLui and 0 or 0.45
		e.cadenas.Visible = not aLui
		e.point.Visible = aLui and x == eq
	end
end

local function majCouleursHeros(genre, id)
	local cle = CARTE_DE[genre] and CARTE_DE[genre][id]
	local liste = cle and membres(genre, cle) or nil
	local voulu = liste ~= nil and #liste > 1
	placerVue(voulu)
	U.couleurs.Visible = voulu
	-- structure = l'onglet et les membres de la famille (seule chose qui oblige à refaire les boutons)
	local sig = voulu and (genre .. ":" .. table.concat(liste, ",")) or ""
	if sig ~= U.sigCouleurs then
		U.sigCouleurs = sig
		U.pastillesHeros = {}
		for _, ch in ipairs(U.couleurs:GetChildren()) do
			if ch:IsA("GuiObject") then ch:Destroy() end
		end
		if voulu then
			local t = U.hCouleurs
			local tc = math.floor(t * 0.42)
			for i, x in ipairs(liste) do
				local b = S.bouton(U.couleurs, { Name = "Couleur_" .. x, LayoutOrder = i, Size = UDim2.fromOffset(t, t), Text = "", AutoButtonColor = false,
					BackgroundColor3 = encre(), BackgroundTransparency = 0.15, ZIndex = 4 })
				rond(b)
				local trait = S.contour(b, 2, Color3.fromRGB(84, 94, 128), 0)
				local p = rond(S.cadre(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.72, 0.72),
					BackgroundColor3 = couleurPastille(x, genre), ZIndex = 5 }))
				local g = Instance.new("UIGradient")
				g.Rotation = 90
				g.Color = ColorSequence.new(BLANC, Color3.fromRGB(170, 170, 170))
				g.Parent = p
				local cadenas = S.dessin(b, "cadenas", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, 1, 1, 1), Size = UDim2.fromOffset(tc, tc), ZIndex = 6,
					Visible = false })
				local pt = rond(S.cadre(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), Size = UDim2.fromOffset(12, 12),
					BackgroundColor3 = VERT, ZIndex = 6, Visible = false }))
				S.contour(pt, 1.5, encre(), 0)
				U.pastillesHeros[x] = { bouton = b, trait = trait, interieur = p, cadenas = cadenas, point = pt }
				b.Activated:Connect(function()
					if selection[genre] ~= x then selectionner(genre, x) end
				end)
			end
		end
	end
	if voulu then majEtatPastillesHeros(genre, id) end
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
		-- (2026-12-23, textures_v7) texture pas encore là : elle passe devant toutes les autres, et l'arme d'avant reste 0,35 s au
		-- plus ; ensuite la nouvelle arrive dans sa teinte de base. On clique vite : seule la dernière choisie est montrée.
		local modele = genreModele(genre)
		local function montrer()
			if tourne.cle ~= cle then return end
			tourne.angle = 25
			tourne.etat = S.apercuArme(U.vp, modele, id, { recul = 1.04, angle = tourne.angle })
			U.vpSecours.Visible = tourne.etat == nil
			U.vpSecours.Text = string.upper(nomObjet(genre, id))
			-- (LOBBY v5) l'arme choisie arrive avec un petit rebond (on voit que le clic l'a choisie) ; S.apercuArme vide la
			-- vue (ClearAllChildren) : l'échelle se refait à chaque fois
			local ech = Instance.new("UIScale")
			ech.Scale = 0.9
			ech.Parent = U.vp
			S.tween(ech, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
		end
		if tourne.etat == nil or Pret.pret(modele, id) then
			Pret.demander(modele, id, 1)
			montrer()
		else
			task.spawn(function()
				Pret.attendre(modele, id, 0.35)
				montrer()
			end)
		end
		Pret.famille(id, modele) -- (ses couleurs : le prochain clic, sans doute)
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
	local coul = infoCouleur(id) -- (LOBBY v5) nil si ce n'est pas une couleur
	-- l'autre arme qu'EQUIP BOTH équipe : la même id (HOLLYQUILL : un objet, deux armes), ou (2027-01-01) l'autre moitié si elle est à lui
	local moitie = autreMoitie(genre, id)
	local autreId = (moitie and equipable(autreGenre(genre), moitie) and moitie) or (o ~= nil and o.bundle == true and id) or nil
	U.bApercu.Visible = vitrineDispo()
	U.nom.Text = string.upper(nomObjet(genre, id))
	U.bundle.Visible = (o ~= nil and o.bundle == true) or (moitie ~= nil and coul == nil)
	U.bundleNb.Visible = moitie ~= nil and coul == nil
	if moitie then
		U.bundle.Text = "BUNDLE" -- (son nom est juste au-dessus)
		U.bundleNb.Text = tostring(C.moitiesBundle(Et.possede, id) or 0) .. "/2"
	else
		U.bundle.Text = "BUNDLE: SHERIFF + KNIFE"
	end
	-- la petite carte de l'autre moitié
	U.autreId = moitie
	U.autre.Visible = moitie ~= nil
	U.nom.Size = UDim2.new(1, moitie and -(32 + U.lAutre + 6) or -32, 0, U.nom.Size.Y.Offset)
	if moitie then
		local g = autreGenre(genre)
		if U.autreCle ~= moitie then
			U.autreCle = moitie
			Pret.demander(genreModele(g), moitie, 2)
			local e = S.apercuArme(U.autreVp, genreModele(g), moitie)
			if e then -- (cette vue est basse et large : l'arme la remplit, au lieu de tenir dans sa hauteur)
				local t, v = math.tan(math.rad(e.cam.FieldOfView / 2)) * 2, U.autreVp.AbsoluteSize
				e.d = math.max(e.taille.Y / t, e.taille.Z / (t * math.max(1, v.X / math.max(1, v.Y)))) * 1.14 + e.taille.X / 2
				e.placer(g == "couteau" and 12 or 18)
			end
			U.autreTrait.Color = r.couleur
		end
		U.autreTxt.Text = g == "couteau" and "KNIFE" or "SHERIFF"
		local aLui = possede(g, moitie)
		U.autreCadenas.Visible = not aLui
		U.autreVp.ImageTransparency = aLui and 0 or 0.25
	end
	majCouleursHeros(genre, id)
	-- (LOBBY v5) prix d'une couleur qui n'est pas à lui
	local prix = coul ~= nil and not coul.aMoi
	U.prix.Visible = prix
	if prix then U.prixTxt.Text = "R$ " .. tostring(coul.prix) end
	-- détail de la carte choisie : marque d'exemplaire (HOLLYQUILL possédé) ou HOW TO GET (pas à lui ; une couleur qu'il
	-- ne peut pas vraiment utiliser : son prix, ou le skin de base qu'il lui faut)
	local m = marque(id, genre)
	U.marque.Visible = m ~= nil
	U.marque.Text = m or ""
	-- (2026-12-19) exemplaires possédés et vente d'un doublon
	local nEx = nombre(genre, id)
	U.qte.Visible = nEx >= 2
	if nEx >= 2 then U.qteTxt.Text = "x" .. nEx end
	local prixV = C.prixVente(partie(genre, id), id)
	-- (2026-12-23) skin de la première caisse : il reste sur ce compte (ni échange ni vente), et on le dit
	local lies = Et.lies(partie(genre, id), id)
	if lies > 0 and lies >= nEx and m == nil then
		U.marque.Visible = true
		U.marque.Text = "A GIFT: IT CAN'T BE TRADED OR SOLD"
	end
	U.bVendre.Visible = prixV ~= nil and nEx >= 2 and nEx - lies >= 1
	if U.bVendre.Visible then desactiver(U.bVendre, occupe, occupe and "..." or ("SELL  +" .. C.formater(prixV))) end
	local voir = ((not peut) or (coul ~= nil and not coul.ok)) and m == nil
	local comment, aller = "", nil
	if voir then comment, aller = commentObtenir(id, genre) end
	local sansBase = coul ~= nil and coul.aMoi and not coul.aBase -- (couleur à lui, mais pas le skin de base)
	U.commentTitre.Text = sansBase and "OWNED" or "HOW TO GET:"
	U.commentTitre.TextColor3 = sansBase and VERT or OR
	U.commentTitre.Visible = voir and not U.court
	U.comment.Visible = voir
	if U.court then placerVue(U.couleurs.Visible, voir or U.marque.Visible) end
	U.comment.Text = comment
	-- boutons (attente = CE skin est en train d'être équipé ; les autres restent cliquables)
	local attente = enRoute[genre] == id
	if autreId and peut and (coul == nil or coul.ok) then
		local autre = autreGenre(genre)
		local autreFait = equipe(autre) == autreId or not equipable(autre, autreId)
		if estEquipe and autreFait then
			montrerBoutons(U.sEquipe)
		elseif estEquipe then
			montrerBoutons(U.sEquipe, U.sLesDeux)
		else
			montrerBoutons(U.sEquiper, U.sLesDeux)
		end
		desactiver(U.bLesDeux, attente, attente and "..." or "EQUIP BOTH")
		desactiver(U.bEquiper, attente, attente and "..." or "EQUIP")
	elseif estEquipe then
		montrerBoutons(U.sEquipe)
	elseif coul and not coul.ok then
		-- (LOBBY v5) une couleur pas (vraiment) à lui : BUY  R$ 10, ou il lui faut d'abord le skin de base. En mode
		-- testeur (tout débloqué) : EQUIP en plus, le vrai parcours d'achat reste visible (pour le tester)
		local principal
		if coul.aBase then
			principal = U.sAcheter
			local achatEnCours = os.clock() < achat.jusqua
			desactiver(U.bAcheter, achatEnCours or not coul.peutAcheter, achatEnCours and "..." or ("BUY  R$ " .. tostring(coul.prix)))
		else
			principal = U.sBase
			desactiver(U.bBase, false, "GET " .. string.upper(coul.nomBase) .. " FIRST")
		end
		if peut then
			montrerBoutons(principal, U.sEquiper)
			desactiver(U.bEquiper, attente, attente and "..." or "EQUIP")
		else
			montrerBoutons(principal)
		end
	elseif peut then
		montrerBoutons(U.sEquiper)
		desactiver(U.bEquiper, attente, attente and "..." or "EQUIP")
	elseif aller and aller.nom then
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
	U.testeur = etiquette(coin, "TESTER MODE: everything unlocked", ORANGE, { LayoutOrder = 1, Visible = false, ZIndex = 5 })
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
	U.titres = S.cadre(zone, { Name = "Titres", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	if ctx.modules.Titres then ctx.modules.Titres.construire(U.titres, ctx) end
	for _, genre in ipairs({ "sheriff", "couteau", "caisses" }) do
		local g = S.defilante(zone, { Position = UDim2.new(0.4, 8, 0, 0), Size = UDim2.new(0.6, -8, 1, 0), Visible = false })
		S.marge(g, 6, 8, 10, 8)
		-- (2026-12-21) téléphone : cartes un peu plus petites, 4 par ligne au lieu de 3 avec un grand vide sur les côtés
		local tel = S.Ecran.telephone()
		local gl = S.grille(g, tel and UDim2.fromOffset(142, 170) or UDim2.fromOffset(148, 178), tel and UDim2.fromOffset(10, 10) or UDim2.fromOffset(12, 12))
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
	-- (2026-12-31) des couteaux viennent de sortir : NEW sur l'onglet KNIFE, jusqu'à ce qu'il l'ouvre
	local neuf = Et.nouveau("COUTEAUX")
	if U.couteauxNeufs ~= neuf then
		U.couteauxNeufs = neuf
		U.barre.badge(2, neuf and "NEW" or nil)
	end
	if neuf and onglet == "couteau" and P.ouvert() == "inventaire" then Et.vuNouveau("COUTEAUX") end
	U.testeur.Visible = Et.etat.tout == true
	U.compte.Visible = onglet ~= "caisses" and onglet ~= "titres"
	if onglet == "titres" then
		if ctx.modules.Titres then ctx.modules.Titres.maj() end
		return
	end
	if onglet == "caisses" then
		majCaisses()
		return
	end
	-- « OWNED x / y » : chaque skin compte (chaque couleur aussi), seulement ceux qui sont installés
	local total, aMoi = 0, 0
	for x in pairs(CARTE_DE[onglet]) do
		if Et.installe(x) then
			total += 1
			if possede(onglet, x) then aMoi += 1 end
		end
	end
	U.compteNb.Text = tostring(aMoi) .. " / " .. tostring(total)
	-- la sélection doit être montrable (installée, et dans cet onglet)
	local sel = selection[onglet]
	if not sel or not Et.installe(sel) or not CARTE_DE[onglet][sel] then selection[onglet] = equipe(onglet) end
	for _, c in pairs(cartes[onglet]) do majCarte(c, selection[onglet]) end
	majHeros()
end

selectionner = function(genre, id)
	selection[genre] = id
	majTout()
end

changerOnglet = function(nom, depuisBarre)
	if not table.find(GENRES, nom) then nom = "sheriff" end
	onglet = nom
	if not depuisBarre then
		synchro = true
		U.barre.choisir(table.find(GENRES, nom) or 1)
		synchro = false
	end
	local caisses, titres = nom == "caisses", nom == "titres"
	U.heros.Visible = not caisses and not titres
	U.vide.Visible = false
	U.herosCaisse.Visible = caisses
	U.titres.Visible = titres
	if caisses or titres then
		-- la vue 3D du héros d'arme sera refaite au retour sur SHERIFF / KNIFE
		tourne.cle = nil
		tourne.etat = nil
	end
	for genre, g in pairs(U.grilles) do g.Visible = (genre == nom) end
	if not caisses and not titres then assurerCartes(nom) end
	majTout()
end

-- (LOBBY v4) « où l'avoir » d'un objet (texte, { texte, nom du panneau, args } ou nil) : la vitrine s'en sert aussi
-- (args : id, genre "sheriff" | "couteau")
M.commentObtenir = commentObtenir
-- (LOBBY v5) COULEURS DE SKIN : la même règle pour la vitrine et les autres menus
-- M.baseDe(id)               -> id du skin de base d'une couleur, ou nil
-- M.famille(id, genre)       -> { base, couleur1, ... } (installées) ; { id } si ce skin n'a pas de couleurs
-- M.couleur(id)              -> nil (pas une couleur) ou { id, base, nomBase, produit, prix, aMoi, aBase, ok, peutAcheter }
--                               (possession RÉELLE ; ok = il peut l'équiper pour de vrai)
-- M.acheterCouleur(id)       -> ok, message : la fenêtre d'achat Roblox (10 R$), jamais sans la base (peut attendre)
-- M.achatEnCours()           -> true pendant 1,5 s après un BUY (le bouton affiche « ... »)
-- M.couleurPastille(id, genre) -> Color3 de sa pastille
M.baseDe = function(id) return baseDe(id) end
M.famille = function(id, genre) return famille(id, genre) end
M.couleur = function(id) return infoCouleur(id) end
M.acheterCouleur = function(id) return acheterCouleur(id) end
M.achatEnCours = function() return os.clock() < achat.jusqua end
M.couleurPastille = function(id, genre) return couleurPastille(id, genre) end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	-- cartes de chaque onglet, dans l'ordre du catalogue (le Classic en premier pour les couteaux) ; (LOBBY v5) un skin
	-- de base et ses couleurs = une carte
	construireIds()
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
