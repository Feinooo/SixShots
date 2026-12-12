--[[
	SIX SHOTS — LOBBY : OUVERTURE DES CAISSES (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 2026-12-12 (LOBBY v2 « façon Arène ») ; v3 2026-12-12 (LOBBY v3, agent
	OUVERTURE : plus de suspense, révélation plus forte, attribut « Effets » des caisses v3, ouverture de 5 caisses
	d'un coup). Contrats : docs/lobby_v3/CONTRAT_OUVERTURE_V3.md + CONTRAT_CAISSES_V3.md. Notes :
	docs/lobby_v3/ouverture/COMPTE_RENDU.md.

	LE grand moment du jeu, en plein écran par-dessus les menus (ce n'est pas un panneau) :
	  1. la caisse 3D (ReplicatedStorage.LobbyCaisses.<id> ; la X2 prend le modèle de « base » ; sinon son image ;
	     sinon une caisse dessinée) TOMBE et rebondit, ses néons à sa couleur (attribut Effets) ;
	  2. SECOUSSES de plus en plus fortes et serrées (3 à 8 : plus c'est rare, plus il y en a), la tension monte
	     (LB_Caisse_Tension), les pièces Anim_* s'emballent. À la 1re secousse la lumière qui fuit par la fente est
	     blanche ; dès la 2e elle prend la VRAIE couleur de la rareté qui va sortir (jamais une autre : pas de faux
	     espoir) et grandit à chaque secousse, avec un « ting » de plus en plus aigu (LB_Fente_Note) ;
	  3. LEGENDARY et plus : la caisse se retient (tremble, rayons, la montée du son de révélation commence) ;
	  4. le couvercle saute (Caisse_Ouverture) : colonne de lumière depuis le fond de la caisse (Marqueur_Jaillissement),
	     onde de choc, éclats, étoiles aux points d'éclat ;
	  5. l'objet JAILLIT de la caisse en tournant vite, confettis / rayons couleur rareté, la rareté puis le nom
	     tombent avec un « pop » (LB_Texte_Pop), NEW! ou DUPLICATE +220 COINS. HOLLYQUILL (LIMITED) : son écran complet
	     (dégradé rouge / or / vert, neige, carillons, marque « CHRISTMAS 2026  #37 / 100 », EQUIP BOTH).
	  On passe l'animation en touchant l'écran (ou Échap) à tout moment (après 0,35 s).
	LOT (« OPEN ALL ») : 2 à 5 caisses ensemble : elles tombent, tremblent ensemble, s'ouvrent l'une après l'autre en
	  accélérant, la meilleure en dernier (LEGENDARY et plus : elle se retient d'abord ; LIMITED : son écran complet),
	  puis le RÉCAPITULATIF (rareté, NEW! ou doublon -> pièces, numéro du HOLLYQUILL, EQUIP).
	Sons calés sur audio/lobby/SONS.md et audio/lobby_v3/ouverture/SONS.md. Les 5 sons v3 (Caisse_Choc,
	Caisse_Tension, Fente_Note, Caisse_Pop, Texte_Pop) ne sont joués que s'ils sont dans S.SONS ; sinon les sons v2
	prennent le relais (secousses calées sur LB_Caisse_Secousse).
	+ le bandeau doré « maya2093 unboxed HOLLYQUILL #37 / 100! » pour tout le serveur (événement « annonce »).

	API : M.jouer(res, opts) ; res = résultat de l'action Ouvrir { caisse, id, rarete, doublon, pieces, numero } ;
	        opts = { mode = "pieces" | "gratuite", cotesVues = bool } (facultatif).
	      M.jouerLot(liste, opts) ; liste = résultats de l'action OuvrirLot.
	      M.ouvrirLot(caisseId, n) -> ok, message : ouvre n (1..5) caisses POSSÉDÉES (action OuvrirLot) et joue le lot.
	      M.enCours() ; M.outils (caisse 3D v3 pour le menu des caisses : Effets, animations, projection, étoiles).
	Pendant un match (ou si une autre ouverture est à l'écran), l'ouverture attend son tour.

	v4 (2026-12-12, LOBBY v4, agent OUVERTURE ; contrat docs/lobby_v4/CONTRAT_OUVERTURE_V4.md, notes
	docs/lobby_v4/ouverture/COMPTE_RENDU.md) :
	  - LOTS (docs/lobby_v4/menage/FORMAT_LOTS.md) : une caisse peut donner des pièces, de l'XP ou une autre caisse
	    (res.lot = { t = "pieces" | "xp" | "caisse", n, id }). Même suspense, même couleur de rareté ; à la révélation,
	    l'ICÔNE du lot (pièces qui jaillissent en tournant comme une pièce lancée, médaille d'XP, la caisse gagnée en 3D)
	    à la place de l'arme ; pas de NEW / DUPLICATE ; « Added to your crates! » + bouton OPEN IT pour une caisse ;
	    les pièces filent vers le compteur. Un palier franchi grâce à l'XP s'annonce APRÈS la révélation
	    (M.differer : le bandeau du passe attend la fin de l'ouverture).
	  - suspense mieux rythmé : la serrure CÈDE (LB_Caisse_Declic, la caisse se fige, la lumière déborde, le son de la
	    tension se tait) 0,30 s avant le CLAC dès RARE ; volumes dosés selon la rareté (table DOSAGE) ;
	  - révélation plus forte, couleur de la rareté partout : socle de lumière sous l'objet, lueur aux bords de l'écran
	    (EPIC et plus), reflet qui balaie le nom, étincelles dès RARE ;
	  - bouton VIEW : la vitrine façon Valorant (module Vitrine) pour le skin qu'on vient d'avoir ;
	  - récapitulatif d'OPEN ALL plus lisible : les caisses s'effacent, chaque objet en grand sur sa lumière, une carte
	    claire par objet (nom, rareté, NEW! / +pièces / caisse ajoutée), le TOTAL gagné en haut, BEST! sur le meilleur ;
	  - fluide : les gerbes de particules sont étalées sur quelques images (jamais 100 cadres créés d'un coup).
	  M.differer(f) : lance f après l'ouverture en cours (ou tout de suite s'il n'y en a pas) ; M.debutDemande() /
	  M.finDemande() : une ouverture part au serveur (Caisses) ; M.outils.iconeLot / decrire (menu des caisses).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et, P

---------------------------------------------------------------------------
-- DA « Arène » : outils de Style avec un secours propre si l'un manque
---------------------------------------------------------------------------
local POLICE = Enum.Font.FredokaOne
local ENCRE = Color3.fromRGB(22, 24, 38)
local FOND = Color3.fromRGB(26, 30, 44)
local CARTE = Color3.fromRGB(40, 46, 66)
local VERT = Color3.fromRGB(110, 210, 40)
local BLEU = Color3.fromRGB(60, 140, 255)
local GRIS = Color3.fromRGB(176, 184, 206)
local PIECE = Color3.fromRGB(255, 200, 40)
local BLANC = Color3.new(1, 1, 1)
local COULEURS_BOUTON = { Vert = VERT, Bleu = BLEU, Or = Color3.fromRGB(255, 196, 40), Gris = Color3.fromRGB(74, 82, 108) }

local function appliquer(o, props)
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end

local function essayer(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	if ok then return r end
	warn("[LOBBY] Style : " .. tostring(r))
	return nil
end

local function trait(t, ep, couleur)
	local s = t:FindFirstChildOfClass("UIStroke")
	if not s then s = S.contourTexte(t, ep or 1.5, couleur or ENCRE, 0) end
	s.Thickness = ep or 1.5
	s.Color = couleur or ENCRE
	s.Transparency = 0
	return s
end

local function txt(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = POLICE
	trait(t, ep or 1.5)
	return t
end

local function panneau(parent, props)
	local f = essayer(S.panneauSombre, parent, props)
	if not f then
		f = S.cadre(parent, { BackgroundColor3 = FOND, BackgroundTransparency = 0.1 })
		S.arrondi(f, 16)
	end
	return appliquer(f, props)
end

local function bouton(genre, parent, texte, props)
	local b = essayer(S["bouton" .. genre], parent, texte, props)
	if not b then
		b = S.boutonAction(parent, texte, COULEURS_BOUTON[genre], props)
		b.Font = POLICE
		b.TextColor3 = genre == "Or" and ENCRE or BLANC
	end
	return b
end

local function griser(b, oui, texte)
	if type(S.desactiver) == "function" then
		local ok = pcall(S.desactiver, b, oui, texte)
		if ok then return end
	end
	if texte then b.Text = texte end
	b.AutoButtonColor = false
	b.BackgroundTransparency = oui and 0.5 or 0
	b.TextTransparency = oui and 0.4 or 0
end

---------------------------------------------------------------------------
-- RÉGLAGES DE LA MISE EN SCÈNE
---------------------------------------------------------------------------
local Z_SCENE = 70          -- au-dessus des panneaux (30-33), sous la confirmation (80) et le toast (90)
local Z_BANDEAU = 74        -- bandeau d'annonce d'un HOLLYQUILL
local Y_ANNONCE_LOBBY = 140 -- lobby : sous les pilules du haut (pièces, palier) et sous le bandeau de file du classé
local Y_ANNONCE_MATCH = 196 -- match : sous le classement du haut et le bandeau du HUD de combat
local BLANC_NEON = Color3.fromRGB(236, 242, 255)
local OR = Color3.fromRGB(255, 196, 70)
-- néons posés sur le couvercle (v1) ; en v2, tout nom qui finit par « _C » suit le couvercle
local SUIT_COUVERCLE = { Neon_Gemme = true, Neon_Bandes_C = true }
local SON_REVELE = {
	STANDARD = "Revele_Standard", UNCOMMON = "Revele_Uncommon", RARE = "Revele_Rare", EPIC = "Revele_Epic",
	LEGENDARY = "Revele_Legendary", MYTHIC = "Revele_Mythic", LIMITED = "Revele_Limited",
}
-- avance du son de révélation sur l'apparition de l'objet (s) : sa montée joue avant (audio/lobby/SONS.md)
local AVANCE_SON = { Revele_Legendary = 0.23, Revele_Mythic = 0.61, Revele_Limited = 0.80 }
-- par rang de rareté (1 = STANDARD ... 7 = LIMITED, 8 = SEASON 1 : ne sort d'aucune caisse, repli prévu) : parRang()
local NB_RAYONS = { 0, 0, 6, 8, 10, 12, 14, 14 }
local TREMBLEMENT = { 0, 2, 4, 7, 11, 15, 20, 18 }
local DELAI_BOUTONS = { 1.0, 1.0, 1.0, 1.15, 1.35, 1.6, 2.3, 1.8 }
-- instants du son LIMITED (depuis son début) : carillons et grosse cloche finale
local CARILLONS_LIMITED = { 1.094, 1.249, 1.388, 1.522, 1.700, 1.881, 2.061 }
local CLOCHE_LIMITED = 2.453
-- centre de la scène (hauteur, en fraction de l'écran) : la caisse, puis l'objet
local Y_CENTRE = 0.43
local REG = {
	T_SECOUSSE = 0.55,                                  -- 1re secousse (la caisse a atterri à 0,30)
	PAS_SECOUSSE = 0.40,                                -- 1er écart entre deux secousses, puis x 0,8 (au moins 0,14)
	NB_SECOUSSES = { 3, 3, 4, 5, 6, 7, 8, 8 },          -- par rang
	-- pause entre la dernière secousse et le CLAC ; LEGENDARY et plus : la caisse se retient (la montée du son de
	-- révélation commence pendant ce temps : 0,23 / 0,61 / 0,80 s avant l'objet, qui sort 0,15 s après le CLAC)
	-- (v4) RARE / EPIC : 0,40 / 0,44 (au lieu de 0,24 / 0,26) : la place du DÉCLIC (la serrure cède 0,30 s avant le
	-- CLAC, la caisse se fige, silence) ; STANDARD / UNCOMMON restent courts
	TENUE = { 0.22, 0.22, 0.40, 0.44, 0.42, 0.66, 0.86, 0.70 },
	DECALAGE_REV = 0.15,
	-- « ting » de la fente : la, si, do#, ré, mi, fa#, la (ré majeur) ; lot : la note de la rareté de chaque caisse
	FENTE_VITESSES = { 1, 1.1225, 1.2599, 1.3348, 1.4983, 1.6818, 2.0 },
	SKIP_MIN = 0.35,                                    -- on peut passer après 0,35 s (pas de double-clic accidentel)
}
local TYPES_ANIM = { rotation = true, oscillation = true, translation = true }
-- (v4) DOSAGE des sons selon le rang de la rareté (facteur de S.son ; 0,6 = le volume de base des LB_) : un objet
-- commun ne fait pas trembler les murs, un MYTHIC si
REG.DOSAGE = {
	OUVERTURE = { 0.44, 0.47, 0.51, 0.55, 0.58, 0.6, 0.6, 0.6 },  -- CLAC + whoosh du couvercle
	TENSION = { 0.42, 0.46, 0.52, 0.56, 0.6, 0.6, 0.6, 0.6 },     -- la tension sous les secousses
	CHOC = { 0.86, 0.88, 0.92, 0.96, 1.0, 1.0, 1.0, 1.0 },        -- x (0,55 -> 1,0) x 0,6 sur chaque secousse
	DECLIC = { 0, 0, 0.5, 0.56, 0.6, 0.5, 0.45, 0.5 },            -- la serrure cède (0 = pas de déclic ; MYTHIC et plus :
	                                                              -- plus bas, la montée du son de révélation arrive)
}
-- sons NEUFS de la v4 (audio/lobby_v4/ouverture) : joués s'ils sont dans S.SONS, sinon un son déjà en ligne
REG.SECOURS_V4 = { Lot_Pieces = "Doublon", Lot_XP = "Reclamer", Lot_Caisse = "Caisse_Choc", Recap_Carte = "Texte_Pop" }
REG.AVANCE_DECLIC = 0.30   -- LB_Caisse_Declic : son inspiration s'arrête 0,30 s après son début = le CLAC

local scene = nil      -- l'ouverture d'UNE caisse à l'écran
local sceneLot = nil   -- l'ouverture d'un LOT à l'écran
local attente = {}     -- ouvertures en attente : { res, opts } ou { lot, opts }
local mesNumeros = {}  -- numéros d'exemplaires sortis de MES caisses (pas de bandeau d'annonce pour moi)
local bandeauActuel = nil
local Diff = { enVol = 0, liste = {}, attente = false } -- (v4) ouvertures en route ; fonctions à lancer après
local fermer, jouerSuivante -- (déclarées plus bas)

---------------------------------------------------------------------------
-- SONS
---------------------------------------------------------------------------
local Son = {}

-- le son est-il installé ? (S.son jouerait un clic de secours à la place d'un son absent)
function Son.existe(nom)
	local id = S.SONS and S.SONS[nom]
	return type(id) == "string" and id ~= ""
end

-- joue un son sans jamais casser l'animation ; renvoie le Sound ou nil. volume = facteur (0,6 = le volume des LB_)
function Son.jouer(nom, vitesse, volume)
	local ok, s = pcall(S.son, nom, vitesse, volume)
	return ok and s or nil
end

-- son NEUF (v3) : joué s'il est installé, sinon le son de secours (ou rien)
function Son.neuf(nom, vitesse, volume, secours, vSecours, volSecours)
	if Son.existe(nom) then return Son.jouer(nom, vitesse, volume) end
	if secours then return Son.jouer(secours, vSecours or vitesse, volSecours or volume) end
	return nil
end

-- son NEUF de la v4 : joué s'il est installé, sinon son secours de SECOURS_V4 (ou rien)
function Son.v4(nom, vitesse, volume)
	return Son.neuf(nom, vitesse, volume, REG.SECOURS_V4[nom])
end

-- coupe un son (fondu court) ; le CLAC du couvercle masque la coupure
function Son.couper(s, duree)
	if not s then return end
	pcall(function()
		if duree and duree > 0 then
			S.tween(s, duree, { Volume = 0 })
			task.delay(duree, function() pcall(function() s:Stop() end) end)
		else
			s:Stop()
		end
	end)
end

local son = Son.jouer

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function infoRarete(id)
	return C.RARETE[id or ""] or C.RARETES[1]
end

local function parRang(t, rang)
	return t[math.clamp(math.floor(tonumber(rang) or 1), 1, #t)]
end

local function sonRevele(r)
	return SON_REVELE[r.id] or ((r.rang or 1) >= 6 and "Revele_Mythic") or "Revele_Standard"
end

-- couleur de la lumière d'une rareté (LIMITED : or ; son dégradé est peint à part)
local function lumiere(r)
	return r.id == "LIMITED" and OR or r.couleur
end

local function outBack(k)
	local c1 = 1.70158
	local c3 = c1 + 1
	return 1 + c3 * (k - 1) ^ 3 + c1 * (k - 1) ^ 2
end

-- couleurs d'un dégradé de rareté qui défilent (néons du LIMITED : rouge / or / vert sapin)
local function couleurDegrade(t, r)
	local d = (r and r.degrade) or (C.RARETE.LIMITED and C.RARETE.LIMITED.degrade)
	if not d or #d == 0 then return OR end
	local x = (t * 1.3) % #d
	local i = math.floor(x)
	return d[i + 1]:Lerp(d[(i + 1) % #d + 1], x - i)
end

local function nsq(...)
	local pts = {}
	local a = { ... }
	for i = 1, #a, 2 do table.insert(pts, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(pts)
end

---------------------------------------------------------------------------
-- (v4) LOTS : pièces, XP ou caisse qui sortent d'une caisse (docs/lobby_v4/menage/FORMAT_LOTS.md). Tout est lu avec
-- prudence : le code marche aussi avant le ménage du catalogue (C.LOT / C.estLot / C.nomEntree absents).
---------------------------------------------------------------------------
local Lots = {}

-- un id de lot ? (toujours « L_... », jamais un id de skin)
function Lots.estId(id)
	if type(id) ~= "string" then return false end
	if type(C.estLot) == "function" then
		local ok, r = pcall(C.estLot, id)
		if ok then return r == true end
	end
	return string.sub(id, 1, 2) == "L_"
end

-- la récompense d'un lot du catalogue (ou nil)
function Lots.recompense(id)
	local def = type(C.LOT) == "table" and C.LOT[id or ""] or nil
	return (type(def) == "table" and type(def.r) == "table") and def.r or nil
end

-- nom affiché d'une entrée (skin ou lot), en MAJUSCULES
function Lots.nom(id, r)
	if type(r) == "table" then return C.texteRecompense(r) end
	if type(C.nomEntree) == "function" then
		local ok, n = pcall(C.nomEntree, id)
		if ok and type(n) == "string" and n ~= "" then return n end
	end
	local o = C.OBJET[id or ""]
	if o then return string.upper(o.nom) end
	local rl = Lots.recompense(id)
	if rl then return C.texteRecompense(rl) end
	return string.upper(tostring(id or "?"))
end

-- ce qui est sorti : { lot = récompense ou nil, objet = skin ou nil, rarete = id de rareté, nom = texte }
function Lots.decrire(res)
	local id = res.id
	local lot = type(res.lot) == "table" and res.lot or nil
	if not lot and Lots.estId(id) then lot = Lots.recompense(id) or { t = "?" } end
	local o = (not lot) and C.OBJET[id or ""] or nil
	local def = type(C.LOT) == "table" and C.LOT[id or ""] or nil
	local rid = res.rarete or (type(def) == "table" and def.rarete) or (o and o.rarete) or "STANDARD"
	return { lot = lot, objet = o, rarete = rid, nom = Lots.nom(id, lot and lot.t ~= "?" and lot or nil) }
end

-- image du tas de pièces selon le montant (mêmes seuils que les cartes de Style)
function Lots.imagePieces(n)
	n = tonumber(n) or 0
	if n < 200 then return "pieces_1" elseif n < 500 then return "pieces_2" elseif n < 1500 then return "pieces_3"
	elseif n < 5000 then return "pieces_4" end
	return "pieces_5"
end

-- (v4) ouvertures parties au serveur : le bandeau du palier (XP d'un lot) attend leur réponse
function M.debutDemande()
	Diff.enVol += 1
end
function M.finDemande()
	Diff.enVol = math.max(0, Diff.enVol - 1)
end

---------------------------------------------------------------------------
-- PARTICULES 2D (sc = une scène : { effets, nbPart, fini })
---------------------------------------------------------------------------
-- o = { depart, arrivee (UDim2), couleur, taille, rond, duree, tour, fin (taille finale, x), transp, style }
local function particule(sc, o)
	if sc.fini or sc.nbPart > 180 then return end
	sc.nbPart += 1
	local taille = o.taille or 10
	local p = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = o.depart, Size = UDim2.fromOffset(taille, taille),
		BackgroundColor3 = o.couleur or BLANC, BackgroundTransparency = o.transp or 0, Rotation = math.random(0, 89) })
	if o.rond then S.arrondi(p, taille) end
	local duree = o.duree or 0.9
	local fin = o.fin or 0.3
	S.tween(p, duree, { Position = o.arrivee, BackgroundTransparency = 1, Rotation = p.Rotation + (o.tour or 180),
		Size = UDim2.fromOffset(taille * fin, taille * fin) }, o.style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.delay(duree + 0.05, function()
		p:Destroy()
		sc.nbPart -= 1
	end)
end

-- gerbe de n particules qui partent du point (cx, cy) (fractions de l'écran). (v4) Au-delà de 14, la gerbe est
-- étalée sur quelques images (14 par image) : jamais une rafale de créations qui fait sauter une image sur téléphone.
REG.PAR_IMAGE = 14
local function eclat(sc, n, couleurs, force, cx, cy)
	cx, cy = cx or 0.5, cy or Y_CENTRE
	local function un(i)
		local a = math.random() * math.pi * 2
		local d = (130 + math.random() * 330) * (force or 1)
		particule(sc, {
			depart = UDim2.fromScale(cx, cy), arrivee = UDim2.new(cx, math.cos(a) * d, cy, math.sin(a) * d),
			couleur = couleurs[(i % #couleurs) + 1], taille = math.random(6, 15), rond = (i % 3 == 0),
			duree = 0.55 + math.random() * 0.75, tour = math.random(-240, 240),
		})
	end
	for i = 1, math.min(n, REG.PAR_IMAGE) do un(i) end
	if n > REG.PAR_IMAGE then
		task.spawn(function()
			for i = REG.PAR_IMAGE + 1, n do
				if (i - 1) % REG.PAR_IMAGE == 0 then task.wait() end
				if sc.fini then return end
				un(i)
			end
		end)
	end
end

-- petite étincelle qui brille autour de l'objet (raretés LEGENDARY et plus)
local function etincelle(sc)
	local a = math.random() * math.pi * 2
	local d = 120 + math.random() * 280
	local x, y = math.cos(a) * d, math.sin(a) * d * 0.62
	particule(sc, { depart = UDim2.new(0.5, x, Y_CENTRE, y), arrivee = UDim2.new(0.5, x * 1.12, Y_CENTRE, y * 1.12 - 24),
		couleur = (math.random() < 0.5) and BLANC or sc.couleurEtincelle, taille = math.random(5, 11), duree = 0.75, tour = 90, fin = 0.1 })
end

-- flocon de neige (LIMITED, caisses « flocons »)
local function flocon(sc)
	local x = math.random()
	particule(sc, { depart = UDim2.new(x, 0, 0, -12), arrivee = UDim2.new(x, math.random(-70, 70), 1, 12), couleur = BLANC,
		transp = 0.1, taille = math.random(4, 10), rond = true, duree = 2.4 + math.random() * 1.8, tour = 0, fin = 0.9,
		style = Enum.EasingStyle.Linear })
end

---------------------------------------------------------------------------
-- EFFETS v3 : étoiles d'éclat, onde de choc, colonne de lumière, confettis, pièces, ambiance, lumière de la fente
---------------------------------------------------------------------------
local Fx = {}

local function rond(o)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = o
	return o
end

-- étoile à 4 branches qui scintille au point pos (fractions de sc.effets)
function Fx.etoile(sc, pos, couleur, taille, duree)
	if sc.fini or sc.nbPart > 180 or not pos then return end
	sc.nbPart += 1
	taille = taille or 26
	duree = duree or 0.5
	local f = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos.X, pos.Y), Size = UDim2.fromOffset(taille, taille),
		BackgroundTransparency = 1, Rotation = math.random(0, 45), ZIndex = 6 })
	for i = 0, 1 do
		local b = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = i == 0 and UDim2.new(1, 0, 0, 4) or UDim2.new(0, 4, 1, 0), BackgroundColor3 = couleur or BLANC, ZIndex = 6 })
		local g = Instance.new("UIGradient")
		g.Rotation = i == 0 and 0 or 90
		g.Transparency = nsq(0, 1, 0.5, 0, 1, 1)
		g.Parent = b
	end
	rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(7, 7),
		BackgroundColor3 = BLANC, ZIndex = 7 }))
	local ech = Instance.new("UIScale")
	ech.Scale = 0.1
	ech.Parent = f
	S.tween(ech, duree * 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	S.tween(f, duree, { Rotation = f.Rotation + 90 })
	task.delay(duree * 0.35, function()
		if f.Parent then S.tween(ech, duree * 0.65, { Scale = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In) end
	end)
	task.delay(duree + 0.05, function()
		f:Destroy()
		sc.nbPart -= 1
	end)
end

-- onde de choc : un anneau qui grandit et s'efface
function Fx.anneau(sc, pos, couleur, taille, duree)
	if sc.fini or not pos then return end
	duree = duree or 0.55
	local a = rond(S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos.X, pos.Y), Size = UDim2.fromOffset(40, 40),
		BackgroundTransparency = 1, ZIndex = 6 }))
	local tr = Instance.new("UIStroke")
	tr.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	tr.Thickness = 10
	tr.Color = couleur
	tr.Transparency = 0.05
	tr.Parent = a
	S.tween(a, duree, { Size = UDim2.fromOffset(taille, taille) }, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	S.tween(tr, duree, { Thickness = 1, Transparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.delay(duree + 0.05, function() a:Destroy() end)
end

-- colonne de lumière qui monte du point pos (le fond de la caisse) ; hauteur en fraction de l'écran
function Fx.colonne(sc, pos, couleur, largeur, hauteur)
	if sc.fini or not pos then return end
	hauteur = hauteur or 1.1
	local c = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(pos.X, pos.Y), Size = UDim2.fromOffset(largeur * 0.4, 0),
		BackgroundColor3 = couleur, BackgroundTransparency = 0.1, ZIndex = 4 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = nsq(0, 1, 0.55, 0.35, 1, 0)
	g.Parent = c
	local coeur = S.cadre(c, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(0.35, 1),
		BackgroundColor3 = BLANC, BackgroundTransparency = 0.2, ZIndex = 4 })
	g:Clone().Parent = coeur
	S.tween(c, 0.16, { Size = UDim2.new(0, largeur, hauteur, 0) }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.delay(0.22, function()
		if not c.Parent then return end
		S.tween(c, 0.6, { BackgroundTransparency = 1, Size = UDim2.new(0, largeur * 1.6, hauteur, 0) })
		S.tween(coeur, 0.5, { BackgroundTransparency = 1 })
	end)
	task.delay(0.9, function() c:Destroy() end)
end

-- confettis (rectangles qui volent, retombent en tournoyant) : lancés ici, animés par Fx.majConfettis à chaque image
function Fx.confettis(sc, pos, n, couleurs, force)
	if sc.fini or not pos then return end
	sc.confettis = sc.confettis or {}
	local function un(i)
		if sc.fini or #sc.confettis >= 90 then return end
		local w, h = math.random(8, 14), math.random(14, 22)
		local f = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos.X, pos.Y), Size = UDim2.fromOffset(w, h),
			BackgroundColor3 = couleurs[(i % #couleurs) + 1], ZIndex = 6 })
		local a = math.rad(math.random(-165, -15))
		local v = (420 + math.random() * 520) * (force or 1)
		table.insert(sc.confettis, { f = f, x = 0, y = 0, px = pos.X, py = pos.Y, vx = math.cos(a) * v, vy = math.sin(a) * v,
			r = math.random(0, 360), vr = math.random(-540, 540), w = w, h = h, ph = math.random() * 6, vie = 2.2 + math.random() * 0.8 })
	end
	-- (v4) étalés sur quelques images, comme les gerbes
	for i = 1, math.min(n, REG.PAR_IMAGE) do un(i) end
	if n > REG.PAR_IMAGE then
		task.spawn(function()
			for i = REG.PAR_IMAGE + 1, n do
				if (i - 1) % REG.PAR_IMAGE == 0 then task.wait() end
				un(i)
			end
		end)
	end
end

function Fx.majConfettis(sc, dt)
	local liste = sc.confettis
	if not liste or #liste == 0 then return end
	for i = #liste, 1, -1 do
		local c = liste[i]
		c.vie -= dt
		c.vy = math.min(c.vy + 1100 * dt, 240 + 70 * math.sin(c.ph)) -- (chute freinée qui flotte)
		c.vx *= math.exp(-dt * 1.6)
		c.x += c.vx * dt
		c.y += c.vy * dt
		c.r += c.vr * dt
		c.ph += dt * 9
		if c.vie <= 0 or not c.f.Parent then
			c.f:Destroy()
			table.remove(liste, i)
		else
			c.f.Position = UDim2.new(c.px, c.x, c.py, c.y)
			c.f.Rotation = c.r
			c.f.Size = UDim2.fromOffset(c.w * math.abs(math.cos(c.ph)) + 2, c.h)
			if c.vie < 0.5 then c.f.BackgroundTransparency = 1 - c.vie / 0.5 end
		end
	end
end

-- gerbe de pièces (caisses dont l'ambiance parle de pièces) ; couleur donnée = des douilles de cette couleur
function Fx.pieces(sc, pos, n, couleur)
	if sc.fini or not pos then return end
	for _ = 1, n do
		local p
		if couleur then
			p = S.cadre(sc.effets, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos.X, pos.Y), Size = UDim2.fromOffset(9, 22),
				BackgroundColor3 = couleur, ZIndex = 6 })
			S.arrondi(p, 4)
			S.contour(p, 2, ENCRE, 0)
		else
			p = S.icPiece(sc.effets, 26, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(pos.X, pos.Y), ZIndex = 6 })
		end
		local a = math.rad(math.random(-150, -30))
		local d = 140 + math.random() * 200
		S.tween(p, 0.45, { Position = UDim2.new(pos.X, math.cos(a) * d, pos.Y, math.sin(a) * d), Rotation = math.random(-200, 200) },
			Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		task.delay(0.45, function()
			if p.Parent then
				S.tween(p, 0.5, { Position = UDim2.new(pos.X, math.cos(a) * d * 1.2, pos.Y, math.sin(a) * d + 280) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			end
		end)
		task.delay(0.97, function() p:Destroy() end)
	end
end

-- une particule d'ambiance autour du point pos, selon l'attribut Effets (paillettes, braises, éclairs, flocons)
function Fx.ambiance(sc, pos, fx)
	if not pos or not fx then return end
	local choix = {}
	if fx.paillettes then table.insert(choix, "p") end
	if fx.braises then table.insert(choix, "b") end
	if fx.eclairs then table.insert(choix, "e") end
	if fx.neige then table.insert(choix, "n") end
	if #choix == 0 then return end
	local k = choix[math.random(1, #choix)]
	local dx = (math.random() - 0.5) * 220
	if k == "n" then
		flocon(sc)
	elseif k == "p" then
		particule(sc, { depart = UDim2.new(pos.X, dx, pos.Y, math.random(-20, 30)), arrivee = UDim2.new(pos.X, dx * 1.15, pos.Y, -120 - math.random() * 140),
			couleur = (math.random() < 0.4) and BLANC or fx.secondaire, taille = math.random(5, 10), duree = 1.1 + math.random() * 0.6, tour = 180, fin = 0.2 })
	elseif k == "b" then
		particule(sc, { depart = UDim2.new(pos.X, dx, pos.Y, math.random(-10, 30)), arrivee = UDim2.new(pos.X, dx + math.random(-60, 60), pos.Y, -100 - math.random() * 120),
			couleur = (math.random() < 0.5) and Color3.fromRGB(255, 150, 40) or Color3.fromRGB(255, 96, 36), taille = math.random(4, 8), rond = true,
			duree = 1.0 + math.random() * 0.7, tour = 0, fin = 0.1 })
	else
		particule(sc, { depart = UDim2.new(pos.X, dx, pos.Y, math.random(-60, 20)), arrivee = UDim2.new(pos.X, dx + math.random(-30, 30), pos.Y, math.random(-90, -30)),
			couleur = fx.secondaire, taille = math.random(10, 16), duree = 0.22, tour = 90, fin = 0.1 })
	end
end

-- la lumière qui fuit par la fente : un trait lumineux le long de la fente + un éventail de rayons
function Fx.creerFuite(parent, nb, z)
	local f = { rayons = {} }
	f.barre = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(0, 10), BackgroundColor3 = BLANC,
		BackgroundTransparency = 1, ZIndex = z, Visible = false })
	S.arrondi(f.barre, 5)
	local g = Instance.new("UIGradient")
	g.Transparency = nsq(0, 1, 0.15, 0.1, 0.85, 0.1, 1, 1)
	g.Parent = f.barre
	for j = 1, nb do
		local r = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(18, 0), BackgroundColor3 = BLANC,
			BackgroundTransparency = 1, ZIndex = z, Visible = false })
		local gr = Instance.new("UIGradient")
		gr.Rotation = 90
		gr.Transparency = nsq(0, 1, 0.7, 0.45, 1, 0.1)
		gr.Parent = r
		table.insert(f.rayons, { cadre = r, ecart = (j - 1) / math.max(1, nb - 1) - 0.5, larg = (j % 2 == 0) and 12 or 22, ph = j * 1.7 })
	end
	return f
end

-- a, b = bouts de la fente (fractions du parent) ; intensite 0..1,3 ; tout en « Scale » (le UIScale de l'écran
-- ne fausse rien) ; un rayon tourne autour de son centre : on place ce centre au bout du rayon
function Fx.majFuite(f, parent, a, b, intensite, couleur, t)
	local vis = a ~= nil and b ~= nil and intensite > 0.02
	f.barre.Visible = vis
	for _, r in ipairs(f.rayons) do r.cadre.Visible = vis end
	if not vis then return end
	local taille = parent.AbsoluteSize
	if taille.X < 2 or taille.Y < 2 then return end
	if b.X < a.X then a, b = b, a end -- (de gauche à droite : les rayons partent vers le haut)
	local W, H = taille.X, taille.Y
	local dx, dy = (b.X - a.X) * W, (b.Y - a.Y) * H
	local phi = math.deg(math.atan2(dy, dx))
	local i1 = math.clamp(intensite, 0, 1)
	local tr = 1 - i1 * 0.8
	f.barre.Position = UDim2.fromScale((a.X + b.X) / 2, (a.Y + b.Y) / 2)
	f.barre.Size = UDim2.new(math.sqrt(dx * dx + dy * dy) / W, 0, 0, 6 + 8 * math.clamp(intensite, 0, 1.3))
	f.barre.Rotation = phi
	f.barre.BackgroundColor3 = couleur:Lerp(BLANC, 0.35)
	f.barre.BackgroundTransparency = tr * 0.8
	for _, r in ipairs(f.rayons) do
		local u = 0.5 + r.ecart * 0.85
		local px, py = a.X + (b.X - a.X) * u, a.Y + (b.Y - a.Y) * u
		local theta = phi + r.ecart * 70
		local L = intensite * (0.17 - 0.12 * math.abs(r.ecart)) * (0.8 + 0.2 * math.sin(t * 13 + r.ph))
		local rad = math.rad(theta)
		r.cadre.Position = UDim2.fromScale(px + math.sin(rad) * L / 2 * H / W, py - math.cos(rad) * L / 2)
		r.cadre.Size = UDim2.new(0, r.larg * (0.7 + 0.5 * math.clamp(intensite, 0, 1.2)), L, 0)
		r.cadre.Rotation = theta
		r.cadre.BackgroundColor3 = couleur
		r.cadre.BackgroundTransparency = tr
	end
end

-- lueur douce (Marqueur_Lueur) : 3 disques de la couleur signature qui respirent
function Fx.creerLueur(parent, couleur, z)
	local l = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = z, Visible = false })
	for _, def in ipairs({ { 230, 0.9 }, { 150, 0.84 }, { 74, 0.72 } }) do
		rond(S.cadre(l, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(def[1], def[1]),
			BackgroundColor3 = couleur, BackgroundTransparency = def[2], ZIndex = z }))
	end
	local e = Instance.new("UIScale")
	e.Parent = l
	return { cadre = l, ech = e }
end

---------------------------------------------------------------------------
-- LUMIÈRE : halo (cercles concentriques), rayons qui tournent, éclair plein écran
---------------------------------------------------------------------------
local function creerHalo(sc)
	local h = S.cadre(sc.monde, { Name = "Halo", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE),
		Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 2 })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.75
	ech.Parent = h
	sc.halo, sc.haloEch, sc.haloCercles = h, ech, {}
	for i, def in ipairs({ { 820, 0.95 }, { 600, 0.91 }, { 430, 0.87 }, { 280, 0.82 } }) do
		local c = S.cadre(h, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(def[1], def[1]), BackgroundColor3 = BLANC_NEON, BackgroundTransparency = 1, ZIndex = i })
		S.arrondi(c, def[1])
		table.insert(sc.haloCercles, { cadre = c, transp = def[2] })
	end
end

local function teinterHalo(sc, couleur, force, duree)
	for _, e in ipairs(sc.haloCercles) do
		local tr = 1 - (1 - e.transp) * (force or 1)
		S.tween(e.cadre, duree or 0.15, { BackgroundColor3 = couleur, BackgroundTransparency = math.clamp(tr, 0, 1) })
	end
end

local function creerRayons(sc, n, couleur)
	sc.rayons = {}
	if n <= 0 then return end
	local conteneur = S.cadre(sc.monde, { Name = "Rayons", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE),
		Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 1 })
	for i = 1, n do
		local base = (i - 1) * 180 / n
		local r = S.cadre(conteneur, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(2200, (i % 2 == 0) and 30 or 64), BackgroundColor3 = couleur, BackgroundTransparency = 1, Rotation = base })
		local g = Instance.new("UIGradient")
		g.Transparency = nsq(0, 1, 0.5, 0.15, 1, 1)
		g.Parent = r
		table.insert(sc.rayons, { cadre = r, base = base })
	end
end

local function allumerRayons(sc, transparence, duree, couleur)
	for _, r in ipairs(sc.rayons) do
		local props = { BackgroundTransparency = transparence }
		if couleur then props.BackgroundColor3 = couleur end
		S.tween(r.cadre, duree or 0.3, props)
	end
end

local function flash(sc, couleur, force, duree)
	sc.flash.BackgroundColor3 = couleur
	sc.flash.BackgroundTransparency = 1 - (force or 0.8)
	S.tween(sc.flash, duree or 0.5, { BackgroundTransparency = 1 })
end

-- (v4) SOCLE DE LUMIÈRE : une nappe ovale de la couleur de la rareté sous l'objet révélé (il « se pose » dessus)
function Fx.socle(parent, couleur, pos, largeur, z)
	local s = S.cadre(parent, { Name = "Socle", AnchorPoint = Vector2.new(0.5, 0.5), Position = pos, Size = UDim2.fromOffset(largeur, largeur * 0.2),
		BackgroundTransparency = 1, ZIndex = z, Visible = false })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.2
	ech.Parent = s
	local couches = {}
	for i, def in ipairs({ { 1, 0.55 }, { 0.62, 0.35 }, { 0.3, 0.1 } }) do
		local c = S.cadre(s, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(def[1], def[1]),
			BackgroundColor3 = i == 3 and BLANC or couleur, BackgroundTransparency = 1, ZIndex = z })
		local coin = Instance.new("UICorner")
		coin.CornerRadius = UDim.new(0.5, 0)
		coin.Parent = c
		local g = Instance.new("UIGradient")
		g.Transparency = nsq(0, 1, 0.5, 0, 1, 1)
		g.Parent = c
		table.insert(couches, { cadre = c, transp = def[2] })
	end
	return { cadre = s, ech = ech, couches = couches }
end

function Fx.allumerSocle(so, duree)
	if not so then return end
	so.cadre.Visible = true
	S.tween(so.ech, duree or 0.4, { Scale = 1 }, Enum.EasingStyle.Back)
	for _, c in ipairs(so.couches) do S.tween(c.cadre, duree or 0.4, { BackgroundTransparency = c.transp }) end
end

-- (v4) LUEUR AUX BORDS DE L'ÉCRAN (EPIC et plus) : 4 bandes de la couleur de la rareté qui se fondent vers le centre
function Fx.bords(sc, couleur)
	local b = S.cadre(sc.fond, { Name = "Bords", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 })
	local liste = {}
	local defs = {
		{ UDim2.fromScale(0, 0), UDim2.fromScale(1, 0.2), 90 },             -- haut
		{ UDim2.fromScale(0, 0.8), UDim2.fromScale(1, 0.2), -90 },          -- bas
		{ UDim2.fromScale(0, 0), UDim2.fromScale(0.14, 1), 0 },             -- gauche
		{ UDim2.fromScale(0.86, 0), UDim2.fromScale(0.14, 1), 180 },        -- droite
	}
	for _, d in ipairs(defs) do
		local f = S.cadre(b, { Position = d[1], Size = d[2], BackgroundColor3 = couleur, BackgroundTransparency = 1, ZIndex = 2 })
		local g = Instance.new("UIGradient")
		g.Rotation = d[3]
		g.Transparency = nsq(0, 0.15, 1, 1)
		g.Parent = f
		table.insert(liste, f)
	end
	sc.bords = liste
end

function Fx.pulserBords(sc, force, duree)
	for _, f in ipairs(sc.bords or {}) do
		f.BackgroundTransparency = 1 - force
		S.tween(f, duree or 1.2, { BackgroundTransparency = 1 - force * 0.35 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	end
end

---------------------------------------------------------------------------
-- LA CAISSE EN 3D (ReplicatedStorage.LobbyCaisses.<id>) : attributs « Effets » et « Animations »
---------------------------------------------------------------------------
local function modeleSource(c)
	local dossier = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	return c and dossier and dossier:FindFirstChild(c.base or c.id) or nil
end

local function sousNomme(d, racine, nom)
	local a = d.Parent
	while a and a ~= racine do
		if a.Name == nom then return true end
		a = a.Parent
	end
	return false
end

-- longueur d'une boîte (cf, taille) le long d'une direction
local function etendue(cf, taille, dir)
	return math.abs(cf.RightVector:Dot(dir)) * taille.X + math.abs(cf.UpVector:Dot(dir)) * taille.Y + math.abs(cf.LookVector:Dot(dir)) * taille.Z
end

-- « Serrure » / « Couvercle » (quelle que soit la casse), sinon nil
local function normaliserSuit(s)
	if type(s) ~= "string" then return nil end
	local b = string.lower(s)
	if b == "serrure" then return "Serrure" end
	if b == "couvercle" then return "Couvercle" end
	return nil
end

-- ce que suit une pièce : attribut Suit, puis la Serrure (nom ou ancêtre), puis le couvercle (nom ou ancêtre
-- Couvercle, néons posés dessus, suffixe « _C ») ; nil = le corps
local function suitDe(d, m, nom)
	local s = normaliserSuit(d:GetAttribute("Suit"))
	if s then return s end
	if nom == "Serrure" or sousNomme(d, m, "Serrure") then return "Serrure" end
	if nom == "Couvercle" or sousNomme(d, m, "Couvercle") or SUIT_COUVERCLE[nom] == true or string.sub(nom, -2) == "_C" then
		return "Couvercle"
	end
	return nil
end

local function vecJson(v)
	if type(v) == "table" and tonumber(v[1]) and tonumber(v[2]) and tonumber(v[3]) then
		return Vector3.new(tonumber(v[1]), tonumber(v[2]), tonumber(v[3]))
	end
	return nil
end

local function couleurJson(v)
	local w = vecJson(v)
	if not w then return nil end
	return Color3.fromRGB(math.clamp(w.X, 0, 255), math.clamp(w.Y, 0, 255), math.clamp(w.Z, 0, 255))
end

-- attribut JSON « Effets » (caisses v3) : { couleur_signature, couleur_secondaire, couleur_neons_attente, eclats,
-- lueur, jaillissement, ambiance } ; tout est facultatif (caisses v2 : rien, on prend la couleur de la caisse)
local function lireEffets(src, c)
	local e = {}
	local brut = src and src:GetAttribute("Effets")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" then e = t end
	end
	local base = (c and c.couleur) or OR
	local fx = {
		v3 = next(e) ~= nil,
		signature = couleurJson(e.couleur_signature) or base,
		secondaire = couleurJson(e.couleur_secondaire) or base:Lerp(BLANC, 0.5),
		neons = couleurJson(e.couleur_neons_attente),
		eclats = {},
		lueur = type(e.lueur) == "string" and e.lueur or nil,
		jaillissement = type(e.jaillissement) == "string" and e.jaillissement or nil,
		ambiance = string.lower(type(e.ambiance) == "string" and e.ambiance or ""),
	}
	fx.neons = fx.neons or fx.signature:Lerp(BLANC, 0.25)
	if type(e.eclats) == "table" then
		for _, n in ipairs(e.eclats) do
			if type(n) == "string" then table.insert(fx.eclats, n) end
		end
	end
	-- l'ambiance est un texte libre (en français) : on y cherche des mots
	local a = fx.ambiance
	local function cherche(mots)
		for _, m in ipairs(mots) do
			if string.find(a, m, 1, true) then return true end
		end
		return false
	end
	fx.neige = cherche({ "flocon", "neige", "snow" })
	fx.paillettes = cherche({ "paillette", "scintill", "glitter" }) or not fx.v3
	fx.braises = cherche({ "braise", "ember", "étincelles de feu" })
	fx.confettis = cherche({ "confetti" })
	fx.pieces = cherche({ "pièce", "pieces", "coin" })
	fx.douilles = cherche({ "douille", "shell" })
	fx.eclairs = cherche({ "éclair", "eclair", "électri", "electri", "crépit" })
	return fx
end

-- attribut JSON « Animations » : [{ piece, pivot, axe | axe_roblox, type = "rotation" | "oscillation" | "translation",
-- angle, amplitude (facultatif), duree, vitesse, moment = "attente" | "secousses" | "ouverture", va_et_vient, suit,
-- phase (fraction de période), deplacement [x, y, z] }] ; une même pièce peut avoir plusieurs entrées (elles se
-- composent)
local function lireAnimations(src)
	local brut = src:GetAttribute("Animations")
	if type(brut) ~= "string" or brut == "" then return {} end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return {} end
	if t.piece ~= nil then t = { t } end
	local res = {}
	for _, a in ipairs(t) do
		local ty = type(a) == "table" and (a.type or "rotation") or nil
		if ty and type(a.piece) == "string" and TYPES_ANIM[ty] then
			local w = vecJson(a.axe or a.axe_roblox)
			table.insert(res, {
				piece = a.piece, pivot = a.pivot, type = ty,
				axe = (w and w.Magnitude > 0.001) and w.Unit or Vector3.yAxis,
				angle = tonumber(a.angle) or (ty == "rotation" and 360 or 20),
				amplitude = tonumber(a.amplitude),
				duree = tonumber(a.duree) or tonumber(a.duree_s),
				vitesse = tonumber(a.vitesse),
				moment = tostring(a.moment or "attente"),
				vaEtVient = a.va_et_vient == true,
				suit = normaliserSuit(a.suit),
				phase = tonumber(a.phase) or 0,
				deplacement = vecJson(a.deplacement) or Vector3.zero,
			})
		end
	end
	return res
end

-- nom de la pièce animée à laquelle appartient d (elle-même ou un ancêtre), ou nil
local function pieceAnimee(d, racine, noms)
	if noms[d.Name] then return d.Name end
	local a = d.Parent
	while a and a ~= racine do
		if noms[a.Name] then return a.Name end
		a = a.Parent
	end
	return nil
end

-- copie la caisse et range ses pièces : corps (fixe), couvercle (tourne), serrure (s'envole), néons (ceux de la
-- fente / de l'intérieur à part), marqueurs, pièces animées (groupées par pièce)
local function copierCaisse(src, couleurNeon)
	local m = Instance.new("Model")
	for _, ch in ipairs(src:GetChildren()) do
		local ok, copie = pcall(function() return ch:Clone() end)
		if ok and copie then copie.Parent = m end
	end
	local defs = lireAnimations(src)
	local noms, suitDef = {}, {}
	for _, a in ipairs(defs) do
		noms[a.piece] = true
		if a.suit then suitDef[a.piece] = a.suit end
	end
	local d3 = { modele = m, corps = {}, couvercle = {}, serrure = {}, neons = {}, neonsFente = {}, neonsCorps = {}, marqueurs = {}, groupes = {} }
	local partsAnim = {}
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("ProximityPrompt") or d:IsA("Sound") or d:IsA("ParticleEmitter")
			or d:IsA("JointInstance") or d:IsA("WeldConstraint") then
			-- (soudures enlevées : chaque pièce est placée à la main, le couvercle ne doit pas entraîner le corps)
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			local nom = d.Name
			if string.sub(nom, 1, 8) == "Marqueur" then
				d.Transparency = 1
				d3.marqueurs[nom] = d
			elseif d.Transparency < 0.99 then
				local e = { part = d, base = d.CFrame, transp = d.Transparency }
				local suit = suitDe(d, m, nom)
				local anim = pieceAnimee(d, m, noms)
				if anim then
					-- le champ « suit » de la déf d'animation passe avant les règles de nom
					e.suit = suitDef[anim] or suit
					partsAnim[anim] = partsAnim[anim] or {}
					table.insert(partsAnim[anim], e)
				elseif suit == "Serrure" then
					table.insert(d3.serrure, e)
				elseif suit == "Couvercle" then
					table.insert(d3.couvercle, e)
				else
					table.insert(d3.corps, e)
				end
				if string.sub(nom, 1, 5) == "Neon_" then
					d.Material = Enum.Material.Neon
					d.Color = couleurNeon or BLANC_NEON
					table.insert(d3.neons, d)
					if string.sub(nom, 1, 10) == "Neon_Fente" or string.sub(nom, 1, 14) == "Neon_Interieur" then
						table.insert(d3.neonsFente, d)
						if not d3.fentePart and string.sub(nom, 1, 10) == "Neon_Fente" then d3.fentePart = d end
					else
						table.insert(d3.neonsCorps, d)
					end
				end
			end
		end
	end
	-- pièces animées : pivot (marqueur nommé, sinon leur centre), axe et déplacement dans le repère du modèle
	local rot = src:GetPivot().Rotation
	local parPiece = {}
	for _, a in ipairs(defs) do
		local parts = partsAnim[a.piece]
		if parts and #parts > 0 then
			local somme = Vector3.zero
			for _, e in ipairs(parts) do somme += e.base.Position end
			local pivot = somme / #parts
			if type(a.pivot) == "string" then
				local mk = m:FindFirstChild(a.pivot, true)
				if mk and mk:IsA("BasePart") then
					pivot = mk.Position
				elseif mk and mk:IsA("Attachment") then
					pivot = mk.WorldPosition
				end
			end
			a.pivotMonde = pivot
			a.axeMonde = rot:VectorToWorldSpace(a.axe)
			a.depMonde = rot:VectorToWorldSpace(a.deplacement)
			local g = parPiece[a.piece]
			if not g then
				g = { parts = parts, defs = {} }
				parPiece[a.piece] = g
				table.insert(d3.groupes, g)
			end
			table.insert(g.defs, a)
			if a.moment ~= "attente" then g.mixte = true end
			-- geste bref aux secousses (rotation <= 0,3 s : loquets) : un par secousse, à partir de la 2e
			if a.moment == "secousses" and a.type == "rotation" and not a.vaEtVient and a.duree and a.duree <= 0.3 then
				d3.nbCrans = (d3.nbCrans or 0) + 1
				a.cran = d3.nbCrans
			end
		end
	end
	-- centre de la serrure (ses pièces, sinon les pièces animées qui la suivent) : son envol tourne autour
	local somme, n = Vector3.zero, 0
	for _, e in ipairs(d3.serrure) do
		somme += e.base.Position
		n += 1
	end
	if n == 0 then
		for _, g in ipairs(d3.groupes) do
			for _, e in ipairs(g.parts) do
				if e.suit == "Serrure" then
					somme += e.base.Position
					n += 1
				end
			end
		end
	end
	d3.centreSerrure = n > 0 and somme / n or nil
	return d3
end

-- repère de la caisse (centre, haut, avant, bas), charnière du couvercle (et son sens), fente, jaillissement,
-- lueur et points d'éclat (marqueurs v3)
local function reperer(d3, fx)
	local mk = d3.marqueurs
	local cfB, tailleB = d3.modele:GetBoundingBox()
	local centre = mk.Marqueur_Centre and mk.Marqueur_Centre.Position or cfB.Position
	local haut = Vector3.yAxis
	if mk.Marqueur_Dessous then
		local v = centre - mk.Marqueur_Dessous.Position
		if v.Magnitude > 0.05 then haut = v.Unit end
	end
	local avant = Vector3.zAxis -- (l'avant des caisses regarde +Z dans Roblox)
	if mk.Marqueur_Avant then
		local v = mk.Marqueur_Avant.Position - centre
		v -= haut * v:Dot(haut)
		if v.Magnitude > 0.05 then avant = v.Unit end
	end
	local lateral = haut:Cross(avant)
	local hauteur = math.max(0.5, etendue(cfB, tailleB, haut))
	local profondeur = math.max(0.5, etendue(cfB, tailleB, avant))
	d3.centre, d3.haut, d3.avant, d3.lateral, d3.hauteur = centre, haut, avant, lateral, hauteur
	d3.profondeur, d3.largeur, d3.tailleB = profondeur, math.max(0.5, etendue(cfB, tailleB, lateral)), tailleB
	d3.bas = mk.Marqueur_Dessous and mk.Marqueur_Dessous.Position or (centre - haut * (hauteur / 2))
	-- charnière : Marqueur_Charniere_A -> _B (sinon le bord arrière du haut)
	local A, B = mk.Marqueur_Charniere_A, mk.Marqueur_Charniere_B
	local milieu
	if A and B and (B.Position - A.Position).Magnitude > 0.05 then
		d3.pivot, d3.axe = A.Position, (B.Position - A.Position).Unit
		milieu = (A.Position + B.Position) / 2
	else
		d3.pivot, d3.axe = centre - avant * (profondeur / 2) + haut * (hauteur * 0.25), lateral
		milieu = d3.pivot
	end
	-- sens d'ouverture : le bord avant du couvercle doit MONTER (vérifié, quel que soit le sens de l'axe)
	local cc = centre + haut * (hauteur / 2) + avant * (profondeur * 0.25)
	if #d3.couvercle > 0 then
		local s = Vector3.zero
		for _, e in ipairs(d3.couvercle) do s += e.base.Position end
		cc = s / #d3.couvercle
	end
	local essai = (CFrame.new(d3.pivot) * CFrame.fromAxisAngle(d3.axe, math.rad(25)) * CFrame.new(-d3.pivot)) * cc
	d3.signe = ((essai - cc):Dot(haut) >= 0) and 1 or -1
	-- la fente (sans Neon_Fente) : à la hauteur de la charnière, sur la face avant
	d3.fenteBase = centre + haut * (milieu - centre):Dot(haut) + avant * (profondeur / 2)
	local function point(nom)
		local p = nom and mk[nom]
		return p and p.Position or nil
	end
	d3.jaillissement = point(fx and fx.jaillissement) or point("Marqueur_Jaillissement") or (centre + haut * (hauteur * 0.25))
	d3.lueur = point(fx and fx.lueur) or point("Marqueur_Lueur")
	d3.eclats = {}
	local listes = {}
	for _, n in ipairs(fx and fx.eclats or {}) do listes[n] = true end
	local parListe = next(listes) ~= nil
	for nom, p in pairs(mk) do
		if (parListe and listes[nom]) or (not parListe and string.sub(nom, 1, 15) == "Marqueur_Eclat_") then
			table.insert(d3.eclats, { pos = p.Position, couvercle = string.sub(nom, -2) == "_C" })
		end
	end
end

-- caméra 3/4 face, un peu plongeante (on voit l'intérieur s'allumer) ; la caisse ~ la moitié du cadre
local function cameraCaisse(d3, vp, recul)
	local cam = Instance.new("Camera")
	cam.FieldOfView = 34
	local d = (d3.tailleB.Magnitude / 2) / math.tan(math.rad(17)) * (recul or 1.6)
	local dir = (d3.avant + d3.lateral * 0.42 + d3.haut * 0.5).Unit
	local cible = d3.centre + d3.haut * (d3.hauteur * 0.1)
	cam.CFrame = CFrame.lookAt(cible + dir * d, cible, d3.haut)
	cam.Parent = vp
	vp.CurrentCamera = cam
	return cam
end

local function preparerCaisse3D(vp, c, fx, recul)
	local src = modeleSource(c)
	if not src then return nil end
	local d3 = copierCaisse(src, fx and fx.neons)
	if #d3.corps + #d3.couvercle == 0 then
		d3.modele:Destroy()
		return nil
	end
	reperer(d3, fx)
	if recul ~= false then cameraCaisse(d3, vp, recul) end
	d3.modele.Parent = vp
	d3.vp = vp
	return d3
end

-- va-et-vient : angle (oscillation : angle * sin(2 pi (t / duree + phase)), formule commune avec Monde.lua ;
-- « amplitude » la remplace si elle est donnée) ou fraction du déplacement (translation)
local function onde(a, s, duree)
	local x = 2 * math.pi * (s / math.max(duree, 0.05) + (a.phase or 0))
	if a.type == "translation" then return 0.5 * (1 - math.cos(x)) end
	return (a.amplitude or a.angle) * math.sin(x)
end

-- transformation d'une animation (repère d'origine du modèle) ; q = { tau (temps « attente », accéléré pendant les
-- secousses), sS (s depuis la 1re secousse, ou nil), sP (s depuis l'ouverture, ou nil), instants (secousses, s depuis
-- la 1re) } ; nil = pas encore
local function transformAnim(a, q)
	local ty, valeur = a.type, 0
	local cyclique = ty ~= "rotation" or a.vaEtVient
	if a.moment == "secousses" then
		local s = q.sS
		if not s then return nil end
		if a.cran and q.instants then
			-- geste bref (loquet qui claque) : à la 2e secousse, le suivant à la 3e...
			s -= q.instants[math.min(a.cran + 1, #q.instants)] or 0
			if s < 0 then return nil end
			valeur = a.angle * outBack(math.clamp(s / a.duree, 0, 1))
		elseif not cyclique then
			local k = math.clamp(s / (a.duree or 1.3), 0, 1)
			valeur = a.angle * (1 - (1 - k) ^ 2)
		else
			local amort = math.min(1, s / 0.25)
			if q.sP then amort *= math.exp(-q.sP * 4) end
			valeur = onde(a, s, a.duree or 0.5) * amort
		end
	elseif a.moment == "ouverture" then
		local s = q.sP
		if not s then return nil end
		if ty == "rotation" and not a.vaEtVient then
			valeur = a.angle * (1 - (1 - math.clamp(s / (a.duree or 0.55), 0, 1)) ^ 3)
		elseif ty == "translation" and not a.vaEtVient then
			valeur = outBack(math.clamp(s / (a.duree or 0.5), 0, 1))
		else
			valeur = onde(a, s, a.duree or 0.6) * math.exp(-s * 1.5)
		end
	else
		local tau = q.tau or 0
		if not cyclique then
			local v = a.vitesse or ((a.duree and a.duree > 0) and a.angle / a.duree)
				or (math.clamp(math.abs(a.angle) / 4, 15, 120) * (a.angle < 0 and -1 or 1))
			valeur = (tau * v) % 360
		else
			valeur = onde(a, tau, a.duree or 2)
		end
	end
	if ty == "translation" then
		return CFrame.new(a.depMonde * valeur)
	end
	return CFrame.new(a.pivotMonde) * CFrame.fromAxisAngle(a.axeMonde, math.rad(valeur)) * CFrame.new(-a.pivotMonde)
end

-- place toutes les pièces ; q = { w (roulis, rad), saut (0..1), ang (couvercle, rad), sP, sS, tau, racine (CFrame
-- d'ensemble : chute) } ; garde d3.glob / d3.globC (corps / couvercle) pour les projections
local function poserCaisse(d3, q)
	local w, saut = q.w or 0, q.saut or 0
	local glob = CFrame.new(d3.bas) * CFrame.fromAxisAngle(d3.avant, w) * CFrame.fromAxisAngle(d3.haut, w * 0.6)
		* CFrame.new(d3.haut * (saut * d3.hauteur * 0.14)) * CFrame.new(-d3.bas)
	if q.racine then glob = q.racine * glob end
	local rotC = CFrame.new(d3.pivot) * CFrame.fromAxisAngle(d3.axe, (q.ang or 0) * d3.signe) * CFrame.new(-d3.pivot)
	local globC = glob * rotC
	for _, e in ipairs(d3.corps) do e.part.CFrame = glob * e.base end
	for _, e in ipairs(d3.couvercle) do e.part.CFrame = globC * e.base end
	-- la serrure (et ce qui la suit) : avec le couvercle, puis elle s'envole au saut en tournant et s'efface
	local globS, fondu = globC, nil
	if q.sP then
		local s = math.min(q.sP, 0.7)
		local p0 = d3.centreSerrure or d3.centre
		local dep = d3.haut * (d3.hauteur * (2.6 * s - 4 * s * s)) + d3.avant * (d3.hauteur * 1.5 * s)
		local tour = CFrame.new(p0) * CFrame.fromAxisAngle(d3.lateral, s * 11) * CFrame.new(-p0)
		globS = glob * CFrame.new(dep) * tour
		fondu = math.clamp((s - 0.2) / 0.3, 0, 1)
	end
	for _, e in ipairs(d3.serrure) do
		e.part.CFrame = globS * e.base
		if fondu then e.part.Transparency = e.transp + (1 - e.transp) * fondu end
	end
	-- pièces animées : leurs transformations composées (repère d'origine), puis ce qu'elles suivent. Une pièce qui a
	-- aussi une entrée « secousses » / « ouverture » arrête son mouvement « attente » là où il est (q.tauGel) : pas de
	-- saut, et c'est le geste du moment qui se voit
	local tauNormal = q.tau
	for _, g in ipairs(d3.groupes) do
		q.tau = (g.mixte and q.tauGel) or tauNormal
		local r = CFrame.identity
		for _, a in ipairs(g.defs) do
			local tr = transformAnim(a, q)
			if tr then r = r * tr end
		end
		for _, e in ipairs(g.parts) do
			local suivi = glob
			if e.suit == "Couvercle" then
				suivi = globC
			elseif e.suit == "Serrure" then
				suivi = globS
				if fondu then e.part.Transparency = e.transp + (1 - e.transp) * fondu end
			end
			e.part.CFrame = suivi * r * e.base
		end
	end
	q.tau = tauNormal
	d3.glob, d3.globC = glob, globC
end

-- position à l'écran (fractions du cadre ref) d'un point 3D vu par la caméra du ViewportFrame vp ; nil si derrière
local function projeter(vp, pos, ref)
	local cam = vp and vp.CurrentCamera
	if not cam or not pos then return nil end
	local p = cam.CFrame:PointToObjectSpace(pos)
	if p.Z > -0.05 then return nil end
	local taille, rs = vp.AbsoluteSize, ref.AbsoluteSize
	if taille.X < 2 or taille.Y < 2 or rs.X < 2 or rs.Y < 2 then return nil end
	local th = math.tan(math.rad(cam.FieldOfView / 2))
	local u = 0.5 + (p.X / -p.Z) / (th * taille.X / taille.Y) / 2
	local v = 0.5 - (p.Y / -p.Z) / th / 2
	local px = vp.AbsolutePosition + Vector2.new(u * taille.X, v * taille.Y)
	local rp = ref.AbsolutePosition
	return Vector2.new((px.X - rp.X) / rs.X, (px.Y - rp.Y) / rs.Y)
end

-- les deux bouts de la fente (monde), là où elle est maintenant
local function pointsFente(d3)
	local glob = d3.glob or CFrame.identity
	local centre = d3.fentePart and d3.fentePart.Position or (glob * d3.fenteBase)
	local lat = glob:VectorToWorldSpace(d3.lateral) * (d3.largeur * 0.42)
	return centre - lat, centre + lat
end

-- couleur des néons ; quoi = "fente" (fente + intérieur), "corps" (les autres) ou nil (tous)
local function majNeonsD3(d3, couleur, quoi)
	if not d3 then return end
	local liste = (quoi == "fente" and d3.neonsFente) or (quoi == "corps" and d3.neonsCorps) or d3.neons
	for _, n in ipairs(liste) do n.Color = couleur end
end

---------------------------------------------------------------------------
-- LA CAISSE EN 2D (secours : son image, sinon une caisse dessinée)
---------------------------------------------------------------------------
local function creerCaisse2D(sc, c)
	local racine = Instance.new("CanvasGroup")
	racine.Name = "Caisse2D"
	racine.AnchorPoint = Vector2.new(0.5, 0.75)
	racine.Position = UDim2.fromScale(0.5, 0.5)
	racine.Size = UDim2.fromOffset(380, 600)
	racine.BackgroundTransparency = 1
	racine.Parent = sc.caisseCadre
	local d2 = { racine = racine }
	sc.c2 = d2
	d2.lueur = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 460), Size = UDim2.fromOffset(330, 330),
		BackgroundColor3 = BLANC_NEON, BackgroundTransparency = 0.82, ZIndex = 1 })
	S.arrondi(d2.lueur, 330)
	local couleur = c and c.couleur or OR
	local img = c and S.img("caisse_" .. (c.base or c.id))
	if img then
		d2.image = S.image(racine, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 450),
			Size = UDim2.fromOffset(320, 320), ZIndex = 2 })
		d2.imageEch = Instance.new("UIScale")
		d2.imageEch.Parent = d2.image
		return
	end
	-- caisse dessinée : corps, planches, coins, bande de néon, couvercle, serrure
	local corps = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 560), Size = UDim2.fromOffset(290, 170),
		BackgroundColor3 = couleur:Lerp(ENCRE, 0.35), ZIndex = 2 })
	S.arrondi(corps, 14)
	S.contour(corps, 3, ENCRE, 0)
	for i = 1, 2 do
		S.cadre(corps, { Position = UDim2.new(0, 0, i / 3, -2), Size = UDim2.new(1, 0, 0, 4), BackgroundColor3 = ENCRE, BackgroundTransparency = 0.6, ZIndex = 3 })
	end
	for _, x in ipairs({ 0, 1 }) do
		local coin = S.cadre(corps, { AnchorPoint = Vector2.new(x, 0), Position = UDim2.fromScale(x, 0), Size = UDim2.new(0, 24, 1, 0),
			BackgroundColor3 = Color3.fromRGB(72, 78, 96), ZIndex = 4 })
		S.arrondi(coin, 10)
	end
	d2.neon = S.cadre(corps, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 16), Size = UDim2.new(1, -64, 0, 12),
		BackgroundColor3 = BLANC_NEON, ZIndex = 5 })
	S.arrondi(d2.neon, 6)
	d2.couvercle = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, 396), Size = UDim2.fromOffset(312, 64),
		BackgroundColor3 = couleur, ZIndex = 6 })
	S.arrondi(d2.couvercle, 14)
	S.contour(d2.couvercle, 3, ENCRE, 0)
	S.cadre(d2.couvercle, { Position = UDim2.new(0, 0, 1, -14), Size = UDim2.new(1, 0, 0, 14), BackgroundColor3 = ENCRE, BackgroundTransparency = 0.62, ZIndex = 7 })
	d2.serrure = S.cadre(racine, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 396), Size = UDim2.fromOffset(46, 52),
		BackgroundColor3 = OR, ZIndex = 8 })
	S.arrondi(d2.serrure, 10)
	S.contour(d2.serrure, 3, ENCRE, 0)
	local trou = S.cadre(d2.serrure, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.56), Size = UDim2.fromOffset(10, 20),
		BackgroundColor3 = Color3.fromRGB(46, 32, 10), ZIndex = 9 })
	S.arrondi(trou, 5)
