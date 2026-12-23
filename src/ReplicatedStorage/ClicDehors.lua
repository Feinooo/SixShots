--[[
	SIX SHOTS — « CLIC EN DEHORS » D'UN PANNEAU (2026-12-23, retour du user : l'inventaire se fermait quand on relâchait
	l'arme après l'avoir fait tourner). ModuleScript « ClicDehors » dans ReplicatedStorage, côté client.

	Le voile sombre derrière un panneau est un bouton plein écran : cliquer dessus ferme le panneau. Roblox lui envoie aussi le
	clic quand l'appui a commencé SUR le panneau (arme qu'on fait tourner, liste qu'on fait défiler, espace vide) et que le
	doigt est relâché plus loin. Ici, le voile n'agit que si l'appui ET le relâché sont tous les deux hors du panneau.

	Tout nouvel écran avec un voile passe par : ClicDehors.brancher(voile, boite, fermer)
	  boite = le cadre du panneau, une liste de cadres, ou une fonction qui renvoie l'un des deux (nil = aucun).
]]
local M = {}

local UserInputService = game:GetService("UserInputService")

-- cadres partagés entre scripts (ArenaMenu y range ses réglages, qui se servent du voile du lobby)
M.zones = {}

-- point d'appui de chaque doigt, et celui de la souris
local appuis = setmetatable({}, { __mode = "k" })
local souris = nil
UserInputService.InputBegan:Connect(function(input)
	local t = input.UserInputType
	if t == Enum.UserInputType.Touch then
		appuis[input] = Vector2.new(input.Position.X, input.Position.Y)
	elseif t == Enum.UserInputType.MouseButton1 then
		souris = Vector2.new(input.Position.X, input.Position.Y)
	end
end)

local function contient(cadre, p)
	if not (typeof(cadre) == "Instance" and cadre:IsA("GuiObject") and cadre.Visible and cadre.Parent) then return false end
	local a, t = cadre.AbsolutePosition, cadre.AbsoluteSize
	return p.X >= a.X and p.X <= a.X + t.X and p.Y >= a.Y and p.Y <= a.Y + t.Y
end

local function dedans(boite, p)
	if type(boite) == "function" then boite = boite() end
	if type(boite) == "table" then
		for _, c in pairs(boite) do
			if contient(c, p) then return true end
		end
		return false
	end
	return contient(boite, p)
end

function M.brancher(voile, boite, agir)
	voile.Selectable = false -- manette : le voile ferme tout, il ne doit pas pouvoir être choisi (B ferme)
	return voile.Activated:Connect(function(input)
		if input then
			local fin = Vector2.new(input.Position.X, input.Position.Y)
			local debut = appuis[input] or (input.UserInputType == Enum.UserInputType.MouseButton1 and souris) or fin
			if dedans(boite, debut) or dedans(boite, fin) then return end
		end
		agir()
	end)
end

return M
