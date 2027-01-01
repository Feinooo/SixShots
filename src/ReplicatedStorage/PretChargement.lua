--[[
	SIX SHOTS — PRÉ-CHARGEMENT DES ARMES (2026-12-23, textures_v7 ; demande du user : plus jamais une arme blanche).
	ModuleScript « PretChargement » dans ReplicatedStorage, lu par les CLIENTS seulement.

	POURQUOI : ContentProvider:PreloadAsync ne fait RIEN pour une SurfaceAppearance (documentation officielle de ContentProvider,
	« Limitations »). Sa texture (un « paquet » fabriqué par Roblox) n'arrive que quand le moteur doit la DESSINER. Ce module la
	fait donc dessiner d'avance : une petite pièce qui la porte, dans une petite vue (ViewportFrame) que le joueur ne voit pas.
	Les maillages et les images simples, eux, passent par PreloadAsync.

	ORDRE (le plus petit numéro d'abord) :
	  1 = montré maintenant (arme équipée, héros de l'inventaire, vitrine, objet gagné, choix du Sheriff de départ)
	  2 = armes des autres joueurs du serveur ; en match, celles des bots
	  3 = tout ce que le joueur possède
	  4 = les couleurs des skins qu'il possède, les skins de base (ceux des bots)
	  5 = tout le reste, en fond, seulement au lobby

	RIEN NE BLOQUE : chaque arme a un temps au plus. Un refus de Roblox (échec, 429, paquet pas prêt) est réessayé plus tard, et
	l'arme compte comme « passée » pour la barre de chargement. En attendant, l'arme porte sa teinte de base (voir ArenaServer et
	CouleursSkins.habiller), jamais du blanc.

	UTILISATION :
	  P.demarrer()                        une fois (écran de chargement, puis CouleursSkins.veiller ; les appels suivants ne font rien)
	  P.couvrir(true / false)             l'écran de chargement cache tout : vues plus grandes, plus d'armes à la fois
	  P.preparerEcran()                   dresse la liste de l'écran de chargement (tout le jeu, les siennes d'abord) ;
	                                      P.progression() -> passées, total
	  P.demander(genre, id, ordre)        met une arme dans la file, ou l'avance ; genre = "Sheriff" ou "Knife"
	  P.pret(genre, id)                   vrai si sa texture est arrivée
	  P.attendre(genre, id, secondes)     attend un peu ; renvoie P.pret
	  P.famille(id)                       les couleurs voisines (inventaire, vitrine)
	  P.rapport()                         texte pour les mesures (docs/textures_v7/mesures)
]]
local P = {}

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local UserInputService = game:GetService("UserInputService")
local Stats = game:GetService("Stats")

local joueur = Players.LocalPlayer
local COULEURS = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))

