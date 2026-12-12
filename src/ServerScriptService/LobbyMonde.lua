--[[
	SIX SHOTS — LE LOBBY OÙ L'ON MARCHE, côté serveur (ModuleScript, ServerScriptService.LobbyMonde) — 2026-12-11
	Installe le modèle ServerStorage.MapLobby (fait dans Blender : blender/lobby/monde, docs/lobby/CONTRAT_LOBBY_MONDE.md)
	à la place de l'ancienne zone d'attente (CONFIG.PARC), écrit les ENSEIGNES (SurfaceGui, texte net), les 5
	TABLEAUX DES CLASSEMENTS (top 10, mis à jour avec les classements), pose les INVITES des zones (ProximityPrompt :
	le client ouvre le bon menu) et donne les points d'apparition. Sans MapLobby : rien ne change (ancien menu).
	(2026-12-12, LOBBY v2) Les TABLEAUX (top 100 qui défilent + la ligne du joueur), l'enseigne RANKED (compte à
	rebours) et les grands ÉCRANS (Ecran_*) sont dessinés CÔTÉ CLIENT (ClientLobby/Monde.lua) : le serveur ne les dessine
	plus. Enseignes en Fredoka One (police unique des menus, DA d'Arène).
	Marqueurs (dossier Marqueurs du modèle, Parts invisibles) : Marqueur_Spawn_i, Marqueur_Zone_<Zone>,
	Portail_Jouer / Portail_Classe, Enseigne_<Zone>, Tableau_<Type>, Socle_Caisse_<id>, Deco_Caisse_i, Presentoir_Arme.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))

local M = {}
M.installe = false
local ctx
local modele, marqueurs
local spawns = {}
local tableaux = {}
-- (2026-12-12, LOBBY v2) tableaux des classements et enseigne RANKED dessinés par le client (Monde.lua)
M.TABLEAUX_CLIENT = true
local DESSINE_PAR_CLIENT = { Enseigne_Classe = true }

-- textes des enseignes (anglais) et couleur d'accent de chaque zone
M.ZONES = {
	Jouer = { texte = "PLAY", sous = "Normal match", couleur = Color3.fromRGB(255, 132, 0), panneau = nil },
	Classe = { texte = "RANKED", sous = "1 vs 1 duels", couleur = Color3.fromRGB(150, 80, 255), panneau = "classe" },
	Caisses = { texte = "CRATES", sous = "Open crates, win skins", couleur = Color3.fromRGB(255, 202, 24), panneau = "caisses" },
	Inventaire = { texte = "INVENTORY", sous = "Pick your Sheriff and knife", couleur = Color3.fromRGB(56, 204, 255), panneau = "inventaire" },
	Passe = { texte = "BATTLE PASS", sous = "Play to unlock rewards", couleur = Color3.fromRGB(255, 196, 60), panneau = "passe" },
	Boutique = { texte = "SHOP", sous = "Coins, Premium Pass, offers", couleur = Color3.fromRGB(40, 225, 105), panneau = "boutique" },
	Recompenses = { texte = "DAILY REWARDS", sous = "A gift every day", couleur = Color3.fromRGB(255, 56, 72), panneau = "connexion" },
	Classements = { texte = "LEADERBOARDS", sous = "The best players", couleur = Color3.fromRGB(70, 140, 255), panneau = "classements" },
	Reglages = { texte = "SETTINGS", sous = "Controls, sensitivity, sound", couleur = Color3.fromRGB(164, 176, 202), panneau = "reglages" },
	Titre = { texte = "SIXSHOT REVOLVERS", sous = nil, couleur = Color3.fromRGB(255, 202, 24) },
}
local TABLEAUX = {
	Classe = { titre = "RANKED", type = "classe", couleur = Color3.fromRGB(150, 80, 255) },
	Kills = { titre = "KILLS", type = "kills", couleur = Color3.fromRGB(255, 56, 72) },
	Serie = { titre = "BEST STREAK", type = "serie", couleur = Color3.fromRGB(255, 132, 0) },
	Victoires = { titre = "WINS", type = "victoiresTotal", couleur = Color3.fromRGB(255, 202, 24) },
	SuiteVictoires = { titre = "WIN STREAK", type = "victoires", couleur = Color3.fromRGB(40, 225, 105) },
}

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function contour(o, ep)
	return nouveau("UIStroke", { Thickness = ep or 3, Color = Color3.new(0, 0, 0), LineJoinMode = Enum.LineJoinMode.Round }, o)
