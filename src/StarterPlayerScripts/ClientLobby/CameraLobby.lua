--[[
	SIX SHOTS — CAMÉRA DU LOBBY (ModuleScript « CameraLobby », enfant de StarterPlayerScripts.ClientLobby) — 2026-12-18
	Mission FIN DE PARTIE, chantier « caméra du lobby » (docs/fin_de_partie/camera_lobby/).

	LE PROBLÈME (clip du user : « quand je dézoome ma caméra, je peux voir en dehors du lobby ») : la caméra du lobby est la
	caméra normale de Roblox (type Custom, zoom max 20). Son « Popper » ne tient pour obstacle qu'une pièce OPAQUE
	(Transparency < 0,25) ET solide (CanCollide). Or tout le décor VISIBLE du lobby v5 a CanCollide = false et
	CanQuery = false, et les vraies collisions (workspace.Lobby.Collisions : murs, sol, dôme, couvercle) sont INVISIBLES
	(Transparency = 1) : le Popper ne voit rien, la caméra traverse murs, sol et dôme et montre le dehors / le dessous.

	LA SOLUTION : un « Popper maison » qui tourne juste APRÈS la caméra de Roblox (RenderPriority.Camera + 4), seulement au
	lobby. La caméra de Roblox calcule sa position comme d'habitude (zoom, rotation, souris, tactile) ; ce module regarde
	le trajet foyer (tête du perso) -> caméra et le raccourcit si besoin, SANS changer l'orientation (la caméra de Roblox
	relit son propre CFrame à l'image suivante : le sens de la vue reste celui du joueur). Trois couches :
	  1. OCCLUSION : 5 rayons (un central + 4 décalés de 0,7 autour) du foyer vers la caméra, sur les collisions du lobby
	     SEULEMENT (liste blanche = workspace.Lobby.Collisions), avec une marge de 0,8 devant la surface (les reliefs sans
	     collision du décor sortent jusqu'à 0,6). On ne s'arrête donc ni sur le perso, ni sur les autres joueurs.
	     Pourquoi des rayons et pas un Spherecast : un tir de forme IGNORE les pièces qu'il chevauche au départ (doc) :
	     un perso collé au mur laisserait passer la caméra derrière ; le rayon central, lui, touche toujours.
	  2. ENVELOPPE DE SECOURS (calcul pur, ne dépend d'aucune pièce) : la caméra reste entre le sol (y >= 1,2) et sous la
	     couronne du dôme (y <= 24,0), et à moins de 56,5 du centre (les murs les plus profonds, niche boutique, sont à 56).
	  3. FILET DE SÉCURITÉ : la position FINALE de la caméra doit être « saine » : (a) 14 rayons (6 axes + 8 diagonales,
	     400 studs) sur les collisions : si UN seul s'échappe, la caméra est dehors, dans l'épaisseur d'un mur ou sous le sol ;
	     (b) elle n'est dans aucune pièce de collision (à 0,1 près). Sinon elle est ramenée vers le perso jusqu'au dernier
	     point sain. N'agit que si le foyer, lui, est sain (sinon filet coupé), seulement si Collisions est chargé
	     (>= 120 pièces : jamais de faux positif pendant le streaming), et seulement pour le lobby v5.
	CONFORT : la caméra se rapproche IMMÉDIATEMENT quand un obstacle apparaît (sinon on verrait le mur de l'intérieur) et
	REVIENT en douceur (~0,3 s, 45 studs/s au plus) quand il disparaît. Sans obstacle, ce module ne change rien du tout (la caméra de Roblox
	garde son lissage de zoom). Pas de recadrage automatique, pas de zoom max changé.

	QUAND IL AGIT : seulement au lobby (ReplicatedStorage.LobbyMonde vrai, joueur.EnArene faux), caméra de type Custom
	suivant le Humanoid du perso, ni vitrine (VitrineOuverte) ni ouverture des caisses (OuvertureCaisse) ouvertes, foyer à
	l'intérieur du volume du lobby. Sinon il ne touche à rien (caméra Scriptable des matchs / de la vitrine / des caisses /
	du podium : intactes). Aucun décor du lobby n'est modifié ni déplacé : on lit seulement workspace.Lobby.

	MOBILE : même caméra Roblox (pouce / pincement), même correction ; coût par image : 19 rayons + 1 requête de volume
	(quelques dizaines de microsecondes), rien d'autre.
	TEST : M.creerMonde(), M.nouvelEtat(), M.corriger(monde, etat, foyer, camera, dt), M.sain(monde, point) : fonctions
	utilisables depuis la ligne de commande en Play (voir TEST_CAMERA_LOBBY.lua). Interrupteur de test : attribut
	ReplicatedStorage « CameraLobbyOff » = true (la caméra de Roblox reste seule : comparer avant / après).
	Attributs locaux du joueur, pour le pilote : CamLobbyFiletN (nombre de fois où le filet 3 a dû agir), CamLobbyFiletPos
	(dernière position, repère du lobby).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local joueur = Players.LocalPlayer

local M = {}

---------------------------------------------------------------------------
-- RÉGLAGES (repère du lobby : origine = centre du dessus du sol, y vers le haut ; le modèle posé par LobbyMonde)
---------------------------------------------------------------------------
local R = {
	ACTIF = true,         -- false = module coupé (la caméra de Roblox reste seule)
	MARGE = 0.8,          -- distance gardée devant une surface (studs)
	DECALAGE = 0.7,       -- les 4 rayons décalés autour du rayon central (comme les coins du plan proche du Popper)
	Y_MIN = 1.2,          -- plancher de la caméra (le sol fait 0, le rond du centre 1,05)
	Y_MAX = 24.0,         -- plafond : la couronne du dôme est à 25,55 (le bandeau vitré va de 20 à 26)
	RAYON_MAX = 56.5,     -- plus loin du centre = dehors (RAYON_DEHORS du serveur = 57)
	SORTIE = 5.0,         -- vitesse du retour de la caméra après un obstacle (1/s : ~0,3 s)
	SORTIE_MIN = 8.0,     -- ... au moins 8 studs/s (pour finir sans traîner)
	SORTIE_MAX = 45.0,    -- ... et au plus 45 studs/s (jamais de coup de zoom brutal)
	FILET = true,         -- couche 3 (rayons d'enfermement + « pas dans une pièce de collision »)
	FILET_PORTEE = 400,
	DANS_SOLIDE = 0.1,    -- la caméra à moins de 0,1 d'une pièce de collision (ou dedans) = position invalide
	FILET_SEUIL_PIECES = 120, -- le filet ne s'arme que si Collisions a au moins ce nombre de pièces (163 au lobby v5)
	FOYER_MAX_ECART = 12, -- le foyer doit être à moins de 12 studs du HumanoidRootPart (sinon : image ignorée)
	VOLUME_Y = { -6, 30 },   -- le foyer doit être dans ce volume (repère lobby) : y entre -6 et 30, r < RAYON_MAX
}
M.reglages = R

---------------------------------------------------------------------------
-- CŒUR (calculs purs : un « monde » = { origine = CFrame, raycast = f(origine, direction) -> distance | nil, filet = bool })
---------------------------------------------------------------------------
local D = 1 / math.sqrt(3)
local DIRS_FILET = {
	Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0), Vector3.new(0, 1, 0), Vector3.new(0, -1, 0), Vector3.new(0, 0, 1), Vector3.new(0, 0, -1),
	Vector3.new(D, D, D), Vector3.new(D, D, -D), Vector3.new(D, -D, D), Vector3.new(D, -D, -D),
	Vector3.new(-D, D, D), Vector3.new(-D, D, -D), Vector3.new(-D, -D, D), Vector3.new(-D, -D, -D),
}

function M.nouvelEtat()
	return { pop = 0, filetN = 0 }
end

-- couche 2 : plus grande distance (<= d) le long de u depuis le foyer F (monde) sans sortir de l'enveloppe
local function limiteEnveloppe(monde, F, u, d)
	local o = monde.origine
	local lF = o:PointToObjectSpace(F)
	local lu = o:VectorToObjectSpace(u)
	local t = d
	if lu.Y > 1e-6 and lF.Y < R.Y_MAX then t = math.min(t, (R.Y_MAX - lF.Y) / lu.Y) end
	if lu.Y < -1e-6 and lF.Y > R.Y_MIN then t = math.min(t, (R.Y_MIN - lF.Y) / lu.Y) end
	local a = lu.X * lu.X + lu.Z * lu.Z
	if a > 1e-9 then
		local b = lF.X * lu.X + lF.Z * lu.Z
		local c = lF.X * lF.X + lF.Z * lF.Z - R.RAYON_MAX * R.RAYON_MAX
		if c < 0 then
			local disc = b * b - a * c
			if disc > 0 then t = math.min(t, (-b + math.sqrt(disc)) / a) end
		end
	end
	return math.max(t, 0)
end

-- couche 1 : 5 rayons foyer -> caméra sur les collisions
local function limiteCollisions(monde, F, u, d)
	local droite = u:Cross(Vector3.yAxis)
	if droite.Magnitude < 1e-3 then droite = u:Cross(Vector3.xAxis) end
	droite = droite.Unit
	local haut = droite:Cross(u)
	local dir = u * (d + R.MARGE + 0.05)
	local dec = R.DECALAGE
	local t = d
	for i = 1, 5 do
		local o = F
		if i == 2 then o = F + droite * dec elseif i == 3 then o = F - droite * dec
		elseif i == 4 then o = F + haut * dec elseif i == 5 then o = F - haut * dec end
		local dist = monde.raycast(o, dir)
		if dist and dist - R.MARGE < t then t = dist - R.MARGE end
	end
	return math.max(t, 0)
end

-- couche 3 : la position p est-elle SAINE ? (1) enfermée : aucun des 14 rayons ne s'échappe (sinon : dehors, dans
-- l'épaisseur d'un mur, sous le sol) ; (2) pas dans une pièce de collision (monde.dansSolide, facultatif)
local function sain(monde, p)
	local portee = R.FILET_PORTEE
	for i = 1, #DIRS_FILET do
		if not monde.raycast(p, DIRS_FILET[i] * portee) then return false end
	end
	if monde.dansSolide and monde.dansSolide(p) then return false end
	return true
end
M.sain = sain

-- plus grande distance sûre (position saine) le long de u, sachant que dEchec ne l'est pas et que le foyer l'est
local function distanceSure(monde, F, u, dEchec)
	local lo, hi = 0, dEchec
	for i = 7, 1, -1 do
		local t = dEchec * i / 8
		if sain(monde, F + u * t) then
			lo, hi = t, dEchec * (i + 1) / 8
			break
		end
		hi = t
	end
	for _ = 1, 4 do
		local mid = (lo + hi) * 0.5
		if sain(monde, F + u * mid) then lo = mid else hi = mid end
	end
	return math.max(lo - R.MARGE, 0)
end

-- La correction. F = foyer (monde), C = position voulue par la caméra de Roblox (monde), dt = durée de l'image.
-- Renvoie la position à donner à la caméra (monde), et un texte de diagnostic (« libre », « rayons », « enveloppe »,
-- « filet »). Sans effet (renvoie C) si le foyer n'est pas dans le volume du lobby.
function M.corriger(monde, etat, F, C, dt)
	local V = C - F
	local d = V.Magnitude
	if d < 0.05 then
		etat.pop = 0
		return C, "libre"
	end
	local lF = monde.origine:PointToObjectSpace(F)
	if lF.Y < R.VOLUME_Y[1] or lF.Y > R.VOLUME_Y[2] or lF.X * lF.X + lF.Z * lF.Z >= R.RAYON_MAX * R.RAYON_MAX then
		etat.pop = 0
		return C, "hors"
	end
	local u = V / d
	local dEnv = limiteEnveloppe(monde, F, u, d)
	local dCol = limiteCollisions(monde, F, u, d)
	local dMax = math.min(dEnv, dCol)
	local pop = d - dMax
	local raison = "libre"
	if pop > 1e-3 then raison = (dEnv < dCol) and "enveloppe" or "rayons" end
	-- instantané quand ça se rapproche, doux quand ça s'éloigne
	local ancien = math.min(etat.pop, d)
	if pop >= ancien then
		etat.pop = pop
	else
		local k = 1 - math.exp(-dt * R.SORTIE)
		local pas = math.max((ancien - pop) * k, math.min(ancien - pop, R.SORTIE_MIN * dt))
		pas = math.min(pas, R.SORTIE_MAX * dt)
		etat.pop = math.max(pop, ancien - pas)
	end
	local dFinal = math.max(d - etat.pop, 0)
	local P = F + u * dFinal
	-- filet : la position finale doit être saine
	if R.FILET and monde.filet and not sain(monde, P) then
		if sain(monde, F) then
			local dSur = distanceSure(monde, F, u, dFinal)
			etat.pop = d - dSur
			P = F + u * dSur
			etat.filetN += 1
			raison = "filet"
			etat.dernierFiletPos = monde.origine:PointToObjectSpace(P)
		end
	end
	return P, raison
end

---------------------------------------------------------------------------
-- COLLE AVEC LE JEU
---------------------------------------------------------------------------
local E = { monde = nil, etat = M.nouvelEtat(), prochain = 0, avert = 0, avertRepere = false }

-- le « monde » du lobby installé (workspace.Lobby, posé par LobbyMonde) ; nil tant que les collisions ne sont pas là
function M.creerMonde()
	local lobby = workspace:FindFirstChild("Lobby")
	if not (lobby and lobby:IsA("Model")) then return nil end
	local col = lobby:FindFirstChild("Collisions")
	if not col then return nil end
	-- les valeurs (plafond 24, rayon 56,5...) sont celles du lobby v5 ; le lobby v4 de secours n'est pas touché
	if (tonumber(lobby:GetAttribute("VersionLobby")) or 4) < 5 then return nil end
	local origine = lobby:GetPivot()
	-- contrôle du repère : le sol de la place (Col_pierre) est à (0, -1 ou 0,5, 0 ou 2) dans le repère du lobby
	local sol = col:FindFirstChild("Col_pierre")
	if sol then
		local l = origine:PointToObjectSpace(sol.Position)
		if math.abs(l.X) > 4 or math.abs(l.Z) > 5 or l.Y < -2 or l.Y > 2 then
			if not E.avertRepere then
				E.avertRepere = true
				warn("[CAMERA LOBBY] repère du lobby inattendu (sol en " .. tostring(l) .. ") : module coupé")
			end
			return nil
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { col }
	params.IgnoreWater = true
	local monde = { lobby = lobby, col = col, origine = origine, filet = false }
	function monde.raycast(o, d)
		local r = workspace:Raycast(o, d, params)
		return r and r.Distance
	end
	-- le point p est-il dans (ou à moins de DANS_SOLIDE d') une pièce de collision ? Candidates par boîtes englobantes
	-- (GetPartBoundsInRadius), puis test exact : bloc / cylindre (axe local X) / sphère.
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { col }
	function monde.dansSolide(p)
		local m = R.DANS_SOLIDE
		for _, piece in ipairs(workspace:GetPartBoundsInRadius(p, m + 0.3, op)) do
			local lo = piece.CFrame:PointToObjectSpace(p)
			local h = piece.Size * 0.5
			local forme = piece:IsA("Part") and piece.Shape or Enum.PartType.Block
			if forme == Enum.PartType.Cylinder then
				if math.abs(lo.X) <= h.X + m and math.sqrt(lo.Y * lo.Y + lo.Z * lo.Z) <= h.Y + m then return true end
			elseif forme == Enum.PartType.Ball then
				if lo.Magnitude <= h.X + m then return true end
			elseif math.abs(lo.X) <= h.X + m and math.abs(lo.Y) <= h.Y + m and math.abs(lo.Z) <= h.Z + m then
				return true
			end
		end
		return false
	end
	monde.filet = #col:GetChildren() >= R.FILET_SEUIL_PIECES
	return monde
end

local function peutAgir(cam)
	if not R.ACTIF or not joueur then return false end
	if joueur:GetAttribute("EnArene") == true then return false end
	if ReplicatedStorage:GetAttribute("LobbyMonde") ~= true then return false end
	-- interrupteur de test (en Play, ligne de commande Client : ReplicatedStorage:SetAttribute("CameraLobbyOff", true))
	if ReplicatedStorage:GetAttribute("CameraLobbyOff") == true then return false end
	if joueur:GetAttribute("VitrineOuverte") == true or joueur:GetAttribute("OuvertureCaisse") == true then return false end
	if cam.CameraType ~= Enum.CameraType.Custom then return false end
	local hum = cam.CameraSubject
	local perso = joueur.Character
	return hum ~= nil and perso ~= nil and hum:IsA("Humanoid") and hum.Parent == perso
end

local function surImage(dt)
	local cam = workspace.CurrentCamera
	if not cam or not peutAgir(cam) then
		E.etat.pop = 0
		return
	end
	-- (re)trouve le lobby, au plus une fois par seconde
	local now = os.clock()
	local monde = E.monde
	if monde and (not monde.lobby.Parent or not monde.col.Parent) then
		monde = nil
		E.monde = nil
	end
	if not monde or now >= E.prochain then
		E.prochain = now + 1
		if monde and workspace:FindFirstChild("Lobby") == monde.lobby and monde.col.Parent then
			monde.filet = #monde.col:GetChildren() >= R.FILET_SEUIL_PIECES
			monde.origine = monde.lobby:GetPivot()
		else
			monde = M.creerMonde()
			E.monde = monde
		end
	end
	if not monde then
		E.etat.pop = 0
		return
	end
	local hum = cam.CameraSubject
	local hrp = hum and hum.RootPart
	local F = cam.Focus.Position
	if not hrp or (F - hrp.Position).Magnitude > R.FOYER_MAX_ECART then
		E.etat.pop = 0
		return
	end
	local cf = cam.CFrame
	local avantN = E.etat.filetN
	local P, raison = M.corriger(monde, E.etat, F, cf.Position, math.min(dt, 0.1))
	if (P - cf.Position).Magnitude > 1e-4 then
		cam.CFrame = cf + (P - cf.Position) -- même orientation, position raccourcie le long du trajet foyer -> caméra
	end
	if E.etat.filetN ~= avantN then
		joueur:SetAttribute("CamLobbyFiletN", E.etat.filetN)
		joueur:SetAttribute("CamLobbyFiletPos", E.etat.dernierFiletPos)
		if E.avert < 3 then
			E.avert += 1
			warn(string.format("[CAMERA LOBBY] filet de secours : la caméra allait dehors (repère lobby %s) ; les rayons d'occlusion n'ont pas suffi",
				tostring(E.etat.dernierFiletPos)))
		end
	end
end

function M.init(ctx)
	if not joueur then return end
	RunService:BindToRenderStep("SixShotsCameraLobby", Enum.RenderPriority.Camera.Value + 4, surImage)
end

return M
