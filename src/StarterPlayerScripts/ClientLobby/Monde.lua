--[[
	SIX SHOTS — LOBBY : MONDE (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 2026-12-12 (mission LOBBY v2 « façon Arène », lot UI-C) ;
	v3 2026-12-12 (mission LOBBY v3, agent MONDE) : caisses vivantes, vitrine de l'inventaire à 3 armes ;
	v4 2026-12-12 nuit (mission LOBBY v4, agent MONDE) : les vitrines ne montrent que les skins qui restent (un id
	inconnu du catalogue = ignoré), un clic / toucher sur une arme exposée ouvre la VITRINE façon Valorant, les pièces
	Anim_* du lobby v4 bougent, les caisses ont plus de vie (vague, lumière qui fuit, Noël plus précieuse), les armes
	exposées saluent celui qui s'approche.
	v5 2026-12-13 (mission LOBBY v5, agent MONDE, docs/lobby_v5/CONTRAT_MONDE.md ; notes docs/lobby_v5/monde/) :
	  - la DA « salon d'hiver » (docs/lobby_v5/DA.md) dans tout ce qui est dessiné ici : plaques graphite satinées,
	    liseré champagne fin, textes en police moderne (Montserrat pour les titres, Builder Sans pour le reste), blanc
	    chaud, la couleur du stand en filet de lumière ; plus de Fredoka ni de contours noirs dans le monde 3D ;
	  - les PIÈCES QUI VIVENT : les modules ClientLobby/LobbyFontaine, LobbyPodium, LobbyBoutique3D, LobbyNoel (et
	    LobbyDome s'il existe) sont démarrés quand le lobby est là (M.demarrer(lobby, outils) / M.arreter(), format
	    docs/lobby_v5/INTERFACES.md §5), chacun dans un pcall (une pièce qui plante ne casse rien). Leurs pièces
	    Anim_<Piece>_* (et celles qu'ils listent dans PIECES_ANIMEES) ne sont plus animées ici (pas en double) ;
	    les Anim_* des autres (Anim_Dome_* du dôme...) le sont toujours (attributs de leur Marqueur_Pivot_*).
	Contrats : docs/lobby_v4/CONTRAT_MONDE_V4.md (§2, §3) + docs/lobby_v4/CONTRAT_LOBBY_V4.md (marqueurs) ;
	avant : docs/lobby_v3/CONTRAT_MONDE_V3.md, docs/lobby_v2/CONTRAT_UI_V2.md (§4 UI-C).
	Notes : docs/lobby_v4/monde/COMPTE_RENDU.md.

	Ce qui vit dans le lobby, vu par chaque joueur (marqueurs = Parts invisibles de workspace.Lobby.Marqueurs ; les
	SurfaceGui sont dans PlayerGui avec Adornee = le marqueur, face Front, LightInfluence 0) :
	  - les CAISSES 3D (ReplicatedStorage.LobbyCaisses.<id>) sur leurs socles Socle_Caisse_<id> : elles FLOTTENT un peu
	    au-dessus du socle et tournent doucement (avec leurs pièces Anim_* « attente » : rotation, oscillation,
	    translation, attribut JSON « Animations »), une lueur de leur couleur (attribut JSON « Effets » des caisses v3,
	    sinon la couleur du catalogue), des étincelles sur leurs Marqueur_Eclat_*, des paillettes qui montent, un
	    anneau lumineux sur le socle, un reflet qui les balaie de temps en temps ; la CHRISTMAS CRATE a en plus de la
	    neige douce. Un joueur à moins de 14 studs : la caisse s'anime plus (petit saut, éclat, tourne plus vite).
	    Les piles de décor Deco_Caisse_N ; la caisse de Noël seulement pendant l'événement ;
	  - la VITRINE de l'inventaire : Presentoir_Arme = TON Sheriff équipé (en grand, de profil, il flotte et tourne),
	    Presentoir_Couteau = TON couteau équipé, Presentoir_Collection = un carrousel de TES skins de Sheriff (un
	    toutes les 3 s, avec un « pop » et des étincelles ; si tu n'en as qu'un : les skins à gagner, en gris) ;
	    chacun avec une lumière douce de la couleur de sa rareté et quelques étincelles ;
	  - la VITRINE du WYRMFIRE (Socle_Wyrmfire) : le vrai revolver du palier 50 premium, qui tourne, avec une lueur ;
	  - les 5 TABLEAUX DES CLASSEMENTS (Tableau_Classe / Kills / Serie / Victoires / SuiteVictoires) : TOP 100 qui
	    défile tout seul (lentement, en pause quand le joueur le fait défiler lui-même), 1-2-3 en or / argent / bronze,
	    TA ligne toujours en bas ; données ArenaRemotes.Classements (au plus toutes les 60 s, seulement dans le lobby) ;
	    le tableau RANKED montre « OPENS IN » + le compte à rebours tant que le classé est fermé ;
	  - le panneau du PASSE (Tableau_Passe) : TON palier, ta barre d'XP, la prochaine récompense ;
	  - l'ENSEIGNE du portail RANKED (Enseigne_Classe, gabarit des enseignes du serveur) : « RANKED », dessous
	    « OPENS IN 9D 14H » tant que c'est fermé, « 1 VS 1 DUELS » une fois ouvert ;
	  - les 3 GRANDS ÉCRANS : Ecran_Noel (CHRISTMAS CRATE, HOLLYQUILL restants en direct, fin de l'événement),
	    Ecran_Passe (le Wyrmfire du passe premium), Ecran_Classe (le compte à rebours du classé, puis « RANKED IS OPEN! »).
	  - (v4) les PIÈCES ANIMÉES du lobby (Anim_* + leur Marqueur_Pivot_* : attributs Piece, Axe, Angle, Deplacement,
	    Duree, VaEtVient, Phase) : tournent / se balancent / glissent, seulement près de la caméra et devant elle ;
	  - (v4) clic / toucher sur le Sheriff, le couteau, le carrousel ou le Wyrmfire exposés = la vitrine d'armes
	    (ctx.modules.Vitrine.ouvrir ; secours : le menu INVENTORY). Au PC, l'arme survolée s'entoure de blanc.
	Un marqueur qui arrive plus tard (streaming) est installé à son arrivée (et réinstallé s'il revient).
	En match, le dossier des copies 3D sort du monde (plus rien ne tourne, ne brille ni n'émet de particules) et
	les pièces animées du lobby s'arrêtent.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et

---------------------------------------------------------------------------
-- (v5) DA « salon d'hiver » (affichages du monde : tout est dessiné ici, en proportions) : plaques graphite satinées,
-- liseré champagne fin, titres blanc chaud en Montserrat, textes en Builder Sans, la couleur du stand en filet de
-- lumière. Les menus 2D (Style.lua) gardent leur DA.
---------------------------------------------------------------------------
local function police(famille, poids, secours)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	if ok and typeof(f) == "Font" then return f end
	return Font.fromEnum(secours)
end
local POLICE_TITRE = police("Montserrat", Enum.FontWeight.Bold, Enum.Font.GothamBold)    -- titres (capitales)
local POLICE = police("BuilderSans", Enum.FontWeight.Bold, Enum.Font.GothamBold)          -- texte, chiffres
local POLICE_FINE = police("BuilderSans", Enum.FontWeight.Medium, Enum.Font.GothamMedium) -- phrases, sous-titres
local ENCRE = Color3.fromRGB(16, 18, 24)        -- ombre légère d'un texte posé sur le décor (jamais un gros contour)
local FOND = Color3.fromRGB(33, 36, 45)         -- graphite (bas des plaques)
local FOND_HAUT = Color3.fromRGB(55, 60, 73)    -- graphite (haut des plaques : satiné, pas un aplat)
local LIGNE_A = Color3.fromRGB(43, 47, 58)
local LIGNE_B = Color3.fromRGB(50, 55, 67)
local FOND_MOI = Color3.fromRGB(78, 64, 42)     -- TA ligne : graphite chaud
local OR = Color3.fromRGB(236, 200, 132)        -- or champagne lumineux (chiffres, accents)
local CHAMPAGNE = Color3.fromRGB(205, 175, 125) -- liserés
local LUMIERE = Color3.fromRGB(255, 243, 226)   -- blanc chaud des titres
local GRIS = Color3.fromRGB(170, 174, 186)
local BLANC = Color3.new(1, 1, 1)
local VIOLET = Color3.fromRGB(160, 110, 255)    -- CLASSÉ (couleur de repère du stand)
local VIOLET_CLAIR = Color3.fromRGB(204, 180, 255)
local CYAN = Color3.fromRGB(60, 220, 255)       -- PASSE
local PODIUM = { Color3.fromRGB(240, 206, 124), Color3.fromRGB(214, 220, 232), Color3.fromRGB(216, 152, 106) }

local TABLEAUX = {
	Classe = { titre = "RANKED", type = "classe", couleur = VIOLET },
	Kills = { titre = "KILLS", type = "kills", couleur = Color3.fromRGB(255, 96, 108) },
	Serie = { titre = "BEST STREAK", type = "serie", couleur = Color3.fromRGB(255, 156, 78) },
	Victoires = { titre = "WINS", type = "victoiresTotal", couleur = Color3.fromRGB(255, 204, 96) },
	SuiteVictoires = { titre = "WIN STREAK", type = "victoires", couleur = Color3.fromRGB(80, 230, 120) },
}

-- (v5) les modules des pièces qui vivent (INTERFACES §5) : nom du module -> nom de la pièce (Anim_<Piece>_*)
local PIECES = {
	{ module = "LobbyFontaine", piece = "Fontaine" }, { module = "LobbyPodium", piece = "Podium" },
	{ module = "LobbyBoutique3D", piece = "Boutique" }, { module = "LobbyNoel", piece = "Noel" },
	{ module = "LobbyDome", piece = "Dome" },
}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local PPS_TABLEAU = 40       -- pixels par stud des tableaux (v5 : 9 x 14,4 studs -> 360 x 576 ; v4 : 10 x 16)
local PPS_ECRAN = 48         -- grands écrans (v5 : ~13 x 7,3 studs -> 624 x 350 ; v4 : 20 x 11,25 -> 960 x 540)
local PPS_ENSEIGNE = 32      -- comme les enseignes du serveur
local DISTANCE_MAX = 400     -- au-delà, les SurfaceGui ne sont plus dessinés
local HAUTEUR_LIGNE = 34     -- (px) une ligne du top 100
local RAFRAICHIR = 60        -- (s) un tableau est redemandé au plus toutes les 60 s
local VITESSE_DEFILE = 22    -- (px/s) défilement automatique
local PAUSE_MAIN = 6         -- (s) sans défilement automatique après un geste du joueur
local PAUSE_BOUT = 3         -- (s) arrêt en haut et en bas de la liste
local ECHELLE_ARME = 2.2     -- le Sheriff fait ~2,3 studs : bien visible sur les socles (Wyrmfire)
local LUEUR_WYRMFIRE = Color3.fromRGB(255, 110, 40)
local WYRMFIRE_DE_PROFIL = true -- le Wyrmfire exposé couché, de profil (comme dans l'inventaire) ; false = comme avant
-- vitrine de l'inventaire
local ECHELLE_PRESENTOIR = 2.4  -- TON Sheriff équipé (au centre, en grand)
local ECHELLE_COUTEAU = 2.2     -- TON couteau équipé
local ECHELLE_COLLECTION = 1.9  -- le carrousel de tes skins
local INCLINAISON_COUTEAU = 18  -- (degrés) la lame un peu relevée : plus vivant
local CARROUSEL_S = 3           -- (s) un skin du carrousel toutes les 3 s
local MAX_A_GAGNER = 10         -- skins « à gagner » (gris) montrés au plus dans le carrousel
local GRIS_VERROU = Color3.fromRGB(150, 158, 180)
-- caisses vivantes
local EFFETS_CAISSES = true     -- false : les caisses tournent seulement (comme la v2)
local FLOTTE_CAISSE = 0.35      -- (studs) la caisse flotte au-dessus de son socle
local DISTANCE_PROCHE = 14      -- (studs) un joueur plus près : la caisse s'anime plus (saut, éclat, plus vite)
local VAGUE_S = 11              -- (s) toutes les 11 s, une vague passe sur les 5 caisses (petits sauts l'une après l'autre)
local FUITE_S = { 7, 12 }       -- (s) de temps en temps, la lumière « fuit » par la fente d'une caisse (néons qui flashent)
-- (v4) armes exposées qui saluent, clic = vitrine, pièces animées du lobby
local DISTANCE_SALUT = 12       -- (studs) un joueur plus près : l'arme exposée fait un tour sur elle-même + étincelles
local CLIC_VITRINE = true       -- clic / toucher sur une arme exposée = la vitrine d'armes (module Vitrine)
local DISTANCE_CLIC = 40        -- (studs) portée du clic
local ANIMS_LOBBY = true        -- les pièces Anim_* du lobby v4 bougent
local DISTANCE_ANIMS = 170      -- (studs) plus loin de la caméra, une pièce animée ne bouge plus
local IMAGES_ANIMS = 30         -- les pièces animées sont reposées au plus 30 fois par seconde
local TEXTURE_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds" -- textures du moteur Roblox
local TEXTURE_DOUCE = "rbxasset://textures/particles/smoke_main.dds"

local dossier = nil          -- workspace.LobbyDecorClient (copies 3D, à ce joueur seulement)
local installes = {}         -- [nom du marqueur] = { Instance... } (détruits si le marqueur est réinstallé)
local tournants = {}         -- { nom, modele, racine, base (CFrame), vitesse, phase, angle, flotte, anims, noel, fx, caisse }
local tableaux = {}          -- [nom du marqueur] = état d'un tableau des classements
local ecrans = {}            -- [nom du marqueur] = { maj (chaque seconde), etat (Et.surChange), animer(t) }
local vitrines = {}          -- [Presentoir_Arme | Presentoir_Couteau] = { part, def, modele, id, lumiere, eclats }
local collection = nil       -- le carrousel (Presentoir_Collection)
local dernierOuvert = nil    -- le classé était-il ouvert au dernier tour ?
local hasard = Random.new()
local cliquables = {}        -- [nom du marqueur] = { boite, surbrillance, modele() } (clic = vitrine)
local animsLobby = {}        -- pièces Anim_* du lobby v4 : { inst, P0, rel, mouvements, pos }
local poseOrigine = setmetatable({}, { __mode = "k" }) -- [pièce Anim_*] = sa pose d'origine (celle du serveur)
local prochaineVague = 0     -- heure (os.clock) de la prochaine vague sur les caisses
local dernierClic, dernierClicId = 0, nil
local piecesModules = {}     -- (v5) modules des pièces démarrés : { nom, mod }
local animeesParModules = {} -- (v5) [« Anim_<Piece>_ »] = true (préfixes) et [nom exact] = true : animés par leur module
local animeeParModule        -- (v5) fonction (plus bas)

-- les 2 présentoirs « équipé » : genre du modèle (ArenaModeles.<genre>_<id>), échelle, vitesse de rotation (rad/s)
local VITRINES = {
	Presentoir_Arme = { genre = "Sheriff", echelle = ECHELLE_PRESENTOIR, vitesse = 0.6, phase = 0 },
	Presentoir_Couteau = { genre = "Knife", echelle = ECHELLE_COUTEAU, vitesse = 0.75, phase = 2, inclinaison = INCLINAISON_COUTEAU },
}

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function essayer(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	if ok then return r end
	return nil
end

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function contour(o, ep, couleur)
	return nouveau("UIStroke", { Thickness = ep or 3, Color = couleur or ENCRE, LineJoinMode = Enum.LineJoinMode.Round }, o)
end

local function bord(o, ep, couleur)
	return nouveau("UIStroke", { Thickness = ep, Color = couleur, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
end

local function arrondi(o, r)
	return nouveau("UICorner", { CornerRadius = r }, o)
end

-- texte du monde : (v5) Builder Sans gras, blanc chaud, TextScaled (taille max facultative), SANS contour (les plaques
-- sont sombres). ep : gardé pour la compatibilité, ignoré (un texte posé sur le décor met son ombre lui-même).
local function texte(parent, props, ep, tailleMax)
	local _ = ep
	local t = nouveau("TextLabel", { BackgroundTransparency = 1, FontFace = POLICE, TextScaled = true, TextColor3 = LUMIERE, Text = "" })
	for k, v in pairs(props) do t[k] = v end
	if tailleMax then nouveau("UITextSizeConstraint", { MaxTextSize = tailleMax }, t) end
	t.Parent = parent
	return t
end

-- un titre (Montserrat, capitales)
local function titre(parent, props, tailleMax)
	local t = texte(parent, props, 0, tailleMax)
	t.FontFace = POLICE_TITRE
	return t
end

-- filet de lumière horizontal (couleur d'accent), effacé aux deux bouts
local function filet(parent, couleur, pos, largeur, epPx)
	local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = pos, Size = UDim2.new(largeur, 0, 0, math.max(2, math.floor(epPx))),
		BackgroundColor3 = couleur, BorderSizePixel = 0 }, parent)
	nouveau("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.18, 0),
		NumberSequenceKeypoint.new(0.82, 0), NumberSequenceKeypoint.new(1, 1) }) }, f)
	return f
end

-- (v5) plaque d'un écran / tableau / enseigne : graphite satiné (dégradé), coins doux, liseré champagne fin un peu en
-- retrait du bord, et (couleurAccent) un filet de lumière en haut à la couleur du stand. Renvoie la plaque (où l'on
-- pose le contenu), le trait du liseré (UIStroke : on peut lui mettre un dégradé) et la hauteur en pixels.
local function fondSombre(g, couleurAccent, epBord, coin)
	local hPx = 400
	if g.Adornee and g.Adornee:IsA("BasePart") then hPx = math.max(40, g.Adornee.Size.Y * g.PixelsPerStud) end
	local f = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC, BorderSizePixel = 0 }, g)
	arrondi(f, UDim.new(coin or 0.04, 0))
	nouveau("UIGradient", { Rotation = 90, Color = ColorSequence.new(FOND_HAUT, FOND) }, f)
	local m = math.max(4, math.floor(hPx * 0.022))
	local cadre = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -2 * m, 1, -2 * m),
		BackgroundTransparency = 1, ZIndex = 0 }, f)
	arrondi(cadre, UDim.new(coin or 0.04, 0))
	local s = bord(cadre, math.max(2, (epBord or 8) * 0.28), CHAMPAGNE)
	s.Transparency = 0.12
	if couleurAccent then filet(f, couleurAccent, UDim2.new(0.5, 0, 0, m + 1), 0.46, math.max(2, hPx * 0.008)) end
	return f, s, hPx
end

-- lueur ovale douce (derrière un gros texte)
local function lueur(parent, couleur, pos, taille, transp)
	local l = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = pos, Size = taille, BackgroundColor3 = couleur,
		BackgroundTransparency = transp or 0.75, BorderSizePixel = 0 }, parent)
	arrondi(l, UDim.new(0.5, 0))
	nouveau("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 1) }) }, l)
	return l
end

-- SurfaceGui sur la face avant d'un marqueur, rangé dans PlayerGui (on peut toucher / faire défiler)
local function surface(part, pps)
	local g = Instance.new("SurfaceGui")
	g.Name = "Monde_" .. part.Name
	g.Face = Enum.NormalId.Front
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = pps
	g.LightInfluence = 0
	g.Brightness = 1 -- (v5) sous le seuil du bloom du lobby : textes nets ; (2026-12-23) 1.2 -> 1, lobby moins éblouissant
	g.AlwaysOnTop = false
	g.MaxDistance = DISTANCE_MAX
	g.ResetOnSpawn = false
	g.ClipsDescendants = true
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.Adornee = part
	g.Enabled = ctx.dansLobby()
	g.Parent = joueur:WaitForChild("PlayerGui")
	return g
end

local function compte(s)
	local r = essayer(S.compteARebours, s)
	if type(r) == "string" then return r end
	s = math.max(0, math.floor(s))
	local j, h, m = math.floor(s / 86400), math.floor((s % 86400) / 3600), math.floor((s % 3600) / 60)
	if j >= 1 then return string.format("%dD %dH", j, h) end
	if h >= 1 then return string.format("%dH %02dM", h, m) end
	if s > 0 then return string.format("%02d:%02d", m, s % 60) end
	return "0:00"
end

-- heure unix d'ouverture du classé (Style, sinon l'état commun, sinon le catalogue)
local function heureOuvertureClasse()
	local v = tonumber(essayer(S.dateOuvertureClasse))
	if v then return v end
	v = tonumber(Et.global.classeOuverture)
	if v then return v end
	local ok, r = pcall(C.classeOuverture)
	return (ok and tonumber(r)) or 0
