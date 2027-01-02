--[[
	SIX SHOTS — LOBBY : VITRINE D'ARMES « comme la collection de Valorant » (ModuleScript, enfant du LocalScript
	ClientLobby) — 2026-12-12, mission LOBBY v4, agent VITRINE. Contrat : docs/lobby_v4/CONTRAT_VITRINE.md ;
	compte rendu, plan de test et extraits Luau : docs/lobby_v4/vitrine/COMPTE_RENDU.md (+ NOTES.md).

	API (pour les autres menus) :
	  ctx.modules.Vitrine.ouvrir(id, { arme = "sheriff" | "couteau", retour = "<panneau à rouvrir en fermant>",
	                                   retourArgs = <arguments de ce panneau, facultatif> })  -> true si ouverte
	      id = id du catalogue C.OBJET (« Gaia », « RGX_Gold », « Hollyquill »...) ; le Classic = C.COUTEAU_CLASSIC avec
	      arme = "couteau". Jamais pour un lot de caisse (C.estLot). Refusée hors du lobby (EnArene) et pendant le vote.
	      Déjà ouverte : passe à cette arme.
	  ctx.modules.Vitrine.fermer()         ferme et rouvre le panneau « retour » (s'il y en a un)
	  ctx.modules.Vitrine.estOuverte()     -> true / false
	  ctx.modules.Vitrine.jouer(nom)       lance un aperçu sans cliquer (tests, captures) : "sortie", "inspection", "tir",
	      "recharge", "coup", "attente1", "attente2", "kill1".."kill5", "finisher", "finisher5"
	  (aussi dans ReplicatedStorage.ServiceVitrine.vitrine, pour les tests en Play côté Client)

	Ce que c'est :
	  - une petite SCÈNE PRIVÉE, locale au client, loin de tout (ORIGINE) : sol, murs sombres, fond dégradé à la couleur
	    de la rareté, lumières (clé, contre-jour couleur rareté) ; (2026-12-22, demande du user : plus de ronds ni de
	    grand nom en filigrane derrière l'arme) ;
	  - l'arme en GRAND, copie du modèle du match (ReplicatedStorage.ArenaModeles) dans le workspace : vraies matières
	    PBR, néons, particules ; on la fait tourner (glisser) et on zoome (molette / pincer) ; elle tourne seule au repos ;
	  - des boutons d'APERÇU qui jouent, AVEC LES SONS, exactement ce que le skin fait en match, en APPELANT le code du
	    match (aucune copie) via ReplicatedStorage.ServiceVitrine : la vue FPS d'ArenaJeu (construireVue, equiper,
	    inspecter, tirer, couteau, S.debutRecharge, GESTES, S.reactionTouche, S.coupeFinisher) et les finishers de
	    Finishers.client.lua (service.finishers.lancer), joués sur un MANNEQUIN (copie locale d'un R15) posé devant la
	    caméra ; jamais sur le perso du joueur ;
	  - les variantes RGX en PASTILLES, le nom, la rareté, comment l'avoir, GET IT (va au menu qui le donne), EQUIP.
	(2026-12-13, LOBBY v5, agent INVENTAIRE ; docs/lobby_v5/inventaire/COMPTE_RENDU.md) : COULEURS DE SKIN génériques
	(plus de « RGX_ » codé en dur) avec la règle de l'inventaire (ctx.modules.Inventaire : famille, couleur,
	acheterCouleur, couleurPastille) : une pastille par couleur du skin (aperçu sur l'arme, même sans la posséder) ;
	couleur pas à lui : prix « R$ 10 » + BUY (fenêtre d'achat Roblox), ou « GET <BASE> FIRST » s'il n'a pas le skin de
	base ; à lui (avec la base) : EQUIP. Mode testeur : le vrai parcours d'achat + un EQUIP à côté. On entre ici depuis
	l'inventaire par le bouton PREVIEW (et depuis les caisses, le passe, la boutique, le lobby, comme avant).
	Pendant un aperçu, ArenaJeu dessine la vue FPS comme en match (S.vitrine = { camCF }) ; à la fermeture (ou si une
	partie appelle le joueur, s'il meurt / réapparaît), tout revient comme avant : caméra, souris, contrôles, menus,
	champs de l'état d'ArenaJeu, objets de la scène.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

local C, S, Et, P, ctx
local service = nil -- ReplicatedStorage.ServiceVitrine (tableau partagé avec ArenaJeu et Finishers.client.lua)

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
-- (2026-12-16) scène privée locale placée au-dessus du perso (au lieu de -4200, 2600, -4200) : avec StreamingEnabled,
-- la physique client ne simule les corps non ancrés (FinisherRagdoll) que dans le rayon de simulation du joueur.
-- +115 studs au-dessus du perso = au-dessus du dôme du lobby (+80 studs), invisible du lobby et 100 % simulé en ragdoll.
local ORIGINE_SECOURS = Vector3.new(0, 520, -3000)
local ORIGINE = ORIGINE_SECOURS
local function origineProche()
	local perso = joueur.Character
	local hrp = perso and (perso:FindFirstChild("HumanoidRootPart") or perso.PrimaryPart)
	if hrp and hrp:IsA("BasePart") then
		local p = hrp.Position
		return Vector3.new(p.X, p.Y + 115, p.Z)
	end
	return ORIGINE_SECOURS
end
local OEIL = 4.55                                -- hauteur de l'oeil (comme en match : HumanoidRootPart + 1,55)
local DIST_TIR = 11                              -- mannequin des kills au Sheriff (> 9 studs : le flux du RGX part vers nous)
local DIST_COUTEAU = 5.2                         -- mannequin du couteau (la coupe du finisher est réglée pour ~5 studs)
local POS_ARME = Vector3.new(0, OEIL, -7)        -- centre de l'arme qui tourne (par rapport à ORIGINE)
local FOV_PLATEAU = 32
local RETOUR_PLATEAU = 0.9                       -- s sans animation avant de revenir à l'arme qui tourne
local ATTENTE_CIBLE = 0.45                       -- le mannequin apparaît, on le voit un instant, puis le coup part
local ANIM_REPOS_MANNEQUIN = "rbxassetid://507766666" -- attente R15 de Roblox (déjà utilisée par ArenaMenu)
-- module de chaque finisher qui a une version spéciale (seuil SERIE_SPECIAL lu dans le module, comme le match)
local MODULE_SPECIAL = { Hollyquill = "FinisherHollyquill", CouteauHollyquill = "FinisherHollyquill", Wyrmfire = "FinisherWyrmfire", Requiem = "FinisherRequiem" }
-- champs de l'état d'ArenaJeu (S) que la vitrine touche : sauvés à l'ouverture, rendus à la fermeture
local CLES_ETAT = {
	"outil", "balles", "dernierTir", "tirReel", "dernierCouteau", "rechargeDebut", "rechargeDepart", "ballesAffichees", "douillesEjectees",
	"ejecterMaintenant", "coupDebut", "coupDepart", "coupStable", "coupGel", "coupVariation", "coteCoup", "numCoup", "coupTest",
	"coupSons", "coupActuel", "coupDecalY", "inspectDebut", "inspectEtapes", "geste", "serieKills", "serieKillsRGX", "killPunch",
	"killCote", "recul", "secousse", "bloom", "yaw", "pitch", "recup", "sprint", "sprintMobile", "sprintBloque", "boostCouteau",
	"vise", "viseMaintenu", "viseMobile", "mort", "vitesseH", "strafe", "avance", "sprintAlpha", "glisseAlpha", "adsAlpha",
	"enAirAlpha", "atterrissage", "atterrissageForce", "atterrissageImpulsion", "decollage", "decollageImpulsion", "auSol",
	"dernierSol", "fovBase", "swayX", "swayY", "swayVX", "swayVY", "vitSouris", "bobT", "dernierInput", "prochaineAttente",
	"toucheDelta", "murAlpha", "cameraGeste", "glisse", "vol", "padFin",
}
local RIEN = {} -- marque d'un champ qui valait nil

local BLANC = Color3.new(1, 1, 1)
local NOIR = Color3.new(0, 0, 0)
local VERT = Color3.fromRGB(110, 215, 45)
local OR = Color3.fromRGB(255, 196, 40)
local GRIS = Color3.fromRGB(176, 186, 210)

---------------------------------------------------------------------------
-- ÉTAT
---------------------------------------------------------------------------
local V = {
	ouvert = false, arme = "sheriff", id = nil, retour = nil, retourArgs = nil,
	mode = "plateau",      -- "plateau" (l'arme qui tourne) | "fps" (aperçu en vue FPS, dessinée par ArenaJeu)
	jeton = 0,             -- change à chaque action : une étape en attente d'une action remplacée ne fait plus rien
	attenteJusqua = 0,     -- une étape d'aperçu est prévue jusqu'à cet instant (le retour au plateau attend)
	libreDepuis = nil, apercu = nil, enRoute = {},
	scene = nil, plateau = nil, plaque = nil, lumiereCible = nil, peinture = {},
	p3 = nil,              -- l'arme qui tourne : { modele, parts, rels, cfs, L, H, inc, ecran }
	cam = { yaw = 0.5, pitch = 0, zoom = 1, yawA = 0, pitchA = 0, zoomA = 1, inactif = 0 },
	camPlateau = nil,
	mannequin = nil, mannequinMort = false, animMannequin = nil,
	outils = {},           -- outils factices (Tool jamais mis dans le jeu) : [genre .. id]
	sauve = nil, sauveCam = nil, guiLobbyAvant = nil, controles = nil,
	conns = {},            -- connexions de la vitrine ouverte (coupées à la fermeture)
	glisseSouris = nil, touches = {}, nbTouches = 0, pincement = nil,
	ui = {},
}

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function jeu()
	local j = service and service.jeu
	if type(j) == "table" and type(j.S) == "table" and j.construireVue and j.equiper then return j end
	return nil
end

local function fins()
	local f = service and service.finishers
	if type(f) == "table" and type(f.lancer) == "function" then return f end
	return nil
end

local function genreModele(arme) return arme == "couteau" and "Knife" or "Sheriff" end

local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins")) -- (2026-12-23) couleurs à 10 Robux
local Pret = require(ReplicatedStorage:WaitForChild("PretChargement")) -- (2026-12-23, textures_v7) textures d'avance
local function modeleArme(genre, id)
	return Couleurs.modele(genre, tostring(id))
end

-- (2026-12-23) le couteau d'une couleur (Hollyquill) n'est pas un objet à part : on l'achète et on l'équipe par son Sheriff.
-- (2026-12-31) la couleur d'un couteau seul, elle, est bien un couteau
local function armeObjet(arme, id)
	local o = C.OBJET[id]
	if o and o.type == "couteau" then return "couteau" end
	return Couleurs.est(id) and "sheriff" or arme
end

local function estClassic(arme, id) return arme == "couteau" and id == C.COUTEAU_CLASSIC end

local function nomAffiche(arme, id)
	if arme == "couteau" then return C.nomCouteau(id) end
	local o = C.OBJET[id]
	return o and o.nom or tostring(id)
end

local function rareteDe(arme, id)
	if estClassic(arme, id) then return "COMMON" end
	local o = C.OBJET[id]
	return o and o.rarete or "COMMON"
end

local function equipe(arme)
	if arme == "couteau" then
		return type(Et.etat.eqK) == "string" and Et.etat.eqK or C.COUTEAU_CLASSIC
	end
	return type(Et.etat.eqS) == "string" and Et.etat.eqS or (ReplicatedStorage:GetAttribute("SkinDepart") or "Service")
end

local function possede(arme, id)
	if estClassic(arme, id) then return true end
	if Et.possede(id) then return true end
	if arme == "couteau" and type(Et.etat.couteaux) == "table" then
		for _, x in ipairs(Et.etat.couteaux) do
			if x == id then return true end
		end
	end
	return false
end

---------------------------------------------------------------------------
-- (LOBBY v5) COULEURS DE SKIN : la règle de l'inventaire (Inventaire.lua, M.famille / M.couleur / M.acheterCouleur /
-- M.couleurPastille / M.achatEnCours), une seule pour les deux ; secours simples si l'inventaire ne l'a pas
---------------------------------------------------------------------------
local function appelInventaire(nom, ...)
	local inv = ctx and ctx.modules.Inventaire
	local f = inv and inv[nom]
	if type(f) ~= "function" then return false, nil end
	return pcall(f, ...)
end

-- la famille d'un skin : { base, couleur1, ... } (installées) ; { id } s'il n'a pas de couleurs
local function famille(id)
	local ok, r = appelInventaire("famille", id, V.arme)
	if ok and type(r) == "table" and #r > 0 then return r end
	return { id }
end

-- nil (pas une couleur) ou { id, base, nomBase, produit, prix, aMoi, aBase, ok, peutAcheter } (possession réelle)
local function infoCouleur(id)
	local ok, r = appelInventaire("couleur", id)
	if ok and type(r) == "table" then return r end
	return nil
end

local function couleurPastille(id)
	local ok, r = appelInventaire("couleurPastille", id, V.arme)
	if ok and typeof(r) == "Color3" then return r end
	local m = modeleArme(genreModele(V.arme), id)
	local c = m and m:GetAttribute("AccentRGX")
	return typeof(c) == "Color3" and c or BLANC
end

local function achatEnCours()
	local ok, r = appelInventaire("achatEnCours")
	return ok and r == true
end

-- peut-il l'équiper ? (possédé — une couleur : il faut aussi le skin de base — ou mode testeur)
local function equipable(arme, id)
	if Et.etat.tout == true then return true end
	if not possede(arme, id) then return false end
	local coul = infoCouleur(id)
	return coul == nil or coul.ok == true
end

-- « où l'avoir » : le texte et le menu de l'inventaire (une seule règle pour les deux), sinon un secours simple
local function obtenir(arme, id)
	local inv = ctx.modules.Inventaire
	if inv and type(inv.commentObtenir) == "function" then
		local ok, t, aller = pcall(inv.commentObtenir, id, arme)
		if ok then return t or "", aller end
	end
	if estClassic(arme, id) then return "Everyone has it", nil end
	local o = C.OBJET[id]
	if not o then return "", nil end
	if o.source == "depart" then return "Everyone has it", nil end
	if o.source == "passe" then return "Battle Pass", { nom = "passe" } end
	if o.source == "quete" then return "Quests", { nom = "quetes", args = { onglet = "a" } } end
	if o.source == "caisse" then return "Crates", { nom = "caisses" } end
	if o.source == "noel" then return "Christmas Crate", { nom = "caisses", args = { caisse = "Noel" } } end
	if o.source == "offre" then return "Starter Pack (Shop)", { nom = "boutique", args = { onglet = "offres" } } end
	if o.source == "bientot" then return "Coming soon", nil end
	return "", nil
end

-- le finisher que le SERVEUR choisirait pour ce skin (même règle que lancerFinisher d'ArenaServer, côté tueur joueur)
local function nomFinisher(genre, id)
	local m = modeleArme(genre, id)
	if not m then return nil, nil end
	if genre == "Knife" then
		return require(ReplicatedStorage.Couteaux).nomFinisher(m), nil -- (2026-12-31) registre des couteaux
	end
	local nom = m:GetAttribute("Finisher")
	if type(nom) ~= "string" or nom == "" then
		nom = m:FindFirstChild("Wing_Left", true) and "Gaia" or (m:FindFirstChild("Reservoir_Verre_G", true) and "Eau") or "RGX"
	end
	local c = m:GetAttribute("AccentRGX")
	return nom, typeof(c) == "Color3" and c or nil
end

-- série à partir de laquelle ce finisher a sa version spéciale (lue dans son module), ou nil
local function serieSpeciale(nom)
	-- (2026-12-22) skins premium : leur module est rangé dans SkinsPremium
	local okP, premium = pcall(function() return require(ReplicatedStorage.SkinsPremium).finisher(nom) end)
	if okP and premium then return premium.SERIE_SPECIAL end
	local okC, couteau = pcall(function() return require(ReplicatedStorage.Couteaux).finisher(nom) end)
	if okC and couteau then return couteau.SERIE_SPECIAL end
	local nomModule = MODULE_SPECIAL[Couleurs.decoupe(nom) or ""]
	local m = nomModule and ReplicatedStorage:FindFirstChild(nomModule)
	if not m then return nil end
	local ok, mod = pcall(require, m)
	if ok and type(mod) == "table" and type(mod.SERIE_SPECIAL) == "number" then return mod.SERIE_SPECIAL end
	return nil
end

-- attentes que le match joue pour cette arme (mêmes noms que la boucle d'ArenaJeu), seulement celles qui existent
local function attentesDe(genre, id)
	local J = jeu()
	if not (J and type(J.GESTES) == "table") then return {} end
	local m = modeleArme(genre, id)
	local holly = m ~= nil and m:GetAttribute("Profil") == "Hollyquill"
	local wyrm = genre == "Sheriff" and m ~= nil and m:GetAttribute("Profil") == "Wyrmfire"
	local premium = genre == "Sheriff" and m ~= nil and J.animsSkins and J.animsSkins.premium and J.animsSkins.premium.anims(m:GetAttribute("Profil"))
	if premium then return table.clone(premium.ATTENTES) end
	local couteau = genre == "Knife" and m ~= nil and require(ReplicatedStorage.Couteaux).anims(m:GetAttribute("Profil"), id)
	if couteau then return table.clone(couteau.ATTENTES) end
	local requiem = genre == "Sheriff" and m ~= nil and m:GetAttribute("Profil") == "Requiem"
	local rare = genre == "Sheriff" and m ~= nil and m:GetAttribute("Profil") == "Rare"
	local epic = genre == "Sheriff" and m ~= nil and m:GetAttribute("Profil") == "Epic"
	local noms
	if genre == "Sheriff" then
		local nomAttEpic = epic and ((J.animsSkins and J.animsSkins.nomAttenteEpic and J.animsSkins.nomAttenteEpic(id)) or ("attenteEpic_" .. tostring(id))) or nil
		noms = (holly and { "attenteHollyEbroue", "attenteHollyBarillet" }) or (wyrm and { "attenteWyrmFume", "attenteWyrmCroc" })
			or (requiem and { "attenteRequiemAppel", "attenteRequiemLame" })
			or (epic and { nomAttEpic, "attenteSheriffBarillet" })
			or (rare and { "attenteRare", "attenteSheriffBarillet" }) or { "attenteSheriffTour", "attenteSheriffBarillet" }
	else
		noms = holly and { "attenteCouteauHolly" } or { "attenteCouteauLancer", "attenteCouteauRoule" }
	end
	local res = {}
	for _, n in ipairs(noms) do
		if J.GESTES[n] then table.insert(res, n) end
	end
	return res
end

local function couleursRarete(rarete)
	local r = C.RARETE[rarete or ""] or C.RARETES[1]
	if r.degrade then return r.degrade[1], r.degrade[2] or r.degrade[1], r.degrade[3] or r.degrade[1] end
	return r.couleur, r.couleur, r.couleur
end

local function tw(o, duree, props, style, sens)
	local t = TweenService:Create(o, TweenInfo.new(duree, style or Enum.EasingStyle.Quad, sens or Enum.EasingDirection.Out), props)
	t:Play()
	return t
end

local function tactile() return S.tactile() end

---------------------------------------------------------------------------
-- LA SCÈNE (privée, locale, loin de tout)
---------------------------------------------------------------------------
local function piece(parent, props)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in pairs(props) do p[k] = v end
	p.Parent = parent
	return p
end

local function surface(part, face, ppS)
	local sg = Instance.new("SurfaceGui")
	sg.Face = face
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = ppS
	sg.LightInfluence = 0
	sg.Brightness = 1
	sg.ClipsDescendants = true
	sg.Parent = part
	return sg
end

local function rond(f)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = f
	return f
end

local function lumiere(parent, pos, vise, classe, props)
	local p = piece(parent, { Name = "Lumiere", Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1, CFrame = CFrame.lookAt(pos, vise) })
	local l = Instance.new(classe)
	for k, v in pairs(props) do l[k] = v end
	l.Parent = p
	return l
end

local function construireScene()
	local o = ORIGINE
	local dossier = Instance.new("Folder")
	dossier.Name = "VitrineArmes"
	local W = o + POS_ARME
	-- sol : CanQuery (les finishers cherchent le sol par rayon) et CanCollide (le ragdoll tombe dessus)
	piece(dossier, { Name = "Sol", Size = Vector3.new(90, 2, 90), CFrame = CFrame.new(o + Vector3.new(0, -1, -10)),
		Color = Color3.fromRGB(34, 38, 66), CanCollide = true, CanQuery = true })
	piece(dossier, { Name = "Plafond", Size = Vector3.new(90, 2, 90), CFrame = CFrame.new(o + Vector3.new(0, 31, -10)), Color = Color3.fromRGB(18, 20, 38) })
	-- (le fond arrête les balles visuelles du tir : CanQuery, on voit l'impact au loin)
	local fond = piece(dossier, { Name = "Fond", Size = Vector3.new(90, 34, 2), CFrame = CFrame.lookAt(o + Vector3.new(0, 15, -38), o + Vector3.new(0, 15, 0)),
		Color = Color3.fromRGB(26, 30, 54), CanCollide = true, CanQuery = true })
	piece(dossier, { Name = "Dos", Size = Vector3.new(90, 34, 2), CFrame = CFrame.new(o + Vector3.new(0, 15, 20)), Color = Color3.fromRGB(26, 30, 54), CanCollide = true })
	piece(dossier, { Name = "MurG", Size = Vector3.new(2, 34, 90), CFrame = CFrame.new(o + Vector3.new(-30, 15, -10)), Color = Color3.fromRGB(28, 32, 58), CanCollide = true })
	piece(dossier, { Name = "MurD", Size = Vector3.new(2, 34, 90), CFrame = CFrame.new(o + Vector3.new(30, 15, -10)), Color = Color3.fromRGB(28, 32, 58), CanCollide = true })
	-- fond : dégradé vertical (couleur de la rareté en haut -> encre en bas), éclairé par lui-même
	local sgFond = surface(fond, Enum.NormalId.Front, 8)
	local degrade = S.cadre(sgFond, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = BLANC })
	local gFond = Instance.new("UIGradient")
	gFond.Rotation = 90
	gFond.Parent = degrade
	V.peinture.fond = gFond
	-- ronds au sol sous le mannequin (vue FPS)
	local plaque = piece(dossier, { Name = "Plaque", Size = Vector3.new(8, 0.05, 8), Transparency = 1, CFrame = CFrame.new(o + Vector3.new(0, 0.03, -DIST_TIR)) })
	local sgPlaque = surface(plaque, Enum.NormalId.Top, 40)
	local anneaux = {}
	for i, k in ipairs({ { 300, 0.35, 0.92 }, { 220, 0.5, 1 }, { 120, 0.7, 1 } }) do
		local a = rond(S.cadre(sgPlaque, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(k[1], k[1]),
			BackgroundTransparency = k[3], ZIndex = i }))
		local trait = Instance.new("UIStroke")
		trait.Thickness = 5
		trait.Transparency = k[2]
		trait.Parent = a
		table.insert(anneaux, { cadre = a, trait = trait })
	end
	sgPlaque.Enabled = false
	V.plaque = { part = plaque, sg = sgPlaque }
	V.peinture.anneaux = anneaux
	-- lumières : clé (haut gauche devant), contre-jour à la couleur de la rareté, douce lumière d'appoint sur la caméra
	-- (elle éclaire aussi les bras de la vue FPS), et une douche sur la place du mannequin
	lumiere(dossier, o + Vector3.new(-5, 12, -1), W, "SpotLight", { Brightness = 2.6, Range = 26, Angle = 62, Shadows = true, Face = Enum.NormalId.Front,
		Color = Color3.fromRGB(255, 244, 230) })
	V.peinture.contre = lumiere(dossier, W + Vector3.new(2.5, 2, -3.5), W, "PointLight", { Brightness = 3, Range = 10 })
	lumiere(dossier, o + Vector3.new(0, OEIL + 1, 2), W, "PointLight", { Brightness = 0.8, Range = 18, Color = Color3.fromRGB(190, 205, 255) })
	V.lumiereCible = lumiere(dossier, o + Vector3.new(0, 13, -DIST_TIR + 3), o + Vector3.new(0, 0, -DIST_TIR), "SpotLight",
		{ Brightness = 2.4, Range = 24, Angle = 55, Shadows = true, Face = Enum.NormalId.Front, Color = Color3.fromRGB(240, 244, 255) })
	-- l'arme qui tourne
	local plateau = Instance.new("Folder")
	plateau.Name = "Plateau"
	plateau.Parent = dossier
	V.plateau = plateau
	-- rangée sous ArenaCartes quand ce dossier existe : les finishers y cherchent le sol (rayons « Include »)
	dossier.Parent = workspace:FindFirstChild("ArenaCartes") or workspace
	V.scene = dossier
end

local function peindreScene()
	local rarete = rareteDe(V.arme, V.id)
	local c1, c2, c3 = couleursRarete(rarete)
	local pe = V.peinture
	if pe.fond then
		pe.fond.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, c1:Lerp(NOIR, 0.38)),
			ColorSequenceKeypoint.new(0.5, c2:Lerp(Color3.fromRGB(30, 34, 62), 0.72)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(22, 24, 44)),
		})
	end
	if pe.contre then pe.contre.Color = c2 end
	-- (2026-12-22) part de la lumière des lampes, réglée par skin. (2026-12-23) elles n'éclairent plus que la vue FPS (l'arme qui
	-- tourne a la lumière de l'inventaire) : sans réglage, un peu moins de la moitié, sinon les couleurs vives y brûlent aussi
	local okP, premium = pcall(function() return require(ReplicatedStorage.SkinsPremium) end)
	local force = okP and V.arme ~= "couteau" and premium.FICHES[Couleurs.base(V.id)] and premium.FICHES[Couleurs.base(V.id)].vitrine or 0.45
	force = Couleurs.vitrine(V.id, V.arme == "couteau") or force -- (2026-12-23) les couleurs à 10 Robux ont chacune la leur
	for _, p in ipairs(V.scene and V.scene:GetChildren() or {}) do
		local l = p.Name == "Lumiere" and p:FindFirstChildWhichIsA("Light")
		if l then
			local base = l:GetAttribute("Base") or l.Brightness
			l:SetAttribute("Base", base)
			l.Brightness = base * (l == V.lumiereCible and math.sqrt(force) or force)
		end
	end
	for i, a in ipairs(pe.anneaux or {}) do
		local c = (i == 1) and c1 or ((i == 2) and c2 or c3)
		a.trait.Color = c
		a.cadre.BackgroundColor3 = c
	end
end

---------------------------------------------------------------------------
-- L'ARME QUI TOURNE. (2026-12-23, le user : « l'aperçu brille beaucoup trop ») Elle est dessinée par la MÊME vue que celle de
-- l'inventaire (S.apercuArme : même lumière, mêmes textures) dans U.vue, plein écran, par-dessus la scène : couleurs et éclat
-- identiques pour tous les skins, sans réglage par skin. Avant, elle était posée dans la scène 3D : quatre lampes, le reflet du
-- ciel et le halo brûlaient les teintes claires. C'est la caméra de la vue qui tourne autour de l'arme (la lumière reste donc
-- accrochée à l'arme, comme dans l'inventaire).
---------------------------------------------------------------------------
local U = V.ui
local function viderPlateau()
	if U.vue then U.vue:ClearAllChildren() end
	V.p3 = nil
end

local function chargerPlateau()
	viderPlateau()
	local genre = genreModele(V.arme)
	local etat = U.vue and S.apercuArme(U.vue, genre, V.id)
	if not etat then return false end
	-- repère comme les aperçus du lobby : canon / lame à DROITE, dessus en HAUT, vu de profil
	local cf, taille = etat.modele:GetBoundingBox()
	etat.cam.FieldOfView = FOV_PLATEAU
	V.p3 = { cam = etat.cam, repere = CFrame.fromMatrix(cf.Position, cf.LookVector, cf.UpVector), L = math.max(taille.X, taille.Z, 0.5),
		H = math.max(taille.Y, 0.3), inc = (genre == "Knife") and 0.32 or 0.1 }
	-- arrivée : l'arme pivote jusqu'à sa place
	V.cam.yawA = V.cam.yaw - 1.4
	return true
end

local function majPlateau(dt, t)
	local p3 = V.p3
	local cam = V.cam
	if not cam.glisse and t - cam.inactif > 2.5 then cam.yaw += dt * 0.32 end
	local a = 1 - math.exp(-dt * 11)
	cam.yawA += (cam.yaw - cam.yawA) * a
	cam.pitchA += (cam.pitch - cam.pitchA) * a
	cam.zoomA += (cam.zoom - cam.zoomA) * (1 - math.exp(-dt * 9))
	local W = ORIGINE + POS_ARME
	local vs = workspace.CurrentCamera.ViewportSize
	local aspect = vs.X / math.max(1, vs.Y)
	local tanV = math.tan(math.rad(FOV_PLATEAU / 2))
	local tanH = tanV * aspect
	local L, H = p3 and p3.L or 2, p3 and p3.H or 1
	local d = math.max(L / (1.2 * tanH), H / (0.95 * tanV), 1.2) * cam.zoomA
	-- l'arme un peu à droite du centre (les boutons d'aperçu sont à gauche)
	local decal = 2 * ((aspect > 1.5) and 0.075 or 0.045) * d * tanH
	local posCam = W + Vector3.new(-decal, 0, d)
	V.camPlateau = CFrame.new(posCam)
	if not p3 then return end
	local D = CFrame.new(W + Vector3.new(0, math.sin(t * 1.3) * 0.025 * H, 0)) * CFrame.Angles(cam.pitchA, 0, 0) * CFrame.Angles(0, cam.yawA, 0)
		* CFrame.Angles(0, 0, p3.inc)
	p3.cam.CFrame = p3.repere * D:Inverse() * V.camPlateau -- (la caméra vue depuis l'arme)
end

---------------------------------------------------------------------------
-- LE MANNEQUIN (copie locale d'un R15, jamais le perso du joueur)
---------------------------------------------------------------------------
local COULEURS_MANNEQUIN = { tete = Color3.fromRGB(205, 205, 210), torse = Color3.fromRGB(215, 70, 60), jambes = Color3.fromRGB(60, 60, 70) }

-- secours sans ReplicatedStorage.MannequinVitrine : copie du perso du joueur, dépouillée, aux couleurs du mannequin
local function copiePerso()
	local perso = joueur.Character
	if not perso then return nil end
	local avant = perso.Archivable
	perso.Archivable = true
	local ok, c = pcall(function() return perso:Clone() end)
	perso.Archivable = avant
	if not ok or not c then return nil end
	for _, d in ipairs(c:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("Tool") or d:IsA("ForceField") or d:IsA("Accessory") or d:IsA("Clothing")
			or d:IsA("ShirtGraphic") or d:IsA("BodyColors") or d:IsA("Constraint") or d:IsA("BodyMover") or d:IsA("VectorForce")
			or d:IsA("BillboardGui") then
			d:Destroy()
		end
	end
	for _, d in ipairs(c:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" then
			local n = d.Name
			if string.find(n, "Torso", 1, true) then
				d.Color = COULEURS_MANNEQUIN.torse
			elseif string.find(n, "Leg", 1, true) or string.find(n, "Foot", 1, true) then
				d.Color = COULEURS_MANNEQUIN.jambes
			else
				d.Color = COULEURS_MANNEQUIN.tete
			end
		end
	end
	return c
end

local function retirerMannequin()
	local m = V.mannequin
	V.mannequin = nil
	V.mannequinMort = false
	if V.animMannequin then
		pcall(function() V.animMannequin:Stop(0) end)
		V.animMannequin = nil
	end
	if m then
		local F = fins()
		if F and F.arreter then pcall(F.arreter, m) end
		m:Destroy()
	end
	if V.plaque then V.plaque.sg.Enabled = false end
end

local function nouveauMannequin(dist)
	retirerMannequin()
	local base = ReplicatedStorage:FindFirstChild("MannequinVitrine")
	local m = nil
	if base and base:IsA("Model") then
		local ok, c = pcall(function() return base:Clone() end)
		if ok then m = c end
	end
	m = m or copiePerso()
	if not m then return nil end
	m.Name = "MannequinVitrine"
	m.Archivable = true -- (le finisher Ragdoll fait tomber une COPIE du corps)
	local hum = m:FindFirstChildOfClass("Humanoid")
	local hrp = m:FindFirstChild("HumanoidRootPart")
	if not (hum and hrp) then
		m:Destroy()
		return nil
	end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	m.PrimaryPart = hrp
	-- vivant : la balle visuelle du tir le touche (giclée, comme sur un joueur) ; rien ne le pousse ; seul le
	-- HumanoidRootPart est ancré (les membres suivent par leurs Motor6D). Au kill : voir tuerMannequin
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = (d == hrp)
			d.CanCollide = false
			d.CanQuery = d ~= hrp
			d.CanTouch = false
			pcall(function() d.CollisionGroup = "Default" end)
		end
	end
	local y = ORIGINE.Y + hum.HipHeight + hrp.Size.Y / 2
	local pos = ORIGINE + Vector3.new(0, 0, -dist)
	m:PivotTo(CFrame.lookAt(Vector3.new(pos.X, y, pos.Z), Vector3.new(ORIGINE.X, y, ORIGINE.Z)))
	m.Parent = V.scene
	V.mannequin = m
	V.mannequinMort = false
	-- il respire (attente R15 de Roblox) jusqu'au coup
	pcall(function()
		local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator")
		animator.Parent = hum
		local a = Instance.new("Animation")
		a.AnimationId = ANIM_REPOS_MANNEQUIN
		local piste = animator:LoadAnimation(a)
		piste.Looped = true
		piste:Play(0)
		V.animMannequin = piste
	end)
	-- ronds au sol et douche de lumière sur sa place
	if V.plaque then
		V.plaque.part.CFrame = CFrame.new(ORIGINE + Vector3.new(0, 0.03, -dist))
		V.plaque.sg.Enabled = true
	end
	if V.lumiereCible and V.lumiereCible.Parent then
		V.lumiereCible.Parent.CFrame = CFrame.lookAt(ORIGINE + Vector3.new(0, 13, -dist + 3), ORIGINE + Vector3.new(0, 0, -dist))
	end
	return m
end

-- le kill : comme le serveur (lancerFinisher) avant le finisher, le corps est figé et devient « fantôme »
local function tuerMannequin(m)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			pcall(function() d.CollisionGroup = "ArenaFantome" end)
		end
	end
	if V.animMannequin then
		pcall(function() V.animMannequin:Stop(0) end)
		V.animMannequin = nil
	end
	V.mannequinMort = true
end

---------------------------------------------------------------------------
-- L'ÉTAT D'ARENAJEU (vue FPS du match) : sauvé à l'ouverture, rendu à la fermeture
---------------------------------------------------------------------------
local function sauverEtat(s)
	local t = {}
	for _, k in ipairs(CLES_ETAT) do
		local v = s[k]
		t[k] = (v == nil) and RIEN or v
	end
	V.sauve = t
end

local function rendreEtat(s)
	if not V.sauve then return end
	for k, v in pairs(V.sauve) do
		if v == RIEN then s[k] = nil else s[k] = v end
	end
	V.sauve = nil
end

local function camFPS()
	local dist = (V.arme == "couteau") and DIST_COUTEAU or DIST_TIR
	return CFrame.lookAt(ORIGINE + Vector3.new(0, OEIL, 0), ORIGINE + Vector3.new(0, 3.5, -dist))
end

-- position du tueur pour les finishers (comme le serveur : le HumanoidRootPart, 1,55 sous l'oeil)
local function posTueur() return ORIGINE + Vector3.new(0, OEIL - 1.55, 0) end

-- état « neutre » d'un joueur immobile, au sol, arme au repos (les champs sont rendus à la fermeture)
local function neutraliser(s, J)
	s.mort = false
	s.vise, s.viseMaintenu, s.viseMobile = false, false, false
	s.sprint, s.sprintMobile, s.glisse, s.vol, s.padFin, s.boostCouteau = false, false, nil, nil, nil, nil
	s.vitesseH, s.strafe, s.avance = 0, 0, 0
	s.sprintAlpha, s.glisseAlpha, s.adsAlpha, s.enAirAlpha, s.atterrissage = 0, 0, 0, 0, 0
	s.decollage, s.decollageImpulsion, s.atterrissageImpulsion = nil, nil, nil
	s.auSol = true
	s.yaw, s.pitch, s.recup, s.recul, s.bloom, s.secousse, s.killPunch = 0, 0, 0, 0, 0, 0, 0
	s.swayX, s.swayY, s.swayVX, s.swayVY, s.vitSouris = 0, 0, 0, 0, Vector2.zero
	s.toucheDelta = Vector2.zero
	s.murAlpha = 0
	-- pas d'attente automatique pendant la vitrine (elles se lancent avec leur bouton)
	s.dernierInput = os.clock()
	s.prochaineAttente = 1e9
	s.rechargeDebut, s.ballesAffichees, s.inspectDebut, s.inspectEtapes, s.geste = nil, nil, nil, nil, nil
	s.coupDebut, s.coupTest, s.coupGel, s.coupActuel, s.coupDepart = nil, nil, nil, nil, nil
	s.balles = J.CFG and J.CFG.balles or 6
	s.dernierTir, s.tirReel, s.dernierCouteau = 0, 0, 0
	s.fovBase = (J.REG and J.REG.fov) or 80
end

local function outilFactice(genre, id)
	local cle = genre .. ":" .. tostring(id)
	local o = V.outils[cle]
	if not o then
		o = Instance.new("Tool") -- jamais mis dans le jeu : seulement Name + attribut Skin, ce que lit construireVue
		o.Name = genre
		o:SetAttribute("Skin", id)
		V.outils[cle] = o
	end
	return o
end

-- (2026-12-23) vue FPS : annule le réglage de couleurs du lobby (exposition, contraste, saturation, teinte chaude) pour que l'arme
-- ait les mêmes couleurs que dans l'inventaire. Rendu dès qu'on sort de cette vue.
local function couleursNeutres(actif)
	if V.neutre then
		V.neutre:Destroy()
		V.neutre = nil
	end
	if not actif then return end
	local e = Instance.new("ColorCorrectionEffect")
	e.Name = "VitrineNeutre"
	e.TintColor = Color3.new(0.84, 0.86, 0.885)
	e.Saturation, e.Contrast = -0.1, -0.05
	e.Parent = game:GetService("Lighting")
	V.neutre = e
end

local majUIModeRef -- (l'interface qui suit le mode plateau / FPS : définie plus bas)

local function entrerFPS()
	local J = jeu()
	if not J or J.S.enArene then return false end
	if V.mode == "fps" then
		J.S.vitrine = J.S.vitrine or { camCF = camFPS() }
		J.S.vitrine.camCF = camFPS()
		return true
	end
	V.mode = "fps"
	neutraliser(J.S, J)
	J.S.vitrine = { camCF = camFPS() }
	V.plateau.Parent = nil
	if U.vue then U.vue.Visible = false end
	couleursNeutres(true)
	V.libreDepuis = nil
	if majUIModeRef then majUIModeRef() end
	return true
end

local function sortirFPS()
	if V.mode ~= "fps" then return end
	V.mode = "plateau"
	V.apercu = nil
	local J = jeu()
	if J then
		local s = J.S
		if s.vitrine then
			pcall(J.detruireVue, false)
			s.outil = nil
			s.geste, s.inspectDebut, s.inspectEtapes = nil, nil, nil
			s.rechargeDebut, s.ballesAffichees = nil, nil
			s.coupDebut, s.coupTest, s.coupGel, s.coupActuel, s.coupDepart = nil, nil, nil, nil, nil
			s.vitrine = nil
		end
	end
	retirerMannequin()
	if V.scene then V.plateau.Parent = V.scene end
	if U.vue then U.vue.Visible = true end
	couleursNeutres(false)
	if majUIModeRef then majUIModeRef() end
end

-- une animation (geste, inspection, recharge, coup, couteau en l'air) est en cours dans la vue FPS
local function animEnCours(s)
	return s.geste ~= nil or s.inspectDebut ~= nil or s.rechargeDebut ~= nil or s.coupDebut ~= nil or (s.vue ~= nil and s.vue.vol ~= nil)
end

-- la vue FPS de l'arme affichée, au repos (sans sa sortie) ; refaite si une autre animation tourne (interrompue)
local function assurerVue(refaireSiOccupee)
	local J = jeu()
	if not J or not entrerFPS() then return false end
	local s = J.S
	local genre = genreModele(V.arme)
	local outil = outilFactice(genre, V.id)
	local bonne = s.vue ~= nil and s.outil == outil and s.vue.type == genre
	if bonne and not (refaireSiOccupee and animEnCours(s)) then return true end
	pcall(J.detruireVue, false)
	s.geste, s.inspectDebut, s.inspectEtapes, s.coupDebut, s.coupActuel, s.coupDepart, s.coupGel = nil, nil, nil, nil, nil, nil, nil
	if s.rechargeDebut then
		s.rechargeDebut, s.ballesAffichees = nil, nil
		s.balles = J.CFG and J.CFG.balles or 6
	end
	s.outil = outil
	local ok = pcall(J.construireVue, outil)
	if not ok or not s.vue then return false end
	-- l'arme est déjà en main, au repos : pas de geste de sortie ni de son de sortie
	s.geste = nil
	s.vue.debut = os.clock() - 5
	return true
end

---------------------------------------------------------------------------
-- LES APERÇUS (chacun appelle le code du match)
---------------------------------------------------------------------------
local function prevoir(delai, j, f)
	V.attenteJusqua = math.max(V.attenteJusqua, os.clock() + delai)
	task.delay(delai, function()
		if V.jeton ~= j or not V.ouvert or V.mode ~= "fps" then return end
		local ok, err = pcall(f)
		if not ok then warn("[LOBBY] vitrine : " .. tostring(err)) end
	end)
end

-- fin de la recharge (le serveur la finit en match après CFG.recharge) : seulement si c'est encore CETTE recharge
local function finirRecharge(debut)
	local J = jeu()
	local duree = (J and J.CFG and J.CFG.recharge) or 2
	task.delay(duree, function()
		local J2 = jeu()
		if not J2 then return end
		local s = J2.S
		if s.vitrine and s.rechargeDebut == debut then
			s.rechargeDebut = nil
			s.ballesAffichees = nil
			s.balles = (J2.CFG and J2.CFG.balles) or 6
		end
	end)
end

local function impactSur(m)
	local torse = m:FindFirstChild("UpperTorso") or m:FindFirstChild("Torso") or m:FindFirstChild("HumanoidRootPart")
	if not torse then return m:GetPivot().Position end
	local vers = (posTueur() - torse.Position)
	return torse.Position + (vers.Magnitude > 0.01 and vers.Unit * 0.45 or Vector3.zero) + Vector3.new(0, 0.25, 0)
end

-- le kill confirmé (ce que fait le match quand le serveur répond) : corps figé, réaction du kill d'ArenaJeu (sons de
-- série, animation du skin, coup de caméra), écran du RGX, puis le finisher de ce skin avec la série n
local function killSheriff(J, m, n)
	if not (m and m.Parent) then return end
	local s = J.S
	tuerMannequin(m)
	if type(s.reactionTouche) == "function" then pcall(s.reactionTouche, false, true, nil, nil, "Sheriff") end
	-- RGX : l'écran compteur de l'arme en main fait son flash de kill (« overdrive » au 5e), comme quand le serveur
	-- compte le kill (attribut KillsArmes)
	local anims = J.animsSkins
	if s.vue and s.vue.estRGX and anims and anims.notifierKillStreak then
		local nv = (s.vue.killsAffiches or 0) + 1
		s.vue.killsAffiches = nv
		pcall(anims.notifierKillStreak, s.vue, nv, "kill", J.REG and J.REG.volEffets, s.serieKillsRGX)
	end
	local F = fins()
	local nom, couleur = nomFinisher("Sheriff", V.id)
	if F and nom then pcall(F.lancer, nom, m, impactSur(m), posTueur(), false, couleur, n, "Sheriff") end
end

-- kill au Sheriff de rang n (série) : le mannequin apparaît, le tir part, puis le kill et le finisher de ce rang
-- (version spéciale du finisher à partir de son seuil)
local function apercuKill(n, j)
	if not assurerVue(true) then return end
	local J = jeu()
	local delai = 0
	if not V.mannequin or V.mannequinMort or V.mannequinDist ~= DIST_TIR then
		if not nouveauMannequin(DIST_TIR) then return end
		V.mannequinDist = DIST_TIR
		delai = ATTENTE_CIBLE
	end
	local m = V.mannequin
	prevoir(delai, j, function()
		local s = J.S
		if not (m and m.Parent) then return end
		s.serieKills, s.serieKillsRGX = n - 1, n - 1
		if (s.balles or 0) <= 0 then s.balles = (J.CFG and J.CFG.balles) or 6 end
		s.dernierTir = 0
		s.geste, s.inspectDebut = nil, nil
		pcall(J.tirer)
		-- (la balle visuelle va à 2 500 studs/s : elle atteint le corps à l'image suivante, giclée comprise ; le kill
		-- part juste après, comme quand le serveur confirme le kill en match)
		prevoir(0.02, j, function() killSheriff(J, m, n) end)
	end)
end

-- finisher du couteau (série n) : le coup, la lame mord, le finisher, puis la coupe horizontale 0,30 s après (comme
-- en match quand le remote « Finisher » arrive)
local function apercuFinisherCouteau(n, j)
	if not assurerVue(true) then return end
	local J = jeu()
	if not nouveauMannequin(DIST_COUTEAU) then return end
	V.mannequinDist = DIST_COUTEAU
	local m = V.mannequin
	prevoir(ATTENTE_CIBLE, j, function()
		local s = J.S
		s.serieKills, s.serieKillsRGX = n - 1, n - 1
		s.dernierCouteau = 0
		pcall(J.couteau)
		prevoir(0.12, j, function()
			if not (m and m.Parent) then return end
			tuerMannequin(m)
			if type(s.reactionTouche) == "function" then pcall(s.reactionTouche, false, true, nil, nil, "Knife") end
			local F = fins()
			local nom = nomFinisher("Knife", V.id)
			if F and nom then pcall(F.lancer, nom, m, impactSur(m), posTueur(), false, nil, n, "Knife") end
			local recu = os.clock()
			prevoir(0.30, j, function()
				if type(s.coupeFinisher) == "function" then pcall(s.coupeFinisher, m, recu) end
			end)
		end)
	end)
end

local LANCEURS = {}

function LANCEURS.sortie()
	local J = jeu()
	if not entrerFPS() then return end
	local s = J.S
	retirerMannequin()
	pcall(J.detruireVue, false)
	s.outil = nil
	s.geste, s.inspectDebut, s.rechargeDebut, s.coupDebut = nil, nil, nil, nil
	s.balles = (J.CFG and J.CFG.balles) or 6
	pcall(J.equiper, outilFactice(genreModele(V.arme), V.id))
end

function LANCEURS.inspection()
	if not assurerVue(true) then return end
	retirerMannequin()
	pcall(jeu().inspecter)
end

function LANCEURS.tir()
	local J = jeu()
	local s = J and J.S
	-- (une rafale de clics ne refait pas la vue : la cadence du match décide)
	if not assurerVue(s ~= nil and (s.geste ~= nil or s.inspectDebut ~= nil or s.rechargeDebut ~= nil)) then return end
	if V.mannequin and V.mannequinMort then retirerMannequin() end
	s = jeu().S
	if (s.balles or 0) <= 0 then
		-- barillet vide : comme en match, il recharge
		LANCEURS.recharge()
		return
	end
	pcall(jeu().tirer)
end

function LANCEURS.recharge()
	if not assurerVue(true) then return end
	local J = jeu()
	local s = J.S
	if s.rechargeDebut or type(s.debutRecharge) ~= "function" then return end
	retirerMannequin()
	s.balles = 0 -- barillet vide : la recharge complète (6 douilles)
	pcall(s.debutRecharge)
	if s.rechargeDebut then finirRecharge(s.rechargeDebut) end
end

function LANCEURS.coup()
	local J = jeu()
	local s = J and J.S
	-- (des clics rapides enchaînent les coups 1, 2, 1... comme en match)
	if not assurerVue(s ~= nil and (s.geste ~= nil or s.inspectDebut ~= nil)) then return end
	if V.mannequin and V.mannequinMort then retirerMannequin() end
	pcall(jeu().couteau)
end

local function lancerAttente(i)
	if not assurerVue(true) then return end
	retirerMannequin()
	local liste = attentesDe(genreModele(V.arme), V.id)
	local nom = liste[i]
	local J = jeu()
	if nom and J.jouerGeste then pcall(J.jouerGeste, nom) end
end
function LANCEURS.attente1() lancerAttente(1) end
function LANCEURS.attente2() lancerAttente(2) end

local function lancerFinisher(special)
	local genre = genreModele(V.arme)
	local nom = nomFinisher(genre, V.id)
	local seuil = special and serieSpeciale(nom) or 1
	if special and not seuil then return end
	if genre == "Knife" then
		apercuFinisherCouteau(seuil, V.jeton)
	else
		apercuKill(seuil, V.jeton)
	end
end
function LANCEURS.finisher() lancerFinisher(false) end
function LANCEURS.finisher5() lancerFinisher(true) end
for n = 1, 5 do
	LANCEURS["kill" .. n] = function() apercuKill(n, V.jeton) end
end

---------------------------------------------------------------------------
-- INTERFACE
---------------------------------------------------------------------------
local LIBELLES = {
	sortie = "PULL OUT", inspection = "INSPECT", tir = "SHOOT", recharge = "RELOAD", coup = "STRIKE",
	attente1 = "IDLE", attente2 = "IDLE 2", finisher = "FINISHER", finisher5 = "FINISHER 5+",
}

local function hBouton() return tactile() and 60 or 46 end
local function largeurColonne() return tactile() and 330 or 336 end

local function texte(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = S.POLICE
	if ep ~= 0 then S.contourTexte(t, ep or 1.5, S.ENCRE, 0) end
	return t
end

local function tailleMax(t, max, min)
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = min or 8
	c.Parent = t
	return t
end

-- fondu au noir très court (le passage plateau <-> vue FPS, comme une coupe de montage)
local function fondu(action)
	local f = U.fondu
	if not f then
		action()
		return
	end
	tw(f, 0.08, { BackgroundTransparency = 0 })
	task.delay(0.085, function()
		if not V.ouvert then return end
		local ok, err = pcall(action)
		if not ok then warn("[LOBBY] vitrine : " .. tostring(err)) end
		tw(f, 0.18, { BackgroundTransparency = 1 })
	end)
end

local function marquerBouton(nom)
	for cle, b in pairs(U.boutonsApercu or {}) do
		local cadre = b:FindFirstChild("Joue")
		if cadre then cadre.Visible = (cle == nom) end
	end
end

-- lance un aperçu (bouton ou test) ; renvoie true s'il est parti
function M.jouer(nom)
	if not V.ouvert or type(nom) ~= "string" then return false end
	local f = LANCEURS[nom]
	if not f or not jeu() then return false end
	V.jeton += 1
	local j = V.jeton
	V.apercu = nom
	V.debutAction = os.clock()
	marquerBouton(nom)
	if U.enCours then
		local num = string.match(nom, "^kill(%d)$")
		U.enCoursTexte.Text = num and "KILL STREAK" or (LIBELLES[nom] or "")
		U.enCoursNum.Text = num or ""
		U.enCoursNum.Visible = num ~= nil
	end
	local function lancer()
		if V.jeton ~= j or not V.ouvert then return end
		f()
		if majUIModeRef then majUIModeRef() end
	end
	if V.mode == "fps" then lancer() else fondu(lancer) end
	return true
end

local function boutonApercu(parent, nom, texteB, sorte, ordre, taille)
	local fabrique = S["bouton" .. sorte] or S.boutonBleu
	local b = fabrique(parent, texteB, { Name = "Apercu_" .. nom, LayoutOrder = ordre, TextSize = taille or (tactile() and 20 or 19),
		Size = UDim2.fromOffset(150, hBouton()) })
	b.TextScaled = true
	tailleMax(b, taille or (tactile() and 20 or 19), 9)
	S.marge(b, 0, 6, 0, 6)
	-- cadre blanc autour du bouton de l'aperçu qui se joue (un 2e UIStroke sur le bouton entrerait en conflit avec son bord)
	local joue = S.cadre(b, { Name = "Joue", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 18, 1, 8),
		BackgroundTransparency = 1, Visible = false, ZIndex = (b.ZIndex or 1) + 1 })
	S.arrondi(joue, (S.RAYON and S.RAYON.bouton or 10) + 3)
	S.contour(joue, 3, BLANC, 0)
	b.Activated:Connect(function() M.jouer(nom) end)
	U.boutonsApercu[nom] = b
	return b
end

-- la colonne des aperçus, refaite à chaque arme
local function construireApercus()
	local col = U.colonne
	for _, ch in ipairs(col:GetChildren()) do
		if not ch:IsA("UIListLayout") then ch:Destroy() end
	end
	U.boutonsApercu = {}
	local w = largeurColonne()
	local hB = hBouton()
	local J = jeu()
	local genre = genreModele(V.arme)
	texte(col, { Name = "Titre", LayoutOrder = 1, Size = UDim2.fromOffset(w, 22), Text = "PREVIEW", TextSize = 18, TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Left }, 1.5)
	if not J then
		local t = texte(col, { LayoutOrder = 2, Size = UDim2.fromOffset(w, 40), Text = "PREVIEWS UNAVAILABLE", TextSize = 16, TextColor3 = GRIS,
			TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left }, 1)
		t.TextYAlignment = Enum.TextYAlignment.Top
		return
	end
	local grille = S.cadre(col, { Name = "Grille", LayoutOrder = 2, BackgroundTransparency = 1, Size = UDim2.fromOffset(w, 0), AutomaticSize = Enum.AutomaticSize.Y })
	local gl = S.grille(grille, UDim2.fromOffset(math.floor((w - 8) / 2), hB), UDim2.fromOffset(8, 8))
	gl.HorizontalAlignment = Enum.HorizontalAlignment.Left
	local ordre = 0
	local function ajouter(nom, sorte)
		ordre += 1
		boutonApercu(grille, nom, LIBELLES[nom], sorte or "Bleu", ordre)
	end
	ajouter("sortie")
	ajouter("inspection")
	if genre == "Sheriff" then
		ajouter("tir")
		ajouter("recharge")
	else
		ajouter("coup")
	end
	local attentes = attentesDe(genre, V.id)
	for i = 1, math.min(2, #attentes) do ajouter("attente" .. i) end
	local F = fins()
	local nomF = nomFinisher(genre, V.id)
	if F and nomF then
		ajouter("finisher", "Or")
		if serieSpeciale(nomF) then ajouter("finisher5", "Or") end
	end
	-- série de kills (Sheriff) : 1 à 5, chacune avec son son de série, l'animation du skin et le finisher de ce rang
	if genre == "Sheriff" and type(J.S.reactionTouche) == "function" then
		texte(col, { Name = "TitreSerie", LayoutOrder = 3, Size = UDim2.fromOffset(w, 22), Text = "KILL STREAK", TextSize = 18, TextColor3 = OR,
			TextXAlignment = Enum.TextXAlignment.Left }, 1.5)
		local rang = S.cadre(col, { Name = "Serie", LayoutOrder = 4, BackgroundTransparency = 1, Size = UDim2.fromOffset(w, hB) })
		local l = S.liste(rang, 8, true)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		local wB = math.floor((w - 4 * 8) / 5)
		for n = 1, 5 do
			local b = boutonApercu(rang, "kill" .. n, tostring(n), "Gris", n, tactile() and 24 or 22)
			b.Size = UDim2.fromOffset(wB, hB)
		end
	end
end

-- (LOBBY v5) une pastille par couleur du skin montré (la famille de l'inventaire ; celles dont le modèle existe) :
-- pleine = à lui, voilée + cadenas = pas à lui (l'aperçu marche quand même), contour blanc = celle montrée, point vert
-- = l'équipée. Cliquer = voir cette couleur sur l'arme. Les boutons ne sont refaits que si la famille change ; sinon
-- mis à jour sur place (une pastille détruite pendant son propre clic laisse le clic traverser vers ce qu'il y a dessous)
local function majPastilles()
	local liste = {}
	local genre = genreModele(V.arme)
	for _, id in ipairs(famille(V.id)) do
		if modeleArme(genre, id) then table.insert(liste, id) end
	end
	U.nbPastilles = #liste
	U.zonePastilles.Visible = #liste > 1
	local sig = (#liste > 1) and (V.arme .. ":" .. table.concat(liste, ",")) or ""
	if sig ~= U.sigPastilles then
		U.sigPastilles = sig
		U.boutonsPastilles = {}
		for _, ch in ipairs(U.pastilles:GetChildren()) do
			if ch:IsA("GuiObject") then ch:Destroy() end
		end
		local taille = tactile() and 60 or 44
		for i, id in ipairs(sig ~= "" and liste or {}) do
			local b = S.bouton(U.pastilles, { Name = "Variante_" .. id, LayoutOrder = i, Size = UDim2.fromOffset(taille, taille), Text = "", AutoButtonColor = false,
				BackgroundColor3 = S.ENCRE, BackgroundTransparency = 0.15 })
			rond(b)
			local trait = S.contour(b, 2, S.ENCRE, 0)
			local pastille = rond(S.cadre(b, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.72, 0.72),
				BackgroundColor3 = couleurPastille(id) }))
			local g = Instance.new("UIGradient")
			g.Rotation = 90
			g.Color = ColorSequence.new(BLANC, Color3.fromRGB(170, 170, 170))
			g.Parent = pastille
			local ech = Instance.new("UIScale")
			ech.Parent = b
			local cadenas = S.dessin(b, "cadenas", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, 4, 1, 4), Size = UDim2.fromOffset(taille * 0.42, taille * 0.42),
				ZIndex = 4, Visible = false })
			local pt = rond(S.cadre(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 0), Size = UDim2.fromOffset(14, 14),
				BackgroundColor3 = VERT, ZIndex = 4, Visible = false }))
			S.contour(pt, 1.5, S.ENCRE, 0)
			U.boutonsPastilles[id] = { trait = trait, interieur = pastille, echelle = ech, cadenas = cadenas, point = pt }
			b.Activated:Connect(function()
				if id ~= V.id then M.ouvrir(id, { arme = V.arme }) end
			end)
		end
	end
	if sig == "" then return end
	-- état de chaque pastille (sur place)
	local eqS = equipe("sheriff")
	for id, e in pairs(U.boutonsPastilles) do
		local choisi = id == V.id
		local eq = equipe(armeObjet(V.arme, id))
		if V.arme == "couteau" and Couleurs.est(eqS) and Couleurs.base(eqS) == id then eq = nil end -- (son couteau porte la couleur du Sheriff)
		local aLui = possede(armeObjet(V.arme, id), id)
		e.trait.Thickness = choisi and 3 or 2
		e.trait.Color = choisi and BLANC or S.ENCRE
		e.echelle.Scale = choisi and 1.12 or 1
		e.interieur.BackgroundTransparency = aLui and 0 or 0.45
		e.cadenas.Visible = not aLui
		e.point.Visible = aLui and id == eq
	end
	local o = C.OBJET[V.id]
	U.nomVariante.Text = o and string.upper(o.nom) or ""
end

local function majAction()
	local arme, id = armeObjet(V.arme, V.id), V.id
	local estEq = equipe(arme) == id
	local peut = equipable(arme, id)
	local aMoi = possede(arme, id)
	local coul = infoCouleur(id) -- (LOBBY v5) nil si ce n'est pas une couleur
	local comment, aller = obtenir(arme, id)
	local b = U.bAction
	S.desactiver(b, false)
	S.desactiver(U.bTesteur, false)
	local etat, couleurEtat, detail = "", GRIS, ""
	local mode, testeur = nil, false -- mode du bouton : "equiper" | "acheter" | "aller" | nil (rien)
	if estEq then
		etat, couleurEtat = "EQUIPPED", VERT
		b.BackgroundColor3 = S.THEME.grisBouton
		b.Text = "EQUIPPED"
		S.desactiver(b, true, "EQUIPPED")
	elseif coul and not coul.ok then
		-- (LOBBY v5) une couleur pas (vraiment) à lui : BUY  R$ 10 s'il a le skin de base, sinon GET <BASE> FIRST (là où
		-- on l'obtient). Mode testeur : ce vrai parcours reste visible, avec un EQUIP à côté (bTesteur)
		etat, couleurEtat, detail = coul.aMoi and "OWNED" or "HOW TO GET:", coul.aMoi and VERT or OR, comment
		if coul.aBase then
			mode = "acheter"
			b.BackgroundColor3 = S.THEME.vertHaut
			local txt = "BUY  R$ " .. tostring(coul.prix)
			if achatEnCours() then
				S.desactiver(b, true, "...")
			elseif not coul.peutAcheter then
				S.desactiver(b, true, txt)
			else
				b.Text = txt
			end
		else
			mode = "aller"
			b.BackgroundColor3 = S.THEME.bleu
			b.Text = "GET " .. string.upper(tostring(coul.nomBase)) .. " FIRST"
		end
		testeur = peut
	elseif peut then
		mode = "equiper"
		etat, couleurEtat = aMoi and "OWNED" or "TESTER MODE", aMoi and VERT or Color3.fromRGB(255, 132, 0)
		b.BackgroundColor3 = S.THEME.vertHaut
		local attente = V.enRoute[arme] == id -- (2026-12-23) CE skin est en train d'être équipé
		b.Text = attente and "..." or "EQUIP"
		if attente then S.desactiver(b, true, "...") end
	elseif aller then
		mode = "aller"
		etat, couleurEtat, detail = "HOW TO GET:", OR, comment
		b.BackgroundColor3 = S.THEME.bleu
		b.Text = "GET IT"
	else
		etat, couleurEtat, detail = "HOW TO GET:", OR, comment
		b.BackgroundColor3 = S.THEME.grisBouton
		S.desactiver(b, true, "LOCKED")
	end
	U.modeAction = mode
	-- (mode testeur, couleur pas à lui) EQUIP à gauche du bouton principal, qui rétrécit
	local hB = hBouton()
	U.bTesteur.Visible = testeur
	b.Size = UDim2.fromOffset(testeur and 200 or 240, hB + 4)
	if testeur then
		local attente = V.enRoute[arme] == id
		U.bTesteur.Text = attente and "..." or "EQUIP"
		if attente then S.desactiver(U.bTesteur, true, "...") end
	end
	-- exemplaire numéroté possédé (HOLLYQUILL : « WINTER 2026  #37 »)
	local base = Couleurs.base(id) -- (une couleur garde le numéro de son skin de base)
	local o = C.OBJET[base]
	if aMoi and o and o.limite and Et.exemplaire then
		local num = Et.exemplaire(base)
		if num and C.texteExemplaire then detail = C.texteExemplaire(num) end
	end
	U.etat.Text = etat
	U.etat.TextColor3 = couleurEtat
	U.detail.Text = detail
	U.detail.Visible = detail ~= ""
end

-- (LOBBY v5) prix d'une couleur qui n'est pas à lui (« R$ 10 »), à côté de sa rareté
local function majPrix()
	local coul = infoCouleur(V.id)
	local voir = coul ~= nil and not coul.aMoi
	U.prix.Visible = voir
	if coul and voir then U.prixTxt.Text = "R$ " .. tostring(coul.prix) end
end

local function majEntete()
	local arme, id = V.arme, V.id
	U.nom.Text = string.upper(nomAffiche(arme, id))
	if U.pastilleRarete then U.pastilleRarete:Destroy() end
	U.pastilleRarete = S.pastilleRarete(U.ligneRarete, rareteDe(arme, id), { LayoutOrder = 1, Size = UDim2.fromOffset(0, 24) })
	U.genre.Text = (arme == "couteau") and "KNIFE" or "SHERIFF"
	local comment = obtenir(armeObjet(arme, id), id)
	U.source.Text = comment or ""
	majPrix()
	-- bundle (Sheriff + couteau) : on passe de l'un à l'autre
	local o = C.OBJET[Couleurs.base(id)]
	local deux = o ~= nil and o.type == "sheriff" and (o.bundle == true or o.couteau == true)
		and modeleArme("Sheriff", id) ~= nil and modeleArme("Knife", id) ~= nil
	-- (2027-01-01, mission BUNDLES) bundle en deux objets : l'autre moitié, dans la même couleur si elle existe
	V.autre = (not estClassic(arme, id)) and C.paireDe(id, Et.installe) or nil
	if V.autre and not (Et.installe(V.autre) and modeleArme(arme == "couteau" and "Sheriff" or "Knife", V.autre)) then V.autre = nil end
	deux = deux or V.autre ~= nil
	U.bundle.Visible = deux
	if deux then
		local s = arme == "sheriff"
		U.bSheriff.BackgroundColor3 = s and S.THEME.bleu or S.THEME.grisBouton
		U.bCouteau.BackgroundColor3 = s and S.THEME.grisBouton or S.THEME.bleu
	end
end

-- ce qui change entre l'arme qui tourne et l'aperçu FPS
majUIModeRef = function()
	if not U.racine then return end
	local fps = V.mode == "fps"
	U.blocAction.Visible = not fps -- (l'arme FPS est en bas à droite : rien par-dessus)
	U.zonePastilles.Visible = (not fps) and U.zonePastilles:GetAttribute("Voulu") == true
	U.aide.Visible = not fps
	U.enCours.Visible = fps and V.apercu ~= nil
	if not fps then marquerBouton(nil) end
end

local function equiperAffichee()
	local arme, id = armeObjet(V.arme, V.id), V.id
	local avecCouteau = arme ~= V.arme and Couleurs.base(id) -- (vue de son couteau : le couteau du bundle aussi)
	-- (2026-12-23) cliquer vite : le dernier skin choisi gagne ; un double clic sur le même ne compte qu'une fois
	if not id or (V.enRoute[arme] or equipe(arme)) == id or not equipable(arme, id) then return end
	V.enRoute[arme] = id
	majAction()
	task.spawn(function()
		local ok, msg = Et.action("Equiper", arme == "couteau" and "couteau" or "sheriff", id)
		if ok and avecCouteau and equipe("couteau") ~= avecCouteau and equipable("couteau", avecCouteau) then Et.action("Equiper", "couteau", avecCouteau) end
		if V.enRoute[arme] == id then V.enRoute[arme] = nil end
		if not V.ouvert then return end
		majAction()
		if not ok and V.id == id then
			U.etat.Text = string.upper(tostring(msg or "Error"))
			U.etat.TextColor3 = S.THEME.rouge
		end
	end)
end

-- (LOBBY v5) BUY d'une couleur : la fenêtre d'achat de Roblox (Inventaire.acheterCouleur : jamais sans la base, jamais
-- deux fois de suite). La couleur livrée, Et.surChange repasse le bouton à EQUIP tout seul
local function acheterAffichee()
	local id = V.id
	local inv = ctx.modules.Inventaire
	if not id or not (inv and type(inv.acheterCouleur) == "function") then return end
	task.spawn(function()
		local okA, ok, msg = pcall(inv.acheterCouleur, id)
		if not okA then ok, msg = false, "Error" end
		if not V.ouvert or V.id ~= id or not U.racine then return end
		majAction()
		if not ok and msg then
			U.etat.Text = tostring(msg)
			U.etat.TextColor3 = S.THEME.rouge
		end
	end)
	majAction() -- (« ... » pendant 1,5 s : l'achat vient de partir)
	task.delay(1.55, function()
		if V.ouvert and U.racine then pcall(majAction) end
	end)
end

local function placerSelonEcran()
	if not U.racine then return end
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize or Vector2.new(1280, 720)
	local e
	if S.Ecran.telephone(vs) then -- (2026-12-21) téléphone : la même taille que les autres menus (c'était trop gros)
		e = S.Ecran.menus(vs)
	elseif tactile() then
		e = math.clamp(math.min(vs.X / 1200, vs.Y / 700), 0.6, 1.15)
	else
		e = math.clamp(math.min(vs.X / 1280, vs.Y / 720), 0.6, 1.25)
	end
	U.echelle.Scale = e
	U.racine.Size = UDim2.fromScale(1 / e, 1 / e)
	-- pastilles des couleurs : entre la colonne et le bloc d'action ; en haut à droite s'il n'y a pas la place (sous
	-- SHERIFF / KNIFE si le skin est un bundle)
	local largeur = vs.X / e
	-- (2026-12-21) au doigt : BACK et le nom à droite des boutons de Roblox (TopbarInset = la place libre de la barre du
	-- haut) ; avant, BACK était dessous et ne répondait pas. (2026-12-23) pareil à la souris
	do
		local x = math.max(24, game:GetService("GuiService").TopbarInset.Min.X / e + 10)
		U.bRetour.Position = UDim2.fromOffset(x, 18)
		U.xInfos = x + (tactile() and 112 or 120) + 18
		U.infos.Position = UDim2.fromOffset(U.xInfos, 12)
	end
	local gauche = 24 + largeurColonne() + 12
	local droite = largeur - 24 - 340 - 12
	local taille = tactile() and 60 or 44
	local n = math.max(U.nbPastilles or 5, 2)
	local besoin = n * taille + (n - 1) * 14 + 20
	local milieu = (gauche + droite) / 2
	if droite - gauche >= besoin then
		U.zonePastilles.AnchorPoint = Vector2.new(0.5, 1)
		U.zonePastilles.Position = UDim2.new(0, milieu, 1, -46)
	else
		local y = (U.bundle and U.bundle.Visible) and (18 + hBouton() + 10) or 14
		U.zonePastilles.AnchorPoint = Vector2.new(1, 0)
		U.zonePastilles.Position = UDim2.new(1, -24, 0, y)
	end
	-- aide « glisser » entre la colonne et le bloc d'action ; nom moins large que l'écran moins le bloc SHERIFF / KNIFE
	U.aide.Position = UDim2.new(0, milieu, 1, -14)
	U.aide.Size = UDim2.fromOffset(math.max(220, droite - gauche), 20)
	U.infos.Size = UDim2.fromOffset(math.max(260, largeur - U.xInfos - 24 - 288 - 12), hBouton() + 18)
end

local function majTout()
	if not U.racine then return end
	majEntete()
	majAction()
	majPastilles()
	placerSelonEcran() -- (la place des pastilles dépend de leur nombre et du bundle)
	U.zonePastilles:SetAttribute("Voulu", U.zonePastilles.Visible)
	construireApercus()
	majUIModeRef()
end

local function construireUI()
	local gui = Instance.new("ScreenGui")
	gui.Name = "LobbyVitrine"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = 25
	gui.Enabled = false
	gui.Parent = joueur:WaitForChild("PlayerGui")
	U.gui = gui
	-- l'arme qui tourne (voir chargerPlateau), sous tous les boutons
	U.vue = Instance.new("ViewportFrame")
	U.vue.Name = "Arme"
	U.vue.Size = UDim2.fromScale(1, 1)
	U.vue.BackgroundTransparency = 1
	U.vue.Active = false
	U.vue.ZIndex = 0
	U.vue.Parent = gui
	local hB = hBouton()
	-- zone de glisser (tout l'écran, sous les boutons) : tourner / zoomer l'arme
	local zone = Instance.new("TextButton")
	zone.Name = "ZoneGlisser"
	zone.BackgroundTransparency = 1
	zone.Text = ""
	zone.AutoButtonColor = false
	zone.Size = UDim2.fromScale(1, 1)
	zone.ZIndex = 1
	zone:SetAttribute("PasDeSon", true)
	zone.Parent = gui
	U.zone = zone
	-- voiles : bande sombre à gauche (lisibilité des boutons) et en bas
	local voileG = S.cadre(gui, { Name = "VoileGauche", Size = UDim2.fromScale(0.42, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 0, ZIndex = 2, Active = false })
	local gG = Instance.new("UIGradient")
	gG.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 1) })
	gG.Parent = voileG
	if tactile() then -- (2026-12-21) encoche : seul un cadre plein écran va jusqu'aux vrais bords (le voile s'arrêtait net)
		voileG.Size = UDim2.fromScale(1, 1)
		gG.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(0.45, 1), NumberSequenceKeypoint.new(1, 1) })
	end
	local voileB = S.cadre(gui, { Name = "VoileBas", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0.24),
		BackgroundColor3 = NOIR, ZIndex = 2, Active = false })
	local gB = Instance.new("UIGradient")
	gB.Rotation = -90
	gB.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1) })
	gB.Parent = voileB
	if tactile() then
		voileB.Size = UDim2.fromScale(1, 1)
		gB.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.24, 1), NumberSequenceKeypoint.new(1, 1) })
	end
	-- racine à l'échelle (taille 1/e pour remplir l'écran une fois réduite par l'UIScale)
	local racine = S.cadre(gui, { Name = "Racine", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 })
	local echelle = Instance.new("UIScale")
	echelle.Parent = racine
	U.racine, U.echelle = racine, echelle
	-- EN HAUT À GAUCHE : BACK, rareté + genre, nom, comment l'avoir
	local bRetour = S.boutonGris(racine, "BACK", { Name = "Back", Position = UDim2.fromOffset(24, 18), Size = UDim2.fromOffset(tactile() and 112 or 120, hB),
		TextSize = 22, ZIndex = 5 })
	bRetour.Activated:Connect(function() M.fermer() end)
	U.bRetour = bRetour
	local xInfos = 24 + (tactile() and 112 or 120) + 18
	local infos = S.cadre(racine, { Name = "Infos", Position = UDim2.fromOffset(xInfos, 12), Size = UDim2.fromOffset(620, hB + 18), BackgroundTransparency = 1, ZIndex = 5 })
	U.infos, U.xInfos = infos, xInfos
	local ligne = S.cadre(infos, { Name = "Ligne", Size = UDim2.new(1, 0, 0, 24), BackgroundTransparency = 1, ZIndex = 5 })
	local l = S.liste(ligne, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	U.ligneRarete = ligne
	local genre = S.cadre(ligne, { Name = "Genre", LayoutOrder = 2, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = S.ENCRE,
		BackgroundTransparency = 0.25, ZIndex = 5 })
	rond(genre)
	S.marge(genre, 0, 10, 0, 10)
	U.genre = texte(genre, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "SHERIFF", TextSize = 14, ZIndex = 6 }, 1.2)
	-- (LOBBY v5) prix d'une couleur pas à lui
	U.prix, U.prixTxt = S.etiquette(ligne, "R$ 10", S.THEME.vertHaut, { Name = "Prix", LayoutOrder = 3, Size = UDim2.fromOffset(0, 24), Visible = false, ZIndex = 5 })
	U.nom = S.titre(infos, "", { Name = "Nom", Position = UDim2.fromOffset(0, 26), Size = UDim2.new(1, 0, 0, hB - 4), TextScaled = true,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 })
	tailleMax(U.nom, tactile() and 40 or 46, 14)
	U.source = texte(racine, { Name = "Source", Position = UDim2.fromOffset(24, 18 + hB + 10), Size = UDim2.fromOffset(700, 22), Text = "", TextSize = 17,
		TextColor3 = GRIS, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 1.2)
	-- EN HAUT À DROITE : SHERIFF / KNIFE pour un bundle
	local bundle = S.cadre(racine, { Name = "Bundle", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 18), Size = UDim2.fromOffset(2 * 140 + 8, hB),
		BackgroundTransparency = 1, Visible = false, ZIndex = 5 })
	U.bundle = bundle
	U.bSheriff = S.boutonBleu(bundle, "SHERIFF", { Name = "Onglet_Sheriff", Size = UDim2.fromOffset(140, hB), TextSize = 19, ZIndex = 5 })
	U.bCouteau = S.boutonGris(bundle, "KNIFE", { Name = "Onglet_Knife", Position = UDim2.fromOffset(148, 0), Size = UDim2.fromOffset(140, hB), TextSize = 19, ZIndex = 5 })
	U.bSheriff.Activated:Connect(function() if V.arme ~= "sheriff" then M.ouvrir(V.autre or V.id, { arme = "sheriff" }) end end)
	U.bCouteau.Activated:Connect(function() if V.arme ~= "couteau" then M.ouvrir(V.autre or V.id, { arme = "couteau" }) end end)
	-- À GAUCHE : les aperçus
	local yCol = 18 + hB + 10 + 22 + 14
	local col = S.cadre(racine, { Name = "Apercus", Position = UDim2.fromOffset(24, yCol), Size = UDim2.fromOffset(largeurColonne(), 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1, ZIndex = 5 })
	S.liste(col, 8)
	U.colonne = col
	-- EN BAS : pastilles des variantes RGX + nom de la variante ; aide « glisser »
	local zp = S.cadre(racine, { Name = "Variantes", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -46), Size = UDim2.fromOffset(0, 0),
		AutomaticSize = Enum.AutomaticSize.XY, BackgroundTransparency = 1, Visible = false, ZIndex = 5 })
	local lzp = S.liste(zp, 6, false, Enum.HorizontalAlignment.Center)
	lzp.HorizontalAlignment = Enum.HorizontalAlignment.Center
	U.nomVariante = texte(zp, { Name = "NomVariante", LayoutOrder = 1, Size = UDim2.fromOffset(300, 22), Text = "", TextSize = 18, ZIndex = 5 }, 1.5)
	local pst = S.cadre(zp, { Name = "Pastilles", LayoutOrder = 2, Size = UDim2.fromOffset(0, tactile() and 66 or 50), AutomaticSize = Enum.AutomaticSize.X,
		BackgroundTransparency = 1, ZIndex = 5 })
	local lp = S.liste(pst, 14, true, Enum.HorizontalAlignment.Center)
	lp.VerticalAlignment = Enum.VerticalAlignment.Center
	U.zonePastilles, U.pastilles = zp, pst
	U.aide = texte(racine, { Name = "Aide", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.fromOffset(520, 20),
		Text = tactile() and "DRAG TO ROTATE  -  PINCH TO ZOOM" or "DRAG TO ROTATE  -  SCROLL TO ZOOM", TextSize = 15, TextColor3 = GRIS, ZIndex = 5 }, 1)
	-- EN BAS À DROITE : état (possédé, comment l'avoir) + EQUIP / EQUIPPED / GET IT / LOCKED
	local bloc = S.cadre(racine, { Name = "Action", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -24, 1, -24), Size = UDim2.fromOffset(340, hB + 64),
		BackgroundTransparency = 1, ZIndex = 5 })
	U.blocAction = bloc
	U.etat = texte(bloc, { Name = "Etat", Size = UDim2.new(1, 0, 0, 20), Text = "", TextSize = 17, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 5 }, 1.5)
	U.detail = texte(bloc, { Name = "Detail", Position = UDim2.fromOffset(0, 22), Size = UDim2.new(1, 0, 0, 36), Text = "", TextScaled = true, TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Right, TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 5 }, 1.2)
	tailleMax(U.detail, 16, 9)
	U.bAction = S.boutonVert(bloc, "EQUIP", { Name = "Equip", AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1), Size = UDim2.fromOffset(240, hB + 4),
		TextSize = 24, ZIndex = 5 })
	-- (LOBBY v5) texte qui rétrécit s'il est long (« GET RGX CYBER FIRST », traductions)
	S.marge(U.bAction, 0, 10, 0, 10)
	if S.uneLigne then S.uneLigne(U.bAction, 24, 10) else U.bAction.TextScaled = true; tailleMax(U.bAction, 24, 10) end
	-- (LOBBY v5) le bouton fait ce que majAction a décidé : EQUIP, BUY (couleur) ou GET IT / GET <BASE> FIRST
	U.bAction.Activated:Connect(function()
		if S.estDesactive and S.estDesactive(U.bAction) then return end
		local arme, id = V.arme, V.id
		local mode = U.modeAction
		if mode == "equiper" then
			equiperAffichee()
		elseif mode == "acheter" then
			acheterAffichee()
		elseif mode == "aller" then
			local _, aller = obtenir(arme, id)
			if aller and aller.nom then
				M.fermer(true)
				ctx.ouvrir(aller.nom, aller.args)
			elseif aller and aller.base then
				M.ouvrir(aller.base, { arme = arme }) -- (le skin de base n'a pas de menu : on le montre)
			end
		end
	end)
	-- (LOBBY v5, mode testeur) EQUIP d'une couleur qu'il n'a pas vraiment, à gauche du bouton principal
	U.bTesteur = S.boutonVert(bloc, "EQUIP", { Name = "EquipTesteur", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -208, 1, 0),
		Size = UDim2.fromOffset(128, hB + 4), TextSize = 22, Visible = false, ZIndex = 5 })
	S.marge(U.bTesteur, 0, 8, 0, 8)
	if S.uneLigne then S.uneLigne(U.bTesteur, 22, 10) else U.bTesteur.TextScaled = true; tailleMax(U.bTesteur, 22, 10) end
	U.bTesteur.Activated:Connect(function()
		if S.estDesactive and S.estDesactive(U.bTesteur) then return end
		equiperAffichee()
	end)
	-- EN BAS AU MILIEU : ce qui se joue (pendant un aperçu ; le bas de l'écran est libre en vue FPS)
	-- (S.pill range déjà ses enfants en ligne, avec ses marges)
	local enCours = S.pill(racine, { Name = "EnCours", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -22), Size = UDim2.fromOffset(0, 36),
		Visible = false, ZIndex = 5 })
	U.enCoursTexte = texte(enCours, { LayoutOrder = 1, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 18, ZIndex = 6 }, 1.5)
	U.enCoursNum = texte(enCours, { LayoutOrder = 2, Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 22, TextColor3 = OR,
		ZIndex = 6 }, 1.5)
	U.enCours = enCours
	-- fondu (au-dessus de tout)
	U.fondu = S.cadre(gui, { Name = "Fondu", Size = UDim2.fromScale(1, 1), BackgroundColor3 = NOIR, BackgroundTransparency = 1, ZIndex = 50, Active = false })
	placerSelonEcran()
	-- sons des boutons du lobby (survol / clic) sur nos boutons aussi
	local sb = ctx.modules.SonsBoutons
	if sb and type(sb.brancher) == "function" then pcall(sb.brancher, gui) end
