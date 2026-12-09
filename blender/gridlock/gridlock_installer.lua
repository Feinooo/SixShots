-- INSTALLEUR MAP GRIDLOCK (généré par gridlock_installer_gen.py) : Studio, mode Edit
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Gridlock")
assert(src, "insérer d'abord le modèle dans ServerStorage sous le nom Map_Gridlock")
local TEX = { sol = "rbxassetid://137837774134668", bleu = "rbxassetid://109731399312651", orange = "rbxassetid://105414216855619", mur = "rbxassetid://111471146470267" }
-- teinte de chaque famille (SurfaceAppearance.Color) : réglée en jeu sur les couleurs mesurées des clips
local TEINTE = {
	-- réglées en Play (2026-12-09) pour retrouver à l'écran les couleurs des clips : sol (198,216,252),
	-- bleu (50,150,249), orange (243,133,24), enceinte (172,197,252), avec la lumière « Gridlock » d'ArenaServer
	sol = Color3.fromRGB(165, 190, 255), mur = Color3.fromRGB(156, 180, 255),
	bleu = Color3.fromRGB(62, 130, 255), orange = Color3.fromRGB(255, 121, 38),
}
local FAM = { Sol = "sol", Mur = "mur", Bleu = "bleu", Orange = "orange" }

for _, d in src:GetDescendants() do
	if d:IsA("PackageLink") then d:Destroy() end
end
-- l'insertion peut poser le modèle tourné (vu : -160° autour de Y) : on le remet droit, origine en (0, 0, 0),
-- grâce aux marqueurs (Blender X -> Roblox X, Blender Z -> haut, Blender Y -> Roblox -Z)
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
map.Name = "MapGridlock"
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
		p.Color = TEINTE[fam]
		p.DoubleSided = false
		p:SetAttribute("Famille", fam)
		for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMap = TEX[fam]
		sa.Color = TEINTE[fam]
		sa.Parent = p
		p.Parent = visuel
		n += 1
	end
end
src:Destroy()

