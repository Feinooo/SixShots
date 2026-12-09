--[[
	SIX SHOTS — « WATER GUN » : réglage du modèle importé (à coller dans la BARRE DE COMMANDE de Studio, en mode Edit).

	À relancer seulement si on ré-importe blender/watergun/WaterGun_Jeu.fbx :
	  1. importer le FBX -> le Model doit s'appeler « SheriffMesh_WaterGun » et être dans ReplicatedStorage
	  2. mettre ci-dessous les 3 identifiants des textures (WG_Color / WG_Metalness / WG_Roughness)
	  3. coller ce script dans la barre de commande

	Ce qu'il fait : pose les matières de chaque pièce (le serveur les garde telles quelles grâce à l'attribut
	« CouleursFixes » du modèle) :
	  - Corps_Haut / Corps_Bas / Trigger / Pompe / Tambour : textures cuites dans Blender (SurfaceAppearance)
	  - Reservoir_Verre_G / D : verre transparent ; Eau_G_0..6 / Eau_D_0..6 : l'eau, une pièce par niveau
	    (le dégradé bleu est peint dans les sommets du maillage, la pièce reste blanche)
	  - Bulle_*, Capsule_*, Lueur_Corps, Eclat_Verre : néon ; Crete_Splash : éclaboussure translucide
]]
-- (modèle importé, version 4 du 2026-12-09 : asset 97812987971224)
local COULEUR, METAL, RUGOSITE = "rbxassetid://120365613235163", "rbxassetid://95149689994390", "rbxassetid://100576581965760"

local m = game.ReplicatedStorage:FindFirstChild("SheriffMesh_WaterGun")
assert(m, "SheriffMesh_WaterGun introuvable dans ReplicatedStorage")
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("PackageLink") then d:Destroy() end
end
m:SetAttribute("CouleursFixes", true)
local ATLAS = { Corps_Haut = true, Corps_Bas = true, Trigger = true, Pompe = true, Tambour = true }
local inconnus = {}
for _, p in ipairs(m:GetDescendants()) do
	if p:IsA("MeshPart") then
		local n = p.Name
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.TextureID = ""
		p.Reflectance = 0
		p.Transparency = 0
		for _, c in ipairs(p:GetChildren()) do c:Destroy() end
		if ATLAS[n] then
			p.Material = Enum.Material.SmoothPlastic
			p.Color = Color3.new(1, 1, 1)
			local sa = Instance.new("SurfaceAppearance")
			sa.Name = "WG_PBR"
			sa.ColorMap, sa.MetalnessMap, sa.RoughnessMap = COULEUR, METAL, RUGOSITE
			sa.Parent = p
		elseif n:find("^Reservoir_Verre") then
			p.Material = Enum.Material.Glass
			p.Color = Color3.fromRGB(214, 244, 255)
			p.Transparency = 0.74
			p.Reflectance = 0.14
		elseif n:find("^Eau_") then
			p.Material = Enum.Material.SmoothPlastic
			p.Color = Color3.new(1, 1, 1)
			p.Reflectance = 0.08
			-- arme vue par les autres joueurs : réservoir plein (le niveau qui baisse est joué dans la vue du tireur)
			p.Transparency = (n:match("_(%d)$") == "6") and 0 or 1
		elseif n:find("^Bulle_") then
			p.Material = Enum.Material.Neon
			p.Color = Color3.fromRGB(226, 250, 255)
		elseif n:find("^Capsule_") then
			p.Material = Enum.Material.Neon
			p.Color = Color3.fromRGB(0, 138, 232) -- (bleu profond : un cyan plus clair « brûle » en blanc à l'écran)
		elseif n:find("^Lueur") then
			p.Material = Enum.Material.Neon
			p.Color = Color3.fromRGB(24, 196, 255)
		elseif n:find("^Eclat") then
			p.Material = Enum.Material.Neon
			p.Color = Color3.new(1, 1, 1)
			p.Transparency = 0.45
		elseif n:find("^Crete") then
			p.Material = Enum.Material.Glass
			p.Color = Color3.fromRGB(64, 214, 255)
			p.Transparency = 0.3
			p.Reflectance = 0.1
		elseif n:find("^Marqueur") then
			p.Transparency = 1
		else
			table.insert(inconnus, n)
		end
	end
end
print("[WATER GUN] modèle réglé." .. (#inconnus > 0 and (" Pièces non reconnues : " .. table.concat(inconnus, ", ")) or ""))