end

---------------------------------------------------------------------------
-- ENTRÉES : glisser = tourner, molette / pincer = zoom
---------------------------------------------------------------------------
local function tourner(dx, dy)
	local cam = V.cam
	cam.yaw += dx * 0.011
	cam.pitch = math.clamp(cam.pitch + dy * 0.007, -0.65, 0.65)
	cam.inactif = os.clock()
end

local function zoomer(facteur)
	local cam = V.cam
	cam.zoom = math.clamp(cam.zoom * facteur, 0.45, 1.6)
	cam.inactif = os.clock()
end

-- la souris est-elle sur ce cadre ? (coordonnées de l'écran, encoche comprise)
local function sourisSur(cadre)
	if not (cadre and cadre.Visible) then return false end
	local p = UserInputService:GetMouseLocation() - Vector2.new(0, game:GetService("GuiService"):GetGuiInset().Y)
	local a, t = cadre.AbsolutePosition, cadre.AbsoluteSize
	return p.X >= a.X and p.X <= a.X + t.X and p.Y >= a.Y and p.Y <= a.Y + t.Y
end

local function brancherEntrees()
	local conns = V.conns
	table.insert(conns, U.zone.InputBegan:Connect(function(input)
		if V.mode ~= "plateau" then return end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 then
			V.glisseSouris = input.Position
			V.cam.glisse = true
			V.cam.inactif = os.clock()
		elseif t == Enum.UserInputType.Touch then
			if not V.touches[input] then V.nbTouches += 1 end
			V.touches[input] = input.Position
			V.cam.glisse = true
			V.pincement = nil
			V.cam.inactif = os.clock()
		end
	end))
	table.insert(conns, UserInputService.InputChanged:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseWheel then
			-- molette : zoom, sauf au-dessus de la colonne des aperçus et du bloc d'action
			if V.mode ~= "plateau" or sourisSur(U.colonne) or sourisSur(U.blocAction) then return end
			zoomer(input.Position.Z > 0 and 0.88 or 1 / 0.88)
		elseif t == Enum.UserInputType.MouseMovement and V.glisseSouris then
			local p = input.Position
			tourner(p.X - V.glisseSouris.X, p.Y - V.glisseSouris.Y)
			V.glisseSouris = p
		elseif t == Enum.UserInputType.Touch and V.touches[input] then
			local avant = V.touches[input]
			V.touches[input] = input.Position
			if V.nbTouches >= 2 then
				-- pincer : écart entre les deux premiers doigts
				local a, b = nil, nil
				for _, pos in pairs(V.touches) do
					if not a then a = pos elseif not b then b = pos end
				end
				if a and b then
					local ecart = (Vector2.new(a.X, a.Y) - Vector2.new(b.X, b.Y)).Magnitude
					if V.pincement and ecart > 1 then zoomer(V.pincement / ecart) end
					V.pincement = ecart
				end
			elseif V.mode == "plateau" then
				tourner(input.Position.X - avant.X, input.Position.Y - avant.Y)
			end
		end
	end))
	table.insert(conns, UserInputService.InputEnded:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 then
			V.glisseSouris = nil
			V.cam.glisse = V.nbTouches > 0
		elseif t == Enum.UserInputType.Touch and V.touches[input] then
			V.touches[input] = nil
			V.nbTouches = math.max(0, V.nbTouches - 1)
			V.pincement = nil
			V.cam.glisse = V.nbTouches > 0 or V.glisseSouris ~= nil
		end
	end))
