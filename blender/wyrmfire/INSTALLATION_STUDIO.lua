--[[
	WYRMFIRE : installation dans Studio (mode Edit), faite le 2026-12-11. À relancer seulement si on réimporte les modèles.

	Envois Open Cloud (créateur = le compte du user) :
	  - revolver   : Sheriff_Wyrmfire.fbx         -> modèle 115051406537070 -> ReplicatedStorage.SheriffMesh_Wyrmfire
	  - tête       : Wyrmfire_TeteFinisher.fbx    -> modèle 91843889007614  -> ReplicatedStorage.WyrmfireTete
	  - cartes     : Couleur 102855072311777 · Metal 109687863628202 · Rugosite 115156416412311 ·
	                 Normale 74835457244569 · Emissif 73546609437353
	Après insert_asset : retirer le PackageLink, puis lancer ce script (barre de commande ou execute_luau).

	Repères : Blender (x, y, z) -> Roblox (-x, z, y). La mâchoire s'ouvre vers le BAS avec un angle négatif autour
	du X de l'outil (SIGNE = -1 dans AnimsWyrmfire) : AngleOuvert = 45 (ouverte), AngleMax = 60.
]]

local RS = game:GetService("ReplicatedStorage")

-- 1) le revolver
local m = RS:FindFirstChild("SheriffMesh_Wyrmfire")
assert(m, "SheriffMesh_Wyrmfire absent : insérer d'abord le modèle 115051406537070")
local pl = m:FindFirstChildOfClass("PackageLink")
if pl then pl:Destroy() end
m:SetAttribute("CouleursFixes", true)

local function id(n) return "rbxassetid://" .. tostring(n) end
local CARTES = { couleur = 102855072311777, metal = 109687863628202, rugo = 115156416412311, normale = 74835457244569, emissif = 73546609437353 }
local LAVE = Color3.fromRGB(150, 40, 12) -- (AnimsWyrmfire la fait chauffer en jeu)
local YEUX = Color3.fromRGB(255, 150, 40)

for _, c in ipairs(m:GetChildren()) do
	if c:IsA("MeshPart") then
		local nom = c.Name
		if nom:sub(1, 9) == "Marqueur_" then
			c.Transparency = 1
			c.CanCollide, c.CanQuery, c.CanTouch = false, false, false
		elseif nom:sub(1, 5) == "Lave_" or nom == "Barillet_Lave" or nom == "Yeux" then
			local old = c:FindFirstChildOfClass("SurfaceAppearance")
			if old then old:Destroy() end
			c.Material = Enum.Material.Neon
			c.Color = (nom == "Yeux") and YEUX or LAVE
		else
			local sa = c:FindFirstChildOfClass("SurfaceAppearance") or Instance.new("SurfaceAppearance")
			sa.AlphaMode = Enum.AlphaMode.Opaque
			sa.ColorMap = id(CARTES.couleur)
			sa.MetalnessMap = id(CARTES.metal)
			sa.RoughnessMap = id(CARTES.rugo)
			sa.NormalMap = id(CARTES.normale)
			sa.EmissiveMaskContent = Content.fromUri(id(CARTES.emissif))
			sa.EmissiveStrength = 1.5
			sa.EmissiveTint = Color3.fromRGB(255, 110, 28)
			sa.Parent = c
			c.Color = Color3.new(1, 1, 1)
		end
	end
end
local axe = m:FindFirstChild("Marqueur_AxeMachoire")
if axe then
	axe:SetAttribute("AngleOuvert", 45)
	axe:SetAttribute("AngleMax", 60)
end

-- 2) la tête du finisher spécial (WYRM'S MAW)
local t = RS:FindFirstChild("WyrmfireTete")
if t then
	local plT = t:FindFirstChildOfClass("PackageLink")
	if plT then plT:Destroy() end
	t:SetAttribute("Museau", Vector3.new(0, 1, 0))
	t:SetAttribute("Dos", Vector3.new(0, 0, -1))
	t:SetAttribute("Longueur", 1.0)
	t:SetAttribute("AngleOuvert", 55)
	t:SetAttribute("AngleMax", 80)
	if t:FindFirstChild("Tete_Crane") then t.PrimaryPart = t.Tete_Crane end
	for _, p in ipairs(t:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored = true
			p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
			p.CastShadow = false
		end
	end
end

print("[WYRMFIRE] installé")