-- collisions invisibles (repère : origine de la map en O)
local DONNEES = {
{"b",{0,-1,-0},{200,2,200},"sol"},
{"b",{0,14,-102},{208,28,4},"mur"},
{"b",{0,14,102},{208,28,4},"mur"},
{"b",{102,14,-0},{4,28,200},"mur"},
{"b",{-102,14,-0},{4,28,200},"mur"},
{"b",{0,28.6,-101.95},{209,1.2,5.1},"bleu"},
{"b",{0,28.6,101.95},{209,1.2,5.1},"bleu"},
{"b",{101.95,28.6,-0},{5.1,1.2,198.8},"bleu"},
{"b",{-101.95,28.6,-0},{5.1,1.2,198.8},"bleu"},
{"b",{0,0.5,-99.75},{200,1,0.5},"bleu"},
{"b",{0,0.5,99.75},{200,1,0.5},"bleu"},
{"b",{99.75,0.5,-0},{0.5,1,199},"bleu"},
{"b",{-99.75,0.5,-0},{0.5,1,199},"bleu"},
{"b",{0,7.25,-0},{24,1.5,24},"bleu"},
{"b",{-10,3.25,10},{4,6.5,4},"bleu"},
{"b",{-10,3.25,-10},{4,6.5,4},"bleu"},
{"b",{10,3.25,10},{4,6.5,4},"bleu"},
{"b",{10,3.25,-10},{4,6.5,4},"bleu"},
{"b",{0,7.25,20},{8,1.5,16},"bleu"},
{"b",{-3,3.25,27},{2,6.5,2},"bleu"},
{"b",{3,3.25,27},{2,6.5,2},"bleu"},
{"b",{-3.5,9.25,19.5},{1,2.5,15},"orange"},
{"b",{3.5,9.25,19.5},{1,2.5,15},"orange"},
{"b",{0,9.25,27.5},{8,2.5,1},"orange"},
{"b",{0,7.25,-20},{8,1.5,16},"bleu"},
{"b",{-3,3.25,-27},{2,6.5,2},"bleu"},
{"b",{3,3.25,-27},{2,6.5,2},"bleu"},
{"b",{-3.5,9.25,-19.5},{1,2.5,15},"orange"},
{"b",{3.5,9.25,-19.5},{1,2.5,15},"orange"},
{"b",{0,9.25,-27.5},{8,2.5,1},"orange"},
{"r",{-24,4,-0},{24,8,8},"bleu","+x"},
{"r",{24,4,-0},{24,8,8},"bleu","-x"},
{"b",{-8,9.25,11.5},{8,2.5,1},"orange"},
{"b",{-11.5,9.25,8},{1,2.5,8},"orange"},
{"b",{8,9.25,11.5},{8,2.5,1},"orange"},
{"b",{-11.5,9.25,-8},{1,2.5,8},"orange"},
{"b",{-8,9.25,-11.5},{8,2.5,1},"orange"},
{"b",{11.5,9.25,8},{1,2.5,8},"orange"},
{"b",{8,9.25,-11.5},{8,2.5,1},"orange"},
{"b",{11.5,9.25,-8},{1,2.5,8},"orange"},
{"b",{0,10,-0},{4,4,4},"orange"},
{"b",{-17,6,-65},{6,12,2},"bleu"},
{"b",{-10,10,-65},{8,4,2},"bleu"},
{"b",{-4,6,-65},{4,12,2},"bleu"},
{"b",{0,2.5,-65},{4,5,2},"bleu"},
{"b",{0,10,-65},{4,4,2},"bleu"},
{"b",{4,6,-65},{4,12,2},"bleu"},
{"b",{10,10,-65},{8,4,2},"bleu"},
{"b",{17,6,-65},{6,12,2},"bleu"},
{"b",{-12,6,-83},{16,12,2},"bleu"},
{"b",{0,10,-83},{8,4,2},"bleu"},
{"b",{12,6,-83},{16,12,2},"bleu"},
{"b",{-19,6,-68},{2,12,4},"bleu"},
{"b",{-19,10,-74},{2,4,8},"bleu"},
{"b",{-19,6,-80},{2,12,4},"bleu"},
{"b",{19,6,-68},{2,12,4},"bleu"},
{"b",{19,10,-74},{2,4,8},"bleu"},
{"b",{19,6,-80},{2,12,4},"bleu"},
{"b",{0,12.75,-74},{42,1.5,22},"bleu"},
{"b",{0,13.9,-63},{43,0.8,1},"orange"},
{"b",{0,13.9,-85},{43,0.8,1},"orange"},
{"b",{-21,13.9,-74},{1,0.8,21},"orange"},
{"b",{21,13.9,-74},{1,0.8,21},"orange"},
{"b",{-14.4,4.4,-65},{0.8,8.8,2.8},"orange"},
{"b",{-5.6,4.4,-65},{0.8,8.8,2.8},"orange"},
{"b",{-10,8.4,-65},{8,0.8,2.8},"orange"},
{"b",{5.6,4.4,-65},{0.8,8.8,2.8},"orange"},
{"b",{14.4,4.4,-65},{0.8,8.8,2.8},"orange"},
{"b",{10,8.4,-65},{8,0.8,2.8},"orange"},
{"b",{0,4.7,-65},{5.2,0.6,2.8},"orange"},
{"b",{-12,2,-74},{4,4,4},"orange"},
{"b",{12,2,-76},{8,4,4},"orange"},
{"b",{0,2,-74},{8,4,2},"bleu"},
{"b",{28,2,-90},{4,4,4},"orange"},
{"b",{32,2,-90},{4,4,4},"orange"},
{"b",{94,4,-0},{12,8,72},"bleu"},
{"r",{94,4,-48},{12,8,24},"bleu","-y"},
{"b",{88.5,9.25,21},{1,2.5,30},"orange"},
{"b",{88.5,9.25,-21},{1,2.5,30},"orange"},
{"b",{94.5,9.25,35.5},{11,2.5,1},"orange"},
{"b",{72,5.5,-18},{4,11,16},"bleu"},
{"b",{72,11.5,-18},{4.8,1,16.8},"bleu"},
{"b",{72,5.5,18},{4,11,16},"bleu"},
{"b",{72,11.5,18},{4.8,1,16.8},"bleu"},
{"b",{46,2,-18},{4,4,12},"bleu"},
{"b",{54,2,14},{4,4,4},"orange"},
{"b",{80,2,-0},{4,4,4},"orange"},
{"b",{58,2,-6},{4,4,4},"orange"},
{"b",{60,4,-74},{16,8,12},"bleu"},
{"b",{60,9.25,-79.5},{16,2.5,1},"orange"},
{"b",{67.5,9.25,-73.5},{1,2.5,11},"orange"},
{"b",{52.5,9.25,-73.5},{1,2.5,11},"orange"},
{"b",{54.5,9.25,-68.5},{3,2.5,1},"orange"},
{"b",{58,2,-66},{4,4,4},"orange"},
{"b",{62,2,-62},{4,4,4},"orange"},
{"b",{40,2,-38},{16,4,4},"bleu"},
{"b",{34,2,-46},{4,4,12},"bleu"},
{"b",{46,2,-43},{4,4,6},"bleu"},
{"b",{80,5.5,-38},{4,11,20},"bleu"},
{"b",{80,11.5,-38},{4.8,1,20.8},"bleu"},
{"b",{67,2,-50},{18,4,4},"bleu"},
{"b",{60,2,-35},{4,4,10},"bleu"},
{"b",{40,2,-46},{4,4,4},"orange"},
{"b",{52,2,-42},{4,4,4},"orange"},
{"b",{56,2,-42},{4,4,4},"orange"},
{"b",{70,2,-36},{4,4,4},"orange"},
{"b",{70,6,-36},{4,4,4},"orange"},
{"b",{74,2,-36},{4,4,4},"orange"},
{"b",{86,2,-66},{4,4,4},"orange"},
{"b",{28,3,-57},{8,6,6},"bleu"},
{"b",{-62,5,-42},{4,10,4},"bleu"},
{"b",{-46,5,-42},{4,10,4},"bleu"},
{"b",{-54,11,-42},{20.8,2,4.8},"orange"},
{"b",{-72,2,-54},{16,4,4},"bleu"},
{"b",{-66,2,-62},{4,4,12},"bleu"},
{"b",{-36,2,-30},{16,4,4},"bleu"},
{"b",{-30,2,-36},{4,4,8},"bleu"},
{"b",{-38,5.5,-61},{4,11,18},"bleu"},
{"b",{-38,11.5,-61},{4.8,1,18.8},"bleu"},
{"b",{-52,2,-50},{4,4,4},"orange"},
{"b",{-74,2,-74},{4,4,4},"orange"},
{"b",{-70,2,-74},{4,4,4},"orange"},
{"b",{-82,2,-86},{4,4,4},"orange"},
{"b",{-82,6,-86},{4,4,4},"orange"},
{"b",{-78,2,-86},{4,4,4},"orange"},
{"b",{-28,2,-78},{4,4,4},"orange"},
{"b",{-92,3,-64},{8,6,8},"bleu"},
{"b",{-56,2,-26},{4,4,4},"orange"},
{"b",{-8,2,-42},{4,4,4},"orange"},
{"b",{8,2,-50},{4,4,4},"orange"},
{"b",{12,2,-50},{4,4,4},"orange"},
{"b",{-16,2,-56},{16,4,4},"bleu"},
{"b",{22,4,-36},{4,8,8},"bleu"},
{"b",{-17,6,65},{6,12,2},"bleu"},
{"b",{-10,10,65},{8,4,2},"bleu"},
{"b",{-4,6,65},{4,12,2},"bleu"},
{"b",{0,2.5,65},{4,5,2},"bleu"},
{"b",{0,10,65},{4,4,2},"bleu"},
{"b",{4,6,65},{4,12,2},"bleu"},
{"b",{10,10,65},{8,4,2},"bleu"},
{"b",{17,6,65},{6,12,2},"bleu"},
{"b",{-12,6,83},{16,12,2},"bleu"},
{"b",{0,10,83},{8,4,2},"bleu"},
{"b",{12,6,83},{16,12,2},"bleu"},
{"b",{19,6,80},{2,12,4},"bleu"},
{"b",{19,10,74},{2,4,8},"bleu"},
{"b",{19,6,68},{2,12,4},"bleu"},
{"b",{-19,6,80},{2,12,4},"bleu"},
{"b",{-19,10,74},{2,4,8},"bleu"},
{"b",{-19,6,68},{2,12,4},"bleu"},
{"b",{0,12.75,74},{42,1.5,22},"bleu"},
{"b",{0,13.9,63},{43,0.8,1},"orange"},
{"b",{0,13.9,85},{43,0.8,1},"orange"},
{"b",{21,13.9,74},{1,0.8,21},"orange"},
{"b",{-21,13.9,74},{1,0.8,21},"orange"},
{"b",{14.4,4.4,65},{0.8,8.8,2.8},"orange"},
{"b",{5.6,4.4,65},{0.8,8.8,2.8},"orange"},
{"b",{10,8.4,65},{8,0.8,2.8},"orange"},
{"b",{-5.6,4.4,65},{0.8,8.8,2.8},"orange"},
{"b",{-14.4,4.4,65},{0.8,8.8,2.8},"orange"},
{"b",{-10,8.4,65},{8,0.8,2.8},"orange"},
{"b",{0,4.7,65},{5.2,0.6,2.8},"orange"},
{"b",{12,2,74},{4,4,4},"orange"},
{"b",{-12,2,76},{8,4,4},"orange"},
{"b",{0,2,74},{8,4,2},"bleu"},
{"b",{-28,2,90},{4,4,4},"orange"},
{"b",{-32,2,90},{4,4,4},"orange"},
{"b",{-94,4,-0},{12,8,72},"bleu"},
{"r",{-94,4,48},{12,8,24},"bleu","+y"},
{"b",{-88.5,9.25,-21},{1,2.5,30},"orange"},
{"b",{-88.5,9.25,21},{1,2.5,30},"orange"},
{"b",{-94.5,9.25,-35.5},{11,2.5,1},"orange"},
{"b",{-72,5.5,18},{4,11,16},"bleu"},
{"b",{-72,11.5,18},{4.8,1,16.8},"bleu"},
{"b",{-72,5.5,-18},{4,11,16},"bleu"},
{"b",{-72,11.5,-18},{4.8,1,16.8},"bleu"},
{"b",{-46,2,18},{4,4,12},"bleu"},
{"b",{-54,2,-14},{4,4,4},"orange"},
{"b",{-80,2,-0},{4,4,4},"orange"},
{"b",{-58,2,6},{4,4,4},"orange"},
{"b",{-60,4,74},{16,8,12},"bleu"},
{"b",{-60,9.25,79.5},{16,2.5,1},"orange"},
{"b",{-67.5,9.25,73.5},{1,2.5,11},"orange"},
{"b",{-52.5,9.25,73.5},{1,2.5,11},"orange"},
{"b",{-54.5,9.25,68.5},{3,2.5,1},"orange"},
{"b",{-58,2,66},{4,4,4},"orange"},
{"b",{-62,2,62},{4,4,4},"orange"},
{"b",{-40,2,38},{16,4,4},"bleu"},
{"b",{-34,2,46},{4,4,12},"bleu"},
{"b",{-46,2,43},{4,4,6},"bleu"},
{"b",{-80,5.5,38},{4,11,20},"bleu"},
{"b",{-80,11.5,38},{4.8,1,20.8},"bleu"},
{"b",{-67,2,50},{18,4,4},"bleu"},
{"b",{-60,2,35},{4,4,10},"bleu"},
{"b",{-40,2,46},{4,4,4},"orange"},
{"b",{-52,2,42},{4,4,4},"orange"},
{"b",{-56,2,42},{4,4,4},"orange"},
{"b",{-70,2,36},{4,4,4},"orange"},
{"b",{-70,6,36},{4,4,4},"orange"},
{"b",{-74,2,36},{4,4,4},"orange"},
{"b",{-86,2,66},{4,4,4},"orange"},
{"b",{-28,3,57},{8,6,6},"bleu"},
{"b",{62,5,42},{4,10,4},"bleu"},
{"b",{46,5,42},{4,10,4},"bleu"},
{"b",{54,11,42},{20.8,2,4.8},"orange"},
{"b",{72,2,54},{16,4,4},"bleu"},
{"b",{66,2,62},{4,4,12},"bleu"},
{"b",{36,2,30},{16,4,4},"bleu"},
{"b",{30,2,36},{4,4,8},"bleu"},
{"b",{38,5.5,61},{4,11,18},"bleu"},
{"b",{38,11.5,61},{4.8,1,18.8},"bleu"},
{"b",{52,2,50},{4,4,4},"orange"},
{"b",{74,2,74},{4,4,4},"orange"},
{"b",{70,2,74},{4,4,4},"orange"},
{"b",{82,2,86},{4,4,4},"orange"},
{"b",{82,6,86},{4,4,4},"orange"},
{"b",{78,2,86},{4,4,4},"orange"},
{"b",{28,2,78},{4,4,4},"orange"},
{"b",{92,3,64},{8,6,8},"bleu"},
{"b",{56,2,26},{4,4,4},"orange"},
{"b",{8,2,42},{4,4,4},"orange"},
{"b",{-8,2,50},{4,4,4},"orange"},
{"b",{-12,2,50},{4,4,4},"orange"},
{"b",{16,2,56},{16,4,4},"bleu"},
{"b",{-22,4,36},{4,8,8},"bleu"}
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
	p.Color = TEINTE[fam]          -- couleur des éclats d'impact éventuels
	p:SetAttribute("Famille", fam)
	p.Parent = col
end
map.WorldPivot = CFrame.new(O)
local ancien = SS:FindFirstChild("MapGridlock")
if ancien then ancien.Name = "MapGridlock_ancien" end
map.Parent = SS
return string.format("MapGridlock : %d MeshParts, %d boîtes, %d rampes ; %s ; origine %s", n, nb, nr, rapport, tostring(O))
