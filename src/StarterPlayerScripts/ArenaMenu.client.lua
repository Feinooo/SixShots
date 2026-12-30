--[[
	SIX SHOTS — MENU
	LocalScript à mettre dans StarterPlayer > StarterPlayerScripts.

	- Menu principal (scène 3D lumineuse assortie à la DA saturée avec ton avatar + ton Sheriff) :
	  PLAY, LOADOUT, LEADERBOARDS (top 100), SETTINGS.
	- Vote de la map (2 maps au hasard, barres de votes en direct).
	- Paramètres : sensibilité, FOV, réticule (style, couleur, taille, fond de test...), musique,
	  volumes, aide des touches, preset QWERTY/AZERTY et toutes les touches modifiables.
	- Menu pause en partie (touche Menu, M par défaut) : résumé du match, reprendre, paramètres, quitter.
	Les réglages sont envoyés au script du jeu par l'attribut local « ReglagesActifs ».
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function() camera = workspace.CurrentCamera end)

local dossierRemotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local RE = {}
for _, nom in ipairs({ "Jouer", "Voter", "Reglages", "Boutique", "Classements" }) do
	RE[nom] = dossierRemotes:WaitForChild(nom)
end
local modeles = ReplicatedStorage:WaitForChild("ArenaModeles")

-- Musiques du LOBBY (uniquement hors match) — pistes instrumentales officielles APM Music sous licence Roblox
-- Ambiance joyeuse, dynamique et « dopamine » (funk/pop/cuivres/synthés pétillants), sans jamais devenir agressives.
-- Le bouton Music et le curseur Music volume (SETTINGS > AUDIO) les contrôlent en direct.
local MUSIQUES = {
	"rbxassetid://9045800410", -- Some Happy for Ya (a) (108 s) : joyeux, rebondissant, handclaps, guitare funky, cuivres et synthés pétillants
	"rbxassetid://9045800945", -- High Five Happy (a) (112 s) : solaire et positif, guitare, piano lumineux, arpèges synthé et claps
	"rbxassetid://1839850639", -- Funky Moves (240 s) : groove pop/funk énergique avec cuivres entraînants
	"rbxassetid://9045801721", -- Playful Shuffle (a) (107 s) : espiègle et sautillant, cuivres, piano pétillant, pizzicato et synthés
}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local DEFAUTS = {
	sensi = 1, sensiVisee = 0.7, fov = 80, aides = true,
	viseurStyle = "Cross", viseurCouleur = "#FFFFFF", viseurTaille = 0.8, viseurEcart = 3, viseurEpaisseur = 2,
	viseurContour = true, viseurDynamique = true,
	aideVisee = "fort", -- (2026-12-21) aide à la visée au doigt : "fort" / "normal" / "off" (ArenaJeu, CFG.AIDE_VISEE)
	musique = true, volMusique = 0.4, volEffets = 0.8,
	versionTouches = 2, -- (2026-12-22) 2 = depuis que l'inspection est sur V (voir chargerSauves)
	langue = "auto", -- (2026-12-11) langue du jeu, appliquée par ClientTraduction ; "auto" = langue du compte Roblox
	touches = {
		Tirer = "MouseButton1", Viser = "MouseButton2", Recharger = "R", Glisser = "LeftControl",
		Inspecter = "V", Arme1 = "One", Arme2 = "Two", ArmeRapide = "Q", Sauter = "Space",
		Avancer = "W", Reculer = "S", Gauche = "A", Droite = "D", Scores = "Tab", Menu = "M",
	},
}
local ACTIONS = {
	{ "Avancer", "Move forward" }, { "Reculer", "Move backward" }, { "Gauche", "Move left" }, { "Droite", "Move right" },
	{ "Sauter", "Jump" }, { "Glisser", "Slide" }, { "Tirer", "Shoot" }, { "Viser", "Aim" },
	{ "Recharger", "Reload" }, { "Inspecter", "Inspect weapon" }, { "Arme1", "Sheriff" }, { "Arme2", "Knife" }, { "ArmeRapide", "Quick switch" },
	{ "Scores", "Scoreboard" }, { "Menu", "Pause menu" },
}
local LIBELLE_ACTION = {}
for _, a in ipairs(ACTIONS) do LIBELLE_ACTION[a[1]] = a[2] end

local STYLES_VISEUR = { "Cross", "Cross + Dot", "Dot", "Circle", "T-Shape" }
local COULEURS_VISEUR = { "#FFFFFF", "#00FF7F", "#00E5FF", "#FFE600", "#FF3B3B", "#FF4FD8", "#FF9F1A", "#9B6BFF" }
local NOMS_TOUCHES = {
	MouseButton1 = "LMB", MouseButton2 = "RMB", MouseButton3 = "MMB", LeftControl = "CTRL", RightControl = "RCTRL",
	LeftShift = "SHIFT", RightShift = "RSHIFT", Space = "SPACE", LeftAlt = "ALT", RightAlt = "RALT", Tab = "TAB",
	Return = "ENTER", CapsLock = "CAPS", Backspace = "BKSP", One = "1", Two = "2", Three = "3", Four = "4", Five = "5",
	Six = "6", Seven = "7", Eight = "8", Nine = "9", Zero = "0", Escape = "ESC",
}
local function nomTouche(b) return NOMS_TOUCHES[b or ""] or string.upper(tostring(b or "?")) end

local function copie(t)
	local c = {}
	for k, v in pairs(t) do c[k] = type(v) == "table" and copie(v) or v end
	return c
end
local REG = copie(DEFAUTS)

local function fusionner(src)
	if type(src) ~= "table" then return end
	for k, v in pairs(src) do
		if k == "touches" and type(v) == "table" then
			for a, b in pairs(v) do
				if REG.touches[a] ~= nil and type(b) == "string" then REG.touches[a] = b end
			end
		elseif DEFAUTS[k] ~= nil and type(v) == type(DEFAUTS[k]) then
			REG[k] = v
		end
	end
end

-- musique du lobby (uniquement au lobby : fondu doux à l'entrée/sortie d'arène + baisse discrète en vitrine / caisse)
local musique = Instance.new("Sound")
musique.Name = "ArenaMusique"
musique.Volume = 0
musique.Parent = SoundService
local MUS = {
	index = 0,
	tween = nil,
	jeton = 0,
	pauseId = 0,
	enPausePiste = false,
	VOL_BASE = 0.48, -- calibré sur des pistes APM masterisées : à volMusique = 0.4 -> ~0.19 (pêchu mais agréable en fond)
}
local function chargementEnCours()
	if joueur:GetAttribute("ChargementFini") == true then return false end
	local pg = joueur:FindFirstChild("PlayerGui")
	return pg ~= nil and pg:FindFirstChild("CouvertureLangue") ~= nil
end
local function peutJouerMusiqueLobby()
	if not REG.musique or #MUSIQUES == 0 then return false end
	if (REG.volMusique or 0) <= 0.005 then return false end
	if joueur:GetAttribute("EnArene") == true or joueur:GetAttribute("EntreeArene") == true then return false end
	if ReplicatedStorage:GetAttribute("ServeurClasse") == true then return false end
	if chargementEnCours() then return false end
	return true
end
local function volumeCibleMusique()
	local v = math.clamp(REG.volMusique or 0.4, 0, 1) * MUS.VOL_BASE
	if joueur:GetAttribute("VitrineOuverte") == true or joueur:GetAttribute("OuvertureCaisse") == true then
		v *= 0.22
	end
	return v
end
local function fondreMusique(cible, duree, apres)
	if MUS.tween then pcall(function() MUS.tween:Cancel() end) MUS.tween = nil end
	if duree <= 0.01 or math.abs(musique.Volume - cible) <= 0.002 then
		musique.Volume = cible
		if apres then apres() end
		return
	end
	local tw = TweenService:Create(musique, TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = cible })
	MUS.tween = tw
	tw.Completed:Connect(function(st)
		if MUS.tween == tw then MUS.tween = nil end
		if st == Enum.PlaybackState.Completed and apres then apres() end
	end)
	tw:Play()
end
local function majMusique(rapide)
	MUS.jeton += 1
	local j = MUS.jeton
	if peutJouerMusiqueLobby() then
		local cible = volumeCibleMusique()
		if not musique.IsPlaying then
			if MUS.enPausePiste then return end
			MUS.index = MUS.index % #MUSIQUES + 1
			musique.SoundId = MUSIQUES[MUS.index]
			musique.TimePosition = 0
			musique.Volume = 0
			musique:Play()
			fondreMusique(cible, 1.35)
		else
			fondreMusique(cible, rapide and 0.12 or 0.55)
		end
	else
		MUS.enPausePiste = false
		MUS.pauseId += 1
		if musique.IsPlaying then
			local duree = (joueur:GetAttribute("EnArene") == true or joueur:GetAttribute("EntreeArene") == true) and 0.65 or 0.3
			fondreMusique(0, duree, function()
				if MUS.jeton == j and not peutJouerMusiqueLobby() then
					musique:Stop()
				end
			end)
		else
			if MUS.tween then pcall(function() MUS.tween:Cancel() end) MUS.tween = nil end
			musique.Volume = 0
		end
	end
end
musique.Ended:Connect(function()
	if not peutJouerMusiqueLobby() then return end
	MUS.enPausePiste = true
	MUS.pauseId += 1
	local pid = MUS.pauseId
	task.delay(2.5, function()
		if MUS.pauseId ~= pid then return end
		MUS.enPausePiste = false
		if peutJouerMusiqueLobby() then majMusique(false) end
	end)
end)
for _, attr in ipairs({ "EntreeArene", "VitrineOuverte", "OuvertureCaisse", "ChargementFini" }) do
	joueur:GetAttributeChangedSignal(attr):Connect(function() majMusique(false) end)
end
task.spawn(function()
	local pg = joueur:WaitForChild("PlayerGui", 10)
	if not pg then return end
	pg.ChildRemoved:Connect(function(c)
		if c.Name == "CouvertureLangue" then majMusique(false) end
	end)
	task.wait(0.2)
	majMusique(false)
end)

local sauvegardePrevue = false
local function publierReglages(sauver)
	joueur:SetAttribute("ReglagesActifs", HttpService:JSONEncode(REG))
	-- (2026-12-13, LOBBY v5) langue du jeu : publiée SEULEMENT quand les réglages sauvés du joueur sont connus (le serveur
	-- pose ReglagesSauves, même vide). Avant, le « auto » par défaut passait devant et la langue basculait à l'arrivée
	-- de la sauvegarde. ClientTraduction lit cet attribut (et plus ReglagesActifs).
	if type(joueur:GetAttribute("ReglagesSauves")) == "string" then joueur:SetAttribute("LangueReglage", REG.langue) end
	majMusique(true)
	if sauver and not sauvegardePrevue then
		sauvegardePrevue = true
		task.delay(1.5, function()
			sauvegardePrevue = false
			RE.Reglages:FireServer(HttpService:JSONEncode(REG))
		end)
	end
end

local reglagesCharges = false
local function chargerSauves()
	local brut = joueur:GetAttribute("ReglagesSauves")
	if type(brut) == "string" and brut ~= "" and not reglagesCharges then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok then
			-- (2026-12-22, demande du user) l'inspection passe de T à V : une sauvegarde d'avant contient encore l'ancienne
			-- touche par défaut, on la change aussi (sauf si V sert déjà à autre chose). Celui qui remet T après la garde.
			local tt = type(t) == "table" and t.versionTouches == nil and t.touches
			if type(tt) == "table" and tt.Inspecter == "T" then
				local libre = true
				for _, b in pairs(tt) do if b == "V" then libre = false end end
				if libre then tt.Inspecter = "V" end
			end
			fusionner(t)
			reglagesCharges = true
		end
	end
	publierReglages(false)
end
joueur:GetAttributeChangedSignal("ReglagesSauves"):Connect(chargerSauves)
chargerSauves()

-- (2026-12-30) un NOUVEAU au téléphone (aucun réglage sauvé, première caisse encore à gagner) : la caméra du match tournait
-- environ 8 fois moins vite que celle du lobby (demi-tour = 3 balayages du pouce). Il démarre à 1.8 au lieu de 1 ; c'est
-- sauvé et réglable (Camera sensitivity). Les habitués et la souris ne changent pas.
if require(ReplicatedStorage:WaitForChild("EchelleEcran")).TACTILE then
	local lien
	local function essayer()
		local brut = joueur:GetAttribute("Lobby")
		if type(brut) ~= "string" or type(joueur:GetAttribute("ReglagesSauves")) ~= "string" then return end
		if lien then lien:Disconnect() end
		lien = nil
		if joueur:GetAttribute("ReglagesSauves") == "" and REG.sensi == DEFAUTS.sensi and string.find(brut, '"pc":true', 1, true) then
			REG.sensi = 1.8
			publierReglages(true)
		end
	end
	lien = joueur:GetAttributeChangedSignal("Lobby"):Connect(essayer)
	essayer()
end

---------------------------------------------------------------------------
-- STYLE + SONS DISCRETS + OUTILS D'INTERFACE (DA saturée, contours noirs nets)
---------------------------------------------------------------------------
local THEME = {
	fond = Color3.fromRGB(18, 22, 34),
	carte = Color3.fromRGB(27, 33, 50),
	carte2 = Color3.fromRGB(40, 48, 72),
	accent = Color3.fromRGB(255, 202, 24),   -- jaune or vif (même esprit que les kills/balles du HUD)
	cyan = Color3.fromRGB(56, 204, 255),     -- bleu vif (même famille que la barre de vie et le ciel)
	orange = Color3.fromRGB(255, 132, 0),    -- orange des structures Arcade
	texte = Color3.fromRGB(248, 250, 255),
	gris = Color3.fromRGB(164, 176, 202),
	vert = Color3.fromRGB(40, 225, 105),
	rouge = Color3.fromRGB(255, 56, 72),
	noir = Color3.fromRGB(10, 12, 18),
}
local F = { titre = Enum.Font.GothamBlack, gras = Enum.Font.GothamBold, normal = Enum.Font.GothamMedium }

-- même échelle de rareté que sur les cartes d'armes en jeu (ArenaJeu)
local RARETES = {
	-- (2026-12-15) échelle à 6 niveaux (= LobbyCommun.C.RARETES, mêmes seuils prixEq)
	{ 0, Color3.fromRGB(160, 168, 182), "COMMON" },
	{ 300, Color3.fromRGB(60, 205, 95), "UNCOMMON" },
	{ 1000, Color3.fromRGB(50, 135, 255), "RARE" },
	{ 3000, Color3.fromRGB(165, 85, 255), "EPIC" },
	{ 8000, Color3.fromRGB(255, 170, 30), "LEGENDARY" },
	{ 12000, Color3.fromRGB(255, 45, 70), "MYTHIC" },
}
-- (2026-12-10) rareté ÉCRITE dans la fiche du skin (bundles) : au-dessus de toutes les autres, quel que soit le prix
local RARETES_NOMMEES = {
	Exclusive = { Color3.fromRGB(255, 238, 205), "LIMITED", { Color3.fromRGB(255, 46, 86), Color3.fromRGB(255, 196, 70), Color3.fromRGB(46, 214, 120) } },
	-- (2026-12-12, LOBBY v3) WYRMFIRE : récompense finale du passe de combat de la saison 1 (même look que C.RARETE.SEASON1)
	Season1 = { Color3.fromRGB(255, 70, 200), "SEASON 1", { Color3.fromRGB(0, 214, 255), Color3.fromRGB(255, 70, 200), Color3.fromRGB(255, 214, 64) } },
}
local function infosRarete(prix, rarete)
	local nommee = rarete and RARETES_NOMMEES[rarete]
	if nommee then return nommee[1], nommee[2], nommee[3] end
	local res = RARETES[1]
	for _, r in ipairs(RARETES) do
		if (prix or 0) >= r[1] then res = r end
	end
	return res[2], res[3]
