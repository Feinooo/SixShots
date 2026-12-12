--[[
	SIX SHOTS — LOBBY : ZONES (ModuleScript, enfant de ClientLobby)
	2026-12-11 (mission LOBBY) ; 2026-12-12 (LOBBY v2 « façon Arène », lot UI-A) : invites dans la DA.
	Le lobby où l'on marche : chaque zone a une invite (ProximityPrompt posée par le serveur, attribut « Panneau ») qui
	ouvre son menu ; entrer dans le portail PLAY lance la partie (comme le bouton PLAY), le portail RANKED ouvre le
	menu du classé. Un anneau lumineux au sol marque chaque zone.
	Invites : ce client les passe en style Custom (chez lui seulement) et les dessine façon Arène : pilule sombre,
	touche dans un carré blanc, nom du menu en gros (Fredoka, contour sombre), « Open » dessous ; au doigt (ou à la
	souris), toute la pilule est un bouton. En cas de souci, l'invite Roblox par défaut reste.
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local joueur = Players.LocalPlayer

local M = {}

local COULEURS = {
	Jouer = Color3.fromRGB(140, 230, 50), Classe = Color3.fromRGB(150, 90, 255), Caisses = Color3.fromRGB(255, 196, 40),
	Inventaire = Color3.fromRGB(70, 190, 255), Passe = Color3.fromRGB(255, 196, 40), Boutique = Color3.fromRGB(105, 205, 40),
	Recompenses = Color3.fromRGB(255, 70, 80), Classements = Color3.fromRGB(60, 140, 255), Reglages = Color3.fromRGB(170, 180, 206),
}

-- vrai si le point p est dans la boîte (Part) b
local function dedans(b, p)
	local loc = b.CFrame:PointToObjectSpace(p)
	local d = b.Size / 2
	return math.abs(loc.X) <= d.X and math.abs(loc.Y) <= d.Y + 3 and math.abs(loc.Z) <= d.Z
end

-- nom court d'une touche pour le carré de l'invite (« E », « X »...)
local function nomTouche(prompt, typeEntree)
	if typeEntree == Enum.ProximityPromptInputType.Gamepad then
		local n = prompt.GamepadKeyCode.Name
		return (string.gsub(n, "^Button", ""))
	end
	local ok, s = pcall(function() return UserInputService:GetStringForKeyCode(prompt.KeyboardKeyCode) end)
	if ok and type(s) == "string" and s ~= "" then return string.upper(s) end
	return string.upper(prompt.KeyboardKeyCode.Name)
end

---------------------------------------------------------------------------
-- INVITES façon Arène
---------------------------------------------------------------------------
local function installerInvites(ctx)
	local S = ctx.S
	-- (2026-12-12) un Folder et pas un ScreenGui : un BillboardGui rangé DANS un ScreenGui ne s'affiche pas
	local conteneur = Instance.new("Folder")
	conteneur.Name = "LobbyInvites"
	conteneur.Parent = joueur:WaitForChild("PlayerGui")

	-- une invite d'une zone du lobby : on la dessine nous-mêmes (chez ce joueur seulement)
	local function personnaliser(prompt)
		if not prompt:IsA("ProximityPrompt") then return end
		if type(prompt:GetAttribute("Panneau")) ~= "string" then return end
		pcall(function() prompt.Style = Enum.ProximityPromptStyle.Custom end)
	end

	local function montrer(prompt, typeEntree)
		local tactile = typeEntree == Enum.ProximityPromptInputType.Touch
		local bb = Instance.new("BillboardGui")
		bb.Name = "Invite"
		bb.AlwaysOnTop = true
		bb.LightInfluence = 0
		-- plus large que la pilule (qui s'élargit toute seule au centre) : un nom traduit plus long n'est pas coupé
		bb.Size = tactile and UDim2.fromOffset(400, 78) or UDim2.fromOffset(380, 68)
		bb.StudsOffset = Vector3.new(0, 3, 0)
		bb.Active = true
		bb.Adornee = prompt.Parent
		-- même échelle que l'écran du lobby (plus petit sur téléphone)
		local cam = workspace.CurrentCamera
		local vs = cam and cam.ViewportSize or Vector2.new(1450, 900)
		local base = math.clamp(math.min(vs.Y / 900, vs.X / 1450), 0.62, 1.1)
		local ech = Instance.new("UIScale")
		ech.Scale = base * 0.6
		-- la pilule (un bouton : au doigt ou à la souris, la toucher = ouvrir)
		local pil = Instance.new("TextButton")
		pil.Name = "Pilule"
		pil.Text = ""
		pil.AutoButtonColor = false
		pil.BorderSizePixel = 0
		pil.AnchorPoint = Vector2.new(0.5, 0.5)
		pil.Position = UDim2.fromScale(0.5, 0.5)
		pil.Size = UDim2.new(0, 0, 1, -8)
		pil.AutomaticSize = Enum.AutomaticSize.X
		pil.BackgroundColor3 = S.THEME.panneau
		pil.BackgroundTransparency = 0.08
		pil.Parent = bb
		ech.Parent = pil
		local coin = Instance.new("UICorner")
		coin.CornerRadius = UDim.new(1, 0)
		coin.Parent = pil
		S.contour(pil, 2, Color3.new(1, 1, 1), 0.82)
		S.marge(pil, 0, 22, 0, 8)
		local l = S.liste(pil, 10, true)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		-- touche (ou bouton vert au doigt)
		local hTouche = tactile and 56 or 46
		local touche = S.cadre(pil, { Name = "Touche", LayoutOrder = 1, Size = UDim2.fromOffset(hTouche, hTouche),
			BackgroundColor3 = tactile and S.THEME.vertHaut or Color3.new(1, 1, 1) })
		local ct = Instance.new("UICorner")
		ct.CornerRadius = UDim.new(1, 0)
		ct.Parent = touche
		S.contour(touche, 2, tactile and S.THEME.vertFonce or S.ENCRE, 0)
		if tactile then
			-- au doigt : un « doigt qui touche » dessiné simplement (un rond blanc dans le bouton vert)
			local point = S.cadre(touche, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.42, 0.42),
				BackgroundColor3 = Color3.new(1, 1, 1) })
			local cp = Instance.new("UICorner")
			cp.CornerRadius = UDim.new(1, 0)
			cp.Parent = point
			S.contour(point, 2, S.THEME.vertFonce, 0)
		else
			S.texte(touche, { Size = UDim2.fromScale(1, 1), Text = nomTouche(prompt, typeEntree), TextSize = 24, TextColor3 = S.ENCRE })
		end
		-- nom du menu + action
		local textes = S.cadre(pil, { Name = "Textes", LayoutOrder = 2, Size = UDim2.fromOffset(0, hTouche), AutomaticSize = Enum.AutomaticSize.X,
			BackgroundTransparency = 1 })
		local lt = S.liste(textes, 0)
		lt.VerticalAlignment = Enum.VerticalAlignment.Center
		local zone = prompt.Parent and string.match(prompt.Parent.Name, "^Marqueur_Zone_(.+)$")
		local objet = S.texte(textes, { LayoutOrder = 1, Size = UDim2.fromOffset(0, tactile and 30 or 26), AutomaticSize = Enum.AutomaticSize.X,
			Text = prompt.ObjectText, TextSize = tactile and 26 or 23, TextXAlignment = Enum.TextXAlignment.Left })
		S.contourTexte(objet, 2, S.ENCRE, 0)
		local action = S.texte(textes, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 18), AutomaticSize = Enum.AutomaticSize.X,
			Text = prompt.ActionText, TextSize = 16, TextColor3 = (zone and COULEURS[zone]) or S.THEME.gris,
			TextXAlignment = Enum.TextXAlignment.Left })
		S.contourTexte(action, 1.5, S.ENCRE, 0)
		-- au doigt / à la souris : toucher la pilule = déclencher l'invite
		local conns = {}
		if tactile or prompt.ClickablePrompt then
			table.insert(conns, pil.InputBegan:Connect(function(input)
				if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
					pcall(function() prompt:InputHoldBegin() end)
					TweenService:Create(ech, TweenInfo.new(0.06), { Scale = base * 0.92 }):Play()
				end
			end))
			table.insert(conns, pil.InputEnded:Connect(function(input)
				if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
					pcall(function() prompt:InputHoldEnd() end)
					TweenService:Create(ech, TweenInfo.new(0.1), { Scale = base }):Play()
				end
			end))
		end
		-- touche du clavier / de la manette : petit enfoncement visuel
		table.insert(conns, prompt.PromptButtonHoldBegan:Connect(function()
			TweenService:Create(ech, TweenInfo.new(0.06), { Scale = base * 0.92 }):Play()
		end))
		table.insert(conns, prompt.PromptButtonHoldEnded:Connect(function()
			TweenService:Create(ech, TweenInfo.new(0.1), { Scale = base }):Play()
		end))
		bb.ResetOnSpawn = false
		bb.Parent = conteneur
		TweenService:Create(ech, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = base }):Play()
		local cache
		cache = prompt.PromptHidden:Connect(function()
			cache:Disconnect()
			for _, c in ipairs(conns) do c:Disconnect() end
			bb:Destroy()
		end)
	end

	-- (branché AVANT de passer les invites en Custom : si ceci échoue, elles gardent l'invite Roblox normale ; si une
	-- invite n'arrive pas à se dessiner, elle repasse en invite Roblox normale)
	ProximityPromptService.PromptShown:Connect(function(prompt, typeEntree)
		if prompt.Style ~= Enum.ProximityPromptStyle.Custom then return end
		if type(prompt:GetAttribute("Panneau")) ~= "string" then return end
		local ok, err = pcall(montrer, prompt, typeEntree)
		if not ok then
			warn("[LOBBY] invite : " .. tostring(err))
			pcall(function() prompt.Style = Enum.ProximityPromptStyle.Default end)
		end
	end)

	for _, d in ipairs(workspace:GetDescendants()) do
		if d:IsA("ProximityPrompt") then personnaliser(d) end
	end
	workspace.DescendantAdded:Connect(function(d)
		if not d:IsA("ProximityPrompt") then return end
		personnaliser(d)
		-- l'attribut peut arriver juste après l'objet
		if type(d:GetAttribute("Panneau")) ~= "string" then
			local c
			c = d:GetAttributeChangedSignal("Panneau"):Connect(function()
				c:Disconnect()
				personnaliser(d)
			end)
		end
	end)
end

function M.init(ctx)
	local S, P = ctx.S, ctx.P

	-- invites des zones -> menus
	ProximityPromptService.PromptTriggered:Connect(function(prompt, qui)
		if qui ~= joueur then return end
		local nom = prompt:GetAttribute("Panneau")
		if type(nom) ~= "string" or not ctx.dansLobby() then return end
		S.son("clic")
		if nom == "reglages" then
			P.fermer(true)
			joueur:SetAttribute("DemandeReglages", os.clock())
		else
			ctx.ouvrir(nom)
		end
	end)

	local ok, err = pcall(installerInvites, ctx)
	if not ok then warn("[LOBBY] invites : " .. tostring(err)) end

	-- portails + anneaux au sol
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if not marqueurs then return end
		local dossier = Instance.new("Folder")
		dossier.Name = "LobbyAnneaux"
		dossier.Parent = workspace
		for _, m in ipairs(marqueurs:GetChildren()) do
			local zone = string.match(m.Name, "^Marqueur_Zone_(.+)$")
			local couleur = zone and COULEURS[zone]
			if couleur and m:IsA("BasePart") then
				-- anneau plat (cylindre fin) qui respire doucement
				local a = Instance.new("Part")
				a.Name = "Anneau_" .. zone
				a.Shape = Enum.PartType.Cylinder
				a.Size = Vector3.new(0.12, 7, 7)
				a.CFrame = CFrame.new(m.Position + Vector3.new(0, 0.06, 0)) * CFrame.Angles(0, 0, math.rad(90))
				a.Anchored, a.CanCollide, a.CanQuery, a.CanTouch, a.CastShadow = true, false, false, false, false
				a.Material = Enum.Material.Neon
				a.Color = couleur
				a.Transparency = 0.55
				a.Parent = dossier
				local creux = a:Clone()
				creux.Size = Vector3.new(0.14, 5.6, 5.6)
				creux.Material = Enum.Material.SmoothPlastic
				creux.Color = Color3.fromRGB(235, 240, 255)
				creux.Transparency = 0
				creux.Parent = dossier
				TweenService:Create(a, TweenInfo.new(1.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Transparency = 0.2 }):Play()
			end
		end
		local portailJouer = marqueurs:FindFirstChild("Portail_Jouer")
		local portailClasse = marqueurs:FindFirstChild("Portail_Classe")
		local dansJouer, dansClasse = false, false
		while true do
			task.wait(0.15)
			local perso = joueur.Character
			local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
			if hrp and ctx.dansLobby() then
				local p = hrp.Position
				local j = portailJouer and dedans(portailJouer, p) or false
				local c = portailClasse and dedans(portailClasse, p) or false
				if j and not dansJouer and not joueur:GetAttribute("Pret") then
					S.son("Portail")
					if ctx.modules.Hud then ctx.modules.Hud.jouer(true) end
					P.toast("Joining the next match!", true)
				end
				if c and not dansClasse then
					S.son("Portail")
					ctx.ouvrir("classe")
				end
				dansJouer, dansClasse = j, c
			end
		end
	end)
end

return M
