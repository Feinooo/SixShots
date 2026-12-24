--[[
	SIX SHOTS — PARTIE AUTOMATIQUE, côté CLIENT
	(ModuleScript « PartieAuto », enfant du LocalScript StarterPlayerScripts.ClientLobby ; ajouté à la liste ORDRE)
	2026-12-18, mission FIN DE PARTIE, agent « partie_auto » (docs/fin_de_partie/partie_auto/).

	- Prévient le serveur quand le joueur est OCCUPÉ au lobby (caisse en cours d'ouverture, fenêtre « Are you sure? »
	  d'un achat, choix du 1er Sheriff) : au départ du match il n'est pas arraché à ce qu'il fait, il suit dès qu'il a fini.
	- Compte à rebours :
	    * petite pilule en haut au centre (« Next match in 0:32 ») quand le vote des maps est caché (menu ouvert,
	      vitrine, caisse) ; « Waiting for players... » quand le départ est retenu ;
	    * GROS 5-4-3-2-1 au milieu de l'écran juste avant le départ (avec un tic), sauf pour un joueur occupé.
	- Joueur resté occupé au départ : « Match started! You'll join when you're done. »
	Ne fait rien si ReplicatedStorage.PartieAuto n'est pas vrai (serveur classé, ancien déroulé avec PLAY + vote).
	Textes en anglais (traduits par ClientTraduction : voir docs/fin_de_partie/partie_auto/TEXTES.md).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local joueur = Players.LocalPlayer
local M = {}

local ctx, S
local U = {}
local remote = nil
local dernierEnvoi = nil  -- dernière valeur « occupe » envoyée au serveur
local libreDepuis = nil   -- plus occupé depuis... (on attend 1 s : entre deux caisses d'un OPEN ALL, il reste occupé)
local dernierChiffre = nil
local derniers = {}       -- textes déjà écrits (le traducteur ne repasse que sur un vrai changement)

local GRAND_DEPUIS = 5    -- (s) le gros compte à rebours s'affiche les 5 dernières secondes

local function auto()
	return ReplicatedStorage:GetAttribute("PartieAuto") == true and ReplicatedStorage:GetAttribute("ServeurClasse") ~= true
end

local function vrai(f)
	if type(f) ~= "function" then return false end
	local ok, r = pcall(f)
	return ok and r == true
end

-- occupé = ce qu'on ne doit pas lui casser au départ du match
local function occupeLocal()
	if joueur:GetAttribute("EnArene") == true then return false end
	local ouv = ctx.modules.Ouverture
	if ouv and vrai(ouv.enCours) then return true end
	if joueur:GetAttribute("OuvertureCaisse") == true then return true end
	if ctx.gui:FindFirstChild("Confirmation") then return true end -- « Are you sure? » (achat en pièces...)
	if joueur:GetAttribute("ChoixDepartOuvert") == true then return true end
	local cd = ctx.modules.ChoixDepart
	if cd and vrai(cd.estOuvert) then return true end
	-- (2026-12-19) un ÉCHANGE avec un joueur est ouvert (ClientLobby.Echanges) : on ne le coupe pas au départ
	if joueur:GetAttribute("EchangeOuvert") == true then return true end
	-- (2026-12-23) sa toute première caisse lui est présentée (ClientLobby.PremiereCaisse, 45 s au plus)
	if joueur:GetAttribute("FeteOuverte") == true then return true end
	return false
end

local function signaler(occ)
	if not remote then return end
	if occ then
		libreDepuis = nil
		if dernierEnvoi ~= true then
			dernierEnvoi = true
			remote:FireServer("occupe", true)
		end
	elseif dernierEnvoi == true then
		libreDepuis = libreDepuis or os.clock()
		if os.clock() - libreDepuis >= 1 then
			dernierEnvoi = false
			libreDepuis = nil
			remote:FireServer("occupe", false)
		end
	end
end

-- le vote des maps (ArenaMenu) est-il vraiment à l'écran ? (sinon la pilule le remplace)
local function voteAffiche()
	local pg = joueur:FindFirstChild("PlayerGui")
	local g = pg and pg:FindFirstChild("ArenaMenu")
	if not (g and g:IsA("ScreenGui") and g.Enabled) then return false end
	local menu = g:FindFirstChild("Menu")
	local v = menu and menu:FindFirstChild("Vote")
	if not v then return false end
	local o = v
	while o and o ~= g do
		if o:IsA("GuiObject") and not o.Visible then return false end
		o = o.Parent
	end
	if joueur:GetAttribute("VitrineOuverte") == true or joueur:GetAttribute("OuvertureCaisse") == true then return false end
	return true
end

local function ecrire(lbl, cle, texte)
	if derniers[cle] == texte then return end
	derniers[cle] = texte
	lbl.Text = texte
end

local function construire()
	local T = S.THEME
	local gui = Instance.new("ScreenGui")
	gui.Name = "PartieAuto"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = 27 -- au-dessus des menus du lobby (6), du vote (10) et de la vitrine (25) ; sous le choix du 1er Sheriff (45)
	gui.Parent = joueur:WaitForChild("PlayerGui")
	local echelle = Instance.new("UIScale")
	echelle.Parent = gui
	local function majEchelle()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		echelle.Scale = S.Ecran.menus(vs)
	end
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle)
	majEchelle()
	U.gui = gui

	-- PILULE (haut, au centre, sous les pièces)
	U.pilule = S.pill(gui, { Name = "CompteARebours", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 58),
		Size = UDim2.fromOffset(0, 36), Visible = false })
	U.point = S.cadre(U.pilule, { Name = "Point", LayoutOrder = 1, Size = UDim2.fromOffset(10, 10), BackgroundColor3 = T.dore })
	S.arrondi(U.point, 5)
	U.piluleTexte = S.texte(U.pilule, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X,
		Text = "", TextSize = 19 })
	S.contourTexte(U.piluleTexte, 1.5, S.ENCRE, 0)

	-- GROS COMPTE À REBOURS (milieu de l'écran)
	U.grand = S.cadre(gui, { Name = "Depart", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.4),
		Size = UDim2.fromOffset(460, 230), BackgroundTransparency = 1, Visible = false })
	if S.Ecran.telephone() then -- (2026-12-21) téléphone : plus petit et plus bas, il recouvrait les cartes du vote
		U.grand.Position = UDim2.fromScale(0.5, 0.6)
		local e = Instance.new("UIScale")
		e.Scale = 0.66
		e.Parent = U.grand
	end
	U.grandTitre = S.texte(U.grand, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.new(1, 0, 0, 40),
		Text = "MATCH STARTS IN", TextSize = 32 })
	S.contourTexte(U.grandTitre, 3, S.ENCRE, 0)
	U.chiffre = S.texte(U.grand, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 40), Size = UDim2.new(1, 0, 0, 170),
		Text = "", TextSize = 140, TextColor3 = T.dore })
	S.contourTexte(U.chiffre, 5, S.ENCRE, 0)
	U.pop = Instance.new("UIScale")
	U.pop.Parent = U.chiffre