end

local function classeOuvert()
	return workspace:GetServerTimeNow() >= heureOuvertureClasse()
end

local function resteClasse()
	return heureOuvertureClasse() - workspace:GetServerTimeNow()
end

-- HOLLYQUILL restants, limite, fin de l'événement (unix)
local function infoNoel()
	local n = type(Et.global.noel) == "table" and Et.global.noel or {}
	local limite = tonumber(n.limite) or C.NOEL.LIMITE
	local fin = tonumber(n.fin) or tonumber(essayer(C.finNoel)) or 0
	return tonumber(n.restants), limite, fin
end

-- emblème d'un rang : l'image, sinon un losange de sa couleur
local function embleme(parent, rg, props)
	local id = S.img("rang_" .. tostring(rg.id))
	local o
	if id then
		o = nouveau("ImageLabel", { BackgroundTransparency = 1, Image = id, ScaleType = Enum.ScaleType.Fit })
	else
		o = nouveau("Frame", { BackgroundTransparency = 1 })
		local l = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.62),
			Rotation = 45, BackgroundColor3 = rg.couleur, BorderSizePixel = 0 }, o)
		arrondi(l, UDim.new(0.15, 0))
		bord(l, 2, ENCRE)
	end
	for k, v in pairs(props or {}) do o[k] = v end
	nouveau("UIAspectRatioConstraint", {}, o)
	o.Parent = parent
	return o
end