end

local function majCaisse2D(sc, w, saut)
	local d2 = sc.c2
	d2.racine.Rotation = math.deg(w) * 1.2
	d2.racine.Position = UDim2.new(0.5, 0, 0.5, -saut * 40)
end

local function ouvrirCaisse2D(sc)
	local d2 = sc.c2
	S.tween(d2.lueur, 0.25, { BackgroundTransparency = 0.45, Size = UDim2.fromOffset(420, 420) })
	if d2.imageEch then
		d2.imageEch.Scale = 1.15
		S.tween(d2.imageEch, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	end
	if d2.couvercle then
		S.tween(d2.couvercle, 0.4, { Position = UDim2.new(0.5, 50, 0, 160), Rotation = 32 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		task.delay(0.4, function() if d2.couvercle.Parent then d2.couvercle.Visible = false end end)
	end
	if d2.serrure then
		S.tween(d2.serrure, 0.45, { Position = UDim2.new(0.5, -90, 0, 560), Rotation = -170 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.45, function() if d2.serrure.Parent then d2.serrure.Visible = false end end)
	end
end

-- couleur des néons (3D) / de la bande et de la lueur (2D) ; quoi : voir majNeonsD3
local function majNeons(sc, couleur, quoi)
	majNeonsD3(sc.c3, couleur, quoi)
	if sc.c2 and quoi ~= "corps" then
		sc.c2.lueur.BackgroundColor3 = couleur
		if sc.c2.neon then sc.c2.neon.BackgroundColor3 = couleur end
	end
end

---------------------------------------------------------------------------
-- L'OBJET (aperçu 3D qui tourne) : bundle = Sheriff ET couteau côte à côte ; (v4) lot = son icône (ou la caisse
-- gagnée en 3D)
---------------------------------------------------------------------------
-- plaque de secours (modèle pas installé) : la couleur de la rareté + « SHERIFF » / « KNIFE »
local function plaque(parent, rid, genre, taille)
	taille = taille or 240
	local p = S.cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(taille, taille) })
	S.arrondi(p, math.floor(taille * 0.12))
	S.contour(p, 4, ENCRE, 0)
	S.peindreRarete(p, rid)
	local dedans = S.cadre(p, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -taille * 0.12, 1, -taille * 0.12),
		BackgroundColor3 = FOND, BackgroundTransparency = 0.15 })
	S.arrondi(dedans, math.floor(taille * 0.08))
	txt(dedans, { Size = UDim2.fromScale(1, 1), Text = genre == "Knife" and "KNIFE" or "SHERIFF", TextSize = math.floor(taille / 8) }, 2)
	return p
