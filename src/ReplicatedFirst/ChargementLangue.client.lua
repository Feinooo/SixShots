--[[
	SIXSHOT REVOLVERS — ÉCRAN DE CHARGEMENT DE LA LANGUE (LocalScript : ReplicatedFirst.ChargementLangue)
	2026-12-13, LOBBY v5, agent LANGUE. FACULTATIF : sans ce script le jeu marche pareil (ClientTraduction traduit
	l'interface dans la même image que sa création) ; avec lui, le joueur ne voit JAMAIS d'anglais ni de bascule de langue
	au début : un écran sombre « CHARGEMENT... » (dans la langue du compte) couvre le jeu tant que ClientTraduction n'a
	pas annoncé « langue prête » (attribut local LangueOk du joueur : dictionnaire chargé + réglage sauvé du joueur
	connu), puis s'efface en fondu. Filet de sécurité : il s'en va de toute façon au bout de DUREE_MAX secondes.
	- ReplicatedFirst démarre avant tout le reste : on ne peut pas encore lire ReplicatedStorage.Traduction, d'où la petite
	  copie de la règle « locale du compte -> langue du jeu » (mêmes règles que Traduction.depuisLocale / localeDuCompte).
	- On ne touche PAS à l'écran de chargement de Roblox (pas de RemoveDefaultLoadingScreen) : il reste jusqu'à ce que le
	  jeu soit chargé ; le nôtre prend le relais juste en dessous.
	- Attribut SansTraduction + AutoLocalize = false : ClientTraduction et la traduction de Roblox n'y touchent pas.
	- Installation : LocalScript nommé « ChargementLangue » dans ReplicatedFirst (repo : src/ReplicatedFirst/ChargementLangue.client.lua).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LocalizationService = game:GetService("LocalizationService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer
if not joueur then return end

local DUREE_MAX = 10 -- secondes : l'écran ne retient jamais le joueur plus longtemps
local debut = os.clock()

-- « LOADING... » comme dans les 15 dictionnaires (Traductions/<code>.lua, entrée "LOADING...")
local MOTS = {
	en = "LOADING...", fr = "CHARGEMENT...", es = "CARGANDO...", pt = "CARREGANDO...", de = "LÄDT...",
	it = "CARICAMENTO...", pl = "ŁADOWANIE...", tr = "YÜKLENİYOR...", ru = "ЗАГРУЗКА...", id = "MEMUAT...",
	vi = "ĐANG TẢI...", th = "กำลังโหลด...", ja = "読み込み中...", ko = "로딩 중...", ["zh-cn"] = "加载中...", ["zh-tw"] = "載入中...",
}

-- langue du jeu du compte (même règle que Traduction.localeDuCompte + depuisLocale)
local function langueDuCompte()
	local locale = nil
	if RunService:IsStudio() then -- langue de test (Studio seulement)
		local t = joueur:GetAttribute("TestLocale")
		if type(t) ~= "string" or t == "" then t = ReplicatedStorage:GetAttribute("TestLocale") end
		if type(t) == "string" and t ~= "" then locale = t end
	end
	if not locale then
		local ok, l = pcall(function() return joueur.LocaleId end)
		if ok and type(l) == "string" and l ~= "" then locale = l end
	end
	if not locale then
		local ok, r = pcall(function() return LocalizationService.RobloxLocaleId end)
		if ok and type(r) == "string" and r ~= "" then locale = r end
	end
	locale = string.lower(locale or "en-us")
	if string.sub(locale, 1, 2) == "zh" then
		if string.find(locale, "tw") or string.find(locale, "hk") or string.find(locale, "hant") or string.find(locale, "mo") then
			return "zh-tw"
		end
		return "zh-cn"
	end
	local base = string.match(locale, "^(%a+)") or "en"
	if base == "in" then base = "id" end
	return MOTS[base] and base or "en"
end

-- construction : tout est protégé (une erreur d'affichage ne doit JAMAIS empêcher le jeu de démarrer)
local gui, fond, titre, chargement, pouls = nil, nil, nil, nil, nil
local ok, err = pcall(function()
	local g = Instance.new("ScreenGui")
	g.Name = "CouvertureLangue"
	g.DisplayOrder = 1000000
	g.IgnoreGuiInset = true
	g.ResetOnSpawn = false
	g.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	g.AutoLocalize = false
	g:SetAttribute("SansTraduction", true)

	local f = Instance.new("Frame")
	f.Name = "Fond"
	f.Size = UDim2.fromScale(1, 1)
	f.BackgroundColor3 = Color3.fromRGB(18, 22, 34)
	f.BorderSizePixel = 0
	f.Active = true -- avale les clics pendant qu'on ne voit pas le jeu
	f.Parent = g

	local t = Instance.new("TextLabel")
	t.Name = "Titre"
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.5, 0.44)
	t.Size = UDim2.fromScale(0.8, 0.13)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.GothamBlack
	t.Text = "SIXSHOT REVOLVERS"
	t.TextColor3 = Color3.fromRGB(255, 202, 24)
	t.TextScaled = true
	t.Parent = f
	local limiteT = Instance.new("UITextSizeConstraint")
	limiteT.MaxTextSize = 54
	limiteT.MinTextSize = 10
	limiteT.Parent = t
	local contourT = Instance.new("UIStroke")
	contourT.Color = Color3.new(0, 0, 0)
	contourT.Thickness = 2
	contourT.Parent = t

	local c = Instance.new("TextLabel")
	c.Name = "Chargement"
	c.AnchorPoint = Vector2.new(0.5, 0.5)
	c.Position = UDim2.fromScale(0.5, 0.57)
	c.Size = UDim2.fromScale(0.6, 0.07)
	c.BackgroundTransparency = 1
	c.Font = Enum.Font.GothamBold
	c.Text = MOTS[langueDuCompte()] or MOTS.en
	c.TextColor3 = Color3.fromRGB(164, 176, 202)
	c.TextScaled = true
	c.Parent = f
	local limiteC = Instance.new("UITextSizeConstraint")
	limiteC.MaxTextSize = 26
	limiteC.MinTextSize = 8
	limiteC.Parent = c

	g.Parent = joueur:WaitForChild("PlayerGui")
	gui, fond, titre, chargement = g, f, t, c
	pouls = TweenService:Create(c, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { TextTransparency = 0.6 })
	pouls:Play()
end)
if not ok then
	warn("[LANGUE] écran de chargement impossible : " .. tostring(err))
	return
end

-- on attend « langue prête » (ClientTraduction) ou la fin du délai
while joueur.Parent and joueur:GetAttribute("LangueOk") ~= true and os.clock() - debut < DUREE_MAX do
	task.wait(0.1)
end

-- fondu de sortie puis suppression
pcall(function()
	if pouls then pouls:Cancel() end
	local info = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(fond, info, { BackgroundTransparency = 1 }):Play()
	TweenService:Create(titre, info, { TextTransparency = 1 }):Play()
	TweenService:Create(chargement, info, { TextTransparency = 1 }):Play()
	local contour = titre:FindFirstChildOfClass("UIStroke")
	if contour then TweenService:Create(contour, info, { Transparency = 1 }):Play() end
end)
task.wait(0.4)
if gui then gui:Destroy() end
