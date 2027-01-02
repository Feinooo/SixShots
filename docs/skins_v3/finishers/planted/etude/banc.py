# -*- coding: utf-8 -*-
"""
Banc d'essai des deux finishers du BLACKTHORN, sans Roblox (celui du SWITCHBACK, docs/skins_v2/finishers/folded/etude, adapté) : exécute le VRAI module et le VRAI src/ReplicatedStorage/
OutilsPremium.lua dans un faux moteur (moteur.lua), avec la LuaJIT d'OBS (lua51.dll, simplement chargée).
    python.exe -I -B banc.py <planted | roped_in> <dossier de travail> [court]
Écrit dans le dossier de travail les images du déroulé (<finisher>_<scène>.json) pour planches.py et etude.py ; « court » : ces scènes-là seulement.
Ce que ça prouve : le module se charge, va au bout, n'oublie rien, ne passe pas derrière un mur, tient son budget, ne cache personne longtemps.
Ce que ça ne prouve pas : l'aspect dans Roblox.
"""
import ctypes
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(ICI, *[".."] * 5, "src", "ReplicatedStorage"))
DLL = r"C:\Program Files\obs-studio\bin\64bit\lua51.dll"
QUI, TMP = sys.argv[1], sys.argv[2]
MON = os.path.join(ICI, "..", "..", QUI)
MODULE, EFFETS = {"planted": ("FinisherBlackthorn", "BlackthornEffets"), "roped_in": ("FinisherSheriffBlackthorn", "SheriffBlackthornEffets")}[QUI]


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
brut = lire(os.path.join(MON, MODULE + ".lua"))
brut = re.sub(r'\b(poussiere|eclat|fibre) = "rbxassetid://\d+"', r'\1 = "rbxassetid://sb_\1"', brut)      # (l'aperçu lit leurs PNG)
assert "://sb_" in brut
if os.environ.get("COULEUR"):                    # une des 4 couleurs (couleurs.json) : ce que CouleursSkins fera dans le jeu, teinte repère par teinte repère
    import json
    with open(os.path.join(ICI, "..", "couleurs.json"), encoding="utf-8") as f:
        for r, v in json.load(f)["K_Blackthorn" if QUI == "planted" else "Blackthorn"].items():
            if r != "garde":
                brut = brut.replace("fromRGB(%d, %d, %d)" % tuple(v["base"]), "fromRGB(%d, %d, %d)" % tuple(v[os.environ["COULEUR"]]))
globale("S_MODULE", luau_vers_lua(brut))
globale("TMP", TMP.replace("\\", "/"))
globale("COURT", "1" if "court" in sys.argv else "")
globale("QUI", QUI)
globale("N_MODULE", MODULE)
globale("N_EFFETS", EFFETS)
# le modèle d'effets, à la bonne place et à la bonne taille (fiche.json) : seules les boîtes comptent ici
FICHE = json.loads(lire(os.path.join(MON, "fiche.json")))["objets"]
lignes = []
for nom, o in FICHE.items():
    a, b = o["min"], o["max"]
    lignes.append('PIECES[#PIECES + 1] = { "%s", Vector3.new(%.4f, %.4f, %.4f), Vector3.new(%.4f, %.4f, %.4f), %d }' % (nom, *[y - x for x, y in zip(a, b)], *[(x + y) / 2 for x, y in zip(a, b)], o["triangles"]))
lancer("PIECES = {}\n" + "\n".join(lignes), "fiche")
lancer('HASARD = %d' % int(os.environ.get('HASARD', '400')), 'hasard')
lancer(r'''
MODULE("CouleursSkins", { pour = function() return Color3 end, choisir = function(m) return m end, objets = function(_, n) return game:GetService("ReplicatedStorage"):FindFirstChild(n) end })
MODULE("OutilsPremium", S_OUTILS)
-- tourne : l'orientation propre des maillages à l'arrivée dans Roblox n'est pas garantie ; le module doit s'en moquer
TRIANGLES = {}
function MODELE(tourne)
	local RS = game:GetService("ReplicatedStorage")
	local e = Instance.new("Folder") e.Name = N_EFFETS e.Parent = RS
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
MODULE(N_MODULE, S_MODULE)
''', "preparation")
lancer(lire(os.path.join(ICI, "scenes.lua")), "scenes.lua")
lancer(lire(os.path.join(ICI, "situations.lua")), "situations.lua")
