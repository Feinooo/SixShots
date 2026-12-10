# Génère blender/maps/snowglobe/snowglobe_installer.lua (à lancer dans Studio en mode Edit, après insert_asset du
# modèle dans ServerStorage sous le nom « Map_Snowglobe »). Adapté de blender/gridlock_installer_gen.py. Il :
#   - retire le PackageLink, remet le modèle droit et à l'échelle grâce aux marqueurs, vérifie, puis les supprime ;
#   - règle chaque MeshPart (décor : ni collision ni requête) + SurfaceAppearance de sa famille (8 familles) ;
#   - crée les collisions invisibles exactes depuis snowglobe_donnees.json : boîtes (droites ou tournées « ry »),
#     rampes (WedgePart), cylindres (sapins, bacs), boules (bonshommes de neige, boules géantes) ;
#   - range le tout dans ServerStorage.MapSnowglobe (dossiers Visuel / Collisions), pivot = centre de la map.
# Les IDs d'images (après upload des textures) sont laissés en « __ID_<famille>__ » : le pilote les remplace, ou les
# passe ici en arguments.
# usage : python -I snowglobe_installer_gen.py [donnees.json] [sortie.lua] [neige=123 rouge=456 rouge_normal=789 ...]
import json, os, struct, sys, zlib

ICI = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if "=" not in a]
src = args[0] if len(args) > 0 else os.path.join(ICI, "snowglobe_donnees.json")
dst = args[1] if len(args) > 1 else os.path.join(ICI, "snowglobe_installer.lua")
ids = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
d = json.load(open(src, encoding="utf-8"))

# familles : (nom de la MeshPart, teinte SurfaceAppearance = celle du rendu Blender, relief ?)
FAMILLES = {
    "neige": ((225, 234, 252), False), "rouge": ((196, 40, 48), True), "vert": ((38, 128, 78), True),
    "bois": ((190, 128, 78), True), "creme": ((244, 230, 204), False), "sapin": ((44, 138, 80), False),
    "glace": ((196, 228, 248), False), "deco": ((255, 255, 255), False),
}
# couleurs des teintes de l'atlas « deco » pour les collisions d'objets décorés (éclats d'impact)
COUL_DECO = {"rouge": (206, 36, 48), "vert": (34, 128, 74), "or": (226, 172, 62), "blanc": (246, 248, 255),
             "noir": (36, 36, 44), "brun": (104, 64, 40), "rouge_fonce": (150, 22, 34),
             "cadeau_R": (206, 36, 48), "cadeau_V": (30, 132, 78), "cadeau_B": (246, 246, 250),
             "cadeau_O": (234, 182, 70), "cadeau_C": (84, 160, 236), "cadeau_S": (230, 120, 128)}


def moyenne_png(chemin):
    # couleur moyenne d'une texture (PNG 8 bits RGB écrit par snowglobe_textures.py : filtre 0 sur chaque ligne)
    b = open(chemin, "rb").read()
    i, idat, w, h = 8, b"", 0, 0
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]
        t = b[i + 4:i + 8]
        if t == b"IHDR":
            w, h = struct.unpack(">II", b[i + 8:i + 16])
        elif t == b"IDAT":
            idat += b[i + 8:i + 8 + n]
        i += 12 + n
    brut = zlib.decompress(idat)
    s = [0, 0, 0]
    pas = 1 + 3 * w
    for r in range(0, h, 4):
        ligne = brut[r * pas:(r + 1) * pas]
        assert ligne[0] == 0, "filtre PNG inattendu"
        for k in range(3):
            s[k] += sum(ligne[1 + k::3 * 4])
    n = len(range(0, h, 4)) * len(range(0, w, 4))
    return [v / n / 255 for v in s]


# couleur vue à l'écran d'une famille = moyenne de sa texture x teinte
COUL_FAM = {}
for f, (t, _) in FAMILLES.items():
    if f == "deco":
        continue
    m = moyenne_png(os.path.join(ICI, "textures", "Snowglobe_%s.png" % f))
    COUL_FAM[f] = tuple(round(min(255, t[k] * m[k])) for k in range(3))


def c3(rgb):
    return "Color3.fromRGB(%d, %d, %d)" % tuple(rgb)


