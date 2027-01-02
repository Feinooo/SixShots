--[[
	SIX SHOTS — LOBBY : LA PREMIÈRE CAISSE (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23, demande du user
	À la fin de sa toute première partie, le serveur donne une FIRST SHOT CRATE (Economie E.finMatch ; C.CAISSE.Premiere : un
	Sheriff ou un couteau, RARE ou EPIC, une fois par compte). Ici : de retour au lobby, dès que les résultats du match ont été vus, la caisse lui
	est présentée en grand, avec un seul gros bouton OPEN IT ; l'ouverture (Ouverture.lua, REG.PREMIERE) fait le reste : suspense,
	explosion, le skin en grand, EQUIP NOW.
	HONNÊTE : on ne lui dit pas d'avance ce qu'il va avoir (surprise), mais on ne raconte rien de faux non plus (ni chance, ni
	pourcentage) ; le détail de la caisse (menu CRATES) montre son contenu, sans pourcentage
	(demande du user du 2027-01-02 ; permis parce qu'elle est offerte et jamais vendue).
	JAMAIS PERDUE : tant qu'elle n'est pas ouverte, elle est dans ses caisses (menu CRATES) et cet écran revient à son prochain
	retour au lobby. Pendant cet écran (attribut FeteOuverte), le départ au match l'attend ; sans réponse en 45 s, il se ferme.
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local M = {}
local joueur = Players.LocalPlayer
local ctx, S, Et, P, D
local ecran = nil
local vue = false        -- déjà montrée depuis son retour au lobby

local ID = "Premiere"
local ATTENTE = 45       -- (s) sans réponse : l'écran se ferme (la caisse reste à lui)
local RESULTATS = 6      -- (s) les résultats du match restent au moins ce temps avant la caisse
local CHAMPAGNE = Color3.fromRGB(236, 206, 146)
local BLANC = Color3.new(1, 1, 1)

local function vrai(f)
	if type(f) ~= "function" then return false end
	local ok, r = pcall(f)
	return ok and r == true
end

local function calme()
	if not ctx.dansLobby() or ctx.enAttente() then return false end
	if P.ouvert() ~= nil or ctx.gui:FindFirstChild("Confirmation") or ctx.gui:FindFirstChild("FeteBadge") then return false end
	if joueur:GetAttribute("ChoixDepartOuvert") == true or joueur:GetAttribute("OuvertureCaisse") == true
		or joueur:GetAttribute("EchangeOuvert") == true or joueur:GetAttribute("VitrineOuverte") == true then return false end
	local ou = ctx.modules.Ouverture
	return not (ou and vrai(ou.enCours))
end

local function fermer()
	local e = ecran
	ecran = nil
	joueur:SetAttribute("FeteOuverte", nil)
	-- (2026-12-24) OPEN IT : l'ouverture a déjà pris l'écran quand on ferme celui-ci, il reste donc occupé (sinon le vote des
	-- maps revenait par-dessus la caisse et le skin)
	if e then joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil or joueur:GetAttribute("OuvertureCaisse") == true) end
	if e and e.Parent then e:Destroy() end
	D.oublier("premiere")
	D.activer(nil)
end

local function ligne(parent, props, max)
	local t = S.texte(parent, props)
	t.TextScaled = true
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = 9
	c.Parent = t
	S.contourTexte(t, 1.8, S.ENCRE, 0)
	return t
end

local function ouvrir(fond, bouton)
	if ecran ~= fond or fond:GetAttribute("Occupe") then return end
	fond:SetAttribute("Occupe", true)
	bouton.Interactable = false
	local ou = ctx.modules.Ouverture
	if ou and ou.debutDemande then ou.debutDemande() end
	local ok, res = Et.action("Ouvrir", ID, "gratuite")
	if ou and ou.finDemande then ou.finDemande() end
	if ok and type(res) == "table" and ou and ou.jouer then
		ou.jouer(res, { mode = "gratuite", cotesVues = true })
		if ecran == fond then fermer() end
	else
		if ecran == fond then
			fond:SetAttribute("Occupe", nil)
			bouton.Interactable = true
		end
		P.toast(type(res) == "string" and res or "Try again", false)
	end
end

local function montrer()
	local fond = Instance.new("TextButton")
	fond.Name = "PremiereCaisse"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(8, 8, 16)
	fond.BackgroundTransparency = 1
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 84
	fond.Parent = P.gui
	ecran = fond
	vue = true
	joueur:SetAttribute("FeteOuverte", true)
	joueur:SetAttribute("UIOuverte", true) -- le vote des maps s'efface (il passerait par-dessus)
	S.tween(fond, 0.35, { BackgroundTransparency = 0.07 })
	local scene = S.cadre(fond, { Name = "Scene", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 0.94),
		BackgroundTransparency = 1, ZIndex = 85 })
	-- lumière champagne (jamais la couleur d'une rareté : rien n'est dit avant l'ouverture)
	local rayons = D.rayons(scene, CHAMPAGNE, { Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.5, 1.5), ZIndex = 85 }, "premiere", 9, 0.4)
	D.halo(scene, CHAMPAGNE, { Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.85, 0.85), ZIndex = 86 }, "premiere", 0.5)
	ligne(scene, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.02), Size = UDim2.new(0.92, 0, 0.09, 0), Text = "YOU FINISHED YOUR FIRST MATCH!",
		TextColor3 = BLANC, ZIndex = 88 }, 46)
	ligne(scene, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.115), Size = UDim2.new(0.9, 0, 0.05, 0), Text = "Your very first crate is here. What's inside?",
		TextColor3 = CHAMPAGNE, ZIndex = 88 }, 26)
	local zone = S.cadre(scene, { Name = "Caisse", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.49), Size = UDim2.fromScale(0.6, 0.6),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, ZIndex = 87 })
	D.caisse3D(zone, ID, "premiere", { ZIndex = 88 })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.15
	ech.Parent = zone
	TweenService:Create(ech, TweenInfo.new(0.65, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	D.activer({ "premiere" })
	S.son("Palier")
	local hB = S.tactile() and 66 or 62
	local bas = S.cadre(scene, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.985), Size = UDim2.new(0, 500, 0, hB), BackgroundTransparency = 1, ZIndex = 88 })
	local tard = S.boutonGris(bas, "LATER", { Size = UDim2.new(0.32, -8, 1, 0), TextSize = 20, ZIndex = 89 })
	local oui = S.boutonVert(bas, "OPEN IT", { Position = UDim2.new(0.32, 8, 0, 0), Size = UDim2.new(0.68, -8, 1, 0), TextSize = 32, ZIndex = 89 })
	tard.Activated:Connect(function()
		if ecran ~= fond or fond:GetAttribute("Occupe") then return end
		fermer()
		P.toast("Your crate is waiting in CRATES", true)
	end)
	oui.Activated:Connect(function() task.spawn(ouvrir, fond, oui) end)
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then pcall(function() GuiService.SelectedObject = oui end) end
	-- la caisse trépigne un peu, le bouton respire, les rayons tournent
	task.spawn(function()
		local debut = os.clock()
		local eb = Instance.new("UIScale")
		eb.Parent = oui
		while fond.Parent do
			local t = os.clock() - debut
			if rayons then rayons.Rotation = t * 9 % 360 end
			local c = t % 2.6
			zone.Rotation = (t > 1 and c < 0.5) and math.sin(c * 40) * 3.2 * (1 - c / 0.5) or 0
			eb.Scale = 1 + 0.025 * math.sin(t * 4)
			if t > ATTENTE and not fond:GetAttribute("Occupe") then
				if ecran == fond then fermer() end
				break
			end
			task.wait(1 / 40)
		end
	end)
