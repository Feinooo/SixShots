# -*- coding: utf-8 -*-
"""
Banc d'essai du finisher BUTTERFLY EFFECT, sans Roblox : exécute le VRAI ../FinisherMonarch.lua et le VRAI src/ReplicatedStorage/OutilsPremium.lua dans un
faux moteur (moteur.lua), avec la LuaJIT d'OBS (lua51.dll, simplement chargée). Écrit les images du déroulé (JSON) pour etude.py.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I banc.py <dossier de travail>
Ce que ça prouve : le module se charge, va au bout, n'oublie rien, ne passe pas derrière un mur. Ce que ça ne prouve pas : l'aspect dans Roblox.
"""
import ctypes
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
brut = lire(os.path.join(ICI, "..", "FinisherMonarch.lua"))
globale("S_MONARCH", luau_vers_lua(brut))
globale("TMP", TMP.replace("\\", "/"))
globale("ESSAI_IDS", "1" if "--avec-ids" in sys.argv else "")
lancer(r'''
if ESSAI_IDS ~= "" then -- (comme si le son et les textures étaient en ligne)
	S_MONARCH = S_MONARCH:gsub('normal = "rbxassetid://0"', 'normal = "rbxassetid://1"'):gsub('ecaille = "rbxassetid://0"', 'ecaille = "rbxassetid://2"'):gsub('souffle = "rbxassetid://0"', 'souffle = "rbxassetid://3"')
end
MODULE("CouleursSkins", { pour = function() return Color3 end })
MODULE("OutilsPremium", S_OUTILS)
-- le modèle d'effets, à la bonne place et à la bonne taille (fiche.json) : seules les boîtes comptent ici
local e = Instance.new("Model") e.Name = "MonarchEffets" e.Parent = game:GetService("ReplicatedStorage")
local function p(nom, t, c)
	local x = Instance.new("MeshPart") x.Name, x.Size, x.CFrame, x.Parent = nom, t, CFrame.new(c), e
end
p("Marqueur_Origine", Vector3.one * .01, Vector3.zero) p("Marqueur_Haut", Vector3.one * .01, Vector3.yAxis) p("Marqueur_Avant", Vector3.one * .01, -Vector3.zAxis)
for s, n in pairs({ [1] = "D", [-1] = "G" }) do
	p("Monarque_Cadre_" .. n, Vector3.new(.535, .024, .887), Vector3.new(s * .2825, 0, -.0035)) p("Monarque_Vitrail_" .. n, Vector3.new(.42, .024, .75), Vector3.new(s * .245, 0, .003))
end
p("Monarque_Corps", Vector3.new(.216, .18, .69), Vector3.new(0, .052, -.036))
MODULE("FinisherMonarch", S_MONARCH)
''', "preparation")
lancer(lire(os.path.join(ICI, "scenes.lua")), "scenes.lua")
lancer(lire(os.path.join(ICI, "situations.lua")), "situations.lua")