-- rangée des 7 emblèmes (du plus bas au plus haut)
local function rangeeEmblemes(parent, props)
	local f = nouveau("Frame", { BackgroundTransparency = 1 })
	for k, v in pairs(props) do f[k] = v end
	nouveau("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0.015, 0), SortOrder = Enum.SortOrder.LayoutOrder }, f)
	for i, r in ipairs(C.RANGS) do
		embleme(f, r, { Size = UDim2.fromScale(0.11, 1), LayoutOrder = i })
	end
	f.Parent = parent
	return f
end

-- oublie tout ce qui a été installé pour un marqueur
local function nettoyer(nom)
	local e = installes[nom]
	installes[nom] = nil
	if e then
		for _, o in ipairs(e) do
			if typeof(o) == "Instance" then o:Destroy() end
		end
	end
	for i = #tournants, 1, -1 do
		if tournants[i].nom == nom then table.remove(tournants, i) end
	end
	tableaux[nom] = nil
	ecrans[nom] = nil
	local v = vitrines[nom]
	if v then
		vitrines[nom] = nil
		if v.modele then v.modele:Destroy() end
	end
	if collection and collection.part.Name == nom then
		if collection.modele then collection.modele:Destroy() end
		collection = nil
	end
	local c = cliquables[nom]
	if c then
		cliquables[nom] = nil
		if c.boite then c.boite:Destroy() end
		if c.surbrillance then c.surbrillance:Destroy() end
	end
end

local function retirerTournant(nom)
	for i = #tournants, 1, -1 do
		if tournants[i].nom == nom then table.remove(tournants, i) end
	end
end

local function NSK(t, v) return NumberSequenceKeypoint.new(t, v) end

-- [r, g, b] (JSON) -> Color3 ; defaut sinon
local function couleurJSON(v, defaut)
	if type(v) == "table" and tonumber(v[1]) and tonumber(v[2]) and tonumber(v[3]) then
		return Color3.fromRGB(math.clamp(tonumber(v[1]), 0, 255), math.clamp(tonumber(v[2]), 0, 255), math.clamp(tonumber(v[3]), 0, 255))
	end
	return defaut
end

-- pièce invisible, ancrée, qu'on ne touche pas (support d'une lumière, de particules, d'un dessin)
local function support(nom, cf, taille, parent)
	return nouveau("Part", { Name = nom, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false,
		Transparency = 1, Size = taille or Vector3.new(0.2, 0.2, 0.2), CFrame = cf }, parent)
end

---------------------------------------------------------------------------
-- COPIES 3D : caisses (et leurs pièces Anim_*) et armes
---------------------------------------------------------------------------
local function sousNomme(d, racine, nom)
	local a = d.Parent
	while a and a ~= racine do
		if a.Name == nom then return true end
		a = a.Parent
	end
	return false
end

-- copie « décor » d'un modèle : ancré, sans collision ni requête, sans script ni soudure
local function copieDecor(source)
	local m = source:Clone()
	m.PrimaryPart = nil -- le pivot se règle à la main (WorldPivot)
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			if string.sub(p.Name, 1, 8) == "Marqueur" then p.Transparency = 1 end
		elseif p:IsA("LuaSourceContainer") or p:IsA("JointInstance") or p:IsA("WeldConstraint") or p:IsA("ProximityPrompt") or p:IsA("Sound") then
			p:Destroy()
		end
	end
	return m
end

-- attribut JSON « Animations » : [{ piece, pivot, axe_roblox (ou axe), type, angle, duree (ou duree_s), vitesse,
-- moment, va_et_vient, phase, deplacement }]. Types (v3) :
--   rotation    : tour sans fin à vitesse (°/s, sinon angle / duree) ; avec va_et_vient : 0 -> angle -> 0 (2 x duree) ;
--   oscillation : balancier sinusoïdal angle * sin(2π (t / duree + phase)) (formule commune avec le menu des caisses) ;
--   translation : 0 -> deplacement [x, y, z] (studs, repère du modèle) -> 0, période duree.
-- phase = décalage en fraction de période. Une même pièce peut avoir une entrée par moment : seules celles du moment
-- demandé sont gardées (au socle : « attente »).
local function lireAnimations(src)
	local brut = src:GetAttribute("Animations")
	if type(brut) ~= "string" or brut == "" then return {} end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	if not ok or type(t) ~= "table" then return {} end
	if t.piece ~= nil then t = { t } end
	local res = {}
	for _, a in ipairs(t) do
		local typ = type(a) == "table" and (a.type or "rotation") or nil
		if typ and type(a.piece) == "string" and (typ == "rotation" or typ == "oscillation" or typ == "translation") then
			local axe = a.axe_roblox or a.axe
			local v = Vector3.yAxis
			if type(axe) == "table" and tonumber(axe[1]) and tonumber(axe[2]) and tonumber(axe[3]) then
				local w = Vector3.new(tonumber(axe[1]), tonumber(axe[2]), tonumber(axe[3]))
				if w.Magnitude > 0.001 then v = w.Unit end
			end
			local dep = Vector3.zero
			local d = a.deplacement
			if type(d) == "table" and tonumber(d[1]) and tonumber(d[2]) and tonumber(d[3]) then
				dep = Vector3.new(tonumber(d[1]), tonumber(d[2]), tonumber(d[3]))
			end
			local duree = tonumber(a.duree) or tonumber(a.duree_s)
			if duree and duree < 0.05 then duree = nil end
			table.insert(res, { piece = a.piece, pivot = a.pivot, axe = v, angle = tonumber(a.angle) or 360, type = typ,
				moment = tostring(a.moment or "attente"), vitesse = tonumber(a.vitesse), duree = duree, vaEtVient = a.va_et_vient == true,
				phase = tonumber(a.phase) or 0, deplacement = dep })
		end
	end
	return res
end

-- pièces « attente » d'une copie m (posée) : tout est rangé dans le repère du pivot de m (il tourne avec la caisse).
-- Une pièce = une entrée { parts, mouvements } : si deux entrées « attente » visent la même pièce, leurs mouvements
-- s'ajoutent (aucune n'écrase l'autre).
local function animsAttente(src, m)
	local res = {}
	local defs = lireAnimations(src)
	if #defs == 0 then return res end
	local p0 = m:GetPivot()
	local parPiece = {}
	for _, a in ipairs(defs) do
		if a.moment == "attente" then
			local entree = parPiece[a.piece]
			if not entree then
				local parts = {}
				for _, d in ipairs(m:GetDescendants()) do
					if d:IsA("BasePart") and (d.Name == a.piece or sousNomme(d, m, a.piece)) then
						table.insert(parts, { part = d, rel = p0:ToObjectSpace(d.CFrame) })
					end
				end
				if #parts > 0 then
					entree = { parts = parts, mouvements = {} }
					parPiece[a.piece] = entree
					table.insert(res, entree)
				end
			end
			if entree then
				local somme = Vector3.zero
				for _, p in ipairs(entree.parts) do somme += p.part.Position end
				local pivot = somme / #entree.parts
				if type(a.pivot) == "string" then
					local mk = m:FindFirstChild(a.pivot, true)
					if mk and mk:IsA("BasePart") then
						pivot = mk.Position
					elseif mk and mk:IsA("Attachment") then
						pivot = mk.WorldPosition
					end
				end
				local v = a.vitesse
				if not v then
					v = a.duree and (a.angle / a.duree) or (math.clamp(math.abs(a.angle) / 4, 15, 120) * (a.angle < 0 and -1 or 1))
				end
				table.insert(entree.mouvements, { pivot = p0:PointToObjectSpace(pivot), axe = a.axe, vitesse = v, type = a.type,
					angle = a.angle, duree = a.duree or 2, vaEtVient = a.vaEtVient, phase = a.phase, deplacement = a.deplacement })
			end
		end
	end
	return res
end

-- pose d'un mouvement à l'instant t (dans le repère du pivot du modèle)
local function poseMouvement(mv, t)
	local cycle = t / mv.duree + mv.phase
	if mv.type == "translation" then
		return CFrame.new(mv.deplacement * (0.5 - 0.5 * math.cos(2 * math.pi * cycle)))
	end
	local deg
	if mv.type == "oscillation" then
		deg = mv.angle * math.sin(2 * math.pi * cycle)
	elseif mv.vaEtVient then
		deg = mv.angle * (0.5 - 0.5 * math.cos(math.pi * t / mv.duree + 2 * math.pi * mv.phase))
	else
		deg = (t * mv.vitesse + mv.phase * 360) % 360
	end
	return CFrame.new(mv.pivot) * CFrame.fromAxisAngle(mv.axe, math.rad(deg)) * CFrame.new(-mv.pivot)
end

local function animer(e, P, t)
	for _, a in ipairs(e.anims) do
		local r = CFrame.identity
		for _, mv in ipairs(a.mouvements) do r = r * poseMouvement(mv, t) end
		for _, p in ipairs(a.parts) do p.part.CFrame = P * r * p.rel end
	end
end

local function sourceCaisse(id)
	local d = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	return d and d:FindFirstChild(id) or nil
end

-- modèle 3D d'une arme : genre = "Sheriff" (défaut) ou "Knife" (Style, sinon ArenaModeles.<genre>_<id>)
local function modeleArme(id, genre)
	if type(id) ~= "string" or id == "" then return nil end
	genre = genre or "Sheriff"
	local src = essayer(S.modeleArme, genre, id)
	if typeof(src) ~= "Instance" then
		local d = ReplicatedStorage:FindFirstChild("ArenaModeles")
		src = d and d:FindFirstChild(genre .. "_" .. id) or nil
	end
	return src
end

-- repère d'exposition d'une arme (comme les aperçus de l'inventaire, S.apercuArme) : canon / lame vers la DROITE du
-- présentoir (= Handle.LookVector), dessus en HAUT (= Handle.UpVector), pivot au centre de la boîte. Posée sur un
-- marqueur dont le LookVector regarde la place, on la voit de profil depuis la place.
local function orienterArme(m, src)
	local ref = src:FindFirstChild("Handle")
	local cf = (ref and ref:IsA("BasePart")) and ref.CFrame or nil
	if not cf then
		local vmax = 0
		for _, p in ipairs(m:GetChildren()) do
			if p:IsA("BasePart") then
				local vol = p.Size.X * p.Size.Y * p.Size.Z
				if vol > vmax then vmax, cf = vol, p.CFrame end
			end
		end
	end
	if not cf then return end
	m.WorldPivot = cf
	local boite = m:GetBoundingBox() -- (boîte dans le repère du pivot)
	m.WorldPivot = CFrame.fromMatrix(boite.Position, cf.LookVector, cf.UpVector)
end

-- une arme « à gagner » : grise, un peu transparente, sans texture ni effet
local function griser(m)
	for _, p in ipairs(m:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Material = Enum.Material.SmoothPlastic
			p.Color = GRIS_VERROU
			p.Transparency = math.max(p.Transparency, 0.2)
			if p:IsA("MeshPart") then pcall(function() p.TextureID = "" end) end
		elseif p:IsA("SpecialMesh") then
			p.TextureId = ""
		elseif p:IsA("SurfaceAppearance") or p:IsA("Decal") or p:IsA("ParticleEmitter") or p:IsA("Light") or p:IsA("Fire")
			or p:IsA("Sparkles") or p:IsA("Beam") then
			p:Destroy()
		end
	end
end

-- copie d'une arme : ses pièces visibles (avec leurs maillages, textures et effets), ancrées, pivot au centre
local function copieArme(src)
	local m = Instance.new("Model")
	m.Name = "Arme"
	for _, p in ipairs(src:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal") or ch:IsA("Attachment")
					or ch:IsA("ParticleEmitter") or ch:IsA("Light") or ch:IsA("Fire") or ch:IsA("Sparkles") or ch:IsA("Beam")) then
					ch:Destroy()
				end
			end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
			c.Parent = m
		end
	end
	if #m:GetChildren() == 0 then
		m:Destroy()
		return nil
	end
	m.WorldPivot = (m:GetBoundingBox())
	return m
end

---------------------------------------------------------------------------
-- CAISSES SUR LES SOCLES ET PILES DE DÉCOR
---------------------------------------------------------------------------
-- anneau lumineux posé sur le socle (sa luminosité respire ; v4 : une couronne de tirets qui tourne doucement, et
-- pour la caisse d'événement un anneau aux couleurs du LIMITED qui tournent). Renvoie le SurfaceGui, la couronne,
-- le dégradé de l'anneau (ou nil).
local function anneauSocle(part, taille, coul, groupe, precieuse)
	local dA = math.clamp(math.max(taille.X, taille.Z) * 1.12, 3, 5.4)
	local regard = Vector3.new(part.CFrame.LookVector.X, 0, part.CFrame.LookVector.Z)
	if regard.Magnitude < 0.01 then regard = Vector3.zAxis end
	local pos = part.Position + Vector3.new(0, 0.04, 0)
	local ap = support("Anneau", CFrame.lookAt(pos, pos + Vector3.yAxis, regard.Unit), Vector3.new(dA * 1.15, dA * 1.15, 0.05), groupe)
	local g = nouveau("SurfaceGui", { Name = "AnneauSocle", Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
		PixelsPerStud = 24, LightInfluence = 0, Brightness = 1, MaxDistance = 220, AlwaysOnTop = false, Active = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Adornee = ap }, ap)
	local k = 1 / 1.15
	local function rond(taillePart, transp)
		local f = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(taillePart, taillePart),
			BackgroundColor3 = coul, BackgroundTransparency = transp, BorderSizePixel = 0 }, g)
		arrondi(f, UDim.new(0.5, 0))
		return f
	end
	rond(1, 0.93) -- (v5) halo plus discret, anneau plus fin : une LED, pas un trait de feutre
	rond(0.9, 0.9)
	local an = rond(k, 1)
	local trait = bord(an, math.max(2, dA * 24 * 0.035), precieuse and BLANC or coul)
	local degrade = nil
	if precieuse then
		-- la plus précieuse : son anneau prend les couleurs du LIMITED (rouge / or / vert sapin) qui font le tour
		local d = (C.RARETE.LIMITED and C.RARETE.LIMITED.degrade) or { coul, OR, coul }
		degrade = nouveau("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.33, d[2]),
			ColorSequenceKeypoint.new(0.66, d[3]), ColorSequenceKeypoint.new(1, d[1]) }) }, trait)
	end
	local fin = rond(k * 0.84, 1)
	local sf = bord(fin, 1.5, CHAMPAGNE)
	sf.Transparency = 0.4
	-- couronne de 16 tirets entre les deux anneaux (elle tourne lentement)
	local couronne = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(k * 0.92, k * 0.92),
		BackgroundTransparency = 1 }, g)
	local clair = (precieuse and OR or coul):Lerp(BLANC, 0.4)
	for i = 0, 15 do
		local a = math.rad(i * 22.5)
		local tiret = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + 0.47 * math.cos(a), 0.5 + 0.47 * math.sin(a)),
			Size = UDim2.fromScale(0.06, 0.014), Rotation = i * 22.5 + 90, BackgroundColor3 = clair, BackgroundTransparency = 0.2, BorderSizePixel = 0 }, couronne)
		arrondi(tiret, UDim.new(0.5, 0))
	end
	return g, couronne, degrade
end

-- les effets d'une caisse posée (m est déjà sur son socle). Ce qui doit suivre la caisse (lueur, étincelles) est
-- rangé DANS m ; le reste (anneau, paillettes, neige, reflet) dans le groupe, fixe.
local function effetsCaisse(part, m, c, src, groupe)
	local fx = {}
	local brut = src:GetAttribute("Effets")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" then fx = t end
	end
	local coul = couleurJSON(fx.couleur_signature, c.couleur or OR)
	local coul2 = couleurJSON(fx.couleur_secondaire, coul:Lerp(BLANC, 0.5))
	local cn = couleurJSON(fx.couleur_neons_attente, nil)
	local cf, taille = m:GetBoundingBox()
	local f = { taille = taille, emetteurs = {}, neons = {}, proche = 0, estProche = false, saut = -10, flash = -10, prochainEclat = 0,
		reflet = -10, prochainReflet = os.clock() + hasard:NextNumber(2, 6), tNeons = 0, vague = -10, vagueVue = true, fuite = -10,
		prochaineFuite = os.clock() + hasard:NextNumber(FUITE_S[1], FUITE_S[2]), precieuse = c.evenement == "noel" }
	-- néons « en attente » (Noël : or chaud, couleur_neons_attente) ; ils respirent doucement
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") and string.sub(d.Name, 1, 5) == "Neon_" then
			if cn then d.Color = cn end
			table.insert(f.neons, { part = d, base = d.Color })
		end
	end
	-- étincelles aux points d'éclat (Effets.eclats, sinon les Marqueur_Eclat_*, sinon 4 points sur le haut)
	local points = {}
	if type(fx.eclats) == "table" then
		for _, n in ipairs(fx.eclats) do
			local mk = type(n) == "string" and m:FindFirstChild(n, true) or nil
			if mk and (mk:IsA("BasePart") or mk:IsA("Attachment")) then table.insert(points, mk) end
		end
	end
	if #points == 0 then
		for _, d in ipairs(m:GetDescendants()) do
			if string.sub(d.Name, 1, 15) == "Marqueur_Eclat_" and (d:IsA("BasePart") or d:IsA("Attachment")) then table.insert(points, d) end
		end
	end
	local aide = support("Effets", cf, nil, m)
	if #points == 0 then
		for _, o in ipairs({ Vector3.new(0.42, 0.45, -0.42), Vector3.new(-0.42, 0.3, -0.42), Vector3.new(0.3, 0.48, 0.42), Vector3.new(-0.4, 0.1, 0.42) }) do
			table.insert(points, nouveau("Attachment", { Name = "Eclat", Position = o * taille }, aide))
		end
	end
	for _, pt in ipairs(points) do
		local a = pt:IsA("Attachment") and pt or nouveau("Attachment", { Name = "Eclat" }, pt)
		table.insert(f.emetteurs, nouveau("ParticleEmitter", { Texture = TEXTURE_ETINCELLE, Rate = 0, Lifetime = NumberRange.new(0.3, 0.55),
			Speed = NumberRange.new(0), Size = NumberSequence.new({ NSK(0, 0), NSK(0.35, 0.7), NSK(1, 0) }), Transparency = NumberSequence.new(0),
			Color = ColorSequence.new(BLANC, coul2), LightEmission = 1, LightInfluence = 0, Rotation = NumberRange.new(0, 90),
			RotSpeed = NumberRange.new(60, 160), ZOffset = 0.6, LockedToPart = true }, a))
	end
	-- lueur douce (au Marqueur_Lueur, devant la caisse), de la couleur de la caisse
	local lueurMk = (type(fx.lueur) == "string" and m:FindFirstChild(fx.lueur, true)) or m:FindFirstChild("Marqueur_Lueur", true)
	if not (lueurMk and (lueurMk:IsA("BasePart") or lueurMk:IsA("Attachment"))) then lueurMk = aide end
	f.lumiere = nouveau("PointLight", { Color = cn or coul, Brightness = 0.7, Range = 9, Shadows = false }, lueurMk)
	-- paillettes qui montent doucement autour de la caisse
	local montee = support("Paillettes", part.CFrame * CFrame.new(0, FLOTTE_CAISSE + taille.Y * 0.45, 0),
		Vector3.new(taille.X * 1.25, taille.Y * 0.8, taille.Z * 1.25), groupe)
	f.paillettes = nouveau("ParticleEmitter", { Texture = TEXTURE_ETINCELLE, Rate = 2.5, Lifetime = NumberRange.new(1.6, 2.6),
		Speed = NumberRange.new(0.5, 1.1), EmissionDirection = Enum.NormalId.Top, Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, SpreadAngle = Vector2.new(15, 15),
		Size = NumberSequence.new({ NSK(0, 0), NSK(0.3, 0.2), NSK(1, 0) }), Transparency = NumberSequence.new({ NSK(0, 0.1), NSK(1, 1) }),
		Color = ColorSequence.new(coul2, coul), LightEmission = 1, LightInfluence = 0, Drag = 0.3, Rotation = NumberRange.new(0, 90),
		RotSpeed = NumberRange.new(-60, 60) }, montee)
	-- CHRISTMAS CRATE : de la neige douce qui tombe autour
	if c.evenement == "noel" then
		local neige = support("Neige", CFrame.new(part.Position + Vector3.new(0, taille.Y + 6, 0)), Vector3.new(taille.X * 1.8 + 3, 0.2, taille.Z * 1.8 + 3), groupe)
		nouveau("ParticleEmitter", { Texture = TEXTURE_DOUCE, Rate = 7, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(0.8, 1.4),
			EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(20, 20), Acceleration = Vector3.new(0, -0.3, 0),
			Size = NumberSequence.new(0.14), Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.15, 0.15), NSK(0.85, 0.25), NSK(1, 1) }),
			Color = ColorSequence.new(Color3.fromRGB(236, 246, 255)), LightEmission = 0.5, LightInfluence = 0.4, Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-40, 40) }, neige)
		-- (v4) paillettes d'or qui tournent autour d'elle : c'est la plus précieuse
		local orbite = support("PaillettesOr", part.CFrame * CFrame.new(0, FLOTTE_CAISSE + taille.Y * 0.55, 0),
			Vector3.new(taille.X * 1.5, taille.Y * 1.1, taille.Z * 1.5), groupe)
		f.paillettesOr = nouveau("ParticleEmitter", { Texture = TEXTURE_ETINCELLE, Rate = 3, Lifetime = NumberRange.new(1.2, 2),
			Speed = NumberRange.new(0.2, 0.6), SpreadAngle = Vector2.new(180, 180), Shape = Enum.ParticleEmitterShape.Box,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Size = NumberSequence.new({ NSK(0, 0), NSK(0.3, 0.24), NSK(0.6, 0.1), NSK(1, 0) }),
			Transparency = NumberSequence.new({ NSK(0, 0), NSK(1, 0.6) }), Color = ColorSequence.new(Color3.fromRGB(255, 236, 150), OR),
			LightEmission = 1, LightInfluence = 0, Rotation = NumberRange.new(0, 90), RotSpeed = NumberRange.new(90, 200), ZOffset = 0.3 }, orbite)
	end
	f.anneau, f.couronne, f.degrade = anneauSocle(part, taille, coul, groupe, f.precieuse)
	-- reflet qui balaie la caisse de temps en temps : une lumière qui passe devant + un voile blanc très léger
	f.highlight = nouveau("Highlight", { Adornee = m, FillColor = BLANC, FillTransparency = 1, OutlineTransparency = 1,
		DepthMode = Enum.HighlightDepthMode.Occluded, Enabled = false }, groupe)
	f.refletPart = support("Reflet", part.CFrame, nil, groupe)
	f.refletLum = nouveau("PointLight", { Color = BLANC, Brightness = 0, Range = 5, Shadows = false }, f.refletPart)
	return f
