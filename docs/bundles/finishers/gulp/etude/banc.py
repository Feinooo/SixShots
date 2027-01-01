# -*- coding: utf-8 -*-
"""
Banc d'essai du finisher GULP, sans Roblox : exécute le VRAI ../FinisherSheriffBigCatch.lua et le VRAI src/ReplicatedStorage/OutilsPremium.lua dans un
faux moteur (moteur.lua), avec la LuaJIT d'OBS (lua51.dll, simplement chargée). Écrit les images du déroulé (JSON) pour etude.py.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I banc.py <dossier de travail>
Ce que ça prouve : le module se charge, va au bout, n'oublie rien, ne passe pas derrière un mur. Ce que ça ne prouve pas : l'aspect dans Roblox.
"""
import ctypes
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "..", "src", "ReplicatedStorage"))
DLL = r"C:\Program Files\obs-studio\bin\64bit\lua51.dll"
TMP = sys.argv[1] if len(sys.argv) > 1 else ICI


def luau_vers_lua(s):
    """a += b  ->  a = a + (b)  (les seules nouveautés de Luau dans ces deux fichiers)"""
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
brut = lire(os.path.join(ICI, "..", "FinisherSheriffBigCatch.lua"))
globale("S_MODULE", luau_vers_lua(brut))
globale("TMP", TMP.replace("\\", "/"))
globale("ESSAI_IDS", "" if "--sans-ids" in sys.argv else "1")
# le modèle d'effets, à la bonne place et à la bonne taille (fiche.json, repère Blender -> jeu : (-x, z, y)) : seules les boîtes comptent ici
TOUT = json.loads(lire(os.path.join(ICI, "..", "fiche.json")))
POINTS = json.loads(lire(os.path.join(ICI, "points.json")))
v3 = lambda x, y, z: "Vector3.new(%.4f, %.4f, %.4f)" % (x, y, z)
lignes = ["PIECES, REPERES, BORDS = {}, {}, {}"]
for nom, o in TOUT["objets"].items():
    (x0, y0, z0), (x1, y1, z1) = o["min"], o["max"]
    c, t = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, max(y1 - y0, 2e-3), max(z1 - z0, 2e-3))
    lignes.append('PIECES[#PIECES + 1] = { "%s", %s, %s, %d }' % (nom, v3(t[0], t[2], t[1]), v3(-c[0], c[2], c[1]), o["triangles"]))
    lignes.append('BORDS["%s"] = { %s }' % (nom, ", ".join(v3(-(p[0] - c[0]) / t[0], (p[2] - c[2]) / t[2], (p[1] - c[1]) / t[1]) for p in POINTS[nom])))
for nom, p in TOUT["pivots"].items():
    lignes.append('REPERES["%s"] = %s' % (nom, v3(-p[0], p[2], p[1])))
lancer("\n".join(lignes), "fiche")
lancer('HASARD = %d' % int(os.environ.get('HASARD', '400')), 'hasard')
lancer(r'''
if ESSAI_IDS ~= "" then -- (comme si les sons et les textures étaient en ligne)
	local n = 0
	S_MODULE = S_MODULE:gsub('= "rbxassetid://0"([,;]?)', function(v) n = n + 1 return '= "rbxassetid://' .. n .. '"' .. v end)
end
MODULE("CouleursSkins", { pour = function() return Color3 end })
MODULE("OutilsPremium", S_OUTILS)
-- tourne : l'orientation propre des maillages à l'arrivée dans Roblox n'est pas garantie ; le module doit s'en moquer
TRIANGLES, POINTS = {}, {}
function MODELE(tourne)
	local RS = game:GetService("ReplicatedStorage")
	local e = Instance.new("Model") e.Name = "SheriffBigCatchEffets" e.Parent = RS
	local place = CFrame.new(12, 30, -7) * CFrame.Angles(0, tourne and 1.1 or 0, 0)
	local R = tourne and CFrame.Angles(0, math.pi, 0) * CFrame.Angles(-math.pi / 2, 0, 0) or CFrame.new()
	local function p(nom, t, c)
		local x = Instance.new("MeshPart")
		local u = R:VectorToObjectSpace(t)
		x.Name, x.Size, x.CFrame, x.Parent = nom, Vector3.new(math.abs(u.X), math.abs(u.Y), math.abs(u.Z)), place * CFrame.new(c) * R, e
	end
	p("Marqueur_Origine", Vector3.one * .01, Vector3.zero) p("Marqueur_Haut", Vector3.one * .01, Vector3.yAxis) p("Marqueur_Avant", Vector3.one * .01, -Vector3.zAxis)
	for _, q in ipairs(PIECES) do p(q[1], q[2], q[3]) TRIANGLES[q[1]] = q[4]
		POINTS[q[1]] = {}
		for i, b in ipairs(BORDS[q[1]]) do -- (en parts de la boîte, dans le repère propre du maillage)
			local u, s = R:VectorToObjectSpace(b * q[2]), R:VectorToObjectSpace(q[2])
			POINTS[q[1]][i] = Vector3.new(u.X / math.abs(s.X), u.Y / math.abs(s.Y), u.Z / math.abs(s.Z))
		end
	end
	for nom, c in pairs(REPERES) do p("Marqueur_" .. nom, Vector3.one * .01, c) end
	return e
end
MODELE(false)
MODULE("FinisherSheriffBigCatch", S_MODULE)
''', "preparation")
lancer(lire(os.path.join(ICI, "scenes.lua")), "scenes.lua")
lancer(lire(os.path.join(ICI, "situations.lua")), "situations.lua")