end

---------------------------------------------------------------------------
-- BOUCLE (après la caméra d'ArenaJeu et celle d'ArenaMenu)
---------------------------------------------------------------------------
local function surImage(dt)
	if not V.ouvert then return end
	local camera = workspace.CurrentCamera
	local t = os.clock()
	if V.mode == "plateau" then
		majPlateau(dt, t)
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = V.camPlateau
		camera.FieldOfView = FOV_PLATEAU
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
		return
	end
	-- vue FPS : la boucle d'ArenaJeu tient la caméra (S.vitrine.camCF), son champ, la souris, l'arme et ses effets
	local J = jeu()
	if not J or not J.S.vitrine then
		sortirFPS()
		return
	end
	-- retour à l'arme qui tourne quand plus rien ne se joue
	local s = J.S
	local F = fins()
	local occupe = animEnCours(s) or (t - (s.dernierTir or 0) < 0.7) or t < V.attenteJusqua + 0.05
		or (V.mannequin ~= nil and F ~= nil and F.actif ~= nil and F.actif(V.mannequin))
	-- (filet : jamais plus de 14 s dans la vue FPS après le dernier clic, quoi qu'il arrive)
	if t - (V.debutAction or t) > 14 then occupe = false end
	if occupe then
		V.libreDepuis = nil
	else
		V.libreDepuis = V.libreDepuis or t
		if t - V.libreDepuis > RETOUR_PLATEAU then
			V.libreDepuis = nil
			V.jeton += 1
			local j = V.jeton
			fondu(function()
				if V.jeton == j then sortirFPS() end
			end)
		end
	end
end

---------------------------------------------------------------------------
-- OUVRIR / FERMER
---------------------------------------------------------------------------
local function controlesDuJeu()
	if V.controles ~= nil then return V.controles or nil end
	local ok, c = pcall(function()
		local ps = joueur:FindFirstChild("PlayerScripts")
		local pm = ps and ps:FindFirstChild("PlayerModule")
		return pm and require(pm):GetControls()
	end)
	V.controles = (ok and c) or false
	return V.controles or nil
end

-- ferme la vitrine ; urgence = true : sans rouvrir le menu d'avant (partie qui démarre, mort, autre menu)
function M.fermer(urgence)
	if not V.ouvert then return end
	V.ouvert = false
	P.cacherChat("vitrine", false)
	V.jeton += 1
	-- 1) le jeu : finisher, vue FPS, état d'ArenaJeu rendu tel qu'il était
	local J = jeu()
	if V.mannequin then retirerMannequin() end
	if J then
		local s = J.S
		if s.vitrine or V.mode == "fps" then pcall(J.detruireVue, false) end
		rendreEtat(s)
		s.vitrine = nil
		s.fermerVitrine = nil
	end
	V.mode = "plateau"
	couleursNeutres(false)
	V.apercu = nil
	-- 2) la scène et les connexions
	RunService:UnbindFromRenderStep("LobbyVitrine")
	for _, c in ipairs(V.conns) do c:Disconnect() end
	table.clear(V.conns)
	viderPlateau()
	if V.scene then V.scene:Destroy() end
	V.scene, V.plateau, V.plaque, V.lumiereCible = nil, nil, nil, nil
	V.peinture = {}
	V.touches, V.nbTouches, V.glisseSouris, V.pincement = {}, 0, nil, nil
	V.cam.glisse = false
	-- 3) caméra, souris, contrôles, menus du lobby
	local camera = workspace.CurrentCamera
	local enLobby = ctx.dansLobby()
	if camera then
		camera.CameraType = Enum.CameraType.Custom
		if V.sauveCam then
			camera.FieldOfView = V.sauveCam.fov
			camera.CFrame = V.sauveCam.cf
		end
		local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
		if hum then camera.CameraSubject = hum end
	end
	V.sauveCam = nil
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	UserInputService.MouseIconEnabled = true
	if enLobby then
		local c = controlesDuJeu()
		if c then pcall(function() c:Enable() end) end
	end
	if ctx.gui and V.guiLobbyAvant ~= nil then ctx.gui.Enabled = V.guiLobbyAvant end
	V.guiLobbyAvant = nil
	if U.gui then U.gui.Enabled = false end
	if U.fondu then U.fondu.BackgroundTransparency = 1 end
	joueur:SetAttribute("VitrineOuverte", nil)
	joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)
	-- 4) le menu d'où l'on venait (il joue son son d'ouverture ; sinon, le son de fermeture des menus)
	local retour, args = V.retour, V.retourArgs
	V.retour, V.retourArgs = nil, nil
	if not urgence and retour and enLobby and joueur:GetAttribute("Pret") ~= true then
		pcall(ctx.ouvrir, retour, args)
	elseif not urgence then
		S.son("Fermer")
	end
end

function M.estOuverte() return V.ouvert end

local ouvrirInterne -- (la suite de M.ouvrir, protégée : définie juste après)

local function normaliser(id, opts)
	local arme = (opts.arme == "couteau" or opts.arme == "Knife" or opts.arme == "knife") and "couteau" or "sheriff"
	local o = C.OBJET[id]
	if arme == "sheriff" and o and o.type == "couteau" then arme = "couteau" end
	if arme == "sheriff" and not (o and o.type == "sheriff") then return nil end
	if arme == "couteau" and not (id == C.COUTEAU_CLASSIC or o) then return nil end
	-- le modèle doit exister (sinon : le Sheriff de ce skin, s'il existe)
	if not modeleArme(genreModele(arme), id) then
		if arme == "couteau" and o and o.type == "sheriff" and modeleArme("Sheriff", id) then return "sheriff" end
		return nil
	end
	return arme
end

function M.ouvrir(id, opts)
	opts = type(opts) == "table" and opts or {}
	if not ctx or type(id) ~= "string" then return false end
	if type(C.estLot) == "function" and C.estLot(id) then return false end
	-- seulement au lobby, pas en file d'attente / au vote (Pret), pas en partie
	if not ctx.dansLobby() or joueur:GetAttribute("EnArene") == true or ctx.enAttente() then return false end
	local arme = normaliser(id, opts)
	if not arme then return false end
	-- déjà ouverte : on passe à cette arme (pastille RGX, SHERIFF / KNIFE, autre menu)
	if V.ouvert then
		if arme == V.arme and id == V.id then return true end
		-- (BACK rouvrira l'inventaire sur l'arme regardée en dernier)
		if V.retour == "inventaire" and type(opts.retour) ~= "string" then V.retourArgs = { onglet = arme, id = id } end
		if type(opts.retour) == "string" then V.retour, V.retourArgs = opts.retour, opts.retourArgs end
		local avant = V.mode
		V.jeton += 1
		local j = V.jeton
		local function changer()
			if V.jeton ~= j or not V.ouvert then return end
			sortirFPS()
			V.arme, V.id = arme, id
			chargerPlateau()
			peindreScene()
			majTout()
		end
		Pret.famille(id, genreModele(arme))
		if avant == "fps" then
			Pret.demander(genreModele(arme), id, 1)
			fondu(changer)
		elseif Pret.pret(genreModele(arme), id) then
			changer()
		else
			task.spawn(function()
				Pret.attendre(genreModele(arme), id, 0.35)
				changer()
			end)
		end
		return true
	end
	V.ouvert = true
	P.cacherChat("vitrine", true) -- (2026-12-23) la fenêtre de discussion recouvrait les boutons de gauche
	V.arme, V.id = arme, id
	V.retour = opts.retour
	V.retourArgs = opts.retourArgs
	if V.retour == "inventaire" and V.retourArgs == nil then V.retourArgs = { onglet = arme, id = id } end
	-- (une erreur au milieu de l'ouverture : tout est rendu comme avant, rien ne reste à moitié ouvert)
	local ok, err = pcall(ouvrirInterne)
	if not ok then
		warn("[LOBBY] vitrine : " .. tostring(err))
		V.retour, V.retourArgs = nil, nil
		M.fermer(true)
		return false
	end
	return true
end

ouvrirInterne = function()
	V.jeton += 1
	V.mode = "plateau"
	V.attenteJusqua = 0
	V.cam.yaw, V.cam.pitch, V.cam.zoom, V.cam.pitchA, V.cam.zoomA = 0.55, 0, 1, 0, 1
	V.cam.inactif = os.clock()
	-- les menus du lobby se ferment (sans son), sa barre du haut se cache, le perso ne bouge plus
	P.fermer(true)
	local camera = workspace.CurrentCamera
	V.sauveCam = { cf = camera.CFrame, fov = camera.FieldOfView }
	if ctx.gui then
		V.guiLobbyAvant = ctx.gui.Enabled
		ctx.gui.Enabled = false
	end
	local c = controlesDuJeu()
	if c then pcall(function() c:Disable() end) end
	joueur:SetAttribute("VitrineOuverte", true)
	joueur:SetAttribute("UIOuverte", true)
	-- la scène et l'arme (placée dans le rayon physique du joueur pour que FinisherRagdoll tombe réellement au sol)
	ORIGINE = origineProche()
	construireScene()
	Pret.demander(genreModele(V.arme), V.id, 1)
	Pret.famille(V.id, genreModele(V.arme))
	if not U.gui then construireUI() end -- (la vue de l'arme en fait partie)
	U.vue.Visible = true
	chargerPlateau()
	peindreScene()
	-- l'état d'ArenaJeu (rendu à la fermeture) + son filet : une partie qui démarre ferme la vitrine d'abord
	local J = jeu()
	if J then
		sauverEtat(J.S)
		J.S.fermerVitrine = function() M.fermer(true) end
	end
	-- interface
	placerSelonEcran()
	majTout()
	U.fondu.BackgroundTransparency = 0
	U.gui.Enabled = true
	tw(U.fondu, 0.28, { BackgroundTransparency = 1 })
	S.son("Ouvrir")
	-- boucle et entrées
	majPlateau(0, os.clock())
	RunService:BindToRenderStep("LobbyVitrine", Enum.RenderPriority.Camera.Value + 3, surImage)
	brancherEntrees()
	table.insert(V.conns, camera:GetPropertyChangedSignal("ViewportSize"):Connect(placerSelonEcran))
	-- tout ce qui doit la fermer tout de suite
	local function urgence() M.fermer(true) end
	table.insert(V.conns, joueur.CharacterAdded:Connect(urgence))
	local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
	if hum then table.insert(V.conns, hum.Died:Connect(urgence)) end
	table.insert(V.conns, joueur:GetAttributeChangedSignal("EnArene"):Connect(function()
		if joueur:GetAttribute("EnArene") == true then urgence() end
	end))
	table.insert(V.conns, joueur:GetAttributeChangedSignal("Pret"):Connect(function()
		if joueur:GetAttribute("Pret") == true then urgence() end
	end))
	-- Échap / bouton B de la manette : retour (comme les menus du lobby)
	table.insert(V.conns, UserInputService.InputBegan:Connect(function(input, traite)
		if traite and input.KeyCode ~= Enum.KeyCode.Escape then return end -- (Échap arrive toujours « déjà traité »)
		if input.KeyCode == Enum.KeyCode.Escape or input.KeyCode == Enum.KeyCode.ButtonB then M.fermer() end
	end))
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	local m = ReplicatedStorage:FindFirstChild("ServiceVitrine")
	if m then
		local ok, r = pcall(require, m)
		if ok and type(r) == "table" then
			service = r
			service.vitrine = M
		end
	end
	-- retour au mode match : fermeture immédiate
	ctx.surMode(function(enLobby)
		if not enLobby then M.fermer(true) end
	end)
	-- un panneau du lobby qui s'ouvre (portail, récompense...) pendant la vitrine : elle se ferme sans rien rouvrir
	if P.surChange then
		P.surChange(function()
			if V.ouvert and P.ouvert() ~= nil then M.fermer(true) end
		end)
	end
	-- l'interface est préparée en avance (3 s après le chargement, quand les sons des boutons sont prêts) : la 1re
	-- ouverture ne construit plus que la scène et l'arme
	task.delay(3, function()
		if not U.gui then
			local ok, err = pcall(construireUI)
			if not ok then warn("[LOBBY] vitrine : " .. tostring(err)) end
		end
	end)
	-- l'arme possédée / équipée change (EQUIP, achat, cadeau) : le bloc d'action suit (et le prix d'une couleur)
	Et.surChange(function()
		if V.ouvert and U.racine then
			pcall(majPrix)
			pcall(majAction)
			pcall(majPastilles)
			U.zonePastilles:SetAttribute("Voulu", U.zonePastilles.Visible)
			if majUIModeRef then majUIModeRef() end
		end
	end)
end

return M
