-- SIX SHOTS — installe les SurfaceAppearance des SKINS SIMPLES (docs/skins_simples/CONTRAT.md).
-- À lancer en mode EDIT dans Studio (barre de commande, ou execute_luau du MCP) : un script en jeu n'a pas le droit de
-- régler les cartes d'une SurfaceAppearance, le serveur ne fait que CLONER ces « modèles ».
-- Crée / met à jour ReplicatedStorage.SkinsSA.<Id>.Arme (atlas des 11 pièces texturées du RGX) et .Lame (plat de la
-- lame du couteau, facultatif). Les nombres sont des ID d'IMAGE (upload Open Cloud en assetType « Image »).
-- Pour ajouter un skin : une ligne de plus dans CARTES, relancer, puis la ligne SKINS côté serveur (AJOUTER_UN_SKIN.md).
local CARTES = {
	Sunset = {
		Arme = { couleur = 125940267054979, metal = 75666117713714, rugo = 134805865274009, normale = 108976923004157 },
	},
	Jade = {
		Arme = { couleur = 116617981743898, metal = 127469067965304, rugo = 78466973068120, normale = 124701777803042 },
	},
	Sakura = {
		Arme = { couleur = 95029891530735, metal = 124852540502762, rugo = 119542874936350, normale = 71202388636631 },
	},
	Damascus = {
		Arme = { couleur = 134060813129248, metal = 93587897607886, rugo = 94045199475528, normale = 88936655207968 },
		Lame = { couleur = 122146693028528, metal = 130692738597705, rugo = 94490357058588, normale = 98145889489409 },
	},
	Obsidian = {
		Arme = { couleur = 78951482705549, metal = 127787259589983, rugo = 116259059391330, normale = 80772813237980,
			emissif = 140659659382449, force = 1.6, teinte = Color3.fromRGB(230, 62, 12) },
		Lame = { couleur = 137633707659925, metal = 137458090398124, rugo = 106246660813426, normale = 99527423960188 },
	},
	CandyCane = {
		Arme = { couleur = 109219060453453, metal = 78082561451931, rugo = 100323580271359, normale = 123218890298712 },
		Lame = { couleur = 95981821090134, metal = 87800575025007, rugo = 108764220461793, normale = 86186312553173 },
	},
	Frostbite = {
		Arme = { couleur = 75659466026749, metal = 78534894410813, rugo = 126272841389854, normale = 102283502954980,
			emissif = 114886752249022, force = 1.5, teinte = Color3.fromRGB(70, 186, 235) },
		Lame = { couleur = 77471469450660, metal = 133270603663242, rugo = 78486527982888, normale = 125517307465620 },
	},
}

local RS = game:GetService("ReplicatedStorage")
local racine = RS:FindFirstChild("SkinsSA")
if not racine then
	racine = Instance.new("Folder")
	racine.Name = "SkinsSA"
	racine.Parent = RS
end
local function id(n)
	return n and ("rbxassetid://" .. tostring(n)) or ""
end
local faits = {}
for skin, sas in pairs(CARTES) do
	local d = racine:FindFirstChild(skin)
	if not d then
		d = Instance.new("Folder")
		d.Name = skin
		d.Parent = racine
	end
	for nom, c in pairs(sas) do
		local sa = d:FindFirstChild(nom)
		if not (sa and sa:IsA("SurfaceAppearance")) then
			if sa then sa:Destroy() end
			sa = Instance.new("SurfaceAppearance")
			sa.Name = nom
		end
		sa.AlphaMode = Enum.AlphaMode.Opaque
		sa.ColorMap = id(c.couleur)
		sa.MetalnessMap = id(c.metal)
		sa.RoughnessMap = id(c.rugo)
		sa.NormalMap = id(c.normale)
		if c.emissif then
			-- carte émissive (masque gris) : la braise / les veines brillent dans la couleur EmissiveTint
			sa.EmissiveMaskContent = Content.fromUri(id(c.emissif))
			sa.EmissiveStrength = c.force or 1
			sa.EmissiveTint = c.teinte or Color3.new(1, 1, 1)
		else
			sa.EmissiveMaskContent = Content.none
			sa.EmissiveStrength = 1
		end
		sa.Parent = d
		table.insert(faits, skin .. "." .. nom)
	end
end
print("[SkinsSA] installés : " .. table.concat(faits, ", "))
return table.concat(faits, ", ")
