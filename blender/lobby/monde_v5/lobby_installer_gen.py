# -*- coding: utf-8 -*-
"""
LOBBY v5 — INSTALLEUR COMMUN (agent LOBBY 3D) : génère blender/lobby/monde_v5/lobby_installer.lua

Lancer (Blender en arrière-plan : il lit les FBX pour connaître la place exacte de chaque MeshPart) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P lobby_installer_gen.py
Sans Blender (python -I lobby_installer_gen.py) : réutilise refs_pieces.json (écrit au dernier passage Blender).

Pièces lues : monde_v5/lobby_donnees.json (Lobby) + blender/lobby/v5_*/<piece>_donnees.json (format INTERFACES §5).

Dans Studio (mode Edit) :
  1. insérer chaque FBX dans ServerStorage et le renommer Import_<Piece> : Import_Lobby (Map_Lobby_v5.fbx),
     Import_Dome, Import_Fontaine, Import_Podium, Import_Boutique, Import_Noel ;
  2. coller les IDs des images envoyées dans les tables IMAGES / CIEL en haut de lobby_installer.lua (vide = repli
     sans image : couleur + matériau) ;
  3. lancer lobby_installer.lua dans la barre de commande. Il :
     - détruit l'ancien ServerStorage.MapLobby_v5 (on peut le relancer autant qu'on veut : les Import_* ne sont
       que COPIÉS, jamais modifiés) ;
     - remet chaque pièce à sa place exacte (4 cubes d'orientation s'il y en a, sinon 3 MeshParts de référence),
       à l'échelle 1, puis vérifie TOUTES les MeshParts (écart max affiché) ;
     - range tout dans ServerStorage.MapLobby_v5 : Visuel/<Piece> (MeshParts : ni collision, ni requête, ni toucher ;
       famille -> matériau, couleur, transparence, ombre, SurfaceAppearance si l'ID est donné ; attributs Famille,
       Secteur, Piece + ceux du JSON), Collisions (Parts invisibles exactes : boîtes, cylindres, rampes),
       Marqueurs (Parts invisibles orientées, attributs) avec leurs lumières ; chaque Part porte l'attribut
       PieceLobby (= la pièce d'origine : Lobby, Dome...) ;
     - Secteur = « Noel » sur tout le Noël (le dossier Visuel/Noel compris) : le code le retire après les fêtes ;
       Secteur / Zone = « Grille » : la grille du portail classé ;
     - attributs du modèle : VersionLobby = 5, Sortie* (règle « dehors »), Skybox* et TextureNeige si remplis.
"""
import json, math, os, sys, glob

ICI = os.path.dirname(os.path.abspath(__file__))
LOBBY = os.path.dirname(ICI)
SORTIE = os.path.join(ICI, "lobby_installer.lua")
REFS = os.path.join(ICI, "refs_pieces.json")


# (INSTALLATION 2026-12-18) IDs des images envoyées par Open Cloud (user 1582569757) : gardés ICI pour qu'une
# régénération de lobby_installer.lua ne les perde pas (journal : docs/lobby_v5/installation/JOURNAL.md)
IDS_IMAGES = {
    "LV5_bois_couleur.png": "rbxassetid://90926561269110",
    "LV5_champagne_couleur.png": "rbxassetid://123119118948826",
    "LV5_champagne_metal.png": "rbxassetid://100650242433606",
    "LV5_champagne_rugosite.png": "rbxassetid://118502048114391",
    "LV5_terrazzo_couleur.png": "rbxassetid://100966189164888",
    "LV5_terrazzo_rugosite.png": "rbxassetid://114204248483363",
    "Noel_Sapin_couleur.png": "rbxassetid://112105440940458",
}
IDS_CIEL = {
    "SkyboxBk": "rbxassetid://89182986058722", "SkyboxDn": "rbxassetid://117740612226937",
    "SkyboxFt": "rbxassetid://115029159718882", "SkyboxLf": "rbxassetid://77952189782978",
    "SkyboxRt": "rbxassetid://78107389681345", "SkyboxUp": "rbxassetid://96013800934661",
}
ID_NEIGE = "rbxassetid://106226094323017"
try:
    import bpy
    import mathutils
except ImportError:
    bpy = None