end

-- un aperçu 3D dans un cadre (avec son étiquette « SHERIFF » / « KNIFE » dessous si demandé)
local function vueArme(parent, genre, id, rid, opts, etiquette, taillePlaque)
	local vp = Instance.new("ViewportFrame")
	vp.Size = etiquette and UDim2.new(1, 0, 1, -34) or UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = parent
	local ap = S.apercuArme(vp, genre, id, opts)
	if ap then
		vp.Ambient = Color3.fromRGB(190, 190, 200)
	else
		vp:Destroy()
		plaque(parent, rid, genre, taillePlaque)
	end
	if etiquette then
		txt(parent, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.new(1, 0, 0, 30),
			Text = etiquette, TextSize = 24, TextColor3 = OR }, 2)
	end
	return ap
end

-- (v4) ICÔNE D'UN LOT (r = { t = "pieces" | "xp" | "caisse", n, id }) dans un carré de « taille » px :
-- tas de pièces (image pieces_1..5), médaille d'XP cyan, image de la caisse gagnée (ou une caisse dessinée).
-- Renvoie { cadre, visuel } ; « visuel » est ce qui se retourne comme une pièce lancée (Size.X qui varie).
function Lots.icone(parent, r, taille, z)
	z = z or parent.ZIndex
	local cadre = S.cadre(parent, { Name = "IconeLot", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1, ZIndex = z })
	local visuel
	local t = type(r) == "table" and r.t or "?"
	if t == "pieces" then
		local img = S.img(Lots.imagePieces(r.n))
		if img then
			visuel = S.image(cadre, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
				ScaleType = Enum.ScaleType.Fit, ZIndex = z })
		else
			visuel = S.icPiece(cadre, math.floor(taille * 0.7), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), ZIndex = z })
		end
	elseif t == "xp" then
		visuel = S.cadre(cadre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.78, 0.78),
			BackgroundColor3 = S.THEME and S.THEME.cyan or Color3.fromRGB(70, 210, 255), ZIndex = z })
		S.arrondi(visuel, taille)
		S.contour(visuel, math.max(2, math.floor(taille / 26)), ENCRE, 0)
		local anneau = S.cadre(visuel, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.74, 0.74),
			BackgroundColor3 = Color3.fromRGB(150, 236, 255), BackgroundTransparency = 0.35, ZIndex = z })
		S.arrondi(anneau, taille)
		local tx = txt(visuel, { Size = UDim2.fromScale(1, 1), Text = "XP", TextScaled = true, TextColor3 = BLANC, ZIndex = z + 1 }, math.max(2, taille / 40))
		S.marge(tx, math.floor(taille * 0.17), math.floor(taille * 0.17), math.floor(taille * 0.17), math.floor(taille * 0.17))
	elseif t == "caisse" then
		local c = C.CAISSE[r.id or ""]
		local img = S.img("caisse_" .. tostring(r.id)) or (c and c.base and S.img("caisse_" .. c.base))
		if img then
			visuel = S.image(cadre, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
				ScaleType = Enum.ScaleType.Fit, ZIndex = z })
		else
			-- caisse dessinée : un coffre de sa couleur, un couvercle plus clair et une serrure dorée
			local coul = c and c.couleur or OR
			visuel = S.cadre(cadre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55), Size = UDim2.fromScale(0.86, 0.6),
				BackgroundColor3 = coul, ZIndex = z })
			S.arrondi(visuel, math.floor(taille * 0.08))
			S.contour(visuel, math.max(2, math.floor(taille / 30)), ENCRE, 0)
			local cv = S.cadre(visuel, { Size = UDim2.fromScale(1, 0.34), BackgroundColor3 = coul:Lerp(BLANC, 0.3), ZIndex = z })
			S.arrondi(cv, math.floor(taille * 0.08))
			S.contour(cv, math.max(2, math.floor(taille / 30)), ENCRE, 0)
			local se = S.cadre(visuel, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.16, 0.3),
				BackgroundColor3 = OR, ZIndex = z + 1 })
			S.arrondi(se, math.floor(taille * 0.03))
			S.contour(se, 2, ENCRE, 0)
		end
	else
		visuel = S.cadre(cadre, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7),
			BackgroundColor3 = CARTE, ZIndex = z })
		S.arrondi(visuel, math.floor(taille * 0.12))
		txt(visuel, { Size = UDim2.fromScale(1, 1), Text = "?", TextSize = math.floor(taille / 3), ZIndex = z + 1 }, 2)
	end
	return { cadre = cadre, visuel = visuel, largeur = visuel.Size }
