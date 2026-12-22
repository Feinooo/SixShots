--[[
	REQUIEM : installation dans Studio (mode Edit). À relancer seulement si on réimporte les modèles.

	Envois Open Cloud (créateur = 1582569757) :
	  - revolver : Sheriff_Requiem.fbx         -> modèle 135054429196917 -> ReplicatedStorage.SheriffMesh_Requiem
	  - cloche   : Requiem_ClocheFinisher.fbx  -> modèle 126633603307788 -> ReplicatedStorage.RequiemCloche
	  - cartes   : Couleur  86834537299930 · Metal    87776797356024 · Rugosite 88200935546241 ·
	               Normale 107508480192005 · Emissif 126491113409328
	  - sons (15):
	      RQ_Tir_Couche       = 120013108766078
	      RQ_Tir_Meca         = 83408071031715
	      RQ_Vide             = 79027570391374
	      RQ_Sortie           = 130380984938993
	      RQ_Recharge         = 101824801596112
	      RQ_Inspect          = 72861592193418
	      RQ_Attente_Appel    = 73941435308836
	      RQ_Attente_Lame     = 127575761525727
	      RQ_Kill_1           = 127048829057586
	      RQ_Kill_2           = 116552911547368
	      RQ_Kill_3           = 127858538096666
	      RQ_Kill_4           = 70884176299728
	      RQ_Kill_5           = 87371544012038
	      RQ_Finisher         = 109362847651444
	      RQ_Finisher_Special = 125127697084306
]]

local RS = game:GetService("ReplicatedStorage")

local function id(n) return "rbxassetid://" .. tostring(n) end

-- 1) Le Sheriff Légendaire REQUIEM
local m = RS:FindFirstChild("SheriffMesh_Requiem")
assert(m, "SheriffMesh_Requiem absent : insérer d'abord le modèle 135054429196917")
local pl = m:FindFirstChildOfClass("PackageLink")
if pl then pl:Destroy() end
m:SetAttribute("CouleursFixes", true)

local CARTES = {
	couleur = 86834537299930,
	metal   = 87776797356024,
	rugo    = 88200935546241,
	normale = 107508480192005,
	emissif = 126491113409328,
}
local AME_REPOS = Color3.fromRGB(116, 36, 255)
local AME_TEINTE = Color3.fromRGB(132, 46, 255)

local nbPBR, nbAme, nbMarq = 0, 0, 0
for _, c in ipairs(m:GetChildren()) do
	if c:IsA("MeshPart") then
		local nom = c.Name
		if nom:sub(1, 9) == "Marqueur_" then
			c.Transparency = 1
			c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = false, false, false, false
			nbMarq += 1
		elseif nom:sub(1, 4) == "Ame_" or nom == "Barillet_Ame" then
			local old = c:FindFirstChildOfClass("SurfaceAppearance")
			if old then old:Destroy() end
			c.Material = Enum.Material.Neon
			c.Color = AME_REPOS
			nbAme += 1
		else
			local sa = c:FindFirstChildOfClass("SurfaceAppearance") or Instance.new("SurfaceAppearance")
			sa.AlphaMode = Enum.AlphaMode.Opaque
			sa.ColorMap = id(CARTES.couleur)
			sa.MetalnessMap = id(CARTES.metal)
			sa.RoughnessMap = id(CARTES.rugo)
			sa.NormalMap = id(CARTES.normale)
			sa.EmissiveMaskContent = Content.fromUri(id(CARTES.emissif))
			sa.EmissiveStrength = 1.25
			sa.EmissiveTint = AME_TEINTE
			sa.Parent = c
			c.Color = Color3.new(1, 1, 1)
			nbPBR += 1
		end
	end
end

-- 2) La Cloche Sépulcrale du Finisher Spécial 5+ (« CATHÉDRALE DU REQUIEM »)
local cl = RS:FindFirstChild("RequiemCloche")
if cl then
	local plC = cl:FindFirstChildOfClass("PackageLink")
	if plC then plC:Destroy() end
	if cl:FindFirstChild("Cloche_Corps") then
		cl.PrimaryPart = cl.Cloche_Corps
	end
	for _, p in ipairs(cl:GetDescendants()) do
		if p:IsA("BasePart") then
			p.Anchored = true
			p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
			p.CastShadow = false
			local old = p:FindFirstChildOfClass("SurfaceAppearance")
			if old then old:Destroy() end
			if p.Name:sub(1, 9) == "Marqueur_" then
				p.Transparency = 1
			elseif p.Name == "Cloche_Runes" or p.Name == "Cloche_Battant" then
				p.Material = Enum.Material.Neon
				p.Color = Color3.fromRGB(142, 54, 255)
			elseif p.Name == "Cloche_Couronne" then
				p.Material = Enum.Material.Metal
				p.Color = Color3.fromRGB(168, 172, 192)
			else
				p.Material = Enum.Material.Metal
				p.Color = Color3.fromRGB(46, 44, 58)
			end
		end
	end
end

print(string.format("[REQUIEM] installé : %d PBR, %d Ame Neon, %d Marqueurs, Cloche=%s",
	nbPBR, nbAme, nbMarq, tostring(cl ~= nil)))