end

local function installerSocle(part)
	local id = string.sub(part.Name, 14)
	local c = C.CAISSE[id]
	if not c or c.gagnable then return end
	local src = sourceCaisse(c.base or c.id)
	if not src then return end
	local m = copieDecor(src)
	m.Name = "Vitrine_" .. c.id
	-- pivot = centre du dessous : la caisse tourne sur elle-même, au-dessus du socle
	local dessous = m:FindFirstChild("Marqueur_Dessous", true)
	local cf, taille = m:GetBoundingBox()
	local bas = (dessous and dessous:IsA("BasePart")) and dessous.Position or (cf.Position - Vector3.new(0, taille.Y / 2, 0))
	m.WorldPivot = CFrame.new(bas) * m:GetPivot().Rotation
	m:PivotTo(part.CFrame)
	local noel = c.evenement == "noel"
	local anims = animsAttente(src, m)
	-- la caisse et ses effets dans un même dossier (la caisse de Noël apparaît / disparaît d'un coup)
	local groupe = Instance.new("Folder")
	groupe.Name = "Caisse_" .. c.id
	m.Parent = groupe
	local e = { nom = part.Name, modele = m, racine = groupe, base = part.CFrame, vitesse = 0.35, phase = tonumber(c.ordre) or 0,
		angle = tonumber(c.ordre) or 0, anims = anims, noel = noel, caisse = true }
	if EFFETS_CAISSES then
		local ok, fx = pcall(effetsCaisse, part, m, c, src, groupe)
		if ok then
			e.fx = fx
		else
			warn("[LOBBY] monde (effets " .. tostring(c.id) .. ") : " .. tostring(fx))
		end
	end
	groupe.Parent = (not noel or Et.noelActif()) and dossier or nil
	installes[part.Name] = { groupe }
	table.insert(tournants, e)
end

-- une caisse vivante, à chaque image
local function animerCaisse(e, t, dt, hrpPos)
	local f = e.fx
	local p = 0
	if f then
		local proche = hrpPos ~= nil and (hrpPos - e.base.Position).Magnitude < DISTANCE_PROCHE
		if proche and not f.estProche and t - f.saut > 2.5 then
			-- un joueur arrive : petit saut, éclat, gerbe d'étincelles
			f.saut, f.flash = t, t
			for _, em in ipairs(f.emetteurs) do em:Emit(2) end
			if f.paillettes then f.paillettes:Emit(10) end
			if f.paillettesOr then f.paillettesOr:Emit(14) end
		end
		f.estProche = proche
		f.proche += ((proche and 1 or 0) - f.proche) * math.min(1, dt * 3)
		p = f.proche
	end
	e.angle = (e.angle + dt * e.vitesse * (1 + 2.2 * p)) % (2 * math.pi)
	local h = FLOTTE_CAISSE + math.sin(t * 1.4 + e.phase) * (0.1 + 0.08 * p)
	if f then
		local u = (t - f.saut) / 0.6
		if u >= 0 and u < 1 then h += 0.8 * math.sin(math.pi * u) end
		-- (v4) la vague : un petit saut chacune son tour, avec une étincelle
		local uv = (t - f.vague) / 0.5
		if uv >= 0 and uv < 1 then
			h += 0.38 * math.sin(math.pi * uv)
			if not f.vagueVue then
				f.vagueVue = true
				if #f.emetteurs > 0 then f.emetteurs[hasard:NextInteger(1, #f.emetteurs)]:Emit(1) end
			end
		end
	end
	e.modele:PivotTo(e.base * CFrame.new(0, h, 0) * CFrame.Angles(0, e.angle, 0))
	if #e.anims > 0 then animer(e, e.modele:GetPivot(), t) end
	if not f then return end
	local s = 0.5 + 0.5 * math.sin(t * 2 + e.phase)
	local fl = (t - f.flash) / 0.5
	local boost = (fl >= 0 and fl < 1) and (1 - fl) * 2.5 or 0
	-- (v4) la lumière « fuit » par la fente de temps en temps : les néons flashent, la lueur gonfle
	if t >= f.prochaineFuite then
		f.fuite = t
		f.prochaineFuite = t + hasard:NextNumber(FUITE_S[1], FUITE_S[2])
		for _ = 1, math.min(2, #f.emetteurs) do f.emetteurs[hasard:NextInteger(1, #f.emetteurs)]:Emit(1) end
	end
	local uf = (t - f.fuite) / 0.7
	local fuite = (uf >= 0 and uf < 1) and math.sin(math.pi * uf) or 0
	f.lumiere.Brightness = 0.45 + 0.3 * s + 0.5 * p + 0.6 * boost + 0.7 * fuite -- (2026-12-23) moins fort
	-- une étincelle de temps en temps (jamais toutes ensemble)
	if #f.emetteurs > 0 and t >= f.prochainEclat then
		f.emetteurs[hasard:NextInteger(1, #f.emetteurs)]:Emit(1)
		f.prochainEclat = t + hasard:NextNumber(0.3, 0.9) * (1 - 0.5 * p)
	end
	-- néons et anneau qui respirent (15 fois par seconde suffit)
	if t - f.tNeons > 0.066 then
		f.tNeons = t
		local kn = math.min(0.5, 0.02 + 0.08 * s + 0.1 * p + 0.25 * fuite)
		for _, n in ipairs(f.neons) do n.part.Color = n.base:Lerp(BLANC, kn) end
		f.anneau.Brightness = 0.8 + 0.35 * s + 0.5 * p + boost * 0.3 + 0.3 * fuite
		if f.couronne then f.couronne.Rotation = (t * (9 + 30 * p) + e.phase * 40) % 360 end
		if f.degrade then f.degrade.Rotation = (t * 50) % 360 end
	end
	-- le reflet qui balaie la face avant (côté place) toutes les 5 à 8 s
	if t >= f.prochainReflet then
		f.reflet = t
		f.prochainReflet = t + hasard:NextNumber(5, 8)
	end
	local ur = (t - f.reflet) / 0.75
	if ur >= 0 and ur < 1 then
		local r = math.max(f.taille.X, f.taille.Z) / 2
		f.refletPart.CFrame = e.base * CFrame.new(-r - 0.6 + (2 * r + 1.2) * ur, h + f.taille.Y * 0.6, -(r + 1))
		local k = math.sin(math.pi * ur)
		f.refletLum.Brightness = 1.5 * k
		f.highlight.FillTransparency = 1 - 0.18 * k
		if not f.highlight.Enabled then f.highlight.Enabled = true end
	elseif f.highlight.Enabled then
		f.highlight.Enabled = false
		f.refletLum.Brightness = 0
	end
end

local function installerDeco(part)
	local src = sourceCaisse(tostring(part:GetAttribute("Type") or "Starter"))
	if not src then return end
	local m = copieDecor(src)
	-- mise à l'échelle sur la boîte du marqueur
	local _, taille = m:GetBoundingBox()
	local k = part.Size.X / math.max(0.1, taille.X)
	if math.abs(k - 1) > 0.02 then m:ScaleTo(k) end
	m.WorldPivot = (m:GetBoundingBox()) -- pivot = centre de la caisse (comme le marqueur)
	m:PivotTo(part.CFrame)
	m.Parent = dossier
	installes[part.Name] = { m }
end

---------------------------------------------------------------------------
-- VITRINE DE L'INVENTAIRE (TON Sheriff, TON couteau, le carrousel de tes skins) ET VITRINE DU WYRMFIRE
---------------------------------------------------------------------------
-- (v4, ménage des skins) un id encore au catalogue : un skin supprimé (ou inconnu) n'est JAMAIS montré
local function sheriffValide(id)
	local o = type(id) == "string" and C.OBJET[id] or nil
	return o ~= nil and o.type == "sheriff" and Et.installe(id)
end
local function couteauValide(id)
	if id == C.COUTEAU_CLASSIC then return true end
	local o = type(id) == "string" and C.OBJET[id] or nil
	return o ~= nil and (o.type == "couteau" or o.couteau == true) and Et.installe(id)
end

-- l'arme équipée (genre « Sheriff » ou « Knife »), comme l'inventaire la montre ; un id supprimé = Service / Classic
local function idEquipe(genre)
	if genre == "Knife" then
		local k = Et.etat.eqK
		return couteauValide(k) and k or C.COUTEAU_CLASSIC
	end
	local id = Et.etat.eqS
	if not sheriffValide(id) then id = joueur:GetAttribute("Skin") end
	if not sheriffValide(id) then id = ReplicatedStorage:GetAttribute("SkinDepart") end
	if not sheriffValide(id) then id = "Service" end
	return id
end

local function couleurRareteObjet(id)
	local o = C.OBJET[id or ""]
	local r = o and C.RARETE[o.rarete or ""]
	return (r and r.couleur) or BLANC
end

-- (v4) ouvre la vitrine d'armes façon Valorant (module de l'agent VITRINE) ; secours : le menu INVENTORY
local function ouvrirVitrine(id, arme)
	if not ctx.dansLobby() or type(id) ~= "string" then return end
	-- (2026-12-23) un double clic sur la MÊME arme ne l'ouvre qu'une fois ; une autre arme répond tout de suite
	if id == dernierClicId and os.clock() - dernierClic < 0.6 then return end
	dernierClic, dernierClicId = os.clock(), id
	-- inscrit et vote en cours : l'écran du vote passe devant ; une ouverture de caisse à l'écran : on ne la coupe pas
	if ctx.enAttente() and ReplicatedStorage:GetAttribute("Etat") == "Vote" then return end
	local ouv = ctx.modules.Ouverture
	if ouv and type(ouv.enCours) == "function" then
		local ok, oc = pcall(ouv.enCours)
		if ok and oc then return end
	end
	local vit = ctx.modules.Vitrine
	if vit and type(vit.ouvrir) == "function" then
		local ok, err = pcall(vit.ouvrir, id, { arme = arme })
		if ok then return end
		warn("[LOBBY] monde (vitrine " .. tostring(id) .. ") : " .. tostring(err))
	end
	ctx.ouvrir("inventaire", { onglet = arme, id = id })
end

-- (v4) une arme exposée devient cliquable : une boîte invisible (seule pièce « visable » du présentoir) autour de
-- l'arme qui tourne, un ClickDetector (souris : main + contour blanc au survol ; doigt : toucher), quoi() -> id, arme
local function rendreCliquable(nom, centre, quoi)
	if not CLIC_VITRINE then return end
	local boite = support("Clic_" .. nom, centre, Vector3.new(3, 2, 3), dossier)
	boite.CanQuery = true
	local sur = nouveau("Highlight", { FillColor = BLANC, FillTransparency = 0.88, OutlineColor = BLANC, OutlineTransparency = 0.1,
		DepthMode = Enum.HighlightDepthMode.Occluded, Enabled = false }, dossier)
	local c = { boite = boite, surbrillance = sur, quoi = quoi }
	local cd = nouveau("ClickDetector", { MaxActivationDistance = DISTANCE_CLIC }, boite)
	cd.MouseClick:Connect(function()
		local ok, id, arme = pcall(c.quoi)
		if ok and id then ouvrirVitrine(id, arme) end
	end)
	cd.MouseHoverEnter:Connect(function()
		if c.modele and c.modele.Parent then
			sur.Adornee = c.modele
			sur.Enabled = true
		end
	end)
	cd.MouseHoverLeave:Connect(function()
		sur.Enabled = false
	end)
	cliquables[nom] = c
end

-- (v4) la boîte du clic épouse l'arme montrée (elle tourne : boîte carrée de sa plus grande longueur)
local function ajusterClic(nom, m, facteur)
	local c = cliquables[nom]
	if not (c and m) then return end
	c.modele = m
	if c.surbrillance.Enabled then c.surbrillance.Adornee = m end
	local _, s = m:GetBoundingBox()
	s *= (facteur or 1)
	local d = { s.X, s.Y, s.Z }
	table.sort(d)
	-- (couchée, l'arme tourne sur la verticale : un carré de sa longueur, haut comme sa 2e dimension + le flottement)
	local l = math.clamp(d[3] * 0.92, 1.5, 9)
	c.boite.Size = Vector3.new(l, math.clamp(d[2] + 0.9, 1.4, 5), l)
end

-- halo d'un présentoir : lumière douce + quelques étincelles autour de l'arme
local function creerHalo(part)
	local h = support("Halo_" .. part.Name, part.CFrame, Vector3.new(3, 1.6, 3), dossier)
	local l = nouveau("PointLight", { Brightness = 0.7, Range = 9, Shadows = false, Color = BLANC }, h)
	local em = nouveau("ParticleEmitter", { Texture = TEXTURE_ETINCELLE, Rate = 1.5, Lifetime = NumberRange.new(0.6, 1.1),
		Speed = NumberRange.new(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), Shape = Enum.ParticleEmitterShape.Box,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Size = NumberSequence.new({ NSK(0, 0), NSK(0.4, 0.3), NSK(1, 0) }),
		Transparency = NumberSequence.new(0.1), Color = ColorSequence.new(BLANC), LightEmission = 1, LightInfluence = 0,
		Rotation = NumberRange.new(0, 90), RotSpeed = NumberRange.new(60, 140), ZOffset = 0.4 }, h)
	return h, l, em
end

-- Presentoir_Arme / Presentoir_Couteau : l'arme équipée (changée dès que tu en équipes une autre)
local function majVitrine(v)
	local part = v.part
	if not part or not part.Parent then return end
	local id = idEquipe(v.def.genre)
	if id == v.id and v.modele and v.modele.Parent then return end
	local src = modeleArme(id, v.def.genre)
	if not src and v.def.genre == "Knife" and id ~= C.COUTEAU_CLASSIC then
		-- (v4) couteau sans modèle dans la place : le Classic
		id = C.COUTEAU_CLASSIC
		src = modeleArme(id, "Knife")
	end
	local m = src and copieArme(src)
	if not m then return end -- modèle pas (encore) chargé : l'ancien reste, on réessaie à la seconde suivante
	v.id = id
	retirerTournant(part.Name)
	if v.modele then v.modele:Destroy() end
	orienterArme(m, src)
	m:ScaleTo(v.def.echelle)
	m:PivotTo(part.CFrame)
	m.Parent = dossier
	v.modele = m
	ajusterClic(part.Name, m)
	local coul = couleurRareteObjet(id)
	v.lumiere.Color = coul:Lerp(BLANC, 0.45)
	v.eclats.Color = ColorSequence.new(BLANC, coul:Lerp(BLANC, 0.3))
	v.eclats:Emit(6)
	table.insert(tournants, { nom = part.Name, modele = m, base = part.CFrame, vitesse = v.def.vitesse, phase = v.def.phase or 0,
		angle = v.def.phase or 0, flotte = true, anims = {}, salut = v.eclats,
		inclinaison = v.def.inclinaison and CFrame.Angles(0, 0, math.rad(v.def.inclinaison)) or nil })
end

local function installerVitrine(part)
	local h, l, em = creerHalo(part)
	installes[part.Name] = { h }
	local v = { part = part, def = VITRINES[part.Name], lumiere = l, eclats = em }
	vitrines[part.Name] = v
	-- (v4) clic = la vitrine d'armes sur l'arme montrée
	rendreCliquable(part.Name, part.CFrame, function()
		if not v.id then return nil end
		return v.id, v.def.genre == "Knife" and "couteau" or "sheriff"
	end)
	majVitrine(v)
end

-- les skins du carrousel : tes skins de Sheriff (du plus rare au moins rare) ; si tu en as moins de 2, les skins à
-- gagner (caisses, passe, Noël pendant l'événement), en gris. Le Wyrmfire a sa propre vitrine : pas ici s'il manque.
local function listeCollection()
	local o = C.PASSE and C.PASSE.OBJECTIF
	local objectif = (type(o) == "table" and o.id) or "Wyrmfire"
	local possedes, aGagner = {}, {}
	for _, x in ipairs(C.OBJETS) do
		if x.type == "sheriff" and Et.installe(x.id) then
			if Et.possede(x.id) then
				table.insert(possedes, x)
			elseif x.id ~= objectif and (x.source == "caisse" or x.source == "passe" or x.source == "quete" or (x.source == "noel" and Et.noelActif())) then
				table.insert(aGagner, x)
			end
		end
	end
	local function rang(x)
		local r = C.RARETE[x.rarete or ""]
		return r and r.rang or 0
	end
	local function trier(a, b)
		if rang(a) ~= rang(b) then return rang(a) > rang(b) end
		return tostring(a.id) < tostring(b.id)
	end
	table.sort(possedes, trier)
	table.sort(aGagner, trier)
	local res = {}
	for _, x in ipairs(possedes) do table.insert(res, { id = x.id, verrou = false }) end
	if #possedes < 2 then
		for i, x in ipairs(aGagner) do
			if i > MAX_A_GAGNER then break end
			table.insert(res, { id = x.id, verrou = true })
		end
	end
	return res
end

local function cleCollection(x) return x.id .. (x.verrou and "#" or "") end

-- passe au skin suivant du carrousel (avec un « pop ») ; renvoie vrai si un skin est montré
local function montrerCollection(col)
	local n = #col.liste
	for _ = 1, n do
		col.index = (col.index % n) + 1
		local x = col.liste[col.index]
		local src = modeleArme(x.id)
		local m = src and copieArme(src)
		if m then
			if x.verrou then griser(m) end
			orienterArme(m, src)
			retirerTournant(col.part.Name)
			if col.modele then col.modele:Destroy() end
			m:ScaleTo(ECHELLE_COLLECTION * 0.2)
			m:PivotTo(col.part.CFrame)
			m.Parent = dossier
			col.modele = m
			ajusterClic(col.part.Name, m, 5) -- (elle « pope » depuis 20 % de sa taille)
			col.montre = cleCollection(x)
			col.pop, col.flash = os.clock(), os.clock()
			local obj = C.OBJET[x.id]
			col.nom.Text = obj and string.upper(obj.nom) or string.upper(x.id)
			col.nom.TextColor3 = x.verrou and GRIS or couleurRareteObjet(x.id)
			col.cadenas.Visible = x.verrou
			local coul = x.verrou and GRIS_VERROU or couleurRareteObjet(x.id)
			col.lumiere.Color = coul:Lerp(BLANC, 0.45)
			col.eclats:Emit(12)
			table.insert(tournants, { nom = col.part.Name, modele = m, base = col.part.CFrame, vitesse = 0.7, phase = 1,
				angle = hasard:NextNumber(0, 2 * math.pi), flotte = true, anims = {}, collection = col, salut = col.eclats })
			return true
		end
	end
	return false
end

-- la liste a changé (nouveau skin, Noël...) : on la reprend (en gardant le skin montré s'il y est toujours)
local function majCollection()
	local col = collection
	if not col then return end
	local liste = listeCollection()
	local cles = {}
	for _, x in ipairs(liste) do table.insert(cles, cleCollection(x)) end
	local sig = table.concat(cles, ",")
	if sig == col.sig and col.modele then return end
	col.sig = sig
	col.liste = liste
	col.index = 0
	for i, x in ipairs(liste) do
		if cleCollection(x) == col.montre then col.index = i - 1 end
	end
	if montrerCollection(col) then col.prochain = os.clock() + CARROUSEL_S end
end

local function installerCollection(part)
	local h, l, em = creerHalo(part)
	installes[part.Name] = { h }
	-- le nom du skin montré (couleur de sa rareté ; gris + cadenas s'il est à gagner)
	-- (v4) le cadenas plus grand, sous le nom (il était presque invisible)
	local bb = nouveau("BillboardGui", { Name = "NomCollection", Size = UDim2.fromScale(5, 1.5), StudsOffset = Vector3.new(0, 2.15, 0), LightInfluence = 0,
		MaxDistance = 70, AlwaysOnTop = false, Active = false, Adornee = h }, h)
	local nom = titre(bb, { Size = UDim2.fromScale(1, 0.5), Text = "" })
	-- (v5) posé sur le décor clair : une ombre fine et légère (pas un gros contour noir)
	local ombre = contour(nom, 2, ENCRE)
	ombre.Transparency = 0.35
	local cad = essayer(S.dessin, bb, "cadenas", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.54),
		Size = UDim2.fromScale(0.3, 0.44), Visible = false })
	if typeof(cad) == "Instance" then
		nouveau("UIAspectRatioConstraint", { AspectRatio = 1 }, cad)
	else
		cad = nouveau("Frame", { Visible = false, BackgroundTransparency = 1 }, bb)
	end
	collection = { part = part, lumiere = l, eclats = em, nom = nom, cadenas = cad, liste = {}, index = 0, prochain = 0 }
	-- (v4) clic = la vitrine d'armes sur le skin montré (même s'il est à gagner : ça donne envie)
	local col = collection
	rendreCliquable(part.Name, part.CFrame, function()
		local x = col.liste[col.index]
		if not x then return nil end
		return x.id, "sheriff"
	end)
	majCollection()
end

local function installerWyrmfire(part, essai)
	local o = C.PASSE and C.PASSE.OBJECTIF
	local id = (type(o) == "table" and type(o.id) == "string") and o.id or "Wyrmfire"
	local src = modeleArme(id)
	local m = src and copieArme(src)
	if not m then
		-- modèles pas encore chargés : on réessaie un peu plus tard
		if (essai or 0) < 6 then
			task.delay(5, function()
				if part.Parent and not installes[part.Name] then installerWyrmfire(part, (essai or 0) + 1) end
			end)
		end
		return
	end
	-- (v3) couché, de profil, comme dans l'inventaire (avant : debout sur le socle, selon l'orientation du modèle)
	if WYRMFIRE_DE_PROFIL then orienterArme(m, src) end
	m:ScaleTo(ECHELLE_ARME)
	m:PivotTo(part.CFrame)
	m.Parent = dossier
	-- petite lueur chaude (comme le souffle du dragon)
	local point = nouveau("Part", { Name = "LueurWyrmfire", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false,
		Transparency = 1, Size = Vector3.new(1.6, 0.6, 1.6), CFrame = part.CFrame * CFrame.new(0, -0.6, 0) })
	nouveau("PointLight", { Color = LUEUR_WYRMFIRE, Brightness = 0.85, Range = 9, Shadows = false }, point)
	-- (v4) quelques braises qui montent du socle ; une bouffée quand on s'approche (le dragon souffle)
	local braises = nouveau("ParticleEmitter", { Texture = TEXTURE_ETINCELLE, Rate = 1.2, Lifetime = NumberRange.new(1.2, 2),
		Speed = NumberRange.new(0.8, 2), SpreadAngle = Vector2.new(25, 25), EmissionDirection = Enum.NormalId.Top,
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Acceleration = Vector3.new(0, 1.2, 0),
		Drag = 0.8, Size = NumberSequence.new({ NSK(0, 0.05), NSK(0.2, 0.22), NSK(1, 0) }),
		Transparency = NumberSequence.new({ NSK(0, 0), NSK(0.7, 0.3), NSK(1, 1) }),
		Color = ColorSequence.new(Color3.fromRGB(255, 220, 120), LUEUR_WYRMFIRE), LightEmission = 1, LightInfluence = 0,
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120) }, point)
	point.Parent = dossier
	installes[part.Name] = { m, point }
	table.insert(tournants, { nom = part.Name, modele = m, base = part.CFrame, vitesse = 0.45, phase = 0, angle = 0, flotte = true, anims = {},
		salut = braises, salutN = 18 })
	-- (v4) clic = la vitrine d'armes sur le Wyrmfire (le revolver du palier 50 premium)
	rendreCliquable(part.Name, part.CFrame, function() return id, "sheriff" end)
	ajusterClic(part.Name, m)
end

---------------------------------------------------------------------------
-- TABLEAUX DES CLASSEMENTS (TOP 100)
---------------------------------------------------------------------------
local function maValeur(typ)
	local cl = type(Et.etat.cl) == "table" and Et.etat.cl or {}
	local v
	if typ == "classe" then
		v = cl.rp
	elseif typ == "kills" then
		v = joueur:GetAttribute("KillsTotal")
	elseif typ == "serie" then
		v = joueur:GetAttribute("MeilleureSerie")
	elseif typ == "victoiresTotal" then
		v = joueur:GetAttribute("Victoires")
	elseif typ == "victoires" then
		v = joueur:GetAttribute("MeilleureSuite")
	end
	return tonumber(v)
end

local function texteValeur(typ, v)
	if v == nil then return "-" end
	if typ == "classe" then return C.formater(v) .. " RP" end
	return C.formater(v)
end

local function ligneTableau(b, i)
	local l = b.lignes[i]
	if l then return l end
	local f = nouveau("Frame", { Size = UDim2.new(1, -14, 0, HAUTEUR_LIGNE), BackgroundColor3 = (i % 2 == 0) and LIGNE_A or LIGNE_B,
		BorderSizePixel = 0, LayoutOrder = i }, b.liste)
	arrondi(f, UDim.new(0.22, 0))
	local s = bord(f, 2, CHAMPAGNE)
	s.Transparency = 1
	local r = titre(f, { Position = UDim2.fromScale(0.02, 0.14), Size = UDim2.fromScale(0.15, 0.72), Text = tostring(i),
		TextColor3 = PODIUM[i] or GRIS }, 22)
	local n = texte(f, { Position = UDim2.fromScale(0.19, 0.14), Size = UDim2.fromScale(0.48, 0.72), TextXAlignment = Enum.TextXAlignment.Left,
		TextTruncate = Enum.TextTruncate.AtEnd }, 0, 21)
	local v = texte(f, { Position = UDim2.fromScale(0.68, 0.14), Size = UDim2.fromScale(0.3, 0.72), TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = b.def.couleur }, 0, 21)
	l = { cadre = f, bord = s, rang = r, nom = n, valeur = v }
	b.lignes[i] = l
	return l
end

local function majMoiTableau(b)
	local typ = b.def.type
	local v = maValeur(typ)
	local r = nil
	if type(b.donnees) == "table" then
		for _, x in ipairs(b.donnees) do
			if type(x) == "table" and tonumber(x.u) == joueur.UserId then
				r = tonumber(x.r)
				if tonumber(x.v) then v = tonumber(x.v) end
				break
			end
		end
	end
	local place = "-"
	if typ == "classe" and not classeOuvert() then
		v = nil
	elseif r then
		place = "#" .. r
	elseif b.donnees then
		place = (v and v > 0) and "100+" or "-"
	end
	if b.moiRang.Text ~= place then b.moiRang.Text = place end
	local tv = texteValeur(typ, v)
	if b.moiValeur.Text ~= tv then b.moiValeur.Text = tv end
end

local function majTableau(b)
	local typ = b.def.type
	local ferme = typ == "classe" and not classeOuvert()
	if b.ferme then
		b.ferme.Visible = ferme
		if ferme then b.compte.Text = compte(resteClasse()) end
	end
	b.liste.Visible = not ferme
	local liste = b.donnees
	if ferme then
		b.etat.Visible = false
	elseif b.indispo then
		b.etat.Text = "Leaderboards are taking a break. Try again later!"
		b.etat.Visible = true
	elseif liste == nil then
		b.etat.Text = b.echec and "Couldn't load the leaderboard." or "Loading..."
		b.etat.Visible = true
	elseif #liste == 0 then
		b.etat.Text = "No one yet. Be the first!"
		b.etat.Visible = true
	else
		b.etat.Visible = false
	end
	local n = (not ferme and type(liste) == "table") and #liste or 0
	for i = 1, math.max(n, #b.lignes) do
		local x = (i <= n) and liste[i] or nil
		if type(x) == "table" then
			local l = ligneTableau(b, i)
			local moi = tonumber(x.u) == joueur.UserId
			l.cadre.Visible = true
			l.cadre.BackgroundColor3 = moi and FOND_MOI or ((i % 2 == 0) and LIGNE_A or LIGNE_B)
			l.bord.Transparency = moi and 0 or 1
			l.rang.Text = tostring(tonumber(x.r) or i)
			l.nom.Text = tostring(x.n or "?")
			l.valeur.Text = texteValeur(typ, tonumber(x.v))
			if typ == "classe" then l.valeur.TextColor3 = C.rangDe(tonumber(x.v) or 0).couleur end
		elseif b.lignes[i] then
			b.lignes[i].cadre.Visible = false
		end
	end
	majMoiTableau(b)
end

local function creerTableau(part, def)
	local g = surface(part, PPS_TABLEAU)
	local fond, _, hPx = fondSombre(g, nil, 8, 0.035)
	-- (v5) titre blanc chaud, filet de lumière à la couleur du tableau, sous-titre discret
	titre(fond, { Position = UDim2.fromScale(0.06, 0.035), Size = UDim2.fromScale(0.88, 0.075), Text = def.titre })
	filet(fond, def.couleur, UDim2.fromScale(0.5, 0.122), 0.42, hPx * 0.006)
	texte(fond, { Position = UDim2.fromScale(0.06, 0.132), Size = UDim2.fromScale(0.88, 0.03), Text = "TOP 100  -  ALL SERVERS", TextColor3 = GRIS,
		FontFace = POLICE_FINE }, 0)
	local liste = nouveau("ScrollingFrame", { Position = UDim2.fromScale(0.04, 0.178), Size = UDim2.fromScale(0.92, 0.657), BackgroundTransparency = 1,
		BorderSizePixel = 0, ScrollBarThickness = 5, ScrollBarImageColor3 = def.couleur, CanvasSize = UDim2.new(),
		AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollingDirection = Enum.ScrollingDirection.Y, ElasticBehavior = Enum.ElasticBehavior.Never,
		Active = true }, fond)
	nouveau("UIListLayout", { Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, liste)
	local etat = texte(fond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromScale(0.86, 0.12),
		Text = "Loading...", TextColor3 = GRIS, TextWrapped = true }, 2, 26)
	local b = { part = part, def = def, gui = g, liste = liste, etat = etat, lignes = {}, t = -math.huge, dernierY = 0, pauseJusque = 0,
		phase = "haut", tPhase = os.clock() }
	-- RANKED fermé : « OPENS IN » + le compte à rebours, à la place d'une liste vide
	if def.type == "classe" then
		local ferme = nouveau("Frame", { Position = UDim2.fromScale(0.04, 0.17), Size = UDim2.fromScale(0.92, 0.665), BackgroundTransparency = 1,
			Visible = false }, fond)
		lueur(ferme, VIOLET, UDim2.fromScale(0.5, 0.34), UDim2.fromScale(1.1, 0.34), 0.78)
		titre(ferme, { Position = UDim2.fromScale(0, 0.12), Size = UDim2.fromScale(1, 0.07), Text = "OPENS IN", TextColor3 = VIOLET_CLAIR })
		b.compte = titre(ferme, { Position = UDim2.fromScale(0.04, 0.21), Size = UDim2.fromScale(0.92, 0.2), Text = "", TextColor3 = LUMIERE })
		texte(ferme, { Position = UDim2.fromScale(0.06, 0.5), Size = UDim2.fromScale(0.88, 0.13), Text = "The leaderboard starts when Ranked opens.",
			TextColor3 = GRIS, TextWrapped = true, FontFace = POLICE_FINE }, 0, 22)
		rangeeEmblemes(ferme, { Position = UDim2.fromScale(0, 0.72), Size = UDim2.fromScale(1, 0.12) })
		b.ferme = ferme
	end
	-- TA ligne, toujours visible en bas
	local moi = nouveau("Frame", { Position = UDim2.fromScale(0.04, 0.855), Size = UDim2.fromScale(0.92, 0.115), BackgroundColor3 = FOND_MOI,
		BorderSizePixel = 0 }, fond)
	arrondi(moi, UDim.new(0.22, 0))
	bord(moi, 2, CHAMPAGNE)
	b.moiRang = titre(moi, { Position = UDim2.fromScale(0.03, 0.2), Size = UDim2.fromScale(0.2, 0.6), Text = "-", TextColor3 = OR })
	titre(moi, { Position = UDim2.fromScale(0.25, 0.2), Size = UDim2.fromScale(0.36, 0.6), Text = "YOU", TextXAlignment = Enum.TextXAlignment.Left })
	b.moiValeur = texte(moi, { Position = UDim2.fromScale(0.6, 0.16), Size = UDim2.fromScale(0.37, 0.68), Text = "-", TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Right }, 2)
	-- le joueur fait défiler lui-même : le défilement automatique se met en pause
	liste:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		local y = liste.CanvasPosition.Y
		if math.abs(y - b.dernierY) > 1 then
			b.dernierY = y
			b.pauseJusque = os.clock() + PAUSE_MAIN
		end
	end)
	-- (le marqueur doit pouvoir être visé pour qu'on puisse faire défiler la liste à la souris / au doigt)
	part.CanQuery = true
	installes[part.Name] = { g }
	tableaux[part.Name] = b
	majTableau(b)
end

local function chargerTableau(b)
	local d = ReplicatedStorage:FindFirstChild("ArenaRemotes")
	local rf = d and d:FindFirstChild("Classements")
	b.t = os.clock()
	if not (rf and rf:IsA("RemoteFunction")) then return end
	local ok, res = pcall(function() return rf:InvokeServer(b.def.type) end)
	if ok and type(res) == "table" then
		b.echec = false
		b.indispo = res.dispo == false
		b.donnees = type(res.liste) == "table" and res.liste or {}
	else
		b.echec = true
	end
	if tableaux[b.part.Name] == b then majTableau(b) end
end

-- défilement automatique lent : pause en haut, descend, pause en bas, revient en haut
local function defiler(b, dt, maintenant)
	local liste = b.liste
	if not liste.Visible or maintenant < b.pauseJusque then return end
	local max = liste.AbsoluteCanvasSize.Y - liste.AbsoluteWindowSize.Y
	if max <= 2 then return end
	if b.phase == "haut" then
		if maintenant - b.tPhase >= PAUSE_BOUT then b.phase = "defile" end
	elseif b.phase == "defile" then
		local y = math.min(max, liste.CanvasPosition.Y + VITESSE_DEFILE * dt)
		if y >= max - 0.5 then
			b.phase = "bas"
			b.tPhase = maintenant
		end
		b.dernierY = y
		liste.CanvasPosition = Vector2.new(0, y)
	elseif maintenant - b.tPhase >= PAUSE_BOUT then
		b.phase = "haut"
		b.tPhase = maintenant
		b.dernierY = 0
		liste.CanvasPosition = Vector2.zero
	end
end

---------------------------------------------------------------------------
-- PANNEAU DU PASSE (à toi)
---------------------------------------------------------------------------
local function creerTableauPasse(part)
	local g = surface(part, 30)
	local fond, _, hPx = fondSombre(g, CYAN, 10, 0.05)
	-- (v5) titre en lettres champagne, palier en grand (blanc chaud), barre de progression fine à filet cyan
	titre(fond, { Position = UDim2.fromScale(0.05, 0.08), Size = UDim2.fromScale(0.9, 0.15), Text = "BATTLE PASS  -  " .. tostring(C.PASSE.NOM),
		TextColor3 = OR })
	local niv = titre(fond, { Position = UDim2.fromScale(0.05, 0.29), Size = UDim2.fromScale(0.9, 0.24), Text = "TIER 1 / " .. tostring(C.PASSE.PALIERS_MAX) })
	local barreFond = nouveau("Frame", { Position = UDim2.fromScale(0.07, 0.6), Size = UDim2.fromScale(0.86, 0.065), BackgroundColor3 = LIGNE_A,
		BorderSizePixel = 0 }, fond)
	arrondi(barreFond, UDim.new(0.5, 0))
	local sb = bord(barreFond, math.max(1.5, hPx * 0.006), CHAMPAGNE)
	sb.Transparency = 0.45
	local barre = nouveau("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = BLANC, BorderSizePixel = 0 }, barreFond)
	arrondi(barre, UDim.new(0.5, 0))
	nouveau("UIGradient", { Color = ColorSequence.new(CYAN:Lerp(BLANC, 0.1), CYAN:Lerp(BLANC, 0.45)) }, barre)
	local suivant = texte(fond, { Position = UDim2.fromScale(0.05, 0.75), Size = UDim2.fromScale(0.9, 0.14), Text = "", TextColor3 = GRIS,
		FontFace = POLICE_FINE }, 0)
	installes[part.Name] = { g }
	local function maj()
		local etat = Et.etat
		local n = tonumber(etat.niv) or 1
		local xp, xpMax = tonumber(etat.xp) or 0, math.max(1, tonumber(etat.xpMax) or 100)
		local t = "TIER " .. n .. " / " .. tostring(C.PASSE.PALIERS_MAX)
		if niv.Text ~= t then niv.Text = t end
		barre.Size = UDim2.fromScale(math.clamp(xp / xpMax, 0, 1), 1)
		local r = C.PASSE.GRATUIT[n + 1]
		local s = r and ("NEXT: " .. C.texteRecompense(r)) or "MAX TIER REACHED!"
		if suivant.Text ~= s then suivant.Text = s end
	end
	ecrans[part.Name] = { etat = maj }
	maj()
end

---------------------------------------------------------------------------
-- ENSEIGNE DU PORTAIL RANKED (même dessin que les enseignes du serveur, LobbyMonde : lobby v5 = le bandeau graphite
-- et son cadre sont modélisés, le code n'écrit que les lettres ; v4 = le code dessine aussi la plaque)
---------------------------------------------------------------------------
local function versionLobby()
	local l = workspace:FindFirstChild("Lobby")
	return (l and tonumber(l:GetAttribute("VersionLobby"))) or 4
end

local function creerEnseigneClasse(part)
	local g = surface(part, PPS_ENSEIGNE)
	local plaque = part:GetAttribute("Fond")
	if type(plaque) ~= "boolean" then plaque = versionLobby() < 5 end
	local fond
	if plaque then
		fond = fondSombre(g, nil, 10, 0.1)
	else
		fond = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, g)
	end
	local hPx = math.max(20, part.Size.Y * PPS_ENSEIGNE)
	titre(fond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.13), Size = UDim2.fromScale(0.84, 0.47), Text = "RANKED",
		TextColor3 = OR })
	filet(fond, VIOLET, UDim2.fromScale(0.5, 0.66), 0.34, hPx * 0.035)
	local sous = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.88), Size = UDim2.fromScale(0.78, 0.16),
		BackgroundTransparency = 1 }, fond)
	local ouvre = texte(sous, { Size = UDim2.fromScale(0.5, 1), Text = "OPENS IN", TextColor3 = VIOLET_CLAIR, TextXAlignment = Enum.TextXAlignment.Right,
		FontFace = POLICE_FINE }, 0)
	local cpt = texte(sous, { Position = UDim2.fromScale(0.54, 0), Size = UDim2.fromScale(0.46, 1), Text = "", TextColor3 = LUMIERE,
		TextXAlignment = Enum.TextXAlignment.Left }, 0)
	local duels = texte(sous, { Size = UDim2.fromScale(1, 1), Text = "1 VS 1 DUELS", TextColor3 = VIOLET_CLAIR, Visible = false, FontFace = POLICE_FINE }, 0)
	installes[part.Name] = { g }
	local function maj()
		local ouvert = classeOuvert()
		ouvre.Visible = not ouvert
		cpt.Visible = not ouvert
		duels.Visible = ouvert
		if not ouvert then
			local t = compte(resteClasse())
			if cpt.Text ~= t then cpt.Text = t end
		end
	end
	ecrans[part.Name] = { maj = maj }
	maj()