end

function M.enCours() return ecran ~= nil end
-- (2026-12-28) elle va bientôt lui être présentée (Connexion attend son tour derrière elle)
function M.aVenir() return not vue and ecran == nil and Et.caisses(ID) > 0 end

function M.init(contexte)
	ctx = contexte
	S, Et, P = ctx.S, ctx.Et, ctx.P
	if not ctx.C.CAISSE[ID] then return end
	D = require(script.Parent:WaitForChild("BoutiqueDeco"))
	ctx.surMode(function(enLobby)
		if enLobby then vue = false elseif ecran then fermer() end
	end)
	joueur:GetAttributeChangedSignal("Pret"):Connect(function()
		if joueur:GetAttribute("Pret") == true and ecran then fermer() end
	end)
	task.spawn(function()
		local depuis, resultats = 0, 0
		while true do
			task.wait(0.25)
			if vue or ecran or Et.caisses(ID) <= 0 or not calme() then
				depuis, resultats = 0, 0
			else
				depuis += 0.25
				local rm = ctx.modules.ResultatsMatch
				local enVue = rm ~= nil and vrai(rm.panneauOuvert)
				if enVue then resultats += 0.25 end
				if depuis >= 1.75 and (not enVue or resultats >= RESULTATS) then
					depuis, resultats = 0, 0
					local ok, err = pcall(montrer)
					if not ok then
						warn("[LOBBY] première caisse : " .. tostring(err))
						pcall(fermer)
						return
					end
				end
			end
		end
	end)
end

return M