end
-- dégradé qui défile lentement (barre de rareté des bundles : rouge, or, vert sapin)
local function degradeRarete(objet, couleurs)
	local g = Instance.new("UIGradient")
	local n = #couleurs
	local points = {}
	for i = 0, n do
		table.insert(points, ColorSequenceKeypoint.new(i / n, couleurs[(i % n) + 1]))
	end
	g.Color = ColorSequence.new(points)
	g.Parent = objet
	task.spawn(function()
		while g.Parent do
			g.Offset = Vector2.new(((os.clock() * 0.25) % 2) - 1, 0)
			task.wait(1 / 30)
		end
	end)
	return g
end

-- sons d'interface discrets (sons sous licence Creator Store déjà utilisés dans le projet)
local ID_CLIC = "rbxassetid://9114770858"
local ID_ACHAT = "rbxassetid://138309872562566"
local modeleClic = Instance.new("Sound")
modeleClic.SoundId = ID_CLIC
modeleClic.Parent = SoundService
local modeleAchat = Instance.new("Sound")
modeleAchat.SoundId = ID_ACHAT
modeleAchat.Parent = SoundService
task.spawn(function()
	pcall(function() ContentProvider:PreloadAsync({ modeleClic, modeleAchat }) end)
end)

local function sonClic(vitesse, force)
	-- (2026-12-12, LOBBY v3) au lobby, les boutons de ce menu sonnent par ClientLobby/SonsBoutons (pas de double clic) ;
	-- force = sons qui ne viennent pas d'un bouton (touche du clavier choisie dans les réglages)
	if not force and joueur:GetAttribute("SonsBoutonsLobby") == true and not joueur:GetAttribute("EnArene") then return end
	local vol = (REG.volEffets or 0.8) * 0.2
	if vol <= 0.005 then return end
	local s = modeleClic:Clone()
	s.Volume = vol
	s.PlaybackSpeed = vitesse or 1.25
	s.Parent = SoundService
	s:Play()
	task.delay(0.06, function()
		if s.Parent then s:Stop() end
	end)
	Debris:AddItem(s, 0.2)
end

local function sonAchat()
	local vol = (REG.volEffets or 0.8) * 0.34
	if vol <= 0.005 then return end
	local s = modeleAchat:Clone()
	s.Volume = vol
	s.PlaybackSpeed = 1.05
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 2)
end

local function cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = THEME.carte
	for k, v in pairs(props) do f[k] = v end
	f.Parent = parent
	return f
end
local function texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = THEME.texte
	t.Font = F.gras
	t.TextSize = 16
	for k, v in pairs(props) do t[k] = v end
	t.Parent = parent
	return t
end
local function bouton(parent, props)
	local b = Instance.new("TextButton")
	b.BorderSizePixel = 0
	b.BackgroundColor3 = THEME.carte2
	b.TextColor3 = THEME.texte
	b.Font = F.titre
	b.TextSize = 18
	b.AutoButtonColor = true
	for k, v in pairs(props) do b[k] = v end
	b.Parent = parent
	return b
end
local function arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r or 8)
	c.Parent = o
	return o
end
local function contour(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 2
	s.Color = couleur or Color3.new(0, 0, 0)
	s.Transparency = transparence or 0.15
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
local function contourTexte(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 2
	s.Color = couleur or Color3.new(0, 0, 0)
	s.Transparency = transparence or 0
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = o
	return s
end
local function animerHover(b, zoom)
	local ech = Instance.new("UIScale")
	ech.Parent = b
	local ti = TweenInfo.new(0.11, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	b.MouseEnter:Connect(function()
		TweenService:Create(ech, ti, { Scale = zoom or 1.03 }):Play()
	end)
	b.MouseLeave:Connect(function()
		TweenService:Create(ech, ti, { Scale = 1 }):Play()
	end)
	b.MouseButton1Down:Connect(function()
		TweenService:Create(ech, TweenInfo.new(0.06), { Scale = 0.97 }):Play()
	end)
	b.MouseButton1Up:Connect(function()
		TweenService:Create(ech, ti, { Scale = zoom or 1.03 }):Play()
	end)
	return ech
end
local function liste(parent, padding, horizontal)
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, padding or 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	if horizontal then l.FillDirection = Enum.FillDirection.Horizontal end
	l.Parent = parent
	return l
end
local function formater(n)
	local s = tostring(math.floor(n or 0))
	local r = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if r:sub(1, 1) == "," then r = r:sub(2) end
	return r
end

-- réticule (même dessin que dans le jeu) — renvoie une fonction maj(ecart)
local function construireViseur(parent, r)
	parent:ClearAllChildren()
	local ok, couleur = pcall(Color3.fromHex, r.viseurCouleur or "#00FF7F")
	if not ok then couleur = Color3.new(1, 1, 1) end
	local th = math.max(1, math.floor(r.viseurEpaisseur or 2))
	local L = math.max(2, math.floor(7 * (r.viseurTaille or 1)))
	local style = r.viseurStyle or "Cross"
	local elems = {}
	local function trait(w, h)
		local f = Instance.new("Frame")
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.BorderSizePixel = 0
		f.BackgroundColor3 = couleur
		f.Size = UDim2.fromOffset(w, h)
		f.Position = UDim2.fromScale(0.5, 0.5)
		f.Parent = parent
		if r.viseurContour then
			local s = Instance.new("UIStroke")
			s.Thickness = 1
			s.Color = Color3.new(0, 0, 0)
			s.Transparency = 0.3
			s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
			s.Parent = f
		end
		return f
	end
	if style == "Cross" or style == "Cross + Dot" or style == "T-Shape" then
		for _, d in ipairs({ Vector2.new(0, -1), Vector2.new(0, 1), Vector2.new(-1, 0), Vector2.new(1, 0) }) do
			if not (style == "T-Shape" and d.Y == -1) then
				local f = (d.X == 0) and trait(th, L) or trait(L, th)
				table.insert(elems, { f = f, d = d })
			end
		end
	end
	if style == "Cross + Dot" or style == "Dot" or style == "Circle" then
		local taille = (style == "Dot") and th + 2 or th
		local f = trait(taille, taille)
		if style == "Dot" then arrondi(f, 99) end
	end
	local cercle
	if style == "Circle" then
		cercle = Instance.new("Frame")
		cercle.AnchorPoint = Vector2.new(0.5, 0.5)
		cercle.Position = UDim2.fromScale(0.5, 0.5)
		cercle.BackgroundTransparency = 1
		cercle.Parent = parent
		arrondi(cercle, 999)
		local s = Instance.new("UIStroke")
		s.Thickness = th
		s.Color = couleur
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Parent = cercle
	end
	return function(ecart)
		for _, e in ipairs(elems) do
			local off = ecart + L / 2
			e.f.Position = UDim2.new(0.5, e.d.X * off, 0.5, e.d.Y * off)
		end
		if cercle then
			local t = math.floor((ecart + L / 2) * 2)
			cercle.Size = UDim2.fromOffset(t, t)
		end
	end
end

---------------------------------------------------------------------------
-- SCÈNE 3D DU MENU (DA saturée assortie à l'Arcade : claire, nette, colorée)
---------------------------------------------------------------------------
local SCENE = Vector3.new(0, 800, -6000)
local scene = Instance.new("Model")
scene.Name = "ArenaMenuScene"
scene.Parent = workspace
local avatarMenu
local skinApercu = nil -- prévisualisation temporaire sur l'avatar quand on clique un skin dans le Loadout

local function partieScene(taille, cf, couleur, mat, forme)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = scene
	return p
end

do
	local O = CFrame.new(SCENE)
	-- sol clair bleu-lavande + tapis crème au centre + fond bleu saturé + accents orange/jaune façon Arcade
	local sol = partieScene(Vector3.new(70, 1, 48), O * CFrame.new(0, -0.5, 0), Color3.fromRGB(68, 92, 198))
	sol.Reflectance = 0.05
	-- large plateforme crème au sol sous l'avatar
	partieScene(Vector3.new(28, 0.16, 18), O * CFrame.new(3, 0.08, 0), Color3.fromRGB(240, 234, 214))
	-- mur du fond bleu profond + piliers + bandes obliques orange/jaune
	partieScene(Vector3.new(70, 28, 1), O * CFrame.new(0, 13.5, -10.5), Color3.fromRGB(88, 108, 224))
	for _, x in ipairs({ -18, -9, 13, 22 }) do
		partieScene(Vector3.new(2.2, 28, 1.4), O * CFrame.new(x, 13.5, -9.8), Color3.fromRGB(48, 68, 188))
	end
	-- deux grandes bandes décoratives penchées (rappel des parallélogrammes du HUD)
	partieScene(Vector3.new(2.6, 26, 0.4), O * CFrame.new(9.5, 11, -9.7) * CFrame.Angles(0, 0, math.rad(-20)), Color3.fromRGB(255, 132, 0))
	partieScene(Vector3.new(1.1, 26, 0.4), O * CFrame.new(12.2, 11, -9.7) * CFrame.Angles(0, 0, math.rad(-20)), Color3.fromRGB(255, 214, 0), Enum.Material.Neon)
	-- plinthe orange + ligne jaune
	partieScene(Vector3.new(70, 0.8, 0.6), O * CFrame.new(0, 0.4, -9.8), Color3.fromRGB(255, 132, 0))
	partieScene(Vector3.new(70, 0.16, 0.25), O * CFrame.new(0, 0.9, -9.6), Color3.fromRGB(255, 214, 0), Enum.Material.Neon)
	-- petits blocs de décor Arcade sur les côtés (profondeur)
	partieScene(Vector3.new(5, 3.5, 5), O * CFrame.new(13.5, 1.75, -4.5) * CFrame.Angles(0, math.rad(14), 0), Color3.fromRGB(255, 132, 0))
	partieScene(Vector3.new(3.2, 2.2, 3.2), O * CFrame.new(10.5, 1.1, -6.5) * CFrame.Angles(0, math.rad(-10), 0), Color3.fromRGB(240, 234, 214))
	-- socle style jump-pad modernisé sous l'avatar
	partieScene(Vector3.new(0.75, 7.2, 7.2), O * CFrame.new(3, 0.45, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(46, 52, 68), Enum.Material.SmoothPlastic, Enum.PartType.Cylinder)
	partieScene(Vector3.new(0.18, 7.6, 7.6), O * CFrame.new(3, 0.78, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(255, 214, 0), Enum.Material.Neon, Enum.PartType.Cylinder)
	partieScene(Vector3.new(0.08, 5.2, 5.2), O * CFrame.new(3, 0.84, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(56, 204, 255), Enum.Material.Neon, Enum.PartType.Cylinder)
	-- éclairage clair (met bien en valeur les skins PBR comme Gaia et Neo-Cyber)
	local spot = partieScene(Vector3.new(1, 1, 1), O * CFrame.new(1, 13, 9), Color3.new(1, 1, 1))
	spot.Transparency = 1
	local s = Instance.new("SpotLight")
	s.Face = Enum.NormalId.Front
	s.Range = 36
	s.Angle = 55
	s.Brightness = 3.2
	s.Color = Color3.fromRGB(255, 252, 245)
	spot.CFrame = CFrame.lookAt(spot.Position, (O * CFrame.new(3, 2.5, 0)).Position)
	s.Parent = spot
	local fondLum = partieScene(Vector3.new(1, 1, 1), O * CFrame.new(3, 6.5, -5.5), Color3.new(1, 1, 1))
	fondLum.Transparency = 1
	local pl = Instance.new("PointLight")
	pl.Color = Color3.fromRGB(140, 220, 255)
	pl.Range = 22
	pl.Brightness = 1.6
	pl.Parent = fondLum
end

local ANIM_IDLE = "rbxassetid://507766666"
local ANIM_ARME = "rbxassetid://507768375"

local function construireAvatarMenu()
	local perso = joueur.Character
	if not perso or not perso:FindFirstChild("HumanoidRootPart") then return end
	if avatarMenu then avatarMenu:Destroy() avatarMenu = nil end
	perso.Archivable = true
	local ok, clone = pcall(function() return perso:Clone() end)
	if not ok or not clone then return end
	for _, o in ipairs(clone:GetDescendants()) do
		if o:IsA("Script") or o:IsA("LocalScript") or o:IsA("Tool") or o:IsA("ForceField") then
			o:Destroy()
		elseif o:IsA("BasePart") then
			o.CanCollide = false
			o.CanQuery = false
			o.CanTouch = false
			o.Anchored = false
		end
	end
	local hum = clone:FindFirstChildOfClass("Humanoid")
	local hrp = clone:FindFirstChild("HumanoidRootPart")
	if not hum or not hrp then clone:Destroy() return end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hrp.Anchored = true
	local hauteur = hum.HipHeight + hrp.Size.Y / 2
	local pos = SCENE + Vector3.new(3, 0.88 + hauteur, 0)
	clone:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(-0.35, 0, 1)))
	clone.Parent = scene
	-- le Sheriff dans la main (skin sélectionné en aperçu, sinon équipé)
	local main = clone:FindFirstChild("RightHand")
	local prise = main and main:FindFirstChild("RightGripAttachment")
	local idSkin = skinApercu or joueur:GetAttribute("Skin")
	local couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins")) -- (2026-12-23) couleurs à 10 Robux
	local modele = couleurs.modele("Sheriff", tostring(idSkin))
		or modeles:FindFirstChild("Sheriff_" .. tostring(ReplicatedStorage:GetAttribute("SkinDepart") or "Service"))
	if main and prise and modele then
		local arme = modele:Clone()
		local handle = arme:FindFirstChild("Handle")
		for _, p in ipairs(arme:GetDescendants()) do
			if p:IsA("BasePart") then p.Anchored = false end
		end
		local ec = arme:FindFirstChild("Compteur_Ecran")
		if ec then
			local mSkins = ReplicatedStorage:FindFirstChild("AnimsSkins")
			if mSkins then
				local okS, as = pcall(require, mSkins)
				if okS and as and as.construireCompteur then
					-- (2026-12-09) l'écran du RGX = les KILLS À VIE du skin montré (plus la série persistante)
					pcall(as.construireCompteur, ec, arme:GetAttribute("AccentRGX"), as.killsArme and as.killsArme(joueur, idSkin) or 0)
				end
			end
		end
		if handle then
			local soudure = Instance.new("Weld")
			soudure.Part0 = main
			soudure.Part1 = handle
			soudure.C0 = prise.CFrame
			soudure.Parent = handle
			arme.Parent = clone
		else
			arme:Destroy()
		end
	end
	-- (2026-12-10) BUNDLE (couteau à lui, attribut « Profil » sur le couteau) : son couteau dans la main gauche, lame
	-- vers le bas le long de la jambe
	local mainG = clone:FindFirstChild("LeftHand")
	local priseG = mainG and mainG:FindFirstChild("LeftGripAttachment")
	local modeleK = couleurs.modele("Knife", tostring(idSkin))
	if mainG and priseG and modeleK and modeleK:GetAttribute("Profil") ~= nil then
		local k = modeleK:Clone()
		local hK = k:FindFirstChild("Handle")
		for _, p in ipairs(k:GetDescendants()) do
			if p:IsA("BasePart") then p.Anchored = false end
		end
		if hK then
			local soudure = Instance.new("Weld")
			soudure.Part0 = mainG
			soudure.Part1 = hK
			soudure.C0 = priseG.CFrame * CFrame.Angles(-math.rad(80), 0, 0)
			soudure.Parent = hK
			k.Parent = clone
		else
			k:Destroy()
		end
	end
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	for _, id in ipairs({ ANIM_IDLE, ANIM_ARME }) do
		local a = Instance.new("Animation")
		a.AnimationId = id
		local okA, piste = pcall(function() return animator:LoadAnimation(a) end)
		if okA and piste then
			piste.Looped = true
			if id == ANIM_ARME then piste.Priority = Enum.AnimationPriority.Action end
			piste:Play()
		end
	end
	avatarMenu = clone
end

joueur.CharacterAppearanceLoaded:Connect(function()
	task.wait(0.3)
	if not joueur:GetAttribute("EnArene") then construireAvatarMenu() end
end)
joueur.CharacterAdded:Connect(function()
	task.wait(1.2)
	if not joueur:GetAttribute("EnArene") then construireAvatarMenu() end
end)
joueur:GetAttributeChangedSignal("Skin"):Connect(construireAvatarMenu)
joueur:GetAttributeChangedSignal("KillsArmes"):Connect(function()
	if not avatarMenu then return end
	local ec = avatarMenu:FindFirstChild("Compteur_Ecran", true)
	if not ec then return end
	local mSkins = ReplicatedStorage:FindFirstChild("AnimsSkins")
	if mSkins then
		local okS, as = pcall(require, mSkins)
		if okS and as and as.majCompteur and as.killsArme then
			pcall(as.majCompteur, ec, as.killsArme(joueur, skinApercu or joueur:GetAttribute("Skin")), nil)
		end
	end
end)
if joueur.Character then task.delay(1, construireAvatarMenu) end

---------------------------------------------------------------------------
-- INTERFACE DU MENU
---------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "ArenaMenu"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 10
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = joueur:WaitForChild("PlayerGui")

local echelle = Instance.new("UIScale")
echelle.Parent = gui
local function majEchelle()
	local vs = camera.ViewportSize
	echelle.Scale = require(ReplicatedStorage:WaitForChild("EchelleEcran")).menus(vs, 0.6) -- (2026-12-21) une seule règle
end
camera:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle)
majEchelle()

local U = {}
U.menu = cadre(gui, { Name = "Menu", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
-- léger dégradé bleu-nuit à gauche pour détacher la colonne sur la scène claire
do
	local voile = cadre(U.menu, { Size = UDim2.new(0, 500, 1, 0), BackgroundColor3 = Color3.fromRGB(12, 18, 34), BackgroundTransparency = 0.15 })
	local g = Instance.new("UIGradient")
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(0.65, 0.68), NumberSequenceKeypoint.new(1, 1) })
	g.Parent = voile
end

-- colonne de gauche (typo franche + contour noir façon HUD, aucune icône)
do
	U.colonne = cadre(U.menu, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 56, 0.5, -10), Size = UDim2.fromOffset(312, 470), BackgroundTransparency = 1 })
	local nomJeu = ReplicatedStorage:GetAttribute("NomJeu") or "SIXSHOT REVOLVERS"
	-- (2026-12-11) un nom trop long pour une ligne (« SIXSHOT REVOLVERS ») passe sur 2 lignes, même taille :
	-- tout ce qui est dessous descend d'autant (dy)
	local hTitre = game:GetService("TextService"):GetTextSize(nomJeu, 52, F.titre, Vector2.new(312, 1000)).Y
	local dy = math.max(0, hTitre - 52)
	-- légère épaisseur noire sous le titre (style autocollant du LEVEL UP)
	texte(U.colonne, { Position = UDim2.fromOffset(0, 4), Size = UDim2.new(1, 0, 0, 56 + dy), Text = nomJeu, Font = F.titre, TextSize = 52, TextColor3 = Color3.new(0, 0, 0), TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true })
	local titreLbl = texte(U.colonne, { Size = UDim2.new(1, 0, 0, 56 + dy), Text = nomJeu, Font = F.titre, TextSize = 52, TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true, ZIndex = 2 })
	contourTexte(titreLbl, 3, Color3.new(0, 0, 0))
	-- sous-titre sur petite barre d'accent cyan
	arrondi(cadre(U.colonne, { Position = UDim2.fromOffset(2, 62 + dy), Size = UDim2.fromOffset(26, 4), BackgroundColor3 = THEME.cyan }), 2)
	local sousTitre = texte(U.colonne, { Position = UDim2.fromOffset(36, 54 + dy), Size = UDim2.new(1, -36, 0, 20), Text = "D E A T H M A T C H", Font = F.titre, TextSize = 13, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Left })
	contourTexte(sousTitre, 1.6, Color3.new(0, 0, 0))

	U.jouer = bouton(U.colonne, { Position = UDim2.fromOffset(0, 98 + dy), Size = UDim2.new(1, 0, 0, 64), Text = "PLAY", TextSize = 28, BackgroundColor3 = THEME.accent, TextColor3 = THEME.noir, AutoButtonColor = false })
	arrondi(U.jouer, 10)
	U.jouerTrait = contour(U.jouer, 2.5, Color3.new(0, 0, 0), 0)
	do
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(220, 210, 195))
		g.Parent = U.jouer
	end
	animerHover(U.jouer, 1.03)

	U.statut = texte(U.colonne, { Position = UDim2.fromOffset(2, 170 + dy), Size = UDim2.new(1, 0, 0, 38), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.texte, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, TextWrapped = true })
	contourTexte(U.statut, 1.4, Color3.new(0, 0, 0), 0.2)

	U.boutonsMenu = {}
	for i, info in ipairs({ { "loadout", "LOADOUT" }, { "classements", "LEADERBOARDS" }, { "reglages", "SETTINGS" } }) do
		local b = bouton(U.colonne, { Position = UDim2.fromOffset(0, 218 + dy + (i - 1) * 56), Size = UDim2.new(1, 0, 0, 48), Text = "", BackgroundColor3 = THEME.carte, BackgroundTransparency = 0.08, AutoButtonColor = false })
		arrondi(b, 9)
		local tr = contour(b, 2, Color3.new(0, 0, 0), 0.15)
		local lbl = texte(b, { Position = UDim2.fromOffset(20, 0), Size = UDim2.new(1, -24, 1, 0), Text = info[2], Font = F.titre, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left })
		local barre = arrondi(cadre(b, { Position = UDim2.fromOffset(6, 10), Size = UDim2.new(0, 4, 1, -20), BackgroundColor3 = THEME.accent, BackgroundTransparency = 1 }), 2)
		local ti = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		b.MouseEnter:Connect(function()
			TweenService:Create(barre, ti, { BackgroundTransparency = 0 }):Play()
			TweenService:Create(lbl, ti, { Position = UDim2.fromOffset(26, 0), TextColor3 = THEME.accent }):Play()
			TweenService:Create(b, ti, { BackgroundColor3 = THEME.carte2 }):Play()
			TweenService:Create(tr, ti, { Color = THEME.accent, Transparency = 0 }):Play()
		end)
		b.MouseLeave:Connect(function()
			TweenService:Create(barre, ti, { BackgroundTransparency = 1 }):Play()
			TweenService:Create(lbl, ti, { Position = UDim2.fromOffset(20, 0), TextColor3 = THEME.texte }):Play()
			TweenService:Create(b, ti, { BackgroundColor3 = THEME.carte }):Play()
			TweenService:Create(tr, ti, { Color = Color3.new(0, 0, 0), Transparency = 0.15 }):Play()
		end)
		U.boutonsMenu[info[1]] = b
	end
end

-- profil en haut à droite (barre XP chiffrée + 3 colonnes de stats propres)
do
	U.profil = cadre(U.menu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -28, 0, 24), Size = UDim2.fromOffset(348, 128), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.08 })
	arrondi(U.profil, 12)
	contour(U.profil, 2, Color3.new(0, 0, 0), 0.1)
	-- liseré accent en haut
	arrondi(cadre(U.profil, { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(1, -24, 0, 3), BackgroundColor3 = THEME.cyan }), 2)

	local photo = Instance.new("ImageLabel")
	photo.Position = UDim2.fromOffset(14, 14)
	photo.Size = UDim2.fromOffset(50, 50)
	photo.BackgroundColor3 = THEME.carte2
	photo.Parent = U.profil
	arrondi(photo, 25)
	contour(photo, 2, THEME.accent, 0.2)
	task.spawn(function()
		local ok, img = pcall(function()
			return Players:GetUserThumbnailAsync(joueur.UserId, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size100x100)
		end)
		if ok then photo.Image = img end
	end)

	texte(U.profil, { Position = UDim2.fromOffset(76, 12), Size = UDim2.new(1, -178, 0, 20), Text = joueur.DisplayName, Font = F.titre, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	U.pNiveau = texte(U.profil, { Position = UDim2.fromOffset(76, 33), Size = UDim2.fromOffset(82, 16), Text = "LEVEL 1", Font = F.titre, TextSize = 12, TextColor3 = THEME.cyan, TextXAlignment = Enum.TextXAlignment.Left })
	U.pXpTexte = texte(U.profil, { Position = UDim2.fromOffset(156, 33), Size = UDim2.new(1, -264, 0, 16), Text = "0 / 100 XP", Font = F.normal, TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })
	U.pPieces = texte(U.profil, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 12), Size = UDim2.fromOffset(96, 20), Text = "0", Font = F.titre, TextSize = 18, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right })
	texte(U.profil, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 32), Size = UDim2.fromOffset(96, 14), Text = "COINS", Font = F.titre, TextSize = 10, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Right })

	local fondXp = arrondi(cadre(U.profil, { Position = UDim2.fromOffset(76, 53), Size = UDim2.new(1, -90, 0, 8), BackgroundColor3 = THEME.carte2 }), 4)
	contour(fondXp, 1, Color3.new(0, 0, 0), 0.35)
	U.pXp = arrondi(cadre(fondXp, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = THEME.cyan }), 4)

	-- 3 mini-colonnes propres pour les stats (au lieu d'une ligne serrée)
	local ligneStats = cadre(U.profil, { Position = UDim2.fromOffset(14, 74), Size = UDim2.new(1, -28, 0, 42), BackgroundTransparency = 1 })
	U.pStatVal = {}
	for i, def in ipairs({ { "kills", "KILLS" }, { "serie", "BEST STREAK" }, { "victoires", "WINS" } }) do
		local col = arrondi(cadre(ligneStats, { Position = UDim2.new((i - 1) / 3, i > 1 and 4 or 0, 0, 0), Size = UDim2.new(1 / 3, i == 2 and -8 or -4, 1, 0), BackgroundColor3 = THEME.carte }), 7)
		texte(col, { Position = UDim2.fromOffset(0, 4), Size = UDim2.new(1, 0, 0, 13), Text = def[2], Font = F.gras, TextSize = 9, TextColor3 = THEME.gris })
		U.pStatVal[def[1]] = texte(col, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 0, 20), Text = "0", Font = F.titre, TextSize = 15, TextColor3 = THEME.texte })
	end
