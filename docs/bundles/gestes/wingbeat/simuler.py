# -*- coding: utf-8 -*-
"""
Banc d'essai des gestes du Sheriff WINGBEAT, sans Roblox : exécute le VRAI AnimsSheriffWingbeat.lua, le VRAI OutilsPremium.lua et les VRAIES fonctions de caméra
d'ArenaJeu.client.lua (poseCles, majRessort, impulsion, cadreBras, lues dans le fichier) dans un faux moteur (banc/moteur.lua), avec la LuaJIT d'OBS.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B simuler.py
Contrôles : banc/controles.lua (écrit banc/controles.txt). Images pour les planches et les collisions : banc/images.json, banc/angles.json.
Ce que ça prouve : le module se charge, chaque geste va au bout et revient à sa place, les angles, les instants, les sons, la visée. Pas l'aspect dans Roblox.
"""
import ctypes, json, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
BANC = os.path.join(ICI, "banc")
SRC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "src"))


def luau_vers_lua(s):
    """a += b  ->  a = a + (b)  (la seule nouveauté de Luau dans ces fichiers)"""
    def une(l):
        if l.strip().startswith("--"):
            return l
        m = re.search(r"([\w\.\[\]]+(?:,\s*[\w\.\[\]]+)*)\s*([+\-*/])=\s*(.+?)(\s+end\b(?!\)).*|\s*--.*|\s*)$", l)
        return l[:m.start()] + "%s = %s %s (%s)%s" % (m[1], m[1], m[2], m[3], m[4]) if m else l
    return "\n".join(une(l) for l in s.split("\n"))


def lire(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def fonctions(src, noms):
    """recopie des fonctions locales d'ArenaJeu (jusqu'au « end » en début de ligne)"""
    out = []
    for n in noms:
        m = re.search(r"^local function %s\(.*?^end$" % n, src, re.S | re.M)
        assert m, n
        out.append(luau_vers_lua(re.sub(r"^local function", "function", m[0])))
    return "\n".join(out)


L = ctypes.CDLL(r"C:\Program Files\obs-studio\bin\64bit\lua51.dll")
L.luaL_newstate.restype = ctypes.c_void_p
for f, a in (("luaL_openlibs", [ctypes.c_void_p]), ("luaL_loadbuffer", [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]),
             ("lua_pcall", [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]), ("lua_tolstring", [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]),
             ("lua_settop", [ctypes.c_void_p, ctypes.c_int]), ("lua_pushlstring", [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]), ("lua_setfield", [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p])):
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
    L.lua_setfield(E, -10002, nom.encode())


def lua_de(x):
    if isinstance(x, dict):
        return "{" + ",".join('["%s"]=%s' % (k, lua_de(v)) for k, v in x.items()) + "}"
    if isinstance(x, list):
        return "{" + ",".join(lua_de(v) for v in x) + "}"
    return repr(x)


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
lancer("io.stdout:setvbuf('no')", "io")
lancer(lire(os.path.join(BANC, "moteur.lua")), "moteur.lua")
jeu = lire(os.path.join(SRC, "StarterPlayerScripts", "ArenaJeu.client.lua"))
courbes = re.search(r"^local COURBES = \{.*?^\}$", jeu, re.S | re.M)[0].replace("local COURBES", "COURBES")
constantes = "ANGLE_MIN_BRAS_COUP, POIGNET_COUP, EPAULE_COUP = 0, 0, Vector3.zero\n"
lancer(constantes + courbes + "\n" + fonctions(jeu, ["poseCles", "majRessort", "cadreBras", "impulsion"]), "ArenaJeu (extraits)")
globale("S_OUTILS", luau_vers_lua(lire(os.path.join(SRC, "ReplicatedStorage", "OutilsPremium.lua"))))
brut = lire(os.path.join(ICI, "AnimsSheriffWingbeat.lua"))
if "--images-en-ligne" in sys.argv:                # comme si SW_Ailes.png était envoyée (sinon : rien à la place)
    brut = brut.replace('ailes = "rbxassetid://0"', 'ailes = "rbxassetid://1"')
globale("S_GESTES", luau_vers_lua(brut))
globale("SORTIE_BANC", BANC.replace("\\", "/"))
lancer("PIECES = " + lua_de({k: v for k, v in json.load(open(os.path.join(BANC, "pieces.json"))).items() if k in ("pieces", "reperes")}), "pieces")
lancer("CONTACTS = " + lua_de({k: v for k, v in json.load(open(os.path.join(SRC, "..", "audio", "bundles", "wingbeat", "contacts.json"), encoding="utf-8")).items() if k.startswith("SW_")})
       if "--contacts" in sys.argv else "", "contacts")
lancer(r'''
MODULE("CouleursSkins", { pour = function() return Color3 end })
MODULE("OutilsPremium", S_OUTILS)
function EFFETS_MONARCH() -- (les boîtes de blender/couteaux/monarch/effets/fiche.json)
	local e = Instance.new("Model") e.Name = "MonarchEffets" e.Parent = game:GetService("ReplicatedStorage")
	local function p(nom, t, c)
		local x = Instance.new("MeshPart") x.Name, x.Size, x.CFrame, x.Parent = nom, t, CFrame.new(c), e
	end
	p("Marqueur_Origine", Vector3.one * .01, Vector3.zero) p("Marqueur_Haut", Vector3.one * .01, Vector3.yAxis) p("Marqueur_Avant", Vector3.one * .01, -Vector3.zAxis)
	for s, n in pairs({ [1] = "D", [-1] = "G" }) do
		p("Monarque_Cadre_" .. n, Vector3.new(.535, .024, .887), Vector3.new(s * .2825, 0, -.0035)) p("Monarque_Vitrail_" .. n, Vector3.new(.42, .024, .75), Vector3.new(s * .245, 0, .003))
	end
	p("Monarque_Corps", Vector3.new(.216, .18, .69), Vector3.new(0, .052, -.036))
end
EFFETS_MONARCH()
MODULE("AnimsSheriffWingbeat", S_GESTES)
''', "preparation")
lancer(lire(os.path.join(BANC, "jeu.lua")), "jeu.lua")
lancer(lire(os.path.join(BANC, "controles.lua")), "controles.lua")
lancer(lire(os.path.join(BANC, "scenes.lua")), "scenes.lua")