end

-- SurfaceGui sur la face avant d'un marqueur (taille en studs = taille de la Part)
local function surface(part, ppm)
	return nouveau("SurfaceGui", { Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
		PixelsPerStud = ppm or 40, LightInfluence = 0, Brightness = 1.6, AlwaysOnTop = false, MaxDistance = 400 }, part)
end

local function enseigne(part, def)
	local g = surface(part, 32)
	local fond = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(18, 22, 34), BackgroundTransparency = 0.05, BorderSizePixel = 0 }, g)
	nouveau("UICorner", { CornerRadius = UDim.new(0.08, 0) }, fond)
	nouveau("UIStroke", { Thickness = 10, Color = def.couleur, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, fond)
	local hautTitre = def.sous and 0.66 or 0.9
	local t = nouveau("TextLabel", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, def.sous and 0.08 or 0.05),
		Size = UDim2.fromScale(0.9, hautTitre), BackgroundTransparency = 1, Text = def.texte, TextScaled = true,
		Font = Enum.Font.FredokaOne, TextColor3 = Color3.new(1, 1, 1) }, fond)
	contour(t, 4)
	if def.sous then
		local s = nouveau("TextLabel", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.94), Size = UDim2.fromScale(0.86, 0.22),
			BackgroundTransparency = 1, Text = string.upper(def.sous), TextScaled = true, Font = Enum.Font.FredokaOne, TextColor3 = def.couleur }, fond)
		contour(s, 2)
	end
end