end

-- [UI-A v2] DÉBUT BLOC « DA + VOTE » (2026-12-12, mission LOBBY v2 façon Arène) ---------------------------------
-- La DA d'« Arène des revolvers » pour le VOTE des maps et le panneau SETTINGS : une seule police (Fredoka One),
-- textes blancs à contour sombre, panneaux bleu-gris très sombres arrondis avec un liseré clair, boutons « 3D »
-- (dégradé + lèvre sombre + contour de la même teinte). Outils rangés dans la table DA (un seul local de plus).
local DA = {}
DA.POLICE = Enum.Font.FredokaOne
DA.ENCRE = Color3.fromRGB(22, 24, 38)
DA.C = {
	panneau = Color3.fromRGB(26, 30, 44), carte = Color3.fromRGB(40, 46, 66), carte2 = Color3.fromRGB(58, 66, 94),
	sombre = Color3.fromRGB(16, 18, 30), bleu = Color3.fromRGB(60, 140, 255), dore = Color3.fromRGB(255, 196, 40),
	vert = Color3.fromRGB(140, 230, 50), vertFonce = Color3.fromRGB(32, 96, 20), gris = Color3.fromRGB(170, 180, 206),
	grisBouton = Color3.fromRGB(84, 94, 128), rouge = Color3.fromRGB(255, 70, 80),
}
DA.RELIEF = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(238, 238, 238)),
	ColorSequenceKeypoint.new(0.86, Color3.fromRGB(206, 206, 206)),
	ColorSequenceKeypoint.new(0.875, Color3.fromRGB(150, 150, 150)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(138, 138, 138)),
})
-- icône de SETTINGS (même image que la rangée du lobby : blender/lobby/icones_v2/menu_reglages.png)
DA.IMAGE_REGLAGES = "rbxassetid://109730080796096"
-- écran tactile (boutons plus gros)
function DA.tactile()
	local ok, doigt = pcall(function() return UserInputService.PreferredInput.Name == "Touch" end)
	if ok then return doigt end
	return UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
end
DA.estTactile = DA.tactile()
-- props avec la police de la DA (+ valeurs par défaut) ; props gagne
function DA.props(props, defauts)
	local p = { Font = DA.POLICE }
	for k, v in pairs(defauts or {}) do p[k] = v end
	for k, v in pairs(props or {}) do p[k] = v end
	return p
end
function DA.texte(parent, props) return texte(parent, DA.props(props)) end
function DA.trait(o, ep) return contourTexte(o, ep or 1.5, DA.ENCRE, 0) end
-- même teinte, beaucoup plus sombre (contour d'un bouton et de son texte)
function DA.foncer(c)
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, math.min(1, s * 1.08), v * 0.38)
end
-- coins entièrement ronds (pilule / rond)
function DA.pilule(o)
	local c = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	c.CornerRadius = UDim.new(1, 0)
	c.Parent = o
	return o
