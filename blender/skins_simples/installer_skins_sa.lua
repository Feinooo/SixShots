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
	-- (2026-12-11) vieux camos RGX des caisses : enfin leurs propres textures (avant ils sortaient tous pareils en match)
	Tan = {
		Arme = { couleur = 102262092943635, metal = 97285243662062, rugo = 135251403956190, normale = 75239336439707 },
	},
	Arctic = {
		Arme = { couleur = 94541204792608, metal = 82655025268001, rugo = 88157352898929, normale = 97486454403144 },
	},
	Carbon = {
		Arme = { couleur = 81233021384781, metal = 83064463931486, rugo = 92396598665274, normale = 113097330429297 },
	},
	Heritage = {
		Arme = { couleur = 139836579658608, metal = 98550873401737, rugo = 124243017697284, normale = 132573199237251 },
	},
	Gold = {
		Arme = { couleur = 73362960098596, metal = 84889167189398, rugo = 82245426718523, normale = 138558505915539 },
	},
	Cyber = {
		Arme = { couleur = 112087533376079, metal = 134474064653500, rugo = 118705742013511, normale = 84573940642099,
			emissif = 110471089003562, force = 1.35, teinte = Color3.fromRGB(0, 200, 235) },
	},
	Void = {
		Arme = { couleur = 133832481384665, metal = 73826974292171, rugo = 134491009147180, normale = 107956779309705,
			emissif = 120786108661382, force = 2.2, teinte = Color3.fromRGB(200, 150, 255) },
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
