--[[
	SIXSHOT REVOLVERS — LOBBY : STATISTIQUES (ModuleScript, enfant de ClientLobby) — 2026-12-24
	Dit au serveur les 3 choses qu'il ne peut pas voir : l'écran de chargement est fini, la boutique s'ouvre, une fenêtre
	d'achat Roblox a été refermée sans acheter. Ne sert qu'aux statistiques (ServerScriptService.Statistiques).
]]

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local joueur = Players.LocalPlayer
local M = {}

function M.init(ctx)
	task.spawn(function() -- (jamais d'attente dans init : les autres menus passent après)
		local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes", 30)
		local r = remotes and remotes:WaitForChild("Stats", 30)
		if not r then return end

		if joueur:GetAttribute("ChargementFini") == true then
			r:FireServer("charge")
		else
			joueur:GetAttributeChangedSignal("ChargementFini"):Once(function() r:FireServer("charge") end)
		end

		local dernier = nil
		ctx.P.surChange(function(nom)
			if nom == "boutique" and dernier ~= "boutique" then r:FireServer("boutique") end
			dernier = nom
		end)

		MarketplaceService.PromptProductPurchaseFinished:Connect(function(_, id, achete)
			if not achete then r:FireServer("fenetre", id) end
		end)
		MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(_, id, achete)
			if not achete then r:FireServer("fenetre", id) end
		end)
	end)
end

return M