end

local function maj()
	local estAuto = auto()
	local enLobby = ctx.dansLobby() and joueur:GetAttribute("EnArene") ~= true
	local occ = estAuto and enLobby and occupeLocal()
	signaler(occ)

	local etat = ReplicatedStorage:GetAttribute("Etat") or "Attente"
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local reste = fin > 0 and (fin - workspace:GetServerTimeNow()) or 0
	local retenu = ReplicatedStorage:GetAttribute("DepartRetenu") == true
	local texte, chiffre = nil, nil
	if estAuto and enLobby then
		if etat == "Vote" then
			if retenu then
				-- départ retenu : tout le monde est occupé (ou absent) ; s'il est lui-même occupé, c'est lui qu'on attend
				texte = occ and "The match starts when you're done!" or "Waiting for players..."
			elseif reste > 0 and reste <= GRAND_DEPUIS and not occ then
				chiffre = math.max(1, math.ceil(reste))
			elseif reste > 0 then
				local n = math.ceil(reste)
				texte = "Next match in " .. string.format("%d:%02d", n // 60, n % 60)
			end
		elseif etat == "Match" and joueur:GetAttribute("DepartDiffere") == true then
			texte = "Match started! You'll join when you're done."
		end
	end

	-- la pilule : seulement quand le vote (qui a déjà son chrono) n'est pas à l'écran
	-- (ni pendant une présentation plein écran, première caisse ou badge de saison : elle passait par-dessus le titre ; ni,
	-- depuis le 2026-12-24, pendant l'ouverture d'une caisse : rien ne doit gêner l'arme débloquée)
	local voirPilule = texte ~= nil and not (etat == "Vote" and voteAffiche()) and joueur:GetAttribute("FeteOuverte") ~= true
		and joueur:GetAttribute("OuvertureCaisse") ~= true
	if voirPilule then ecrire(U.piluleTexte, "pilule", texte) end
	U.pilule.Visible = voirPilule
	U.point.BackgroundColor3 = retenu and S.THEME.gris or S.THEME.dore

	-- le gros 5-4-3-2-1
	if chiffre then
		if not U.grand.Visible then U.grand.Visible = true end
		if dernierChiffre ~= chiffre then
			dernierChiffre = chiffre
			U.chiffre.Text = tostring(chiffre)
			U.pop.Scale = 1.4
			S.tween(U.pop, 0.28, { Scale = 1 }, Enum.EasingStyle.Back)
			S.son("Roulette_Tic", 1 + (GRAND_DEPUIS - chiffre) * 0.08, 0.9)
		end
	elseif U.grand.Visible then
		U.grand.Visible = false
		dernierChiffre = nil
	end
end

function M.init(c)
	ctx = c
	S = c.S
	construire()
	task.spawn(function()
		local dossier = ReplicatedStorage:WaitForChild("ArenaRemotes", 30)
		local r = dossier and dossier:WaitForChild("PartieAuto", 30)
		if r and r:IsA("RemoteEvent") then remote = r end
	end)
	task.spawn(function()
		while true do
			task.wait(0.1)
			local ok, err = pcall(maj)
			if not ok then
				warn("[LOBBY] PartieAuto : " .. tostring(err))
				task.wait(1)
			end
		end
	end)
end

return M