end

-- (v4) l'objet d'un LOT : la caisse gagnée en 3D (elle tourne), sinon l'icône ; tout se pose sur le socle
function Lots.creerObjet(sc, cadreObj)
	local r = sc.lot
	if r.t == "caisse" then
		local c = C.CAISSE[r.id or ""]
		if c then
			local vp = Instance.new("ViewportFrame")
			vp.Name = "CaisseGagnee"
			vp.Size = UDim2.fromScale(1, 1)
			vp.BackgroundTransparency = 1
			vp.Ambient = Color3.fromRGB(175, 175, 188)
			vp.LightColor = BLANC
			vp.LightDirection = Vector3.new(-0.35, -1, -0.55)
			vp.Parent = cadreObj
			local okP, d3 = pcall(preparerCaisse3D, vp, c, lireEffets(modeleSource(c), c), 1.45)
			if okP and d3 then
				sc.caisseGagnee = d3
				return
			end
			vp:Destroy()
		end
	end
	local taille = r.t == "caisse" and 300 or 260
	sc.iconeLot = Lots.icone(cadreObj, r, taille, 4)
end

local function creerObjet(sc)
	local o = sc.objet
	local r = sc.rareteInfo
	local cadreObj = S.cadre(sc.monde, { Name = "Objet", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE),
		Size = UDim2.fromScale(0.64, 0.42), BackgroundTransparency = 1, ZIndex = 4, Visible = false })
	local ech = Instance.new("UIScale")
	ech.Parent = cadreObj
	sc.objetCadre, sc.objetEch = cadreObj, ech
	-- (v4) socle de lumière de la couleur de la rareté, sous l'objet
	sc.socle = Fx.socle(sc.monde, lumiere(r), UDim2.fromScale(0.5, Y_CENTRE + 0.13), 560, 3)
	if sc.lot then
		Lots.creerObjet(sc, cadreObj)
		return
	end
	-- BUNDLE (HOLLYQUILL) : le Sheriff ET son couteau, deux grands aperçus côte à côte
	if o and o.bundle then
		sc.bundle = true
		cadreObj.Size = UDim2.fromScale(0.84, 0.44)
		local gauche = S.cadre(cadreObj, { Size = UDim2.new(0.58, -10, 1, 0), BackgroundTransparency = 1 })
		local droite = S.cadre(cadreObj, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.42, -10, 1, 0),
			BackgroundTransparency = 1 })
		txt(cadreObj, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.58, 0, 0.45, 0), Size = UDim2.fromOffset(40, 50),
			Text = "+", TextSize = 46, TextColor3 = OR }, 3)
		sc.apercu = vueArme(gauche, "Sheriff", o.id, r.id, { recul = 1.02 }, "SHERIFF")
		sc.apercuK = vueArme(droite, "Knife", o.id, r.id, { recul = 1.05, angle = 25 }, "KNIFE")
		return
	end
	local genre = (o and o.type == "couteau") and "Knife" or "Sheriff"
	if o then
		sc.apercu = vueArme(cadreObj, genre, o.id, r.id, { recul = 1.02 }, nil)
	else
		plaque(cadreObj, r.id, genre)
	end
	-- (v4) plus de « + MATCHING KNIFE » : depuis le ménage, les skins de Sheriff n'ont plus de couteau assorti à part
	-- (ils prennent le couteau Classic) ; le HOLLYQUILL est un BUNDLE (plus haut)
end

---------------------------------------------------------------------------
-- TEXTES
---------------------------------------------------------------------------
local function etiquetteRarete(parent, rid, props, tailleTexte)
	local r = infoRarete(rid)
	local h = tailleTexte and math.floor(tailleTexte * 1.6) or 36
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X })
	appliquer(f, props)
	S.arrondi(f, math.floor(h / 2))
	S.peindreRarete(f, r.id)
	S.marge(f, 0, math.floor(h / 2), 0, math.floor(h / 2))
	txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = r.nom, TextSize = tailleTexte or 21, TextColor3 = BLANC,
		ZIndex = f.ZIndex }, 2)
	return f
end

-- pilule « NEW! » / « DUPLICATE »
local function pilule(parent, texte, fond, ordre, tailleTexte)
	local h = tailleTexte and math.floor(tailleTexte * 1.75) or 40
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = fond, LayoutOrder = ordre or 1,
		ZIndex = parent.ZIndex })
	S.arrondi(f, math.floor(h / 2))
	S.marge(f, 0, math.floor(h * 0.45), 0, math.floor(h * 0.45))
	txt(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = texte, TextSize = tailleTexte or 22, TextColor3 = BLANC,
		ZIndex = f.ZIndex }, 2)
	return f
end

local function creerTextes(sc)
	local r = sc.rareteInfo
	local c = sc.caisse
	local o = sc.objet
	local textes = S.cadre(sc.fond, { Name = "Textes", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4 })
	sc.textes = textes
	-- nom de la caisse en haut
	sc.titre = txt(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.075), Size = UDim2.new(1, -40, 0, 40),
		Text = c and c.nom or "CRATE", TextSize = 34, TextColor3 = c and c.couleur:Lerp(BLANC, 0.35) or BLANC }, 2.5)
	-- ligne « SHERIFF [EPIC] »
	local ligne = S.cadre(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.645), Size = UDim2.fromOffset(0, 38),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, Visible = false })
	local l = S.liste(ligne, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	-- (v4) un lot n'a que sa rareté (pas de « SHERIFF » / « KNIFE »)
	if not sc.lot then
		local genre = (o and o.type == "couteau") and "KNIFE" or ((o and o.bundle) and "BUNDLE: SHERIFF + KNIFE" or "SHERIFF")
		txt(ligne, { Size = UDim2.fromOffset(0, 38), AutomaticSize = Enum.AutomaticSize.X, Text = genre, TextSize = 20, TextColor3 = GRIS, LayoutOrder = 1 }, 2)
	end
	etiquetteRarete(ligne, r.id, { LayoutOrder = 2 })
	sc.ligne = ligne
	sc.ligneEch = Instance.new("UIScale")
	sc.ligneEch.Parent = ligne
	-- nom de l'objet (plus c'est rare, plus c'est grand)
	local nom = txt(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.718), Size = UDim2.new(1, -40, 0, 66),
		Text = sc.nomAffiche or tostring(sc.res.id), TextSize = 46 + math.min(r.rang, 7) * 3, Visible = false }, 3)
	if r.degrade then
		S.peindreRarete(nom, r.id, "TextColor3")
	elseif r.rang >= 4 then
		-- (v4) EPIC et plus : un reflet blanc balaie le nom (UIGradient qui glisse ; voir afficherTextes)
		local base = r.couleur:Lerp(BLANC, 0.45)
		nom.TextColor3 = BLANC
		local g = Instance.new("UIGradient")
		g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, base), ColorSequenceKeypoint.new(0.42, base), ColorSequenceKeypoint.new(0.5, BLANC),
			ColorSequenceKeypoint.new(0.58, base), ColorSequenceKeypoint.new(1, base) })
		g.Offset = Vector2.new(-1, 0)
		g.Parent = nom
		sc.refletNom = g
	elseif r.rang >= 3 then
		nom.TextColor3 = r.couleur:Lerp(BLANC, 0.45)
	end
	sc.nom = nom
	sc.nomEch = Instance.new("UIScale")
	sc.nomEch.Parent = nom
	-- « NEW! » ou « DUPLICATE +220 COINS »
	local sous = S.cadre(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.795), Size = UDim2.fromOffset(0, 42),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, Visible = false })
	local lsous = S.liste(sous, 8, true)
	lsous.VerticalAlignment = Enum.VerticalAlignment.Center
	sc.sous = sous
	sc.sousEch = Instance.new("UIScale")
	sc.sousEch.Parent = sous
	-- LIMITED : la marque de l'exemplaire (« CHRISTMAS 2026  #37 / 100 »)
	if r.id == "LIMITED" then
		local marque = txt(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.79), Size = UDim2.new(1, -40, 0, 44),
			Text = "", TextSize = 36, TextColor3 = OR, Visible = false }, 3)
		local me = Instance.new("UIScale")
		me.Parent = marque
		local ms = txt(textes, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.84), Size = UDim2.new(1, -40, 0, 26),
			Text = "Only " .. tostring(C.NOEL.LIMITE) .. " in the whole game!", TextSize = 20, Visible = false }, 2)
		sc.marque, sc.marqueEch, sc.marqueSous = marque, me, ms
	end
	-- « TAP TO SKIP »
	sc.indice = txt(textes, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -16), Size = UDim2.new(1, 0, 0, 24),
		Text = S.tactile() and "TAP TO SKIP" or "CLICK TO SKIP", TextSize = 17, TextColor3 = GRIS, TextTransparency = 1 })
	sc.indiceTrait = trait(sc.indice, 1.5)
	sc.indiceTrait.Transparency = 1
end

---------------------------------------------------------------------------
-- BOUTONS : EQUIP (EQUIP BOTH) / OPEN ANOTHER (+ ODDS) / CLOSE ; dans un lot : EQUIP + CONTINUE
---------------------------------------------------------------------------
-- peut-on rouvrir la même caisse ? "gratuite" (il en a une), "pieces" (assez de pièces), ou nil
local function modeEncore(caisseId)
	local c = C.CAISSE[caisseId or ""]
	if not c then return nil end
	if Et.caisses(c.id) > 0 then return "gratuite" end
	if c.gagnable or tonumber(c.prix) == nil then return nil end
	if Et.restreint() or Et.etat.p == nil then return nil end
	if c.evenement == "noel" and not Et.noelActif() then return nil end
	if Et.pieces() >= c.prix then return "pieces" end
	return nil
end

local function estEquipeObjet(o)
	if not o then return false end
	if o.type == "couteau" then return Et.etat.eqK == o.id end
	if o.bundle then return Et.etat.eqS == o.id and Et.etat.eqK == o.id end
	return Et.etat.eqS == o.id
end

local function estEquipe(sc)
	return sc.objet ~= nil and (sc.equipeLocal == true or estEquipeObjet(sc.objet))
end

-- (v4) la vitrine façon Valorant (module Vitrine, agent VITRINE) : nil si elle n'est pas installée
function Lots.vitrine()
	local V = ctx.modules.Vitrine
	return (type(V) == "table" and type(V.ouvrir) == "function") and V or nil
end

-- (v4) la caisse gagnée par un lot (ou nil)
function Lots.caisseDu(sc)
	return sc.lot and sc.lot.t == "caisse" and C.CAISSE[sc.lot.id or ""] or nil
end