---------------------------------------------------------------------------
-- RÉGLAGES (PC / écran tactile sans clavier). Les valeurs marquées « mesure » se règlent avec docs/textures_v7/mesures
---------------------------------------------------------------------------
local DOIGT = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local CFG = {
	LOT_ECRAN = DOIGT and 12 or 26,   -- armes à la fois sous l'écran de chargement
	LOT_LOBBY = DOIGT and 2 or 4,     -- au lobby
	LOT_MATCH = 1,                    -- en match (ordres 1 et 2 seulement)
	ECRAN_MAX = 400,                  -- armes attendues au plus par l'écran de chargement (400 = tout le jeu : demande du user)
	VUE_MIN = DOIGT and 1.2 or 0.8,   -- une vue reste au moins ce temps quand on ne connaît pas l'état du paquet (mesure 03)
	PIC_MEMOIRE = DOIGT and 450 or 2000, -- (mesuré le 2026-12-23) décoder des textures prend beaucoup de mémoire pendant 1 à 3 s : au-delà
	                                  -- de ce pic, on attend qu'il redescende avant de lancer d'autres armes (petits téléphones)
	VUE_MAX = 3.5,                    -- au-delà, l'arme est « passée » : on n'attend plus qu'elle
	CALME = 0.4,                      -- file de Roblox vide depuis ce temps = texture arrivée (si le paquet est inconnu)
	ATTENTES = { 3, 8, 20, 120, 300 }, -- secondes avant de réessayer après un refus (1er, 2e, 3e...)
	REFUS_MAX = 3,                    -- à partir de là, l'arme est notée « refusée » (on réessaie quand même, de loin en loin)
	GARDEES = DOIGT and 8 or 20,      -- dernières armes gardées dans une vue de 4 pixels : leur texture reste en mémoire (mesure 05)
	MARGE_TEXTURES = DOIGT and 150 or 500, -- Mo de TEXTURES pris en plus : au-delà, on ne charge plus que ce qu'on demande
	MARGE_MEMOIRE = DOIGT and 200 or 600, -- Mo pris en plus en tout, au lobby seulement (sous l'écran de chargement, c'est surtout
	                                      -- le lobby lui-même qui arrive : ce compte-là arrêtait tout, à tort)
	TOUT = true,                      -- ordre 5 : false = ne charge pas ce que le joueur ne possède pas
	COTE_ECRAN = 64, COTE_FOND = 4,   -- côté des vues, en pixels
	UNE_PAR_PIECE = false,            -- true si la mesure 01 dit que chaque pièce d'une arme a son propre paquet
	CROIRE_REFUS = false,             -- (mesuré le 2026-12-23 : un paquet récent « Failure » s'affiche quand même ; le refus est du bruit)
	SECOURS_IMAGE = false,            -- true si un paquet refusé ne s'affichait JAMAIS : sa carte couleur, en image
}
P.CFG = CFG
P.DOIGT = DOIGT
-- les 5 Sheriffs du choix de départ (ChoixDepart)
local DEPART = { "Service", "Frontier", "Marshal", "Ironclad", "Tactical" }

---------------------------------------------------------------------------
-- ÉTAT
-- entrée = { cle, genre, id, ordre, rang, etat = "attente" | "encours" | "pret", refus, passe, essaiA, t0, duree, textures, vues }
---------------------------------------------------------------------------
local entrees, rang = {}, 0
local enCours, gardees = {}, {}
local cartesPretes = {} -- [carte] = true : la même texture sert à plusieurs armes
local ecran = {}        -- armes attendues par l'écran de chargement
local couvert = false
local calmeDepuis = os.clock()
local demarre, listeComplete = false, false
local memoire0, textures0, pauseFond, memoirePleine = nil, nil, 0, 0
local equipes = {}      -- [cle] = true : l'arme et le couteau équipés gardent toujours leur vue

local function cleDe(genre, id) return genre .. "_" .. tostring(id) end

---------------------------------------------------------------------------
-- LES TEXTURES D'UNE ARME : { { carte, paquet, sa, forme } }, une ligne par texture DIFFÉRENTE
---------------------------------------------------------------------------
-- « carte » = le nom de la texture. L'attribut « Paquet » (posé en mode Edit par code/edit_gabarits.lua) donne l'identifiant du
-- paquet : ContentProvider sait alors dire s'il est arrivé ou refusé. Sans lui, on se sert des adresses des cartes.
local function carteDe(sa, secours)
	local paquet = sa:GetAttribute("Paquet")
	if type(paquet) == "string" and paquet ~= "" then return paquet, paquet end
	local ok, t = pcall(function()
		return tostring(sa.ColorMapContent.Uri) .. "|" .. tostring(sa.MetalnessMapContent.Uri) .. "|" .. tostring(sa.RoughnessMapContent.Uri)
	end)
	return ok and t or secours, nil
end

local function texturesDe(genre, id)
	local armes = ReplicatedStorage:FindFirstChild("ArenaModeles")
	local p = COULEURS.PAR_ID[id]
	local base = armes and armes:FindFirstChild(cleDe(genre, p and p.base or id))
	if not base then return nil end
	local sienne -- (une couleur : sa SurfaceAppearance à elle, sans monter toute l'arme)
	if p then
		local d = ReplicatedStorage:FindFirstChild("SkinsSA")
		d = d and d:FindFirstChild(id)
		sienne = d and d:FindFirstChild(genre == "Knife" and "Lame" or "Arme")
	end
	local liste, vues = {}, {}
	for _, d in ipairs(base:GetDescendants()) do
		local sa = d:IsA("MeshPart") and d:FindFirstChildOfClass("SurfaceAppearance")
		if sa then
			sa = sienne or sa
			local carte, paquet = carteDe(sa, cleDe(genre, id))
			if CFG.UNE_PAR_PIECE and not sienne then carte ..= "#" .. d.Name end
			if not vues[carte] then
				vues[carte] = true
				table.insert(liste, { carte = carte, paquet = paquet, sa = sa, forme = d })
			end
		end
	end
	-- (2027-01-01) l'image que le finisher de ce skin pose sur ses pièces : sans sa petite vue, elles sortaient grises au premier kill
	if genre == "Sheriff" then
		local ok, image, forme = pcall(function() return require(ReplicatedStorage.SkinsPremium).peinture(id) end)
		if ok and image then table.insert(liste, { carte = image, paquet = image, image = image, forme = forme }) end
	end
	return liste, base
end

---------------------------------------------------------------------------
-- LES PETITES VUES
---------------------------------------------------------------------------
local gui
local cases = {} -- [numéro] = vue : chaque vue a sa place dans la grille
local function placerVue(vue, n)
	local cote = couvert and CFG.COTE_ECRAN or CFG.COTE_FOND
	vue.Size = UDim2.fromOffset(cote, cote)
	vue.Position = UDim2.fromOffset((n % 12) * (cote + 2), math.floor(n / 12) * (cote + 2))
	vue.ImageTransparency = couvert and 0 or 0.98 -- (pas 1 : une vue tout à fait transparente n'est peut-être pas dessinée)
end
local function creerVue(x)
	if not gui then
		gui = Instance.new("ScreenGui")
		gui.Name, gui.DisplayOrder, gui.ResetOnSpawn = "TexturesPretes", -50, false
		gui.IgnoreGuiInset = true
		gui:SetAttribute("SansTraduction", true)
		gui.Parent = joueur:WaitForChild("PlayerGui")
	end
	local vue = Instance.new("ViewportFrame")
	vue.BackgroundTransparency = 1
	vue.Active = false
	local cam = Instance.new("Camera")
	cam.CFrame = CFrame.new(0, 0, 3)
	cam.Parent, vue.CurrentCamera = vue, cam
	local piece = x.forme:Clone()
	piece:ClearAllChildren()
	piece.Anchored, piece.Transparency, piece.CFrame = true, 0, CFrame.new()
	piece.Size *= 2 / piece.Size.Magnitude
	if x.image then piece.TextureID = x.image else x.sa:Clone().Parent = piece end
	piece.Parent = vue
	local n = 0
	while cases[n] do n += 1 end
	cases[n] = vue
	placerVue(vue, n)
	vue.Parent = gui
	return vue
end
local function retirerVues(e)
	for _, vue in ipairs(e.vues or {}) do
		for n, v in pairs(cases) do
			if v == vue then cases[n] = nil break end
		end
		vue:Destroy()
	end
	e.vues = nil
end
-- les dernières armes chargées gardent leur vue ; au-delà de « max », les plus anciennes la perdent (jamais l'arme équipée)
local function reduireGardees(max)
	local i = 1
	while #gardees > max and i <= #gardees do
		local e = gardees[i]
		if equipes[e.cle] then
			i += 1
		else
			table.remove(gardees, i)
			retirerVues(e)
		end
	end
end

---------------------------------------------------------------------------
-- LA FILE
---------------------------------------------------------------------------
function P.demander(genre, id, ordre)
	if type(id) ~= "string" or id == "" then return nil end
	ordre = ordre or 3
	local cle = cleDe(genre, id)
	local e = entrees[cle]
	if not e then
		rang += 1
		e = { cle = cle, genre = genre, id = id, ordre = ordre, rang = rang, etat = "attente", refus = 0, absences = 0, essaiA = 0, passe = false }
		entrees[cle] = e
	elseif ordre < e.ordre then
		rang += 1
		e.ordre, e.rang = ordre, rang
		e.essaiA = math.min(e.essaiA, os.clock() + 1)
	end
	return e
end
function P.pret(genre, id)
	local e = entrees[cleDe(genre, id)]
	return e ~= nil and e.etat == "pret"
end
function P.attendre(genre, id, secondes)
	local e = P.demander(genre, id, 1)
	local fin = os.clock() + (secondes or 0.35)
	while e and e.etat ~= "pret" and not (e.passe and e.etat == "attente") and os.clock() < fin do task.wait() end
	return e ~= nil and e.etat == "pret"
end
-- les armes que la même page peut montrer au prochain clic : les couleurs du skin, et le skin de base
-- (2026-12-23) déjà chargées mais plus montrées, Roblox a pu les jeter de la mémoire : leur petite vue revient, AVANT le clic
-- (2026-12-31) genre = "Knife" : seulement la famille d'un couteau seul (le couteau d'un bundle suit son Sheriff)
function P.famille(id, genre)
	local o = C.OBJET[id]
	local couteau = (o ~= nil and o.type == "couteau") or (genre == "Knife" and id == C.COUTEAU_CLASSIC)
	if genre == "Knife" and not couteau then return end
	local base = COULEURS.base(id)
	base = C.baseDe(base) or base -- (les couleurs du RGX ne passent pas par CouleursSkins)
	local function revenir(x)
		local e = P.demander(couteau and "Knife" or "Sheriff", x, 2)
		if e and e.etat == "pret" and not e.vues then e.etat, e.essaiA = "attente", 0 end
	end
	revenir(base)
	for _, x in ipairs(C.couleursDe(base, couteau and "couteau" or "sheriff")) do
		if not P.aVenir(x) then revenir(x) end
	end
end

local function etatPaquet(paquet)
	local ok, s = pcall(function() return ContentProvider:GetAssetFetchStatus(paquet) end)
	return ok and s or nil
end

-- Paquet pas encore préparé par Roblox : le moteur télécharge les cartes une par une (couleur, métal, rugosité, relief), puis les
-- assemble. Tant qu'elles ne sont pas là, la vue doit RESTER : retirée trop tôt, l'arme n'était pas prête du tout (2026-12-23).
-- Renvoie : toutes arrivées ?, une en route ?
local function cartesArrivees(x)
	if not x.cartes then
		x.cartes = {}
		pcall(function()
			for _, c in ipairs({ x.sa.ColorMapContent, x.sa.MetalnessMapContent, x.sa.RoughnessMapContent, x.sa.NormalMapContent }) do
				if c.Uri and c.Uri ~= "" then table.insert(x.cartes, c.Uri) end
			end
		end)
	end
	local toutes, enRoute = true, false
	for i, uri in ipairs(x.cartes) do
		local s = etatPaquet(uri)
		if s == Enum.AssetFetchStatus.Loading then
			toutes, enRoute = false, true
		elseif i == 1 and s == Enum.AssetFetchStatus.None then
			toutes = false -- (la carte couleur n'est même pas demandée : le moteur n'a pas commencé)
		end
	end
	return toutes, enRoute
end

-- où en est une arme en cours : "pret", "refus" ou nil (attendre encore)
local function examiner(e, t)
	local age = t - e.t0
	local manque, enRoute = false, false
	for _, x in ipairs(e.textures) do
		if not cartesPretes[x.carte] then
			local s = x.paquet and etatPaquet(x.paquet)
			if CFG.CROIRE_REFUS and (s == Enum.AssetFetchStatus.Failure or s == Enum.AssetFetchStatus.TimedOut) then
				return "refus"
			elseif s == Enum.AssetFetchStatus.Success then
				x.recuA = x.recuA or t
				if t - x.recuA < 0.15 then manque = true end -- (le temps qu'elle soit dessinée)
			elseif s == Enum.AssetFetchStatus.Failure or s == Enum.AssetFetchStatus.TimedOut then
				-- (Roblox n'a pas encore préparé ce paquet, trop récent : il prend les cartes une par une, puis les assemble)
				local toutes, route = cartesArrivees(x)
				if toutes then x.recuA = x.recuA or t end
				if not toutes or t - x.recuA < 0.7 then manque = true end
				enRoute = enRoute or route
			elseif s == Enum.AssetFetchStatus.Loading then
				manque, enRoute = true, true
			elseif age < CFG.VUE_MIN or t - math.max(calmeDepuis, e.t0) < CFG.CALME then
				manque = true -- (paquet inconnu : on attend que la file de Roblox soit calme)
			end
		end
	end
	if not manque and e.maillages then return "pret" end
	if age >= CFG.VUE_MAX then
		e.passe = true -- (la barre avance : on n'attend plus cette arme)
		if not enRoute then return "pret" end -- (rien ne dit qu'elle manque : elle a été montrée assez longtemps)
		if age >= CFG.VUE_MAX * 3 then return "refus" end -- (connexion très lente : on libère la place, on y reviendra)
	end
	return nil
end

local function lancer(e, t)
	local textures, base = texturesDe(e.genre, e.id)
	if not textures then -- le modèle n'est pas (encore) là : on repasse, sans compter un refus de Roblox
		e.absences += 1
		e.essaiA = t + math.min(1 * e.absences, 30)
		if e.absences >= 3 then e.passe = true end
		return
	end
	e.etat, e.t0, e.textures, e.vues, e.maillages = "encours", t, textures, {}, false
	table.insert(enCours, e)
	for _, x in ipairs(textures) do
		if not cartesPretes[x.carte] or e.ordre <= 2 then table.insert(e.vues, creerVue(x)) end
	end
	task.spawn(function() -- maillages et images simples de l'arme (les SurfaceAppearance y sont ignorées par Roblox)
		pcall(function() ContentProvider:PreloadAsync({ base }) end)
		e.maillages = true
	end)
end

local function reussir(e, t)
	e.etat, e.passe, e.duree = "pret", true, t - e.t0
	for _, x in ipairs(e.textures) do cartesPretes[x.carte] = true end
	if #e.vues > 0 then table.insert(gardees, e) end
	reduireGardees(CFG.GARDEES)
end

local function refuser(e, t)
	retirerVues(e)
	e.etat, e.passe = "attente", true
	e.refus += 1
	e.essaiA = t + (CFG.ATTENTES[e.refus] or CFG.ATTENTES[#CFG.ATTENTES])
	if CFG.SECOURS_IMAGE and e.refus == CFG.REFUS_MAX then
		for _, x in ipairs(e.textures) do
			local ok, uri = pcall(function() return x.sa.ColorMapContent.Uri end)
			if ok and uri then
				local d = Instance.new("Decal") -- (une image simple, elle, se précharge)
				d.Texture = uri
				task.spawn(function() pcall(function() ContentProvider:PreloadAsync({ d }) end) end)
			end
		end
	end
end

-- SECOURS (réglage SECOURS_IMAGE) : une arme dont le paquet est refusé pour de bon porte sa carte couleur en image simple : plus de
-- reflets de métal, mais ses vraies couleurs. Appelé par CouleursSkins.modele, le passage obligé de toutes les armes montrées.
COULEURS.apres = function(modele, genre, id)
	local e = CFG.SECOURS_IMAGE and entrees[cleDe(genre, id)]
	if not e or e.etat == "pret" or e.refus < CFG.REFUS_MAX or modele:GetAttribute("SecoursImage") then return end
	modele:SetAttribute("SecoursImage", true)
	for _, d in ipairs(modele:GetDescendants()) do
		local sa = d:IsA("MeshPart") and d:FindFirstChildOfClass("SurfaceAppearance")
		local ok, uri = pcall(function() return sa and sa.ColorMapContent.Uri end)
		if sa and ok and uri then
			d.TextureID = uri
			d.Color = Color3.new(1, 1, 1) -- (au cas où l'image serait multipliée par la couleur de la pièce)
			sa:Destroy()
		end
	end
end

---------------------------------------------------------------------------
-- LE FOND : quand, et jusqu'où
---------------------------------------------------------------------------
local function enMatch()
	return joueur:GetAttribute("EnArene") == true or joueur:GetAttribute("EntreeArene") == true
end
local function fondPermis(t)
	if enMatch() or joueur:GetAttribute("OuvertureCaisse") == true or t < pauseFond or memoirePleine >= 4 then return false end
	local ok, m, x = pcall(function()
		return Stats:GetTotalMemoryUsageMb(), Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture)
	end)
	if not ok then return true end
	memoire0, textures0 = memoire0 or m, textures0 or x
	if x - textures0 > CFG.MARGE_TEXTURES or (not couvert and m - memoire0 > CFG.MARGE_MEMOIRE) then
		if couvert then -- (écran de chargement : ce qui n'est pas au joueur sort du compte, la barre ne le dit pas chargé)
			for i = #ecran, 1, -1 do
				if ecran[i].ordre > 3 and ecran[i].etat == "attente" and not ecran[i].passe then table.remove(ecran, i) end
			end
		end
		memoirePleine += 1 -- (4 fois de suite : le fond s'arrête pour cette visite du lobby ; ce qu'on demande passe toujours)
		pauseFond = t + 15
		reduireGardees(0)
		return false
	end
	memoirePleine = 0
	return true
end
-- pic de mémoire en cours ? (la base remonte doucement : ce qui reste pour de bon, comme le lobby, n'est pas un pic)
local memoireBasse
local function picMemoire()
	local ok, m = pcall(function() return Stats:GetTotalMemoryUsageMb() end)
	if not ok then return false end
	memoireBasse = math.min((memoireBasse or m) + 2, m)
	return m - memoireBasse > CFG.PIC_MEMOIRE
end
local function places()
	if couvert then return CFG.LOT_ECRAN end
	return enMatch() and CFG.LOT_MATCH or CFG.LOT_LOBBY
end
local function prochaine(t)
	local ordreMax = enMatch() and 2 or (fondPermis(t) and 5 or 3)
	local choisie
	for _, e in pairs(entrees) do
		if e.etat == "attente" and e.essaiA <= t and e.ordre <= ordreMax
			and (not choisie or e.ordre < choisie.ordre or (e.ordre == choisie.ordre and e.rang < choisie.rang)) then
			choisie = e
		end
	end
	return choisie
end

local function tour()
	local t = os.clock()
	if couvert and joueur:GetAttribute("ChargementFini") == true then P.couvrir(false) end -- (filet : l'écran est parti sans le dire)
	local ok, n = pcall(function() return ContentProvider.RequestQueueSize end)
	if not ok or n > 0 then calmeDepuis = t end
	for i = #enCours, 1, -1 do
		local e = enCours[i]
		local r = examiner(e, t)
		if r then
			table.remove(enCours, i)
			if r == "pret" then reussir(e, t) else refuser(e, t) end
		end
	end
	local pic = picMemoire()
	for _ = 1, 12 do
		local e = prochaine(t)
		if pic and e and e.ordre > 2 then break end
		local libres = places() - #enCours
		-- (ce qu'on regarde maintenant n'attend pas son tour : deux places de plus)
		if not e or libres <= (e.ordre == 1 and -2 or 0) then break end
		lancer(e, t)
	end
end

---------------------------------------------------------------------------
-- CE QU'IL FAUT CHARGER : le profil (attribut « Lobby »), les autres joueurs (attribut « Skin »), tout le catalogue
---------------------------------------------------------------------------
local function profil()
	local brut = joueur:GetAttribute("Lobby")
	if type(brut) ~= "string" then return nil end
	local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
	return ok and type(t) == "table" and t or nil
end
-- (2026-12-31, mission COUTEAUX) pas encore sorti pour ce joueur (LobbyGlobal.avenir ; Lobby.av = le OWNER) : rien n'est téléchargé
local sorties = {} -- { texte du profil, il voit tout, texte global, liste } : relus seulement quand ils changent
function P.aVenir(id)
	if C.dateSortie(id) == nil then return false end
	local moi, brut = joueur:GetAttribute("Lobby"), ReplicatedStorage:GetAttribute("LobbyGlobal")
	if sorties.moi ~= moi then
		local t = profil()
		sorties.moi, sorties.tout = moi, t ~= nil and t.av == true
	end
	if sorties.brut ~= brut then
		local ok, g = pcall(function() return HttpService:JSONDecode(brut or "{}") end)
		sorties.brut, sorties.avenir = brut, ok and type(g) == "table" and type(g.avenir) == "table" and g.avenir or nil
	end
	if sorties.tout then return false end
	return sorties.avenir == nil or table.find(sorties.avenir, id) ~= nil
end
-- un objet du catalogue -> ses armes (un bundle a aussi son couteau)
local function chaqueArme(id, f)
	local o = C.OBJET[id]
	if o and o.type == "couteau" then
		f("Knife", id)
	else
		f("Sheriff", id)
		if o and o.bundle then f("Knife", id) end
	end
end

local function suivreProfil()
	local t = profil()
	if not t then return end
	local s, k = t.eqS or ReplicatedStorage:GetAttribute("SkinDepart"), t.eqK or C.COUTEAU_CLASSIC
	equipes = { [cleDe("Sheriff", s)] = true, [cleDe("Knife", k)] = true }
	for _, e in ipairs({ P.demander("Sheriff", s, 1) or false, P.demander("Knife", k, 1) or false }) do
		if e and e.etat == "pret" and not e.vues then e.etat = "attente" end -- (équipée après coup : sa vue revient, pour rester en mémoire)
	end
	if t.st == false then
		for _, id in ipairs(DEPART) do P.demander("Sheriff", id, 1) end
	end
	local inv = type(t.inv) == "table" and t.inv or {}
	for i = #inv, 1, -1 do -- (le catalogue va du plus courant au plus rare : les plus beaux d'abord)
		chaqueArme(inv[i], function(genre, id) P.demander(genre, id, 3) end)
	end
	for _, id in ipairs(inv) do
		local genre = C.OBJET[id] and C.OBJET[id].type
		for _, x in ipairs(C.couleursDe(id, genre)) do
			if not P.aVenir(x) then P.demander(genre == "couteau" and "Knife" or "Sheriff", x, 4) end
		end
	end
end

-- les effets d'un skin premium (maillages et images de son finisher) se préchargent dès que son module est lu
local function effets(id)
	task.defer(function()
		local ok, premium = pcall(function() return require(ReplicatedStorage:FindFirstChild("SkinsPremium") :: any) end)
		local base = COULEURS.base(id)
		if ok and premium.FICHES and premium.FICHES[base] then pcall(premium.finisher, id == base and id or base .. "@" .. id) end
	end)
end
local function suivreJoueur(j)
	local function maj()
		local id = j:GetAttribute("Skin")
		if type(id) ~= "string" then return end
		P.demander("Sheriff", id, j == joueur and 1 or 2)
		effets(id)
	end
	j:GetAttributeChangedSignal("Skin"):Connect(maj)
	maj()
end
local function skinsDesBots(ordre)
	for _, o in ipairs(C.OBJETS) do
		if o.type == "sheriff" and not o.base and (o.rarete == "COMMON" or o.rarete == "UNCOMMON") then P.demander("Sheriff", o.id, ordre) end
	end
end

local function toutLeReste()
	if listeComplete then return end
	listeComplete = true
	skinsDesBots(4)
	if not CFG.TOUT then return end
	local attendent = {}
	for _, o in ipairs(C.OBJETS) do
		if P.aVenir(o.id) then
			table.insert(attendent, o.id)
		else
			chaqueArme(o.id, function(genre, id) P.demander(genre, id, 5) end)
		end
	end
	-- (2026-12-31) ce qui sort pendant qu'il joue arrive à ce moment-là, au calme
	if #attendent > 0 then
		local function maj()
			for i = #attendent, 1, -1 do
				if not P.aVenir(attendent[i]) then
					chaqueArme(table.remove(attendent, i), function(genre, id) P.demander(genre, id, 5) end)
				end
			end
		end
		ReplicatedStorage:GetAttributeChangedSignal("LobbyGlobal"):Connect(maj)
		joueur:GetAttributeChangedSignal("Lobby"):Connect(function()
			if #attendent > 0 then maj() end
		end)
	end
end

---------------------------------------------------------------------------
-- L'ÉCRAN DE CHARGEMENT
---------------------------------------------------------------------------
function P.couvrir(oui)
	couvert = oui == true
	for n, vue in pairs(cases) do placerVue(vue, n) end
	if not couvert then
		memoire0, textures0, memoirePleine, pauseFond = nil, nil, 0, os.clock() + 3 -- (le lobby est là : on compte à partir de maintenant)
		toutLeReste()
	end
end
-- à appeler quand le profil est là (ou quand on renonce à l'attendre) : le total ne bouge plus ensuite (sauf mémoire pleine)
function P.preparerEcran()
	suivreProfil()
	if not profil() then
		P.demander("Sheriff", ReplicatedStorage:GetAttribute("SkinDepart"), 1)
		P.demander("Knife", C.COUTEAU_CLASSIC, 1)
	end
	toutLeReste()
	local liste = {}
	for _, e in pairs(entrees) do table.insert(liste, e) end
	table.sort(liste, function(a, b)
		if a.ordre ~= b.ordre then return a.ordre < b.ordre end
		return a.rang < b.rang
	end)
	ecran = table.move(liste, 1, math.min(#liste, CFG.ECRAN_MAX), 1, {})
	return #ecran
end
function P.progression()
	local n = 0
	for _, e in ipairs(ecran) do
		if e.passe then n += 1 end
	end
	return n, #ecran
end

---------------------------------------------------------------------------
-- DÉPART ET RAPPORT
---------------------------------------------------------------------------
function P.demarrer()
	if demarre or not joueur then return end
	demarre = true
	for _, j in ipairs(Players:GetPlayers()) do suivreJoueur(j) end
	Players.PlayerAdded:Connect(suivreJoueur)
	joueur:GetAttributeChangedSignal("Lobby"):Connect(suivreProfil)
	suivreProfil()
	joueur:GetAttributeChangedSignal("EnArene"):Connect(function()
		if enMatch() then
			skinsDesBots(2)
		else
			memoire0, textures0, memoirePleine, pauseFond = nil, nil, 0, os.clock() + 3 -- (retour au lobby : on repart de la mémoire du moment)
		end
	end)
	task.spawn(function()
		local erreur
		while true do
			local ok, err = pcall(tour)
			if not ok and err ~= erreur then
				erreur = err
				warn("[TEXTURES] " .. tostring(err))
			end
			task.wait(#enCours > 0 and 0.1 or 0.3)
		end
	end)
	-- sans écran de chargement (en erreur, ou module démarré plus tard) : le reste suit quand même
	task.delay(45, toutLeReste)
	-- (Studio seulement) le compte des textures, à lire sur le joueur pendant un essai
	if game:GetService("RunService"):IsStudio() then
		task.spawn(function()
			while true do
				joueur:SetAttribute("TexturesRapport", P.rapport())
				task.wait(1)
			end
		end)
	end
end

function P.rapport()
	local n, prets, refusees, somme, pire, nomPire = 0, 0, {}, 0, 0, "-"
	for _, e in pairs(entrees) do
		n += 1
		if e.etat == "pret" then
			prets += 1
			somme += e.duree or 0
			if (e.duree or 0) > pire then pire, nomPire = e.duree, e.cle end
		elseif e.refus > 0 then
			table.insert(refusees, e.cle .. " x" .. e.refus)
		end
	end
	table.sort(refusees)
	return string.format("[TEXTURES] %d armes connues, %d prêtes (%.1f s en moyenne, la plus lente %s %.1f s), %d en cours, %d vues gardées, %d refusées : %s",
		n, prets, prets > 0 and somme / prets or 0, nomPire, pire, #enCours, #gardees, #refusees, table.concat(refusees, ", "))
end

return P
