# LOBBY v3 — génère blender/lobby/monde_v3/lobby_installer.lua (à lancer dans Studio en mode Edit, après insert_asset
# du modèle Map_Lobby_v3.fbx dans ServerStorage sous le nom « Map_Lobby_v3 »). Copie adaptée de l'installeur du lobby
# v2 (mêmes conventions), avec en plus : RAMPES en coin (WedgePart, bord en pente douce de la place), pièces du TOIT
# (« Toit_<Famille> », « Toit_Neon » : attribut Secteur = « Toit », ombres à régler par le pilote), écran d'état du
# portail (Portail_Jouer_Ecran), nouveaux marqueurs (Rond_*, *_Vortex, Presentoir_*, Puits_Lumiere, Lumiere_Toit_*),
# néons des socles de caisses. Il :
#   - retire le PackageLink, redresse le modèle grâce aux 4 marqueurs d'orientation (orientation + échelle), puis
#     les supprime ;
#   - vérifie la position de chaque cube-marqueur du FBX contre la donnée embarquée, puis le remplace par une Part
#     PROPRE (invisible, Anchored, sans collision / requête / toucher) dans MapLobby_v3.Marqueurs, aux conventions du
#     pilote (spawns, zones, portails, enseignes, tableaux, socles, caisses de décor, présentoir) ;
#   - règle chaque MeshPart (décor : ni collision, ni requête) + SurfaceAppearance de sa famille (images GRIDLOCK,
#     teintes) ; néons en Material Neon ; panneaux (Enseigne_* / Tableau_* du FBX) renommés Panneau_<nom>, couleur
#     unie (le pilote pose ses SurfaceGui sur les Part-marqueurs du même nom) ;
#   - crée les collisions invisibles exactes (boîtes, cylindres, rampes) depuis lobby_donnees.json, avec les
#     attributs Famille et Zone (Zone = « Noel » : tout ce qui part après les fêtes) ;
#   - range le tout dans ServerStorage.MapLobby_v3 (dossiers Visuel / Collisions / Marqueurs), WorldPivot =
#     CFrame.new(0, 0, 0) = centre de la place, dessus du sol à Y = 0. Un MapLobby_v3 déjà là est renommé
#     MapLobby_v3_ancien. Le lobby en service (ServerStorage.MapLobby) n'est pas touché : le pilote renomme.
# Même DA que GRIDLOCK / VERTEX : mêmes images (déjà en ligne), les familles en plus sont les mêmes images teintées
# => aucun upload. On peut passer d'autres IDs en arguments si besoin.
# usage : python -I lobby_installer_gen.py [lobby_donnees.json] [sortie.lua] [ids : sol bleu orange mur caisse caisse_normale]
import sys, json, os

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v3"
a = sys.argv[1:]
src = a[0] if len(a) > 0 else os.path.join(ICI, "lobby_donnees.json")
dst = a[1] if len(a) > 1 else os.path.join(ICI, "lobby_installer.lua")
# IDs des images de GRIDLOCK (blender/gridlock/gridlock_installer.lua) : fichiers identiques à lobby/monde/textures
IDS_GRIDLOCK = ["137837774134668", "109731399312651", "105414216855619", "111471146470267", "92499916364706", "123589441375235"]
ids = dict(zip(("sol", "bleu", "orange", "mur", "caisse", "caisse_n"), a[2:8] if len(a) >= 8 else IDS_GRIDLOCK))
d = json.load(open(src, encoding="utf-8"))

IMAGE_ID = {"Gridlock_sol.png": ids["sol"], "Gridlock_bleu.png": ids["bleu"], "Gridlock_orange.png": ids["orange"],
            "Gridlock_mur.png": ids["mur"], "Gridlock_caisse.png": ids["caisse"]}
images = d.get("images_familles") or {
    "sol": "Gridlock_sol.png", "mur": "Gridlock_mur.png", "bleu": "Gridlock_bleu.png", "orange": "Gridlock_orange.png",
    "caisse": "Gridlock_caisse.png", "blanc": "Gridlock_mur.png", "violet": "Gridlock_bleu.png",
    "or": "Gridlock_orange.png", "vert": "Gridlock_bleu.png", "rose": "Gridlock_orange.png",
    "cyan": "Gridlock_bleu.png", "rouge": "Gridlock_orange.png", "gris": "Gridlock_mur.png", "neon": None}

