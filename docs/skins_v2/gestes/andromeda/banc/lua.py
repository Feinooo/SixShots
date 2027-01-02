# -*- coding: utf-8 -*-
"""La LuaJIT d'OBS (lua51.dll, simplement chargée), le faux moteur (moteur.lua), la boucle de la vue en main (jeu.lua) et le VRAI module."""
import ctypes, json, os, re
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", ".."))
SRC = os.path.join(RACINE, "src")
MODULE = os.path.join(ICI, "..", "AnimsSheriffAndromeda.lua")
FICHE = os.path.join(RACINE, "blender", "skins_v2", "andromeda", "sheriff", "fiche.json")
MOTEUR = os.path.join(RACINE, "docs", "bundles", "gestes", "lasttrain", "banc", "moteur.lua")   # le faux moteur du LAST TRAIN, complété ci-dessous
DLL = r"C:\Program Files\obs-studio\bin\64bit\lua51.dll"
from maths import outil, S
def lire(p): return open(p, encoding="utf-8").read()
def luau(s):
    """a += b  ->  a = a + (b)  (la seule nouveauté de Luau dans ces fichiers)"""
    def une(l):
        m = re.search(r"([\w\.\[\]]+)\s*([+\-*/])=\s*(.+?)(\s+end\b.*|\s*--.*|\s*)$", l)
        return l[:m.start()] + "%s = %s %s (%s)%s" % (m[1], m[1], m[2], m[3], m[4]) if m and not l.strip().startswith("--") else l
    return "\n".join(une(l) for l in s.split("\n"))
def bloc(T, nom):
    i = T.index("\nlocal function %s(" % nom) + 1
    return T[i:T.index("\nend\n", i) + 5].replace("local function", "function", 1)
vec = lambda v: "Vector3.new(%.10g, %.10g, %.10g)" % tuple(v)
class Lua:
    def __init__(self, prepare=True, source=None):
        L = self.L = ctypes.CDLL(DLL); P, I, C, Z = ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_size_t
        for f, r, a in (("luaL_newstate", P, []), ("luaL_openlibs", None, [P]), ("luaL_loadbuffer", I, [P, C, Z, C]), ("lua_pcall", I, [P, I, I, I]), ("lua_tolstring", C, [P, I, P]),
                        ("lua_settop", None, [P, I]), ("lua_pushlstring", None, [P, C, Z]), ("lua_setfield", None, [P, I, C])):
            getattr(L, f).argtypes, getattr(L, f).restype = a, r
        self.E = L.luaL_newstate(); L.luaL_openlibs(self.E)
        self("io.stdout:setvbuf('no')")
        if prepare: self.preparer(source)
    def __call__(self, code, nom="morceau"):
        b = code.encode("utf-8"); L, E = self.L, self.E
        if L.luaL_loadbuffer(E, b, len(b), ("@" + nom).encode()) or L.lua_pcall(E, 0, 1, 0):
            raise SystemExit("ERREUR LUA : " + L.lua_tolstring(E, -1, None).decode("utf-8", "replace"))
        r = L.lua_tolstring(E, -1, None); L.lua_settop(E, 0); return r.decode() if r is not None else None
    def chaine(self, nom, s):
        b = s.encode("utf-8"); self.L.lua_pushlstring(self.E, b, len(b)); self.L.lua_setfield(self.E, -10002, nom.encode())
    def preparer(self, source):
        F = json.loads(lire(FICHE)); self.fiche = F
        m = lire(MOTEUR).replace("SurfaceAppearance = { EmissiveStrength = 1 }", "SurfaceAppearance = { EmissiveStrength = 1, Color = Color3.new(1, 1, 1) }")
        m = m.replace('service("Lighting"', 'service("RunService", { IsStudio = function() return false end, IsClient = function() return true end, IsRunning = function() return true end })\nservice("Lighting"')
        self(m, "moteur.lua")
        self.chaine("S_OUTILS", luau(lire(os.path.join(SRC, "ReplicatedStorage", "OutilsPremium.lua"))))
        self.chaine("S_TIRS", luau(lire(os.path.join(SRC, "ReplicatedStorage", "TirsSkins.lua"))))
        self.chaine("S_MODULE", luau(source or lire(MODULE)))
        T = lire(os.path.join(SRC, "StarterPlayerScripts", "ArenaJeu.client.lua"))
        i = T.index("\nlocal COURBES = {") + 1
        A = T[i:T.index("\n}\n", i) + 3].replace("local ", "", 1) + "\n".join(bloc(T, n) for n in ("poseCles", "cadreBras", "majRessort", "impulsion"))
        self.chaine("S_ARENA", luau(A))
        # les attributs que le serveur recopie (seuls les repères « Marqueur_Axe* » y sont), le barillet, la mire, la bouche
        R = F["reperes"]
        att = ", ".join("%s = %s" % (k, vec(outil(v))) for k, v in R.items() if k.startswith("Axe"))
        pc = os.path.join(ICI, "pieces.json")
        centres = json.loads(lire(pc)) if os.path.exists(pc) else {}
        L = []
        for n in F["triangles"]:
            c = centres.get(n)
            if c is None:
                c = list(R["Centre"])
                if n.startswith("Barillet_Cartouche_"):
                    import math
                    a = math.radians(90 - 60 * (int(n[-1]) - 1)); c = [-.0105 * math.cos(a), c[1], c[2] + .0105 * math.sin(a)]
            L.append('{ "%s", %s }' % (n, vec(outil(c))))
        self("ATTRIBUTS = { %s }\nCENTRE, LIGNE, BOUT = %s, %.10g, %s\nPIECES = { %s }" % (att, vec(outil(R["Centre"])), outil(R["Visee"])[1], vec(outil(R["Bout"])), ",\n".join(L)))
        self('MODULE("CouleursSkins", "return { pour = function() return Color3 end, base = function(x) return x end }")\nMODULE("TirsSkins", S_TIRS)\nReplicatedStorageO = MODULE("OutilsPremium", S_OUTILS)\nReplicatedStorageM = MODULE("AnimsSheriffAndromeda", S_MODULE)')
        self(lire(os.path.join(ICI, "jeu.lua")), "jeu.lua")
