# -*- coding: utf-8 -*-
"""
Banc d'essai de NIGHT EXPRESS, sans Roblox : exécute le VRAI ../FinisherSheriffLastTrainNuit.lua et le VRAI src/ReplicatedStorage/OutilsPremium.lua dans un
faux moteur (moteur.lua), avec la LuaJIT d'OBS (lua51.dll, simplement chargée). Écrit les images du déroulé (JSON) pour etude.py et couverture.py.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I banc.py <dossier de travail>      (HASARD=400 : tirages au hasard)
Ce que ça prouve : le module se charge, va au bout, n'oublie rien, ne passe pas derrière un mur. Ce que ça ne prouve pas : l'aspect dans Roblox.
"""
import ctypes
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", ".."))
SRC = os.path.join(RACINE, "src", "ReplicatedStorage")
TRAIN = os.path.join(RACINE, "docs", "couteaux", "finishers", "lasttrain")
DLL = r"C:\Program Files\obs-studio\bin\64bit\lua51.dll"
TMP = sys.argv[1] if len(sys.argv) > 1 else ICI


def luau_vers_lua(s):
    """a += b  ->  a = a + (b)  (les seules nouveautés de Luau dans ces fichiers)"""
    def une(l):
        m = re.search(r"([\w\.\[\]]+)\s*([+\-*/])=\s*(.+?)(\s+end\b.*|\s*--.*|\s*)$", l)
        return l[:m.start()] + "%s = %s %s (%s)%s" % (m[1], m[1], m[2], m[3], m[4]) if m and not l.strip().startswith("--") else l
    return "\n".join(une(l) for l in s.split("\n"))


L = ctypes.CDLL(DLL)
L.luaL_newstate.restype = ctypes.c_void_p
for f, a in (("luaL_openlibs", [ctypes.c_void_p]), ("luaL_loadbuffer", [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]),
             ("lua_pcall", [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]), ("lua_tolstring", [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]),
             ("lua_settop", [ctypes.c_void_p, ctypes.c_int]), ("lua_pushlstring", [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]),
             ("lua_setfield", [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p])):
    getattr(L, f).argtypes = a
L.lua_tolstring.restype = ctypes.c_char_p
E = L.luaL_newstate()
L.luaL_openlibs(E)


def lancer(code, nom):
    b = code.encode("utf-8")
    if L.luaL_loadbuffer(E, b, len(b), ("@" + nom).encode()) or L.lua_pcall(E, 0, 0, 0):
        print("ERREUR", nom, ":", L.lua_tolstring(E, -1, None).decode("utf-8", "replace"))
        sys.exit(1)


def globale(nom, texte):
    b = texte.encode("utf-8")
    L.lua_pushlstring(E, b, len(b))
    L.lua_setfield(E, -10002, nom.encode())      # LUA_GLOBALSINDEX


def lire(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
lancer("io.stdout:setvbuf('no')", "io")
lancer(lire(os.path.join(ICI, "moteur.lua")), "moteur.lua")
globale("S_OUTILS", luau_vers_lua(lire(os.path.join(SRC, "OutilsPremium.lua"))))
globale("S_BRUT", luau_vers_lua(lire(os.path.join(ICI, "..", "FinisherSheriffLastTrainNuit.lua"))))
globale("TMP", TMP.replace("\\", "/"))
globale("SEUL", os.environ.get("SEUL", ""))
# les deux modèles d'effets, à la bonne place et à la bonne taille (fiche.json, repère Blender -> jeu : (-x, z, y)) : seules les boîtes comptent ici
for table, fiche in (("PIECES_TRAIN", os.path.join(TRAIN, "fiche.json")), ("PIECES_VOIE", os.path.join(ICI, "..", "fiche.json"))):
    lignes = []
    for nom, o in json.loads(lire(fiche))["objets"].items():
        (x0, y0, z0), (x1, y1, z1) = o["min"], o["max"]
        lignes.append('%s[#%s + 1] = { "%s", Vector3.new(%.4f, %.4f, %.4f), Vector3.new(%.4f, %.4f, %.4f), %d }' % (table, table, nom, x1 - x0, z1 - z0, y1 - y0, -(x0 + x1) / 2, (z0 + z1) / 2, (y0 + y1) / 2, o["triangles"]))
    lancer(table + " = {}\n" + "\n".join(lignes), "fiche")
lancer('HASARD = %d' % int(os.environ.get('HASARD', '300')), 'hasard')
lancer(r'''
S_NUIT = S_BRUT
for _, n in ipairs({ "nuit", "semis", "etoile", "faisceau", "special" }) do -- (comme si le son et les images étaient en ligne)
	local k
	S_NUIT, k = S_NUIT:gsub("([ {\t])" .. n .. ' = "rbxassetid://0"', "%1" .. n .. ' = "rbxassetid://img_' .. n .. '"')
	assert(k == 1, n)
end
MODULE("CouleursSkins", { pour = function() return Color3 end })
MODULE("OutilsPremium", S_OUTILS)
TRIANGLES, REL = {}, {}
-- tourne : l'orientation propre des maillages à l'arrivée dans Roblox n'est pas garantie ; le module doit s'en moquer
function MODELE(nom, pieces, tourne)
	local RS = game:GetService("ReplicatedStorage")
	local e = Instance.new("Model") e.Name = nom e.Parent = RS
	local place = CFrame.new(12, 30, -7) * CFrame.Angles(0, tourne and 1.1 or 0, 0)
	local R = tourne and CFrame.Angles(0, math.pi, 0) * CFrame.Angles(-math.pi / 2, 0, 0) or CFrame.new()
	local function p(nom, t, c)
		local x = Instance.new("MeshPart")
		local u = R:VectorToObjectSpace(t)
		x.Name, x.Size, x.CFrame, x.Parent = nom, Vector3.new(math.abs(u.X), math.abs(u.Y), math.abs(u.Z)), place * CFrame.new(c) * R, e
	end
	p("Marqueur_Origine", Vector3.one * .01, Vector3.zero) p("Marqueur_Haut", Vector3.one * .01, Vector3.yAxis) p("Marqueur_Avant", Vector3.one * .01, -Vector3.zAxis)
	for _, q in ipairs(pieces) do p(q[1], q[2], q[3]) TRIANGLES[q[1]] = q[4] REL[q[1]] = { c = q[3], R = R } end
	return e
end
MODELE("LastTrainEffets", PIECES_TRAIN, false)
MODELE("SheriffLastTrainNuitEffets", PIECES_VOIE, false)
MODULE("FinisherSheriffLastTrainNuit", S_NUIT)
''', "preparation")
lancer(lire(os.path.join(ICI, "scenes.lua")), "scenes.lua")
lancer(lire(os.path.join(ICI, "situations.lua")), "situations.lua")
