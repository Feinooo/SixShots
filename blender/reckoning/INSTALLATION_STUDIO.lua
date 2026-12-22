--[[
	RECKONING : installation dans Studio (mode Edit), faite le 2026-12-22. À relancer seulement si on réimporte les modèles.

	Envois Open Cloud (créateur = le compte du user) :
	  - revolver : sheriff/Sheriff_Reckoning.fbx -> modèle 95608539081890 -> ReplicatedStorage.SheriffMesh_Reckoning
	  - effets   : effets/Reckoning_Effets.fbx   -> modèle 108535064819858 -> ReplicatedStorage.ReckoningEffets
	  - cartes   : Couleur 117921260091183 · Metal 121051935039423 · Rugosite 74333537761879 · Normale 138664990085892
	Après insert_asset (parent ReplicatedStorage) : lancer ce script (barre de commande ou execute_luau).

	Repères : Blender (x, y, z) -> outil (-x, z, y). Les paupières (AnimsReckoning.PAUPIERES) et le plan des yeux (PLAN_OEIL)
	viennent de sheriff/fiche.json : 0° = pose du modèle (à demi ouverte), angle positif = l'œil s'ouvre.
]]

local RS = game:GetService("ReplicatedStorage")
local function id(n) return "rbxassetid://" .. tostring(n) end

-- 1) le revolver
local CARTES = { couleur = 117921260091183, metal = 121051935039423, rugo = 74333537761879, normale = 138664990085892 }
local m = RS:FindFirstChild("SheriffMesh_Reckoning")
assert(m, "SheriffMesh_Reckoning absent : insérer d'abord le modèle 95608539081890")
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
		elseif nom:sub(1, 5) == "Iris_" or nom:sub(1, 6) == "Lueur_" then -- l'iris, la graduation de la lame, les fissures : néon (AnimsReckoning les fait vivre)
			c.Material = Enum.Material.Neon
			c.Color = Color3.fromRGB(150, 112, 52)
			if nom == "Lueur_Fissure" then c.Transparency = 1 end
		elseif nom:sub(1, 8) == "Pupille_" then
			c.Material = Enum.Material.SmoothPlastic
			c.Color = Color3.fromRGB(10, 8, 12)
		else
			local sa = c:FindFirstChildOfClass("SurfaceAppearance") or Instance.new("SurfaceAppearance")
			sa.AlphaMode = Enum.AlphaMode.Opaque
			sa.ColorMap = id(CARTES.couleur)
			sa.MetalnessMap = id(CARTES.metal)
			sa.RoughnessMap = id(CARTES.rugo)
			sa.NormalMap = id(CARTES.normale)
			sa.Parent = c
			task.wait(1.5) -- (30 SurfaceAppearance d'un coup dépassent la limite d'envoi « TexturePack » de Studio : erreur 429)
			c.Material = Enum.Material.SmoothPlastic
			c.Color = Color3.new(1, 1, 1)
		end
	end
end

-- 2) les objets du finisher (couleurs de sommet : la pièce doit rester blanche)
local e = RS:FindFirstChild("ReckoningEffets")
assert(e, "ReckoningEffets absent : insérer d'abord le modèle 108535064819858")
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

print("[RECKONING] installé")
