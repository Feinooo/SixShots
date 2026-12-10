-- INSTALLEUR MAP VERTEX (généré par vertex_installer_gen.py) : Studio, mode Edit
-- Même DA que GRIDLOCK : mêmes images (IDs de GRIDLOCK) et mêmes teintes.
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Vertex")
assert(src, "insérer d'abord le modèle dans ServerStorage sous le nom Map_Vertex")
local TEX = { sol = "rbxassetid://137837774134668", bleu = "rbxassetid://109731399312651", orange = "rbxassetid://105414216855619", mur = "rbxassetid://111471146470267", caisse = "rbxassetid://92499916364706" }
-- relief (normal map OpenGL) : seulement les caisses en bois
local RELIEF = { caisse = "rbxassetid://123589441375235" }
-- teinte de chaque famille (SurfaceAppearance.Color) : celles de GRIDLOCK, réglées en Play le 2026-12-09
local TEINTE = {
	sol = Color3.fromRGB(165, 190, 255), mur = Color3.fromRGB(156, 180, 255),
	bleu = Color3.fromRGB(62, 130, 255), orange = Color3.fromRGB(255, 121, 38),
	-- caisses : couleurs RÉELLES dans la texture (bois peint orange + clous acier) => teinte blanche
	caisse = Color3.new(1, 1, 1),
}
-- couleur des pièces de collision (éclats d'impact) : celle qu'on voit à l'écran
local COULEUR_COL = { caisse = Color3.fromRGB(248, 124, 40) }
local FAM = { Sol = "sol", Mur = "mur", Bleu = "bleu", Orange = "orange", Caisse = "caisse" }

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
map.Name = "MapVertex"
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
		p.CastShadow = fam ~= "sol"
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
local DONNEES = {
{"r",{0,-2,-30},{8,4,12},"sol","+y"},
{"r",{-30,-2,0},{12,4,8},"sol","-x"},
{"r",{0,-2,30},{8,4,12},"sol","-y"},
{"r",{30,-2,0},{12,4,8},"sol","+x"},
{"b",{0,-3,70},{208,6,68},"sol"},
{"b",{-54,-3,32},{100,6,8},"sol"},
{"b",{-66,-3,16},{76,6,24},"sol"},
{"b",{-70,-3,0},{68,6,8},"sol"},
{"b",{-66,-3,-16},{76,6,24},"sol"},
{"b",{-54,-3,-32},{100,6,8},"sol"},
{"b",{0,-3,-70},{208,6,68},"sol"},
{"b",{0,-5,0},{72,2,8},"sol"},
{"b",{0,-5,16},{56,2,24},"sol"},
{"b",{0,-5,-16},{56,2,24},"sol"},
{"b",{0,-5,32},{8,2,8},"sol"},
{"b",{0,-5,-32},{8,2,8},"sol"},
{"b",{54,-3,32},{100,6,8},"sol"},
{"b",{54,-3,-32},{100,6,8},"sol"},
{"b",{66,-3,16},{76,6,24},"sol"},
{"b",{66,-3,-16},{76,6,24},"sol"},
{"b",{70,-3,0},{68,6,8},"sol"},
{"b",{-16,-2,26},{24,4,4},"bleu"},
{"b",{-26,-2,14},{4,4,20},"bleu"},
{"b",{-26,-2,-14},{4,4,20},"bleu"},
{"b",{-16,-2,-26},{24,4,4},"bleu"},
{"b",{16,-2,26},{24,4,4},"bleu"},
{"b",{16,-2,-26},{24,4,4},"bleu"},
{"b",{26,-2,14},{4,4,20},"bleu"},
{"b",{26,-2,-14},{4,4,20},"bleu"},
{"b",{0,14,106},{216,28,4},"mur"},
{"b",{-106,14,0},{4,28,208},"mur"},
{"b",{0,14,-106},{216,28,4},"mur"},
{"b",{106,14,0},{4,28,208},"mur"},
{"b",{0,4,0},{8,16,8},"bleu"},
{"b",{0,14,0},{8,4,8},"orange"},
{"b",{16,-2,-18},{8,4,4},"bleu"},
{"b",{18,-2,-14},{4,4,4},"bleu"},
{"b",{16.5,1.25,-24.5},{17,2.5,1},"orange"},
{"b",{24.5,1.25,-16},{1,2.5,16},"orange"},
{"b",{44,4,-44},{16,8,16},"bleu"},
{"b",{50,2,-54},{12,4,4},"bleu"},
{"b",{54,2,-48},{4,4,8},"bleu"},
{"b",{44,9.25,-36.5},{16,2.5,1},"orange"},
{"b",{36.5,9.25,-44.5},{1,2.5,15},"orange"},
{"b",{0,4,-70},{24,8,12},"bleu"},
{"b",{0,2,-62},{40,4,4},"bleu"},
{"b",{-16,2,-70},{8,4,12},"bleu"},
{"b",{0,2,-78},{40,4,4},"bleu"},
{"b",{16,2,-70},{8,4,12},"bleu"},
{"b",{0,9.25,-64.5},{24,2.5,1},"orange"},
{"b",{96,4,-96},{16,8,16},"bleu"},
{"b",{92,2,-84},{24,4,8},"bleu"},
{"b",{84,2,-96},{8,4,16},"bleu"},
{"b",{92,9.25,-88.5},{8,2.5,1},"orange"},
{"b",{88.5,9.25,-92.5},{1,2.5,7},"orange"},
{"b",{-22,2,-42},{20,4,4},"bleu"},
{"b",{22,2,-42},{20,4,4},"bleu"},
{"b",{-46,4,-92},{4,8,24},"bleu"},
{"b",{-74,2,-52},{4,4,16},"bleu"},
{"b",{-30,2,-66},{12,4,4},"bleu"},
{"b",{46,4,-92},{4,8,24},"bleu"},
{"b",{74,2,-52},{4,4,16},"bleu"},
{"b",{30,2,-66},{12,4,4},"bleu"},
{"b",{58,2,-82},{4,4,4},"caisse"},
{"b",{62,2,-82},{4,4,4},"caisse"},
{"b",{-62,2,-66},{4,4,4},"caisse"},
{"b",{-58,2,-66},{4,4,4},"caisse"},
{"b",{-18,-2,-14},{4,4,4},"bleu"},
{"b",{-16,-2,-18},{8,4,4},"bleu"},
{"b",{-16,-2,18},{8,4,4},"bleu"},
{"b",{-18,-2,14},{4,4,4},"bleu"},
{"b",{16,-2,18},{8,4,4},"bleu"},
{"b",{18,-2,14},{4,4,4},"bleu"},
{"b",{-24.5,1.25,-16},{1,2.5,16},"orange"},
{"b",{-16.5,1.25,-24.5},{17,2.5,1},"orange"},
{"b",{-16.5,1.25,24.5},{17,2.5,1},"orange"},
{"b",{-24.5,1.25,16},{1,2.5,16},"orange"},
{"b",{16.5,1.25,24.5},{17,2.5,1},"orange"},
{"b",{24.5,1.25,16},{1,2.5,16},"orange"},
{"b",{-44,4,-44},{16,8,16},"bleu"},
{"b",{-44,4,44},{16,8,16},"bleu"},
{"b",{44,4,44},{16,8,16},"bleu"},
{"b",{-54,2,-48},{4,4,8},"bleu"},
{"b",{-50,2,-54},{12,4,4},"bleu"},
{"b",{-50,2,54},{12,4,4},"bleu"},
{"b",{-54,2,48},{4,4,8},"bleu"},
{"b",{50,2,54},{12,4,4},"bleu"},
{"b",{54,2,48},{4,4,8},"bleu"},
{"b",{-44,9.25,-36.5},{16,2.5,1},"orange"},
{"b",{-36.5,9.25,-44.5},{1,2.5,15},"orange"},
{"b",{-44,9.25,36.5},{16,2.5,1},"orange"},
{"b",{-36.5,9.25,44.5},{1,2.5,15},"orange"},
{"b",{36.5,9.25,44.5},{1,2.5,15},"orange"},
{"b",{44,9.25,36.5},{16,2.5,1},"orange"},
{"b",{-70,4,0},{12,8,24},"bleu"},
{"b",{0,4,70},{24,8,12},"bleu"},
{"b",{70,4,0},{12,8,24},"bleu"},
{"b",{-70,2,16},{20,4,8},"bleu"},
{"b",{-78,2,0},{4,4,24},"bleu"},
{"b",{-70,2,-16},{20,4,8},"bleu"},
{"b",{-62,2,0},{4,4,24},"bleu"},
{"b",{0,2,78},{40,4,4},"bleu"},
{"b",{-16,2,70},{8,4,12},"bleu"},
{"b",{0,2,62},{40,4,4},"bleu"},
{"b",{16,2,70},{8,4,12},"bleu"},
{"b",{70,2,16},{20,4,8},"bleu"},
{"b",{62,2,0},{4,4,24},"bleu"},
{"b",{70,2,-16},{20,4,8},"bleu"},
{"b",{78,2,0},{4,4,24},"bleu"},
{"b",{-64.5,9.25,0},{1,2.5,24},"orange"},
{"b",{0,9.25,64.5},{24,2.5,1},"orange"},
{"b",{64.5,9.25,0},{1,2.5,24},"orange"},
{"b",{-96,4,-96},{16,8,16},"bleu"},
{"b",{-96,4,96},{16,8,16},"bleu"},
{"b",{96,4,96},{16,8,16},"bleu"},
{"b",{-92,2,-84},{24,4,8},"bleu"},
{"b",{-84,2,-96},{8,4,16},"bleu"},
{"b",{-92,2,84},{24,4,8},"bleu"},
{"b",{-84,2,96},{8,4,16},"bleu"},
{"b",{84,2,96},{8,4,16},"bleu"},
{"b",{92,2,84},{24,4,8},"bleu"},
{"b",{-92,9.25,-88.5},{8,2.5,1},"orange"},
{"b",{-88.5,9.25,-92.5},{1,2.5,7},"orange"},
{"b",{-92,9.25,88.5},{8,2.5,1},"orange"},
{"b",{-88.5,9.25,92.5},{1,2.5,7},"orange"},
{"b",{88.5,9.25,92.5},{1,2.5,7},"orange"},
{"b",{92,9.25,88.5},{8,2.5,1},"orange"},
{"b",{-42,2,22},{4,4,20},"bleu"},
{"b",{22,2,42},{20,4,4},"bleu"},
{"b",{42,2,-22},{4,4,20},"bleu"},
{"b",{-42,2,-22},{4,4,20},"bleu"},
{"b",{-22,2,42},{20,4,4},"bleu"},
{"b",{42,2,22},{4,4,20},"bleu"},
{"b",{-92,4,46},{24,8,4},"bleu"},
{"b",{46,4,92},{4,8,24},"bleu"},
{"b",{92,4,-46},{24,8,4},"bleu"},
{"b",{-52,2,74},{16,4,4},"bleu"},
{"b",{74,2,52},{4,4,16},"bleu"},
{"b",{52,2,-74},{16,4,4},"bleu"},
{"b",{-66,2,30},{4,4,12},"bleu"},
{"b",{30,2,66},{12,4,4},"bleu"},
{"b",{66,2,-30},{4,4,12},"bleu"},
{"b",{-92,4,-46},{24,8,4},"bleu"},
{"b",{-46,4,92},{4,8,24},"bleu"},
{"b",{92,4,46},{24,8,4},"bleu"},
{"b",{-52,2,-74},{16,4,4},"bleu"},
{"b",{-74,2,52},{4,4,16},"bleu"},
{"b",{52,2,74},{16,4,4},"bleu"},
{"b",{-66,2,-30},{4,4,12},"bleu"},
{"b",{-30,2,66},{12,4,4},"bleu"},
{"b",{66,2,30},{4,4,12},"bleu"},
{"b",{-82,2,-58},{4,4,4},"caisse"},
{"b",{-58,2,82},{4,4,4},"caisse"},
{"b",{82,2,58},{4,4,4},"caisse"},
{"b",{-82,2,-62},{4,4,4},"caisse"},
{"b",{-62,2,82},{4,4,4},"caisse"},
{"b",{82,2,62},{4,4,4},"caisse"},
{"b",{-66,2,62},{4,4,4},"caisse"},
{"b",{62,2,66},{4,4,4},"caisse"},
{"b",{66,2,-62},{4,4,4},"caisse"},
{"b",{-66,2,58},{4,4,4},"caisse"},
{"b",{58,2,66},{4,4,4},"caisse"},
{"b",{66,2,-58},{4,4,4},"caisse"}
}
local DIR = { ["+x"] = Vector3.new(1, 0, 0), ["-x"] = Vector3.new(-1, 0, 0), ["+y"] = Vector3.new(0, 0, -1), ["-y"] = Vector3.new(0, 0, 1) }
local nb, nr = 0, 0
for _, e in DONNEES do
	local c, s, fam = Vector3.new(table.unpack(e[2])), e[3], e[4]
	local p
	if e[1] == "b" then
		p = Instance.new("Part")
		p.Size = Vector3.new(s[1], s[2], s[3])
		p.CFrame = CFrame.new(O + c)
		nb += 1
	else
		-- WedgePart : monte vers +Z local -> on tourne +Z local vers le côté haut
		p = Instance.new("WedgePart")
		local d = DIR[e[5]]
		local long = (math.abs(d.X) > 0) and s[1] or s[3]
		local large = (math.abs(d.X) > 0) and s[3] or s[1]
		p.Size = Vector3.new(large, s[2], long)
		p.CFrame = CFrame.lookAt(O + c, O + c - d)   -- LookVector = -d, donc +Z local = d
		nr += 1
	end
	p.Name = "Col_" .. fam
	p.Anchored = true
	p.CanCollide = true
	p.CanQuery = true
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Material = Enum.Material.SmoothPlastic
	p.Color = COULEUR_COL[fam] or TEINTE[fam]          -- couleur des éclats d'impact éventuels
	p:SetAttribute("Famille", fam)
	p.Parent = col
end
map.WorldPivot = CFrame.new(O)
local ancien = SS:FindFirstChild("MapVertex")
if ancien then ancien.Name = "MapVertex_ancien" end
map.Parent = SS
return string.format("MapVertex : %d MeshParts, %d boîtes, %d rampes ; %s ; origine %s", n, nb, nr, rapport, tostring(O))
