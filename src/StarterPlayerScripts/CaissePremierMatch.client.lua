--[[
	SIX SHOTS — LA CAISSE DU PREMIER MATCH, ANNONCÉE PENDANT LE MATCH (LocalScript « CaissePremierMatch » dans
	StarterPlayerScripts) — 2026-12-25, demande du user : trop de nouveaux quittent
	leur premier match avant la fin, sans savoir qu'une caisse gratuite les y attend (FIRST SHOT CRATE : Economie, E.finMatch).

	CE QU'ELLE MONTRE : [ caisse | FREE CRATE | 3:12 ] et une barre qui se remplit avec le temps joué.
	  - à l'entrée dans l'arène, en plus grand pendant ANNONCE s, avec « Finish this match to get it! » dessous ; puis en petit,
	    sous le classement du haut ;
	  - (2026-12-30) au doigt, elle regrandit RAPPEL s avec la phrase : au 1er kill, puis quand il reste 3 min, 2 min et 1 min
	    (celui qui ne mourait pas ne la revoyait jamais) ;
	  - à l'écran de mort : au-dessus du bouton BACK TO LOBBY, avec la phrase (c'est là qu'on a envie de partir) ;
	  - (2026-12-28) à la fin du match : « FREE CRATE UNLOCKED! », pendant toute la scène des deux premiers. La caisse n'arrive qu'au lobby,
	    une douzaine de secondes plus tard, et rien ne disait qu'elle était gagnée : des nouveaux partaient juste avant.
	  - (2027-01-02) arrivé trop tard pour que ce match compte (attribut « ArriveTard » du serveur : moins de PRESENCE_MIN s à jouer) :
	    « Finish your next match to get it! », sans chrono ni barre, pendant ANNONCE s puis à l'écran de mort.
	POUR QUI : ceux qui n'ont pas encore eu cette caisse (attribut « Lobby » du joueur, pc = true). Une fois donnée, plus jamais.
	HONNÊTE : le temps est celui du match (attribut « Fin », heure du serveur), et on ne dit pas ce qu'il y a dedans.
	CACHÉE : menus ouverts, chargement de la map, duel classé. Elle ne prend aucun clic.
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
local RAPPEL = 4
local GRAND = 1.25
local L, H = 256, 36   -- la pastille (unités du HUD)
local L_FIN = 344      -- plus large à la fin du match (« FREE CRATE UNLOCKED! »)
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
local gagnee = false  -- (2026-12-28) il vient de la gagner : le match est fini, il n'est pas encore revenu au lobby
local function lire()
	local avant = aGagner
	local ok, t = pcall(function() return HttpService:JSONDecode(joueur:GetAttribute("Lobby")) end)
	aGagner = ok and type(t) == "table" and t.pc == true
	if avant and not aGagner and joueur:GetAttribute("EnArene") == true then gagnee = true end
end
local duree = 240 -- (s) durée d'un match (réglages du serveur)
do
	local ok, t = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("Config")) end)
	if ok and type(t) == "table" and tonumber(t.dureeMatch) and t.dureeMatch > 0 then duree = t.dureeMatch end
end

-- "match" (vivant), "mort" (écran de mort), "fin" (caisse gagnée, scène de fin), ou nil (cachée)
local function modeActuel()
	if gagnee then
		if joueur:GetAttribute("EnArene") == true and ReplicatedStorage:GetAttribute("Etat") ~= "Match" then return "fin" end
		gagnee = false
	end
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
local vuTard = nil       -- habillé « prochain match » ?
local grande = nil       -- en grand avec la phrase ?
local annoncee = 0       -- le match déjà annoncé (sa fin)
local grandeJusqua = 0
local rappelsFaits = {}  -- (au doigt) rappels déjà montrés pendant ce match
local souffle = nil      -- la pastille respire pendant la scène de fin