end
-- liseré clair très léger (au lieu d'un gros cadre noir)
function DA.lisere(o, transparence)
	return contour(o, 1.5, Color3.new(1, 1, 1), transparence or 0.88)
end
-- bouton « 3D » façon Arène (le son reste au code qui s'en sert, comme les autres boutons de ce script)
function DA.bouton3D(parent, txt, couleur, props)
	local b = bouton(parent, DA.props(props, { Text = txt or "", BackgroundColor3 = couleur, TextColor3 = Color3.new(1, 1, 1), AutoButtonColor = false, TextSize = 18 }))
	arrondi(b, 12)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = DA.RELIEF
	g.Parent = b
	local bord = contour(b, 2, DA.foncer(b.BackgroundColor3), 0)
	local tr = contourTexte(b, 1.5, DA.foncer(b.BackgroundColor3), 0)
	b:GetPropertyChangedSignal("BackgroundColor3"):Connect(function()
		bord.Color = DA.foncer(b.BackgroundColor3)
		tr.Color = DA.foncer(b.BackgroundColor3)
	end)
	animerHover(b, 1.03)
	return b
end

-- vote de la map façon Arène : en haut au centre, sous les pièces du HUD du lobby : « VOTE FOR THE NEXT MAP » + chrono
-- doré, puis 2 ou 3 grandes vignettes (image de la map, numéro, nom, nombre de votes, barre des votes, VOTED)
do
	local L, H, ECART = 212, 124, 12
	U.vote = cadre(U.menu, { Name = "Vote", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 64),
		Size = UDim2.fromOffset(3 * L + 2 * ECART, 44 + H), BackgroundTransparency = 1, Visible = false })
	local entete = DA.pilule(cadre(U.vote, { Name = "Entete", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0),
		Size = UDim2.fromOffset(0, 34), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = DA.C.sombre, BackgroundTransparency = 0.15 }))
	DA.lisere(entete)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 16)
	pad.PaddingRight = UDim.new(0, 5)
	pad.Parent = entete
	local le = liste(entete, 10, true)
	le.VerticalAlignment = Enum.VerticalAlignment.Center
	U.voteTitre = DA.texte(entete, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, Text = "VOTE FOR THE NEXT MAP", TextSize = 18 })
	DA.trait(U.voteTitre, 1.5)
	local chrono = DA.pilule(cadre(entete, { Name = "Chrono", LayoutOrder = 2, Size = UDim2.fromOffset(62, 26), BackgroundColor3 = DA.C.dore }))
	U.voteChrono = DA.texte(chrono, { Size = UDim2.fromScale(1, 1), Text = "", TextSize = 18, TextColor3 = DA.ENCRE })
	local rangee = cadre(U.vote, { Name = "Cartes", Position = UDim2.fromOffset(0, 44), Size = UDim2.new(1, 0, 0, H), BackgroundTransparency = 1 })
	local lr = liste(rangee, ECART, true)
	lr.HorizontalAlignment = Enum.HorizontalAlignment.Center
	U.cartesVote = {}
	for i = 1, 3 do
		local b = bouton(rangee, { Name = "Carte" .. i, LayoutOrder = i, Size = UDim2.fromOffset(L, H), Text = "", BackgroundColor3 = Color3.new(1, 1, 1),
			AutoButtonColor = false, Visible = i <= 2 })
		arrondi(b, 12)
		local grad = Instance.new("UIGradient")
		grad.Rotation = 90
		grad.Parent = b
		local trait = contour(b, 2.5, Color3.new(1, 1, 1), 0.35)
		animerHover(b, 1.04)
		-- (2026-12-10) IMAGE DE LA MAP (vue aérienne, champ « image » de CARTES côté serveur) ; voile sombre en haut et en
		-- bas pour lire les textes. Sans image : le dégradé de couleur de la map.
		local apercu = Instance.new("ImageLabel")
		apercu.Name = "ApercuMap"
		apercu.BackgroundTransparency = 1
		apercu.Size = UDim2.fromScale(1, 1)
		apercu.ScaleType = Enum.ScaleType.Crop
		apercu.Image = ""
		apercu.Parent = b
		arrondi(apercu, 12)
		local voileImg = arrondi(cadre(apercu, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(6, 8, 16), Visible = false }), 12)
		local gradVoile = Instance.new("UIGradient")
		gradVoile.Rotation = 90
		gradVoile.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.62), NumberSequenceKeypoint.new(0.3, 1), NumberSequenceKeypoint.new(0.6, 0.72), NumberSequenceKeypoint.new(1, 0.12) })
		gradVoile.Parent = voileImg
		-- numéro (petit carré blanc en haut à gauche) ; VOTED juste à côté ; nombre de votes en haut à droite
		local num = arrondi(cadre(b, { Name = "Numero", Position = UDim2.fromOffset(8, 8), Size = UDim2.fromOffset(24, 24), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 3 }), 7)
		contour(num, 1.5, DA.ENCRE, 0.2)
		DA.texte(num, { Size = UDim2.fromScale(1, 1), Text = tostring(i), TextSize = 16, TextColor3 = DA.ENCRE, ZIndex = 3 })
		local badge = DA.pilule(cadre(b, { Name = "Vote", Position = UDim2.fromOffset(38, 9), Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X,
			BackgroundColor3 = DA.C.dore, Visible = false, ZIndex = 3 }))
		local pb = Instance.new("UIPadding")
		pb.PaddingLeft = UDim.new(0, 9)
		pb.PaddingRight = UDim.new(0, 9)
		pb.Parent = badge
		DA.texte(badge, { Size = UDim2.fromOffset(0, 22), AutomaticSize = Enum.AutomaticSize.X, Text = "VOTED", TextSize = 13, TextColor3 = DA.ENCRE, ZIndex = 3 })
		local nbVotes = DA.texte(b, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 9), Size = UDim2.fromOffset(90, 22), Text = "0 VOTES",
			TextSize = 16, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 3 })
		DA.trait(nbVotes, 1.6)
		-- nom de la map en bas à gauche
		local nom = DA.texte(b, { Name = "Nom", Position = UDim2.new(0, 10, 1, -42), Size = UDim2.new(1, -20, 0, 28), Text = "", TextScaled = true,
			TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
		local limNom = Instance.new("UITextSizeConstraint")
		limNom.MaxTextSize = 24
		limNom.Parent = nom
		DA.trait(nom, 2)
		-- part des votes
		local fondBarre = arrondi(cadre(b, { Position = UDim2.new(0, 10, 1, -11), Size = UDim2.new(1, -20, 0, 5), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45, ZIndex = 3 }), 3)
		local barre = arrondi(cadre(fondBarre, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = DA.C.dore, ZIndex = 3 }), 3)
		b.Activated:Connect(function()
			sonClic(1.35)
			RE.Voter:FireServer(i)
			U.monVote = i
		end)
		U.cartesVote[i] = { bouton = b, grad = grad, trait = trait, badge = badge, nom = nom, votes = nbVotes, barre = barre,
			apercu = apercu, voileImg = voileImg, num = num }
	end
	-- (2026-12-19, partie automatique) on ne part dans la partie que si on a voté (ou PLAY NOW) : une ligne sous les
	-- vignettes le dit (« VOTE TO JOIN THE MATCH », puis « YOU'RE IN THE NEXT MATCH » en doré)
	local info = DA.pilule(cadre(U.vote, { Name = "InfoVote", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, 8),
		Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = DA.C.sombre, BackgroundTransparency = 0.15,
		Visible = false }))
	DA.lisere(info)
	local padInfo = Instance.new("UIPadding")
	padInfo.PaddingLeft = UDim.new(0, 14)
	padInfo.PaddingRight = UDim.new(0, 14)
	padInfo.Parent = info
	U.voteInfo = info
	U.voteInfoTexte = DA.texte(info, { Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Text = "VOTE TO JOIN THE MATCH", TextSize = 15 })
end
-- [UI-A v2] FIN BLOC « DA + VOTE »

-- voile derrière les panneaux modaux (bloque les clics accidentels derrière + clic pour fermer)
U.voileModal = bouton(gui, {
	Name = "VoileModal", Size = UDim2.fromScale(1, 1), Text = "", AutoButtonColor = false,
	BackgroundColor3 = Color3.fromRGB(8, 10, 18), BackgroundTransparency = 0.42, Visible = false, ZIndex = 4,
	Selectable = false, -- (manette : le voile ferme tout, il ne doit pas pouvoir être choisi)
})

-- message rapide en bas
U.toast = texte(gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -244), Size = UDim2.fromOffset(540, 30), Text = "", Font = F.titre, TextSize = 18, TextTransparency = 1, ZIndex = 20 })
local toastStroke = contourTexte(U.toast, 2, Color3.new(0, 0, 0), 1)
local tweenToast, tweenToastStroke
local function toast(msg, ok)
	U.toast.Text = msg or ""
	U.toast.TextColor3 = ok and THEME.vert or THEME.rouge
	U.toast.TextTransparency = 0
	toastStroke.Transparency = 0
	if tweenToast then tweenToast:Cancel() end
	if tweenToastStroke then tweenToastStroke:Cancel() end
	local ti = TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 1.5)
	tweenToast = TweenService:Create(U.toast, ti, { TextTransparency = 1 })
	tweenToastStroke = TweenService:Create(toastStroke, ti, { Transparency = 1 })
	tweenToast:Play()
	tweenToastStroke:Play()
end

-- [UI-A v2] DÉBUT BLOC « VOTE ADMIN » (apparence seulement : même logique qu'avant) ------------------------------
-- (2026-12-10) SÉLECTION ADMIN DES MAPS (le user : « fais une sélection admin des cartes ») : pendant le vote, une rangée
-- de boutons SOUS les vignettes du vote, visible seulement pour les admins (attribut « Admin ») ; un clic = la partie
-- démarre tout de suite sur cette map (serveur : AdminTest « choisirCarte », liste des maps jouables = attribut « CartesAdmin »)
do
	U.voteAdmin = cadre(U.menu, { Name = "VoteAdmin", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 64 + 44 + 124 + 12), Size = UDim2.fromOffset(600, 64),
		BackgroundColor3 = DA.C.panneau, BackgroundTransparency = 0.1, Visible = false })
	arrondi(U.voteAdmin, 14)
	DA.lisere(U.voteAdmin)
	U.voteAdminTitre = DA.texte(U.voteAdmin, { Position = UDim2.fromOffset(14, 5), Size = UDim2.new(1, -28, 0, 18), Text = "ADMIN  -  PICK THE MAP (STARTS NOW)", TextSize = 14, TextColor3 = DA.C.dore, TextXAlignment = Enum.TextXAlignment.Left })
	DA.trait(U.voteAdminTitre, 1.3)
	local rangee = cadre(U.voteAdmin, { Position = UDim2.fromOffset(10, 26), Size = UDim2.new(1, -20, 0, 30), BackgroundTransparency = 1 })
	local liste = Instance.new("UIListLayout")
	liste.FillDirection = Enum.FillDirection.Horizontal
	liste.HorizontalAlignment = Enum.HorizontalAlignment.Center
	liste.Padding = UDim.new(0, 6)
	liste.SortOrder = Enum.SortOrder.LayoutOrder
	liste.Parent = rangee
	local dejaFait = nil
	U.construireVoteAdmin = function()
		local json = ReplicatedStorage:GetAttribute("CartesAdmin") or "[]"
		if json == dejaFait then return end
		dejaFait = json
		for _, e in ipairs(rangee:GetChildren()) do
			if e:IsA("GuiButton") then e:Destroy() end
		end
		local ok, cartes = pcall(function() return HttpService:JSONDecode(json) end)
		if not ok or type(cartes) ~= "table" then return end
		local n = math.max(1, #cartes)
		for i, info in ipairs(cartes) do
			local okC, couleur = pcall(Color3.fromHex, info.couleur or "")
			if not okC then couleur = DA.C.carte2 end
			local b = DA.bouton3D(rangee, info.nom or info.id, couleur, { LayoutOrder = i, Size = UDim2.new(1 / n, -6 * (n - 1) / n, 1, 0), TextSize = 13, TextScaled = true })
			local lim = Instance.new("UITextSizeConstraint")
			lim.MaxTextSize = 13
			lim.Parent = b
			local pad = Instance.new("UIPadding")
			pad.PaddingLeft = UDim.new(0, 4)
			pad.PaddingRight = UDim.new(0, 4)
			pad.PaddingTop = UDim.new(0, 4)
			pad.PaddingBottom = UDim.new(0, 5)
			pad.Parent = b
			b.Activated:Connect(function()
				sonClic(1.35)
				local r = dossierRemotes:FindFirstChild("AdminTest")
				if r then
					r:FireServer("choisirCarte", info.id)
					toast((info.nom or info.id) .. " - starting", true)
				end
			end)
		end
	end
end
-- [UI-A v2] FIN BLOC « VOTE ADMIN »

-- fabrique d'un panneau modal (style DA nette + animation d'ouverture)
local echellesPanneaux = {}
local function nouveauPanneau(titre, parent, largeur, hauteur)
	local p = cadre(parent, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0.94, 0, 0.86, 0), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.03, Visible = false, ZIndex = 10 })
	local limite = Instance.new("UISizeConstraint")
	limite.MaxSize = Vector2.new(largeur, hauteur)
	limite.Parent = p
	arrondi(p, 14)
	contour(p, 2.5, Color3.new(0, 0, 0), 0.05)
	arrondi(cadre(p, { Position = UDim2.fromOffset(18, 0), Size = UDim2.new(1, -36, 0, 3), BackgroundColor3 = THEME.accent, ZIndex = 11 }), 2)
	local ech = Instance.new("UIScale")
	ech.Parent = p
	echellesPanneaux[p] = ech
	local t = texte(p, { Position = UDim2.fromOffset(24, 16), Size = UDim2.new(1, -100, 0, 30), Text = titre, Font = F.titre, TextSize = 24, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 11 })
	contourTexte(t, 2, Color3.new(0, 0, 0), 0.2)
	local fermer = bouton(p, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 14), Size = UDim2.fromOffset(34, 34), Text = "X", TextSize = 15, BackgroundColor3 = THEME.carte2, AutoButtonColor = false, ZIndex = 11 })
	arrondi(fermer, 8)
	contour(fermer, 1.5, Color3.new(0, 0, 0), 0.25)
	fermer.MouseEnter:Connect(function()
		TweenService:Create(fermer, TweenInfo.new(0.1), { BackgroundColor3 = THEME.rouge }):Play()
	end)
	fermer.MouseLeave:Connect(function()
		TweenService:Create(fermer, TweenInfo.new(0.1), { BackgroundColor3 = THEME.carte2 }):Play()
	end)
	return p, fermer
end

local function animerOuverture(p)
	-- (2026-12-22) manette : un bouton du panneau est choisi d'office (sinon on ne peut rien y faire sans souris)
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		task.defer(function()
			if not p.Visible then return end
			local barre = p:FindFirstChild("Onglets")
			GuiService.SelectedObject = (U.reprendre and U.reprendre.Parent == p and U.reprendre) or (barre and barre:FindFirstChildWhichIsA("GuiButton"))
				or p:FindFirstChildWhichIsA("GuiButton", true)
		end)
	end
	local ech = echellesPanneaux[p]
	if not ech then return end
	ech.Scale = 0.93
	TweenService:Create(ech, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

local function onglets(parent, noms, y, surChoix)
	local barre = cadre(parent, { Position = UDim2.fromOffset(24, y), Size = UDim2.new(1, -48, 0, 34), BackgroundTransparency = 1, ZIndex = 11 })
	liste(barre, 8, true)
	local boutons = {}
	local function choisir(i)
		for j, b in ipairs(boutons) do
			local actif = (j == i)
			TweenService:Create(b, TweenInfo.new(0.12), {
				BackgroundColor3 = actif and THEME.accent or THEME.carte2,
				TextColor3 = actif and THEME.noir or THEME.texte,
			}):Play()
		end
		surChoix(i)
	end
	for i, nom in ipairs(noms) do
		local b = bouton(barre, { Size = UDim2.fromOffset(0, 34), AutomaticSize = Enum.AutomaticSize.X, Text = nom, TextSize = 13, AutoButtonColor = false, LayoutOrder = i, ZIndex = 11 })
		arrondi(b, 8)
		contour(b, 1.5, Color3.new(0, 0, 0), 0.3)
		local p = Instance.new("UIPadding")
		p.PaddingLeft = UDim.new(0, 14)
		p.PaddingRight = UDim.new(0, 14)
		p.Parent = b
		b.Activated:Connect(function()
			sonClic(1.4)
			choisir(i)
		end)
		boutons[i] = b
	end
	return choisir
end

local function zoneDefilante(parent, y, margeBas)
	local s = Instance.new("ScrollingFrame")
	s.Position = UDim2.fromOffset(24, y)
	s.Size = UDim2.new(1, -48, 1, -y - (margeBas or 18))
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ScrollBarThickness = 4
	s.ScrollBarImageColor3 = THEME.gris
	s.AutomaticCanvasSize = Enum.AutomaticSize.Y
	s.CanvasSize = UDim2.new()
	s.ZIndex = 11
	s.Parent = parent
	return s
end

---------------------------------------------------------------------------
-- PANNEAU LOADOUT (skins avec vrai rendu PBR + rareté + confirmation d'achat)
---------------------------------------------------------------------------
local P = {}
local fermerPanneaux
P.loadout, U.fermerLoadout = nouveauPanneau("LOADOUT", gui, 740, 560)
U.lPieces = texte(P.loadout, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -66, 0, 20), Size = UDim2.fromOffset(220, 24), Text = "", Font = F.titre, TextSize = 16, TextColor3 = THEME.accent, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 11 })
U.grilleSkins = zoneDefilante(P.loadout, 64, 54)
do
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.fromOffset(162, 212)
	g.CellPadding = UDim2.fromOffset(10, 10)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = U.grilleSkins