def lire_pieces():
    pieces = [("Lobby", os.path.join(ICI, "lobby_donnees.json"))]
    for f in sorted(glob.glob(os.path.join(LOBBY, "v5_*", "*_donnees.json"))):
        pieces.append((None, f))
    out = []
    for nom, f in pieces:
        d = json.load(open(f, encoding="utf-8"))
        nom = nom or d.get("piece") or os.path.basename(f).split("_")[0].capitalize()
        out.append((nom, os.path.dirname(f), d))
    return out


# ------------------------------------------------------------------------------------------------------------
# 1. références : centre et taille (repère Roblox) de chaque MeshPart de chaque FBX (Blender en arrière-plan)
# ------------------------------------------------------------------------------------------------------------
def refs_blender(pieces):
    refs = {}
    for nom, dossier, d in pieces:
        fbx = os.path.join(dossier, d.get("fbx") or "")
        if not os.path.isfile(fbx):
            print("FBX absent pour", nom, fbx)
            continue
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        bpy.ops.import_scene.fbx(filepath=fbx)
        dg = bpy.context.evaluated_depsgraph_get()
        r = {}
        for o in bpy.data.objects:
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            if len(me.vertices) == 0:
                ev.to_mesh_clear()
                continue
            M = o.matrix_world
            xs, ys, zs = [], [], []
            for v in me.vertices:
                w = M @ v.co
                xs.append(w.x)
                ys.append(w.y)
                zs.append(w.z)
            ev.to_mesh_clear()
            c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)
            s = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
            r[o.name] = {"c": [round(c[0], 4), round(c[2], 4), round(-c[1], 4)],
                         "s": [round(s[0], 4), round(s[2], 4), round(s[1], 4)]}
        refs[nom] = {"fbx": os.path.basename(fbx), "parts": r}
        print("refs", nom, len(r), "MeshParts")
    json.dump(refs, open(REFS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return refs


def ancres(parts):
    """3 MeshParts de référence : A, B les plus éloignées, C la plus loin de la droite AB (fausse si alignées)"""
    noms = [n for n in parts if not n.startswith("Marqueur_")]
    if len(noms) < 2:
        return None
    P = {n: parts[n]["c"] for n in noms}
    d2 = lambda a, b: sum((a[i] - b[i]) ** 2 for i in range(3))
    best = max(((a, b) for i, a in enumerate(noms) for b in noms[i + 1:]), key=lambda ab: d2(P[ab[0]], P[ab[1]]))
    A, B = best
    ab = [P[B][i] - P[A][i] for i in range(3)]
    L = math.sqrt(sum(v * v for v in ab)) or 1.0
    e = [v / L for v in ab]

    def dist_ligne(n):
        v = [P[n][i] - P[A][i] for i in range(3)]
        t = sum(v[i] * e[i] for i in range(3))
        return math.sqrt(max(sum((v[i] - t * e[i]) ** 2 for i in range(3)), 0.0))
    C = max(noms, key=dist_ligne)
    return [A, B, C if dist_ligne(C) > 1.0 else None]


# ------------------------------------------------------------------------------------------------------------
# 2. Lua
# ------------------------------------------------------------------------------------------------------------
def n(v):
    return "%.7g" % v


def v3(t):
    return "{%s,%s,%s}" % tuple(n(x) for x in t)


def lstr(s):
    return json.dumps(str(s), ensure_ascii=False)


def val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v):
        return "Vector3.new(%s, %s, %s)" % tuple(n(x) for x in v)
    if isinstance(v, (int, float)):
        return n(v)
    return lstr(v)


def table_attrs(a):
    a = {k: v for k, v in (a or {}).items() if isinstance(v, (bool, int, float, str, list, tuple))}
    return "{%s}" % ", ".join("[%s] = %s" % (lstr(k), val(v)) for k, v in a.items())


MATS = {"SmoothPlastic", "Plastic", "Metal", "Glass", "Neon", "Wood", "WoodPlanks", "Snow", "Marble", "Granite",
        "Concrete", "Slate", "Fabric", "Ice", "Foil", "DiamondPlate", "Sand", "Pebble", "Brick"}


def familles(pieces):
    """famille -> {rgb, mat, tr, refl, ombre, tex = {couleur, rugosite, metal}} : les miennes d'abord (DA), puis les
    nouvelles des autres (familles_nouvelles / familles_conseils / familles)"""
    F = {}
    for nom, dossier, d in pieces:
        if nom == "Lobby":
            for f, e in d["familles"].items():
                F[f] = {"rgb": e["rgb"], "mat": e["materiau"], "tr": e["transparence"], "refl": e["reflexion"],
                        "ombre": e["ombre"], "tex": {"couleur": e.get("texture_couleur"),
                                                     "rugosite": e.get("texture_rugosite"),
                                                     "metal": e.get("texture_metal")}}
    for nom, dossier, d in pieces:
        if nom == "Lobby":
            continue
        for cle in ("familles_nouvelles", "familles_conseils", "familles"):
            for f, e in (d.get(cle) or {}).items():
                if f in F:
                    continue
                if isinstance(e, list):
                    e = {"rgb": e}
                mat = e.get("materiau") or ("Neon" if f.startswith(("neon", "led")) else "SmoothPlastic")
                F[f] = {"rgb": e.get("rgb", [200, 200, 200]), "mat": mat if mat in MATS else "SmoothPlastic",
                        "tr": e.get("transparence", 0), "refl": e.get("reflexion", 0),
                        "ombre": mat not in ("Neon", "Glass"), "tex": {}}
    return F


def collisions_lua(nom, d):
    out = []
    for i, c in enumerate(d.get("collisions") or []):
        t = c.get("t") or c.get("type") or "box"
        fam = c.get("fam") or c.get("famille") or ""
        zone = c.get("zone") or (c.get("attributs") or {}).get("Zone") or ""
        sect = c.get("secteur") or (c.get("attributs") or {}).get("Secteur") or ""
        attrs = dict(c.get("attributs") or {})
        if c.get("role"):
            attrs["Role"] = c["role"]
        cnom = c.get("nom") or ("Col_" + (fam or nom))
        base = '%s, %s, %s, %s, %s, %s' % (lstr(cnom), lstr(fam), lstr(zone), lstr(sect), lstr(nom), table_attrs(attrs))
        if t == "boxcf":
            out.append('{"f", {%s}, %s, %s}' % (",".join(n(x) for x in c["cf"]), v3(c["s"]), base))
            continue
        cc = c.get("c") or c.get("centre")
        r = c.get("r") or [0, 0, 0]
        if t == "cyl":
            if "s" in c:
                s = c["s"]
            else:                            # (h, d) vertical
                s, r = [c["h"], c["d"], c["d"]], [0, 0, 90]
            out.append('{"c", %s, %s, %s, %s}' % (v3(cc), v3(s), v3(r), base))
        elif t in ("box", "boxr"):
            if t == "boxr" and "rotY" in c:
                r = [0, c["rotY"], 0]
            out.append('{"b", %s, %s, %s, %s}' % (v3(cc), v3(c["s"]), v3(r), base))
        elif t == "wedge":
            out.append('{"w", %s, %s, %s, %s}' % (v3(cc), v3(c["s"]), v3(r), base))
        else:
            raise ValueError("collision inconnue (%s) : %r" % (nom, c))
    return out


def marqueurs_lua(nom, d):
    m = d.get("marqueurs") or {}
    items = list(m.items()) if isinstance(m, dict) else [(e.get("nom"), e) for e in m]
    out = []
    for mn, e in items:
        out.append('{%s, %s, %s, %s, %s, %s, %s, %s}' % (
            lstr(mn), lstr(nom), v3(e["pos"]), v3(e.get("taille") or [1, 1, 1]),
            v3(e["regard"]) if e.get("regard") else "false", v3(e["haut"]) if e.get("haut") else "false",
            n(e["rotY"]) if e.get("rotY") is not None else "false", table_attrs(e.get("attributs"))))
    return out


def lumieres_lua(nom, d):
    out = []
    for l in d.get("lumieres") or []:
        if not isinstance(l, dict) or not l.get("marqueur"):
            continue
        out.append('{%s, %s, %s, %s, %s, %s, %s, %s}' % (
            lstr(l.get("type", "PointLight")), lstr(l["marqueur"]), v3(l.get("couleur", [255, 255, 255])),
            n(l.get("portee", 12)), n(l.get("luminosite", 1)), n(l.get("angle", 90)), lstr(l.get("face", "Front")),
            "true" if l.get("ombres") else "false"))
    return out


def objets_lua(nom, d, refs_piece, F, textures_objet):
    objets = d.get("objets") or {}
    if isinstance(objets, list):
        objets = {o.get("nom"): o for o in objets}
    parts = refs_piece["parts"]
    out = []
    inconnus = []
    for pn, r in sorted(parts.items()):
        if pn.startswith("Marqueur_"):
            continue
        o = objets.get(pn)
        if o is None:
            inconnus.append(pn)
            o = {}
        fam = o.get("famille") or ""
        if fam and fam not in F:
            F[fam] = {"rgb": [200, 200, 200], "mat": "Neon" if fam.startswith(("neon", "led")) else "SmoothPlastic",
                      "tr": 0, "refl": 0, "ombre": True, "tex": {}}
        sect = o.get("secteur") or (o.get("attributs") or {}).get("Secteur") or ("Noel" if nom == "Noel" else "")
        props = {k: v for k, v in (o.get("proprietes") or {}).items() if isinstance(v, (bool, int, float))}
        tex = textures_objet.get(pn) or {}
        champs = ["%s = %s" % (k, val(v)) for k, v in props.items()]
        champs += ["TEX_%s = %s" % (k, lstr(os.path.basename(v))) for k, v in tex.items()]
        out.append('[%s] = {%s, %s, %s, %s, %s, {%s}}' % (
            lstr(pn), lstr(fam), lstr(sect), v3(r["c"]), v3(r["s"]), table_attrs(o.get("attributs")), ", ".join(champs)))
    return out, inconnus


def generer(pieces, refs):
    F = familles(pieces)
    images = set()
    for f, e in F.items():
        for k, v in (e.get("tex") or {}).items():
            if v:
                images.add(v)
    blocs = []
    rapport = []
    for nom, dossier, d in pieces:
        if nom not in refs:
            rapport.append("%s : FBX absent, pièce ignorée" % nom)
            continue
        rp = refs[nom]
        tex_obj = {}
        for k, e in (d.get("textures") or {}).items():
            if isinstance(e, dict) and k in rp["parts"]:
                tex_obj[k] = {kk: vv for kk, vv in e.items() if kk in ("couleur", "rugosite", "metal", "normale")}
                images.update(os.path.basename(v) for v in tex_obj[k].values())
        objs, inconnus = objets_lua(nom, d, rp, F, tex_obj)
        an = ancres(rp["parts"])
        cubes = all(("Marqueur_" + k) in rp["parts"] for k in ("Origine", "X", "Y", "Z"))
        blocs.append({
            "nom": nom, "objs": objs, "cols": collisions_lua(nom, d), "marqs": marqueurs_lua(nom, d),
            "lums": lumieres_lua(nom, d), "cubes": cubes, "ancres": an})
        rapport.append("%s : %d MeshParts, %d collisions, %d marqueurs, %d lumières, %s%s" % (
            nom, len(objs), len(blocs[-1]["cols"]), len(blocs[-1]["marqs"]), len(blocs[-1]["lums"]),
            "cubes d'orientation" if cubes else "ancres %s" % an,
            (" ; SANS famille dans le JSON : " + ", ".join(inconnus)) if inconnus else ""))
    fam_lua = []
    for f, e in sorted(F.items()):
        t = e.get("tex") or {}
        fam_lua.append('[%s] = {rgb = {%d, %d, %d}, mat = %s, tr = %s, refl = %s, ombre = %s, couleur = %s, '
                       'rugosite = %s, metal = %s}' % (
                           lstr(f), *[int(x) for x in e["rgb"]], lstr(e["mat"]), n(e["tr"]), n(e["refl"]),
                           "true" if e["ombre"] else "false", lstr(t.get("couleur") or ""),
                           lstr(t.get("rugosite") or ""), lstr(t.get("metal") or "")))
    pieces_lua = []
    for b in blocs:
        an = b["ancres"] or [None, None, None]
        pieces_lua.append('''	{
		nom = %s, cubes = %s, ancres = {%s},
		parts = {
			%s
		},
		cols = {
			%s
		},
		marqs = {
			%s
		},
		lums = {
			%s
		},
	}''' % (lstr(b["nom"]), "true" if b["cubes"] else "false",
            ", ".join(lstr(a) if a else "false" for a in an),
            ",\n\t\t\t".join(b["objs"]), ",\n\t\t\t".join(b["cols"]), ",\n\t\t\t".join(b["marqs"]),
            ",\n\t\t\t".join(b["lums"])))
    img_lua = ",\n\t".join('[%s] = %s' % (lstr(i), lstr(IDS_IMAGES.get(i, ""))) for i in sorted(images))
    ciel_lua = ", ".join('%s = %s' % (k, lstr(IDS_CIEL.get(k, ""))) for k in ("SkyboxBk", "SkyboxDn", "SkyboxFt", "SkyboxLf", "SkyboxRt", "SkyboxUp"))
    lua = GABARIT.replace("__IMAGES__", img_lua).replace("__CIEL__", ciel_lua).replace("__NEIGE__", lstr(ID_NEIGE)) \
        .replace("__FAMILLES__", ",\n\t".join(fam_lua)) \
        .replace("__PIECES__", ",\n".join(pieces_lua))
    assert "__" not in lua.replace("__index", ""), "gabarit mal rempli"
    open(SORTIE, "w", encoding="utf-8").write(lua)
    print("écrit", SORTIE, len(lua), "octets")
    for l in rapport:
        print("  ", l)
    print("   images à envoyer :", ", ".join(sorted(images)))


GABARIT = r'''-- INSTALLEUR COMMUN DU LOBBY v5 (généré par blender/lobby/monde_v5/lobby_installer_gen.py, agent LOBBY 3D)
-- Studio, mode Edit, barre de commande. Avant : chaque FBX inséré dans ServerStorage sous le nom Import_<Piece>.
-- Relançable : détruit l'ancien ServerStorage.MapLobby_v5 ; les Import_* sont copiés, jamais modifiés.
local SS = game:GetService("ServerStorage")

-- ====== À REMPLIR PAR LE PILOTE après envoi des images (Asset Manager / Creator Hub) : "rbxassetid://123..." ======
-- (vide = repli sans image : couleur + matériau Roblox de la famille)
local IMAGES = {
	__IMAGES__,
}
-- ciel du DÔME (blender/lobby/v5_dome/ciel/Ciel_*.png) et flocon (v5_dome/textures/flocon.png) : attributs du
-- modèle lus par Lumiere.lua (agent MONDE) ; vide = rien n'est posé
local CIEL = { __CIEL__ }
local TEXTURE_NEIGE = __NEIGE__
-- ===================================================================================================================

-- familles (DA) : couleur, matériau, transparence, reflet, ombre portée, images de la SurfaceAppearance
local FAMILLES = {
	__FAMILLES__,
}

-- pièces : parts = { [nom MeshPart] = {famille, secteur, centre attendu, taille attendue, attributs, propriétés} }
-- cols = {forme, ...} : "b" boîte {centre, taille, r (degrés, CFrame.fromOrientation)}, "c" cylindre (Part Cylinder,
-- taille (h, d, d), r), "w" rampe (WedgePart, côté HAUT vers son +Z local), "f" boîte en CFrame complet (12 nombres)
-- marqs = {nom, pièce, centre, taille, regard ou false, haut ou false, rotY ou false, attributs}
-- lums = {type, marqueur, couleur, portée, luminosité, angle, face, ombres}
local PIECES = {
__PIECES__
}

local function rgb(t) return Color3.fromRGB(t[1], t[2], t[3]) end
local function V(t) return Vector3.new(t[1], t[2], t[3]) end
local rapport, alertes = {}, {}
local function alerte(s) table.insert(alertes, s); warn("[LOBBY v5] " .. s) end

local ancien = SS:FindFirstChild("MapLobby_v5")
if ancien then ancien:Destroy() end
local map = Instance.new("Model")
map.Name = "MapLobby_v5"
local visuel = Instance.new("Folder"); visuel.Name = "Visuel"; visuel.Parent = map
local colDossier = Instance.new("Folder"); colDossier.Name = "Collisions"; colDossier.Parent = map
local marqDossier = Instance.new("Folder"); marqDossier.Name = "Marqueurs"; marqDossier.Parent = map

local function poserImage(sa, prop, fichier)
	local id = fichier ~= "" and IMAGES[fichier] or ""
	if id == nil or id == "" then return false end
	local ok = pcall(function() sa[prop .. "Content"] = Content.fromUri(id) end)
	if not ok then ok = pcall(function() sa[prop] = id end) end
	return ok
end

local function habiller(p, fam, secteur, piece, attrs, props)
	local F = FAMILLES[fam]
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
	if F then
		local okMat, mat = pcall(function() return Enum.Material[F.mat] end)
		p.Material = okMat and mat or Enum.Material.SmoothPlastic
		p.Color = rgb(F.rgb)
		p.Transparency = F.tr
		p.Reflectance = F.refl
		p.CastShadow = F.ombre
		if F.mat ~= "Neon" and F.mat ~= "Glass" and (F.couleur ~= "" or F.rugosite ~= "" or F.metal ~= "") then
			local sa = Instance.new("SurfaceAppearance")
			local a = poserImage(sa, "ColorMap", F.couleur)
			local b = poserImage(sa, "RoughnessMap", F.rugosite)
			local c = poserImage(sa, "MetalnessMap", F.metal)
			if a or b or c then
				sa.Parent = p
			else
				sa:Destroy()
			end
		end
	else
		alerte("famille inconnue « " .. tostring(fam) .. " » : " .. piece .. "/" .. p.Name)
	end
	-- images propres à un objet (ex. Noel_Sapin)
	if props.TEX_couleur or props.TEX_rugosite or props.TEX_normale or props.TEX_metal then
		local sa = Instance.new("SurfaceAppearance")
		local ok = false
		ok = poserImage(sa, "ColorMap", props.TEX_couleur or "") or ok
		ok = poserImage(sa, "RoughnessMap", props.TEX_rugosite or "") or ok
		ok = poserImage(sa, "NormalMap", props.TEX_normale or "") or ok
		ok = poserImage(sa, "MetalnessMap", props.TEX_metal or "") or ok
		if ok then
			for _, s in p:GetChildren() do if s:IsA("SurfaceAppearance") and s ~= sa then s:Destroy() end end
			sa.Parent = p
		else
			sa:Destroy()
		end
	end
	for k, v in props do
		if string.sub(k, 1, 4) ~= "TEX_" then
			local ok = pcall(function() p[k] = v end)
			if not ok then alerte("propriété refusée " .. k .. " sur " .. p.Name) end
		end
	end
	p:SetAttribute("Famille", fam)
	p:SetAttribute("PieceLobby", piece)
	if secteur ~= "" then p:SetAttribute("Secteur", secteur) end
	for k, v in attrs do p:SetAttribute(k, v) end
end

-- remet un modèle importé à sa place (repère du lobby, échelle 1)
local function placer(modele, P)
	for _, d in modele:GetDescendants() do
		if d:IsA("PackageLink") then d:Destroy() end
	end
	local parNom = {}
	for _, d in modele:GetDescendants() do
		if d:IsA("MeshPart") then
			if parNom[d.Name] then alerte(P.nom .. " : nom en double dans le FBX : " .. d.Name) end
			parNom[d.Name] = d
		end
	end
	local function pos(nm) return parNom[nm] and parNom[nm].Position end
	if P.cubes and pos("Marqueur_Origine") and pos("Marqueur_X") and pos("Marqueur_Y") and pos("Marqueur_Z") then
		local k = 100 / (pos("Marqueur_X") - pos("Marqueur_Origine")).Magnitude
		if math.abs(k - 1) > 0.002 then modele:ScaleTo(modele:GetScale() * k) end
		local o = pos("Marqueur_Origine")
		local F = CFrame.fromMatrix(o, (pos("Marqueur_X") - o).Unit, (pos("Marqueur_Z") - o).Unit, -(pos("Marqueur_Y") - o).Unit)
		modele.WorldPivot = F
		modele:PivotTo(CFrame.new())
	else
		local A, B, C = P.ancres[1], P.ancres[2], P.ancres[3]
		assert(A and B and parNom[A] and parNom[B], P.nom .. " : MeshParts de référence absentes (" .. tostring(A) .. ", " .. tostring(B) .. ")")
		local eA, eB = V(P.parts[A][3]), V(P.parts[B][3])
		local k = (eB - eA).Magnitude / (pos(B) - pos(A)).Magnitude
		if math.abs(k - 1) > 0.002 then modele:ScaleTo(modele:GetScale() * k) end
		local function repere(a, b, c)
			local e1 = (b - a).Unit
			local v = c - a
			v = v - e1 * v:Dot(e1)
			return CFrame.fromMatrix(a, e1, v.Unit)
		end
		local corr
		if C and parNom[C] then
			corr = repere(eA, eB, V(P.parts[C][3])) * repere(pos(A), pos(B), pos(C)):Inverse()
		else
			-- pièces de révolution (centres alignés) : on prend la rotation des MeshParts (identité à l'export)
			local R = parNom[A].CFrame.Rotation
			corr = CFrame.new(eA) * R:Inverse() * CFrame.new(-pos(A))
		end
		modele:PivotTo(corr * modele:GetPivot())
	end
	-- contrôle : toutes les MeshParts à leur place (centre et taille)
	local ecart, ecartT = 0, 0
	for nm, e in P.parts do
		local p = parNom[nm]
		if not p then
			alerte(P.nom .. " : MeshPart absente de l'import : " .. nm)
		else
			ecart = math.max(ecart, (p.Position - V(e[3])).Magnitude)
			local s = p.Size
			ecartT = math.max(ecartT, math.abs(s.X - e[4][1]), math.abs(s.Y - e[4][2]), math.abs(s.Z - e[4][3]))
		end
	end
	if ecart > 0.3 then alerte(string.format("%s : MeshParts décalées de %.2f stud (pièce mal placée ?)", P.nom, ecart)) end
	return parNom, ecart, ecartT
end

-- ------------------------------------------------------------------ pièces (visuel)
local nPieces, nParts = 0, 0
for _, P in PIECES do
	local imp = SS:FindFirstChild("Import_" .. P.nom)
	if not imp then
		alerte("Import_" .. P.nom .. " absent de ServerStorage : pièce " .. P.nom .. " NON installée (visuel, collisions, marqueurs)")
		P.absente = true
		continue
	end
	local modele = imp:Clone()
	local parNom, ecart, ecartT = placer(modele, P)
	local dossier = Instance.new("Folder")
	dossier.Name = P.nom
	if P.nom == "Noel" then dossier:SetAttribute("Secteur", "Noel") end
	dossier.Parent = visuel
	local n = 0
	for nm, p in parNom do
		if string.sub(nm, 1, 9) == "Marqueur_" then
			p:Destroy()
		else
			local e = P.parts[nm]
			if not e then
				alerte(P.nom .. " : MeshPart inattendue (pas dans le JSON) : " .. nm)
				e = {"", P.nom == "Noel" and "Noel" or "", {0, 0, 0}, {0, 0, 0}, {}, {}}
			end
			habiller(p, e[1], e[2], P.nom, e[5], e[6])
			p.Parent = dossier
			n += 1
		end
	end
	modele:Destroy()
	nPieces += 1
	nParts += n
	table.insert(rapport, string.format("%s %d MeshParts (écart %.3f, taille %.3f)", P.nom, n, ecart, ecartT))
end

-- ------------------------------------------------------------------ collisions
local nCol = 0
for _, P in PIECES do
	if P.absente then continue end
	for _, e in P.cols do
		local forme = e[1]
		local p
		local nom, fam, zone, secteur, piece, attrs
		if forme == "f" then
			p = Instance.new("Part")
			p.Size = V(e[3])
			p.CFrame = CFrame.new(table.unpack(e[2]))
			nom, fam, zone, secteur, piece, attrs = e[4], e[5], e[6], e[7], e[8], e[9]
		else
			local c, s, r = V(e[2]), V(e[3]), e[4]
			if forme == "w" then
				p = Instance.new("WedgePart")
			else
				p = Instance.new("Part")
				if forme == "c" then p.Shape = Enum.PartType.Cylinder end
			end
			p.Size = s
			p.CFrame = CFrame.new(c) * CFrame.fromOrientation(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
			nom, fam, zone, secteur, piece, attrs = e[5], e[6], e[7], e[8], e[9], e[10]
		end
		p.Name = nom
		p.Anchored = true
		p.CanCollide = true
		p.CanQuery = true
		p.CanTouch = false
		p.CastShadow = false
		p.Transparency = 1
		p.Material = Enum.Material.SmoothPlastic
		local F = FAMILLES[fam]
		p.Color = F and rgb(F.rgb) or Color3.new(1, 1, 1)   -- couleur des éclats d'impact éventuels
		p:SetAttribute("Famille", fam)
		p:SetAttribute("PieceLobby", piece)
		if zone ~= "" then p:SetAttribute("Zone", zone) end
		if secteur ~= "" then p:SetAttribute("Secteur", secteur) end
		for k, v in attrs do p:SetAttribute(k, v) end
		p.Parent = colDossier
		nCol += 1
	end
end

-- ------------------------------------------------------------------ marqueurs (+ lumières)
local nMarq, nLum = 0, 0
local parMarq = {}
for _, P in PIECES do
	if P.absente then continue end
	for _, m in P.marqs do
		local nom, piece, c, s, regard, haut, rotY, attrs = m[1], m[2], V(m[3]), m[4], m[5], m[6], m[7], m[8]
		if parMarq[nom] then
			alerte("marqueur en double : " .. nom .. " (" .. parMarq[nom]:GetAttribute("PieceLobby") .. " et " .. piece .. ") : le 2e gagne")
			parMarq[nom]:Destroy()
		end
		local p = Instance.new("Part")
		p.Name = nom
		p.Size = Vector3.new(s[1], s[2], s[3])
		if rotY then
			p.CFrame = CFrame.new(c) * CFrame.Angles(0, math.rad(rotY), 0)
		elseif regard and haut then
			local look, up = V(regard).Unit, V(haut).Unit
			p.CFrame = CFrame.fromMatrix(c, look:Cross(up), up)
		elseif regard then
			local look = V(regard).Unit
			if math.abs(look.Y) > 0.99 then
				p.CFrame = CFrame.lookAt(c, c + look, Vector3.new(0, 0, -1))
			else
				p.CFrame = CFrame.lookAt(c, c + look)
			end
		else
			p.CFrame = CFrame.new(c)
		end
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Transparency = 1
		p.Material = Enum.Material.SmoothPlastic
		p:SetAttribute("PieceLobby", piece)
		for k, v in attrs do p:SetAttribute(k, v) end
		p.Parent = marqDossier
		parMarq[nom] = p
		nMarq += 1
	end
end
for _, P in PIECES do
	if P.absente then continue end
	for _, l in P.lums do
		local typ, mn, couleur, portee, lum, angle, face, ombres = l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[8]
		local m = parMarq[mn]
		if not m then
			alerte("lumière sans marqueur : " .. mn)
			continue
		end
		local L = Instance.new(typ)
		L.Color = rgb(couleur)
		L.Range = portee
		L.Brightness = lum
		L.Shadows = ombres
		if typ ~= "PointLight" then
			L.Angle = angle
			local okF, f = pcall(function() return Enum.NormalId[face] end)
			if okF and f then L.Face = f end
		end
		L.Parent = m
		nLum += 1
	end
end

-- ------------------------------------------------------------------ modèle
map:SetAttribute("VersionLobby", 5)
map:SetAttribute("SortieDistance", 57)
map:SetAttribute("SortieBas", -8)
map:SetAttribute("SortieHaut", 80)
local nCiel = 0
for k, v in CIEL do
	if v ~= "" then map:SetAttribute(k, v); nCiel += 1 end
end
if TEXTURE_NEIGE ~= "" then map:SetAttribute("TextureNeige", TEXTURE_NEIGE) end
local nImg, nImgVide = 0, 0
for _, v in IMAGES do if v ~= "" then nImg += 1 else nImgVide += 1 end end
map.WorldPivot = CFrame.new(0, 0, 0)          -- centre de la place, dessus du sol à Y = 0
map.Parent = SS
return string.format("MapLobby_v5 : %d pièces, %d MeshParts, %d collisions, %d marqueurs, %d lumières ; images %d posées / %d à remplir ; ciel %d/6 ; [%s] ; %d alerte(s)%s",
	nPieces, nParts, nCol, nMarq, nLum, nImg, nImgVide, nCiel, table.concat(rapport, " | "), #alertes,
	#alertes > 0 and (" : " .. table.concat(alertes, " / ")) or "")
'''


if __name__ == "__main__":
    pieces = lire_pieces()
    if bpy is not None:
        refs = refs_blender(pieces)
    else:
        refs = json.load(open(REFS, encoding="utf-8"))
    generer(pieces, refs)