end

---------------------------------------------------------------------------
-- GRANDS ÉCRANS (v5 : 11 x 6,2, à plat dans la frise ; même contenu, DA « salon d'hiver »)
---------------------------------------------------------------------------
-- RANKED : « OPENS IN » + gros compte à rebours ; puis « RANKED IS OPEN! »
local function creerEcranClasse(part)
	local g = surface(part, PPS_ECRAN)
	local fond, _, hPx = fondSombre(g, VIOLET, 14, 0.04)
	lueur(fond, VIOLET, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.9, 0.5), 0.8)
	titre(fond, { Position = UDim2.fromScale(0.05, 0.08), Size = UDim2.fromScale(0.9, 0.15), Text = "RANKED", TextColor3 = OR })
	filet(fond, VIOLET, UDim2.fromScale(0.5, 0.26), 0.3, hPx * 0.008)
	local ferme = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, fond)
	texte(ferme, { Position = UDim2.fromScale(0.05, 0.3), Size = UDim2.fromScale(0.9, 0.08), Text = "OPENS IN", TextColor3 = VIOLET_CLAIR,
		FontFace = POLICE_FINE }, 0)
	local cpt = titre(ferme, { Position = UDim2.fromScale(0.05, 0.39), Size = UDim2.fromScale(0.9, 0.27), Text = "", TextColor3 = LUMIERE })
	local ouvert = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false }, fond)
	titre(ouvert, { Position = UDim2.fromScale(0.05, 0.33), Size = UDim2.fromScale(0.9, 0.22), Text = "RANKED IS OPEN!", TextColor3 = LUMIERE })
	texte(ouvert, { Position = UDim2.fromScale(0.05, 0.57), Size = UDim2.fromScale(0.9, 0.1), Text = "1 VS 1 DUELS", TextColor3 = VIOLET_CLAIR }, 0)
	texte(fond, { Position = UDim2.fromScale(0.05, 0.7), Size = UDim2.fromScale(0.9, 0.075), Text = "1 vs 1 duels against real players.", TextColor3 = GRIS,
		FontFace = POLICE_FINE }, 0)
	rangeeEmblemes(fond, { Position = UDim2.fromScale(0.1, 0.8), Size = UDim2.fromScale(0.8, 0.13) })
	installes[part.Name] = { g }
	local function maj()
		local o = classeOuvert()
		ferme.Visible = not o
		ouvert.Visible = o
		if not o then
			local t = compte(resteClasse())
			if cpt.Text ~= t then cpt.Text = t end
		end
	end
	ecrans[part.Name] = { maj = maj }
	maj()
