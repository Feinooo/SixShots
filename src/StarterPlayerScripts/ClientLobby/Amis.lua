--[[
	SIX SHOTS — LOBBY : SOUTENIR LE JEU (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23, demande du user
	Un joli endroit du lobby (stand Stand_Amis, entre le podium et les classements) et son menu, ouvert en marchant sur le rond
	du stand (Zones : Rond_Amis) :
	  - INVITER DES AMIS : une OUTLAW CRATE par ami nouveau qui finit sa première partie, 5 au plus (C.INVITATIONS). Le bouton
	    ouvre la fenêtre officielle de Roblox (SocialService:PromptGameInvite) ; le serveur compte (ServerScriptService.Invitations)
	    et publie ami = nombre d'amis déjà récompensés ;
	  - LIKE et FAVORI : demandés gentiment, JAMAIS récompensés (le jeu ne peut pas les vérifier : promettre un cadeau contre un
	    like serait faux).
	Le stand (3 symboles qui flottent, jauge à 5 cartouches, vraie OUTLAW CRATE en réduction, texte) est animé ici, chez ce joueur.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SocialService = game:GetService("SocialService")

local M = {}
local joueur = Players.LocalPlayer
local ctx, C, S, Et, P, D
local U = {}
local construit = false
local enAttente = 0      -- amis arrivés pendant un match : fêtés au retour

local OR = Color3.fromRGB(255, 202, 90)
local VERT = Color3.fromRGB(110, 210, 40)
local BLANC = Color3.new(1, 1, 1)

local function maximum() return C.INVITATIONS.MAX end
local function amis() return math.clamp(math.floor(tonumber(Et.etat.ami) or 0), 0, maximum()) end

---------------------------------------------------------------------------
-- INVITER (la fenêtre officielle de Roblox)
---------------------------------------------------------------------------
local demande = false
local function inviter()
	if demande then return end
	demande = true
	task.spawn(function()
		local ok, peut = pcall(function() return SocialService:CanSendGameInviteAsync(joueur) end)
		demande = false
		if not (ok and peut) then
			P.toast("You can't send invites right now", false)
			return
		end
		local okP = pcall(function() SocialService:PromptGameInvite(joueur) end)
		if not okP then P.toast("You can't send invites right now", false) end
	end)
end

---------------------------------------------------------------------------
-- LE MENU
---------------------------------------------------------------------------
local function texteAjuste(parent, props, max)
	local t = S.texte(parent, props)
	t.TextScaled = true
	t.TextWrapped = true
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.MinTextSize = 9
	c.Parent = t
	S.contourTexte(t, 1.6, S.ENCRE, 0)
	return t
end

local function construire(contenu)
	construit = true
	local gauche = Enum.TextXAlignment.Left
	-- en haut : inviter des amis (la partie qui rapporte quelque chose)
	local haut = S.encart(contenu, { Name = "Inviter", Size = UDim2.new(1, 0, 0.68, -6) })
	texteAjuste(haut, { Position = UDim2.new(0, 20, 0.04, 0), Size = UDim2.new(1, -40, 0.12, 0), Text = "BRING A FRIEND, GET A CRATE!", TextColor3 = OR, TextXAlignment = gauche }, 32)
	texteAjuste(haut, { Position = UDim2.new(0, 20, 0.165, 0), Size = UDim2.new(1, -40, 0.13, 0), TextColor3 = S.THEME.gris, TextXAlignment = gauche,
		Text = "1 OUTLAW CRATE for each friend who is new to Six Shots and finishes a first match." }, 19)
	local rang = S.cadre(haut, { Name = "Cases", Position = UDim2.new(0, 20, 0.33, 0), Size = UDim2.new(1, -40, 0.38, 0), BackgroundTransparency = 1 })
	U.cases = {}
	local n = maximum()
	for i = 1, n do
		local case = S.cadre(rang, { Name = "Ami_" .. i, Position = UDim2.new((i - 1) / n, 4, 0, 0), Size = UDim2.new(1 / n, -8, 1, 0), BackgroundColor3 = Color3.fromRGB(30, 34, 52) })
		S.arrondi(case, 12)
		local trait = S.contour(case, 2, S.ENCRE, 0)
		local image = S.image(case, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.8, 0.8), Image = S.img("caisse_" .. C.INVITATIONS.CAISSE) or "",
			ScaleType = Enum.ScaleType.Fit })
		local pied = texteAjuste(case, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -5), Size = UDim2.new(1, -8, 0, 20), Text = "FRIEND " .. i }, 15)
		U.cases[i] = { case = case, trait = trait, image = image, pied = pied }
	end
	U.compte = texteAjuste(haut, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 20, 0.965, 0), Size = UDim2.new(0.2, 0, 0.19, 0), Text = "0 / 5", TextXAlignment = gauche }, 44)
	U.phrase = texteAjuste(haut, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0.2, 20, 0.965, 0), Size = UDim2.new(0.38, -20, 0.19, 0), TextColor3 = S.THEME.gris, TextXAlignment = gauche,
		Text = "" }, 16)
	local b = S.boutonVert(haut, "INVITE FRIENDS", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -20, 0.965, 0), Size = UDim2.new(0.4, -10, 0.2, 0), TextSize = S.tactile() and 24 or 26 })
	b.Activated:Connect(inviter)
	U.inviter = b
	-- en bas : like et favori, demandés, jamais payés
	local bas = S.encart(contenu, { Name = "Soutenir", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0.32, -6) })
	local x = 20
	for _, nom in ipairs({ "amis_pouce", "amis_etoile" }) do
		if S.img(nom) then
			local zone = S.cadre(bas, { Position = UDim2.new(0, x, 0.5, 0), AnchorPoint = Vector2.new(0, 0.5), Size = UDim2.fromScale(0.72, 0.72), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1 })
			S.image(zone, { Image = S.img(nom), Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Fit })
			x += S.tactile() and 78 or 104
		end
	end
	texteAjuste(bas, { Position = UDim2.new(0, x + 8, 0.12, 0), Size = UDim2.new(1, -x - 28, 0.3, 0), Text = "ENJOYING SIX SHOTS?", TextXAlignment = gauche }, 26)
	texteAjuste(bas, { Position = UDim2.new(0, x + 8, 0.45, 0), Size = UDim2.new(1, -x - 28, 0.44, 0), TextColor3 = S.THEME.gris, TextXAlignment = gauche,
		Text = "Leave a like and add the game to your favorites: it helps us a lot! Both are on the game's Roblox page. Thank you!" }, 18)
