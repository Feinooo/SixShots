-- INSTALLEUR MAP SNOWGLOBE (généré par snowglobe_installer_gen.py) : Studio, mode Edit
-- Avant : insérer Map_Snowglobe.fbx (importé comme modèle) dans ServerStorage sous le nom « Map_Snowglobe »,
-- et remplacer les __ID_<famille>__ ci-dessous par les IDs des textures uploadées (textures/Snowglobe_<famille>.png).
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Snowglobe")
assert(src, "insérer d'abord le modèle dans ServerStorage sous le nom Map_Snowglobe")
local TEX = { neige = "rbxassetid://93782669281025", rouge = "rbxassetid://81704517715701", vert = "rbxassetid://85107754903872", bois = "rbxassetid://102517659862960", creme = "rbxassetid://86678761717209", sapin = "rbxassetid://104313385983702", glace = "rbxassetid://115357636757413", deco = "rbxassetid://89888773763305" }
-- relief (normal map OpenGL) : bardages rouge / vert et bois
local RELIEF = { rouge = "rbxassetid://114047670196546", vert = "rbxassetid://122531787297730", bois = "rbxassetid://120765828641990" }
for nom, id in TEX do assert(not string.find(id, "__ID_"), "ID d'image manquant pour " .. nom) end
for nom, id in RELIEF do assert(not string.find(id, "__ID_"), "ID d'image manquant pour " .. nom .. "_normal") end
-- teinte de chaque famille (SurfaceAppearance.Color) = celle du rendu Blender ; « deco » : atlas en vraies couleurs
local TEINTE = {
	neige = Color3.fromRGB(225, 234, 252),
	rouge = Color3.fromRGB(196, 40, 48),
	vert = Color3.fromRGB(38, 128, 78),
	bois = Color3.fromRGB(190, 128, 78),
	creme = Color3.fromRGB(244, 230, 204),
	sapin = Color3.fromRGB(44, 138, 80),
	glace = Color3.fromRGB(196, 228, 248),
	deco = Color3.fromRGB(255, 255, 255),
}
-- couleur des pièces de collision (éclats d'impact) : couleur moyenne vue à l'écran (texture x teinte)
local COULEUR_COL = {
	blanc = Color3.fromRGB(246, 248, 255),
	bois = Color3.fromRGB(176, 118, 72),
	brun = Color3.fromRGB(104, 64, 40),
	cadeau_B = Color3.fromRGB(246, 246, 250),
	cadeau_C = Color3.fromRGB(84, 160, 236),
	cadeau_O = Color3.fromRGB(234, 182, 70),
	cadeau_R = Color3.fromRGB(206, 36, 48),
	cadeau_S = Color3.fromRGB(230, 120, 128),
	cadeau_V = Color3.fromRGB(30, 132, 78),
	creme = Color3.fromRGB(235, 222, 197),
	neige = Color3.fromRGB(214, 223, 241),
	["or"] = Color3.fromRGB(226, 172, 62),
	rouge = Color3.fromRGB(181, 37, 44),
	rouge_fonce = Color3.fromRGB(150, 22, 34),
	sapin = Color3.fromRGB(31, 101, 56),
	vert = Color3.fromRGB(37, 123, 75),
}
local FAM = { Neige = "neige", Rouge = "rouge", Vert = "vert", Bois = "bois", Creme = "creme", Sapin = "sapin", Glace = "glace", Deco = "deco" }
-- MeshParts sans ombre portée : le sol et l'horizon (grandes dalles plates)
local SANS_OMBRE = { Neige_Centre = true, Neige_Horizon = true, Glace_Centre = true }

for _, d in src:GetDescendants() do
	if d:IsA("PackageLink") then d:Destroy() end
end
-- l'insertion peut poser le modèle tourné : on le remet droit, origine en (0, 0, 0), grâce aux marqueurs
-- (Blender X -> Roblox X, Blender Z -> haut, Blender Y -> Roblox -Z)
do
	local function pos(n) return src:FindFirstChild(n, true).Position end
	local o = pos("Marqueur_Origine")
	local F = CFrame.fromMatrix(o, (pos("Marqueur_X") - o).Unit, (pos("Marqueur_Z") - o).Unit, -(pos("Marqueur_Y") - o).Unit)
	src.WorldPivot = F
	src:PivotTo(CFrame.new())
end
-- marqueurs : vérifier l'axe (Blender (x, y, z) -> Roblox (x, z, -y)) et l'échelle (100 studs)
local mk = {}
for _, n in { "Marqueur_Origine", "Marqueur_X", "Marqueur_Y", "Marqueur_Z" } do
	local p = src:FindFirstChild(n, true)
	assert(p, n .. " manquant")
	mk[n] = p.Position
end
local O = mk.Marqueur_Origine
local ax, ay, az = mk.Marqueur_X - O, mk.Marqueur_Y - O, mk.Marqueur_Z - O
local rapport = string.format("X->%s  Y->%s  Z->%s", tostring(ax), tostring(ay), tostring(az))
assert((ax - Vector3.new(100, 0, 0)).Magnitude < 0.5 and (ay - Vector3.new(0, 0, -100)).Magnitude < 0.5
	and (az - Vector3.new(0, 50, 0)).Magnitude < 0.5, "axes/échelle inattendus : " .. rapport)
for _, n in { "Marqueur_Origine", "Marqueur_X", "Marqueur_Y", "Marqueur_Z" } do
	src:FindFirstChild(n, true):Destroy()
end

local map = Instance.new("Model")
map.Name = "MapSnowglobe"
local visuel = Instance.new("Folder"); visuel.Name = "Visuel"; visuel.Parent = map
local col = Instance.new("Folder"); col.Name = "Collisions"; col.Parent = map
local n = 0
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		local fam = FAM[string.match(p.Name, "^(%a+)_")]
		assert(fam, "famille inconnue : " .. p.Name)
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = not SANS_OMBRE[p.Name]
		p.Material = Enum.Material.SmoothPlastic
		p.Color = COULEUR_COL[fam] or TEINTE[fam]
		p.DoubleSided = false
		p:SetAttribute("Famille", fam)
		for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMap = TEX[fam]
		sa.Color = TEINTE[fam]
		if RELIEF[fam] then sa.NormalMap = RELIEF[fam] end
		sa.Parent = p
		p.Parent = visuel
		n += 1
	end
end
src:Destroy()

-- collisions invisibles (repère : origine de la map en O)
-- "b" boîte (+ angle ry en degrés autour de Y), "r" rampe (côté haut), "c" cylindre vertical, "s" boule
local DONNEES = {
{"b",{0,-1,-0},{208,2,208},"neige"},
{"c",{0,2,-0},{25.01,4,25.01},"bois"},
{"c",{0,7.75,-0},{22.33,7.5,22.33},"sapin"},
{"c",{0,13.25,-0},{15.259,3.5,15.259},"sapin"},
{"c",{0,17,-0},{17.623,4,17.623},"sapin"},
{"c",{0,21,-0},{13.262,4,13.262},"sapin"},
{"c",{0,25,-0},{14.202,4,14.202},"sapin"},
{"c",{0,29,-0},{10.004,4,10.004},"sapin"},
{"c",{0,33,-0},{9.256,4,9.256},"sapin"},
{"c",{0,38,-0},{3.967,6,3.967},"sapin"},
{"s",{0,44.4,-0},{5.2,5.2,5.2},"or"},
{"b",{10.331,2,-10.331},{5.2,4,5.2},"cadeau_R",45},
{"b",{6.654,1.3,-12.594},{3.2,2.6,3.2},"cadeau_B",45},
{"b",{-10.048,2,-10.048},{6,4,4.4},"cadeau_V",135},
{"b",{-6.937,1.2,-12.311},{3.2,2.4,3.2},"cadeau_O",135},
{"b",{16.971,1.8,-16.971},{17.082,3.6,0.8},"blanc",315},
{"b",{-16.971,1.8,-16.971},{17.082,3.6,0.8},"blanc",45},
{"s",{28,3.3,-28},{7.2,7.2,7.2},"rouge"},
{"s",{-28,3.3,-28},{7.2,7.2,7.2},"or"},
{"b",{-38,4,-40},{12,8,8},"bois"},
{"b",{-26,4,-40},{12,8,8},"rouge"},
{"b",{-14,4,-40},{12,8,8},"creme"},
{"b",{-2,4,-40},{12,8,8},"vert"},
{"b",{10,4,-40},{12,8,8},"bois"},
{"b",{-14,3.55,-35.55},{60,0.7,0.9},"bois"},
{"r",{-14,10.884,-38},{60,5.767,4},"neige","+y"},
{"r",{-14,10.884,-42},{60,5.767,4},"neige","-y"},
{"b",{40,4,-38},{8,8,12},"vert"},
{"b",{40,4,-26},{8,8,12},"bois"},
{"b",{40,4,-14},{8,8,12},"rouge"},
{"b",{40,4,-2},{8,8,12},"creme"},
{"b",{40,4,10},{8,8,12},"bois"},
{"b",{35.55,3.55,-14},{0.9,0.7,60},"bois"},
{"r",{38,10.884,-14},{4,5.767,60},"neige","+x"},
{"r",{42,10.884,-14},{4,5.767,60},"neige","-x"},
{"b",{-9,6,-69},{6,12,2},"rouge"},
{"b",{-11,6,-72.5},{2,12,5},"rouge"},
{"b",{-11,10,-78},{2,4,6},"rouge"},
{"b",{-11,6,-83.5},{2,12,5},"rouge"},
{"b",{-2,6,-87},{20,12,2},"rouge"},
{"b",{-2,10,-69},{8,4,2},"rouge"},
{"b",{5.5,6,-69},{7,12,2},"rouge"},
{"b",{12,10,-87},{8,4,2},"rouge"},
{"b",{12,2,-69},{6,4,2},"rouge"},
{"b",{12,10,-69},{6,4,2},"rouge"},
{"b",{18.5,6,-69},{7,12,2},"rouge"},
{"b",{26,6,-87},{20,12,2},"rouge"},
{"b",{26,10,-69},{8,4,2},"rouge"},
{"b",{33,6,-69},{6,12,2},"rouge"},
{"b",{35,6,-72.5},{2,12,5},"rouge"},
{"b",{35,10,-78},{2,4,6},"rouge"},
{"b",{35,6,-83.5},{2,12,5},"rouge"},
{"r",{12,16.6,-73},{48,9.2,10},"neige","+y"},
{"r",{12,16.6,-83},{48,9.2,10},"neige","-y"},
{"b",{12,11.5,-78},{44,1,16},"bois"},
{"b",{25.75,19.85,-81.75},{3.5,11.7,3.5},"creme"},
{"b",{12,1.8,-78},{12,3.6,5.2},"bois"},
{"b",{12,3.8,-78},{12.8,0.4,6},"bois"},
{"b",{12,4.7,-78},{12.8,1.4,6},"cadeau_R"},
{"b",{-5,3.5,-85.2},{10,7,1.6},"bois"},
{"b",{29,3.5,-85.2},{10,7,1.6},"bois"},
{"b",{-19.4,5.2,-54.5},{2.8,2.4,2.6},"cadeau_R",5},
{"b",{-19.6,5.6,-57.6},{3,3.2,2.6},"cadeau_C",354},
{"b",{-19.5,7.3,-56},{2.2,1.8,2.2},"cadeau_O",20},
{"b",{-23,5.1,-54.6},{2.6,2.2,2.4},"cadeau_B",350},
{"b",{-22.8,5.5,-57.5},{2.4,3,2.6},"cadeau_V",12},
{"c",{-28.2,7.2,-56},{3.4,6.4,3.4},"rouge"},
{"b",{-24.35,2,-56},{16.5,4,7.4},"rouge"},
{"b",{-34.4,3.2,-56},{3.6,6.4,7.4},"rouge"},
{"b",{-17.15,5,-56},{2.1,2,6},"rouge"},
{"b",{4,1.7,-57},{7,3.4,7},"bois"},
{"c",{4,7.2,-57},{7.04,7.6,7.04},"sapin"},
{"c",{4,12.7,-57},{3.96,3.4,3.96},"sapin"},
{"b",{19.4,5.2,54.5},{2.8,2.4,2.6},"cadeau_R",185},
{"b",{19.6,5.6,57.6},{3,3.2,2.6},"cadeau_C",174},
{"b",{19.5,8.1,56},{2.2,1.8,2.2},"cadeau_O",200},
{"b",{28.8,5.2,56},{3,2.4,3},"cadeau_B",180},
{"s",{24.6,6.2,56},{5.2,5.2,5.2},"rouge_fonce"},
{"c",{24.6,9.3,56},{2.4,2.6,2.4},"rouge_fonce"},
{"b",{24.35,2,56},{16.5,4,7.4},"rouge"},
{"b",{34.4,3.2,56},{3.6,6.4,7.4},"rouge"},
{"b",{17.15,5,56},{2.1,2,6},"rouge"},
{"b",{-56,5,-54},{16,10,20},"brun"},
{"c",{-58,17.441,-59},{1.8,7.1,1.8},"rouge"},
{"r",{-56,14.895,-49},{16,9.791,10},"blanc","+y"},
{"r",{-56,14.895,-59},{16,9.791,10},"blanc","-y"},
{"b",{-47.475,3.2,-50.4},{1.05,6.4,0.7},"blanc"},
{"b",{-47.475,3.2,-57.6},{1.05,6.4,0.7},"blanc"},
{"s",{-40.5,2.76,-66},{6.24,6.24,6.24},"neige"},
{"s",{-40.5,6.66,-66},{4.56,4.56,4.56},"neige"},
{"s",{-40.5,9.78,-66},{3.36,3.36,3.36},"neige"},
{"s",{-36,2.645,-77},{5.98,5.98,5.98},"neige"},
{"s",{-36,6.382,-77},{4.37,4.37,4.37},"neige"},
{"s",{-36,9.372,-77},{3.22,3.22,3.22},"neige"},
{"b",{-80,1.7,-82},{7,3.4,7},"bois"},
{"c",{-80,7.2,-82},{7.04,7.6,7.04},"sapin"},
{"c",{-80,12.7,-82},{3.96,3.4,3.96},"sapin"},
{"b",{-92,2,-70},{12,4,0.9},"bois"},
{"b",{-96,2,-92},{8,4,2},"neige"},
{"b",{-91,2,-88.5},{2,4,9},"neige"},
{"b",{-46,3,-94},{8,6,12},"cadeau_V"},
{"b",{-45.6,8.2,-93},{5.6,4.4,5.6},"cadeau_R",12},
{"b",{-46.4,7.5,-98.4},{4,3,3.6},"cadeau_S",354},
{"b",{-46,11.9,-93},{3.6,3,3.6},"cadeau_O",352},
{"b",{-84,2.5,-40},{8,5,8},"cadeau_B"},
{"b",{-83.6,6.8,-40.4},{4.8,3.6,4.8},"cadeau_R",15},
{"b",{14,2.5,-102},{12,5,4},"bois"},
{"b",{14,6.85,-102},{12.4,0.9,4.6},"neige"},
{"b",{8.3,5.7,-102},{0.6,1.4,4},"bois"},
{"b",{19.7,5.7,-102},{0.6,1.4,4},"bois"},
{"b",{58,4,-48},{12,8,8},"bois"},
{"b",{58,3.5,-43.55},{10.4,0.6,0.9},"bois"},
{"r",{58,10.5,-46},{12,5,4},"neige","+y"},
{"r",{58,10.5,-50},{12,5,4},"neige","-y"},
{"b",{48,3,-56},{8,6,8},"cadeau_O"},
{"b",{48.4,8,-55.6},{5.6,4,5.6},"cadeau_V",346},
{"b",{47.6,11.4,-56.2},{3.4,2.8,3.4},"cadeau_C",10},
{"s",{85,2.3,-62},{5.2,5.2,5.2},"neige"},
{"s",{85,5.55,-62},{3.8,3.8,3.8},"neige"},
{"s",{85,8.15,-62},{2.8,2.8,2.8},"neige"},
{"b",{66,4,-64},{8,8,12},"bois"},
{"b",{61.55,3.5,-64},{0.9,0.6,10.4},"bois"},
{"r",{64,10.5,-64},{4,5,12},"neige","+x"},
{"r",{68,10.5,-64},{4,5,12},"neige","-x"},
{"b",{56,4,-94},{8,8,12},"bois"},
{"b",{51.55,3.5,-94},{0.9,0.6,10.4},"bois"},
{"r",{54,10.5,-94},{4,5,12},"neige","+x"},
{"r",{58,10.5,-94},{4,5,12},"neige","-x"},
{"b",{96,4,-0},{16,8,64},"neige"},
{"r",{96,4,-44},{16,8,24},"neige","-y"},
{"b",{89.4,9.3,19},{0.9,2.6,24},"bois"},
{"b",{89.4,9.3,-19},{0.9,2.6,24},"bois"},
{"b",{97.225,9.3,31},{14.75,2.6,0.9},"bois"},
{"s",{97,10.3,21},{5.2,5.2,5.2},"neige"},
{"s",{97,13.55,21},{3.8,3.8,3.8},"neige"},
{"s",{97,16.15,21},{2.8,2.8,2.8},"neige"},
{"b",{48,4,-18},{8,8,12},"bois"},
{"b",{52.45,3.5,-18},{0.9,0.6,10.4},"bois"},
{"r",{50,10.5,-18},{4,5,12},"neige","-x"},
{"r",{46,10.5,-18},{4,5,12},"neige","+x"},
{"b",{61,3,6},{8,6,8},"cadeau_S"},
{"b",{61.4,8.2,6.4},{5.4,4.4,5.4},"cadeau_B",18},
{"b",{70,3,26},{8,6,8},"cadeau_C"},
{"b",{70,8.5,26},{6,5,6},"cadeau_R",14},
{"b",{70,12.8,26},{4,3.6,4},"cadeau_V",350},
{"b",{75,4,-6},{12,8,8},"bois"},
{"b",{75,3.5,-1.55},{10.4,0.6,0.9},"bois"},
{"r",{75,10.5,-4},{12,5,4},"neige","+y"},
{"r",{75,10.5,-8},{12,5,4},"neige","-y"},
{"s",{76,2.99,-32},{6.76,6.76,6.76},"neige"},
{"s",{76,7.215,-32},{4.94,4.94,4.94},"neige"},
{"s",{76,10.595,-32},{3.64,3.64,3.64},"neige"},
{"b",{84,3,-20},{8,6,8},"cadeau_R"},
{"b",{84.4,7.7,-19.6},{4.6,3.4,4.6},"cadeau_C",20},
{"b",{62,2,-24},{2.4,4,12},"bois"},
{"b",{62,5.85,-24},{3,0.9,12.4},"neige"},
{"b",{62,4.7,-18.3},{2.4,1.4,0.6},"bois"},
{"b",{62,4.7,-29.7},{2.4,1.4,0.6},"bois"},
{"b",{-90,8,-110},{28,16,12},"creme"},
{"b",{-64,9,-110},{24,18,12},"rouge"},
{"b",{-38,7,-110},{28,14,12},"creme"},
{"b",{-14,9,-110},{20,18,12},"vert"},
{"b",{10,8,-110},{28,16,12},"bois"},
{"b",{36,9,-110},{24,18,12},"creme"},
{"b",{62,8,-110},{28,16,12},"rouge"},
{"b",{90,7,-110},{28,14,12},"vert"},
{"b",{110,8,-92},{12,16,24},"vert"},
{"b",{110,9,-66},{12,18,28},"creme"},
{"b",{110,7,-42},{12,14,20},"rouge"},
{"b",{110,8,-16},{12,16,32},"creme"},
{"b",{110,9,14},{12,18,28},"bois"},
{"b",{110,8,40},{12,16,24},"rouge"},
{"b",{110,7,66},{12,14,28},"creme"},
{"b",{110,9,92},{12,18,24},"vert"},
{"b",{-76,5.5,-103.3},{1,11,1.4},"blanc"},
{"b",{-76,10.325,-100.1},{1.4,4.55,1.4},"or"},
{"b",{48,5.5,-103.3},{1,11,1.4},"blanc"},
{"b",{48,10.325,-100.1},{1.4,4.55,1.4},"or"},
{"b",{103.3,5.5,-80},{1.4,11,1},"blanc"},
{"b",{100.1,10.325,-80},{1.4,4.55,1.4},"or"},
{"b",{103.3,5.5,80},{1.4,11,1},"blanc"},
{"b",{100.1,10.325,80},{1.4,4.55,1.4},"or"},
{"b",{-10.331,2,10.331},{5.2,4,5.2},"cadeau_R",45},
{"b",{-6.654,1.3,12.594},{3.2,2.6,3.2},"cadeau_B",45},
{"b",{10.048,2,10.048},{6,4,4.4},"cadeau_V",135},
{"b",{6.937,1.2,12.311},{3.2,2.4,3.2},"cadeau_O",135},
{"b",{-16.971,1.8,16.971},{17.082,3.6,0.8},"blanc",315},
{"b",{16.971,1.8,16.971},{17.082,3.6,0.8},"blanc",45},
{"s",{-28,3.3,28},{7.2,7.2,7.2},"rouge"},
{"s",{28,3.3,28},{7.2,7.2,7.2},"or"},
{"b",{38,4,40},{12,8,8},"bois"},
{"b",{26,4,40},{12,8,8},"vert"},
{"b",{14,4,40},{12,8,8},"creme"},
{"b",{2,4,40},{12,8,8},"rouge"},
{"b",{-10,4,40},{12,8,8},"bois"},
{"b",{14,3.55,35.55},{60,0.7,0.9},"bois"},
{"r",{14,10.884,38},{60,5.767,4},"neige","-y"},
{"r",{14,10.884,42},{60,5.767,4},"neige","+y"},
{"b",{-40,4,38},{8,8,12},"rouge"},
{"b",{-40,4,26},{8,8,12},"bois"},
{"b",{-40,4,14},{8,8,12},"vert"},
{"b",{-40,4,2},{8,8,12},"creme"},
{"b",{-40,4,-10},{8,8,12},"bois"},
{"b",{-35.55,3.55,14},{0.9,0.7,60},"bois"},
{"r",{-38,10.884,14},{4,5.767,60},"neige","-x"},
{"r",{-42,10.884,14},{4,5.767,60},"neige","+x"},
{"b",{9,6,69},{6,12,2},"vert"},
{"b",{11,6,72.5},{2,12,5},"vert"},
{"b",{11,10,78},{2,4,6},"vert"},
{"b",{11,6,83.5},{2,12,5},"vert"},
{"b",{2,6,87},{20,12,2},"vert"},
{"b",{2,10,69},{8,4,2},"vert"},
{"b",{-5.5,6,69},{7,12,2},"vert"},
{"b",{-12,10,87},{8,4,2},"vert"},
{"b",{-12,2,69},{6,4,2},"vert"},
{"b",{-12,10,69},{6,4,2},"vert"},
{"b",{-18.5,6,69},{7,12,2},"vert"},
{"b",{-26,6,87},{20,12,2},"vert"},
{"b",{-26,10,69},{8,4,2},"vert"},
{"b",{-33,6,69},{6,12,2},"vert"},
{"b",{-35,6,72.5},{2,12,5},"vert"},
{"b",{-35,10,78},{2,4,6},"vert"},
{"b",{-35,6,83.5},{2,12,5},"vert"},
{"r",{-12,16.6,73},{48,9.2,10},"neige","-y"},
{"r",{-12,16.6,83},{48,9.2,10},"neige","+y"},
{"b",{-12,11.5,78},{44,1,16},"bois"},
{"b",{-25.75,19.85,81.75},{3.5,11.7,3.5},"creme"},
{"b",{-12,1.8,78},{12,3.6,5.2},"bois"},
{"b",{-12,3.8,78},{12.8,0.4,6},"bois"},
{"b",{-12,4.7,78},{12.8,1.4,6},"cadeau_R"},
{"b",{5,3.5,85.2},{10,7,1.6},"bois"},
{"b",{-29,3.5,85.2},{10,7,1.6},"bois"},
{"b",{-4,1.7,57},{7,3.4,7},"bois"},
{"c",{-4,7.2,57},{7.04,7.6,7.04},"sapin"},
{"c",{-4,12.7,57},{3.96,3.4,3.96},"sapin"},
{"b",{56,5,54},{16,10,20},"brun"},
{"c",{58,17.441,59},{1.8,7.1,1.8},"rouge"},
{"r",{56,14.895,49},{16,9.791,10},"blanc","-y"},
{"r",{56,14.895,59},{16,9.791,10},"blanc","+y"},
{"b",{47.475,3.2,50.4},{1.05,6.4,0.7},"blanc"},
{"b",{47.475,3.2,57.6},{1.05,6.4,0.7},"blanc"},
{"s",{40.5,2.76,66},{6.24,6.24,6.24},"neige"},
{"s",{40.5,6.66,66},{4.56,4.56,4.56},"neige"},
{"s",{40.5,9.78,66},{3.36,3.36,3.36},"neige"},
{"s",{36,2.645,77},{5.98,5.98,5.98},"neige"},
{"s",{36,6.382,77},{4.37,4.37,4.37},"neige"},
{"s",{36,9.372,77},{3.22,3.22,3.22},"neige"},
{"b",{80,1.7,82},{7,3.4,7},"bois"},
{"c",{80,7.2,82},{7.04,7.6,7.04},"sapin"},
{"c",{80,12.7,82},{3.96,3.4,3.96},"sapin"},
{"b",{92,2,70},{12,4,0.9},"bois"},
{"b",{96,2,92},{8,4,2},"neige"},
{"b",{91,2,88.5},{2,4,9},"neige"},
{"b",{46,3,94},{8,6,12},"cadeau_V"},
{"b",{45.6,8.2,93},{5.6,4.4,5.6},"cadeau_R",12},
{"b",{46.4,7.5,98.4},{4,3,3.6},"cadeau_S",354},
{"b",{46,11.9,93},{3.6,3,3.6},"cadeau_O",352},
{"b",{84,2.5,40},{8,5,8},"cadeau_B"},
{"b",{83.6,6.8,40.4},{4.8,3.6,4.8},"cadeau_R",15},
{"b",{-14,2.5,102},{12,5,4},"bois"},
{"b",{-14,6.85,102},{12.4,0.9,4.6},"neige"},
{"b",{-8.3,5.7,102},{0.6,1.4,4},"bois"},
{"b",{-19.7,5.7,102},{0.6,1.4,4},"bois"},
{"b",{-58,4,48},{12,8,8},"bois"},
{"b",{-58,3.5,43.55},{10.4,0.6,0.9},"bois"},
{"r",{-58,10.5,46},{12,5,4},"neige","-y"},
{"r",{-58,10.5,50},{12,5,4},"neige","+y"},
{"b",{-48,3,56},{8,6,8},"cadeau_O"},
{"b",{-48.4,8,55.6},{5.6,4,5.6},"cadeau_V",346},
{"b",{-47.6,11.4,56.2},{3.4,2.8,3.4},"cadeau_C",10},
{"s",{-85,2.3,62},{5.2,5.2,5.2},"neige"},
{"s",{-85,5.55,62},{3.8,3.8,3.8},"neige"},
{"s",{-85,8.15,62},{2.8,2.8,2.8},"neige"},
{"b",{-66,4,64},{8,8,12},"bois"},
{"b",{-61.55,3.5,64},{0.9,0.6,10.4},"bois"},
{"r",{-64,10.5,64},{4,5,12},"neige","-x"},
{"r",{-68,10.5,64},{4,5,12},"neige","+x"},
{"b",{-56,4,94},{8,8,12},"bois"},
{"b",{-51.55,3.5,94},{0.9,0.6,10.4},"bois"},
{"r",{-54,10.5,94},{4,5,12},"neige","-x"},
{"r",{-58,10.5,94},{4,5,12},"neige","+x"},
{"b",{-96,4,-0},{16,8,64},"neige"},
{"r",{-96,4,44},{16,8,24},"neige","+y"},
{"b",{-89.4,9.3,-19},{0.9,2.6,24},"bois"},
{"b",{-89.4,9.3,19},{0.9,2.6,24},"bois"},
{"b",{-97.225,9.3,-31},{14.75,2.6,0.9},"bois"},
{"s",{-97,10.3,-21},{5.2,5.2,5.2},"neige"},
{"s",{-97,13.55,-21},{3.8,3.8,3.8},"neige"},
{"s",{-97,16.15,-21},{2.8,2.8,2.8},"neige"},
{"b",{-48,4,18},{8,8,12},"bois"},
{"b",{-52.45,3.5,18},{0.9,0.6,10.4},"bois"},
{"r",{-50,10.5,18},{4,5,12},"neige","+x"},
{"r",{-46,10.5,18},{4,5,12},"neige","-x"},
{"b",{-61,3,-6},{8,6,8},"cadeau_S"},
{"b",{-61.4,8.2,-6.4},{5.4,4.4,5.4},"cadeau_B",18},
{"b",{-70,3,-26},{8,6,8},"cadeau_C"},
{"b",{-70,8.5,-26},{6,5,6},"cadeau_R",14},
{"b",{-70,12.8,-26},{4,3.6,4},"cadeau_V",350},
{"b",{-75,4,6},{12,8,8},"bois"},
{"b",{-75,3.5,1.55},{10.4,0.6,0.9},"bois"},
{"r",{-75,10.5,4},{12,5,4},"neige","-y"},
{"r",{-75,10.5,8},{12,5,4},"neige","+y"},
{"s",{-76,2.99,32},{6.76,6.76,6.76},"neige"},
{"s",{-76,7.215,32},{4.94,4.94,4.94},"neige"},
{"s",{-76,10.595,32},{3.64,3.64,3.64},"neige"},
{"b",{-84,3,20},{8,6,8},"cadeau_R"},
{"b",{-84.4,7.7,19.6},{4.6,3.4,4.6},"cadeau_C",20},
{"b",{-62,2,24},{2.4,4,12},"bois"},
{"b",{-62,5.85,24},{3,0.9,12.4},"neige"},
{"b",{-62,4.7,18.3},{2.4,1.4,0.6},"bois"},
{"b",{-62,4.7,29.7},{2.4,1.4,0.6},"bois"},
{"b",{90,8,110},{28,16,12},"creme"},
{"b",{64,9,110},{24,18,12},"vert"},
{"b",{38,7,110},{28,14,12},"creme"},
{"b",{14,9,110},{20,18,12},"rouge"},
{"b",{-10,8,110},{28,16,12},"bois"},
{"b",{-36,9,110},{24,18,12},"creme"},
{"b",{-62,8,110},{28,16,12},"vert"},
{"b",{-90,7,110},{28,14,12},"rouge"},
{"b",{-110,8,92},{12,16,24},"rouge"},
{"b",{-110,9,66},{12,18,28},"creme"},
{"b",{-110,7,42},{12,14,20},"vert"},
{"b",{-110,8,16},{12,16,32},"creme"},
{"b",{-110,9,-14},{12,18,28},"bois"},
{"b",{-110,8,-40},{12,16,24},"vert"},
{"b",{-110,7,-66},{12,14,28},"creme"},
{"b",{-110,9,-92},{12,18,24},"rouge"},
{"b",{76,5.5,103.3},{1,11,1.4},"blanc"},
{"b",{76,10.325,100.1},{1.4,4.55,1.4},"or"},
{"b",{-48,5.5,103.3},{1,11,1.4},"blanc"},
{"b",{-48,10.325,100.1},{1.4,4.55,1.4},"or"},
{"b",{-103.3,5.5,80},{1.4,11,1},"blanc"},
{"b",{-100.1,10.325,80},{1.4,4.55,1.4},"or"},
{"b",{-103.3,5.5,-80},{1.4,11,1},"blanc"},
{"b",{-100.1,10.325,-80},{1.4,4.55,1.4},"or"}
}
local DIR = { ["+x"] = Vector3.new(1, 0, 0), ["-x"] = Vector3.new(-1, 0, 0), ["+y"] = Vector3.new(0, 0, -1), ["-y"] = Vector3.new(0, 0, 1) }
local nb, nr, nc, ns = 0, 0, 0, 0
for _, e in DONNEES do
	local c, s, fam = Vector3.new(table.unpack(e[2])), e[3], e[4]
	local p
	if e[1] == "b" then
		p = Instance.new("Part")
		p.Size = Vector3.new(s[1], s[2], s[3])
		p.CFrame = CFrame.new(O + c) * CFrame.Angles(0, math.rad(e[5] or 0), 0)
		nb += 1
	elseif e[1] == "r" then
		-- WedgePart : monte vers +Z local -> on tourne +Z local vers le côté haut
		p = Instance.new("WedgePart")
		local d = DIR[e[5]]
		local long = (math.abs(d.X) > 0) and s[1] or s[3]
		local large = (math.abs(d.X) > 0) and s[3] or s[1]
		p.Size = Vector3.new(large, s[2], long)
		p.CFrame = CFrame.lookAt(O + c, O + c - d)   -- LookVector = -d, donc +Z local = d
		nr += 1
	elseif e[1] == "c" then
		-- cylindre Roblox : axe le long de X local -> on le couche sur Y
		p = Instance.new("Part")
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(s[2], s[1], s[3])
		p.CFrame = CFrame.new(O + c) * CFrame.Angles(0, 0, math.pi / 2)
		nc += 1
	else
		p = Instance.new("Part")
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.new(s[1], s[1], s[1])
		p.CFrame = CFrame.new(O + c)
		ns += 1
	end
	p.Name = "Col_" .. fam
	p.Anchored = true
	p.CanCollide = true
	p.CanQuery = true
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Material = Enum.Material.SmoothPlastic
	p.Color = COULEUR_COL[fam] or Color3.new(1, 1, 1)   -- couleur des éclats d'impact éventuels
	p:SetAttribute("Famille", fam)
	p.Parent = col
end
map.WorldPivot = CFrame.new(O)
local ancien = SS:FindFirstChild("MapSnowglobe")
if ancien then ancien.Name = "MapSnowglobe_ancien" end
map.Parent = SS
return string.format("MapSnowglobe : %d MeshParts, %d boîtes, %d rampes, %d cylindres, %d boules ; %s ; origine %s",
	n, nb, nr, nc, ns, rapport, tostring(O))