local function majBoutons(sc)
	if sc.fini or not sc.bEquip then return end
	local o = sc.objet
	local gagnee = Lots.caisseDu(sc)
	if gagnee then
		-- (v4) caisse gagnée : OPEN IT (pas dans un lot : la suite du lot d'abord ; pas si c'est la même caisse :
		-- OPEN ANOTHER s'en charge)
		sc.bEquip.Visible = not sc.opts.dansLot and Et.caisses(gagnee.id) > 0 and not (sc.caisse and sc.caisse.id == gagnee.id)
		griser(sc.bEquip, sc.occupe == true, "OPEN IT")
	else
		sc.bEquip.Visible = o ~= nil
		if o then
			local equipe = estEquipe(sc)
			griser(sc.bEquip, equipe or sc.occupe == true, equipe and "EQUIPPED" or (o.bundle and "EQUIP BOTH" or "EQUIP"))
		end
	end
	if sc.bVoir then sc.bVoir.Visible = o ~= nil and not sc.opts.dansLot and Lots.vitrine() ~= nil end
	if sc.opts.dansLot then
		sc.bEncore.Visible = false
		sc.bCotes.Visible = false
		return
	end
	local c = sc.caisse
	local mode = modeEncore(c and c.id)
	sc.bEncore.Visible = mode ~= nil
	sc.bCotes.Visible = mode == "pieces"
	if mode == "gratuite" then
		griser(sc.bEncore, false, "OPEN ANOTHER  -  FREE (" .. tostring(Et.caisses(c.id)) .. ")")
	elseif mode == "pieces" then
		griser(sc.bEncore, false, "OPEN ANOTHER  -  " .. C.formater(c.prix) .. " COINS")
	end
end

-- équipe un objet (bundle : le Sheriff ET le couteau) ; renvoie ok
local function equiperObjet(o)
	local ok, msg = Et.action("Equiper", o.type == "couteau" and "couteau" or "sheriff", o.id)
	if ok and o.bundle then ok, msg = Et.action("Equiper", "couteau", o.id) end
	if ok then
		P.toast(o.bundle and "Sheriff and knife equipped!" or "Equipped!", true)
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
	end
	return ok
end

-- (v4) OPEN IT : ouvre tout de suite la caisse gagnée (gratuite : elle est dans le stock)
function Lots.ouvrirGagnee(sc)
	local c = Lots.caisseDu(sc)
	if sc.occupe or sc.fini or not c or Et.caisses(c.id) <= 0 then return end
	sc.occupe = true
	majBoutons(sc)
	M.debutDemande()
	local ok, res = Et.action("Ouvrir", c.id, "gratuite")
	M.finDemande()
	sc.occupe = false
	if ok and type(res) == "table" then
		-- (même si l'écran a été fermé entre-temps : la caisse est ouverte, on la montre)
		fermer(sc, true)
		M.jouer(res, { mode = "gratuite", cotesVues = false })
	elseif not sc.fini then
		P.toast(type(res) == "string" and res or "Try again", false)
		majBoutons(sc)
	end
end

-- (v4) VIEW : la vitrine du skin qu'on vient d'avoir (retour : le panneau des caisses)
function Lots.voir(sc)
	local o = sc.objet
	local V = Lots.vitrine()
	if sc.fini or not o or not V then return end
	fermer(sc, true)
	local ok, err = pcall(V.ouvrir, o.id, { arme = o.type == "couteau" and "couteau" or "sheriff", retour = "caisses" })
	if not ok then warn("[LOBBY] vitrine : " .. tostring(err)) end
end

local function equiper(sc)
	if Lots.caisseDu(sc) then
		Lots.ouvrirGagnee(sc)
		return
	end
	local o = sc.objet
	if sc.occupe or sc.fini or not o or estEquipe(sc) then return end
	sc.occupe = true
	local ok = equiperObjet(o)
	sc.occupe = false
	if sc.fini then return end
	if ok then sc.equipeLocal = true end
	majBoutons(sc)
end

local function encore(sc)
	if sc.occupe or sc.fini then return end
	local c = sc.caisse
	local mode = modeEncore(c and c.id)
	if not c or not mode then
		P.toast("No crate to open", false)
		majBoutons(sc)
		return
	end
	-- règle Roblox : on n'achète pas sans avoir vu les chances. Ouverture lancée d'ailleurs que le panneau CRATES
	-- (achat Robux, cadeau) : on y passe d'abord, chances en évidence, le bouton OPEN est juste à côté.
	local cotesVues = sc.opts.cotesVues == true
	if mode == "pieces" and not cotesVues then
		fermer(sc, true)
		ctx.ouvrir("caisses", { caisse = c.id, cotes = true })
		return
	end
	local function lancer()
		if sc.occupe or sc.fini then return end
		sc.occupe = true
		M.debutDemande()
		local ok, res = Et.action("Ouvrir", c.id, mode)
		M.finDemande()
		sc.occupe = false
		if ok and type(res) == "table" then
			fermer(sc, true)
			M.jouer(res, { mode = mode, cotesVues = cotesVues })
		else
			P.toast(type(res) == "string" and res or "Try again", false)
			majBoutons(sc)
		end
	end
	if mode == "pieces" then
		P.confirmer("OPEN ANOTHER?", "Spend " .. C.formater(c.prix) .. " coins to open another " .. c.nom .. "?", "OPEN", lancer)
	else
		lancer()
	end
end

local function creerBoutons(sc)
	local h = S.tactile() and 58 or 54
	local barre = S.cadre(sc.fond, { Name = "Boutons", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.905),
		Size = UDim2.new(1, -40, 0, h + 12), BackgroundTransparency = 1, ZIndex = 5, Visible = false })
	local l = S.liste(barre, 14, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local bundle = sc.objet ~= nil and sc.objet.bundle == true
	local dansLot = sc.opts.dansLot == true
	sc.bEquip = bouton("Vert", barre, bundle and "EQUIP BOTH" or "EQUIP", { Size = UDim2.fromOffset(bundle and 230 or 190, h), LayoutOrder = 1, TextSize = 24, ZIndex = 5 })
	-- (v4) VIEW : la vitrine du skin (seulement si le module Vitrine est là, jamais pour un lot)
	if sc.objet and not dansLot then
		sc.bVoir = bouton("Or", barre, "VIEW", { Size = UDim2.fromOffset(130, h), LayoutOrder = 2, TextSize = 22, ZIndex = 5 })
		sc.bVoir.Activated:Connect(function() Lots.voir(sc) end)
	end
	sc.bEncore = bouton("Bleu", barre, "OPEN ANOTHER", { Size = UDim2.fromOffset(350, h), LayoutOrder = 3, TextSize = 21, ZIndex = 5 })
	sc.bCotes = bouton("Gris", barre, "ODDS", { Size = UDim2.fromOffset(110, h), LayoutOrder = 4, TextSize = 21, ZIndex = 5 })
	sc.bFermer = bouton(dansLot and "Bleu" or "Gris", barre, dansLot and "CONTINUE" or "CLOSE",
		{ Size = UDim2.fromOffset(dansLot and 220 or 140, h), LayoutOrder = 5, TextSize = 22, ZIndex = 5 })
	sc.boutons = barre
	sc.bEquip.Activated:Connect(function() equiper(sc) end)
	sc.bEncore.Activated:Connect(function() encore(sc) end)
	sc.bCotes.Activated:Connect(function()
		local id = sc.caisse and sc.caisse.id
		fermer(sc, true)
		if id then ctx.ouvrir("caisses", { caisse = id, cotes = true }) end
	end)
	sc.bFermer.Activated:Connect(function() fermer(sc, dansLot) end)
end

local function montrerBoutons(sc)
	if sc.fini or sc.boutonsVisibles then return end
	sc.boutonsVisibles = true
	majBoutons(sc)
	sc.boutons.Visible = true
	sc.boutons.Position = UDim2.new(0.5, 0, 0.905, 30)
	S.tween(sc.boutons, 0.3, { Position = UDim2.fromScale(0.5, 0.905) }, Enum.EasingStyle.Back)
end

---------------------------------------------------------------------------
-- LA RÉVÉLATION
---------------------------------------------------------------------------
-- (v4) n pièces filent de l'objet vers le compteur de pièces du HUD (haut centre) : doublon et lot de pièces
function Lots.volPieces(sc, n)
	for i = 1, n do
		task.delay(i * 0.035, function()
			if sc.fini then return end
			local p = S.icPiece(sc.effets, 24, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, math.random(-70, 70), Y_CENTRE, math.random(-50, 50)) })
			S.tween(p, 0.65, { Position = UDim2.new(0.5, -40, 0, 30) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			task.delay(0.67, function() p:Destroy() end)
		end)
	end
end

-- (v4) un LOT vient de sortir : sa pilule (pas de NEW! ni de DUPLICATE), son son, et ce qu'il fait
function Lots.anim(sc)
	if sc.fini then return end
	local t = sc.lot.t
	if t == "pieces" then
		Son.v4("Lot_Pieces", 1, 0.55)
		S.icPiece(sc.sous, 30, { LayoutOrder = 1 })
		pilule(sc.sous, "Added to your coins!", Color3.fromRGB(206, 128, 18), 2)
		Lots.volPieces(sc, 14)
	elseif t == "xp" then
		Son.v4("Lot_XP", 1, 0.55)
		pilule(sc.sous, "Battle Pass XP!", Color3.fromRGB(24, 140, 196), 1)
		local cyan = S.THEME and S.THEME.cyan or Color3.fromRGB(70, 210, 255)
		eclat(sc, 16, { cyan, BLANC, cyan:Lerp(BLANC, 0.5) }, 0.65)
	elseif t == "caisse" then
		Son.v4("Lot_Caisse", 1, 0.55)
		pilule(sc.sous, "Added to your crates!", VERT, 1)
	else
		return
	end
	sc.sous.Visible = true
	sc.sousEch.Scale = 0.3
	S.tween(sc.sousEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
end

-- la rareté tombe d'en haut avec un « pop », puis le nom
local function afficherTextes(sc)
	if sc.fini then return end
	local r = sc.rareteInfo
	sc.ligne.Visible = true
	sc.ligne.Position = UDim2.new(0.5, 0, 0.645, -70)
	S.tween(sc.ligne, 0.32, { Position = UDim2.fromScale(0.5, 0.645) }, Enum.EasingStyle.Back)
	sc.ligneEch.Scale = 1.7
	S.tween(sc.ligneEch, 0.32, { Scale = 1 }, Enum.EasingStyle.Back)
	Son.neuf("Texte_Pop", 1, 0.6)
	task.delay(sc.saute and 0.05 or 0.13, function()
		if sc.fini then return end
		sc.nom.Visible = true
		sc.nomEch.Scale = 0.4
		S.tween(sc.nomEch, 0.4, { Scale = 1 }, Enum.EasingStyle.Back)
		Son.neuf("Texte_Pop", 1.12, 0.6)
		-- (v4) EPIC et plus : le reflet balaie le nom, puis repasse toutes les 2,4 s
		if sc.refletNom then
			task.spawn(function()
				while not sc.fini do
					sc.refletNom.Offset = Vector2.new(-1, 0)
					S.tween(sc.refletNom, 0.75, { Offset = Vector2.new(1, 0) }, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
					task.wait(2.4)
				end
			end)
		end
		if sc.lot then
			Lots.anim(sc)
		elseif r.id == "LIMITED" then
			sc.titre.Text = "LIMITED EDITION"
			sc.titre.TextColor3 = OR
		elseif not sc.res.doublon then
			pilule(sc.sous, "NEW!", VERT, 1)
			sc.sous.Visible = true
			sc.sousEch.Scale = 0.3
			S.tween(sc.sousEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
		end
	end)
end

-- doublon : « DUPLICATE +220 COINS », le montant qui défile et des pièces qui filent vers le compteur
local function doublonAnim(sc)
	if sc.fini then return end
	son("Doublon")
	local n = math.floor(tonumber(sc.res.pieces) or 0)
	pilule(sc.sous, "DUPLICATE", CARTE, 1)
	S.icPiece(sc.sous, 30, { LayoutOrder = 2 })
	local montant = txt(sc.sous, { Size = UDim2.fromOffset(0, 42), AutomaticSize = Enum.AutomaticSize.X, Text = "+0 COINS", TextSize = 30,
		TextColor3 = PIECE, LayoutOrder = 3 }, 2.5)
	sc.sous.Visible = true
	sc.sousEch.Scale = 0.3
	S.tween(sc.sousEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	Lots.volPieces(sc, 12)
	task.spawn(function()
		local t0 = os.clock()
		while not sc.fini do
			local k = math.clamp((os.clock() - t0) / 0.6, 0, 1)
			montant.Text = "+" .. C.formater(math.floor(n * k + 0.5)) .. " COINS"
			if k >= 1 then break end
			task.wait()
		end
	end)
end

-- LIMITED : la marque de l'exemplaire tombe sur la grosse cloche
local function marqueLimited(sc)
	if sc.fini or not sc.marque then return end
	local num = sc.res.numero or Et.exemplaire(sc.res.id)
	sc.marque.Text = num and C.texteExemplaire(num) or C.NOEL.MARQUE
	sc.marque.Visible = true
	sc.marqueEch.Scale = 2.6
	S.tween(sc.marqueEch, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
	sc.marqueSous.Visible = true
	flash(sc, OR, 0.6, 0.7)
	sc.trem = math.max(sc.trem, 22)
	eclat(sc, 46, C.RARETE.LIMITED.degrade, 1.7)
	Fx.confettis(sc, Vector2.new(0.5, 0.79), 40, C.RARETE.LIMITED.degrade, 1.1)
	Fx.anneau(sc, Vector2.new(0.5, 0.79), OR, 900, 0.6)
	S.tween(sc.haloEch, 0.25, { Scale = 1.5 }, Enum.EasingStyle.Back)
end

local function planifierLimited(sc)
	local av = AVANCE_SON.Revele_Limited
	local d = C.RARETE.LIMITED.degrade
	local couleurs = { OR, BLANC, d[1], d[3] }
	for _, tc in ipairs(CARILLONS_LIMITED) do
		task.delay(math.max(0, tc - av), function()
			if sc.fini then return end
			local x, y = 0.5 + (math.random() - 0.5) * 0.5, Y_CENTRE + (math.random() - 0.5) * 0.25
			eclat(sc, 9, couleurs, 0.55, x, y)
			Fx.etoile(sc, Vector2.new(x, y), OR, 44, 0.55)
		end)
	end
	task.delay(math.max(0, CLOCHE_LIMITED - av), function() marqueLimited(sc) end)
end

local function reveler(sc)
	if sc.revele or sc.fini then return end
	sc.revele = true
	sc.tRev = os.clock() - sc.t0
	local r = sc.rareteInfo
	local rang = math.clamp(r.rang, 1, 8)
	local coul = lumiere(r)
	local limited = r.id == "LIMITED"
	Son.couper(sc.sonTension, 0.06)
	sc.sonTension = nil
	-- le son : lancé ici (Standard à Epic), ou déjà parti pendant la montée ; animation passée : on saute sa montée
	local nomSon = sonRevele(r)
	local av = AVANCE_SON[nomSon]
	if not sc.sonJoue then
		sc.sonJoue = true
		local s = son(nomSon)
		if s and av then pcall(function() s.TimePosition = av end) end
	elseif sc.saute and sc.sonRevele and av then
		local s = sc.sonRevele
		pcall(function()
			if s.TimePosition < av then s.TimePosition = av end
		end)
	end
	sc.vibre = 0
	sc.neonsDefilent = false
	sc.fuite = 0
	majNeons(sc, coul)
	-- l'objet JAILLIT du fond de la caisse (Marqueur_Jaillissement) en tournant vite ; la caisse s'efface en rapetissant
	local dep = sc.ptJaillissement or Vector2.new(0.5, Y_CENTRE + 0.05)
	if sc.c3 then S.tween(sc.c3.vp, 0.45, { ImageTransparency = 1 }) end
	if sc.c2 then S.tween(sc.c2.racine, 0.3, { GroupTransparency = 1 }) end
	S.tween(sc.caisseEch, 0.45, { Scale = 0.82 })
	task.delay(0.45, function() sc.caisseFinie = true end)
	if sc.lueurObj then sc.lueurObj.cadre.Visible = false end
	sc.objetCadre.Visible = true
	sc.objetCadre.Position = UDim2.fromScale(dep.X, dep.Y)
	S.tween(sc.objetCadre, 0.42, { Position = UDim2.fromScale(0.5, Y_CENTRE) }, Enum.EasingStyle.Back)
	sc.objetEch.Scale = 0.15
	S.tween(sc.objetEch, 0.5, { Scale = 1 }, Enum.EasingStyle.Back)
	sc.vitesse = 900 + rang * 60
	if sc.caisseGagnee then sc.vitesse = 520 end   -- (v4) une caisse gagnée tourne moins vite qu'une arme
	-- la lumière (plus c'est rare, plus c'est grand)
	flash(sc, coul, math.min(0.95, 0.5 + rang * 0.06), 0.45 + rang * 0.07)
	sc.trem = math.max(sc.trem, parRang(TREMBLEMENT, rang))
	teinterHalo(sc, coul, 1, 0.2)
	sc.haloEch.Scale = 0.55
	S.tween(sc.haloEch, 0.6, { Scale = 0.95 + math.min(rang, 7) * 0.06 }, Enum.EasingStyle.Back)
	allumerRayons(sc, limited and 0.25 or (0.62 - math.min(rang, 7) * 0.05), 0.4, coul)
	S.tween(sc.teinte, 0.4, { BackgroundColor3 = coul, BackgroundTransparency = math.clamp(0.9 - rang * 0.035, 0.6, 0.9) })
	if sc.fondLimited then S.tween(sc.fondLimited, 0.3, { BackgroundTransparency = 0.55 }) end
	local couleurs = r.degrade or { coul, BLANC, coul:Lerp(BLANC, 0.5) }
	local centre = Vector2.new(0.5, Y_CENTRE)
	eclat(sc, 8 + rang * 6, couleurs, 0.7 + rang * 0.14)
	if rang >= 3 or sc.fx.confettis then
		local cc = couleurs
		if sc.fx.confettis and not r.degrade then cc = { coul, sc.fx.signature, sc.fx.secondaire, BLANC } end
		Fx.confettis(sc, centre, 10 + math.min(rang, 7) * 7, cc, 0.8 + rang * 0.08)
	end
	Fx.anneau(sc, centre, coul:Lerp(BLANC, 0.3), 500 + rang * 90, 0.55)
	if rang >= 5 then task.delay(0.12, function() Fx.anneau(sc, centre, coul, 1200, 0.7) end) end
	-- (v4) le socle de lumière s'allume sous l'objet ; EPIC et plus : les bords de l'écran s'embrasent
	Fx.allumerSocle(sc.socle, 0.45)
	if sc.bords then Fx.pulserBords(sc, math.min(0.85, 0.35 + rang * 0.07), 1.3) end
	sc.couleurEtincelle = coul
	-- (v4) étincelles dès RARE (moins serrées sous LEGENDARY)
	sc.etincelles = rang >= 3
	sc.periodeEtincelle = rang >= 5 and 0.07 or 0.16
	if limited then sc.neige = true end
	task.delay(sc.saute and 0.05 or 0.16, function() afficherTextes(sc) end)
	task.delay(sc.saute and 0.5 or parRang(DELAI_BOUTONS, rang), function() montrerBoutons(sc) end)
	if sc.res.doublon then task.delay(sc.saute and 0.45 or 0.95, function() doublonAnim(sc) end) end
	if limited then planifierLimited(sc) end
end

---------------------------------------------------------------------------
-- LE DÉROULÉ : arrivée -> secousses (lumière de la vraie couleur qui fuit) -> tenue -> couvercle -> révélation
---------------------------------------------------------------------------
-- attend l'instant (s depuis le début) ; faux si on a passé l'animation (ou fermé)
local function attendre(sc, instant)
	while not sc.saute and not sc.fini and (os.clock() - sc.t0) < instant do
		task.wait()
	end
	return not sc.saute and not sc.fini
end

-- instants des secousses (plus c'est rare, plus il y en a, de plus en plus serrées) ; sans LB_Caisse_Choc, les 3
-- premières sont calées sur LB_Caisse_Secousse (coups à 0 / 0,45 / 0,85)
local function planSecousses(rang)
	local n = parRang(REG.NB_SECOUSSES, rang)
	local avecChoc = Son.existe("Caisse_Choc")
	local ts, t, pas = {}, REG.T_SECOUSSE, REG.PAS_SECOUSSE
	for i = 1, n do
		ts[i] = t
		if not avecChoc and i <= 2 then
			t = REG.T_SECOUSSE + (i == 1 and 0.45 or 0.85)
			pas = 0.30
		else
			t += pas
			pas = math.max(0.14, pas * 0.8)
		end
	end
	return ts, avecChoc
end

-- une secousse : i = numéro, k = progression (0 -> 1)
local function secousse(sc, i, k)
	local r = sc.rareteInfo
	local force = (0.035 + 0.075 * k) * (0.85 + 0.05 * math.min(r.rang, 7))
	sc.choc = { t = os.clock() - sc.t0, f = force }
	sc.trem = math.max(sc.trem, 2 + 10 * k)
	local p = sc.ptFenteA and sc.ptFenteB and (sc.ptFenteA + sc.ptFenteB) / 2 or Vector2.new(0.5, Y_CENTRE + 0.05)
	if i == 1 then
		-- 1re secousse : lumière blanche (la caisse se « charge »)
		sc.couleurFuite, sc.fuite = BLANC_NEON, 0.35
		majNeons(sc, BLANC_NEON)
		teinterHalo(sc, BLANC_NEON, 0.6, 0.05)
	else
		-- ensuite : la VRAIE couleur de la rareté, de plus en plus forte
		local vraie = lumiere(r)
		sc.couleurFuite, sc.fuite = vraie, 0.45 + 0.55 * k
		sc.fuiteDegrade = r.id == "LIMITED"
		majNeons(sc, vraie, "fente")
		majNeons(sc, BLANC_NEON:Lerp(vraie, 0.25 + 0.6 * k), "corps")
		teinterHalo(sc, vraie, 0.45 + 0.5 * k, 0.05)
	end
	eclat(sc, 3 + i, { sc.couleurFuite, BLANC }, 0.3 + 0.1 * k, p.X, p.Y)
	task.delay(0.12, function()
		if not sc.fini and not sc.tPop and not sc.fige then teinterHalo(sc, sc.couleurFuite, 0.3 + 0.3 * k, 0.3) end
	end)
end

-- LEGENDARY et plus : avant le CLAC, la caisse se retient (vibre de plus en plus, rayons, lumière qui déborde)
local function tenir(sc)
	local r = sc.rareteInfo
	local coul = lumiere(r)
	sc.tenue = true
	allumerRayons(sc, 0.72, 0.5, coul)
	S.tween(sc.haloEch, 0.6, { Scale = 1.25 })
	teinterHalo(sc, coul, 0.8, 0.3)
	if sc.fondLimited then S.tween(sc.fondLimited, 0.8, { BackgroundTransparency = 0.7 }) end
	if r.id == "LIMITED" then
		sc.neige = true
		sc.neonsDefilent = true
	end
	local t0 = os.clock()
	task.spawn(function()
		while not sc.revele and not sc.fini and not sc.tPop do
			local s = os.clock() - t0
			sc.vibre = 0.012 + s * 0.06
			sc.fuite = 1.0 + s * 0.6
			if math.random() < 0.4 then etincelle(sc) end
			task.wait()
		end
		sc.vibre = 0
	end)
end

-- (v4) LA SERRURE CÈDE : cli-clac + inspiration (LB_Caisse_Declic, 0,30 s avant le CLAC), la serrure saute d'un
-- cran, la lumière déborde. fige = la caisse s'immobilise net et la tension se tait (RARE / EPIC) ; sinon (tenue de
-- LEGENDARY et plus) elle continue de se débattre.
local function declic(sc, fige)
	if sc.fini or sc.saute then return end
	local r = sc.rareteInfo
	local rang = math.clamp(r.rang, 1, 8)
	local vol = parRang(REG.DOSAGE.DECLIC, rang)
	if vol > 0 then Son.neuf("Caisse_Declic", 1, vol) end
	local coul = lumiere(r)
	sc.declic = os.clock() - sc.t0
	if fige then
		sc.fige = true
		Son.couper(sc.sonTension, 0.12)
		sc.sonTension = nil
		sc.fuite = 1.25
		sc.couleurFuite = coul
		majNeons(sc, coul, "fente")
	end
	flash(sc, coul, 0.22, 0.25)
	teinterHalo(sc, coul, 1, 0.12)
	S.tween(sc.haloEch, 0.3, { Scale = 1.12 }, Enum.EasingStyle.Back)
	if sc.bords then Fx.pulserBords(sc, 0.25, 0.5) end
	local p = sc.ptFenteA and sc.ptFenteB and (sc.ptFenteA + sc.ptFenteB) / 2 or Vector2.new(0.5, Y_CENTRE + 0.05)
	eclat(sc, 8, { coul, BLANC }, 0.4, p.X, p.Y)
	sc.trem = math.max(sc.trem, 3)
end

local function ouvrirCouvercle(sc)
	sc.tPop = os.clock() - sc.t0
	Son.couper(sc.sonTension, 0.06)
	sc.sonTension = nil
	local r = sc.rareteInfo
	local rang = math.clamp(r.rang, 1, 8)
	son("Caisse_Ouverture", 1, parRang(REG.DOSAGE.OUVERTURE, rang))
	local coul = lumiere(r)
	sc.vibre = 0
	flash(sc, coul, 0.42 + 0.04 * math.min(rang, 7), 0.4)
	teinterHalo(sc, coul, 0.95, 0.18)
	S.tween(sc.haloEch, 0.3, { Scale = 1 })
	local p = sc.ptJaillissement or Vector2.new(0.5, Y_CENTRE + 0.05)
	eclat(sc, 12 + rang * 3, r.degrade or { coul, BLANC }, 0.75, p.X, p.Y)
	Fx.colonne(sc, p, coul, 150 + rang * 22)
	Fx.anneau(sc, p, coul, 520 + rang * 70, 0.5)
	if sc.fx.pieces then Fx.pieces(sc, p, 10) end
	if sc.fx.douilles then Fx.pieces(sc, p, 6, sc.fx.secondaire) end
	-- toutes les étoiles d'éclat d'un coup
	if sc.c3 then
		for _, e in ipairs(sc.c3.eclats) do
			local cf = e.couvercle and sc.c3.globC or sc.c3.glob
			if cf then Fx.etoile(sc, projeter(sc.c3.vp, cf * e.pos, sc.monde), coul:Lerp(BLANC, 0.4), 34, 0.45) end
		end
	end
	sc.trem = math.max(sc.trem, 6 + rang)
	if sc.c2 then ouvrirCaisse2D(sc) end
end

local function derouler(sc)
	local r = sc.rareteInfo
	local rang = math.clamp(r.rang, 1, 8)
	-- la caisse arrive (elle tombe : voir etape) et atterrit à 0,30
	sc.caisseEch.Scale = 0.75
	S.tween(sc.caisseEch, 0.4, { Scale = 1 }, Enum.EasingStyle.Back)
	teinterHalo(sc, sc.fx.signature, 0.4, 0.3)
	if attendre(sc, 0.30) then
		sc.choc = { t = os.clock() - sc.t0, f = 0.022 }
		Son.neuf("Caisse_Choc", 0.85, 0.32)
		local p = sc.ptCentre or Vector2.new(0.5, Y_CENTRE)
		eclat(sc, 6, { Color3.fromRGB(214, 204, 186), BLANC }, 0.35, p.X, p.Y + 0.08)
	end
	-- les secousses
	local ts, avecChoc = planSecousses(rang)
	sc.tS1 = ts[1]
	sc.instants = {}
	for i, ti in ipairs(ts) do sc.instants[i] = ti - ts[1] end
	local tPop = ts[#ts] + parRang(REG.TENUE, rang)
	sc.tPopPrevu = tPop
	for i, ti in ipairs(ts) do
		if not attendre(sc, ti) then break end
		local k = (i - 1) / math.max(1, #ts - 1)
		if i == 1 then
			sc.sonTension = Son.neuf("Caisse_Tension", 1, parRang(REG.DOSAGE.TENSION, rang))
			if not avecChoc then son("Caisse_Secousse") end
		end
		if avecChoc then son("Caisse_Choc", 0.96 + 0.14 * k, 0.6 * (0.55 + 0.45 * k) * parRang(REG.DOSAGE.CHOC, rang)) end
		if i >= 2 then
			local v = REG.FENTE_VITESSES[math.min(i - 1, #REG.FENTE_VITESSES)]
			Son.neuf("Fente_Note", v, 0.6 * (0.6 + 0.4 * k), "Roulette_Tic", 0.95 + 0.04 * i, 0.6)
		end
		secousse(sc, i, k)
	end
	-- LEGENDARY et plus : la tenue (la montée du son de révélation commence pendant ce temps) ; la serrure cède au
	-- début de la tenue. (v4) RARE / EPIC : la serrure cède 0,30 s avant le CLAC et la caisse se FIGE (silence)
	local nomSon = sonRevele(r)
	local av = AVANCE_SON[nomSon]
	if rang >= 5 and attendre(sc, ts[#ts] + 0.12) then
		declic(sc, false)
		tenir(sc)
	elseif rang >= 3 and rang < 5 and attendre(sc, tPop - REG.AVANCE_DECLIC) then
		declic(sc, true)
	end
	if av and attendre(sc, tPop + REG.DECALAGE_REV - av) then
		sc.sonJoue = true
		sc.sonRevele = son(nomSon)
	end
	if attendre(sc, tPop) then ouvrirCouvercle(sc) end
	attendre(sc, tPop + REG.DECALAGE_REV)
	reveler(sc)
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE
---------------------------------------------------------------------------
-- projections (fente, fond de la caisse, centre, lueur) pour les effets 2D
local function majPoints(sc)
	local d3 = sc.c3
	local a, b = pointsFente(d3)
	sc.ptFenteA = projeter(d3.vp, a, sc.monde)
	sc.ptFenteB = projeter(d3.vp, b, sc.monde)
	sc.ptJaillissement = projeter(d3.vp, d3.glob * d3.jaillissement, sc.monde)
	sc.ptCentre = projeter(d3.vp, d3.glob * d3.centre, sc.monde)
	sc.ptLueur = d3.lueur and projeter(d3.vp, d3.glob * d3.lueur, sc.monde) or nil
end

local function etapeCaisse(sc, t, dt)
	-- secousse de la caisse
	local w, saut = 0, 0
	if sc.choc then
		local s = t - sc.choc.t
		w = sc.choc.f * math.sin(s * 40) * math.exp(-s * 6.5)
		if s < 0.2 then saut = math.sin(s / 0.2 * math.pi) * sc.choc.f * 6 end
	end
	if sc.vibre > 0 then w += (math.random() * 2 - 1) * sc.vibre end
	-- (v4) la serrure a cédé (RARE / EPIC) : la caisse s'immobilise net, le couvercle reste entrouvert
	local fige = sc.fige and not sc.tPop
	if fige then
		local k = math.exp(-(t - (sc.declic or t)) * 18)
		w *= k
		saut *= k
	end
	if sc.tPop then
		local sp = t - sc.tPop
		if sp < 0.3 then saut += math.sin(sp / 0.3 * math.pi) * 0.5 end
	end
	-- temps « attente » qui s'emballe pendant les secousses (les pièces Anim_* tournent de plus en plus vite)
	-- (x 4 au CLAC, puis un dernier tour rapide qui ralentit)
	local acc = 1
	if sc.tPop then
		acc = 1 + 3 * math.exp(-(t - sc.tPop) * 2)
	elseif sc.tS1 and t >= sc.tS1 then
		acc = 1 + 3 * math.clamp((t - sc.tS1) / math.max(0.3, (sc.tPopPrevu or (t + 1)) - sc.tS1), 0, 1)
		sc.tauGel = sc.tauGel or sc.tau
	end
	sc.tau += dt * acc
	if sc.caisseFinie then return end
	local chute = t < 0.30 and (1 - t / 0.30) ^ 2 or 0
	if sc.c3 then
		local d3 = sc.c3
		local ang
		if sc.tPop then
			ang = math.rad(106) * outBack(math.clamp((t - sc.tPop) / 0.34, 0, 1))
		else
			-- le couvercle se soulève à chaque secousse ; pendant la tenue il claque sans cesse
			ang = math.abs(w) * 0.9 + (sc.tenue and (0.05 + 0.04 * math.abs(math.sin(t * 31))) or 0) + (fige and 0.07 or 0)
		end
		poserCaisse(d3, { w = w, saut = saut, ang = ang, tau = sc.tau, tauGel = sc.tauGel, instants = sc.instants,
			sP = sc.tPop and (t - sc.tPop) or nil,
			sS = (sc.tS1 and t >= sc.tS1) and (t - sc.tS1) or nil,
			racine = chute > 0 and CFrame.new(d3.haut * (chute * d3.hauteur * 2.4)) or nil })
		majPoints(sc)
	elseif sc.c2 then
		majCaisse2D(sc, w, saut + chute * 4)
	end
end

local function etapeLumiere(sc, t)
	-- la lumière qui fuit par la fente (pulse à chaque secousse ; coupée au CLAC : la colonne prend le relais)
	local I = 0
	if not sc.revele and not sc.tPop then
		I = sc.fuite or 0
		if sc.choc and not sc.tenue and not sc.fige then I *= 0.55 + 0.45 * math.exp(-(t - sc.choc.t) * 5) end
	end
	local coul = sc.couleurFuite or BLANC_NEON
	if sc.fuiteDegrade or sc.neonsDefilent then
		coul = couleurDegrade(t, sc.rareteInfo)
		if not sc.revele then majNeons(sc, coul, sc.neonsDefilent and nil or "fente") end
	end
	if sc.fuiteObj then Fx.majFuite(sc.fuiteObj, sc.monde, sc.ptFenteA, sc.ptFenteB, I, coul, t) end
	-- lueur (Marqueur_Lueur) qui respire
	if sc.lueurObj and not sc.revele then
		local p = sc.ptLueur
		sc.lueurObj.cadre.Visible = p ~= nil
		if p then
			sc.lueurObj.cadre.Position = UDim2.fromScale(p.X, p.Y)
			sc.lueurObj.ech.Scale = 0.85 + 0.15 * math.sin(t * 4) + (sc.fuite or 0) * 0.35
		end
	end
	for _, r in ipairs(sc.rayons) do r.cadre.Rotation = r.base + t * 9 end
	if sc.degradeFond then sc.degradeFond.Rotation = (t * 30) % 360 end
end

local function etapeParticules(sc, t, dt)
	-- étoiles aux points d'éclat (plus souvent pendant les secousses) et ambiance de la caisse
	if not sc.revele and not sc.tPop and sc.c3 and #sc.c3.eclats > 0 then
		local periode = sc.tS1 and t >= sc.tS1 and 0.09 or 0.2
		if t - sc.tEclat > periode then
			sc.tEclat = t
			local e = sc.c3.eclats[math.random(1, #sc.c3.eclats)]
			local cf = e.couvercle and sc.c3.globC or sc.c3.glob
			if cf then
				Fx.etoile(sc, projeter(sc.c3.vp, cf * e.pos, sc.monde), (math.random() < 0.5) and BLANC or sc.fx.secondaire, 22 + math.random() * 12, 0.45)
			end
		end
	end
	if not sc.revele and t - sc.tAmbiance > (sc.tenue and 0.05 or 0.1) then
		sc.tAmbiance = t
		Fx.ambiance(sc, sc.ptCentre or Vector2.new(0.5, Y_CENTRE), sc.fx)
	end
	if sc.etincelles and t - sc.tEtincelle > (sc.periodeEtincelle or 0.07) then
		sc.tEtincelle = t
		etincelle(sc)
	end
	if sc.neige and t - sc.tNeige > 0.05 then
		sc.tNeige = t
		flocon(sc)
	end
	Fx.majConfettis(sc, dt)
end

-- (v4) icône d'un lot qui tourne : largeur = |cos| (une pièce lancée) tant que la vitesse est grande, puis pleine
function Lots.majIcone(ic, angle, vitesse, t)
	local k = math.clamp((vitesse - 60) / 700, 0, 1)
	local f = 1 - k * (1 - math.abs(math.cos(math.rad(angle))))
	local b = ic.largeur
	ic.visuel.Size = UDim2.new(b.X.Scale * f, b.X.Offset * f, b.Y.Scale, b.Y.Offset)
	ic.cadre.Position = UDim2.new(0.5, 0, 0.5, math.sin(t * 2.2) * 6)
end

local function etape(sc, dt)
	local t = os.clock() - sc.t0
	-- tremblement de l'écran
	if sc.trem > 0.4 then
		sc.monde.Position = UDim2.fromOffset((math.random() * 2 - 1) * sc.trem, (math.random() * 2 - 1) * sc.trem)
		sc.trem *= math.exp(-dt * 6)
	elseif sc.trem > 0 then
		sc.trem = 0
		sc.monde.Position = UDim2.new()
	end
	etapeCaisse(sc, t, dt)
	etapeLumiere(sc, t)
	-- l'objet tourne (très vite en jaillissant, puis doucement)
	if sc.revele then
		sc.vitesse += (38 - sc.vitesse) * math.min(1, dt * 2.4)
		sc.angle = (sc.angle + sc.vitesse * dt) % 360
		if sc.apercu then sc.apercu.placer(sc.angle) end
		if sc.apercuK then
			if sc.bundle then
				sc.apercuK.placer(sc.angle + 25)
			else
				sc.apercuK.placer(20 - sc.angle * 0.6)
			end
		end
		-- (v4) lot : l'icône se retourne comme une pièce lancée tant qu'elle tourne vite, puis flotte ; la caisse
		-- gagnée tourne sur elle-même
		if sc.iconeLot then Lots.majIcone(sc.iconeLot, sc.angle, sc.vitesse, t) end
		local d3 = sc.caisseGagnee
		if d3 then
			poserCaisse(d3, { tau = t, racine = CFrame.new(d3.centre) * CFrame.fromAxisAngle(d3.haut, math.rad(sc.angle)) * CFrame.new(-d3.centre) })
		end
	end
	etapeParticules(sc, t, dt)
	if sc.indice then
		local visible = (not sc.revele) and t >= 0.6
		local tr = visible and (0.35 + 0.3 * math.sin(t * 4)) or 1
		sc.indice.TextTransparency = tr
		if sc.indiceTrait then sc.indiceTrait.Transparency = tr end
	end
end

---------------------------------------------------------------------------
-- CRÉATION / FERMETURE
---------------------------------------------------------------------------
-- fond plein écran (il bloque les clics vers ce qu'il y a dessous ; pas de son de bouton), teinte, monde, éclair
local function creerFond(sc, nom)
	local fond = Instance.new("TextButton")
	fond.Name = nom
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(12, 14, 24)
	fond.BackgroundTransparency = 0.04
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = Z_SCENE
	fond:SetAttribute("PasDeSon", true)
	fond:SetAttribute("SansSon", true)
	fond.Parent = ctx.gui
	sc.fond = fond
	-- teinte de la rareté (bande plus claire au milieu de l'écran)
	sc.teinte = S.cadre(fond, { Name = "Teinte", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC_NEON, BackgroundTransparency = 1, ZIndex = 1 })
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = nsq(0, 0.7, 0.45, 0, 1, 0.8)
	g.Parent = sc.teinte
	return fond
end

local function creerScene(res, opts)
	-- (v4) skin OU lot (pièces, XP, caisse) : Lots.decrire lit les deux
	local d = Lots.decrire(res)
	local o = d.objet
	local r = infoRarete(d.rarete)
	local c = C.CAISSE[res.caisse or ""]
	local sc = { res = res, opts = opts or {}, objet = o, lot = d.lot, nomAffiche = d.nom, rareteInfo = r, caisse = c, t0 = os.clock(), trem = 0,
		vibre = 0, tau = 0, nbPart = 0, angle = 0, vitesse = 38, tEtincelle = 0, tNeige = 0, tEclat = 0, tAmbiance = 0, rayons = {}, connexions = {},
		confettis = {} }
	sc.couleurEtincelle = lumiere(r)
	sc.fx = lireEffets(modeleSource(c), c)
	local fond = creerFond(sc, "OuvertureCaisse")
	if r.id == "LIMITED" then
		-- LIMITED : fond rouge / or / vert sapin qui tourne
		local f = S.cadre(fond, { Name = "FondLimited", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 1 })
		local gl = Instance.new("UIGradient")
		local pts = {}
		for i, couleur in ipairs(r.degrade) do
			table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #r.degrade - 1), couleur))
		end
		gl.Color = ColorSequence.new(pts)
		gl.Parent = f
		sc.fondLimited, sc.degradeFond = f, gl
	end
	sc.monde = S.cadre(fond, { Name = "Monde", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 })
	sc.flash = S.cadre(fond, { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 3 })
	creerRayons(sc, parRang(NB_RAYONS, r.rang), lumiere(r))
	creerHalo(sc)
	if r.rang >= 4 then Fx.bords(sc, lumiere(r)) end   -- (v4) EPIC et plus : lueur aux bords de l'écran
	-- la caisse : 3D si le modèle existe, sinon 2D
	sc.caisseCadre = S.cadre(sc.monde, { Name = "Caisse", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, Y_CENTRE + 0.03),
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 3 })
	sc.caisseEch = Instance.new("UIScale")
	sc.caisseEch.Parent = sc.caisseCadre
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Caisse3D"
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(165, 165, 178)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.35, -1, -0.55)
	vp.Parent = sc.caisseCadre
	sc.c3 = c and preparerCaisse3D(vp, c, sc.fx, 1.6) or nil
	if not sc.c3 then
		vp:Destroy()
		creerCaisse2D(sc, c)
		-- (points fixes pour les effets)
		sc.ptFenteA, sc.ptFenteB = Vector2.new(0.42, Y_CENTRE + 0.02), Vector2.new(0.58, Y_CENTRE + 0.02)
		sc.ptJaillissement, sc.ptCentre = Vector2.new(0.5, Y_CENTRE + 0.06), Vector2.new(0.5, Y_CENTRE + 0.05)
	elseif sc.c3.lueur then
		sc.lueurObj = Fx.creerLueur(sc.monde, sc.fx.signature, 2)
	end
	sc.fuiteObj = Fx.creerFuite(sc.monde, 7, 4)
	creerObjet(sc)
	sc.effets = S.cadre(sc.monde, { Name = "Effets", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 5 })
	creerTextes(sc)
	creerBoutons(sc)
	return sc
end

jouerSuivante = function()
	if scene or sceneLot or #attente == 0 or not ctx.dansLobby() then return end
	local e = table.remove(attente, 1)
	if e.lot then
		M.jouerLot(e.lot, e.opts)
	else
		M.jouer(e.res, e.opts)
	end
end

fermer = function(sc, immediat)
	if sc.fini then return end
	sc.fini = true
	for _, cx in ipairs(sc.connexions) do cx:Disconnect() end
	Son.couper(sc.sonTension, 0)
	if scene == sc then scene = nil end
	if not immediat then son("Fermer") end
	sc.fond:Destroy()
	joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil or sceneLot ~= nil)
	-- dans un lot : le lot reprend (récapitulatif)
	if type(sc.opts.surFin) == "function" then
		task.spawn(sc.opts.surFin)
		return
	end
	-- le panneau des caisses recharge ses chances (objets possédés) et ses compteurs
	local Ca = ctx.modules.Caisses
	if Ca and Ca.apresOuverture and sc.caisse then task.spawn(Ca.apresOuverture, sc.caisse.id) end
	task.delay(0.35, jouerSuivante)
end

-- passer l'animation (à tout moment, après 0,35 s)
local function passer(sc)
	if sc.revele or sc.fini then return end
	if os.clock() - sc.t0 < REG.SKIP_MIN then return end
	sc.saute = true
	Son.couper(sc.sonTension, 0.05)
	task.delay(0.12, function()
		if not sc.revele and not sc.fini then pcall(reveler, sc) end
	end)
end

local function toucher(sc)
	if sc.fini then return end
	if not sc.revele then
		passer(sc)
	elseif not sc.boutonsVisibles and (os.clock() - sc.t0) - (sc.tRev or 0) > 0.3 then
		montrerBoutons(sc)
	end
end

function M.jouer(res, opts)
	if type(res) ~= "table" or type(res.id) ~= "string" then return end
	if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
	local dansLot = type(opts) == "table" and opts.dansLot == true
	if scene or (sceneLot and not dansLot) or not ctx.dansLobby() then
		table.insert(attente, { res = res, opts = opts })
		return
	end
	local ok, sc = pcall(creerScene, res, opts)
	if not ok then
		warn("[LOBBY] ouverture : " .. tostring(sc))
		local reste = ctx.gui:FindFirstChild("OuvertureCaisse")
		if reste then reste:Destroy() end
		P.toast("You got " .. Lots.decrire(res).nom .. "!", true)
		return
	end
	scene = sc
	joueur:SetAttribute("UIOuverte", true)
	table.insert(sc.connexions, RunService.RenderStepped:Connect(function(dt)
		local okE, err = pcall(etape, sc, dt)
		if not okE and not sc.erreurVue then
			sc.erreurVue = true
			warn("[LOBBY] ouverture (image) : " .. tostring(err))
		end
	end))
	table.insert(sc.connexions, sc.fond.Activated:Connect(function() toucher(sc) end))
	table.insert(sc.connexions, UserInputService.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB then
			if sc.boutonsVisibles then fermer(sc, sc.opts.dansLot == true) else passer(sc) end
		end
	end))
	-- sécurité : les boutons finissent toujours par apparaître
	task.delay(14, function()
		if sc.fini or sc.boutonsVisibles then return end
		pcall(reveler, sc)
		montrerBoutons(sc)
	end)
	task.spawn(function()
		local okD, err = pcall(derouler, sc)
		if not okD then
			warn("[LOBBY] ouverture (animation) : " .. tostring(err))
			pcall(reveler, sc)
		end
	end)
end

function M.enCours()
	return scene ~= nil or sceneLot ~= nil
end

-- (v4) une ouverture est-elle à l'écran, en route (réponse du serveur attendue) ou en file dans le lobby ?
function Lots.occupee()
	return scene ~= nil or sceneLot ~= nil or Diff.enVol > 0 or (#attente > 0 and ctx.dansLobby())
end

-- (v4) lance f APRÈS l'ouverture en cours : rien à l'écran ni en route depuis 0,45 s (le délai couvre aussi un
-- événement « palier » arrivé une fraction de seconde AVANT le résultat de l'ouverture). Sert au bandeau
-- « TIER n UNLOCKED » quand l'XP d'un lot fait passer un palier : il vient après la révélation, jamais avant.
function M.differer(f)
	if type(f) ~= "function" then return end
	table.insert(Diff.liste, f)
	if Diff.attente then return end
	Diff.attente = true
	task.spawn(function()
		local debut, libreDepuis = os.clock(), nil
		while os.clock() - debut < 120 do   -- (sécurité : jamais plus de 2 min d'attente)
			if Lots.occupee() then
				libreDepuis = nil
			else
				libreDepuis = libreDepuis or os.clock()
				if os.clock() - libreDepuis >= 0.45 then break end
			end
			task.wait(0.1)
		end
		Diff.attente = false
		local liste = Diff.liste
		Diff.liste = {}
		for _, g in ipairs(liste) do
			task.spawn(function()
				local ok, err = pcall(g)
				if not ok then warn("[LOBBY] ouverture (après) : " .. tostring(err)) end
			end)
		end
	end)
end

---------------------------------------------------------------------------
-- LE LOT : 2 à 5 caisses d'un coup (OPEN ALL, cadeau du 10e jour)
---------------------------------------------------------------------------
local Lot = {}

-- (v4) LUEUR DOUCE : 3 disques très transparents empilés (pas de bord dur, pas de gros cercle qui déborde sur les
-- caisses voisines comme en v3) ; teinterLueur(l, couleur, force, duree) : force 1 = lueur normale
REG.TRANSP_LUEUR = { 0.9, 0.84, 0.76 }
function Lot.lueur(parent, couleur, props)
	local f = S.cadre(parent, { Name = "Lueur", BackgroundTransparency = 1 })
	appliquer(f, props)
	Instance.new("UIAspectRatioConstraint").Parent = f
	local couches = {}
	for i, k in ipairs({ 1, 0.7, 0.44 }) do
		couches[i] = rond(S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(k, k),
			BackgroundColor3 = couleur, BackgroundTransparency = 1, ZIndex = f.ZIndex }))
	end
	return { cadre = f, couches = couches }
end

function Lot.teinterLueur(lu, couleur, force, duree)
	for i, c in ipairs(lu.couches) do
		local but = { BackgroundColor3 = couleur, BackgroundTransparency = math.clamp(1 - (1 - REG.TRANSP_LUEUR[i]) * force, 0, 1) }
		if duree and duree > 0 then S.tween(c, duree, but) else appliquer(c, but) end
	end
end

function Lot.attendre(sl, instant)
	while not sl.saute and not sl.fini and (os.clock() - sl.t0) < instant do
		task.wait()
	end
	return not sl.saute and not sl.fini
end

function Lot.creerSlot(sl, it, k, n, pas)
	local x = 0.5 + (k - (n + 1) / 2) * pas
	local slot = S.cadre(sl.monde, { Name = "Caisse" .. k, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, 0.45),
		Size = UDim2.fromScale(pas * 0.98, 0.42), BackgroundTransparency = 1, ZIndex = 3 })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.01
	ech.Parent = slot
	it.slot, it.ech, it.x, it.angle, it.vitesse = slot, ech, x, math.random(0, 359), 40
	-- lueur douce derrière la caisse (elle prend la couleur de la rareté à l'ouverture)
	it.halo = Lot.lueur(slot, sl.fx.signature, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.55),
		Size = UDim2.fromScale(0.95, 0.95), ZIndex = 1 })
	Lot.teinterLueur(it.halo, sl.fx.signature, 0.7)
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(165, 165, 178)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.35, -1, -0.55)
	vp.ZIndex = 2
	vp.Parent = slot
	it.c3 = sl.caisse and preparerCaisse3D(vp, sl.caisse, sl.fx, 1.45) or nil
	if not it.c3 then
		vp:Destroy()
		local img = sl.caisse and S.img("caisse_" .. (sl.caisse.base or sl.caisse.id))
		if img then
			it.img = S.image(slot, { Image = img, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.58), Size = UDim2.fromScale(0.95, 0.6),
				ScaleType = Enum.ScaleType.Fit, ZIndex = 2 })
		end
	end
	it.fuiteObj = Fx.creerFuite(sl.monde, 5, 4)
	-- l'objet (caché) qui jaillira au-dessus de la caisse
	local obj = S.cadre(slot, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.4), Size = UDim2.fromScale(1.15, 0.62),
		BackgroundTransparency = 1, ZIndex = 4, Visible = false })
	local oe = Instance.new("UIScale")
	oe.Parent = obj
	it.objetCadre, it.objetEch = obj, oe
	local o = it.objet
	if it.lot then
		-- (v4) lot : son icône (une caisse gagnée en image ici, pas en 3D : 5 caisses 3D d'un coup, c'est assez)
		it.iconeLot = Lots.icone(obj, it.lot, 120, 4)
	else
		local genre = (o and o.type == "couteau") and "Knife" or "Sheriff"
		if o then
			it.apercu = vueArme(obj, genre, o.id, it.rareteInfo.id, { recul = 1.05 }, nil, 110)
		else
			plaque(obj, it.rareteInfo.id, genre, 110)
		end
	end
	it.tag = etiquetteRarete(slot, it.rareteInfo.id, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.96), Visible = false, ZIndex = 5 }, 17)
	it.tagEch = Instance.new("UIScale")
	it.tagEch.Parent = it.tag
end

function Lot.creer(liste, opts)
	local c = C.CAISSE[liste[1].caisse or ""]
	local items = {}
	for i, res in ipairs(liste) do
		local d = Lots.decrire(res)   -- (v4) skin ou lot
		local r = infoRarete(d.rarete)
		table.insert(items, { res = res, objet = d.objet, lot = d.lot, nom = d.nom, rareteInfo = r, rang = r.rang, i = i })
	end
	-- la meilleure en dernier (à droite)
	table.sort(items, function(a, b)
		if a.rang ~= b.rang then return a.rang < b.rang end
		return a.i < b.i
	end)
	local sl = { lot = true, liste = liste, opts = opts or {}, caisse = c, items = items, t0 = os.clock(), trem = 0, nbPart = 0,
		connexions = {}, confettis = {}, tau = 0, tAmbiance = 0 }
	sl.fx = lireEffets(modeleSource(c), c)
	creerFond(sl, "OuvertureLot")
	sl.monde = S.cadre(sl.fond, { Name = "Monde", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 })
	sl.flash = S.cadre(sl.fond, { Name = "Flash", Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BackgroundTransparency = 1, ZIndex = 3 })
	-- titre : « CHRISTMAS CRATE X2 » + « x5 »
	local haut = S.cadre(sl.fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.075), Size = UDim2.fromOffset(0, 46),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, ZIndex = 4 })
	local l = S.liste(haut, 12, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	txt(haut, { Size = UDim2.fromOffset(0, 46), AutomaticSize = Enum.AutomaticSize.X, Text = c and c.nom or "CRATE", TextSize = 34,
		TextColor3 = c and c.couleur:Lerp(BLANC, 0.35) or BLANC, LayoutOrder = 1, ZIndex = 4 }, 2.5)
	local px = S.cadre(haut, { Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = OR, LayoutOrder = 2, ZIndex = 4 })
	S.arrondi(px, 20)
	S.contour(px, 2.5, ENCRE, 0)
	S.marge(px, 0, 14, 0, 14)
	txt(px, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "x" .. #items, TextSize = 28, TextColor3 = ENCRE, ZIndex = 4 }, 1)
	-- les caisses
	local n = #items
	sl.pas = math.min(0.19, 0.92 / n)
	for k, it in ipairs(items) do Lot.creerSlot(sl, it, k, n, sl.pas) end
	sl.effets = S.cadre(sl.monde, { Name = "Effets", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 5 })
	sl.indice = txt(sl.fond, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -16), Size = UDim2.new(1, 0, 0, 24),
		Text = S.tactile() and "TAP TO SKIP" or "CLICK TO SKIP", TextSize = 17, TextColor3 = GRIS, TextTransparency = 1, ZIndex = 4 })
	sl.indiceTrait = trait(sl.indice, 1.5)
	sl.indiceTrait.Transparency = 1
	return sl
end

-- une caisse du lot s'ouvre ; fort = la dernière (la meilleure) ; avecSon = faux quand on a passé l'animation
function Lot.ouvrirSlot(sl, it, fort, avecSon)
	if it.ouvert or sl.fini then return end
	it.ouvert = true
	it.tPop = os.clock() - sl.t0
	it.lumiere = 0
	local r = it.rareteInfo
	local coul = lumiere(r)
	local rang = math.clamp(r.rang, 1, 8)
	majNeonsD3(it.c3, coul)
	if avecSon then
		Son.neuf("Caisse_Pop", fort and 1 or (0.97 + math.random() * 0.06), 0.6, "Caisse_Ouverture", 1.08, 0.4)
		if fort then
			-- la meilleure : son vrai son de révélation (Legendary et plus : déjà lancé pendant sa tenue)
			if not it.sonJoue then
				task.delay(0.1, function() if not sl.fini then son(sonRevele(r)) end end)
			end
		else
			task.delay(0.06, function()
				if not sl.fini then Son.neuf("Fente_Note", REG.FENTE_VITESSES[math.min(rang, 7)], 0.5, "Roulette_Tic", 0.9 + 0.05 * rang, 0.6) end
			end)
		end
	end
	local p = it.ptJaillissement or Vector2.new(it.x, 0.5)
	Fx.colonne(sl, p, coul, 60 + rang * 12, 0.7)
	eclat(sl, 6 + rang * 3, r.degrade or { coul, BLANC }, 0.35 + rang * 0.06, p.X, p.Y)
	if rang >= 3 then Fx.anneau(sl, p, coul, 160 + rang * 40, 0.45) end
	Lot.teinterLueur(it.halo, coul, math.min(1.3, 0.75 + rang * 0.08), 0.25)
	if fort then
		flash(sl, coul, math.min(0.8, 0.35 + rang * 0.06), 0.5)
		sl.trem = math.max(sl.trem, parRang(TREMBLEMENT, rang) * 0.8 + 3)
		Fx.confettis(sl, Vector2.new(it.x, 0.32), 12 + math.min(rang, 7) * 6, r.degrade or { coul, BLANC, coul:Lerp(BLANC, 0.5) }, 0.75)
		S.tween(it.ech, 0.35, { Scale = 1.12 }, Enum.EasingStyle.Back)
		if rang >= 5 then Fx.anneau(sl, Vector2.new(it.x, 0.4), coul:Lerp(BLANC, 0.3), 800, 0.6) end
	end
	-- l'objet jaillit au-dessus de la caisse, la rareté tombe dessous
	task.delay(0.1, function()
		if sl.fini then return end
		it.objetCadre.Visible = true
		it.objetCadre.Position = UDim2.fromScale(0.5, 0.62)
		S.tween(it.objetCadre, 0.4, { Position = UDim2.fromScale(0.5, 0.36) }, Enum.EasingStyle.Back)
		it.objetEch.Scale = 0.2
		S.tween(it.objetEch, 0.45, { Scale = 1 }, Enum.EasingStyle.Back)
		it.vitesse = 720
		it.tag.Visible = true
		it.tagEch.Scale = 1.8
		S.tween(it.tagEch, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
		if it.c3 then S.tween(it.c3.vp, 0.5, { ImageTransparency = 0.75 }) end
		if it.img then S.tween(it.img, 0.5, { ImageTransparency = 0.75 }) end
	end)
end

-- la meilleure (LEGENDARY et plus) se retient avant de s'ouvrir
function Lot.tenir(sl, it)
	local coul = lumiere(it.rareteInfo)
	it.tenue = true
	it.lumiere = 1.1
	Lot.teinterLueur(it.halo, coul, 1.5, 0.5)
	S.tween(it.halo.cadre, 0.5, { Size = UDim2.fromScale(1.25, 1.25) })
	S.tween(sl.teinte, 0.5, { BackgroundColor3 = coul, BackgroundTransparency = 0.84 })
	S.tween(it.ech, 0.5, { Scale = 1.1 })
	local t0 = os.clock()
	task.spawn(function()
		while not it.ouvert and not sl.fini do
			it.vibre = 0.01 + (os.clock() - t0) * 0.06
			if math.random() < 0.3 then
				eclat(sl, 1, { coul, BLANC }, 0.25, it.x + (math.random() - 0.5) * sl.pas, 0.45 + (math.random() - 0.5) * 0.2)
			end
			task.wait()
		end
		it.vibre = 0
	end)
end

-- HOLLYQUILL dans le lot : son moment LIMITED complet (l'écran d'une caisse), puis retour au lot
function Lot.momentLimited(sl, it)
	if sl.fini or it.limitedLance then return end
	it.limitedLance = true
	Son.couper(sl.sonTension, 0.06)
	sl.sonTension = nil
	sl.fond.Visible = false
	local fini = false
	M.jouer(it.res, { mode = "gratuite", dansLot = true, surFin = function() fini = true end })
	while not fini and not sl.fini and scene ~= nil do task.wait(0.1) end
	if sl.fini then return end
	sl.fond.Visible = true
	Lot.ouvrirSlot(sl, it, false, false)
end

function Lot.derouler(sl)
	local items = sl.items
	local n = #items
	-- elles tombent l'une après l'autre
	for k, it in ipairs(items) do
		task.delay(0.08 * (k - 1), function()
			if sl.fini then return end
			it.ech.Scale = 0.3
			S.tween(it.ech, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
			it.choc = { t = os.clock() - sl.t0 + 0.2, f = 0.02 }
		end)
	end
	if Lot.attendre(sl, 0.35) then Son.neuf("Caisse_Choc", 0.9, 0.35) end
	-- 3 secousses ENSEMBLE, de plus en plus fortes ; dès la 2e, chacune laisse fuir la vraie couleur de SA rareté
	local avecChoc = Son.existe("Caisse_Choc")
	local ts = avecChoc and { 0.70, 1.06, 1.34 } or { 0.70, 1.15, 1.55 }
	sl.instants = {}
	for i, ti in ipairs(ts) do sl.instants[i] = ti - ts[1] end
	for i, ti in ipairs(ts) do
		if not Lot.attendre(sl, ti) then break end
		local k = (i - 1) / 2
		if i == 1 then
			sl.sonTension = Son.neuf("Caisse_Tension", 1, 0.5)
			if not avecChoc then son("Caisse_Secousse") end
		end
		if avecChoc then son("Caisse_Choc", 0.96 + 0.1 * k, 0.6 * (0.6 + 0.4 * k)) end
		sl.trem = math.max(sl.trem, 3 + 6 * k)
		for _, it in ipairs(items) do
			it.choc = { t = os.clock() - sl.t0 + math.random() * 0.05, f = 0.04 + 0.05 * k }
			if i == 1 then
				it.couleurFuite, it.lumiere = BLANC_NEON, 0.35
			else
				it.couleurFuite, it.lumiere = lumiere(it.rareteInfo), 0.5 + 0.4 * k
			end
			majNeonsD3(it.c3, it.couleurFuite, "fente")
		end
	end
	-- elles s'ouvrent l'une après l'autre, de plus en plus vite, la meilleure en dernier
	local t, pasO = ts[#ts] + 0.36, 0.62
	for k, it in ipairs(items) do
		if sl.saute or sl.fini then break end
		local dernier = k == n
		if it.rareteInfo.id == "LIMITED" then
			if not Lot.attendre(sl, t) then break end
			Lot.momentLimited(sl, it)
			t = (os.clock() - sl.t0) + 0.4
		else
			if dernier and it.rang >= 5 then
				-- tenue : elle tremble, sa lumière monte, la montée de son son de révélation commence
				if not Lot.attendre(sl, t) then break end
				Lot.tenir(sl, it)
				local nomSon = sonRevele(it.rareteInfo)
				local av = AVANCE_SON[nomSon] or 0
				local tOuv = t + math.max(0.5, av - 0.1)
				if Lot.attendre(sl, tOuv + 0.1 - av) then
					son(nomSon)
					it.sonJoue = true
				end
				t = tOuv
			end
			if not Lot.attendre(sl, t) then break end
			Lot.ouvrirSlot(sl, it, dernier, true)
			t += pasO
			pasO = math.max(0.3, pasO * 0.8)
		end
	end
	if sl.fini then return end
	-- animation passée : le reste s'ouvre d'un coup (un HOLLYQUILL garde son moment)
	if sl.saute then
		local premier = true
		for _, it in ipairs(items) do
			if not it.ouvert and it.rareteInfo.id ~= "LIMITED" then
				Lot.ouvrirSlot(sl, it, false, premier)
				premier = false
			end
		end
		for _, it in ipairs(items) do
			if not it.ouvert and it.rareteInfo.id == "LIMITED" then Lot.momentLimited(sl, it) end
		end
	end
	if sl.fini then return end
	if not sl.saute then
		local best = items[n]
		local reste = best.rareteInfo.id == "LIMITED" and 0.4 or (0.6 + 0.12 * math.min(best.rang, 7))
		task.wait(reste)
	else
		task.wait(0.25)
	end
	Lot.recap(sl)
end

function Lot.majBoutons(sl)
	if sl.fini or not sl.bEncore then return end
	for _, it in ipairs(sl.items) do
		local o = it.objet
		if it.bEquip and o then
			local equipe = estEquipeObjet(o)
			griser(it.bEquip, equipe or sl.occupe == true, equipe and "EQUIPPED" or (o.bundle and "EQUIP BOTH" or "EQUIP"))
		end
	end
	local id = sl.caisse and sl.caisse.id
	local nb = id and Et.caisses(id) or 0
	sl.bEncore.Visible = nb > 0
	if nb >= 2 then
		griser(sl.bEncore, sl.occupe == true, "OPEN ALL (" .. math.min(nb, 5) .. ")")
	elseif nb == 1 then
		griser(sl.bEncore, sl.occupe == true, "OPEN ANOTHER  -  FREE (1)")
	end
end

function Lot.equiper(sl, it)
	local o = it.objet
	if sl.occupe or sl.fini or not o or estEquipeObjet(o) then return end
	sl.occupe = true
	equiperObjet(o)
	sl.occupe = false
	Lot.majBoutons(sl)
end

-- (v4) texte et couleur du statut d'un lot (carte du récapitulatif)
function Lots.statut(r)
	if r.t == "pieces" then return "Added to your coins!", PIECE end
	if r.t == "xp" then return "Battle Pass XP!", S.THEME and S.THEME.cyan or Color3.fromRGB(70, 210, 255) end
	if r.t == "caisse" then return "Added to your crates!", VERT end
	return "", GRIS
end

-- une carte du récapitulatif (v4, plus claire) : bande de la couleur de la rareté en haut, nom, rareté, statut
-- (NEW! / +X COINS / ce que fait le lot), numéro (HOLLYQUILL), EQUIP seulement pour un skin pas encore équipé
function Lot.carte(sl, it, meilleur)
	local r = it.rareteInfo
	local o = it.objet
	local carte = panneau(sl.monde, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(it.x, 0.6), Size = UDim2.fromScale(sl.pas * 0.94, 0.235), ZIndex = 4 })
	local tr = Instance.new("UIStroke")
	tr.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	tr.Thickness = meilleur and 4 or 2.5
	tr.Color = r.degrade and BLANC or lumiere(r)
	tr.Parent = carte
	if r.degrade then
		local g = Instance.new("UIGradient")
		local pts = {}
		for i, couleur in ipairs(r.degrade) do table.insert(pts, ColorSequenceKeypoint.new((i - 1) / math.max(1, #r.degrade - 1), couleur)) end
		g.Color = ColorSequence.new(pts)
		g.Parent = tr
	end
	-- bande de la rareté en haut de la carte
	local bande = S.cadre(carte, { Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 0, 7), ZIndex = 5 })
	S.arrondi(bande, 4)
	S.peindreRarete(bande, r.id)
	local ech = Instance.new("UIScale")
	ech.Scale = 0.3
	ech.Parent = carte
	S.tween(ech, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
	local dedans = S.cadre(carte, { Position = UDim2.fromOffset(0, 10), Size = UDim2.new(1, 0, 1, -10), BackgroundTransparency = 1, ZIndex = 5 })
	S.marge(dedans, 4, 6, 6, 6)
	local l = S.liste(dedans, 4, false, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local nom = txt(dedans, { Size = UDim2.new(1, 0, 0, 26), Text = it.nom or tostring(it.res.id), TextSize = 22, TextScaled = true,
		LayoutOrder = 1, ZIndex = 5 }, 2)
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 22
	lim.Parent = nom
	if r.degrade then
		S.peindreRarete(nom, r.id, "TextColor3")
	elseif r.rang >= 3 then
		nom.TextColor3 = r.couleur:Lerp(BLANC, 0.45)
	end
	etiquetteRarete(dedans, r.id, { LayoutOrder = 2, ZIndex = 5 }, 14)
	if it.lot then
		local texte, couleur = Lots.statut(it.lot)
		local st = txt(dedans, { Size = UDim2.new(1, 0, 0, 20), Text = texte, TextScaled = true, TextColor3 = couleur, LayoutOrder = 3, ZIndex = 5 }, 1.5)
		local lst = Instance.new("UITextSizeConstraint")
		lst.MaxTextSize = 16
		lst.Parent = st
	elseif it.res.doublon then
		local ligne = S.cadre(dedans, { Size = UDim2.new(1, 0, 0, 24), BackgroundTransparency = 1, LayoutOrder = 3, ZIndex = 5 })
		local ll = S.liste(ligne, 4, true, Enum.HorizontalAlignment.Center)
		ll.VerticalAlignment = Enum.VerticalAlignment.Center
		S.icPiece(ligne, 20, { LayoutOrder = 1, ZIndex = 5 })
		txt(ligne, { Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 2, ZIndex = 5,
			Text = "+" .. C.formater(math.floor(tonumber(it.res.pieces) or 0)) .. " COINS", TextSize = 18, TextColor3 = PIECE }, 1.5)
	else
		pilule(dedans, "NEW!", VERT, 3, 15)
	end
	if tonumber(it.res.numero) then
		txt(dedans, { Size = UDim2.new(1, 0, 0, 20), Text = "#" .. tostring(it.res.numero) .. " / " .. tostring(C.NOEL.LIMITE), TextSize = 18,
			TextColor3 = OR, LayoutOrder = 4, ZIndex = 5 }, 1.5)
	end
	if o and not estEquipeObjet(o) then
		it.bEquip = bouton("Vert", dedans, o.bundle and "EQUIP BOTH" or "EQUIP", { Size = UDim2.new(1, -6, 0, S.tactile() and 44 or 38), TextSize = 17,
			LayoutOrder = 5, ZIndex = 6 })
		it.bEquip.Activated:Connect(function() Lot.equiper(sl, it) end)
	end
	if meilleur then
		local ruban = S.cadre(carte, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, -4), Size = UDim2.fromOffset(0, 26),
			AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = OR, ZIndex = 7 })
		S.arrondi(ruban, 13)
		S.contour(ruban, 2, ENCRE, 0)
		S.marge(ruban, 0, 10, 0, 10)
		txt(ruban, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "BEST!", TextSize = 17, TextColor3 = ENCRE, ZIndex = 7 }, 1)
	end
	it.carte = carte
end

function Lot.encore(sl)
	if sl.occupe or sl.fini or not sl.caisse then return end
	local id = sl.caisse.id
	local nb = Et.caisses(id)
	if nb <= 0 then
		P.toast("No crate to open", false)
		Lot.majBoutons(sl)
		return
	end
	sl.occupe = true
	Lot.majBoutons(sl)
	local ok, msg = M.ouvrirLot(id, math.min(nb, 5))
	sl.occupe = false
	if ok then
		Lot.fermer(sl, true) -- (le nouveau lot attend son tour : il part juste après)
	else
		P.toast(type(msg) == "string" and msg or "Try again", false)
		Lot.majBoutons(sl)
	end
end

function Lot.montrerBoutons(sl)
	if sl.fini or sl.boutonsVisibles then return end
	sl.boutonsVisibles = true
	local h = S.tactile() and 58 or 54
	local barre = S.cadre(sl.fond, { Name = "Boutons", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.905, 30),
		Size = UDim2.new(1, -40, 0, h + 12), BackgroundTransparency = 1, ZIndex = 5 })
	local l = S.liste(barre, 14, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	sl.bEncore = bouton("Bleu", barre, "OPEN ALL", { Size = UDim2.fromOffset(330, h), LayoutOrder = 1, TextSize = 21, ZIndex = 5 })
	local bFermer = bouton("Gris", barre, "CLOSE", { Size = UDim2.fromOffset(150, h), LayoutOrder = 2, TextSize = 22, ZIndex = 5 })
	sl.bEncore.Activated:Connect(function() Lot.encore(sl) end)
	bFermer.Activated:Connect(function() Lot.fermer(sl) end)
	Lot.majBoutons(sl)
	S.tween(barre, 0.3, { Position = UDim2.fromScale(0.5, 0.905) }, Enum.EasingStyle.Back)
end

-- (v4) une pastille du total, en haut du récapitulatif : icône + montant (sans mots : rien à traduire)
function Lot.pastilleTotal(parent, ordre, icone, texte, couleur)
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 42), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = FOND, BackgroundTransparency = 0.08,
		LayoutOrder = ordre, ZIndex = 4 })
	S.arrondi(f, 21)
	S.contour(f, 2.5, ENCRE, 0)
	S.marge(f, 0, 14, 0, 8)
	local l = S.liste(f, 6, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local ic = Lots.icone(f, icone, 34, 4)
	ic.cadre.AnchorPoint = Vector2.new(0, 0)
	ic.cadre.LayoutOrder = 1
	txt(f, { Size = UDim2.fromOffset(0, 42), AutomaticSize = Enum.AutomaticSize.X, Text = texte, TextSize = 24, TextColor3 = couleur, LayoutOrder = 2, ZIndex = 4 }, 2)
	return f
end

-- le récapitulatif des caisses du lot (v4) : les caisses s'effacent, chaque objet se pose au centre de sa lumière,
-- une carte claire par objet, le TOTAL gagné en haut (pièces, XP, caisses)
function Lot.recap(sl)
	if sl.fini or sl.recapFait then return end
	sl.recapFait = true
	Son.couper(sl.sonTension, 0.06)
	sl.sonTension = nil
	local items = sl.items
	local tot = { pieces = 0, xp = 0, caisses = 0, idCaisse = nil }
	for _, it in ipairs(items) do
		if not it.ouvert then Lot.ouvrirSlot(sl, it, false, false) end
		local r = it.lot
		if r then
			local n = math.floor(tonumber(r.n) or 0)
			if r.t == "pieces" then
				tot.pieces += n
			elseif r.t == "xp" then
				tot.xp += n
			elseif r.t == "caisse" then
				tot.caisses += math.max(1, n)
				tot.idCaisse = tot.idCaisse or r.id
			end
		elseif it.res.doublon then
			tot.pieces += math.floor(tonumber(it.res.pieces) or 0)
		end
	end
	for _, it in ipairs(items) do
		S.tween(it.slot, 0.4, { Position = UDim2.fromScale(it.x, 0.37) })
		S.tween(it.ech, 0.4, { Scale = 0.85 })
		if it.c3 then S.tween(it.c3.vp, 0.35, { ImageTransparency = 1 }) end
		if it.img then S.tween(it.img, 0.35, { ImageTransparency = 1 }) end
		S.tween(it.objetCadre, 0.4, { Position = UDim2.fromScale(0.5, 0.48) }, Enum.EasingStyle.Back)
		S.tween(it.objetEch, 0.4, { Scale = 1.08 }, Enum.EasingStyle.Back)
		S.tween(it.halo.cadre, 0.4, { Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(1.05, 1.05) })
		it.tag.Visible = false -- (la rareté passe sur la carte)
	end
	local best = items[#items]
	for k, it in ipairs(items) do
		task.delay(0.15 + 0.09 * (k - 1), function()
			if sl.fini then return end
			Lot.carte(sl, it, it == best and best.rang >= 4)
			Lot.majBoutons(sl)
			Son.v4("Recap_Carte", 0.95 + 0.05 * k, 0.6)
		end)
	end
	-- le total, en haut
	local nbTot = (tot.pieces > 0 and 1 or 0) + (tot.xp > 0 and 1 or 0) + (tot.caisses > 0 and 1 or 0)
	if nbTot > 0 then
		task.delay(0.25 + 0.09 * #items, function()
			if sl.fini then return end
			local rangee = S.cadre(sl.fond, { Name = "Total", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.15), Size = UDim2.fromOffset(0, 44),
				AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, ZIndex = 4 })
			local l = S.liste(rangee, 10, true)
			l.VerticalAlignment = Enum.VerticalAlignment.Center
			if tot.pieces > 0 then Lot.pastilleTotal(rangee, 1, { t = "pieces", n = tot.pieces }, "+" .. C.formater(tot.pieces), PIECE) end
			if tot.xp > 0 then
				Lot.pastilleTotal(rangee, 2, { t = "xp", n = tot.xp }, "+" .. C.formater(tot.xp) .. " XP", S.THEME and S.THEME.cyan or Color3.fromRGB(70, 210, 255))
			end
			if tot.caisses > 0 then Lot.pastilleTotal(rangee, 3, { t = "caisse", id = tot.idCaisse, n = tot.caisses }, "x" .. tot.caisses, VERT) end
			local e = Instance.new("UIScale")
			e.Scale = 0.4
			e.Parent = rangee
			S.tween(e, 0.3, { Scale = 1 }, Enum.EasingStyle.Back)
			if tot.pieces > 0 then
				Son.v4("Lot_Pieces", 1, 0.5)
			elseif tot.xp > 0 then
				Son.v4("Lot_XP", 1, 0.5)
			else
				Son.v4("Lot_Caisse", 1, 0.5)
			end
		end)
	end
	task.delay(0.35 + 0.09 * #items, function() Lot.montrerBoutons(sl) end)
end

function Lot.etape(sl, dt)
	local t = os.clock() - sl.t0
	if sl.trem > 0.4 then
		sl.monde.Position = UDim2.fromOffset((math.random() * 2 - 1) * sl.trem, (math.random() * 2 - 1) * sl.trem)
		sl.trem *= math.exp(-dt * 6)
	elseif sl.trem > 0 then
		sl.trem = 0
		sl.monde.Position = UDim2.new()
	end
	if t >= 0.7 then sl.tauGel = sl.tauGel or sl.tau end
	sl.tau += dt * ((t >= 0.7 and not sl.recapFait) and 2.2 or 1)
	for _, it in ipairs(sl.items) do
		local w, saut = 0, 0
		if it.choc then
			local s = t - it.choc.t
			if s >= 0 then
				w = it.choc.f * math.sin(s * 40) * math.exp(-s * 6.5)
				if s < 0.2 then saut = math.sin(s / 0.2 * math.pi) * it.choc.f * 6 end
			end
		end
		if it.vibre and it.vibre > 0 then w += (math.random() * 2 - 1) * it.vibre end
		local figee = it.tPop and t - it.tPop > 0.9
		if it.c3 and not figee then
			local ang = it.tPop and math.rad(106) * outBack(math.clamp((t - it.tPop) / 0.34, 0, 1)) or math.abs(w) * 0.9
			poserCaisse(it.c3, { w = w, saut = saut, ang = ang, tau = sl.tau, tauGel = sl.tauGel, instants = sl.instants,
				sP = it.tPop and (t - it.tPop) or nil, sS = t >= 0.7 and (t - 0.7) or nil })
			local a, b = pointsFente(it.c3)
			it.ptA, it.ptB = projeter(it.c3.vp, a, sl.monde), projeter(it.c3.vp, b, sl.monde)
			it.ptJaillissement = projeter(it.c3.vp, it.c3.glob * it.c3.jaillissement, sl.monde)
		elseif it.img then
			it.img.Rotation = math.deg(w) * 1.2
		end
		local I = (not it.tPop) and (it.lumiere or 0) or 0
		if it.choc and not it.tenue then I *= 0.55 + 0.45 * math.exp(-math.max(0, t - it.choc.t) * 5) end
		local coul = it.couleurFuite or BLANC_NEON
		if it.rareteInfo.id == "LIMITED" and it.couleurFuite ~= BLANC_NEON and it.couleurFuite then coul = couleurDegrade(t, it.rareteInfo) end
		Fx.majFuite(it.fuiteObj, sl.monde, it.ptA, it.ptB, I * 0.8, coul, t)
		if (it.apercu or it.iconeLot) and it.objetCadre.Visible then
			it.vitesse += (40 - it.vitesse) * math.min(1, dt * 2.4)
			it.angle = (it.angle + it.vitesse * dt) % 360
			if it.apercu then it.apercu.placer(it.angle) end
			if it.iconeLot then Lots.majIcone(it.iconeLot, it.angle, it.vitesse, t + it.i) end
		end
	end
	if not sl.recapFait and t - sl.tAmbiance > 0.14 then
		sl.tAmbiance = t
		local it = sl.items[math.random(1, #sl.items)]
		if not it.ouvert then Fx.ambiance(sl, Vector2.new(it.x, 0.5), sl.fx) end
	end
	Fx.majConfettis(sl, dt)
	local tr = (not sl.recapFait and t >= 0.6) and (0.35 + 0.3 * math.sin(t * 4)) or 1
	sl.indice.TextTransparency = tr
	sl.indiceTrait.Transparency = tr
end

function Lot.fermer(sl, immediat)
	if sl.fini then return end
	sl.fini = true
	for _, cx in ipairs(sl.connexions) do cx:Disconnect() end
	Son.couper(sl.sonTension, 0)
	if sceneLot == sl then sceneLot = nil end
	if not immediat then son("Fermer") end
	sl.fond:Destroy()
	joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil or scene ~= nil)
	local Ca = ctx.modules.Caisses
	if Ca and Ca.apresOuverture and sl.caisse then task.spawn(Ca.apresOuverture, sl.caisse.id) end
	task.delay(0.35, jouerSuivante)
end

function Lot.toucher(sl)
	if sl.fini or scene ~= nil then return end
	if not sl.recapFait then
		if os.clock() - sl.t0 < REG.SKIP_MIN then return end
		sl.saute = true
		Son.couper(sl.sonTension, 0.05)
	elseif not sl.boutonsVisibles then
		Lot.montrerBoutons(sl)
	end
end

function M.jouerLot(liste, opts)
	if type(liste) ~= "table" then return end
	local propre = {}
	for _, res in ipairs(liste) do
		if type(res) == "table" and type(res.id) == "string" then
			table.insert(propre, res)
			if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
		end
	end
	if #propre == 0 then return end
	if #propre == 1 then
		M.jouer(propre[1], opts)
		return
	end
	-- plus de 5 (panneau admin) : des lots de 5 au plus, l'un après l'autre
	if #propre > 5 then
		for i = 1, #propre, 5 do
			M.jouerLot(table.move(propre, i, math.min(i + 4, #propre), 1, {}), opts)
		end
		return
	end
	if scene or sceneLot or not ctx.dansLobby() then
		table.insert(attente, { lot = propre, opts = opts })
		return
	end
	local ok, sl = pcall(Lot.creer, propre, opts)
	if not ok then
		warn("[LOBBY] ouverture du lot : " .. tostring(sl))
		local reste = ctx.gui:FindFirstChild("OuvertureLot")
		if reste then reste:Destroy() end
		-- secours : les caisses une par une
		for _, res in ipairs(propre) do table.insert(attente, { res = res, opts = opts }) end
		jouerSuivante()
		return
	end
	sceneLot = sl
	joueur:SetAttribute("UIOuverte", true)
	table.insert(sl.connexions, RunService.RenderStepped:Connect(function(dt)
		local okE, err = pcall(Lot.etape, sl, dt)
		if not okE and not sl.erreurVue then
			sl.erreurVue = true
			warn("[LOBBY] ouverture du lot (image) : " .. tostring(err))
		end
	end))
	table.insert(sl.connexions, sl.fond.Activated:Connect(function() Lot.toucher(sl) end))
	table.insert(sl.connexions, UserInputService.InputBegan:Connect(function(input)
		if scene ~= nil then return end -- (l'écran LIMITED est par-dessus : c'est lui qui écoute)
		if input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB then
			if sl.boutonsVisibles then Lot.fermer(sl) else Lot.toucher(sl) end
		end
	end))
	-- sécurité : le récapitulatif finit toujours par apparaître
	task.delay(30, function()
		if sl.fini or sl.recapFait or scene ~= nil then return end
		pcall(Lot.recap, sl)
	end)
	task.spawn(function()
		local okD, err = pcall(Lot.derouler, sl)
		if not okD then
			warn("[LOBBY] ouverture du lot (animation) : " .. tostring(err))
			pcall(Lot.recap, sl)
		end
	end)
end

-- ouvre n (1..5) caisses POSSÉDÉES d'un coup (action OuvrirLot, jamais d'achat) et joue le lot ; -> ok, message
function Lot.ouvrirInterne(caisseId, n)
	local nb = Et.caisses(caisseId)
	n = math.min(math.clamp(math.floor(tonumber(n) or 1), 1, 5), nb)
	if n <= 0 then return false, "You don't have this crate" end
	if n == 1 then
		local ok, res = Et.action("Ouvrir", caisseId, "gratuite")
		if ok and type(res) == "table" then
			M.jouer(res, { mode = "gratuite", cotesVues = true })
			return true
		end
		return false, res
	end
	local ok, res = Et.action("OuvrirLot", caisseId, n)
	if ok and type(res) == "table" then
		M.jouerLot(res, { mode = "gratuite", cotesVues = true })
		return true
	end
	if res == "?" then
		-- serveur sans OuvrirLot : une par une (sous la limite de 8 actions / s du serveur)
		local liste = {}
		for _ = 1, n do
			local ok1, r1 = Et.action("Ouvrir", caisseId, "gratuite")
			if not ok1 or type(r1) ~= "table" then break end
			table.insert(liste, r1)
			task.wait(0.15)
		end
		if #liste > 0 then
			M.jouerLot(liste, { mode = "gratuite", cotesVues = true })
			return true
		end
	end
	return false, res
end

function M.ouvrirLot(caisseId, n)
	-- (v4) la demande est « en route » : un bandeau de palier attend la révélation (M.differer)
	M.debutDemande()
	local ok, a, b = pcall(Lot.ouvrirInterne, caisseId, n)
	M.finDemande()
	if not ok then
		warn("[LOBBY] ouverture du lot (demande) : " .. tostring(a))
		return false, "Try again"
	end
	return a, b
end

---------------------------------------------------------------------------
-- BANDEAU D'ANNONCE : « maya2093 unboxed HOLLYQUILL #37 / 100! » (tout le serveur)
---------------------------------------------------------------------------
local function bandeauAnnonce(t)
	if type(t) ~= "table" then return end
	local numero = tonumber(t.numero)
	-- c'est moi : mon écran d'ouverture fait déjà la fête
	if numero and (mesNumeros[numero] or Et.exemplaire(t.id or "") == numero) then return end
	local o = C.OBJET[t.id or ""]
	local nomObjet = o and string.upper(o.nom) or "A LIMITED SKIN"
	local texte = tostring(t.nom or "Someone") .. " unboxed " .. nomObjet
		.. (numero and (" #" .. numero .. " / " .. tostring(C.NOEL.LIMITE)) or "") .. "!"
	if bandeauActuel then bandeauActuel:Destroy() end
	local y = ctx.dansLobby() and Y_ANNONCE_LOBBY or Y_ANNONCE_MATCH
	local b = S.cadre(ctx.gui, { Name = "AnnonceLimited", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -90),
		Size = UDim2.fromOffset(0, 54), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = FOND, BackgroundTransparency = 0.04, ZIndex = Z_BANDEAU })
	S.arrondi(b, 18)
	-- liseré rouge / or / vert
	local tr = Instance.new("UIStroke")
	tr.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	tr.Thickness = 3
	tr.Color = BLANC
	tr.Parent = b
	local d = C.RARETE.LIMITED.degrade
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]), ColorSequenceKeypoint.new(1, d[3]) })
	g.Parent = tr
	S.marge(b, 0, 22, 0, 22)
	local l = S.liste(b, 12, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	for i = 1, 3, 2 do
		local losange = S.cadre(b, { Size = UDim2.fromOffset(14, 14), Rotation = 45, LayoutOrder = i, ZIndex = Z_BANDEAU })
		S.peindreRarete(losange, "LIMITED")
	end
	txt(b, { Size = UDim2.fromOffset(0, 54), AutomaticSize = Enum.AutomaticSize.X, Text = texte, TextSize = 22, TextColor3 = OR,
		LayoutOrder = 2, ZIndex = Z_BANDEAU }, 2)
	bandeauActuel = b
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, y) }, Enum.EasingStyle.Back)
	son("Reclamer", 1.1, 0.4)
	task.delay(6.5, function()
		if not b.Parent then return end
		S.tween(b, 0.3, { Position = UDim2.new(0.5, 0, 0, -90) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.32, function()
			b:Destroy()
			if bandeauActuel == b then bandeauActuel = nil end
		end)
	end)
end

---------------------------------------------------------------------------
-- OUTILS PARTAGÉS (menu des caisses : la même caisse 3D vivante, mêmes effets)
---------------------------------------------------------------------------
M.outils = {
	-- fx = lireEffets(c) : { v3, signature, secondaire, neons, eclats, lueur, jaillissement, ambiance, neige, ... }
	lireEffets = function(c) return lireEffets(modeleSource(c), c) end,
	-- d3 = preparer(vp, c, fx) : la caisse copiée dans le ViewportFrame (sans caméra), repérée (d3.centre, haut, avant,
	-- lateral, hauteur, tailleB, eclats, lueur...) ; nil si pas de modèle
	preparer = function(vp, c, fx) return preparerCaisse3D(vp, c, fx, false) end,
	poser = poserCaisse,       -- poser(d3, { tau, w, saut, ang, sP, sS, racine })
	projeter = projeter,       -- projeter(vp, pos, ref) -> Vector2 (fractions de ref) ou nil
	neons = majNeonsD3,        -- neons(d3, couleur, "fente" | "corps" | nil)
	etoile = Fx.etoile,        -- etoile(sc, pos, couleur, taille, duree) ; sc = { effets, nbPart, fini }
	ambiance = Fx.ambiance,    -- ambiance(sc, pos, fx)
	-- (v4) lots (docs/lobby_v4/menage/FORMAT_LOTS.md)
	iconeLot = function(parent, r, taille, z) return Lots.icone(parent, r, taille, z) end, -- -> { cadre, visuel }
	decrire = Lots.decrire,    -- decrire(res ou { id }) -> { lot, objet, rarete, nom }
	estLot = Lots.estId,       -- estLot(id)
	nom = Lots.nom,            -- nom(id) : nom affiché en MAJUSCULES (skin ou lot)
}

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	-- caisse achetée en Robux : le serveur l'a ouverte, on joue l'ouverture
	Et.surEvt("ouverture", function(t)
		if type(t.res) == "table" then M.jouer(t.res, nil) end
	end)
	Et.surEvt("annonce", function(t)
		local ok, err = pcall(bandeauAnnonce, t)
		if not ok then warn("[LOBBY] annonce : " .. tostring(err)) end
	end)
	-- pièces / caisses / équipement qui changent : les boutons suivent
	Et.surChange(function()
		if scene and scene.boutonsVisibles then majBoutons(scene) end
		if sceneLot and sceneLot.boutonsVisibles then Lot.majBoutons(sceneLot) end
	end)
	-- un match commence : ce qui n'a pas été vu attend le retour au lobby
	ctx.surMode(function(enLobby)
		if not enLobby then
			local sl = sceneLot
			if sl then
				if not sl.recapFait then table.insert(attente, 1, { lot = sl.liste, opts = sl.opts }) end
				Lot.fermer(sl, true)
			end
			local sc = scene
			if sc then
				if not sc.revele and not sc.opts.dansLot then table.insert(attente, 1, { res = sc.res, opts = sc.opts }) end
				fermer(sc, true)
			end
		elseif not scene and not sceneLot and #attente > 0 then
			task.delay(0.8, jouerSuivante)
		end
	end)
end

return M
