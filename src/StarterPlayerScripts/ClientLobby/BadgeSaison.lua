--[[
	SIX SHOTS — LOBBY : FÊTE DU BADGE DE SAISON (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23
	Demande du user : à la fin d'une saison, tous ceux qui ont eu le VIP reçoivent le badge « VIP SEASON n », à leur prochaine
	visite s'ils n'étaient pas là, avec un joli moment. Le serveur (Economie : E.majBadges) donne le badge et publie badN = n tant
	que le joueur n'a pas vu la fête ; ici on attend un moment calme du lobby (aucun menu, aucune caisse en cours, pas inscrit au
	prochain match), puis on montre le badge en grand : WEAR IT (mis tout de suite, vu par tous) ou LATER (SHOP > VIP ensuite).
	Une partie qui commence ferme l'écran : il reviendra (badN reste tant que le joueur n'a pas répondu).
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local M = {}
local joueur = Players.LocalPlayer
local ctx, C, S, Et, P, D
local ecran = nil

local CHAMPAGNE = Color3.fromRGB(236, 206, 146)
local BLANC = Color3.new(1, 1, 1)

local function vrai(f)
	if type(f) ~= "function" then return false end
	local ok, r = pcall(f)
	return ok and r == true
end

-- un moment calme : rien d'autre à l'écran
local function calme()
	if not ctx.dansLobby() or ctx.enAttente() then return false end
	if P.ouvert() ~= nil or ctx.gui:FindFirstChild("Confirmation") then return false end
	if joueur:GetAttribute("ChoixDepartOuvert") == true or joueur:GetAttribute("OuvertureCaisse") == true
		or joueur:GetAttribute("EchangeOuvert") == true or joueur:GetAttribute("FeteOuverte") == true then return false end
	local cd, ou = ctx.modules.ChoixDepart, ctx.modules.Ouverture
	if cd and vrai(cd.estOuvert) then return false end
	if ou and vrai(ou.enCours) then return false end
	return true
end

local function fermer()
	local e = ecran
	ecran = nil
	if e then
		joueur:SetAttribute("FeteOuverte", nil)
		joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)
	end
	if e and e.Parent then e:Destroy() end
end

local function ligne(parent, props, max)
	local t = S.texte(parent, props)
	t.TextScaled = true
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = 9
	c.Parent = t
	S.contourTexte(t, 1.6, S.ENCRE, 0)
	return t
end

local function montrer(n)
	local fond = Instance.new("TextButton")
	fond.Name = "FeteBadge"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(8, 8, 16)
	fond.BackgroundTransparency = 1
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 84
	fond.Parent = P.gui
	ecran = fond
	-- plein écran : le vote des maps s'efface, le départ au match attend (45 s au plus)
	joueur:SetAttribute("FeteOuverte", true)
	joueur:SetAttribute("UIOuverte", true)
	task.delay(45, function() if ecran == fond then fermer() end end)
	S.tween(fond, 0.35, { BackgroundTransparency = 0.07 })
	local scene = S.cadre(fond, { Name = "Scene", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 0.94),
		BackgroundTransparency = 1, ZIndex = 85 })
	-- rayons champagne qui tournent, halo, puis le badge qui arrive en rebondissant
	local rayons = D.rayons(scene, CHAMPAGNE, { Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromScale(1.5, 1.5), ZIndex = 85 }, "badge", 9, 0.42)
	D.halo(scene, CHAMPAGNE, { Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromScale(0.8, 0.8), ZIndex = 86 }, "badge", 0.55)
	local haut = ligne(scene, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.02), Size = UDim2.new(0.9, 0, 0.07, 0), Text = "SEASON " .. n .. " IS OVER",
		TextColor3 = BLANC, ZIndex = 88 }, 34)
	local badge = D.badgeVIP(scene, n, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.39), Size = UDim2.fromScale(0.5, 0.5),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 88 })
	local ech = Instance.new("UIScale")
	ech.Scale = 0.2
	ech.Parent = badge
	badge.Rotation = -18
	TweenService:Create(ech, TweenInfo.new(0.7, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TweenService:Create(badge, TweenInfo.new(0.8, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = 0 }):Play()
	S.son("Palier")
	task.delay(0.35, function() if fond.Parent then S.son("Revele_Legendary", 1, 0.5) end end)
	ligne(scene, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.66), Size = UDim2.new(0.9, 0, 0.09, 0), Text = C.nomBadge(n), TextColor3 = CHAMPAGNE, ZIndex = 88 }, 54)
	ligne(scene, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.755), Size = UDim2.new(0.9, 0, 0.045, 0), Text = "Thank you for being a VIP! This badge is yours forever.",
		ZIndex = 88 }, 24)
	ligne(scene, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.805), Size = UDim2.new(0.9, 0, 0.036, 0), Text = "Wear it in the lobby: everyone sees it. You can change it in SHOP > VIP.",
		TextColor3 = S.THEME.gris, ZIndex = 88 }, 19)
	local hB = S.tactile() and 60 or 54
	local bas = S.cadre(scene, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.985), Size = UDim2.new(0, 480, 0, hB), BackgroundTransparency = 1, ZIndex = 88 })
	local tard = S.boutonGris(bas, "LATER", { Size = UDim2.new(0.4, -8, 1, 0), TextSize = 20, ZIndex = 89 })
	local mettre = S.boutonVert(bas, "WEAR IT", { Position = UDim2.new(0.4, 8, 0, 0), Size = UDim2.new(0.6, -8, 1, 0), TextSize = 24, ZIndex = 89 })
	local function repondre(action, ...)
		if ecran ~= fond then return end
		fermer()
		local args = table.pack(...)
		task.spawn(function()
			local ok, msg = Et.action(action, table.unpack(args, 1, args.n))
			if not ok then P.toast(tostring(msg or "Error"), false) end
		end)
	end
	tard.Activated:Connect(function() repondre("BadgeVu") end)
	mettre.Activated:Connect(function() repondre("Badge", n) end)
	-- les rayons tournent tant que l'écran est là (la boutique, qui anime d'habitude ce décor, est fermée)
	task.spawn(function()
		local t0 = os.clock()
		while fond.Parent do
			local t = os.clock() - t0
			if rayons then rayons.Rotation = t * 9 % 360 end
			if t > 1 then badge.Position = UDim2.fromScale(0.5, 0.39 + 0.008 * math.sin(t * 1.8)) end
			task.wait(1 / 40)
		end
		D.oublier("badge")
	end)
end

function M.enCours() return ecran ~= nil end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	D = require(script.Parent:WaitForChild("BoutiqueDeco"))
	if not D.IMAGES or not D.badgeVIP then return end
	ctx.surMode(function(enLobby)
		if not enLobby then fermer() end
	end)
	joueur:GetAttributeChangedSignal("Pret"):Connect(function()
		if joueur:GetAttribute("Pret") == true then fermer() end
	end)
	task.spawn(function()
		local depuis = 0
		while true do
			task.wait(0.5)
			local n = tonumber(Et.etat.badN)
			if not n or ecran or not calme() then
				depuis = 0
			else
				-- calme depuis 2,5 s (les cadeaux du jour s'ouvrent d'abord)
				depuis += 0.5
				if depuis >= 2.5 then
					depuis = 0
					local ok, err = pcall(montrer, n)
					if not ok then
						warn("[LOBBY] badge de saison : " .. tostring(err))
						fermer()
						return
					end
				end
			end
		end
	end)
end

return M