end

-- petite vitrine 3D d'un modèle dans un ViewportFrame (secours quand l'image manque) ; renvoie animer(t)
local function vitrine3D(vp, src)
	local m = copieDecor(src)
	local cf, taille = m:GetBoundingBox()
	m.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	cam.Parent = vp
	vp.CurrentCamera = cam
	vp.Ambient = Color3.fromRGB(180, 180, 192)
	vp.LightColor = BLANC
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local d = (taille.Magnitude / 2) / math.tan(math.rad(15))
	local centre = cf.Position
	return function(t)
		local a = t * 0.5
		local dir = Vector3.new(math.sin(a), 0.42, math.cos(a)).Unit
		cam.CFrame = CFrame.lookAt(centre + dir * d, centre)
	end
end

-- CHRISTMAS CRATE : l'image de la caisse, « ONLY 100 HOLLYQUILL », restants en direct, fin de l'événement
local function creerEcranNoel(part)
	local g = surface(part, PPS_ECRAN)
	local fond, s = fondSombre(g, nil, 14, 0.04)
	local d = C.RARETE.LIMITED and C.RARETE.LIMITED.degrade or { OR, OR, OR }
	-- le liseré prend les couleurs du LIMITED (rouge / or / vert sapin), qui font le tour lentement
	s.Transparency = 0
	local grad = nouveau("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, d[1]), ColorSequenceKeypoint.new(0.5, d[2]),
		ColorSequenceKeypoint.new(1, d[3]) }) }, s)
	lueur(fond, d[1], UDim2.fromScale(0.25, 0.55), UDim2.fromScale(0.5, 0.7), 0.8)
	-- la caisse
	local zone = nouveau("Frame", { Position = UDim2.fromScale(0.03, 0.08), Size = UDim2.fromScale(0.44, 0.84), BackgroundTransparency = 1 }, fond)
	local animerCaisse = nil
	local img = S.img("caisse_Noel")
	if img then
		nouveau("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = img, ScaleType = Enum.ScaleType.Fit }, zone)
	else
		local src = sourceCaisse("Noel")
		if src then
			local vp = nouveau("ViewportFrame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, zone)
			animerCaisse = vitrine3D(vp, src)
		end
	end
	-- les textes
	titre(fond, { Position = UDim2.fromScale(0.49, 0.09), Size = UDim2.fromScale(0.48, 0.12), Text = "CHRISTMAS CRATE", TextColor3 = OR })
	texte(fond, { Position = UDim2.fromScale(0.49, 0.23), Size = UDim2.fromScale(0.48, 0.08), Text = "ONLY " .. tostring(C.NOEL.LIMITE) .. " HOLLYQUILL" }, 0)
	local gauche = texte(fond, { Position = UDim2.fromScale(0.49, 0.38), Size = UDim2.fromScale(0.48, 0.07), Text = "HOLLYQUILL LEFT", TextColor3 = GRIS,
		FontFace = POLICE_FINE }, 0)
	local nombre = titre(fond, { Position = UDim2.fromScale(0.49, 0.46), Size = UDim2.fromScale(0.48, 0.18), Text = "", TextColor3 = LUMIERE })
	local finTitre = texte(fond, { Position = UDim2.fromScale(0.49, 0.71), Size = UDim2.fromScale(0.48, 0.07), Text = "ENDS IN", TextColor3 = GRIS,
		FontFace = POLICE_FINE }, 0)
	local fin = titre(fond, { Position = UDim2.fromScale(0.49, 0.79), Size = UDim2.fromScale(0.48, 0.11), Text = "", TextColor3 = OR })
	installes[part.Name] = { g }
	local function maj()
		local restants, limite, finT = infoNoel()
		local actif = Et.noelActif()
		local epuise = restants ~= nil and restants <= 0
		local tg = epuise and "HOLLYQUILL: SOLD OUT" or "HOLLYQUILL LEFT"
		if gauche.Text ~= tg then gauche.Text = tg end
		gauche.TextColor3 = epuise and Color3.fromRGB(255, 110, 120) or GRIS
		nombre.Visible = not epuise
		local tn = restants and (tostring(math.max(0, math.floor(restants))) .. " / " .. tostring(limite)) or ("- / " .. tostring(limite))
		if nombre.Text ~= tn then nombre.Text = tn end
		finTitre.Visible = actif
		local tf = actif and compte(finT - workspace:GetServerTimeNow()) or "EVENT OVER"
		if fin.Text ~= tf then fin.Text = tf end
		-- (v5) l'écran fait partie du décor de Noël (attribut Secteur = « Noel ») : il s'éteint après l'événement
		-- (le serveur retire ce secteur à la fin ; ici, au cas où il resterait jusqu'au prochain lancement)
		local cacher = (not actif) and part:GetAttribute("Secteur") == "Noel"
		if g.Parent and fond.Visible == cacher then fond.Visible = not cacher end
	end
	ecrans[part.Name] = {
		maj = maj,
		etat = maj,
		animer = function(t)
			grad.Rotation = (t * 40) % 360
			if animerCaisse then animerCaisse(t) end
		end,
	}
	maj()
end

-- BATTLE PASS : le Wyrmfire (3D) qui tourne, « TIER 50 PREMIUM: WYRMFIRE », « ONLY IN THE BATTLE PASS »
local function creerEcranPasse(part)
	local g = surface(part, PPS_ECRAN)
	local fond, _, hPx = fondSombre(g, CYAN, 14, 0.04)
	local o = (C.PASSE and type(C.PASSE.OBJECTIF) == "table") and C.PASSE.OBJECTIF or { palier = 50, id = "Wyrmfire" }
	local obj = C.OBJET[o.id or ""]
	local r = obj and C.RARETE[obj.rarete or ""] or C.RARETE.MYTHIC
	local coul = (r and r.couleur) or LUEUR_WYRMFIRE
	lueur(fond, coul, UDim2.fromScale(0.27, 0.55), UDim2.fromScale(0.55, 0.75), 0.74)
	-- le revolver
	local zone = nouveau("Frame", { Position = UDim2.fromScale(0.02, 0.06), Size = UDim2.fromScale(0.5, 0.88), BackgroundTransparency = 1 }, fond)
	local vp = nouveau("ViewportFrame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, zone)
	local ap = essayer(S.apercuArme, vp, "Sheriff", o.id, { recul = 1.0 })
	if not ap then
		vp:Destroy()
		titre(zone, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.24),
			Text = obj and string.upper(obj.nom) or tostring(o.id), TextColor3 = coul })
	end
	-- les textes
	titre(fond, { Position = UDim2.fromScale(0.52, 0.1), Size = UDim2.fromScale(0.45, 0.12), Text = "BATTLE PASS", TextColor3 = OR })
	filet(fond, CYAN, UDim2.fromScale(0.745, 0.245), 0.26, hPx * 0.008)
	if r and r.nom then
		-- la rareté : pastille graphite, liseré et texte à sa couleur (pas d'aplat de couleur)
		local pilule = nouveau("Frame", { Position = UDim2.fromScale(0.62, 0.3), Size = UDim2.fromScale(0.25, 0.09), BackgroundColor3 = LIGNE_A,
			BorderSizePixel = 0 }, fond)
		arrondi(pilule, UDim.new(0.5, 0))
		bord(pilule, math.max(1.5, hPx * 0.006), coul)
		texte(pilule, { Position = UDim2.fromScale(0.08, 0.14), Size = UDim2.fromScale(0.84, 0.72), Text = r.nom, TextColor3 = coul:Lerp(BLANC, 0.25) }, 0)
	end
	local nom = obj and string.upper(obj.nom) or string.upper(tostring(o.id))
	titre(fond, { Position = UDim2.fromScale(0.52, 0.45), Size = UDim2.fromScale(0.45, 0.11),
		Text = "TIER " .. tostring(o.palier or 50) .. " PREMIUM: " .. nom, TextColor3 = LUMIERE })
	texte(fond, { Position = UDim2.fromScale(0.52, 0.62), Size = UDim2.fromScale(0.45, 0.08), Text = "ONLY IN THE BATTLE PASS", TextColor3 = GRIS,
		FontFace = POLICE_FINE }, 0)
	installes[part.Name] = { g }
	ecrans[part.Name] = {
		animer = function(t)
			if ap then ap.placer((t * 36) % 360) end
		end,
	}
end

---------------------------------------------------------------------------
-- (v4) LES PIÈCES ANIMÉES DU LOBBY (Anim_* + Marqueur_Pivot_*)
-- Attributs du marqueur de pivot (posés par l'installeur du lobby v4 ; repère = celui du marqueur) :
--   Piece        nom de la pièce (défaut : « Anim_ » + la fin du nom du marqueur) ;
--   Axe          axe de rotation (défaut : l'axe Y du marqueur) ; Vector3 ou texte « 0,1,0 » / « [0, 1, 0] » / « -Y » ;
--   Angle        degrés. Sans VaEtVient : la pièce tourne sans fin, Angle degrés en Duree secondes (360 = un tour) ;
--                avec VaEtVient : 0 -> Angle -> 0 (aller en Duree, retour en Duree) ; Type = « oscillation » :
--                balancier -Angle <-> +Angle, une période = Duree (mêmes formules que les Anim_* des caisses) ;
--   Deplacement  studs : 0 -> Deplacement -> 0 en douceur, une période = Duree ;
--   Duree        secondes (défaut 4) ; Phase (facultatif) = décalage en fraction de période.
-- Les pièces sont celles du lobby (serveur) : on ne fait que les poser chez ce joueur, près de la caméra seulement.
---------------------------------------------------------------------------
local function lireVecteur(v)
	if typeof(v) == "Vector3" then return v end
	if type(v) ~= "string" then return nil end
	local s = string.upper((string.gsub(v, "%s", "")))
	local signe, lettre = string.match(s, "^([%+%-]?)([XYZ])$")
	if lettre then
		local w = (lettre == "X" and Vector3.xAxis) or (lettre == "Y" and Vector3.yAxis) or Vector3.zAxis
		return signe == "-" and -w or w
	end
	local n = {}
	for morceau in string.gmatch((string.gsub(v, "[%[%]%(%){}]", " ")), "[^,;%s]+") do
		local x = tonumber(morceau)
		if x then table.insert(n, x) end
	end
	if #n == 3 then return Vector3.new(n[1], n[2], n[3]) end
	return nil
end

local function mouvementsPivot(mk)
	local res = {}
	local duree = tonumber(mk:GetAttribute("Duree")) or 4
	if duree < 0.05 then duree = 4 end
	local phase = tonumber(mk:GetAttribute("Phase")) or 0
	local vev = mk:GetAttribute("VaEtVient")
	vev = vev == true or vev == 1 or vev == "true"
	local angle = tonumber(mk:GetAttribute("Angle")) or 0
	local axe = lireVecteur(mk:GetAttribute("Axe")) or Vector3.yAxis
	if axe.Magnitude < 1e-3 then axe = Vector3.yAxis end
	local typ = string.lower(tostring(mk:GetAttribute("Type") or ""))
	if math.abs(angle) > 0.01 then
		table.insert(res, { type = typ == "oscillation" and "oscillation" or "rotation", pivot = Vector3.zero, axe = axe.Unit, angle = angle,
			duree = duree, vaEtVient = vev, phase = phase, vitesse = angle / duree, deplacement = Vector3.zero })
	end
	local dep = lireVecteur(mk:GetAttribute("Deplacement"))
	if dep and dep.Magnitude > 1e-3 then
		table.insert(res, { type = "translation", pivot = Vector3.zero, axe = Vector3.yAxis, angle = 0, duree = duree, phase = phase,
			deplacement = dep })
	end
	return res
end

---------------------------------------------------------------------------
-- (v5) LES PIÈCES QUI VIVENT (docs/lobby_v5/INTERFACES.md §5) : ClientLobby/LobbyFontaine, LobbyPodium,
-- LobbyBoutique3D, LobbyNoel (et LobbyDome s'il existe). Chacun : M.demarrer(lobby, outils) une fois le lobby là,
-- M.arreter() quand il s'en va ; tout dans un pcall (une pièce qui plante ne casse ni les autres ni le lobby). Chaque
-- module coupe lui-même ce qui coûte quand le joueur est en match (attribut EnArene). Ses pièces Anim_<Piece>_* (et
-- les noms de sa liste PIECES_ANIMEES, s'il en a une) ne sont plus animées par Monde.
---------------------------------------------------------------------------
animeeParModule = function(nom)
	if animeesParModules[nom] then return true end
	for cle in pairs(animeesParModules) do
		if string.sub(cle, -1) == "_" and string.sub(nom, 1, #cle) == cle then return true end
	end
	return false
end

local function arreterPieces()
	for _, p in ipairs(piecesModules) do
		if type(p.mod.arreter) == "function" then
			local ok, err = pcall(p.mod.arreter)
			if not ok then warn("[LOBBY] pièce " .. p.nom .. " (arrêt) : " .. tostring(err)) end
		end
	end
	piecesModules = {}
	animeesParModules = {}
end

local function demarrerPieces(lobby)
	arreterPieces()
	-- (BOUTIQUE 3D) ouvrir = de quoi ouvrir un menu (clic sur l'écran de la boutique 3D -> la boutique, au bon onglet)
	local outils = { Style = S, Etat = Et, C = C, ouvrir = ctx and ctx.ouvrir or nil }
	for _, def in ipairs(PIECES) do
		local ms = script.Parent and script.Parent:FindFirstChild(def.module)
		if ms and ms:IsA("ModuleScript") then
			local okR, mod = pcall(require, ms)
			if okR and type(mod) == "table" and type(mod.demarrer) == "function" then
				local okD, err = pcall(mod.demarrer, lobby, outils)
				if okD then
					table.insert(piecesModules, { nom = def.module, mod = mod })
					animeesParModules["Anim_" .. def.piece .. "_"] = true
					if type(mod.PIECES_ANIMEES) == "table" then
						for _, n in ipairs(mod.PIECES_ANIMEES) do
							if type(n) == "string" then animeesParModules[n] = true end
						end
					end
				else
					warn("[LOBBY] pièce " .. def.module .. " (démarrage) : " .. tostring(err))
					if type(mod.arreter) == "function" then pcall(mod.arreter) end
				end
			else
				warn("[LOBBY] pièce " .. def.module .. " : " .. tostring(okR and "pas de M.demarrer" or mod))
			end
		end
	end
end

local function installerAnimsLobby(lobby, marqueurs)
	-- les pièces reprennent leur pose d'origine (l'animation les reposera)
	for _, a in ipairs(animsLobby) do
		if a.inst.Parent then
			if a.estPart then a.inst.CFrame = a.cf0 else a.inst:PivotTo(a.cf0) end
		end
	end
	animsLobby = {}
	if not ANIMS_LOBBY then return end
	local pieces = {}
	for _, d in ipairs(lobby:GetDescendants()) do
		if string.sub(d.Name, 1, 5) == "Anim_" and (d:IsA("BasePart") or d:IsA("Model")) and not d:IsDescendantOf(marqueurs)
			and not (d.Parent and string.sub(d.Parent.Name, 1, 5) == "Anim_") -- (dans un Model Anim_ : c'est lui qui bouge)
			and not animeeParModule(d.Name) then -- (v5) une pièce qui vit par son module : c'est lui qui l'anime
			pieces[d.Name] = pieces[d.Name] or {}
			table.insert(pieces[d.Name], d)
		end
	end
	for _, mk in ipairs(marqueurs:GetChildren()) do
		local suite = string.match(mk.Name, "^Marqueur_Pivot_(.+)$")
		if mk:IsA("BasePart") and suite and string.sub(suite, 1, 5) ~= "Lame_" then
			local nom = mk:GetAttribute("Piece")
			if type(nom) ~= "string" or nom == "" then nom = "Anim_" .. suite end
			local mouvements = mouvementsPivot(mk)
			if #mouvements > 0 then
				for _, inst in ipairs(pieces[nom] or {}) do
					local estPart = inst:IsA("BasePart")
					local cf0 = poseOrigine[inst]
					if not cf0 then
						cf0 = estPart and inst.CFrame or inst:GetPivot()
						poseOrigine[inst] = cf0
					end
					table.insert(animsLobby, { inst = inst, estPart = estPart, P0 = mk.CFrame, rel = mk.CFrame:ToObjectSpace(cf0), cf0 = cf0,
						mouvements = mouvements, pos = cf0.Position })
				end
			end
		end
	end
end

-- au plus 30 fois par seconde : seulement les pièces près de la caméra et devant elle
local tAnims = 0
local function animerLobby(t)
	if #animsLobby == 0 or t - tAnims < 1 / IMAGES_ANIMS then return end
	tAnims = t
	local cam = workspace.CurrentCamera
	if not cam then return end
	local cp, cl = cam.CFrame.Position, cam.CFrame.LookVector
	for _, a in ipairs(animsLobby) do
		local d = a.pos - cp
		local dist = d.Magnitude
		if dist < DISTANCE_ANIMS and (dist < 14 or cl:Dot(d / dist) > 0.2) and a.inst.Parent then
			local r = CFrame.identity
			for _, mv in ipairs(a.mouvements) do r = r * poseMouvement(mv, t) end
			local cf = a.P0 * r * a.rel
			if a.estPart then a.inst.CFrame = cf else a.inst:PivotTo(cf) end
		end
	end
end

-- (v4) la vague sur les caisses : un petit saut chacune son tour, dans l'ordre où elles sont rangées (de gauche
-- à droite, vues de la place)
local centreLobby = Vector3.zero
local function lancerVague(t)
	local liste = {}
	local somme = Vector3.zero
	for _, e in ipairs(tournants) do
		if e.caisse and e.fx and e.racine and e.racine.Parent then
			table.insert(liste, e)
			somme += e.base.Position
		end
	end
	if #liste == 0 then return end
	local milieu = somme / #liste - centreLobby
	local a0 = math.atan2(milieu.X, milieu.Z)
	local function angle(e)
		local d = e.base.Position - centreLobby
		return (math.atan2(d.X, d.Z) - a0 + math.pi) % (2 * math.pi) - math.pi
	end
	table.sort(liste, function(a, b) return angle(a) < angle(b) end)
	for i, e in ipairs(liste) do
		e.fx.vague = t + (i - 1) * 0.18
		e.fx.vagueVue = false
	end
end

---------------------------------------------------------------------------
-- INSTALLATION D'UN MARQUEUR
---------------------------------------------------------------------------
local function installer(part)
	if not part:IsA("BasePart") then return end
	local nom = part.Name
	nettoyer(nom)
	local ok, err = pcall(function()
		if string.sub(nom, 1, 13) == "Socle_Caisse_" then
			installerSocle(part)
		elseif string.match(nom, "^Deco_Caisse_%d+$") then
			installerDeco(part)
		elseif VITRINES[nom] then
			installerVitrine(part)
		elseif nom == "Presentoir_Collection" then
			installerCollection(part)
		elseif nom == "Socle_Wyrmfire" then
			installerWyrmfire(part, 0)
		elseif nom == "Tableau_Passe" then
			creerTableauPasse(part)
		elseif string.sub(nom, 1, 8) == "Tableau_" then
			local def = TABLEAUX[string.sub(nom, 9)]
			if def then creerTableau(part, def) end
		elseif nom == "Enseigne_Classe" then
			creerEnseigneClasse(part)
		elseif nom == "Ecran_Classe" then
			creerEcranClasse(part)
		elseif nom == "Ecran_Noel" then
			creerEcranNoel(part)
		elseif nom == "Ecran_Passe" then
			creerEcranPasse(part)
		end
	end)
	if not ok then warn("[LOBBY] monde (" .. nom .. ") : " .. tostring(err)) end
end

---------------------------------------------------------------------------
-- BOUCLES
---------------------------------------------------------------------------
-- une arme qui flotte et tourne (présentoirs, carrousel, Wyrmfire) ; (v4) elle salue celui qui s'approche
local function animerTournant(e, t, dt, hrpPos)
	local m = e.modele
	local col = e.collection
	if col and col.pop and col.modele == m then
		-- « pop » du carrousel : l'arme grandit avec un petit rebond
		local u = (t - col.pop) / 0.45
		if u >= 1 then
			col.pop = nil
			m:ScaleTo(ECHELLE_COLLECTION)
		else
			local b = math.max(0, u) - 1
			m:ScaleTo(ECHELLE_COLLECTION * (0.2 + 0.8 * (1 + 2.70158 * b * b * b + 1.70158 * b * b)))
		end
	end
	-- (v4) un joueur arrive tout près : un tour complet sur elle-même (doux) + des étincelles (ou des braises)
	local tourExtra = 0
	if e.salut then
		local proche = hrpPos ~= nil and (hrpPos - e.base.Position).Magnitude < DISTANCE_SALUT
		if e.estProche == nil then
			e.estProche = proche -- (1er tour : on note seulement ; un skin qui arrive dans le carrousel ne salue pas)
		elseif proche and not e.estProche and t - (e.salutT or -10) > 3 then
			e.salutT = t
			pcall(function() e.salut:Emit(e.salutN or 8) end)
		end
		e.estProche = proche
		local u = (t - (e.salutT or -10)) / 0.9
		if u >= 0 and u < 1 then tourExtra = 2 * math.pi * (u * u * (3 - 2 * u)) end
	end
	e.angle = ((e.angle or 0) + dt * e.vitesse) % (2 * math.pi)
	local h = e.flotte and math.sin(t * 1.3 + (e.phase or 0)) * 0.25 or 0
	local cf = e.base * CFrame.new(0, h, 0) * CFrame.Angles(0, e.angle + tourExtra, 0)
	if e.inclinaison then cf = cf * e.inclinaison end
	m:PivotTo(cf)
	if #e.anims > 0 then animer(e, m:GetPivot(), t) end
end

local erreurTournant = false
local function chaqueImage(dt)
	local t = os.clock()
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	local hrpPos = hrp and hrp.Position or nil
	for _, e in ipairs(tournants) do
		if e.modele.Parent and (e.racine == nil or e.racine.Parent ~= nil) then
			-- (une caisse ou une arme en erreur ne bloque pas les autres)
			local ok, err
			if e.caisse then
				ok, err = pcall(animerCaisse, e, t, dt, hrpPos)
			else
				ok, err = pcall(animerTournant, e, t, dt, hrpPos)
			end
			if not ok and not erreurTournant then
				erreurTournant = true
				warn("[LOBBY] monde (" .. tostring(e.nom) .. ") : " .. tostring(err))
			end
		end
	end
	-- éclat de lumière du carrousel quand un skin apparaît
	local col = collection
	if col and col.flash then
		local u = (t - col.flash) / 0.6
		if u >= 1 then
			col.flash = nil
			col.lumiere.Brightness = 0.7
		else
			col.lumiere.Brightness = 0.7 + 2 * (1 - u)
		end
	end
	for _, b in pairs(tableaux) do defiler(b, dt, t) end
	for _, e in pairs(ecrans) do
		if e.animer then e.animer(t) end
	end
	-- (v4) la vague sur les caisses, les pièces animées du lobby
	if t >= prochaineVague then
		prochaineVague = t + VAGUE_S
		pcall(lancerVague, t)
	end
	local okA, errA = pcall(animerLobby, t)
	if not okA and not erreurTournant then
		erreurTournant = true
		warn("[LOBBY] monde (pièces animées) : " .. tostring(errA))
	end
end

local function chaqueSeconde()
	for _, e in pairs(ecrans) do
		if e.maj then e.maj() end
	end
	-- vitrine : l'arme équipée (réessaie si son modèle n'était pas encore là), le carrousel toutes les 3 s
	for _, v in pairs(vitrines) do pcall(majVitrine, v) end
	local col = collection
	if col then
		if not col.modele then
			col.sig = nil
			pcall(majCollection)
		elseif #col.liste >= 2 and os.clock() >= col.prochain then
			pcall(montrerCollection, col)
			col.prochain = os.clock() + CARROUSEL_S - 0.05
		end
	end
	local ouvert = classeOuvert()
	for _, b in pairs(tableaux) do
		if b.ferme then
			if ouvert ~= dernierOuvert then
				majTableau(b)
			elseif b.ferme.Visible then
				b.compte.Text = compte(resteClasse())
			end
		end
	end
	dernierOuvert = ouvert
end

local function demarrerBoucles()
	local erreurVue = false
	RunService.RenderStepped:Connect(function(dt)
		if not ctx.dansLobby() then return end
		local ok, err = pcall(chaqueImage, dt)
		if not ok and not erreurVue then
			erreurVue = true
			warn("[LOBBY] monde (image) : " .. tostring(err))
		end
	end)
	task.spawn(function()
		while true do
			if ctx.dansLobby() then
				local ok, err = pcall(chaqueSeconde)
				if not ok then warn("[LOBBY] monde (seconde) : " .. tostring(err)) end
			end
			task.wait(1)
		end
	end)
	-- les classements : un tableau à la fois, chacun au plus toutes les 60 s, seulement dans le lobby
	task.spawn(function()
		while true do
			task.wait(2)
			if ctx.dansLobby() then
				local liste = {}
				for _, b in pairs(tableaux) do table.insert(liste, b) end
				for _, b in ipairs(liste) do
					local ferme = b.def.type == "classe" and not classeOuvert()
					if not ferme and tableaux[b.part.Name] == b and os.clock() - b.t >= RAFRAICHIR then
						chargerTableau(b)
						task.wait(1)
					end
				end
			end
		end
	end)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
-- (2027-01-02, demande du user) pour le stand des bundles (Bundles.lua) : les mêmes armes que les présentoirs
M.outils = { modeleArme = modeleArme, copieArme = copieArme, orienterArme = orienterArme }

function M.init(contexte)
	ctx = contexte
	C, S, Et = ctx.C, ctx.S, ctx.Et
	-- (v5) le monde 3D garde SA DA (Montserrat / Builder Sans) : plus la police des menus (Style.POLICE = Fredoka)
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if not marqueurs then return end
		dossier = Instance.new("Folder")
		dossier.Name = "LobbyDecorClient"
		dossier.Parent = workspace
		dernierOuvert = classeOuvert()
		centreLobby = lobby:GetPivot().Position
		prochaineVague = os.clock() + 5
		for _, p in ipairs(marqueurs:GetChildren()) do installer(p) end
		-- (v5) les pièces qui vivent (modules), avant les Anim_* (leurs pièces ne sont pas animées en double)
		demarrerPieces(lobby)
		lobby.AncestryChanged:Connect(function()
			if not lobby:IsDescendantOf(workspace) then arreterPieces() end
		end)
		-- (v4) les pièces animées du lobby ; une pièce ou un pivot qui arrive plus tard (streaming) : on reprend tout, une fois
		local okA, errA = pcall(installerAnimsLobby, lobby, marqueurs)
		if not okA then warn("[LOBBY] monde (pièces animées) : " .. tostring(errA)) end
		local animsPrevu = false
		local function prevoirAnims(d)
			if animsPrevu then return end
			local n = d.Name
			if string.sub(n, 1, 5) ~= "Anim_" and string.sub(n, 1, 15) ~= "Marqueur_Pivot_" then return end
			animsPrevu = true
			task.delay(0.5, function()
				animsPrevu = false
				local ok, err = pcall(installerAnimsLobby, lobby, marqueurs)
				if not ok then warn("[LOBBY] monde (pièces animées) : " .. tostring(err)) end
			end)
		end
		lobby.DescendantAdded:Connect(prevoirAnims)
		-- marqueur arrivé plus tard (streaming) : installé à son arrivée
		marqueurs.ChildAdded:Connect(function(p)
			task.defer(installer, p)
		end)
		-- l'état change : la caisse de Noël apparaît / disparaît, la vitrine suit tes armes et tes skins, les écrans suivent
		Et.surChange(function()
			local actif = Et.noelActif()
			for _, e in ipairs(tournants) do
				if e.noel then
					local r = e.racine or e.modele
					r.Parent = actif and dossier or nil
				end
			end
			for _, v in pairs(vitrines) do pcall(majVitrine, v) end
			if collection then pcall(majCollection) end
			for _, e in pairs(ecrans) do
				if e.etat then pcall(e.etat) end
			end
			for _, b in pairs(tableaux) do pcall(majMoiTableau, b) end
		end)
		-- en match : les affichages du lobby s'éteignent, et les copies 3D (caisses, armes, lumières, particules)
		-- sortent du monde
		ctx.surMode(function(enLobby)
			for _, g in ipairs(joueur:WaitForChild("PlayerGui"):GetChildren()) do
				if g:IsA("SurfaceGui") and string.sub(g.Name, 1, 6) == "Monde_" then g.Enabled = enLobby == true end
			end
			if dossier then dossier.Parent = enLobby and workspace or nil end
		end)
		demarrerBoucles()
	end)
end

return M