end
U.loadoutAide = texte(P.loadout, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -14), Size = UDim2.new(1, -48, 0, 22), Text = "Select a skin to preview it on your avatar. Click twice to confirm a purchase.", Font = F.normal, TextSize = 12, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 11 })
local cartesSkins = {}
local confirmationAchat = nil -- { id = string, jusqua = number }

-- aperçu 3D propre : garde SurfaceAppearance (PBR), DataModelMesh, Decal, et cadre sur la bounding box
local function apercuArme(vp, id, avecCouteau)
	vp:ClearAllChildren()
	local modele = modeles:FindFirstChild("Sheriff_" .. id)
		or modeles:FindFirstChild("Sheriff_" .. tostring(ReplicatedStorage:GetAttribute("SkinDepart") or "Service"))
	if not modele then return end
	local m = Instance.new("Model")
	local plusGrande, volMax = nil, 0
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal") or ch:IsA("Attachment")) then
					ch:Destroy()
				end
			end
			c.Anchored = true
			c.Parent = m
			local vol = c.Size.X * c.Size.Y * c.Size.Z
			if vol > volMax then plusGrande, volMax = c, vol end
		end
	end
	if not plusGrande then return end
	local poignee = modele:FindFirstChild("Handle")
	m.WorldPivot = (poignee and poignee:IsA("BasePart")) and poignee.CFrame or plusGrande.CFrame
	-- (2026-12-10) BUNDLE : son couteau à lui sous le revolver, lame dans le même sens (les deux armes du bundle)
	local couteau = avecCouteau and poignee and modeles:FindFirstChild("Knife_" .. id)
	local hC = couteau and couteau:FindFirstChild("Handle")
	if hC then
		local cible = poignee.CFrame * CFrame.new(0, -0.72, 0.42)
		for _, p in ipairs(couteau:GetDescendants()) do
			if p:IsA("BasePart") and p.Transparency < 0.95 then
				local c = p:Clone()
				for _, ch in ipairs(c:GetChildren()) do
					if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal")) then ch:Destroy() end
				end
				c.Anchored = true
				c.CFrame = cible * hC.CFrame:ToObjectSpace(p.CFrame)
				c.Parent = m
			end
		end
	end
	local cf, taille = m:GetBoundingBox()
	local droite, haute = cf.LookVector, cf.UpVector
	local regard = haute:Cross(droite)
	local inc = math.rad(8)
	local camCF = CFrame.fromMatrix(cf.Position, droite, haute) * CFrame.Angles(0, 0, -inc)
	local fov = 26
	local aspect = 146 / 96
	local largeur = taille.Z * math.cos(inc) + taille.Y * math.sin(inc)
	local hauteur = taille.Z * math.sin(inc) + taille.Y * math.cos(inc)
	local t = math.tan(math.rad(fov / 2))
	local d = math.max((largeur * 0.56) / (t * aspect), (hauteur * 0.56) / t) + taille.X * 0.5
	local cam = Instance.new("Camera")
	cam.FieldOfView = fov
	cam.CFrame = camCF - regard * d
	cam.Parent = vp
	vp.CurrentCamera = cam
	m.Parent = vp
end

local function majSkins()
	local possedes = {}
	pcall(function() possedes = HttpService:JSONDecode(joueur:GetAttribute("Skins") or "{}") end)
	local equipe = joueur:GetAttribute("Skin")
	local niv = joueur:GetAttribute("Niveau") or 1
	local pieces = joueur:GetAttribute("Pieces") or 0
	local now = os.clock()
	if confirmationAchat and now > confirmationAchat.jusqua then confirmationAchat = nil end
	U.lPieces.Text = formater(pieces) .. " COINS"
	for id, c in pairs(cartesSkins) do
		local s = c.skin
		local enApercu = (skinApercu == id)
		local enConfirm = confirmationAchat ~= nil and confirmationAchat.id == id
		c.bouton.AutoButtonColor = true
		c.bouton.TextColor3 = THEME.noir
		if id == equipe then
			c.bouton.Text = "EQUIPPED"
			c.bouton.BackgroundColor3 = THEME.cyan
			c.bouton.AutoButtonColor = false
			c.info.Text = c.rareteNom .. "  -  In use"
			c.info.TextColor3 = THEME.cyan
			c.trait.Color = THEME.cyan
			c.trait.Transparency = 0
		elseif possedes[id] then
			c.bouton.Text = "EQUIP"
			c.bouton.BackgroundColor3 = THEME.texte
			c.info.Text = c.rareteNom .. "  -  Owned"
			c.info.TextColor3 = THEME.gris
			c.trait.Color = enApercu and THEME.accent or Color3.new(0, 0, 0)
			c.trait.Transparency = enApercu and 0 or 0.25
		elseif s.exclusif then
			-- (2026-12-10) bundle exclusif : pas en vente (prix et obtention décidés plus tard)
			c.bouton.Text = "LIMITED"
			c.bouton.BackgroundColor3 = c.rareteCouleur:Lerp(THEME.carte2, 0.55)
			c.bouton.TextColor3 = Color3.new(1, 1, 1)
			c.bouton.AutoButtonColor = false
			c.info.Text = c.rareteNom .. " BUNDLE"
			c.info.TextColor3 = c.rareteCouleur
			c.trait.Color = enApercu and THEME.accent or c.rareteCouleur
			c.trait.Transparency = enApercu and 0 or 0.1
		elseif niv < s.niveau then
			c.bouton.Text = "LEVEL " .. s.niveau
			c.bouton.BackgroundColor3 = THEME.carte2
			c.bouton.TextColor3 = THEME.gris
			c.bouton.AutoButtonColor = false
			c.info.Text = formater(s.prix) .. " coins"
			c.info.TextColor3 = THEME.gris
			c.trait.Color = enApercu and THEME.accent or Color3.new(0, 0, 0)
			c.trait.Transparency = enApercu and 0 or 0.25
		elseif pieces < s.prix then
			c.bouton.Text = formater(s.prix)
			c.bouton.BackgroundColor3 = Color3.fromRGB(92, 74, 52)
			c.bouton.TextColor3 = Color3.fromRGB(220, 200, 175)
			c.info.Text = "Need " .. formater(s.prix - pieces) .. " more"
			c.info.TextColor3 = THEME.rouge
			c.trait.Color = enApercu and THEME.accent or Color3.new(0, 0, 0)
			c.trait.Transparency = enApercu and 0 or 0.25
		elseif enConfirm then
			c.bouton.Text = "CONFIRM BUY?"
			c.bouton.BackgroundColor3 = THEME.orange
			c.bouton.TextColor3 = Color3.new(1, 1, 1)
			c.info.Text = "Click again (" .. formater(s.prix) .. ")"
			c.info.TextColor3 = THEME.accent
			c.trait.Color = THEME.orange
			c.trait.Transparency = 0
		else
			c.bouton.Text = formater(s.prix)
			c.bouton.BackgroundColor3 = THEME.accent
			c.info.Text = c.rareteNom
			c.info.TextColor3 = c.rareteCouleur
			c.trait.Color = enApercu and THEME.accent or Color3.new(0, 0, 0)
			c.trait.Transparency = enApercu and 0 or 0.25
		end
	end
end

local function construireSkins()
	for _, c in pairs(cartesSkins) do c.cadre:Destroy() end
	cartesSkins = {}
	local brut = ReplicatedStorage:GetAttribute("Skins")
	local ok, skins = pcall(function() return HttpService:JSONDecode(brut or "[]") end)
	if not ok then return end
	for i, s in ipairs(skins) do
		-- (2026-12-10) camos cachés (même modèle qu'un skin visible, autre habillage) : pas dans le LOADOUT, même en
		-- mode admin « tout débloqué » (le user dira plus tard où les mettre)
		if s.camo then continue end
		local rareteCouleur, rareteNom, rareteDegrade = infosRarete(s.prix, s.rarete)
		local carte = arrondi(cadre(U.grilleSkins, { LayoutOrder = i, BackgroundColor3 = THEME.carte, ZIndex = 11 }), 10)
		local trait = contour(carte, 2, Color3.new(0, 0, 0), 0.25)
		-- barre de rareté en bas (même code couleur que les cartes d'armes du HUD)
		local barreR = arrondi(cadre(carte, { Position = UDim2.new(0, 10, 1, -6), Size = UDim2.new(1, -20, 0, 3), BackgroundColor3 = rareteCouleur, ZIndex = 12 }), 2)
		if rareteDegrade then
			-- (2026-12-10) bundle : barre en dégradé qui défile, un peu plus épaisse
			barreR.BackgroundColor3 = Color3.new(1, 1, 1)
			barreR.Size = UDim2.new(1, -20, 0, 4)
			barreR.Position = UDim2.new(0, 10, 1, -7)
			degradeRarete(barreR, rareteDegrade)
		end

		local vpFond = arrondi(bouton(carte, {
			Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0, 96), Text = "", AutoButtonColor = false,
			BackgroundColor3 = rareteCouleur:Lerp(THEME.carte2, 0.72), ZIndex = 12,
		}), 8)
		local vp = Instance.new("ViewportFrame")
		vp.Size = UDim2.fromScale(1, 1)
		vp.BackgroundTransparency = 1
		vp.Ambient = Color3.fromRGB(185, 185, 195)
		vp.LightColor = Color3.new(1, 1, 1)
		vp.LightDirection = Vector3.new(-0.5, -1, -0.6)
		vp.ZIndex = 12
		vp.Parent = vpFond
		apercuArme(vp, s.id, s.bundle == true)
		-- clic sur l'aperçu = prévisualise sur l'avatar 3D derrière sans acheter
		vpFond.Activated:Connect(function()
			sonClic(1.35)
			skinApercu = s.id
			construireAvatarMenu()
			majSkins()
		end)

		texte(carte, { Position = UDim2.fromOffset(12, 110), Size = UDim2.new(1, -24, 0, 20), Text = string.upper(s.nom), Font = F.titre, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 12 })
		local info = texte(carte, { Position = UDim2.fromOffset(12, 130), Size = UDim2.new(1, -24, 0, 16), Text = "", Font = F.gras, TextSize = 11, TextColor3 = THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 12 })
		local b = arrondi(bouton(carte, { Position = UDim2.new(0, 10, 1, -48), Size = UDim2.new(1, -20, 0, 34), Text = "", TextSize = 13, ZIndex = 12 }), 8)
		contour(b, 1.5, Color3.new(0, 0, 0), 0.3)
		b.Activated:Connect(function()
			skinApercu = s.id
			construireAvatarMenu()
			if joueur:GetAttribute("Skin") == s.id then majSkins() return end
			local possedes = {}
			pcall(function() possedes = HttpService:JSONDecode(joueur:GetAttribute("Skins") or "{}") end)
			if possedes[s.id] then
				confirmationAchat = nil
				sonClic(1.3)
				local okB, reussi, msg = pcall(function() return RE.Boutique:InvokeServer("Equiper", s.id) end)
				if okB then toast(msg, reussi) end
				majSkins()
				return
			end
			-- (2026-12-10) bundle exclusif : pas en vente
			if s.exclusif then
				sonClic(0.85)
				toast("Exclusive bundle", false)
				majSkins()
				return
			end
			-- pas encore possédé : vérification niveau / pièces + double clic de confirmation
			local niv = joueur:GetAttribute("Niveau") or 1
			local pieces = joueur:GetAttribute("Pieces") or 0
			if niv < s.niveau then
				sonClic(0.85)
				toast("Level " .. s.niveau .. " required", false)
				majSkins()
				return
			end
			if pieces < s.prix then
				sonClic(0.85)
				toast("Need " .. formater(s.prix - pieces) .. " more coins", false)
				majSkins()
				return
			end
			local now = os.clock()
			if not confirmationAchat or confirmationAchat.id ~= s.id or now > confirmationAchat.jusqua then
				sonClic(1.1)
				confirmationAchat = { id = s.id, jusqua = now + 3 }
				majSkins()
				task.delay(3.05, function()
					if confirmationAchat and confirmationAchat.id == s.id and os.clock() >= confirmationAchat.jusqua then
						confirmationAchat = nil
						majSkins()
					end
				end)
				return
			end
			confirmationAchat = nil
			local okB, reussi, msg = pcall(function() return RE.Boutique:InvokeServer("Acheter", s.id) end)
			if okB then
				if reussi then sonAchat() else sonClic(0.85) end
				toast(msg, reussi)
			end
			majSkins()
		end)
		cartesSkins[s.id] = { cadre = carte, info = info, bouton = b, skin = s, trait = trait, rareteCouleur = rareteCouleur, rareteNom = rareteNom }
	end
	majSkins()
end
ReplicatedStorage:GetAttributeChangedSignal("Skins"):Connect(construireSkins)
construireSkins()

---------------------------------------------------------------------------
-- PANNEAU LEADERBOARDS (top 100)
---------------------------------------------------------------------------
P.classements, U.fermerClassements = nouveauPanneau("LEADERBOARDS", gui, 640, 560)
U.cMoi = texte(P.classements, { Position = UDim2.fromOffset(24, 100), Size = UDim2.new(1, -48, 0, 20), Text = "", Font = F.gras, TextSize = 13, TextColor3 = THEME.cyan, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 11 })
U.cListe = zoneDefilante(P.classements, 128)
liste(U.cListe, 5)
local TYPES_CLASSEMENT = { { "kills", "KILLS", "KillsTotal" }, { "serie", "BEST KILL STREAK", "MeilleureSerie" }, { "victoires", "BEST WIN STREAK", "MeilleureSuite" } }
local typeClassement = 1
local cacheClient = {}

local function afficherClassement()
	for _, c in ipairs(U.cListe:GetChildren()) do
		if c:IsA("Frame") or c:IsA("TextLabel") then c:Destroy() end
	end
	local t = TYPES_CLASSEMENT[typeClassement]
	U.cMoi.Text = "YOUR RECORD: " .. formater(joueur:GetAttribute(t[3]) or 0)
	local data = cacheClient[t[1]]
	if not data then
		texte(U.cListe, { Size = UDim2.new(1, 0, 0, 30), Text = "Loading...", Font = F.normal, TextColor3 = THEME.gris, ZIndex = 11 })
		return
	end
	if not data.dispo then
		texte(U.cListe, { Size = UDim2.new(1, 0, 0, 60), Text = "Leaderboards work once the game is published\n(and API access is turned on in Studio).", Font = F.normal, TextSize = 14, TextColor3 = THEME.gris, TextWrapped = true, ZIndex = 11 })
		return
	end
	if #data.liste == 0 then
		texte(U.cListe, { Size = UDim2.new(1, 0, 0, 30), Text = "No one yet. Be the first!", Font = F.normal, TextColor3 = THEME.gris, ZIndex = 11 })
		return
	end
	for i, e in ipairs(data.liste) do
		local moi = e.u == joueur.UserId
		local ligne = arrondi(cadre(U.cListe, { Size = UDim2.new(1, -8, 0, 36), BackgroundColor3 = moi and Color3.fromRGB(68, 54, 24) or THEME.carte, LayoutOrder = i, ZIndex = 11 }), 7)
		if moi then contour(ligne, 1.5, THEME.accent, 0.2) end
		local couleurRang = (i == 1 and Color3.fromRGB(255, 210, 40)) or (i == 2 and Color3.fromRGB(210, 218, 232)) or (i == 3 and Color3.fromRGB(220, 140, 74)) or THEME.gris
		if i <= 3 then
			arrondi(cadre(ligne, { Position = UDim2.fromOffset(4, 7), Size = UDim2.new(0, 3, 1, -14), BackgroundColor3 = couleurRang, ZIndex = 12 }), 2)
		end
		texte(ligne, { Position = UDim2.fromOffset(14, 0), Size = UDim2.fromOffset(46, 36), Text = "#" .. e.r, Font = F.titre, TextSize = 15, TextColor3 = couleurRang, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 12 })
		texte(ligne, { Position = UDim2.fromOffset(64, 0), Size = UDim2.new(1, -176, 1, 0), Text = tostring(e.n), TextSize = 15, TextColor3 = moi and THEME.accent or THEME.texte, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 12 })
		texte(ligne, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 0), Size = UDim2.fromOffset(100, 36), Text = formater(e.v), Font = F.titre, TextSize = 15, TextColor3 = i == 1 and THEME.accent or THEME.texte, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 12 })
	end
