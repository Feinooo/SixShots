--[[
	DAWNLOTUS : installation dans Studio (mode Edit), faite le 2026-12-22. À relancer seulement si on réimporte les modèles.

	Envois Open Cloud (créateur = le compte du user) :
	  - revolver : sheriff/Sheriff_Dawnlotus.fbx -> modèle 76431322422838 -> ReplicatedStorage.SheriffMesh_Dawnlotus
	  - effets   : effets/Dawnlotus_Effets.fbx   -> modèle 81592429850915 -> ReplicatedStorage.DawnlotusEffets
	  - cartes   : Couleur 109641350578231 · Metal 82404272118515 · Rugosite 133326716227833 · Normale 111433815381007
	Après insert_asset (parent ReplicatedStorage) : lancer ce script (barre de commande ou execute_luau).

	Repères : Blender (x, y, z) -> outil (-x, z, y). Les charnières des pétales (AnimsDawnlotus.PETALES, GOUTTE) viennent de
	sheriff/fiche.json : 0° = pose du modèle, angle positif = le pétale s'ouvre.
]]

local RS = game:GetService("ReplicatedStorage")
local function id(n) return "rbxassetid://" .. tostring(n) end

-- 1) le revolver
local CARTES = { couleur = 109641350578231, metal = 82404272118515, rugo = 133326716227833, normale = 111433815381007 }
local m = RS:FindFirstChild("SheriffMesh_Dawnlotus")
assert(m, "SheriffMesh_Dawnlotus absent : insérer d'abord le modèle 76431322422838")
local lien = m:FindFirstChildOfClass("PackageLink")
if lien then lien:Destroy() end
m:SetAttribute("CouleursFixes", true)
for _, c in ipairs(m:GetChildren()) do
	if c:IsA("MeshPart") then
		local nom = c.Name
		c.Anchored = true
		c.CanCollide, c.CanQuery, c.CanTouch = false, false, false
		if nom:sub(1, 9) == "Marqueur_" then
			c.Transparency = 1
		elseif nom:sub(1, 6) == "Coeur_" then -- le cœur des lotus : néon miel (AnimsDawnlotus le fait vivre)
			c.Material = Enum.Material.Neon
			c.Color = Color3.fromRGB(255, 200, 84)
		elseif nom == "Goutte" then -- la goutte de rosée
			c.Material = Enum.Material.Glass
			c.Color = Color3.fromRGB(150, 220, 236)
			c.Transparency = 0.25
		else
			local sa = c:FindFirstChildOfClass("SurfaceAppearance") or Instance.new("SurfaceAppearance")
			sa.AlphaMode = Enum.AlphaMode.Opaque
			sa.ColorMap = id(CARTES.couleur)
			sa.MetalnessMap = id(CARTES.metal)
			sa.RoughnessMap = id(CARTES.rugo)
			sa.NormalMap = id(CARTES.normale)
			sa.Parent = c
			c.Material = Enum.Material.SmoothPlastic
			c.Color = Color3.new(1, 1, 1)
		end
	end
end

-- 2) les objets du finisher (couleurs de sommet : la pièce doit rester blanche)
local e = RS:FindFirstChild("DawnlotusEffets")
assert(e, "DawnlotusEffets absent : insérer d'abord le modèle 81592429850915")
local lienE = e:FindFirstChildOfClass("PackageLink")
if lienE then lienE:Destroy() end
for _, p in ipairs(e:GetDescendants()) do
	if p:IsA("BasePart") then
		p.Anchored = true
		p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
		p.Color = Color3.new(1, 1, 1)
		p.Material = Enum.Material.SmoothPlastic
		if p.Name:sub(1, 9) == "Marqueur_" then p.Transparency = 1 end
	end
end

print("[DAWNLOTUS] installé")
