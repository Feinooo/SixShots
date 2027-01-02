# -*- coding: utf-8 -*-
"""
Banc d'essai de CONSTELLATION et NEW PLANET, sans Roblox (d'après celui de ONE WAY TICKET) : exécute le VRAI ../FinisherSheriffAndromeda.lua et le VRAI
src/ReplicatedStorage/OutilsPremium.lua dans un faux moteur (moteur.lua), avec la LuaJIT d'OBS (lua51.dll, simplement chargée).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I banc.py <dossier de travail> [court]
Écrit dans le dossier de travail les images du déroulé (JSON) pour rendu.py ; « court » : ces scènes-là seulement.
Ce que ça prouve : le module se charge, va au bout, n'oublie rien, ne passe pas derrière un mur, tient son budget, ne cache personne longtemps.
Ce que ça ne prouve pas : l'aspect dans Roblox.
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
brut = lire(os.path.join(ICI, "..", "FinisherSheriffAndromeda.lua"))
for nom in ("nuit", "semis", "nebuleuse", "ombre", "trainee", "eclat", "lueur"):      # (comme si les images étaient en ligne)
    brut, n = re.subn(r'(\b%s = )"rbxassetid://\d+"' % nom, r'\1"rbxassetid://CO_%s"' % nom.capitalize(), brut, count=1)
    assert n == 1, nom
brut, n = re.subn(r'(\bbouffee = )"rbxassetid://\d+"', r'\1"rbxassetid://LT_Bouffee"', brut, count=1)
assert n == 1
# COULEUR=RedGiant (ou Pulsar, Stardust, Wormhole) devant la commande : les huit teintes repères de NOTES.md §5, pour voir la couleur
TEINTES = {
    "RedGiant": dict(CIEL=(70, 20, 20), BRAS=(232, 118, 40), ROSE=(235, 84, 72), NOYAU=(255, 236, 190), OR=(214, 138, 108), OR_CLAIR=(246, 190, 160), LAVE=(210, 52, 16), VERT=(150, 62, 52)),
    "Pulsar": dict(CIEL=(10, 24, 42), BRAS=(70, 196, 226), ROSE=(110, 214, 235), NOYAU=(236, 246, 250), OR=(178, 186, 198), OR_CLAIR=(226, 231, 235), LAVE=(24, 120, 190), VERT=(206, 226, 234)),
    "Stardust": dict(CIEL=(84, 60, 128), BRAS=(232, 152, 186), ROSE=(235, 176, 168), NOYAU=(255, 240, 214), OR=(222, 190, 132), OR_CLAIR=(246, 226, 180), LAVE=(214, 88, 130), VERT=(150, 128, 206)),
    "Wormhole": dict(CIEL=(12, 54, 48), BRAS=(64, 214, 178), ROSE=(178, 112, 232), NOYAU=(236, 246, 214), OR=(176, 122, 74), OR_CLAIR=(222, 172, 118), LAVE=(132, 60, 210), VERT=(150, 98, 226)),
}
for nom, c in TEINTES.get(os.environ.get("COULEUR", ""), {}).items():
    brut, n = re.subn(r"(local %s = Color3\.fromRGB)\([^)]*\)" % nom, r"\1(%d, %d, %d)" % c, brut, count=1)
    assert n == 1, nom
globale("S_ANDRO", luau_vers_lua(brut))
globale("S_BRUT", luau_vers_lua(lire(os.path.join(ICI, "..", "FinisherSheriffAndromeda.lua"))))
coul = lire(os.path.join(SRC, "CouleursSkins.lua"))
globale("S_COULEURS", luau_vers_lua(coul[coul.index("local modules = {}"):coul.index("-- 3. L'ARME")]))
globale("TMP", TMP.replace("\\", "/"))
globale("COURT", "1" if "court" in sys.argv else "")
# le modèle d'effets : les boîtes des vrais volumes (formes.py : ceux du FBX)
sys.path.insert(0, os.path.join(ICI, ".."))
import formes
lignes = []
for nom, (S, T, _, _) in formes.formes().items():
    a, z = S.min(0), S.max(0)
    lignes.append('PIECES[#PIECES + 1] = { "%s", Vector3.new(%.4f, %.4f, %.4f), Vector3.new(%.4f, %.4f, %.4f), %d }' % ((nom,) + tuple(z - a) + tuple((a + z) / 2) + (len(T),)))
lancer("PIECES = {}\n" + "\n".join(lignes), "fiche")
lancer('HASARD = %d' % int(os.environ.get('HASARD', '300')), 'hasard')
lancer(r'''
do -- la VRAIE façon de copier un module pour une couleur (CouleursSkins.lua, partie 2) ; seules les teintes sont sautées
	local X = { PAR_ID = { Andromeda_Essai = {} }, pour = function() return Color3 end }
	local s = MODULE("CouleursSkins", X)
	setfenv(assert(loadstring(S_COULEURS)), setmetatable({ X = X, script = s, ReplicatedStorage = game:GetService("ReplicatedStorage") }, { __index = _G }))()
end
MODULE("OutilsPremium", S_OUTILS)
-- tourne : l'orientation propre des maillages à l'arrivée dans Roblox n'est pas garantie ; le module doit s'en moquer
TRIANGLES = {}
function MODELE(tourne)
	local RS = game:GetService("ReplicatedStorage")
	local e = Instance.new("Model") e.Name = "SheriffAndromedaEffets" e.Parent = RS
	local place = CFrame.new(12, 30, -7) * CFrame.Angles(0, tourne and 1.1 or 0, 0)
	local R = tourne and CFrame.Angles(0, math.pi, 0) * CFrame.Angles(-math.pi / 2, 0, 0) or CFrame.new()
	local function p(nom, t, c)
		local x = Instance.new("MeshPart")
		local u = R:VectorToObjectSpace(t)
		x.Name, x.Size, x.CFrame, x.Parent = nom, Vector3.new(math.max(math.abs(u.X), .001), math.max(math.abs(u.Y), .001), math.max(math.abs(u.Z), .001)), place * CFrame.new(c) * R, e
	end
	p("Marqueur_Origine", Vector3.one * .01, Vector3.zero) p("Marqueur_Haut", Vector3.one * .01, Vector3.yAxis) p("Marqueur_Avant", Vector3.one * .01, -Vector3.zAxis)
	for _, q in ipairs(PIECES) do p(q[1], q[2], q[3]) TRIANGLES[q[1]] = q[4] end
	return e
end
MODELE(false)
MODULE("FinisherSheriffAndromeda", S_ANDRO)
''', "preparation")
lancer(lire(os.path.join(ICI, "scenes.lua")), "scenes.lua")
lancer(lire(os.path.join(ICI, "situations.lua")), "situations.lua")