-- les textes et la largeur : pendant le match, ou une fois la caisse gagnée
local function habiller(fin, tard)
	local l = fin and L_FIN or L
	racine.Size = UDim2.fromOffset(l, H + H_PHRASE)
	pastille.Size = UDim2.fromOffset(l, H)
	titre.Text = fin and "FREE CRATE UNLOCKED!" or "FREE CRATE"
	titre.TextXAlignment = fin and Enum.TextXAlignment.Center or Enum.TextXAlignment.Left
	titre.Size = UDim2.new(1, -52 - (fin and 18 or 62), 1, -5)
	phrase.Text = fin and "Open it in the lobby!" or tard and "Finish your next match to get it!" or "Finish this match to get it!"
	temps.Visible = not fin and not tard
	piste.Visible = fin or not tard
end

local function maj()
	local mode = modeActuel()
	if souffle and mode ~= vu then
		souffle:Cancel()
		souffle = nil
	end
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
		rappelsFaits = {}
	end
	local reste = math.max(0, math.ceil(fin - workspace:GetServerTimeNow()))
	local tard = mode ~= "fin" and joueur:GetAttribute("ArriveTard") == true
	if Ecran.TACTILE and mode == "match" and not tard then
		local function rappeler(cle)
			if rappelsFaits[cle] then return end
			rappelsFaits[cle] = true
			grandeJusqua = math.max(grandeJusqua, os.clock() + RAPPEL)
		end
		if (joueur:GetAttribute("Serie") or 0) >= 1 then rappeler("kill") end
		for _, s in ipairs({ 180, 120, 60 }) do
			if reste <= s and reste > s - 5 then rappeler(s) end
		end
	end
	if tard and mode == "match" and os.clock() >= grandeJusqua then -- (dit une fois : rien à suivre pendant ce match-ci)
		racine.Visible = false
		vu, grande = nil, nil
		return
	end
	temps.Text = string.format("%d:%02d", reste // 60, reste % 60)
	plein.Size = UDim2.fromScale(mode == "fin" and 1 or math.clamp(1 - reste / duree, 0, 1), 1)

	local s = Ecran.hud(vs)
	local avecPhrase = mode ~= "match" or os.clock() < grandeJusqua
	local but = s * ((mode ~= "mort" and avecPhrase) and GRAND or 1)
	if mode ~= vu or tard ~= vuTard then habiller(mode == "fin", tard) end
	vuTard = tard
	if mode == "fin" then
		-- aux pieds des deux premiers, au-dessus de la bande noire du bas (sa hauteur : CinematiqueFinClient.Ecran, hBande)
		local bande = math.max(vs.Y * 0.075, 44 * math.clamp(vs.Y / 820, 0.66, 1.3) + 6)
		racine.AnchorPoint = Vector2.new(0.5, 1)
		racine.Position = UDim2.new(0.5, 0, 1, -math.floor(bande + 14 * s))
	elseif mode == "mort" then
		-- au-dessus de BACK TO LOBBY (ArenaJeu : 22 du bas, 62 de haut au doigt, 44 sinon)
		racine.AnchorPoint = Vector2.new(0, 1)
		racine.Position = UDim2.new(0, math.floor(28 * s), 1, -math.floor((Ecran.TACTILE and 92 or 74) * s))
	else
		-- sous le classement du haut (il finit à 150 unités)
		racine.AnchorPoint = Vector2.new(0.5, 0)
		racine.Position = UDim2.new(0.5, 0, 0, math.floor(158 * s))
	end
	-- vivant : sous le HUD du combat (le tableau des scores passe devant) ; mort : devant son voile sombre ; fin : devant la scène (40)
	gui.DisplayOrder = mode == "fin" and 41 or mode == "mort" and 2 or 0
	if mode ~= vu then
		racine.Visible = true
		phrase.TextTransparency, contourPhrase.Transparency = avecPhrase and 0 or 1, avecPhrase and 0 or 1
		echelle.Scale = but * 0.6
		TweenService:Create(echelle, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = but }):Play()
		if mode == "fin" then
			S.son("Palier")
			souffle = TweenService:Create(echelle, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, 0), { Scale = but * 1.05 })
			task.delay(0.4, function()
				if vu == "fin" and souffle then souffle:Play() end
			end)
		end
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