def n(v):
    return "%.7g" % v

def v3(t):
    return "{%s,%s,%s}" % tuple(n(x) for x in t)

def val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return n(v)
    return json.dumps(str(v), ensure_ascii=False)

def rgb(c):
    return "Color3.fromRGB(%d, %d, %d)" % tuple(c)

# familles (teinte + image) : toutes celles du JSON sauf le néon (pas d'image)
tex = ",\n\t".join('%s = "rbxassetid://%s"' % (f if f != "or" else '["or"]', IMAGE_ID[images[f]])
                   for f in d["familles"] if images.get(f))
teinte = ",\n\t".join("%s = %s" % (f if f != "or" else '["or"]', rgb(c)) for f, c in d["familles"].items())
neon = ", ".join("%s = %s" % (z, rgb(c)) for z, c in d["neon"].items())

cols = []
for c in d["collisions"]:
    if c["t"] == "box":
        cols.append('{"b",%s,%s,"%s","%s"}' % (v3(c["c"]), v3(c["s"]), c["fam"], c["zone"]))
    elif c["t"] == "boxr":
        cols.append('{"o",%s,%s,%s,"%s","%s"}' % (v3(c["c"]), v3(c["s"]), n(c["rotY"]), c["fam"], c["zone"]))
    elif c["t"] == "cyl":
        cols.append('{"c",%s,%s,%s,"%s","%s"}' % (v3(c["c"]), n(c["h"]), n(c["d"]), c["fam"], c["zone"]))
    elif c["t"] == "wedge":
        cols.append('{"w",%s,%s,%s,"%s","%s"}' % (v3(c["c"]), v3(c["s"]), v3(c["haut_vers"]), c["fam"], c["zone"]))
    else:
        raise ValueError("collision inconnue : %r" % c)

pan = {}
for prefixe, cle in (("Enseigne_", "enseignes"), ("Tableau_", "tableaux"), ("Ecran_", "ecrans"),
                     ("Portail_", "ecrans_portails")):
    for nom, e in d[cle].items():
        pan[prefixe + nom] = e
pans = []
for nom, e in pan.items():
    pans.append('["%s"] = {%s, %s, %s}' % (nom, "{%d,%d,%d}" % tuple(e["couleur"]), v3(e["centre_panneau"]),
                                            val(e["texte"] or "")))

marqs = []
for nom, m in d["marqueurs"].items():
    attrs = m.get("attributs") or {}
    a_lua = "{%s}" % ", ".join("%s = %s" % (k, val(v)) for k, v in attrs.items())
    marqs.append('{"%s",%s,%s,%s,%s,%s}' % (nom, v3(m["pos"]), v3(m["taille"]),
                                            v3(m["regard"]) if "regard" in m else "false",
                                            n(m["rotY"]) if "rotY" in m else "false", a_lua))