end

local function chargerClassement()
	local t = TYPES_CLASSEMENT[typeClassement]
	afficherClassement()
	task.spawn(function()
		local ok, data = pcall(function() return RE.Classements:InvokeServer(t[1]) end)
		if ok and type(data) == "table" then
			cacheClient[t[1]] = data
			if TYPES_CLASSEMENT[typeClassement] == t then afficherClassement() end
		end
	end)
end
U.choisirClassement = onglets(P.classements, { "KILLS", "BEST KILL STREAK", "BEST WIN STREAK" }, 58, function(i)
	typeClassement = i
	chargerClassement()
end)

-- [UI-A v2] DÉBUT BLOC « SETTINGS » (apparence façon Arène ; réglages, sauvegarde et logique identiques) ---------
---------------------------------------------------------------------------
-- PANNEAU SETTINGS (toggles animés, fonds de test crosshair, preset AZERTY/QWERTY)
---------------------------------------------------------------------------
-- (2026-12-12, LOBBY v2) même cadre que les menus du lobby : ~72 % x 78 % de l'écran (90 % au doigt), centré, icône +
-- titre en haut à gauche, croix ronde rouge en haut à droite, onglets en pilules, une carte arrondie par réglage.
do
	local p = cadre(gui, { Name = "Reglages", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = DA.estTactile and UDim2.fromScale(0.9, 0.9) or UDim2.fromScale(0.72, 0.78), BackgroundColor3 = DA.C.panneau,
		BackgroundTransparency = 0.04, Visible = false, ZIndex = 10, Active = true })
	local limite = Instance.new("UISizeConstraint")
	-- (LOBBY v4, MENUS) un peu plus grand : les lignes respirent (même largeur que les petits menus du lobby)
	limite.MaxSize = Vector2.new(820, 640)
	limite.Parent = p
	arrondi(p, 18)
	DA.lisere(p)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(196, 198, 210))
	g.Parent = p
	local ech = Instance.new("UIScale")
	ech.Parent = p
	echellesPanneaux[p] = ech
	local icone = Instance.new("ImageLabel")
	icone.Name = "Icone"
	icone.BackgroundTransparency = 1
	icone.Image = DA.IMAGE_REGLAGES
	icone.ScaleType = Enum.ScaleType.Fit
	icone.Position = UDim2.fromOffset(18, 12)
	icone.Size = UDim2.fromOffset(48, 48)
	icone.ZIndex = 11
	icone.Parent = p
	local t = DA.texte(p, { Name = "Titre", Position = UDim2.fromOffset(76, 14), Size = UDim2.new(1, -150, 0, 44), Text = "SETTINGS", TextSize = 32,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 11 })
	DA.trait(t, 2.2)
	local taille = DA.estTactile and 50 or 44
	local fermer = DA.pilule(DA.bouton3D(p, "X", DA.C.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 14),
		Size = UDim2.fromOffset(taille, taille), TextSize = 24, ZIndex = 12 }))
	P.reglages, U.fermerReglages = p, fermer
end
-- onglets en pilules (bleu = choisi) ; renvoie choisir(i), comme onglets()
function DA.onglets(parent, noms, y, surChoix)
	local h = DA.estTactile and 46 or 40
	local barre = cadre(parent, { Name = "Onglets", Position = UDim2.fromOffset(24, y), Size = UDim2.new(1, -48, 0, h), BackgroundTransparency = 1, ZIndex = 11 })
	local l = liste(barre, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local boutons = {}
	local function choisir(i)
		for j, b in ipairs(boutons) do
			local actif = (j == i)
			b.BackgroundColor3 = actif and DA.C.bleu or DA.C.carte
			b.TextColor3 = actif and Color3.new(1, 1, 1) or DA.C.gris
		end
		surChoix(i)
	end
	for i, nom in ipairs(noms) do
		local b = DA.pilule(DA.bouton3D(barre, nom, DA.C.carte, { Size = UDim2.fromOffset(0, h - 4), AutomaticSize = Enum.AutomaticSize.X,
			TextSize = DA.estTactile and 18 or 17, TextColor3 = DA.C.gris, LayoutOrder = i, ZIndex = 11 }))
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0, 18)
		pad.PaddingRight = UDim.new(0, 18)
		pad.Parent = b
		b.Activated:Connect(function()
			sonClic(1.4)
			choisir(i)
		end)
		boutons[i] = b
	end
	return choisir
end

local pages = {}
local rafraichir = {}
local rafraichirTouches = {}
local majApercu
local capture = nil

local function changement()
	for _, f in ipairs(rafraichir) do f() end
	if majApercu then majApercu() end
	publierReglages(true)
end

local ordreLigne = 0
local function ligne(parent, libelle, hauteur)
	ordreLigne += 1
	local f = arrondi(cadre(parent, { Size = UDim2.new(1, -10, 0, hauteur or (DA.estTactile and 58 or 54)), BackgroundColor3 = DA.C.carte, LayoutOrder = ordreLigne, ZIndex = 11 }), 12)
	DA.lisere(f, 0.93)
	-- (LOBBY v4, MENUS) relief léger (haut un peu plus clair), comme les cartes et panneaux du lobby
	local relief = Instance.new("UIGradient")
	relief.Rotation = 90
	relief.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(212, 214, 226))
	relief.Parent = f
	-- un libellé long (ou traduit plus long) passe sur 2 lignes / rétrécit au lieu de déborder
	local lbl = DA.texte(f, { Name = "Libelle", Position = UDim2.fromOffset(16, 6), Size = UDim2.new(0.45, -16, 1, -12), Text = libelle, TextSize = 18,
		TextScaled = true, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 12 })
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 18
	lim.Parent = lbl
	DA.trait(lbl, 1.4)
	return f
end

local function curseur(parent, libelle, cle, mini, maxi, pas, format)
	local f = ligne(parent, libelle)
	-- (LOBBY v4, MENUS) la valeur dans une petite pilule sombre (avant : un petit chiffre doré perdu à droite)
	local fondValeur = DA.pilule(cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(72, 32), BackgroundColor3 = DA.C.sombre, ZIndex = 12 }))
	contour(fondValeur, 1.5, DA.ENCRE, 0.2)
	local valeur = DA.texte(fondValeur, { Size = UDim2.fromScale(1, 1), TextSize = 19, TextColor3 = DA.C.dore, ZIndex = 13 })
	DA.trait(valeur, 1.5)
	local piste = arrondi(cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -94, 0.5, 0), Size = UDim2.new(0.38, 0, 0, 12), BackgroundColor3 = DA.C.sombre, ZIndex = 12 }), 6)
	contour(piste, 1.5, DA.ENCRE, 0.2)
	local plein = arrondi(cadre(piste, { Size = UDim2.fromScale(0, 1), BackgroundColor3 = DA.C.bleu, ZIndex = 12 }), 6)
	-- (LOBBY v4, MENUS) relief du remplissage (haut plus clair)
	local reliefPlein = Instance.new("UIGradient")
	reliefPlein.Rotation = 90
	reliefPlein.Color = ColorSequence.new(Color3.fromRGB(150, 200, 255), Color3.new(1, 1, 1))
	reliefPlein.Parent = plein
	local poignee = arrondi(cadre(piste, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0, 0.5), Size = DA.estTactile and UDim2.fromOffset(30, 30) or UDim2.fromOffset(26, 26), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 13 }), 15)
	contour(poignee, 2, DA.ENCRE, 0)
	local function maj()
		local a = math.clamp((REG[cle] - mini) / (maxi - mini), 0, 1)
		plein.Size = UDim2.fromScale(a, 1)
		poignee.Position = UDim2.fromScale(a, 0.5)
		valeur.Text = format and format(REG[cle]) or tostring(REG[cle])
	end
	local tire = false
	local function regler(x)
		local a = math.clamp((x - piste.AbsolutePosition.X) / math.max(1, piste.AbsoluteSize.X), 0, 1)
		local v = mini + a * (maxi - mini)
		v = math.clamp(math.floor(v / pas + 0.5) * pas, mini, maxi)
		v = tonumber(string.format("%.2f", v))
		if v ~= REG[cle] then
			REG[cle] = v
			changement()
		end
	end
	local zone = Instance.new("TextButton")
	zone.AnchorPoint = Vector2.new(0, 0.5)
	zone.Position = UDim2.new(0, -12, 0.5, 0)
	zone.Size = UDim2.new(1, 24, 0, DA.estTactile and 44 or 32)
	zone.BackgroundTransparency = 1
	zone.Text = ""
	zone.ZIndex = 14
	zone.Parent = piste
	zone.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			tire = true
			regler(input.Position.X)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if tire and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			regler(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then tire = false end
	end)
	table.insert(rafraichir, maj)
	maj()
end

local function interrupteur(parent, libelle, cle)
	local f = ligne(parent, libelle)
	local b = DA.pilule(bouton(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -16, 0.5, 0), Size = UDim2.fromOffset(64, 32), Text = "", AutoButtonColor = false, ZIndex = 12 }))
	contour(b, 2, DA.ENCRE, 0.1)
	local relief = Instance.new("UIGradient")
	relief.Rotation = 90
	relief.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(200, 200, 200))
	relief.Parent = b
	local rond = DA.pilule(cadre(b, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 3, 0.5, 0), Size = UDim2.fromOffset(26, 26), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 13 }))
	contour(rond, 1.5, DA.ENCRE, 0.1)
	local init = true
	local function maj()
		local actif = REG[cle] == true
		local posCible = actif and UDim2.new(1, -29, 0.5, 0) or UDim2.new(0, 3, 0.5, 0)
		local colCible = actif and DA.C.vert or DA.C.sombre
		if init then
			b.BackgroundColor3 = colCible
			rond.Position = posCible
			init = false
		else
			local ti = TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			TweenService:Create(b, ti, { BackgroundColor3 = colCible }):Play()
			TweenService:Create(rond, ti, { Position = posCible }):Play()
		end
	end
	b.Activated:Connect(function()
		sonClic(REG[cle] and 1.05 or 1.4)
		REG[cle] = not REG[cle]
		changement()
	end)
	table.insert(rafraichir, maj)
	maj()
	return f
end

