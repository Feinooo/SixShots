--[[
	SIX SHOTS — LOBBY : ZONES (ModuleScript, enfant de ClientLobby) — 2026-12-11, mission LOBBY
	Le lobby où l'on marche : chaque zone a une invite (ProximityPrompt posée par le serveur, attribut « Panneau ») qui
	ouvre son menu ; entrer dans le portail PLAY lance la partie (comme le bouton PLAY), le portail RANKED ouvre le
	menu du classé. Un anneau lumineux au sol marque chaque zone.
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

local COULEURS = {
	Jouer = Color3.fromRGB(255, 132, 0), Classe = Color3.fromRGB(150, 80, 255), Caisses = Color3.fromRGB(255, 202, 24),
	Inventaire = Color3.fromRGB(56, 204, 255), Passe = Color3.fromRGB(255, 196, 60), Boutique = Color3.fromRGB(40, 225, 105),
	Recompenses = Color3.fromRGB(255, 56, 72), Classements = Color3.fromRGB(70, 140, 255), Reglages = Color3.fromRGB(164, 176, 202),
}

-- vrai si le point p est dans la boîte (Part) b
local function dedans(b, p)
	local loc = b.CFrame:PointToObjectSpace(p)
	local d = b.Size / 2
	return math.abs(loc.X) <= d.X and math.abs(loc.Y) <= d.Y + 3 and math.abs(loc.Z) <= d.Z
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
