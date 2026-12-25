--[[
	SIX SHOTS — LA CAISSE DU PREMIER MATCH, ANNONCÉE PENDANT LE MATCH (LocalScript « CaissePremierMatch » dans
	StarterPlayerScripts) — 2026-12-25, demande du user : trop de nouveaux quittent
	leur premier match avant la fin, sans savoir qu'une caisse gratuite les y attend (FIRST SHOT CRATE : Economie, E.finMatch).

	CE QU'ELLE MONTRE : [ caisse | FREE CRATE | 3:12 ] et une barre qui se remplit avec le temps joué.
	  - à l'entrée dans l'arène, en plus grand pendant ANNONCE s, avec « Finish this match to get it! » dessous ; puis en petit,
	    sous le classement du haut ;
	  - à l'écran de mort : au-dessus du bouton BACK TO LOBBY, avec la phrase (c'est là qu'on a envie de partir).
	POUR QUI : ceux qui n'ont pas encore eu cette caisse (attribut « Lobby » du joueur, pc = true). Une fois donnée, plus jamais.
	HONNÊTE : le temps est celui du match (attribut « Fin », heure du serveur), et on ne dit pas ce qu'il y a dedans.
	CACHÉE : menus ouverts, chargement de la map, fin de partie, duel classé. Elle ne prend aucun clic.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer
local pgui = joueur:WaitForChild("PlayerGui")
local Ecran = require(ReplicatedStorage:WaitForChild("EchelleEcran"))
local S = require(script.Parent:WaitForChild("ClientLobby"):WaitForChild("Style"))

local ANNONCE = 7      -- (s) en grand à l'entrée dans le match
local GRAND = 1.25
local L, H = 256, 36   -- la pastille (unités du HUD)
local H_PHRASE = 24
local CHAMPAGNE = Color3.fromRGB(236, 206, 146)
local BLANC = Color3.new(1, 1, 1)

---------------------------------------------------------------------------
-- L'INTERFACE
---------------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "CaissePremierMatch"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local racine = S.cadre(gui, { Name = "Racine", BackgroundTransparency = 1, Size = UDim2.fromOffset(L, H + H_PHRASE), Visible = false })
local echelle = Instance.new("UIScale")
echelle.Parent = racine
local pastille = S.arrondi(S.cadre(racine, { Name = "Pastille", Size = UDim2.fromOffset(L, H), BackgroundColor3 = S.ENCRE, BackgroundTransparency = 0.2 }), H / 2)
S.contour(pastille, 2, CHAMPAGNE, 0.1)
S.image(pastille, { Name = "Caisse", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, 24, 0.5, -2), Size = UDim2.fromOffset(50, 50), Image = S.IMAGES.caisse_Premiere, ZIndex = 4 })
local titre = S.texte(pastille, { Name = "Titre", Position = UDim2.fromOffset(52, 0), Size = UDim2.new(1, -52 - 62, 1, -5), Text = "FREE CRATE", TextColor3 = CHAMPAGNE,
	TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 })
S.uneLigne(titre, 19, 8)
S.contourTexte(titre, 1.8, S.ENCRE, 0)
local temps = S.texte(pastille, { Name = "Reste", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 0), Size = UDim2.new(0, 46, 1, -5), Text = "", TextSize = 20,
	TextColor3 = BLANC, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 3 })
S.contourTexte(temps, 1.8, S.ENCRE, 0)
local piste = S.arrondi(S.cadre(pastille, { Name = "Piste", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 52, 1, -5), Size = UDim2.new(1, -52 - 14, 0, 4), BackgroundColor3 = BLANC,
	BackgroundTransparency = 0.8, ZIndex = 2 }), 2)
local plein = S.arrondi(S.cadre(piste, { Name = "Plein", Size = UDim2.fromScale(0, 1), BackgroundColor3 = CHAMPAGNE, ZIndex = 3 }), 2)
local phrase = S.texte(racine, { Name = "Phrase", Position = UDim2.fromOffset(-20, H + 2), Size = UDim2.new(1, 40, 0, H_PHRASE - 2), Text = "Finish this match to get it!", TextColor3 = BLANC, ZIndex = 3 })
S.uneLigne(phrase, 16, 8)
local contourPhrase = S.contourTexte(phrase, 1.8, S.ENCRE, 0)