local function choix(parent, libelle, cle, options, afficher)
	local f = ligne(parent, libelle)
	local boite = cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -16, 0.5, 0), Size = DA.estTactile and UDim2.fromOffset(280, 44) or UDim2.fromOffset(250, 36), BackgroundTransparency = 1, ZIndex = 12 })
	local g = DA.pilule(DA.bouton3D(boite, "<", DA.C.bleu, { Size = UDim2.fromScale(1, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY, TextSize = 20, ZIndex = 12 }))
	local d = DA.pilule(DA.bouton3D(boite, ">", DA.C.bleu, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromScale(1, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY, TextSize = 20, ZIndex = 12 }))
	local etiquette = DA.texte(boite, { Position = UDim2.fromOffset(DA.estTactile and 50 or 42, 0), Size = UDim2.new(1, DA.estTactile and -100 or -84, 1, 0), TextSize = 17, TextScaled = true, ZIndex = 12 })
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 17
	lim.Parent = etiquette
	DA.trait(etiquette, 1.4)
	-- afficher (optionnel, 2026-12-11) : texte affiché pour une valeur (ex. nom de la langue au lieu de son code)
	local function maj() etiquette.Text = afficher and afficher(REG[cle]) or string.upper(tostring(REG[cle])) end
	local function decaler(n)
		sonClic(1.3)
		local i = table.find(options, REG[cle]) or 1
		REG[cle] = options[(i - 1 + n) % #options + 1]
		changement()
	end
	g.Activated:Connect(function() decaler(-1) end)
	d.Activated:Connect(function() decaler(1) end)
	table.insert(rafraichir, maj)
	maj()
	return f
end

local function couleurs(parent, libelle, cle, palette)
	local f = ligne(parent, libelle)
	local boite = cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -16, 0.5, 0), Size = UDim2.fromOffset(#palette * 36 - 8, 32), BackgroundTransparency = 1, ZIndex = 12 })
	local l = liste(boite, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local pastilles = {}
	for i, hex in ipairs(palette) do
		local b = DA.pilule(bouton(boite, { Size = UDim2.fromOffset(28, 28), Text = "", BackgroundColor3 = Color3.fromHex(hex), LayoutOrder = i, AutoButtonColor = false, ZIndex = 12 }))
		local s = contour(b, 2, DA.ENCRE, 0.1)
		b.Activated:Connect(function()
			sonClic(1.35)
			REG[cle] = hex
			changement()
		end)
		pastilles[hex] = s
	end
	-- couleur choisie : anneau blanc épais
	local function maj()
		for hex, s in pairs(pastilles) do
			local choisie = (hex == REG[cle])
			s.Color = choisie and Color3.new(1, 1, 1) or DA.ENCRE
			s.Thickness = choisie and 3 or 2
			s.Transparency = choisie and 0 or 0.1
		end
	end
	table.insert(rafraichir, maj)
	maj()
end

local function majTouches()
	for _, f in ipairs(rafraichirTouches) do f() end
end

local function ligneTouche(parent, action, libelle, ordre)
	local f = ligne(parent, libelle, DA.estTactile and 52 or 48)
	f.LayoutOrder = ordre
	local b = DA.pilule(bouton(f, DA.props({ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(210, 34), TextSize = 15, TextScaled = true, AutoButtonColor = false, ZIndex = 12 })))
	local lim = Instance.new("UITextSizeConstraint")
	lim.MaxTextSize = 15
	lim.Parent = b
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0, 10)
	pad.PaddingRight = UDim.new(0, 10)
	pad.PaddingTop = UDim.new(0, 7)
	pad.PaddingBottom = UDim.new(0, 7)
	pad.Parent = b
	contour(b, 1.5, DA.ENCRE, 0.1)
	local function maj()
		local enCapture = capture == action
		b.Text = enCapture and "PRESS A KEY (ESC CANCEL)" or nomTouche(REG.touches[action])
		b.BackgroundColor3 = enCapture and DA.C.dore or DA.C.sombre
		b.TextColor3 = enCapture and DA.ENCRE or Color3.new(1, 1, 1)
	end
	b.Activated:Connect(function()
		sonClic(1.15)
		capture = action
		majTouches()
	end)
	table.insert(rafraichirTouches, maj)
	maj()
end

UserInputService.InputBegan:Connect(function(input)
	if capture then
		local nom
		if input.UserInputType == Enum.UserInputType.Keyboard then
			if input.KeyCode == Enum.KeyCode.Escape then
				sonClic(0.9, true)
				capture = nil
				majTouches()
				return
			end
			nom = input.KeyCode.Name
		elseif input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.MouseButton2 or input.UserInputType == Enum.UserInputType.MouseButton3 then
			nom = input.UserInputType.Name
		else
			return
		end
		local action = capture
		local ancien = REG.touches[action]
		local echangeAvec
		for a, b in pairs(REG.touches) do
			if b == nom and a ~= action then
				REG.touches[a] = ancien
				echangeAvec = LIBELLE_ACTION[a] or a
			end
		end
		REG.touches[action] = nom
		capture = nil
		sonClic(1.4, true)
		if echangeAvec then toast("Swapped with " .. echangeAvec, true) end
		majTouches()
		changement()
		return
	end
end)

do
	local yPages = 72 + (DA.estTactile and 46 or 40) + 14
	for i = 1, 4 do
		local page = zoneDefilante(P.reglages, yPages)
		page.Visible = false
		page.ScrollBarThickness = DA.estTactile and 3 or 5
		page.ScrollBarImageTransparency = 0.35
		liste(page, 8)
		local marge = Instance.new("UIPadding")
		marge.PaddingTop = UDim.new(0, 2)
		marge.PaddingBottom = UDim.new(0, 8)
		marge.Parent = page
		pages[i] = page
	end
	U.choisirPage = DA.onglets(P.reglages, { "GAMEPLAY", "CROSSHAIR", "AUDIO", "CONTROLS" }, 72, function(i)
		capture = nil
		majTouches()
		for j, page in ipairs(pages) do page.Visible = (j == i) end
	end)

	-- GAMEPLAY
	-- (2026-12-11) LANGUE du jeu (traduite par ClientTraduction) ; AUTO = langue du compte Roblox
	do
		local Traduction = require(ReplicatedStorage:WaitForChild("Traduction"))
		choix(pages[1], "Language", "langue", Traduction.CODES, function(code)
			if code == "auto" then
				-- (LOBBY v5) même source que ClientTraduction (LocaleId, repli RobloxLocaleId, « TestLocale » en Studio)
				return "AUTO (" .. (Traduction.NOMS[Traduction.langueDuCompte(joueur)] or "ENGLISH") .. ")"
			end
			return Traduction.NOMS[code] or string.upper(tostring(code))
		end)
	end
	curseur(pages[1], "Camera sensitivity", "sensi", 0.1, 3, 0.05, function(v) return string.format("%.2f", v) end)
	curseur(pages[1], "Aim sensitivity (multiplier)", "sensiVisee", 0.2, 1.5, 0.05, function(v) return string.format("%.2f", v) end)
	-- (2026-12-21, revu le 12-22) AIDE À LA VISÉE (ArenaJeu, CFG.AIDE_VISEE). Téléphone / tablette : forte (par défaut) /
	-- normale / coupée. Console (manette) : normale (par défaut) / coupée seulement. Clavier et souris : pas d'aide, donc
	-- pas de ligne. Suit en direct l'entrée préférée du joueur.
	do
		local NOMS_AIDE = { fort = "STRONG", normal = "NORMAL", off = "OFF" }
		local manette = false
		local valeurs = { "fort", "normal", "off" } -- (la même table est gardée : choix() la relit à chaque clic)
		local ligneAide = choix(pages[1], "Aim assist", "aideVisee", valeurs, function(v)
			if manette and v ~= "off" then return NOMS_AIDE.normal end
			return NOMS_AIDE[v] or NOMS_AIDE.fort
		end)
		local majTexte = rafraichir[#rafraichir] -- (celui que choix() vient d'ajouter)
		local function majLigneAide()
			local ok, entree = pcall(function() return UserInputService.PreferredInput end)
			local doigt = (ok and entree == Enum.PreferredInput.Touch) or (not ok and DA.estTactile)
			manette = ok and entree == Enum.PreferredInput.Gamepad
			table.clear(valeurs)
			if not manette then table.insert(valeurs, "fort") end
			table.insert(valeurs, "normal")
			table.insert(valeurs, "off")
			ligneAide.Visible = doigt or manette
			majTexte()
		end
		majLigneAide()
		pcall(function() UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(majLigneAide) end)
	end
	curseur(pages[1], "Field of view", "fov", 70, 100, 1, function(v) return tostring(math.floor(v)) end)
	interrupteur(pages[1], "Show key hints in game", "aides")

	-- CROSSHAIR : aperçu en haut avec choix du fond (vraies couleurs DA)
	local FONDS_TEST = {
		{ "SKY", Color3.fromRGB(95, 196, 255), Color3.fromRGB(65, 142, 235) },
		{ "CREAM", Color3.fromRGB(242, 236, 214), Color3.fromRGB(205, 198, 174) },
		{ "ORANGE", Color3.fromRGB(255, 140, 20), Color3.fromRGB(190, 82, 10) },
		{ "DARK", Color3.fromRGB(48, 54, 72), Color3.fromRGB(24, 28, 38) },
	}
	local apercu = arrondi(cadre(pages[2], { Size = UDim2.new(1, -10, 0, 130), BackgroundColor3 = Color3.new(1, 1, 1), LayoutOrder = -1, ZIndex = 11 }), 12)
	DA.lisere(apercu, 0.8)
	local grad = Instance.new("UIGradient")
	grad.Color = ColorSequence.new(FONDS_TEST[1][2], FONDS_TEST[1][3])
	grad.Rotation = 90
	grad.Parent = apercu
	local zoneViseur = cadre(apercu, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromOffset(100, 100), BackgroundTransparency = 1, ZIndex = 12 })
	-- sélecteur de fond en bas à droite de l'aperçu
	local barreFonds = cadre(apercu, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -8, 1, -8), Size = UDim2.fromOffset(320, 26), BackgroundTransparency = 1, ZIndex = 13 })
	local lf = liste(barreFonds, 5, true)
	lf.HorizontalAlignment = Enum.HorizontalAlignment.Right
	local btnsFond = {}
	local function choisirFond(idx)
		grad.Color = ColorSequence.new(FONDS_TEST[idx][2], FONDS_TEST[idx][3])
		for j, b in ipairs(btnsFond) do
			b.BackgroundColor3 = (j == idx) and DA.C.dore or DA.C.sombre
			b.TextColor3 = (j == idx) and DA.ENCRE or Color3.new(1, 1, 1)
		end
	end
	for i, fd in ipairs(FONDS_TEST) do
		local bf = DA.pilule(bouton(barreFonds, DA.props({ Size = UDim2.fromOffset(0, 26), AutomaticSize = Enum.AutomaticSize.X, Text = fd[1], TextSize = 13, AutoButtonColor = false, LayoutOrder = i, ZIndex = 13 })))
		contour(bf, 1.5, DA.ENCRE, 0.1)
		local p = Instance.new("UIPadding")
		p.PaddingLeft = UDim.new(0, 10)
		p.PaddingRight = UDim.new(0, 10)
		p.Parent = bf
		bf.Activated:Connect(function()
			sonClic(1.4)
			choisirFond(i)
		end)
		btnsFond[i] = bf
	end
	choisirFond(1)

	majApercu = function()
		local maj = construireViseur(zoneViseur, REG)
		maj(REG.viseurEcart)
	end
	majApercu()
	choix(pages[2], "Style", "viseurStyle", STYLES_VISEUR)
	couleurs(pages[2], "Color", "viseurCouleur", COULEURS_VISEUR)
	curseur(pages[2], "Size", "viseurTaille", 0.4, 2.5, 0.1, function(v) return string.format("%.1f", v) end)
	curseur(pages[2], "Gap", "viseurEcart", 0, 16, 1, function(v) return tostring(math.floor(v)) end)
	curseur(pages[2], "Thickness", "viseurEpaisseur", 1, 5, 1, function(v) return tostring(math.floor(v)) end)
	interrupteur(pages[2], "Outline", "viseurContour")
	interrupteur(pages[2], "Dynamic (opens when moving / shooting)", "viseurDynamique")
	local hBouton = DA.estTactile and 50 or 46
	local resetViseur = DA.bouton3D(pages[2], "RESET CROSSHAIR", DA.C.grisBouton, { Size = UDim2.new(1, -10, 0, hBouton), TextSize = 18, LayoutOrder = 1000, ZIndex = 11 })
	resetViseur.Activated:Connect(function()
		sonClic(1.1)
		for _, cle in ipairs({ "viseurStyle", "viseurCouleur", "viseurTaille", "viseurEcart", "viseurEpaisseur", "viseurContour", "viseurDynamique" }) do
			REG[cle] = DEFAUTS[cle]
		end
		changement()
		toast("Crosshair reset", true)
	end)

	-- AUDIO
	interrupteur(pages[3], "Music", "musique")
	curseur(pages[3], "Music volume", "volMusique", 0, 1, 0.05, function(v) return math.floor(v * 100) .. "%" end)
	curseur(pages[3], "Effects volume", "volEffets", 0, 1, 0.05, function(v) return math.floor(v * 100) .. "%" end)
	if #MUSIQUES == 0 then
		DA.texte(pages[3], { Size = UDim2.new(1, -10, 0, 30), Text = "Music tracks coming soon.", TextSize = 15, TextColor3 = DA.C.gris, TextXAlignment = Enum.TextXAlignment.Left, LayoutOrder = 1000, ZIndex = 11 })
	end

	-- CONTROLS : presets QWERTY / AZERTY + liste complète + reset
	local barrePresets = cadre(pages[4], { Size = UDim2.new(1, -10, 0, hBouton), BackgroundTransparency = 1, LayoutOrder = 0, ZIndex = 11 })
	local btnQwerty = DA.bouton3D(barrePresets, "PRESET: QWERTY (WASD)", DA.C.bleu, { Size = UDim2.new(0.5, -5, 1, 0), TextSize = 16, ZIndex = 11 })
	local btnAzerty = DA.bouton3D(barrePresets, "PRESET: AZERTY (ZQSD)", DA.C.bleu, { Position = UDim2.new(0.5, 5, 0, 0), Size = UDim2.new(0.5, -5, 1, 0), TextSize = 16, ZIndex = 11 })
	btnQwerty.Activated:Connect(function()
		sonClic(1.3)
		REG.touches.Avancer, REG.touches.Reculer, REG.touches.Gauche, REG.touches.Droite, REG.touches.ArmeRapide = "W", "S", "A", "D", "Q"
		capture = nil
		majTouches()
		changement()
		toast("QWERTY controls applied", true)
	end)
	btnAzerty.Activated:Connect(function()
		sonClic(1.3)
		REG.touches.Avancer, REG.touches.Reculer, REG.touches.Gauche, REG.touches.Droite, REG.touches.ArmeRapide = "Z", "S", "Q", "D", "A"
		capture = nil
		majTouches()
		changement()
		toast("AZERTY controls applied", true)
	end)

	for i, a in ipairs(ACTIONS) do ligneTouche(pages[4], a[1], a[2], i) end
	local reset = DA.bouton3D(pages[4], "RESET TO DEFAULT", DA.C.grisBouton, { Size = UDim2.new(1, -10, 0, hBouton), TextSize = 18, LayoutOrder = 1000, ZIndex = 11 })
	reset.Activated:Connect(function()
		sonClic(1.1)
		REG.touches = copie(DEFAUTS.touches)
		capture = nil
		majTouches()
		changement()
		toast("Controls reset", true)
	end)
	U.choisirPage(1)
end
-- [UI-A v2] FIN BLOC « SETTINGS »

---------------------------------------------------------------------------
-- MENU PAUSE (en partie) : résumé du match + boutons nets
---------------------------------------------------------------------------
P.pause = cadre(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(344, 326), BackgroundColor3 = THEME.fond, BackgroundTransparency = 0.03, Visible = false, ZIndex = 10 })
arrondi(P.pause, 14)
contour(P.pause, 2.5, Color3.new(0, 0, 0), 0.05)
arrondi(cadre(P.pause, { Position = UDim2.fromOffset(18, 0), Size = UDim2.new(1, -36, 0, 3), BackgroundColor3 = THEME.accent, ZIndex = 11 }), 2)
echellesPanneaux[P.pause] = Instance.new("UIScale")
echellesPanneaux[P.pause].Parent = P.pause
local pauseTitre = texte(P.pause, { Position = UDim2.fromOffset(0, 18), Size = UDim2.new(1, 0, 0, 30), Text = "PAUSED", Font = F.titre, TextSize = 28, ZIndex = 11 })
contourTexte(pauseTitre, 2, Color3.new(0, 0, 0), 0.15)
U.pauseStats = texte(P.pause, { Position = UDim2.fromOffset(16, 52), Size = UDim2.new(1, -32, 0, 20), Text = "", Font = F.gras, TextSize = 12, TextColor3 = THEME.cyan, ZIndex = 11 })
U.reprendre = arrondi(bouton(P.pause, { Position = UDim2.new(0, 24, 0, 86), Size = UDim2.new(1, -48, 0, 50), Text = "RESUME", BackgroundColor3 = THEME.accent, TextColor3 = THEME.noir, AutoButtonColor = false, ZIndex = 11 }), 10)
contour(U.reprendre, 2, Color3.new(0, 0, 0), 0.1)
animerHover(U.reprendre, 1.02)
U.pauseReglages = arrondi(bouton(P.pause, { Position = UDim2.new(0, 24, 0, 148), Size = UDim2.new(1, -48, 0, 50), Text = "SETTINGS", BackgroundColor3 = THEME.carte2, AutoButtonColor = false, ZIndex = 11 }), 10)
contour(U.pauseReglages, 1.5, Color3.new(0, 0, 0), 0.25)
animerHover(U.pauseReglages, 1.02)
U.quitter = arrondi(bouton(P.pause, { Position = UDim2.new(0, 24, 0, 210), Size = UDim2.new(1, -48, 0, 50), Text = "LEAVE MATCH", BackgroundColor3 = THEME.carte, TextColor3 = THEME.rouge, AutoButtonColor = false, ZIndex = 11 }), 10)
contour(U.quitter, 1.5, THEME.rouge, 0.45)
animerHover(U.quitter, 1.02)
texte(P.pause, { Position = UDim2.new(0, 0, 1, -34), Size = UDim2.new(1, 0, 0, 20), Text = "", Font = F.normal, TextSize = 12, TextColor3 = THEME.gris, Name = "Aide", ZIndex = 11 })

---------------------------------------------------------------------------
-- LOGIQUE DU MENU
---------------------------------------------------------------------------
local enArene = false

local function majResumePause()
	local carte = ReplicatedStorage:GetAttribute("Carte") or ""
	local ok, scores = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Scores") or "[]") end)
	local rang, k, m
	if ok and type(scores) == "table" then
		for i, s in ipairs(scores) do
			if s.u == joueur.UserId then rang, k, m = i, s.k, s.m break end
		end
	end
	if rang then
		U.pauseStats.Text = string.format("%s  -  #%d   %d K / %d D", carte, rang, k or 0, m or 0)
	else
		U.pauseStats.Text = carte
	end
end

local function majUIOuverte()
	local ouvert = P.pause.Visible or P.reglages.Visible or P.loadout.Visible or P.classements.Visible
	-- (2026-12-12) lobby où l'on marche : les réglages prennent le voile du lobby (ClientLobby), qui reste SOUS sa rangée
	-- d'icônes -> un clic sur un autre menu de la rangée ferme les réglages et ouvre ce menu du premier coup
	local reglagesLobby = (not enArene) and ReplicatedStorage:GetAttribute("LobbyMonde") == true and P.reglages.Visible
	U.voileModal.Visible = ouvert and not reglagesLobby
	-- (2026-12-22, manette) panneau fermé : son bouton n'est plus choisi, les touches reviennent au jeu
	local choisi = GuiService.SelectedObject
	if choisi then
		for _, p in pairs(P) do
			if not p.Visible and choisi:IsDescendantOf(p) then GuiService.SelectedObject = nil end
		end
	end
	joueur:SetAttribute("ReglagesLobby", reglagesLobby)
	joueur:SetAttribute("UIOuverte", enArene and ouvert)
end

fermerPanneaux = function()
	local etaitApercu = skinApercu ~= nil
	skinApercu = nil
	confirmationAchat = nil
	for nom, p in pairs(P) do
		if nom ~= "pause" then p.Visible = false end
	end
	capture = nil
	majTouches()
	majUIOuverte()
	if etaitApercu and not enArene then construireAvatarMenu() end
