--[[
	SIX SHOTS — LE LOBBY OÙ L'ON MARCHE, côté serveur (ModuleScript, ServerScriptService.LobbyMonde) — 2026-12-11
	Installe le modèle ServerStorage.MapLobby (fait dans Blender : blender/lobby/monde, docs/lobby/CONTRAT_LOBBY_MONDE.md)
	à la place de l'ancienne zone d'attente (CONFIG.PARC), écrit les ENSEIGNES (SurfaceGui, texte net), les 5
	TABLEAUX DES CLASSEMENTS (top 10, mis à jour avec les classements), pose les INVITES des zones (ProximityPrompt :
	le client ouvre le bon menu) et donne les points d'apparition. Sans MapLobby : rien ne change (ancien menu).
	(2026-12-12, LOBBY v2) Les TABLEAUX (top 100 qui défilent + la ligne du joueur), l'enseigne RANKED (compte à
	rebours) et les grands ÉCRANS (Ecran_*) sont dessinés CÔTÉ CLIENT (ClientLobby/Monde.lua) : le serveur ne les dessine
	plus. Enseignes en Fredoka One (police unique des menus, DA d'Arène).
	(2026-12-13, LOBBY v5, agent MONDE : docs/lobby_v5/CONTRAT_MONDE.md, notes docs/lobby_v5/monde/COMPTE_RENDU.md)
	  - le lobby v5 (ServerStorage.MapLobby_v5) passe devant la v4 (MapLobby) ; attribut ServerStorage « LobbyVersion »
	    = 4 pour revenir à la v4 sans rien supprimer. Le modèle installé porte l'attribut « VersionLobby » (4 ou 5) que
	    les clients lisent (lumière, ciel) ;
	  - enseignes dans la DA « salon d'hiver » (docs/lobby_v5/DA.md) : bandeau graphite, liseré champagne fin, titre
	    blanc chaud en police moderne, filet de lumière à la couleur du stand (attribut du marqueur « Fond » = false :
	    pas de fond, le bandeau est déjà modélisé derrière) ;
	  - après la fin de l'événement de Noël (C.NOEL.FIN), tout ce qui porte Secteur (ou Zone) = « Noel » est retiré
	    (décor ET collisions), au lancement comme pendant la session ;
	  - RETOUR AU LOBBY IMMÉDIAT (prompt §5) : un joueur du lobby qui se retrouve dehors (règle du PLAN v2 §4 : plus
	    de 57 studs du centre à l'horizontale, sous le sol, au-dessus du dôme) est remis tout de suite sur une
	    apparition. Jamais en match (EnArene / EntreeArene), jamais un perso du match, jamais un mort.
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

-- (2026-12-13, LOBBY v5) DA « salon d'hiver » (docs/lobby_v5/DA.md) : la couleur de repère de chaque stand, en filet
-- de lumière (jamais en grand aplat)
local COULEURS_V5 = {
	Jouer = Color3.fromRGB(80, 230, 120), Classe = Color3.fromRGB(160, 110, 255), Caisses = Color3.fromRGB(255, 200, 90),
	Inventaire = Color3.fromRGB(90, 160, 255), Passe = Color3.fromRGB(60, 220, 255), Boutique = Color3.fromRGB(255, 196, 80),
	Recompenses = Color3.fromRGB(255, 110, 120), Classements = Color3.fromRGB(205, 175, 125), Reglages = Color3.fromRGB(176, 186, 206),
	Titre = Color3.fromRGB(205, 175, 125),
}
local GRAPHITE_HAUT, GRAPHITE_BAS = Color3.fromRGB(56, 61, 74), Color3.fromRGB(34, 37, 46)
local CHAMPAGNE = Color3.fromRGB(205, 175, 125)
local LETTRES = Color3.fromRGB(238, 214, 170) -- « lettres » de la palette (PLAN.md §7)
local function police(famille, poids, secours)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	if ok and typeof(f) == "Font" then return f end
	return Font.fromEnum(secours)
end
local POLICE_TITRE = police("Montserrat", Enum.FontWeight.Bold, Enum.Font.GothamBold)
local POLICE_TEXTE = police("BuilderSans", Enum.FontWeight.SemiBold, Enum.Font.GothamMedium)

-- (2026-12-13, LOBBY v5) quel lobby installer : MapLobby_v5 s'il est là (sauf ServerStorage.LobbyVersion = 4), sinon
-- MapLobby. Version : attribut « VersionLobby » du modèle, sinon 5 pour MapLobby_v5 ou un modèle qui contient des
-- pièces « LV5_ » (après le renommage du pilote), sinon 4.
local function choisirSource()
	local v5 = ServerStorage:FindFirstChild("MapLobby_v5")
	local src = (v5 and ServerStorage:GetAttribute("LobbyVersion") ~= 4) and v5 or ServerStorage:FindFirstChild("MapLobby") or v5
	if not src then return nil, nil end
	local version = tonumber(src:GetAttribute("VersionLobby"))
	if not version then
		version = 4
		if src == v5 then
			version = 5
		else
			for _, d in ipairs(src:GetDescendants()) do
				if string.sub(d.Name, 1, 4) == "LV5_" then
					version = 5
					break
				end
			end
		end
	end
	return src, version
end

-- (2026-12-13, LOBBY v5) le décor de Noël (Secteur ou Zone = « Noel » : pièces, modèles, dossiers, collisions)
local function noelEnCours()
	local ok, r = pcall(C.noelActif)
	return not ok or r == true
end
local function retirerNoel(racine)
	local liste = {}
	for _, d in ipairs(racine:GetDescendants()) do
		if (d:IsA("BasePart") or d:IsA("Model") or d:IsA("Folder")) and (d:GetAttribute("Secteur") == "Noel" or d:GetAttribute("Zone") == "Noel") then
			table.insert(liste, d)
		end
	end
	for _, d in ipairs(liste) do
		if d.Parent then d:Destroy() end
	end
	return #liste
end

-- (2026-12-13, LOBBY v5) « dehors » (docs/lobby_v5/lobby3d/PLAN.md v2 §4, fixé par LOBBY 3D) : repère Roblox
-- relatif au centre du lobby (origine = PARC = centre du dessus du sol). L'intérieur va jusqu'à ~51 du centre (niches
-- et couloir du portail PLAY compris : 50,5) ; les murs font 8 d'épaisseur ; le dôme ferme tout au-dessus.
local RAYON_DEHORS = 57   -- plus loin du centre (à l'horizontale) : passé à travers ou par-dessus un mur
local Y_SOUS = -8         -- plus bas : tombé sous le sol
local Y_HAUT = 80         -- plus haut : au-dessus du dôme
-- (INSTALLATION 2026-12-18) v5 : personne ne tient plus haut que 7 (vérifs LOBBY 3D), un saut mène le centre du perso
-- à ~17,2 au plus ; au-dessus de 21 (pieds vers 18, presque en haut des murs de 20), c'est un perso grimpé
-- (joueurs empilés, bug de physique) : on le remet sur une apparition comme s'il était sorti
local Y_HAUT_V5 = 21
local versionLobby = 4    -- version du lobby installé (4 ou 5)
local function dehors(loc)
	local haut = versionLobby >= 5 and Y_HAUT_V5 or Y_HAUT
	return loc.X * loc.X + loc.Z * loc.Z > RAYON_DEHORS * RAYON_DEHORS or loc.Y < Y_SOUS or loc.Y > haut
end
-- les persos nés AU LOBBY (EnArene faux à leur naissance : le serveur le pose avant LoadCharacter) ; un perso du
-- match n'y est jamais (à la fin du match, l'ancien perso reste là-bas le temps que le nouveau naisse au lobby)
local persosLobby = setmetatable({}, { __mode = "k" })
local function suivreJoueur(joueur)
	joueur.CharacterAdded:Connect(function(perso)
		if joueur:GetAttribute("EnArene") ~= true then persosLobby[perso] = true end
	end)
	if joueur.Character and joueur:GetAttribute("EnArene") ~= true then persosLobby[joueur.Character] = true end
end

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

-- (2026-12-13, LOBBY v5) DA « salon d'hiver » (PLAN.md §6-7) : lettres champagne clair en Montserrat capitales, sans
-- contour, filet de lumière à la couleur du stand, sous-titre discret (Builder Sans). Lobby v5 : le bandeau graphite et
-- son cadre champagne sont modélisés, le code n'écrit que les lettres ; lobby v4 : le code dessine aussi la plaque
-- graphite et le liseré. Attribut du marqueur « Fond » (true / false) : force l'un ou l'autre.
local function enseigne(part, def)
	local pps = 40
	local g = nouveau("SurfaceGui", { Name = "Enseigne", Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud,
		PixelsPerStud = pps, LightInfluence = 0, Brightness = 1.25, AlwaysOnTop = false, MaxDistance = 400,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, part)
	local coul = COULEURS_V5[string.sub(part.Name, 10)] or def.couleur
	local hPx = math.max(20, part.Size.Y * pps)
	local plaque = part:GetAttribute("Fond")
	if type(plaque) ~= "boolean" then plaque = versionLobby < 5 end
	local fond = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = plaque and 0 or 1,
		BorderSizePixel = 0 }, g)
	nouveau("UICorner", { CornerRadius = UDim.new(0, math.floor(hPx * 0.1)) }, fond)
	if plaque then
		nouveau("UIGradient", { Rotation = 90, Color = ColorSequence.new(GRAPHITE_HAUT, GRAPHITE_BAS) }, fond)
	end
	if plaque then
		-- liseré champagne, un peu en retrait du bord
		local m = math.max(3, math.floor(hPx * 0.07))
		local cadre = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -2 * m, 1, -2 * m),
			BackgroundTransparency = 1 }, fond)
		nouveau("UICorner", { CornerRadius = UDim.new(0, math.floor(hPx * 0.06)) }, cadre)
		nouveau("UIStroke", { Thickness = math.max(1.5, hPx * 0.022), Color = CHAMPAGNE, Transparency = 0.12, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, cadre)
	end
	local titre = def.sous == nil
	nouveau("TextLabel", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, titre and 0.16 or 0.13),
		Size = UDim2.fromScale(0.84, titre and 0.6 or 0.47), BackgroundTransparency = 1, Text = def.texte, TextScaled = true,
		FontFace = POLICE_TITRE, TextColor3 = LETTRES }, fond)
	-- le filet de lumière (couleur du stand), effacé aux deux bouts
	local filet = nouveau("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, titre and 0.83 or 0.66),
		Size = UDim2.new(titre and 0.5 or 0.34, 0, 0, math.max(2, math.floor(hPx * 0.035))), BackgroundColor3 = coul, BorderSizePixel = 0 }, fond)
	nouveau("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0),
		NumberSequenceKeypoint.new(0.8, 0), NumberSequenceKeypoint.new(1, 1) }) }, filet)
	if def.sous then
		nouveau("TextLabel", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.88), Size = UDim2.fromScale(0.78, 0.16),
			BackgroundTransparency = 1, Text = string.upper(def.sous), TextScaled = true, FontFace = POLICE_TEXTE,
			TextColor3 = coul:Lerp(Color3.new(1, 1, 1), 0.3) }, fond)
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
	-- (2026-12-13, LOBBY v5) MapLobby_v5 s'il est là (repli : MapLobby)
	local source, version = choisirSource()
	if not source then
		ReplicatedStorage:SetAttribute("LobbyMonde", false)
		return
	end
	modele = source:Clone()
	modele.Name = "Lobby"
	modele:SetAttribute("VersionLobby", version) -- lu par les clients (lumière, ciel)
	versionLobby = version
	modele:PivotTo(CFrame.new(ctx.CONFIG.PARC))
	-- (2026-12-13, LOBBY v5) l'événement de Noël est fini : son décor part avant même d'arriver dans le monde
	local noelRetire = false
	if not noelEnCours() then
		noelRetire = true
		retirerNoel(modele)
	end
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
	-- (2026-12-13, LOBBY v5, agent MONDE) RETOUR AU LOBBY IMMÉDIAT (prompt §5) : toutes les 0,2 s, un joueur du lobby
	-- (pas en match, pas en train d'y entrer, perso né au lobby, vivant) qui est dehors (au-delà des murs, sous le sol,
	-- le dôme : règle du PLAN v2) est remis sur une apparition, sans élan. La glissade et le portail restent dedans
	-- (couloir du portail PLAY : 50,5 du centre au plus). Et la fin de l'événement de Noël pendant la session : son
	-- décor part (vérifié toutes les 30 s).
	-- garde-fou : le centre des apparitions doit être près de l'origine du lobby (sinon le repère n'est pas celui du PLAN :
	-- on ne renvoie personne plutôt que de renvoyer à tort)
	local repereOk = false
	if M.installe then
		local somme = Vector3.zero
		for _, sp in ipairs(spawns) do somme += modele:GetPivot():PointToObjectSpace(sp.Position) end
		local c = somme / #spawns
		repereOk = math.sqrt(c.X * c.X + c.Z * c.Z) < 20 and c.Y > -6 and c.Y < 10
		if not repereOk then
			warn("[LOBBY] retour au lobby COUPÉ : les apparitions ne sont pas autour de l'origine du lobby (" .. tostring(c) .. ")")
		end
	end
	if repereOk then
		Players.PlayerAdded:Connect(suivreJoueur)
		for _, j in ipairs(Players:GetPlayers()) do suivreJoueur(j) end
		task.spawn(function()
			local tour, prevenu = 0, false
			while modele and modele.Parent do
				task.wait(0.2)
				tour += 1
				if not noelRetire and tour % 150 == 0 and not noelEnCours() then
					noelRetire = true
					print("[LOBBY] fin de l'événement de Noël : " .. retirerNoel(modele) .. " pièces de Noël retirées")
				end
				local origine = modele:GetPivot()
				for _, joueur in ipairs(Players:GetPlayers()) do
					local perso = joueur.Character
					if perso and persosLobby[perso] and joueur:GetAttribute("EnArene") ~= true and joueur:GetAttribute("EntreeArene") ~= true then
						local ok, err = pcall(function()
							local hrp = perso:FindFirstChild("HumanoidRootPart")
							local hum = perso:FindFirstChildOfClass("Humanoid")
							if not (hrp and hum and hum.Health > 0 and not hrp.Anchored) then return end
							if not dehors(origine:PointToObjectSpace(hrp.Position)) then return end
							local cf = M.apparition()
							if cf and not dehors(origine:PointToObjectSpace(cf.Position)) then
								perso:PivotTo(cf)
								hrp.AssemblyLinearVelocity = Vector3.zero
								hrp.AssemblyAngularVelocity = Vector3.zero
							elseif not prevenu then
								prevenu = true
								warn("[LOBBY] retour au lobby : apparition hors de l'intérieur (marqueurs Marqueur_Spawn_* ?)")
							end
						end)
						if not ok and not prevenu then
							prevenu = true
							warn("[LOBBY] retour au lobby : " .. tostring(err))
						end
					end
				end
			end
		end)
	end
	print("[LOBBY] Lobby v" .. tostring(version) .. " installé (" .. #spawns .. " apparitions).")
end

return M