---------------------------------------------------------------------------
-- QUAND
---------------------------------------------------------------------------
local aGagner = false -- sa première caisse est encore à gagner
local function lire()
	local ok, t = pcall(function() return HttpService:JSONDecode(joueur:GetAttribute("Lobby")) end)
	aGagner = ok and type(t) == "table" and t.pc == true
end
local duree = 240 -- (s) durée d'un match (réglages du serveur)
do
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Config")) end)
	if ok and type(t) == "table" and tonumber(t.dureeMatch) and t.dureeMatch > 0 then duree = t.dureeMatch end
end

-- "match" (vivant), "mort" (écran de mort), ou nil (cachée)
local function modeActuel()
	if not aGagner or ReplicatedStorage:GetAttribute("ServeurClasse") == true then return nil end
	if joueur:GetAttribute("EnArene") ~= true or ReplicatedStorage:GetAttribute("Etat") ~= "Match" then return nil end
	if joueur:GetAttribute("EntreeArene") or joueur:GetAttribute("UIOuverte") == true then return nil end
	if (ReplicatedStorage:GetAttribute("Fin") or 0) <= 0 then return nil end
	local hud = pgui:FindFirstChild("ArenaHUD")
	local combat = hud and hud:FindFirstChild("Combat")
	if combat and combat.Visible then return "match" end
	local hum = joueur.Character and joueur.Character:FindFirstChildOfClass("Humanoid")
	return (not hum or hum.Health <= 0) and "mort" or nil
end

---------------------------------------------------------------------------
-- MISE À JOUR
---------------------------------------------------------------------------
local vu = nil           -- dernier mode montré
local grande = nil       -- en grand avec la phrase ?
local annoncee = 0       -- le match déjà annoncé (sa fin)
local grandeJusqua = 0

local function maj()
	local mode = modeActuel()
	if not mode then
		if vu then racine.Visible = false end
		vu, grande = nil, nil
		return
	end
	local cam = workspace.CurrentCamera
	local vs = cam and cam.ViewportSize
	if not vs or vs.X < 50 then return end
	local fin = ReplicatedStorage:GetAttribute("Fin") or 0
	if mode == "match" and annoncee ~= fin then
		annoncee = fin
		grandeJusqua = os.clock() + ANNONCE
	end
	local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
	temps.Text = string.format("%d:%02d", reste // 60, reste % 60)
	plein.Size = UDim2.fromScale(math.clamp(1 - reste / duree, 0, 1), 1)

	local s = Ecran.hud(vs)
	local avecPhrase = mode == "mort" or os.clock() < grandeJusqua
	local but = s * ((mode == "match" and avecPhrase) and GRAND or 1)
	if mode == "mort" then
		-- au-dessus de BACK TO LOBBY (ArenaJeu : 22 du bas, 62 de haut au doigt, 44 sinon)
		racine.AnchorPoint = Vector2.new(0, 1)
		racine.Position = UDim2.new(0, math.floor(28 * s), 1, -math.floor((Ecran.TACTILE and 92 or 74) * s))
	else
		-- sous le classement du haut (il finit à 150 unités)
		racine.AnchorPoint = Vector2.new(0.5, 0)
		racine.Position = UDim2.new(0.5, 0, 0, math.floor(158 * s))
	end
	-- vivant : sous le HUD du combat (le tableau des scores passe devant) ; mort : devant son voile sombre
	gui.DisplayOrder = mode == "mort" and 2 or 0
	if mode ~= vu then
		racine.Visible = true
		phrase.TextTransparency, contourPhrase.Transparency = avecPhrase and 0 or 1, avecPhrase and 0 or 1
		echelle.Scale = but * 0.6
		TweenService:Create(echelle, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = but }):Play()
	elseif avecPhrase ~= grande then
		local ti = TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(echelle, ti, { Scale = but }):Play()
		TweenService:Create(phrase, ti, { TextTransparency = avecPhrase and 0 or 1 }):Play()
		TweenService:Create(contourPhrase, ti, { Transparency = avecPhrase and 0 or 1 }):Play()
	end
	vu, grande = mode, avecPhrase
end

lire()
gui.Parent = pgui
joueur:GetAttributeChangedSignal("Lobby"):Connect(lire)
-- (l'écran change de taille en plein match : la bonne échelle tout de suite)
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	vu = nil
	maj()
end)
while gui.Parent do
	task.wait(0.1) -- (même seconde que le chrono du haut)
	maj()
end
