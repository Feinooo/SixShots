--[[
	TEST_CAMERA_LOBBY.lua — script de TEST du pilote (PAS à installer dans le jeu).
	À coller dans execute_luau, datamodel « Client », PENDANT UN PLAY, quand le joueur est au lobby (pas en match, vitrine
	et caisses fermées), après avoir installé CameraLobby (voir PATCH.md).

	PARTIE A  balayage « physique » : pour chaque position de la liste, tous les cap (yaw) x toutes les hauteurs de vue,
	          zoom 20 : la position finale de la caméra (module CameraLobby.corriger, vrais rayons sur workspace.Lobby) doit
	          être : dans l'enceinte (rayon < mur - 0,2), entre y = 1,0 et 24,5, hors de toute pièce de collision, et le
	          trajet foyer -> caméra ne doit traverser aucune collision.
	PARTIE B  cas « saut » (foyer haut, caméra vers le plafond / le sol).
	PARTIE C  fluidité : orbite continue à 90 deg/s près des murs, vitesse de retour de la caméra (<= 45 studs/s).
	PARTIE D  de bout en bout (vraie caméra Roblox) : téléporte le perso, impose zoom 20 + une direction de vue, mesure la
	          vraie caméra, AVEC le module (doit être dedans) et, pour les 4 premiers cas, SANS (attribut
	          ReplicatedStorage.CameraLobbyOff = true : doit montrer le bug d'origine = caméra dehors). Restaure tout.
	Résultat : une chaîne « RESULTAT : PASS / FAIL » + le détail des défauts (positions repère lobby).

	Réglages en tête de script : E2E = true/false (partie D), YAWS_PAS (degrés).
	Hors Play (Edit), le script peut tourner sur un faux monde : shared.CAMTEST_MOCK = { M = module, monde = monde } (E2E coupé).
]]

local E2E = true
local YAWS_PAS = 20
local ELEVATIONS = { -80, -45, -15, 0, 15, 45, 80 }
local ZOOM = 20

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local joueur = Players.LocalPlayer

-- Tableau des distances d'enceinte (repère lobby, au pas de 1 degré, 0 = nord = -Z, 90 = est = +X), mesuré sur les
-- 163 collisions du lobby v5 : mur intérieur le plus lointain dans chaque direction (min 43,0 ; max 56,1)
local RW_TXT = "50.0,50.0,50.0,50.1,50.1,50.2,50.3,44.3,43.0,43.1,43.3,43.4,43.6,43.7,43.9,44.1,44.3,44.5,44.8,45.1,45.3,47.1,47.5,47.8,48.2,48.5,49.0,49.3,49.1,48.9,48.7,48.6,46.9,46.7,46.7,46.6,46.5,46.5,53.0,53.0,53.0,53.0,53.0,53.1,53.1,53.2,46.7,46.7,46.9,47.0,47.1,47.3,49.1,49.3,49.5,49.7,49.9,49.7,49.5,49.3,49.1,48.9,48.7,48.6,48.5,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.5,48.6,48.7,48.9,49.1,49.3,49.5,49.7,49.9,49.7,48.4,48.2,53.1,56.0,55.8,55.7,55.5,55.4,55.3,55.2,55.1,55.1,55.0,55.0,55.0,55.0,55.0,55.1,55.1,55.2,55.3,55.4,55.5,53.4,47.7,47.8,49.1,49.3,49.1,48.9,48.7,51.8,51.7,51.6,51.5,51.4,51.3,51.3,51.2,51.2,51.2,51.2,51.2,51.3,51.3,51.4,51.5,51.6,48.5,48.6,48.7,48.9,48.7,48.6,48.5,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.5,48.6,48.7,48.9,48.7,48.6,48.5,48.4,48.3,48.2,48.1,48.1,48.0,48.0,48.0,48.0,48.0,48.1,48.1,48.2,48.3,48.4,48.5,48.6,48.7,48.9,49.1,49.3,49.1,52.9,56.1,55.9,55.7,55.6,55.5,55.4,55.3,55.3,55.2,55.2,55.2,55.2,55.2,55.3,55.3,55.4,48.3,48.4,48.5,48.6,48.7,48.9,49.1,49.3,49.5,49.7,49.9,50.2,50.5,50.8,51.1,51.3,51.1,50.9,55.2,55.1,54.9,54.8,54.7,50.2,50.1,54.5,54.4,54.4,54.4,54.4,54.4,50.1,50.1,50.2,50.3,50.4,50.5,50.6,50.8,50.9,51.1,50.9,50.8,50.6,50.5,50.4,50.3,50.2,50.1,50.1,50.0,50.0,50.0,50.0,50.0,50.1,50.1,50.2,50.3,50.4,54.9,55.1,55.2,55.4,55.6,52.5,51.5,51.3,50.8,50.3,49.8,49.4,49.0,48.5,48.2,47.8,47.5,47.1,45.3,45.1,44.8,44.5,44.3,44.1,43.9,43.7,43.6,43.4,43.3,43.1,43.0,44.3,50.3,50.2,50.1,50.1,50.0,50.0"
local RW = {}
for v in string.gmatch(RW_TXT, "[^,]+") do RW[#RW + 1] = tonumber(v) end
assert(#RW == 360, "table RW : 360 valeurs attendues, trouvé " .. #RW)

-- Positions de test (repère lobby : x, z ; le sol sous chaque point est mesuré par un rayon). « a pied » = atteignable en
-- marchant depuis le centre (calcul sur grille de 1 stud, marge 1,1) ; les autres : téléporter.
local SPOTS = {
	-- 14 pans de mur (devant chacun, au plus près du mur atteignable)
	{ "PAN Jouer 357 = flanc O du portail", -4, -48 }, { "PAN Classe (alcove RANKED) 41-45", 31, -33 }, { "PAN Passe 72", 45, -13 },
	{ "PAN Boutique 102", 45, 9 }, { "PAN Podium 129", 35, 27 }, { "PAN T_Classe 150", 24, 40 }, { "PAN T_Kills 166", 9, 46 },
	{ "PAN T_Serie 180", -2, 46 }, { "PAN T_Victoires 194", -9, 46 }, { "PAN T_SuiteVictoires 210", -24, 40 },
	{ "PAN Fontaine 231", -36, 28 }, { "PAN Inventaire 260", -46, 9 }, { "PAN Caisses_O 289", -46, -16 }, { "PAN Caisses_N 316", -33, -36 },
	-- 18 coins / angles rentrants et sortants du mur
	{ "COIN 6 (flanc portail E)", 4, -48 }, { "COIN 27", 22, -42 }, { "COIN 56", 40, -27 },
	{ "COIN 93 (niche Boutique)", 47, 0 }, { "COIN 112", 43, 17 }, { "COIN 137", 36, 35 }, { "COIN 159", 17, 44 }, { "COIN 173", 8, 46 },
	{ "COIN 187", -8, 46 }, { "COIN 201", -17, 44 }, { "COIN 219", -30, 37 }, { "COIN 246 (niche Inventaire)", -43, 21 },
	{ "COIN 261", -47, 5 }, { "COIN 280", -49, -8 }, { "COIN 302 (arbre de Noel)", -31, -24 }, { "COIN 326 (Caisses_N)", -27, -42 },
	-- entre deux pans
	{ "ENTRE 15", 13, -41 }, { "ENTRE 90", 48, -2 }, { "ENTRE 120", 42, 27 }, { "ENTRE 240", -41, 24 }, { "ENTRE 270", -48, -2 },
	{ "ENTRE 340", -17, -41 },
	-- cas spéciaux
	{ "CENTRE / estrade", 0, 0 }, { "DEVANT portail PLAY", 0, -38 }, { "COULOIR portail (0)", 0, -46 }, { "COULOIR portail E", 3, -46 },
	{ "COULOIR portail O", -3, -46 }, { "FONTAINE", -33, 27 }, { "BOUTIQUE devant", 44, 10 }, { "PODIUM dessus (teleporter)", 37, 30 },
	{ "PODIUM pied", 35, 33 }, { "SOUS le dome, mur sud", 0, 40 }, { "MILIEU ouest", -20, -5 },
}

local MOCK = shared.CAMTEST_MOCK
local M, monde, pivot
if MOCK then
	M, monde = MOCK.M, MOCK.monde
	E2E = false
else
	local ok, mod = pcall(function() return require(joueur.PlayerScripts:WaitForChild("ClientLobby"):WaitForChild("CameraLobby")) end)
	if not ok then return "ECHEC : module CameraLobby introuvable sous PlayerScripts.ClientLobby (" .. tostring(mod) .. ")" end
	M = mod
	monde = M.creerMonde()
	if not monde then return "ECHEC : workspace.Lobby (v5) ou Collisions absent : le joueur est-il au lobby, lobby chargé ?" end
	if joueur:GetAttribute("EnArene") == true then return "ECHEC : joueur en match" end
end
pivot = monde.origine
local R = M.reglages
local out, fails = {}, {}
local function fmt(v) return string.format("(%.1f, %.1f, %.1f)", v.X, v.Y, v.Z) end
local function lobbyLocal(v) return pivot:PointToObjectSpace(v) end

local function rmax(x, z)
	local th = math.deg(math.atan2(x, -z)) % 360
	local i = math.floor(th)
	return math.max(RW[(i - 1) % 360 + 1], RW[i % 360 + 1], RW[(i + 1) % 360 + 1])
end

-- la position P (monde) est-elle valable pour la caméra ? nil = oui, sinon la raison
local function defaut(F, P)
	local l = lobbyLocal(P)
	if l.Y < 1.0 or l.Y > 24.5 then return string.format("hauteur y=%.1f hors [1 ; 24,5]", l.Y) end
	local r = math.sqrt(l.X * l.X + l.Z * l.Z)
	local rm = rmax(l.X, l.Z)
	if r > rm - 0.2 then return string.format("hors enceinte r=%.1f (mur %.1f)", r, rm) end
	if monde.dansSolide and monde.dansSolide(P) then return "dans une piece de collision" end
	if (P - F).Magnitude > 0.05 and monde.raycast(F, P - F) then return "le trajet foyer -> camera traverse une collision" end
	return nil
end

local function dirDe(yawDeg, elDeg)
	local phi, e = math.rad(yawDeg), math.rad(elDeg)
	return Vector3.new(math.cos(e) * math.sin(phi), math.sin(e), -math.cos(e) * math.cos(phi))
end

local function solSous(x, z) -- y local du sol sous (x, z), mesuré depuis y = 9
	local d = monde.raycast(pivot * Vector3.new(x, 9, z), Vector3.new(0, -20, 0))
	return d and (9 - d) or 0
end

---------------------------------------------------------------------------
-- PARTIE A : balayage
---------------------------------------------------------------------------
local totA, filetsA, mauvaisA, collee = 0, 0, 0, 0
local filetsListe = {}
for _, s in ipairs(SPOTS) do
	local gy = solSous(s[2], s[3])
	local F = pivot * Vector3.new(s[2], gy + 4.7, s[3])
	local dmin, mauv = 1e9, 0
	for yaw = 0, 359, YAWS_PAS do
		for _, el in ipairs(ELEVATIONS) do
			local u = pivot:VectorToWorldSpace(dirDe(yaw, el))
			local etat = M.nouvelEtat()
			local P = M.corriger(monde, etat, F, F + u * ZOOM, 1 / 60)
			totA += 1
			if etat.filetN > 0 then
				filetsA += 1
				if #filetsListe < 8 then filetsListe[#filetsListe + 1] = string.format("%s yaw %d el %d -> filet", s[1], yaw, el) end
			end
			local d = (P - F).Magnitude
			if d < dmin then dmin = d end
			if d < 2 then collee += 1 end
			local raison = defaut(F, P)
			if raison then
				mauvaisA += 1
				mauv += 1
				if #fails < 25 then fails[#fails + 1] = string.format("A  %s F%s yaw %d el %d : %s  P(lobby)=%s", s[1], fmt(lobbyLocal(F)), yaw, el, raison, fmt(lobbyLocal(P))) end
			end
		end
	end
	if mauv > 0 then out[#out + 1] = string.format("  %-34s %d defauts (distance foyer-camera mini %.1f)", s[1], mauv, dmin) end
	task.wait()
end
out[#out + 1] = string.format("PARTIE A : %d positions x %d configs = %d ; defauts %d ; filet de securite declenche %d ; configs ou la camera finit a < 2 studs de la tete : %d (%.0f %%)",
	#SPOTS, totA // #SPOTS, totA, mauvaisA, filetsA, collee, 100 * collee / math.max(totA, 1))
for _, f in ipairs(filetsListe) do out[#out + 1] = "  [info] " .. f end

---------------------------------------------------------------------------
-- PARTIE B : foyer haut (saut) et vues extrêmes
---------------------------------------------------------------------------
local totB, mauvaisB = 0, 0
for _, p in ipairs({ { 0, 0 }, { 20, 20 }, { -30, -5 }, { 0, -38 }, { 0, 40 } }) do
	local gy = solSous(p[1], p[2])
	local F = pivot * Vector3.new(p[1], gy + 11.7, p[2])
	for yaw = 0, 359, YAWS_PAS do
		for _, el in ipairs({ 80, 60, 30, 0, -30, -60, -80 }) do
			local u = pivot:VectorToWorldSpace(dirDe(yaw, el))
			local etat = M.nouvelEtat()
			local P = M.corriger(monde, etat, F, F + u * ZOOM, 1 / 60)
			totB += 1
			local raison = defaut(F, P)
			if raison then
				mauvaisB += 1
				if #fails < 25 then fails[#fails + 1] = string.format("B  saut (%d,%d) yaw %d el %d : %s  P(lobby)=%s", p[1], p[2], yaw, el, raison, fmt(lobbyLocal(P))) end
			end
		end
	end
	task.wait()
end
out[#out + 1] = string.format("PARTIE B (foyer haut, sauts) : %d configs ; defauts %d", totB, mauvaisB)

---------------------------------------------------------------------------
-- PARTIE C : fluidité en orbite (90 deg/s, 1/60 s)
---------------------------------------------------------------------------
local pireRetour, pireAller = 0, 0
for _, c in ipairs({ { 0, 46, 15 }, { -9, -41, 15 }, { 44, 10, 20 }, { -45, -15, 10 }, { 40, 30, 25 }, { 31, -33, 10 } }) do
	local gy = solSous(c[1], c[2])
	local F = pivot * Vector3.new(c[1], gy + 4.7, c[2])
	local etat, prec = M.nouvelEtat(), nil
	for i = 0, 480 do
		local u = pivot:VectorToWorldSpace(dirDe(i * 1.5, c[3]))
		local P = M.corriger(monde, etat, F, F + u * ZOOM, 1 / 60)
		local d = (P - F).Magnitude
		if prec then
			pireRetour = math.max(pireRetour, d - prec) -- camera qui s'eloigne (retour en douceur)
			pireAller = math.max(pireAller, prec - d) -- camera qui se rapproche (mur qui apparait : instantane)
		end
		prec = d
	end
end
out[#out + 1] = string.format("PARTIE C : retour max %.2f studs/image = %.0f studs/s (cible <= %.0f) ; rapprochement max %.1f studs/image (instantane voulu : sinon on verrait l'envers du mur)",
	pireRetour, pireRetour * 60, R.SORTIE_MAX, pireAller)
if pireRetour * 60 > R.SORTIE_MAX + 1 then fails[#fails + 1] = "C  retour de la camera trop brusque" end

---------------------------------------------------------------------------
-- PARTIE D : de bout en bout avec la vraie caméra Roblox
---------------------------------------------------------------------------
local mauvaisD = 0
if E2E then
	local cam = workspace.CurrentCamera
	local perso = joueur.Character
	local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
	if not (hrp and cam.CameraType == Enum.CameraType.Custom) or joueur:GetAttribute("VitrineOuverte") or joueur:GetAttribute("OuvertureCaisse") then
		out[#out + 1] = "PARTIE D : IGNOREE (pas de perso, ou camera non Custom, ou vitrine / caisses ouvertes)"
	else
		local depart = hrp.CFrame
		local zMin, zMax = joueur.CameraMinZoomDistance, joueur.CameraMaxZoomDistance
		local avantN = joueur:GetAttribute("CamLobbyFiletN") or 0
		joueur.CameraMaxZoomDistance = ZOOM
		joueur.CameraMinZoomDistance = ZOOM
		local function placer(x, z)
			local gy = solSous(x, z)
			hrp.CFrame = pivot * CFrame.new(x, gy + 3.2, z)
			hrp.AssemblyLinearVelocity = Vector3.zero
		end
		local function mesurer(x, z, yaw, el)
			placer(x, z)
			task.wait(0.4)
			for _ = 1, 14 do -- on impose la direction de vue (la camera de Roblox relit son propre CFrame a chaque image)
				local F2 = cam.Focus.Position
				local u = pivot:VectorToWorldSpace(dirDe(yaw, el))
				cam.CFrame = CFrame.lookAt(F2 + u * ZOOM, F2)
				game:GetService("RunService").RenderStepped:Wait()
			end
			task.wait(0.25)
			return cam.CFrame.Position, cam.Focus.Position
		end
		local CAS = { -- { nom, x, z, yaw, el } : yaw = cap (0 nord, 90 est) du foyer VERS la camera
			{ "T_Serie vers le mur sud, bas", -2, 46, 180, 10 }, { "T_Serie vers le mur sud, haut", -2, 46, 180, 60 }, { "Caisses_O vers l'ouest", -46, -16, 289, 15 },
			{ "Inventaire vers la niche", -46, 9, 260, 5 }, { "Boutique vers l'est", 45, 9, 102, 10 }, { "Podium (barre y 17 au-dessus)", 35, 33, 129, 70 },
			{ "Centre, vue sous le sol", 0, 0, 0, -60 }, { "Centre, vue au plafond", 0, 0, 90, 80 }, { "Flanc portail E", 4, -48, 6, 10 },
			{ "Fontaine vers le mur", -33, 27, 231, 15 }, { "Alcove RANKED", 31, -33, 41, 10 }, { "Niche boutique, coin", 47, 0, 93, 0 },
		}
		for i, c in ipairs(CAS) do
			if i <= 4 then -- AVANT : module coupe, doit reproduire le bug (info seulement)
				ReplicatedStorage:SetAttribute("CameraLobbyOff", true)
				local P, F = mesurer(c[2], c[3], c[4], c[5])
				ReplicatedStorage:SetAttribute("CameraLobbyOff", nil)
				local r = defaut(F, P)
				out[#out + 1] = string.format("  D AVANT %-32s : %s", c[1], r and ("DEHORS / invalide (" .. r .. ") <- bug d'origine reproduit") or "dedans (le bug ne se voit pas dans ce cas)")
			end
			local P, F = mesurer(c[2], c[3], c[4], c[5])
			local r = defaut(F, P)
			if r then
				mauvaisD += 1
				fails[#fails + 1] = string.format("D  %s : %s  P(lobby)=%s foyer=%s", c[1], r, fmt(lobbyLocal(P)), fmt(lobbyLocal(F)))
			end
			out[#out + 1] = string.format("  D AVEC  %-32s : %s (foyer-camera %.1f)", c[1], r and ("DEFAUT : " .. r) or "ok", (P - F).Magnitude)
		end
		-- on remet tout
		ReplicatedStorage:SetAttribute("CameraLobbyOff", nil)
		joueur.CameraMinZoomDistance, joueur.CameraMaxZoomDistance = zMin, zMax
		hrp.CFrame = depart
		local apresN = joueur:GetAttribute("CamLobbyFiletN") or 0
		out[#out + 1] = string.format("PARTIE D : %d cas, defauts %d ; filet de securite declenche pendant D : %d fois (CamLobbyFiletN %d -> %d)", #CAS, mauvaisD, apresN - avantN, avantN, apresN)
	end
end

local ok = (mauvaisA + mauvaisB + mauvaisD == 0) and (pireRetour * 60 <= R.SORTIE_MAX + 1)
local texte = table.concat(out, "\n")
if #fails > 0 then texte = texte .. "\nDEFAUTS (max 25) :\n  " .. table.concat(fails, "\n  ") end
return texte .. "\nRESULTAT : " .. (ok and "PASS" or "FAIL")
