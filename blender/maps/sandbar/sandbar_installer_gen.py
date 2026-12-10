# Génère blender/maps/sandbar/sandbar_installer.lua (à lancer dans Studio en mode Edit, après insert_asset du modèle
# Map_Sandbar.fbx dans ServerStorage sous le nom « Map_Sandbar »). Repris de gridlock_installer_gen.py. Il :
#   - retire le PackageLink, remet le modèle droit et vérifie axes / échelle grâce aux marqueurs, puis les supprime ;
#   - règle chaque MeshPart (décor : ni collision ni requête) + SurfaceAppearance de sa famille (image + teinte) ;
#   - crée les collisions invisibles exactes (boîtes + coins) depuis sandbar_donnees.json, chacune avec la couleur
#     qu'on voit à l'écran (éclats d'impact) ;
#   - range le tout dans ServerStorage.MapSandbar (dossiers Visuel / Collisions), pivot = centre de la map.
# Les ids des textures restent en jetons __ID_<texture>__ (6 images) tant qu'on ne les donne pas :
#   python -I sandbar_installer_gen.py [donnees.json] [sortie.lua] [sable=ID roche=ID bois=ID peint=ID deco=ID eau=ID]
#   (corail, turquoise et jaune partagent l'image Sandbar_peint.png -> le même id « peint »)
import sys, json, os

ICI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
ids_args = dict(a.split("=", 1) for a in args if "=" in a)
pos = [a for a in args if "=" not in a]
src = pos[0] if len(pos) > 0 else os.path.join(ICI, "sandbar_donnees.json")
dst = pos[1] if len(pos) > 1 else os.path.join(ICI, "sandbar_installer.lua")
IMAGES = ("sable", "roche", "bois", "peint", "deco", "eau")
ids = {k: ids_args.get(k, "__ID_%s__" % k) for k in IMAGES}
d = json.load(open(src, encoding="utf-8"))

def v3(t):
    return "{%g,%g,%g}" % tuple(t)

lignes = []
for c in d["collisions"]:
    rgb = "{%d,%d,%d}" % tuple(c["rgb"])
    if c["t"] == "box":
        lignes.append('{"b",%s,%s,"%s",%s}' % (v3(c["c"]), v3(c["s"]), c["fam"], rgb))
    else:
        lignes.append('{"r",%s,%s,"%s",%s,"%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"], rgb, c["haut"]))

lua = r'''-- INSTALLEUR MAP SANDBAR (généré par sandbar_installer_gen.py) : Studio, mode Edit
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Sandbar")
assert(src, "insérer d'abord le modèle Map_Sandbar.fbx dans ServerStorage sous le nom Map_Sandbar")
-- 6 images faites maison (blender/maps/sandbar/textures) ; corail, turquoise et jaune = la même image (bardage peint)
local IMG = { sable = "rbxassetid://%(sable)s", roche = "rbxassetid://%(roche)s", bois = "rbxassetid://%(bois)s",
	peint = "rbxassetid://%(peint)s", deco = "rbxassetid://%(deco)s", eau = "rbxassetid://%(eau)s" }
local TEX = { sable = IMG.sable, roche = IMG.roche, bois = IMG.bois, corail = IMG.peint, turquoise = IMG.peint,
	jaune = IMG.peint, deco = IMG.deco, eau = IMG.eau }
for fam, id in TEX do
	assert(not string.find(id, "__ID_"), "id de texture manquant pour " .. fam .. " (relancer sandbar_installer_gen.py avec les ids)")
end
-- teinte de chaque famille (SurfaceAppearance.Color = facteur de l'image, qui est blanche avec le motif) :
-- valeurs de départ = couleurs visées à l'écran ; à régler en Play avec la lumière « Sandbar » d'ArenaServer
-- (GRIDLOCK : il avait fallu éclaircir de ~15 %%). deco et eau : couleurs DANS l'image -> teinte blanche.
local TEINTE = {
	sable = Color3.fromRGB(240, 214, 160), roche = Color3.fromRGB(206, 194, 174), bois = Color3.fromRGB(198, 148, 100),
	corail = Color3.fromRGB(255, 110, 90), turquoise = Color3.fromRGB(40, 170, 170), jaune = Color3.fromRGB(255, 210, 60),
	deco = Color3.new(1, 1, 1), eau = Color3.new(1, 1, 1),
}
-- couleur de base des MeshParts (sous la SurfaceAppearance, vue de loin / en basse qualité)
local COULEUR = { deco = Color3.fromRGB(246, 244, 238), eau = Color3.fromRGB(40, 200, 210) }
local FAM = { Sable = "sable", Roche = "roche", Bois = "bois", Corail = "corail", Turquoise = "turquoise",
	Jaune = "jaune", Deco = "deco", Eau = "eau" }
-- pas d'ombre portée : le sol, la plage, la mer et ce qui flotte dessus
local SANS_OMBRE = { Sol = true, Plage = true, Mer = true }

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
map.Name = "MapSandbar"
local visuel = Instance.new("Folder"); visuel.Name = "Visuel"; visuel.Parent = map
local col = Instance.new("Folder"); col.Name = "Collisions"; col.Parent = map
local n = 0
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		local prefixe, zone = string.match(p.Name, "^(%%a+)_(.+)$")
		local fam = FAM[prefixe or ""]
		assert(fam, "famille inconnue : " .. p.Name)
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = not SANS_OMBRE[zone]
		p.Material = Enum.Material.SmoothPlastic
		p.Color = COULEUR[fam] or TEINTE[fam]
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

-- collisions invisibles (repère : origine de la map en O) : {type, centre, taille, famille, couleur à l'écran[, côté haut]}
local DONNEES = {
%(lignes)s
}
local DIR = { ["+x"] = Vector3.new(1, 0, 0), ["-x"] = Vector3.new(-1, 0, 0), ["+y"] = Vector3.new(0, 0, -1), ["-y"] = Vector3.new(0, 0, 1) }
local nb, nr = 0, 0
for _, e in DONNEES do
	local c, s, fam, rgb = Vector3.new(table.unpack(e[2])), e[3], e[4], e[5]
	local p
	if e[1] == "b" then
		p = Instance.new("Part")
		p.Size = Vector3.new(s[1], s[2], s[3])
		p.CFrame = CFrame.new(O + c)
		nb += 1
	else
		-- WedgePart : monte vers +Z local -> on tourne +Z local vers le côté haut
		p = Instance.new("WedgePart")
		local d = DIR[e[6]]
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
	p.Color = Color3.fromRGB(rgb[1], rgb[2], rgb[3])     -- couleur des éclats d'impact = celle qu'on voit
	p:SetAttribute("Famille", fam)
	p.Parent = col
end
map.WorldPivot = CFrame.new(O)
local ancien = SS:FindFirstChild("MapSandbar")
if ancien then ancien.Name = "MapSandbar_ancien" end
map.Parent = SS
return string.format("MapSandbar : %%d MeshParts, %%d boîtes, %%d coins ; %%s ; origine %%s", n, nb, nr, rapport, tostring(O))
''' % {"lignes": ",\n".join(lignes), **ids}

open(dst, "w", encoding="utf-8").write(lua)
print("écrit", dst, len(lua), "octets,", len(lignes), "collisions")
