--[[
	SIXSHOT REVOLVERS — TRADUCTION DE L'INTERFACE (LocalScript : StarterPlayerScripts.ClientTraduction)
	2026-12-11. Traduit tout texte affiché (TextLabel, TextButton, PlaceholderText des TextBox) de PlayerGui et des
	SurfaceGui / BillboardGui du monde, dans la langue du réglage « Language » (SETTINGS > GAMEPLAY), avec le moteur
	ReplicatedStorage.Traduction. Les autres scripts écrivent leurs textes en anglais comme d'habitude : ce script
	les remplace dès qu'ils changent. Il garde le texte anglais d'origine de chaque label pour pouvoir changer de
	langue en direct.
	- Langue choisie : REG.langue de ArenaMenu, publiée dans l'attribut local « LangueReglage » (voir reglageLangue),
	  "auto" = langue du compte Roblox (Traduction.localeDuCompte).
	- Langue réelle publiée dans l'attribut local du joueur « Langue » (ex. "fr") pour les autres scripts.
	- (2026-12-13, LOBBY v5) Tout texte suivi passe en AutoLocalize = false, traduit ou non, et chaque ScreenGui aussi : la
	  traduction automatique de Roblox (celle des joueurs qui l'ont activée dans leur compte) ne se mélange jamais à celle
	  du jeu. Un texte sans traduction reste en anglais : le retrouver avec l'audit (attribut « AuditerLangue », Studio).
	- (LOBBY v5) Attribut local « LangueOk » = vrai quand la langue est prête (dictionnaire chargé + réglage sauvé connu, ou
	  9 s écoulées) : l'écran de chargement (ReplicatedFirst.ChargementLangue) s'en va à ce moment-là.
	- (LOBBY v5) Dictionnaire arrivé tard (réseau lent) : la veille en bas du script retraduit tout dès qu'il est là.
	- Si la traduction ne tient pas dans le label, le texte rétrécit (TextScaled + taille max = taille d'origine).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local joueur = Players.LocalPlayer
local T = require(ReplicatedStorage:WaitForChild("Traduction"))

local langue = "en"
local origine = setmetatable({}, { __mode = "k" })  -- label -> texte anglais d'origine
local pose = setmetatable({}, { __mode = "k" })     -- label -> dernier texte écrit par CE script
local origineIndice = setmetatable({}, { __mode = "k" })
local poseIndice = setmetatable({}, { __mode = "k" })
local ajuste = setmetatable({}, { __mode = "k" })   -- label -> réglages d'origine si on a dû rétrécir le texte
local suivis = setmetatable({}, { __mode = "k" })
-- (LOBBY v5)
local exclus = setmetatable({}, { __mode = "k" })       -- label -> true : sorti de la traduction après coup (SansTraduction posé tard)
local dernierePasse = nil   -- langue dont le dictionnaire a servi à la dernière passe complète (nil = aucune)
local attenteFinie = false  -- vrai quand on a fini d'attendre le réglage sauvé du joueur (repli sur ReglagesActifs)
local annonce = false       -- « langue prête » déjà annoncé (attribut LangueOk)
local DELAI_REGLAGES = 4    -- secondes : au plus ça d'attente du réglage sauvé avant de s'en passer
local DELAI_MAX = 9         -- secondes : filet de sécurité de LangueOk (l'écran de chargement ne retient jamais plus)

-- Réglage « Language » du joueur : "auto" ou un code de langue.
-- (LOBBY v5) lu dans l'attribut local « LangueReglage », publié par ArenaMenu SEULEMENT quand les réglages sauvés du
-- joueur sont connus : le "auto" par défaut d'avant l'arrivée de la sauvegarde ne passe plus devant (plus de bascule
-- visible pour un joueur qui a choisi sa langue). Tant qu'il n'existe pas : "auto" = langue du compte. Repli (si ArenaMenu
-- ne le publiait jamais) : une fois l'attente finie, l'ancien chemin (ReglagesActifs).
local function reglageLangue()
	local v = joueur:GetAttribute("LangueReglage")
	if type(v) == "string" and v ~= "" then return v end
	if attenteFinie then
		local brut = joueur:GetAttribute("ReglagesActifs")
		if type(brut) == "string" and brut ~= "" then
			local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
			if ok and type(t) == "table" and type(t.langue) == "string" then return t.langue end
		end
	end
	return "auto"
end

-- le texte traduit ne tient pas : on le fait rétrécir (jamais grossir) ; remis comme avant en anglais
local function verifierPlace(label)
	task.defer(function()
		if not label.Parent or label.TextScaled or ajuste[label] then return end
		-- (2026-12-12, lobby v2) un label qui grandit tout seul (AutomaticSize) n'a pas encore sa nouvelle taille ici :
		-- le passer en TextScaled le ferait couper en deux lignes (« AUJ / OUR ») au lieu de s'élargir
		if label.AutomaticSize ~= Enum.AutomaticSize.None then return end
		if label.TextFits then return end
		ajuste[label] = { taille = label.TextSize }
		local c = Instance.new("UITextSizeConstraint")
		c.Name = "TraductionTaille"
		c.MaxTextSize = math.max(1, math.floor(label.TextSize))
		c.MinTextSize = math.min(c.MaxTextSize, 7)
		c.Parent = label
		label.TextScaled = true
	end)
end

local function retablirPlace(label)
	local a = ajuste[label]
	if not a then return end
	ajuste[label] = nil
	local c = label:FindFirstChild("TraductionTaille")
	if c then c:Destroy() end
	label.TextScaled = false
	label.TextSize = a.taille
end

local function ecrire(label, source)
	local tr = T.traduire(source, langue)
	if tr ~= source then
		pose[label] = tr
		label.AutoLocalize = false
		label.Text = tr
		verifierPlace(label)
	else
		pose[label] = nil
		if langue == "en" then label.AutoLocalize = false end
		if ajuste[label] and langue == "en" then retablirPlace(label) end
	end
end

local function surTexte(label)
	if exclus[label] then return end
	local txt = label.Text
	if pose[label] ~= nil and pose[label] == txt then return end -- c'est notre propre écriture
	origine[label] = txt
	ecrire(label, txt)
end

local function surIndice(boite)
	if exclus[boite] then return end
	local txt = boite.PlaceholderText
	if poseIndice[boite] ~= nil and poseIndice[boite] == txt then return end
	origineIndice[boite] = txt
	local tr = T.traduire(txt, langue)
	if tr ~= txt then
		poseIndice[boite] = tr
		boite.AutoLocalize = false
		boite.PlaceholderText = tr
	else
		poseIndice[boite] = nil
	end
end

-- (2026-12-13, LOBBY v5, agent ADMIN) attribut « SansTraduction » = true sur un objet ou sur un de ses ancêtres (ex.
-- le ScreenGui du panneau admin, en français pour tous les admins) : ce script ne le traduit ni ne le suit jamais.
-- Complète surNouvelleInterface (plus bas) qui ne gère que l'attribut posé APRÈS coup sur des textes déjà suivis :
-- ici, l'attribut posé AVANT l'arrivée dans PlayerGui et les textes créés plus tard (le panneau se construit à la 1re
-- ouverture). Testé une fois par objet, à son arrivée.
local function sansTraduction(obj)
	local p = obj
	while p and p ~= game do
		if p:GetAttribute("SansTraduction") == true then return true end
		p = p.Parent
	end
	return false
end

local function suivre(obj)
	-- (2026-12-18, FIN DE PARTIE / kills) la classe d'abord : seuls les textes sont suivis. Avant, chaque nouvel objet
	-- d'interface (cadres, contours, dégradés, images : la plupart de ceux créés à chaque kill) remontait tous ses parents
	-- à la recherche de « SansTraduction » pour rien. Même résultat, moins de travail dans l'image du kill.
	if suivis[obj] or not (obj:IsA("TextLabel") or obj:IsA("TextButton") or obj:IsA("TextBox")) then return end
	if sansTraduction(obj) then return end
	if obj:IsA("TextLabel") or obj:IsA("TextButton") then
		suivis[obj] = true
		obj.AutoLocalize = false -- (LOBBY v5) la traduction de Roblox ne se mélange jamais à la nôtre, même sans traduction ici
		obj:GetPropertyChangedSignal("Text"):Connect(function() surTexte(obj) end)
		surTexte(obj)
	elseif obj:IsA("TextBox") then
		-- le texte tapé par le joueur n'est jamais traduit, seulement l'indice gris
		suivis[obj] = true
		obj.AutoLocalize = false
		obj:GetPropertyChangedSignal("PlaceholderText"):Connect(function() surIndice(obj) end)
		surIndice(obj)
	end
end

local function toutRetraduire()
	for label in pairs(suivis) do
		if label.Parent and not exclus[label] then
			if label:IsA("TextBox") then
				local src = origineIndice[label] or label.PlaceholderText
				poseIndice[label] = nil
				local tr = T.traduire(src, langue)
				poseIndice[label] = tr
				label.PlaceholderText = tr
			else
				local src = origine[label] or label.Text
				origine[label] = src
				if langue == "en" then retablirPlace(label) end
				local tr = T.traduire(src, langue)
				pose[label] = tr
				label.Text = tr
				if tr ~= src then
					label.AutoLocalize = false
					verifierPlace(label)
				end
			end
		end
	end
end

local function majLangue()
	-- (LOBBY v5) langue du compte = Traduction.localeDuCompte (LocaleId, sinon RobloxLocaleId ; « TestLocale » en Studio)
	local nouvelle = T.resoudre(reglageLangue(), T.localeDuCompte(joueur))
	if nouvelle == langue and joueur:GetAttribute("Langue") == nouvelle then return end
	langue = nouvelle
	joueur:SetAttribute("Langue", langue)
	dernierePasse = nil
	if langue ~= "en" then T.dico(langue) end -- dictionnaire chargé tout de suite (avant de parcourir l'interface)
	toutRetraduire()
	if T.pret(langue) then dernierePasse = langue end -- sinon la veille (en bas) retraduira dès que le dictionnaire arrive
end

majLangue()
joueur:GetAttributeChangedSignal("LangueReglage"):Connect(majLangue)
joueur:GetAttributeChangedSignal("ReglagesActifs"):Connect(majLangue) -- repli seulement (voir reglageLangue)
joueur:GetPropertyChangedSignal("LocaleId"):Connect(majLangue)
-- langue de test (Studio seulement : ignorée en ligne par Traduction.localeDuCompte)
joueur:GetAttributeChangedSignal("TestLocale"):Connect(majLangue)
ReplicatedStorage:GetAttributeChangedSignal("TestLocale"):Connect(majLangue)

-- interface du joueur
local playerGui = joueur:WaitForChild("PlayerGui")
playerGui.DescendantAdded:Connect(suivre)
for _, o in ipairs(playerGui:GetDescendants()) do suivre(o) end

-- (LOBBY v5) chaque ScreenGui : AutoLocalize = false d'un coup pour tout son contenu (la traduction automatique de Roblox
-- ne s'applique que si AutoLocalize est vrai sur l'objet ET ses ancêtres). Et un ScreenGui qui reçoit l'attribut
-- « SansTraduction » APRÈS coup (le panneau admin) : ses textes déjà suivis retrouvent leur texte d'origine et ne sont plus touchés.
local function surNouvelleInterface(g)
	if not g:IsA("ScreenGui") then return end
	g.AutoLocalize = false
	g:GetAttributeChangedSignal("SansTraduction"):Connect(function()
		if g:GetAttribute("SansTraduction") ~= true then return end
		for _, o in ipairs(g:GetDescendants()) do
			if suivis[o] and not exclus[o] then
				exclus[o] = true
				if o:IsA("TextBox") then
					if origineIndice[o] then
						poseIndice[o] = nil
						o.PlaceholderText = origineIndice[o]
					end
				elseif origine[o] then
					pose[o] = nil
					retablirPlace(o)
					o.Text = origine[o]
				end
			end
		end
	end)
end
playerGui.ChildAdded:Connect(surNouvelleInterface)
for _, g in ipairs(playerGui:GetChildren()) do surNouvelleInterface(g) end

-- panneaux du monde (enseignes du lobby, tableaux...) : SurfaceGui / BillboardGui dans le workspace
local function dansUnGuiDuMonde(o)
	return o:FindFirstAncestorWhichIsA("SurfaceGui") ~= nil or o:FindFirstAncestorWhichIsA("BillboardGui") ~= nil
end
-- (2026-12-12, saccade au kill) on n'écoute plus TOUT le workspace : chaque kill y ajoute des centaines d'objets (corps
-- du ragdoll, pièces, effets, balles) et ce script se réveillait pour chacun, dans l'image du kill. On écoute chaque
-- dossier du workspace SAUF ceux des effets, des finishers, des bots et des persos (aucun panneau à traduire dedans).
local IGNORES = { ArenaEffetsLocaux = true, ArenaFinishers = true, ArenaBots = true, FinishersSons = true }
local function ecouterMonde(enfant)
	if IGNORES[enfant.Name] or enfant:IsA("Camera") or enfant:IsA("Terrain") or Players:GetPlayerFromCharacter(enfant) then return end
	enfant.DescendantAdded:Connect(function(o)
		if o:IsA("GuiObject") and dansUnGuiDuMonde(o) then suivre(o) end
	end)
	for _, o in ipairs(enfant:GetDescendants()) do
		if o:IsA("GuiObject") and dansUnGuiDuMonde(o) then suivre(o) end
	end
end
workspace.ChildAdded:Connect(ecouterMonde)
for _, c in ipairs(workspace:GetChildren()) do ecouterMonde(c) end

---------------------------------------------------------------------------
-- (LOBBY v5) VEILLE : dictionnaire arrivé tard + annonce « langue prête » (attribut local LangueOk)
---------------------------------------------------------------------------
task.spawn(function()
	local debut = os.clock()
	while true do
		-- le dictionnaire de la langue en cours n'était pas encore là à la dernière passe (réseau lent) : dès qu'il arrive,
		-- on retraduit TOUT (avant : « faux » pour toute la session)
		if dernierePasse ~= langue and (langue == "en" or T.dico(langue)) then
			dernierePasse = langue
			toutRetraduire()
		end
		if not annonce then
			local ecoule = os.clock() - debut
			-- le réglage sauvé du joueur n'est pas arrivé après DELAI_REGLAGES : on s'en passe (il sera appliqué à son arrivée)
			if not attenteFinie and type(joueur:GetAttribute("LangueReglage")) ~= "string" and ecoule >= DELAI_REGLAGES then
				attenteFinie = true
				majLangue()
			end
			local connu = attenteFinie or type(joueur:GetAttribute("LangueReglage")) == "string"
			if (connu and dernierePasse == langue) or ecoule >= DELAI_MAX then
				annonce = true
				joueur:SetAttribute("LangueOk", true)
				if RunService:IsStudio() then
					print(string.format("[LANGUE] langue prête : %s, %.1f s après le démarrage (%s)", langue, ecoule,
						(connu and dernierePasse == langue) and "dictionnaire chargé + réglage sauvé connu" or "DÉLAI DE SÉCURITÉ"))
				end
			end
		end
		task.wait(annonce and 1 or 0.1)
	end
end)

---------------------------------------------------------------------------
-- (LOBBY v5) AUDIT (Studio seulement) : joueur:SetAttribute("AuditerLangue", true) écrit dans la sortie la langue en
-- cours, l'état du dictionnaire et les textes de l'interface SANS entrée dans le dictionnaire (pseudos, noms de skins,
-- chiffres : normaux ; tout autre texte = à ajouter aux 16 dictionnaires et à docs/traduction/textes_source.lua)
---------------------------------------------------------------------------
if RunService:IsStudio() then
	joueur:GetAttributeChangedSignal("AuditerLangue"):Connect(function()
		if joueur:GetAttribute("AuditerLangue") ~= true then return end
		local vus, nbSuivis, nbSans = {}, 0, 0
		print(string.format("[LANGUE] langue = %s | dictionnaire prêt = %s | LangueOk = %s | LangueReglage = %s | locale du compte = %s",
			langue, tostring(T.pret(langue)), tostring(joueur:GetAttribute("LangueOk")),
			tostring(joueur:GetAttribute("LangueReglage")), T.localeDuCompte(joueur)))
		if langue == "en" then
			print("[LANGUE] audit sans objet en anglais (rien n'est traduit).")
			return
		end
		for label in pairs(suivis) do
			if label.Parent and not exclus[label] then
				nbSuivis += 1
				local src = origine[label] or origineIndice[label]
				if type(src) == "string" and #src >= 3 and string.find(src, "%a") and not T.aEntree(src, langue) and not vus[src] then
					vus[src] = true
					nbSans += 1
					if nbSans <= 150 then
						print(string.format("[LANGUE] SANS ENTRÉE : %q  <-  %s", src, label:GetFullName()))
					end
				end
			end
		end
		print(string.format("[LANGUE] %d textes suivis, %d textes différents sans entrée dans le dictionnaire (150 premiers listés).", nbSuivis, nbSans))
	end)
end