def v3(t):
    return "{%g,%g,%g}" % tuple(t)


fams_col = sorted({c["fam"] for c in d["collisions"]})
inconnues = [f for f in fams_col if f not in COUL_FAM and f not in COUL_DECO]
assert not inconnues, "couleur de collision inconnue : %s" % inconnues
MOTS_LUA = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in", "local", "nil", "not",
            "or", "repeat", "return", "then", "true", "until", "while", "continue", "export", "type"}
couleur_col = ",\n\t".join('%s = %s' % (f if f.isidentifier() and f not in MOTS_LUA else '["%s"]' % f,
                                           c3(COUL_FAM.get(f) or COUL_DECO[f])) for f in fams_col)

lignes = []
for c in d["collisions"]:
    if c["t"] == "box":
        if c.get("ry"):
            lignes.append('{"b",%s,%s,"%s",%g}' % (v3(c["c"]), v3(c["s"]), c["fam"], c["ry"]))
        else:
            lignes.append('{"b",%s,%s,"%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"]))
    elif c["t"] == "rampe":
        lignes.append('{"r",%s,%s,"%s","%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"], c["haut"]))
    elif c["t"] == "cyl":
        lignes.append('{"c",%s,%s,"%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"]))
    elif c["t"] == "boule":
        lignes.append('{"s",%s,%s,"%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"]))
    else:
        raise ValueError(c["t"])


def ident(nom):
    v = ids.get(nom)
    return "rbxassetid://%s" % v if v else "__ID_%s__" % nom


tex = ", ".join('%s = "%s"' % (f, ident(f)) for f in FAMILLES)
relief = ", ".join('%s = "%s"' % (f, ident(f + "_normal")) for f, (_, r) in FAMILLES.items() if r)
teinte = ",\n\t".join("%s = %s" % (f, c3(t)) for f, (t, _) in FAMILLES.items())
fam_noms = ", ".join("%s = \"%s\"" % (f.capitalize(), f) for f in FAMILLES)

lua = r'''-- INSTALLEUR MAP SNOWGLOBE (généré par snowglobe_installer_gen.py) : Studio, mode Edit
-- Avant : insérer Map_Snowglobe.fbx (importé comme modèle) dans ServerStorage sous le nom « Map_Snowglobe »,
-- et remplacer les __ID_<famille>__ ci-dessous par les IDs des textures uploadées (textures/Snowglobe_<famille>.png).
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Snowglobe")
assert(src, "insérer d'abord le modèle dans ServerStorage sous le nom Map_Snowglobe")
local TEX = { %(tex)s }
-- relief (normal map OpenGL) : bardages rouge / vert et bois
local RELIEF = { %(relief)s }
for nom, id in TEX do assert(not string.find(id, "__ID_"), "ID d'image manquant pour " .. nom) end
for nom, id in RELIEF do assert(not string.find(id, "__ID_"), "ID d'image manquant pour " .. nom .. "_normal") end
-- teinte de chaque famille (SurfaceAppearance.Color) = celle du rendu Blender ; « deco » : atlas en vraies couleurs
local TEINTE = {
	%(teinte)s,
}
-- couleur des pièces de collision (éclats d'impact) : couleur moyenne vue à l'écran (texture x teinte)
local COULEUR_COL = {
	%(couleur_col)s,
}
local FAM = { %(fam_noms)s }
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
local rapport = string.format("X->%%s  Y->%%s  Z->%%s", tostring(ax), tostring(ay), tostring(az))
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
		local fam = FAM[string.match(p.Name, "^(%%a+)_")]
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
%(lignes)s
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
return string.format("MapSnowglobe : %%d MeshParts, %%d boîtes, %%d rampes, %%d cylindres, %%d boules ; %%s ; origine %%s",
	n, nb, nr, nc, ns, rapport, tostring(O))
''' % {"lignes": ",\n".join(lignes), "tex": tex, "relief": relief, "teinte": teinte, "couleur_col": couleur_col,
       "fam_noms": fam_noms}

open(dst, "w", encoding="utf-8").write(lua)
print("écrit", dst, len(lua), "octets,", len(lignes), "collisions ; couleurs des familles à l'écran :", COUL_FAM)