end

local function maj()
	if not construit then return end
	local n, max = amis(), maximum()
	for i, c in ipairs(U.cases) do
		local fait = i <= n
		c.image.ImageTransparency = fait and 0 or 0.45
		c.image.ImageColor3 = fait and BLANC or Color3.fromRGB(150, 156, 180)
		c.trait.Color = fait and VERT or S.ENCRE
		c.trait.Thickness = fait and 3 or 2
		c.pied.Text = fait and "+1 CRATE" or ("FRIEND " .. i)
		c.pied.TextColor3 = fait and VERT or S.THEME.gris
	end
	U.compte.Text = n .. " / " .. max
	U.compte.TextColor3 = n >= max and VERT or BLANC
	U.phrase.Text = n >= max and "All 5 crates earned. Thank you for bringing your friends!" or "Your crate comes even if you are offline."
end

---------------------------------------------------------------------------
-- LE STAND DU LOBBY (modèle posé par le serveur ; absent : le menu marche quand même)
---------------------------------------------------------------------------
local function police(famille, poids)
	local ok, f = pcall(Font.new, "rbxasset://fonts/families/" .. famille .. ".json", poids)
	return ok and f or Font.fromEnum(Enum.Font.GothamBold)
end

local Stand = {}

local function installerStand(lobby)
	local stand = lobby:WaitForChild("Stand_Amis", 60)
	if not stand then return end
	Stand.modele = stand
	-- le texte du panneau (traduit comme les autres : textes anglais connus du dictionnaire)
	local pan = stand:WaitForChild("Panneau_Texte", 20)
	if pan then
		local g = Instance.new("SurfaceGui")
		g.Name = "TexteAmis"
		g.Face = Enum.NormalId[pan:GetAttribute("Face") or "Front"]
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = 60
		g.LightInfluence = 0
		g.Brightness = 1.3
		g.MaxDistance = 140
		g.Parent = pan
		local function txt(texte, y, h, couleur, f)
			local t = Instance.new("TextLabel")
			t.BackgroundTransparency = 1
			t.AnchorPoint = Vector2.new(0.5, 0)
			t.Position = UDim2.fromScale(0.5, y)
			t.Size = UDim2.fromScale(0.92, h)
			t.FontFace = f
			t.TextScaled = true
			t.TextColor3 = couleur
			t.Text = texte
			t.Parent = g
			return t
		end
		local titre, fine = police("Montserrat", Enum.FontWeight.Bold), police("BuilderSans", Enum.FontWeight.Bold)
		txt("INVITE A FRIEND", 0.08, 0.32, Color3.fromRGB(255, 243, 226), titre)
		txt("1 FRIEND = 1 CRATE", 0.42, 0.22, Color3.fromRGB(236, 206, 146), titre)
		Stand.compte = txt("0 / 5", 0.67, 0.25, BLANC, fine)
	end
	-- les symboles qui flottent, la vraie OUTLAW CRATE en réduction
	Stand.symboles = {}
	for i, nom in ipairs({ "Symbole_Pouce", "Symbole_Amis", "Symbole_Etoile" }) do
		local p = stand:FindFirstChild(nom)
		if p and p:IsA("BasePart") then table.insert(Stand.symboles, { p = p, cf = p.CFrame, phase = i * 2.1 }) end
	end
	Stand.neons = {}
	for i = 1, maximum() do Stand.neons[i] = stand:FindFirstChild("Neon_Cartouche_" .. i) end
	local socle = stand:FindFirstChild("Marqueur_Socle_Caisse", true)
	local src = ReplicatedStorage:FindFirstChild("LobbyCaisses")
	src = src and src:FindFirstChild(C.INVITATIONS.CAISSE)
	if socle and src then
		local m = src:Clone()
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
				if string.sub(d.Name, 1, 9) == "Marqueur_" then d.Transparency = 1 end
			end
		end
		local _, taille = m:GetBoundingBox()
		m:ScaleTo(m:GetScale() * 1.9 / math.max(taille.X, taille.Z))
		local cf2, t2 = m:GetBoundingBox()
		Stand.caisse, Stand.decal = m, cf2:ToObjectSpace(m:GetPivot())
		Stand.pied = socle.Position + Vector3.new(0, t2.Y / 2, 0)
		m:PivotTo(CFrame.new(Stand.pied) * Stand.decal)
		m.Name = "Caisse"
		m.Parent = stand
	end
	local function majJauge()
		local n = amis()
		if Stand.compte then Stand.compte.Text = n .. " / " .. maximum() end
		for i, p in pairs(Stand.neons) do
			p.Material = i <= n and Enum.Material.Neon or Enum.Material.SmoothPlastic
			p.Color = i <= n and Color3.fromRGB(120, 255, 90) or Color3.fromRGB(70, 74, 88)
		end
	end
	Stand.maj = majJauge
	majJauge()
	local cumul = 0
	RunService.Heartbeat:Connect(function(dt)
		cumul += dt
		if cumul < 1 / 30 then return end
		cumul = 0
		if not ctx.dansLobby() or not stand.Parent then return end
		local cam = workspace.CurrentCamera
		if not cam or (cam.CFrame.Position - stand:GetPivot().Position).Magnitude > 130 then return end
		local t = os.clock()
		for _, s in ipairs(Stand.symboles) do
			s.p.CFrame = (s.cf + Vector3.new(0, 0.16 * math.sin(t * 1.5 + s.phase), 0)) * CFrame.Angles(0, 0.32 * math.sin(t * 0.8 + s.phase), 0)
		end
		if Stand.caisse then Stand.caisse:PivotTo(CFrame.new(Stand.pied) * CFrame.Angles(0, t * 0.6, 0) * Stand.decal) end
	end)