lua = r'''-- INSTALLEUR DU LOBBY v3 (généré par blender/lobby/monde_v3/lobby_installer_gen.py) : Studio, mode Edit
-- Même DA que GRIDLOCK / VERTEX : mêmes images (IDs de GRIDLOCK), familles en plus = mêmes images teintées.
local SS = game:GetService("ServerStorage")
local src = SS:FindFirstChild("Map_Lobby_v3")
assert(src, "insérer d'abord le modèle Map_Lobby_v3.fbx dans ServerStorage sous le nom Map_Lobby_v3")
local TEX = {
	__TEX__,
}
-- relief (normal map OpenGL) : seulement les caisses en bois
local RELIEF = { caisse = "rbxassetid://__RELIEF__" }
-- teinte de chaque famille (SurfaceAppearance.Color) : celles de GRIDLOCK pour sol / mur / bleu / orange / caisse
local TEINTE = {
	__TEINTE__,
}
-- couleur des pièces de collision (éclats d'impact) : celle qu'on voit à l'écran
local COULEUR_COL = { caisse = Color3.fromRGB(248, 124, 40) }
-- néons (Material Neon) : couleur selon la clé (nom « Neon_<clé> » ; « Toit_Neon » = lampes du toit -> NEON.Toit)
local NEON = { __NEON__ }
local FAM = { Sol = "sol", Mur = "mur", Bleu = "bleu", Orange = "orange", Caisse = "caisse", Blanc = "blanc",
	Violet = "violet", Or = "or", Vert = "vert", Rose = "rose", Cyan = "cyan", Rouge = "rouge", Gris = "gris" }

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
-- vérifier l'axe (Blender (x, y, z) -> Roblox (x, z, -y)) et l'échelle (100 studs), puis supprimer ces 4 marqueurs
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
assert(O.Magnitude < 0.05, "origine mal placée : " .. tostring(O))
for _, n in { "Marqueur_Origine", "Marqueur_X", "Marqueur_Y", "Marqueur_Z" } do
	src:FindFirstChild(n, true):Destroy()
end

-- panneaux : couleur, centre du panneau visible (repère du lobby), texte provisoire (indication pour le pilote)
local PAN = {
	__PAN__,
}
-- marqueurs : { nom, centre de la Part, taille, regard (LookVector) ou false, rotY (degrés) ou false, attributs }
local MARQ = {
	__MARQ__,
}
-- collisions : {"b", centre, taille, famille, zone} | {"o", centre, taille, rotY (degrés), famille, zone} (boîte
--              tournée autour du haut) | {"c", centre, hauteur, diamètre, famille, zone}
--              | {"w", centre, taille (largeur, hauteur, longueur), direction du côté HAUT, famille, zone} (rampe)
local COLS = {
	__COLS__,
}

local map = Instance.new("Model")
map.Name = "MapLobby_v3"
local visuel = Instance.new("Folder"); visuel.Name = "Visuel"; visuel.Parent = map
local col = Instance.new("Folder"); col.Name = "Collisions"; col.Parent = map
local marq = Instance.new("Folder"); marq.Name = "Marqueurs"; marq.Parent = map

local parNom = {}
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		assert(not parNom[p.Name], "nom en double dans le FBX : " .. p.Name)
		parNom[p.Name] = p
	end
end

-- 1) marqueurs : on vérifie le cube du FBX (ou le panneau du même nom), puis Part propre aux conventions du pilote
local ecartMax, nm = 0, 0
for _, m in MARQ do
	local nom, c, s, regard, rotY, attrs = m[1], Vector3.new(table.unpack(m[2])), m[3], m[4], m[5], m[6]
	local cube = parNom[nom]
	assert(cube, "absent du FBX : " .. nom)
	local attendu = PAN[nom] and Vector3.new(table.unpack(PAN[nom][2])) or c
	ecartMax = math.max(ecartMax, (cube.Position - (O + attendu)).Magnitude)
	if not PAN[nom] then
		cube:Destroy()
		parNom[nom] = nil
	end
	local p = Instance.new("Part")
	p.Name = nom
	p.Size = Vector3.new(s[1], s[2], s[3])
	local q = O + c
	if rotY then
		p.CFrame = CFrame.new(q) * CFrame.Angles(0, math.rad(rotY), 0)     -- X = longueur de la caisse
	elseif regard then
		p.CFrame = CFrame.lookAt(q, q + Vector3.new(table.unpack(regard)))
	else
		p.CFrame = CFrame.new(q)
	end
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Material = Enum.Material.SmoothPlastic
	for k, v in attrs do p:SetAttribute(k, v) end
	p.Parent = marq
	nm += 1
end
assert(ecartMax < 0.3, string.format("marqueurs du FBX décalés de %.2f stud par rapport aux données", ecartMax))

-- 2) décor : familles texturées, néons, panneaux
local nv, np, nn = 0, 0, 0
for _, p in src:GetDescendants() do
	if p:IsA("MeshPart") then
		local nom = p.Name
		local pre, suite = string.match(nom, "^(%a+)_(.+)$")
		if pre == "Toit" then pre, suite = suite, "Toit" end      -- « Toit_Blanc » -> famille Blanc, secteur Toit
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.DoubleSided = false
		for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		if PAN[nom] then
			p.Name = "Panneau_" .. nom
			p.Material = Enum.Material.SmoothPlastic
			p.Color = Color3.fromRGB(table.unpack(PAN[nom][1]))
			p.CastShadow = true
			p:SetAttribute("Panneau", nom)
			np += 1
		elseif pre == "Neon" then
			assert(NEON[suite], "néon inconnu : " .. nom)
			p.Material = Enum.Material.Neon
			p.Color = NEON[suite]
			p.CastShadow = false
			p:SetAttribute("Famille", "neon")
			p:SetAttribute("Zone", suite)
			p:SetAttribute("Secteur", suite)              -- « Noel », « Grille », « Toit », ou la clé du néon
			nn += 1
		else
			local fam = FAM[pre]
			assert(fam, "famille inconnue : " .. nom)
			p.CastShadow = fam ~= "sol"                  -- toit compris : le pilote dose ses ombres (Secteur « Toit »)
			p.Material = Enum.Material.SmoothPlastic
			p.Color = COULEUR_COL[fam] or TEINTE[fam]
			p:SetAttribute("Famille", fam)
			p:SetAttribute("Secteur", suite)            -- « Noel » : le décor de Noël (à retirer après les fêtes)
			local sa = Instance.new("SurfaceAppearance")
			sa.ColorMap = TEX[fam]
			sa.Color = TEINTE[fam]
			if RELIEF[fam] then sa.NormalMap = RELIEF[fam] end
			sa.Parent = p
			nv += 1
		end
		p.Parent = visuel
	end
end
src:Destroy()

-- 3) collisions invisibles (repère : origine du lobby en O)
local nb, no, nc, nw = 0, 0, 0, 0
for _, e in COLS do
	local c = O + Vector3.new(table.unpack(e[2]))
	local p, fam, zone
	if e[1] == "b" then
		p = Instance.new("Part")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		p.CFrame = CFrame.new(c)
		fam, zone = e[4], e[5]
		nb += 1
	elseif e[1] == "o" then
		p = Instance.new("Part")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		p.CFrame = CFrame.new(c) * CFrame.Angles(0, math.rad(e[4]), 0)
		fam, zone = e[5], e[6]
		no += 1
	elseif e[1] == "c" then
		-- cylindre vertical : l'axe d'une Part Cylinder est son X local -> on le couche sur Y
		p = Instance.new("Part")
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(e[3], e[4], e[4])
		p.CFrame = CFrame.new(c) * CFrame.Angles(0, 0, math.pi / 2)
		fam, zone = e[5], e[6]
		nc += 1
	elseif e[1] == "w" then
		-- rampe : le côté HAUT d'une WedgePart est vers son +Z local ; lookAt(c, c - d) met +Z local sur d
		p = Instance.new("WedgePart")
		p.Size = Vector3.new(e[3][1], e[3][2], e[3][3])
		local dv = Vector3.new(table.unpack(e[4])).Unit
		p.CFrame = CFrame.lookAt(c, c - dv)
		fam, zone = e[5], e[6]
		nw += 1
	else
		error("collision inconnue : " .. tostring(e[1]))
	end
	p.Name = "Col_" .. fam
	p.Anchored = true
	p.CanCollide = true
	p.CanQuery = true
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Material = Enum.Material.SmoothPlastic
	p.Color = COULEUR_COL[fam] or TEINTE[fam] or Color3.new(1, 1, 1)   -- couleur des éclats d'impact éventuels
	p:SetAttribute("Famille", fam)
	p:SetAttribute("Zone", zone)
	p.Parent = col
end

map.WorldPivot = CFrame.new(0, 0, 0)          -- centre de la place, dessus du sol à Y = 0
local ancien = SS:FindFirstChild("MapLobby_v3")
if ancien then ancien.Name = "MapLobby_v3_ancien" end
map.Parent = SS
return string.format("MapLobby_v3 : %d MeshParts texturés + %d panneaux (enseignes, tableaux, écrans) + %d néons ; %d marqueurs (écart FBX max %.3f) ; collisions : %d boîtes droites, %d boîtes tournées, %d cylindres, %d rampes ; %s",
	nv, np, nn, nm, ecartMax, nb, no, nc, nw, rapport)
'''
lua = (lua.replace("__TEX__", tex).replace("__RELIEF__", ids["caisse_n"]).replace("__TEINTE__", teinte)
       .replace("__NEON__", neon).replace("__PAN__", ",\n\t".join(pans)).replace("__MARQ__", ",\n\t".join(marqs))
       .replace("__COLS__", ",\n\t".join(cols)))
assert "__" not in lua.replace("__index", ""), "gabarit mal rempli"
open(dst, "w", encoding="utf-8").write(lua)
print("écrit", dst, len(lua), "octets ;", len(cols), "collisions,", len(marqs), "marqueurs,", len(pans), "panneaux ; IDs :", ids)
