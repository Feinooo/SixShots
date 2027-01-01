# -*- coding: utf-8 -*-
"""
Banc d'essai du finisher METAMORPHOSIS, sans Roblox : exécute le VRAI ../FinisherSheriffWingbeat.lua et le VRAI src/ReplicatedStorage/OutilsPremium.lua
dans un faux moteur (moteur.lua), avec la LuaJIT d'OBS (lua51.dll, simplement chargée). Écrit les images du déroulé (JSON) pour etude.py.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I banc.py <dossier de travail> [--avec-ids]      (HASARD=400 : tirages au hasard)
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
brut = lire(os.path.join(ICI, "..", "FinisherSheriffWingbeat.lua"))
globale("S_MODULE", luau_vers_lua(brut))
globale("TMP", TMP.replace("\\", "/"))
globale("ESSAI_IDS", "1" if "--avec-ids" in sys.argv else "")
# le modèle d'effets, à la bonne place et à la bonne taille (fiche.json, déjà dans le repère du jeu) ; les points servent au contrôle des murs
FICHE = json.loads(lire(os.path.join(ICI, "..", "fiche.json")))["objets"]
V = lambda v: "Vector3.new(%.4f, %.4f, %.4f)" % tuple(v)
lignes = []
for nom, o in FICHE.items():
    unit = [[(p[k] - o["centre"][k]) / max(o["taille"][k], 1e-4) for k in range(3)] for p in o["points"]]
    lignes.append('PIECES[#PIECES + 1] = { "%s", %s, %s, %d, { %s } }' % (nom, V(o["taille"]), V(o["centre"]), o["triangles"], ", ".join(V(u) for u in unit)))
lancer("PIECES = {}\n" + "\n".join(lignes), "fiche")
lancer('HASARD = %d' % int(os.environ.get('HASARD', '400')), 'hasard')
lancer(r'''
if ESSAI_IDS ~= "" then -- (comme si le son et la texture étaient en ligne)
	S_MODULE = S_MODULE:gsub('normal = "rbxassetid://0"', 'normal = "rbxassetid://1"'):gsub('eclat = "rbxassetid://0"', 'eclat = "rbxassetid://2"')
end
function IMAGE_DE(id) return id:find("71157572792722") and "ecaille" or id:find("//2$") and "eclat" or "lueur" end
MODULE("CouleursSkins", { pour = function() return Color3 end })
MODULE("OutilsPremium", S_OUTILS)
-- tourne : l'orientation propre des maillages à l'arrivée dans Roblox n'est pas garantie ; le module doit s'en moquer
TRIANGLES, POINTS = {}, {}
function MODELE(tourne)
	local RS = game:GetService("ReplicatedStorage")
	local e = Instance.new("Model") e.Name = "SheriffWingbeatEffets" e.Parent = RS
	local place = CFrame.new(12, 30, -7) * CFrame.Angles(0, tourne and 1.1 or 0, 0)
	local R = tourne and CFrame.Angles(0, math.pi, 0) * CFrame.Angles(-math.pi / 2, 0, 0) or CFrame.new()
	local function p(nom, t, c, pts)
		local x = Instance.new("MeshPart")
		local u = R:VectorToObjectSpace(t)
		x.Name, x.Size, x.CFrame, x.Parent = nom, Vector3.new(math.abs(u.X), math.abs(u.Y), math.abs(u.Z)), place * CFrame.new(c) * R, e
		if pts then
			local l = {}
			for i, q in ipairs(pts) do l[i] = R:VectorToObjectSpace(q) end
			POINTS[nom] = l
		end
	end
	p("Marqueur_Origine", Vector3.one * .01, Vector3.zero) p("Marqueur_Haut", Vector3.one * .01, Vector3.yAxis) p("Marqueur_Avant", Vector3.one * .01, -Vector3.zAxis)
	for _, q in ipairs(PIECES) do p(q[1], q[2], q[3], q[5]) TRIANGLES[q[1]] = q[4] end
	return e
end
MODELE(false)
MODULE("FinisherSheriffWingbeat", S_MODULE)
''', "preparation")
lancer(lire(os.path.join(ICI, "scenes.lua")), "scenes.lua")
lancer(lire(os.path.join(ICI, "situations.lua")), "situations.lua")
