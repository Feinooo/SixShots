# Génère blender/gridlock/gridlock_installer.lua (à lancer dans Studio en mode Edit, après insert_asset du modèle
# dans ServerStorage sous le nom « Map_Gridlock »). Il :
#   - retire le PackageLink, vérifie l'orientation et l'échelle grâce aux marqueurs, puis les supprime ;
#   - règle chaque MeshPart (pas de collision ni de requête : décor) + SurfaceAppearance de sa famille ;
#   - crée les collisions invisibles exactes (boîtes + coins) depuis gridlock_donnees.json ;
#   - range le tout dans ServerStorage.MapGridlock (dossiers Visuel / Collisions), pivot = centre de la map.
# usage : python -I gridlock_installer_gen.py <gridlock_donnees.json> <sortie.lua> <ids : sol bleu orange mur caisse caisse_normale>
import sys, json

src, dst = sys.argv[1], sys.argv[2]
ids = dict(zip(("sol", "bleu", "orange", "mur", "caisse", "caisse_n"), sys.argv[3:9]))
d = json.load(open(src, encoding="utf-8"))

def v3(t):
    return "{%g,%g,%g}" % tuple(t)

lignes = []
for c in d["collisions"]:
    if c["t"] == "box":
        lignes.append('{"b",%s,%s,"%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"]))
    else:
        lignes.append('{"r",%s,%s,"%s","%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"], c["haut"]))

lua = r'''-- INSTALLEUR MAP GRIDLOCK (généré par gridlock_installer_gen.py) : Studio, mode Edit
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Gridlock")
assert(src, "insérer d'abord le modèle dans ServerStorage sous le nom Map_Gridlock")
local TEX = { sol = "rbxassetid://%(sol)s", bleu = "rbxassetid://%(bleu)s", orange = "rbxassetid://%(orange)s", mur = "rbxassetid://%(mur)s", caisse = "rbxassetid://%(caisse)s" }
-- relief (normal map OpenGL) : seulement les caisses en bois
local RELIEF = { caisse = "rbxassetid://%(caisse_n)s" }
-- teinte de chaque famille (SurfaceAppearance.Color) : réglée en jeu sur les couleurs mesurées des clips
local TEINTE = {
	-- réglées en Play (2026-12-09) pour retrouver à l'écran les couleurs des clips : sol (198,216,252),
	-- bleu (50,150,249), orange (243,133,24), enceinte (172,197,252), avec la lumière « Gridlock » d'ArenaServer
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
local rapport = string.format("X->%%s  Y->%%s  Z->%%s", tostring(ax), tostring(ay), tostring(az))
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
		local fam = FAM[string.match(p.Name, "^(%%a+)_")]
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
%(lignes)s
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
local ancien = SS:FindFirstChild("MapGridlock")
if ancien then ancien.Name = "MapGridlock_v1_ancien" end
map.Parent = SS
return string.format("MapGridlock : %%d MeshParts, %%d boîtes, %%d rampes ; %%s ; origine %%s", n, nb, nr, rapport, tostring(O))
''' % {"lignes": ",\n".join(lignes), **ids}

open(dst, "w", encoding="utf-8").write(lua)
print("écrit", dst, len(lua), "octets,", len(lignes), "collisions")