-- tableau des classements : titre + 10 lignes (remplies par majTableaux)
local function tableau(part, def)
	local g = surface(part, 30)
	local fond = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(18, 22, 34), BorderSizePixel = 0 }, g)
	nouveau("UICorner", { CornerRadius = UDim.new(0.04, 0) }, fond)
	nouveau("UIStroke", { Thickness = 8, Color = def.couleur, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, fond)
	local titre = nouveau("TextLabel", { Position = UDim2.fromScale(0.05, 0.02), Size = UDim2.fromScale(0.9, 0.1), BackgroundTransparency = 1,
		Text = def.titre, TextScaled = true, Font = Enum.Font.GothamBlack, TextColor3 = def.couleur }, fond)
	contour(titre, 3)
	nouveau("TextLabel", { Position = UDim2.fromScale(0.05, 0.115), Size = UDim2.fromScale(0.9, 0.04), BackgroundTransparency = 1,
		Text = "TOP 10  -  ALL SERVERS", TextScaled = true, Font = Enum.Font.GothamBold, TextColor3 = Color3.fromRGB(164, 176, 202) }, fond)
	local lignes = {}
	for i = 1, 10 do
		local y = 0.17 + (i - 1) * 0.081
		local l = nouveau("Frame", { Position = UDim2.fromScale(0.04, y), Size = UDim2.fromScale(0.92, 0.072),
			BackgroundColor3 = (i % 2 == 0) and Color3.fromRGB(27, 33, 50) or Color3.fromRGB(34, 41, 62), BorderSizePixel = 0 }, fond)
		nouveau("UICorner", { CornerRadius = UDim.new(0.2, 0) }, l)
		local couleurRang = (i == 1 and Color3.fromRGB(255, 202, 24)) or (i == 2 and Color3.fromRGB(205, 214, 228))
			or (i == 3 and Color3.fromRGB(214, 140, 80)) or Color3.new(1, 1, 1)
		local r = nouveau("TextLabel", { Position = UDim2.fromScale(0.02, 0.1), Size = UDim2.fromScale(0.13, 0.8), BackgroundTransparency = 1,
			Text = tostring(i), TextScaled = true, Font = Enum.Font.GothamBlack, TextColor3 = couleurRang }, l)
		contour(r, 2)
		local n = nouveau("TextLabel", { Position = UDim2.fromScale(0.17, 0.15), Size = UDim2.fromScale(0.5, 0.7), BackgroundTransparency = 1,
			Text = "-", TextScaled = true, Font = Enum.Font.GothamBold, TextColor3 = Color3.new(1, 1, 1), TextXAlignment = Enum.TextXAlignment.Left }, l)
		local v = nouveau("TextLabel", { Position = UDim2.fromScale(0.68, 0.15), Size = UDim2.fromScale(0.3, 0.7), BackgroundTransparency = 1,
			Text = "", TextScaled = true, Font = Enum.Font.GothamBlack, TextColor3 = def.couleur, TextXAlignment = Enum.TextXAlignment.Right }, l)
		lignes[i] = { nom = n, valeur = v }
	end
	tableaux[def.type] = lignes
end

function M.majTableaux(cache)
	if M.TABLEAUX_CLIENT then return end -- (2026-12-12) dessinés par le client (top 100)
	for type, lignes in pairs(tableaux) do
		local liste = cache[type] or {}
		for i = 1, 10 do
			local e = liste[i]
			lignes[i].nom.Text = e and tostring(e.n) or "-"
			if e and type == "classe" then
				local r = C.rangDe(e.v)
				lignes[i].valeur.Text = C.formater(e.v)
				lignes[i].valeur.TextColor3 = r.couleur
			else
				lignes[i].valeur.Text = e and C.formater(e.v) or ""
			end
		end
	end
end

-- point d'apparition au hasard (CFrame) ; nil = pas de lobby (ancienne zone d'attente)
function M.apparition()
	if not M.installe or #spawns == 0 then return nil end
	local m = spawns[math.random(1, #spawns)]
	return m.CFrame + Vector3.new(math.random(-10, 10) / 10, 3.2, math.random(-10, 10) / 10)
end

function M.init(contexte)
	ctx = contexte
	local source = ServerStorage:FindFirstChild("MapLobby")
	if not source then
		ReplicatedStorage:SetAttribute("LobbyMonde", false)
		return
	end
	modele = source:Clone()
	modele.Name = "Lobby"
	modele:PivotTo(CFrame.new(ctx.CONFIG.PARC))
	modele.Parent = workspace
	marqueurs = modele:FindFirstChild("Marqueurs")
	if not marqueurs then
		warn("[LOBBY] MapLobby sans dossier Marqueurs")
		marqueurs = Instance.new("Folder")
	end
	for _, p in ipairs(marqueurs:GetChildren()) do
		if p:IsA("BasePart") then
			p.Transparency = 1
			p.CanCollide, p.CanQuery, p.CanTouch, p.Anchored = false, false, false, true
			local nom = p.Name
			if string.sub(nom, 1, 15) == "Marqueur_Spawn_" then
				table.insert(spawns, p)
			elseif string.sub(nom, 1, 14) == "Marqueur_Zone_" then
				-- (2026-12-12, LOBBY v3) plus AUCUNE invite « E » dans le lobby (demande du user) : les menus s'ouvrent
				-- par la barre du bas, et pour BOUTIQUE / INVENTAIRE / PASSE / CAISSES en marchant sur le rond au sol
				-- devant le stand (côté client : ClientLobby/Zones.lua)
			elseif string.sub(nom, 1, 9) == "Enseigne_" then
				local def = M.ZONES[string.sub(nom, 10)]
				if def and not DESSINE_PAR_CLIENT[nom] then enseigne(p, def) end
			elseif string.sub(nom, 1, 8) == "Tableau_" and not M.TABLEAUX_CLIENT then
				local def = TABLEAUX[string.sub(nom, 9)]
				if def then tableau(p, def) end
			end
		end
	end
	M.installe = #spawns > 0
	ReplicatedStorage:SetAttribute("LobbyMonde", M.installe)
	-- (2026-12-12, LOBBY v2) grille d'or qui ferme la porte RANKED (pièces avec Zone ou Secteur = « Grille ») : elle
	-- disparaît quand le classé ouvre (C.CLASSE.OUVERTURE ; dans Studio, l'essai OuvertureClasseTest compte aussi)
	local grille = {}
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and (d:GetAttribute("Zone") == "Grille" or d:GetAttribute("Secteur") == "Grille") then
			table.insert(grille, { p = d, t = d.Transparency, c = d.CanCollide, q = d.CanQuery })
		end
	end
	if #grille > 0 then
		local studio = game:GetService("RunService"):IsStudio()
		local etat = nil
		local function majGrille()
			local essai = studio and ReplicatedStorage:GetAttribute("OuvertureClasseTest")
			local ouvert = os.time() >= (tonumber(essai) or C.classeOuverture())
			if ouvert == etat then return end
			etat = ouvert
			for _, g in ipairs(grille) do
				g.p.Transparency = ouvert and 1 or g.t
				g.p.CanCollide = (not ouvert) and g.c
				g.p.CanQuery = (not ouvert) and g.q
			end
		end
		majGrille()
		ReplicatedStorage:GetAttributeChangedSignal("OuvertureClasseTest"):Connect(majGrille)
		task.spawn(function()
			while modele and modele.Parent do
				task.wait(5)
				majGrille()
			end
		end)
	end
	-- (2026-12-12, LOBBY v4) PORTAIL PLAY FERMÉ tant qu'aucune partie n'est lancée (demande du user) : une barrière
	-- invisible bouche l'ouverture et devient SOLIDE hors match (attente, vote, fin) ; pendant le match elle s'efface
	-- et le passage fait rejoindre la partie (côté client : Zones -> Hud.entrerPortail). Pièce Portail_Jouer_Barriere
	-- du lobby v4 ; secours (lobby v3) : construite sur le plan Portail_Jouer_Vortex, épaissie à 3 studs.
	do
		local barriere = marqueurs:FindFirstChild("Portail_Jouer_Barriere")
		if not (barriere and barriere:IsA("BasePart")) then
			barriere = nil
			local v = marqueurs:FindFirstChild("Portail_Jouer_Vortex")
			if v and v:IsA("BasePart") then
				local s = v.Size
				local mini = math.min(s.X, s.Y, s.Z)
				barriere = Instance.new("Part")
				barriere.Name = "Portail_Jouer_Barriere"
				barriere.Size = Vector3.new(s.X == mini and 3 or s.X + 1, s.Y == mini and 3 or s.Y + 1, s.Z == mini and 3 or s.Z + 1)
				barriere.CFrame = v.CFrame
				barriere.Parent = marqueurs
			end
		end
		if barriere then
			barriere.Transparency = 1
			barriere.Anchored = true
			barriere.CanQuery, barriere.CanTouch = false, false
			local function majBarriere()
				local ouvert = ReplicatedStorage:GetAttribute("Etat") == "Match" or ReplicatedStorage:GetAttribute("ServeurClasse") == true
				barriere.CanCollide = not ouvert
			end
			majBarriere()
			ReplicatedStorage:GetAttributeChangedSignal("Etat"):Connect(majBarriere)
		end
	end
	-- lumière proposée par le lobby (attributs du modèle, lus par le client hors match)
	print("[LOBBY] Lobby installé (" .. #spawns .. " apparitions).")
end

return M