end

local function ouvrirPanneau(nom)
	local dejaOuvert = P[nom].Visible
	fermerPanneaux()
	if dejaOuvert then return end
	P[nom].Visible = true
	animerOuverture(P[nom])
	if nom == "classements" then U.choisirClassement(typeClassement) end
	if nom == "loadout" then majSkins() end
	majUIOuverte()
end

for nom, b in pairs(U.boutonsMenu) do
	b.Activated:Connect(function()
		sonClic(1.25)
		ouvrirPanneau(nom)
	end)
end
U.fermerLoadout.Activated:Connect(function() sonClic(0.95) fermerPanneaux() end)
U.fermerClassements.Activated:Connect(function() sonClic(0.95) fermerPanneaux() end)
U.fermerReglages.Activated:Connect(function()
	sonClic(0.95)
	fermerPanneaux()
	if enArene then
		P.pause.Visible = true
		majResumePause()
		animerOuverture(P.pause)
	end
	majUIOuverte()
end)

-- clic sur le voile hors panneau = ferme le panneau ouvert (ou reprend le match en pause)
-- (2026-12-23) seulement si l'appui ET le relâché sont hors du panneau (ClicDehors) ; dans le lobby, le voile du lobby regarde
-- aussi ce panneau des réglages
U.ClicDehors = require(ReplicatedStorage:WaitForChild("ClicDehors"))
U.ClicDehors.zones.reglages = P.reglages
U.ClicDehors.brancher(U.voileModal, P, function()
	if capture then return end
	sonClic(0.95)
	if enArene and P.reglages.Visible then
		fermerPanneaux()
		P.pause.Visible = true
		majResumePause()
		animerOuverture(P.pause)
	elseif enArene and P.pause.Visible then
		P.pause.Visible = false
		majUIOuverte()
	else
		fermerPanneaux()
	end
end)

U.jouer.Activated:Connect(function()
	sonClic(joueur:GetAttribute("Pret") and 0.95 or 1.45)
	RE.Jouer:FireServer(not joueur:GetAttribute("Pret"))
end)

U.reprendre.Activated:Connect(function()
	sonClic(1.3)
	P.pause.Visible = false
	majUIOuverte()
end)
U.pauseReglages.Activated:Connect(function()
	sonClic(1.25)
	P.pause.Visible = false
	P.reglages.Visible = true
	animerOuverture(P.reglages)
	majUIOuverte()
end)
U.quitter.Activated:Connect(function()
	sonClic(0.9)
	P.pause.Visible = false
	fermerPanneaux()
	RE.Jouer:FireServer(false)
end)

joueur:GetAttributeChangedSignal("DemandePause"):Connect(function()
	if not enArene then return end
	if P.reglages.Visible then
		fermerPanneaux()
		P.pause.Visible = true
		majResumePause()
		animerOuverture(P.pause)
	else
		P.pause.Visible = not P.pause.Visible
		if P.pause.Visible then
			majResumePause()
			animerOuverture(P.pause)
		end
	end
	local aide = P.pause:FindFirstChild("Aide")
	if aide then aide.Text = DA.tactile() and "" or "Press " .. nomTouche(REG.touches.Menu) .. " to resume" end
	majUIOuverte()
end)

local function majProfil()
	U.pNiveau.Text = "LEVEL " .. (joueur:GetAttribute("Niveau") or 1)
	U.pPieces.Text = formater(joueur:GetAttribute("Pieces") or 0)
	local xp, xpMax = joueur:GetAttribute("Xp") or 0, joueur:GetAttribute("XpMax") or 100
	U.pXpTexte.Text = formater(xp) .. " / " .. formater(xpMax) .. " XP"
	U.pXp.Size = UDim2.fromScale(math.clamp(xp / math.max(1, xpMax), 0, 1), 1)
	U.pStatVal.kills.Text = formater(joueur:GetAttribute("KillsTotal") or 0)
	U.pStatVal.serie.Text = formater(joueur:GetAttribute("MeilleureSerie") or 0)
	U.pStatVal.victoires.Text = formater(joueur:GetAttribute("Victoires") or 0)
end
for _, nom in ipairs({ "Pieces", "Niveau", "Xp", "XpMax", "Skins", "Skin", "Victoires", "KillsTotal", "MeilleureSerie", "MeilleureSuite" }) do
	joueur:GetAttributeChangedSignal(nom):Connect(function()
		majProfil()
		-- (2026-12-18, FIN DE PARTIE / kills) les ~45 cartes du LOADOUT seulement s'il est ouvert : chaque kill change 3 à 6
		-- de ces attributs (pièces, XP, kills...) et refaisait les cartes cachées (+ leurs textes à traduire) dans l'image
		-- du kill. Le LOADOUT se remet à jour à son ouverture (ouvrirPanneau -> majSkins), rien ne change à l'écran.
		if P.loadout.Visible then majSkins() end
	end)
end
majProfil()

-- (2026-12-11, mission LOBBY) LOBBY OÙ L'ON MARCHE (attribut « LobbyMonde » posé par le serveur) : hors match, plus de
-- scène 3D ni de colonne de boutons : le joueur marche (caméra normale) et les menus du lobby (ClientLobby) prennent le
-- relais. Ce script garde le vote (seulement si on a choisi de jouer), les réglages (attribut local
-- « DemandeReglages », posé par ClientLobby) et la pause en match.
local function modeLobby() return ReplicatedStorage:GetAttribute("LobbyMonde") == true end
local function majModeLobby()
	local lobby = modeLobby()
	for _, o in ipairs(U.menu:GetChildren()) do
		if o:IsA("GuiObject") and o ~= U.vote and o ~= U.voteAdmin then o.Visible = not lobby end
	end
	if lobby and not enArene then
		camera.CameraType = Enum.CameraType.Custom
		camera.FieldOfView = 70
		local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
		if hum then camera.CameraSubject = hum end
	end
end
ReplicatedStorage:GetAttributeChangedSignal("LobbyMonde"):Connect(majModeLobby)
joueur:GetAttributeChangedSignal("DemandeReglages"):Connect(function()
	if enArene then return end
	if P.reglages.Visible then fermerPanneaux() return end -- 2e clic sur SETTINGS = fermer
	ouvrirPanneau("reglages")
end)
-- (2026-12-12) demandé par ClientLobby : un autre menu du lobby s'ouvre, ou clic sur son voile
joueur:GetAttributeChangedSignal("FermerReglages"):Connect(function()
	if enArene or not P.reglages.Visible then return end
	fermerPanneaux()
end)

local function appliquerMode()
	enArene = joueur:GetAttribute("EnArene") == true
	U.menu.Visible = not enArene
	P.pause.Visible = false
	fermerPanneaux()
	if not enArene then
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
		if not modeLobby() then task.delay(0.5, construireAvatarMenu) end
	end
	majModeLobby()
	majMusique()
	majUIOuverte()
end
joueur:GetAttributeChangedSignal("EnArene"):Connect(appliquerMode)
appliquerMode()

-- statut, vote, bouton PLAY
local function lireJSON(attribut, defaut)
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute(attribut) or "") end)
	return (ok and type(t) == "table") and t or defaut
end

task.spawn(function()
	while true do
		local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
		local fin = ReplicatedStorage:GetAttribute("Fin") or 0
		local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
		local mmss = string.format("%d:%02d", reste // 60, reste % 60)
		local pret = joueur:GetAttribute("Pret") == true
		local carte = ReplicatedStorage:GetAttribute("Carte") or ""

		U.jouer.Text = pret and "CANCEL QUEUE" or "PLAY"
		U.jouer.BackgroundColor3 = pret and THEME.carte2 or THEME.accent
		U.jouer.TextColor3 = pret and THEME.texte or THEME.noir
		U.jouerTrait.Color = pret and THEME.cyan or Color3.new(0, 0, 0)

		if etat == "Vote" then
			U.statut.Text = pret and "You're in! Vote for the map below." or "Map vote in progress. Press PLAY to join."
		elseif etat == "Match" then
			-- (2026-12-09) parties de 4 min : le chrono de la partie en cours (Fin = 0 : sans chrono)
			U.statut.Text = "Match live on " .. carte .. (fin > 0 and ("  -  " .. mmss) or "") .. (pret and "" or "\nPress PLAY to jump in.")
		elseif etat == "Fin" then
			U.statut.Text = "Match ending..."
		else
			U.statut.Text = pret and "Searching for players..." or "Press PLAY to join the next match."
		end

		-- (2026-12-11, mission LOBBY) dans le lobby où l'on marche : seulement pour ceux qui ont choisi de jouer
		-- (2026-12-18, FIN DE PARTIE) partie automatique : tout le monde au lobby vote (le match part tout seul)
		U.vote.Visible = (etat == "Vote") and not enArene and (pret or not modeLobby() or ReplicatedStorage:GetAttribute("PartieAuto") == true)
		-- (2026-12-10) sélection admin des maps : seulement pour les admins, pendant le vote
		-- (2026-12-11) MODE TESTEUR (attribut « ModeTesteur » du serveur) : pour tout le monde
		U.voteAdmin.Visible = U.vote.Visible and (joueur:GetAttribute("Admin") == true or ReplicatedStorage:GetAttribute("ModeTesteur") == true)
		if U.voteAdmin.Visible then
			U.voteAdminTitre.Text = (joueur:GetAttribute("Admin") == true) and "ADMIN  -  PICK THE MAP (STARTS NOW)" or "TEST MODE  -  PICK THE MAP (STARTS NOW)"
			U.construireVoteAdmin()
		end
		-- [UI-A v2] DÉBUT BLOC « VOTE (mise à jour) » : 2 ou 3 vignettes selon VoteChoix ; mêmes données qu'avant
		-- un panneau du lobby ouvert (INVENTORY, SHOP...) : le vote s'efface le temps qu'il est ouvert (sinon il passerait
		-- par-dessus le panneau, l'écran du lobby étant sous celui-ci)
		-- (2026-12-24, demande du user) pareil pendant l'ouverture d'une caisse et la vitrine : rien sur l'arme débloquée
		if U.vote.Visible and modeLobby() and (joueur:GetAttribute("UIOuverte") == true
			or joueur:GetAttribute("OuvertureCaisse") == true or joueur:GetAttribute("VitrineOuverte") == true) then
			U.vote.Visible = false
			U.voteAdmin.Visible = false
		end
		if etat == "Vote" then
			U.voteChrono.Text = (ReplicatedStorage:GetAttribute("DepartRetenu") == true) and "..." or mmss -- (2026-12-18) départ retenu
			-- (2026-12-19) partie automatique : on ne part que si on a voté (ou appuyé sur PLAY NOW) ; le texte n'est
			-- réécrit que s'il change (la traduction à l'écran n'est pas refaite toutes les 0,2 s)
			local auto = ReplicatedStorage:GetAttribute("PartieAuto") == true
			U.voteInfo.Visible = auto
			-- (sous la rangée admin des maps quand elle est là : admin, MODE_TESTEUR)
			local yInfo = U.voteAdmin.Visible and 84 or 8
			if U.voteInfo.Position.Y.Offset ~= yInfo then U.voteInfo.Position = UDim2.new(0.5, 0, 1, yInfo) end
			local dedans = auto and (U.monVote ~= nil or joueur:GetAttribute("PartirVite") == true)
			if auto and U.voteInfoDedans ~= dedans then
				U.voteInfoDedans = dedans
				U.voteInfoTexte.Text = dedans and "YOU'RE IN THE NEXT MATCH" or "VOTE TO JOIN THE MATCH"
				U.voteInfoTexte.TextColor3 = dedans and DA.C.dore or Color3.new(1, 1, 1)
			end
			local choixMaps = lireJSON("VoteChoix", {})
			local nb = lireJSON("Votes", { 0, 0 })
			local nCartes = math.clamp(#choixMaps, 2, #U.cartesVote)
			local somme = 0
			for i = 1, nCartes do somme += tonumber(nb[i]) or 0 end
			local totalVotes = math.max(1, somme)
			for i, c in ipairs(U.cartesVote) do
				c.bouton.Visible = i <= nCartes
				local info = choixMaps[i]
				if info and i <= nCartes then
					c.nom.Text = tostring(info.nom or "")
					local ok, couleur = pcall(Color3.fromHex, info.couleur)
					if not ok then couleur = DA.C.carte2 end
					c.grad.Color = ColorSequence.new(couleur, couleur:Lerp(Color3.fromRGB(10, 12, 22), 0.62))
					-- (2026-12-10) image de la map (si elle en a une)
					local img = (type(info.image) == "string") and info.image or ""
					if c.apercu.Image ~= img then c.apercu.Image = img end
					c.voileImg.Visible = img ~= ""
				end
				local v = tonumber(nb[i]) or 0
				c.votes.Text = tostring(v) .. ((v == 1) and " VOTE" or " VOTES")
				local frac = (somme > 0) and (v / totalVotes) or 0
				TweenService:Create(c.barre, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(frac, 1) }):Play()
				local choisi = (U.monVote == i)
				-- en tête (les 2 dernières secondes) : strictement plus de votes que chacune des autres
				local autres = 0
				for j = 1, nCartes do
					if j ~= i then autres = math.max(autres, tonumber(nb[j]) or 0) end
				end
				local enTete = (reste <= 2) and (v > autres)
				c.badge.Visible = choisi
				c.num.BackgroundColor3 = choisi and DA.C.dore or Color3.new(1, 1, 1)
				c.trait.Color = (choisi or enTete) and DA.C.dore or Color3.new(1, 1, 1)
				c.trait.Thickness = (choisi or enTete) and 3 or 2
				c.trait.Transparency = (choisi or enTete) and 0 or 0.6
			end
		else
			U.monVote = nil
			U.voteInfoDedans = nil
		end
		-- [UI-A v2] FIN BLOC « VOTE (mise à jour) »
		task.wait(0.2)
	end
end)

-- caméra du menu (petit mouvement avec la souris + léger pouls du contour PLAY en file d'attente)
RunService:BindToRenderStep("ArenaMenuCamera", Enum.RenderPriority.Camera.Value + 2, function()
	if enArene then return end
	-- (2026-12-11, mission LOBBY) lobby où l'on marche : caméra normale qui suit le perso
	if modeLobby() then
		-- (LOBBY v4) la vitrine d'armes du lobby (attribut local « VitrineOuverte ») tient la caméra : on la lui laisse
		-- (LOBBY v5, agent OUVERTURE) l'ouverture des caisses en 3D (attribut local « OuvertureCaisse ») aussi
		if camera.CameraType == Enum.CameraType.Scriptable and joueur:GetAttribute("VitrineOuverte") ~= true
			and joueur:GetAttribute("OuvertureCaisse") ~= true then
			camera.CameraType = Enum.CameraType.Custom
			camera.FieldOfView = 70
			local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
			if hum then camera.CameraSubject = hum end
		end
		return
	end
	if joueur:GetAttribute("Pret") == true then
		U.jouerTrait.Transparency = 0.25 - 0.25 * math.cos(os.clock() * 6)
	else
		U.jouerTrait.Transparency = 0
	end
	camera.CameraType = Enum.CameraType.Scriptable
	local vs = camera.ViewportSize
	local m = UserInputService:GetMouseLocation()
	local ox, oy = (m.X / math.max(1, vs.X)) - 0.5, (m.Y / math.max(1, vs.Y)) - 0.5
	local base = SCENE + Vector3.new(0.2, 4.2, 13)
	camera.CFrame = CFrame.lookAt(base + Vector3.new(-ox * 0.8, oy * 0.4, 0), SCENE + Vector3.new(0.8, 3, 0))
	camera.FieldOfView = 40
end)

print("[SIX SHOTS] Menu prêt.")