end

---------------------------------------------------------------------------
-- UN AMI EST VENU
---------------------------------------------------------------------------
local function feter(n)
	S.son("Reclamer")
	P.toast(n >= 2 and (n .. " friends finished a first match: +" .. n .. " OUTLAW CRATES!") or "Your friend finished a first match: +1 OUTLAW CRATE!", true)
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	if not C.INVITATIONS then return end
	P.enregistrer("amis", { titre = "INVITE FRIENDS", icone = "menu_amis", largeur = 980, hauteur = 640, couleur = VERT, construire = construire, ouvrir = maj })
	Et.surChange(function()
		if construit and P.ouvert() == "amis" then maj() end
		if Stand.maj then pcall(Stand.maj) end
	end)
	Et.surEvt("ami", function(t)
		local n = math.max(1, math.floor(tonumber(t.n) or 1))
		if ctx.dansLobby() then feter(n) else enAttente += n end
	end)
	ctx.surMode(function(enLobby)
		if enLobby and enAttente > 0 then
			local n = enAttente
			enAttente = 0
			task.delay(4, feter, n)
		end
	end)
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if lobby then
			local ok, err = pcall(installerStand, lobby)
			if not ok then warn("[LOBBY] stand des amis : " .. tostring(err)) end
		end
	end)
end

return M
