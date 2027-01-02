"""SIX SHOTS, SWITCHBACK : le vrai code du jeu face au simulateur. Charge src/ReplicatedStorage/Couteaux.lua en entier et les fonctions
poseCles, valeurCles, cadreBras copiées à la volée d'ArenaJeu.client.lua, dans une LuaJIT (lua51.dll d'OBS, simplement chargée), avec le VRAI
AnimsSwitchback.lua ; rejoue les scènes et compare chaque place de pièce, chaque pose de main, chaque avant-bras. Prouve aussi que le module se charge."""
import ctypes, math, os, re
import numpy as np
DLL = r"C:\Program Files\obs-studio\bin\64bit\lua51.dll"
CALE = r"""
math.clamp = function(x, a, b) return x < a and a or x > b and b or x end
math.round = function(x) return math.floor(x + 0.5) end
local V, C = {}, {}
local function v3(x, y, z) return setmetatable({ X = x, Y = y, Z = z }, V) end
V.__index = function(a, k)
	if k == "Magnitude" then return math.sqrt(a.X^2 + a.Y^2 + a.Z^2) end
	if k == "Unit" then local m = math.sqrt(a.X^2 + a.Y^2 + a.Z^2) return v3(a.X/m, a.Y/m, a.Z/m) end
	return V[k]
end
V.Dot = function(a, b) return a.X*b.X + a.Y*b.Y + a.Z*b.Z end
V.Cross = function(a, b) return v3(a.Y*b.Z - a.Z*b.Y, a.Z*b.X - a.X*b.Z, a.X*b.Y - a.Y*b.X) end
V.Lerp = function(a, b, t) return a + (b - a) * t end
V.__add = function(a, b) return v3(a.X+b.X, a.Y+b.Y, a.Z+b.Z) end
V.__sub = function(a, b) return v3(a.X-b.X, a.Y-b.Y, a.Z-b.Z) end
V.__unm = function(a) return v3(-a.X, -a.Y, -a.Z) end
V.__mul = function(a, b) if type(a) == "number" then a, b = b, a end return v3(a.X*b, a.Y*b, a.Z*b) end
V.__div = function(a, b) return v3(a.X/b, a.Y/b, a.Z/b) end
Vector3 = { new = function(x, y, z) return v3(x or 0, y or 0, z or 0) end, xAxis = v3(1,0,0), yAxis = v3(0,1,0), zAxis = v3(0,0,1), zero = v3(0,0,0) }
local function cf(p, m) return setmetatable({ p = p, m = m }, C) end
local function mv(m, v) return v3(m[1]*v.X+m[2]*v.Y+m[3]*v.Z, m[4]*v.X+m[5]*v.Y+m[6]*v.Z, m[7]*v.X+m[8]*v.Y+m[9]*v.Z) end
C.__index = function(a, k)
	if k == "Position" then return rawget(a, "p") elseif k == "Rotation" then return cf(v3(0,0,0), a.m) end
	return C[k]
end
C.Inverse = function(a) local m = a.m local t = { m[1],m[4],m[7],m[2],m[5],m[8],m[3],m[6],m[9] } return cf(-mv(t, a.p), t) end
C.__mul = function(a, b)
	if getmetatable(b) == V then return mv(a.m, b) + a.p end
	local r = {} for i = 0, 2 do for j = 1, 3 do r[i*3+j] = a.m[i*3+1]*b.m[j] + a.m[i*3+2]*b.m[3+j] + a.m[i*3+3]*b.m[6+j] end end
	return cf(mv(a.m, b.p) + a.p, r)
end
local I = { 1,0,0,0,1,0,0,0,1 }
local function axe(u, a) local c, s = math.cos(a), math.sin(a) local k, x, y, z = 1 - c, u.X, u.Y, u.Z
	return cf(v3(0,0,0), { c+x*x*k, x*y*k-z*s, x*z*k+y*s, y*x*k+z*s, c+y*y*k, y*z*k-x*s, z*x*k-y*s, z*y*k+x*s, c+z*z*k }) end
C.Lerp = function(a, b) return b end
CFrame = { new = function(x, y, z, a, b, c, d)
	if type(x) == "table" then return cf(x, I) end
	if d then local n = math.sqrt(a*a+b*b+c*c+d*d) a, b, c, d = a/n, b/n, c/n, d/n
		return cf(v3(x, y, z), { 1-2*(b*b+c*c), 2*(a*b-c*d), 2*(a*c+b*d), 2*(a*b+c*d), 1-2*(a*a+c*c), 2*(b*c-a*d), 2*(a*c-b*d), 2*(b*c+a*d), 1-2*(a*a+b*b) }) end
	return cf(v3(x or 0, y or 0, z or 0), I) end,
	fromMatrix = function(p, x, y, z) z = z or x:Cross(y) return cf(p, { x.X,y.X,z.X, x.Y,y.Y,z.Y, x.Z,y.Z,z.Z }) end, fromAxisAngle = axe,
	Angles = function(x, y, z) return axe(Vector3.xAxis, x) * axe(Vector3.yAxis, y) * axe(Vector3.zAxis, z) end,
	lookAt = function(a, b, h) local z = (a - b).Unit local x = h:Cross(z).Unit local y = z:Cross(x) return cf(a, { x.X,y.X,z.X, x.Y,y.Y,z.Y, x.Z,y.Z,z.Z }) end }
function MAT(t) return cf(v3(t[4], t[8], t[12]), { t[1],t[2],t[3], t[5],t[6],t[7], t[9],t[10],t[11] }) end
local out = {}
function SORT(c) local m, p = c.m, c.p for _, x in ipairs({ m[1],m[2],m[3],p.X, m[4],m[5],m[6],p.Y, m[7],m[8],m[9],p.Z }) do out[#out+1] = string.format("%.12g", x) end end
function NB(x) out[#out+1] = string.format("%.12g", x) end
function RENDRE() local s = table.concat(out, " ") out = {} return s end
warn = function(...) local s = table.concat({ ... }, " ") if s:find("module absent") and not s:find("Switchback") then return end error(s) end      -- (les autres couteaux ne sont pas chargés ici)
workspace = { GetAttribute = function() return nil end }
task = { spawn = function(f) end }
local mods = {}
local RS = {} function RS:WaitForChild(n) return mods[n] and n or nil end RS.FindFirstChild = RS.WaitForChild
game = { GetService = function(_, s) return RS end }
require = function(n) local m = mods[n] if type(m) == "function" then m = m() mods[n] = m end return m end
function MODULE(n, src) mods[n] = assert(loadstring(src, "@" .. n)) end
MODULE("CouleursSkins", "return { choisir = function(m) return m end, decoupe = function(n) return n end, pour = function() return { fromRGB = function(r, g, b) return { R = r, G = g, B = b } end } end }")
-- ce qu'il faut pour les arcs : des instances muettes qui comptent ce qu'on leur fait
script, ECRITURES, FAITES, TOUT = {}, 0, 0, {}
Instance = { new = function(classe)
	local props = { classe = classe }
	FAITES = FAITES + 1
	props.Emit = function(_, n) props.emis = (props.emis or 0) + n end
	props.Clear = function() end
	local i = setmetatable({}, { __index = props, __newindex = function(_, k, v) props[k] = v ECRITURES = ECRITURES + 1 end })
	TOUT[#TOUT + 1] = i
	return i
end }
local function paquet(...) return { ... } end
NumberSequence, NumberSequenceKeypoint, ColorSequence, NumberRange, Vector2 = { new = paquet }, { new = paquet }, { new = paquet }, { new = paquet }, { new = paquet }
typeof = function(x) local m = getmetatable(x) return m == V and "Vector3" or m == C and "CFrame" or type(x) end
table.clear = table.clear or function(t) for k in pairs(t) do t[k] = nil end end
workspace.CurrentCamera = { CFrame = CFrame.new(), FieldOfView = 80 }
"""
def luau(s): return re.sub(r"(?m)([\w.\[\]]+) ([+\-*/])= (.+?)(?= end\b|\s*--|$)", r"\1 = \1 \2 (\3)", s)
def bloc(T, nom):
    i = T.index("\nlocal function %s(" % nom) + 1; return T[i:T.index("\nend\n", i) + 5].replace("local function", "function", 1)
class Lua:
    def __init__(self):
        if not os.path.exists(DLL): raise FileNotFoundError(DLL)
        L = self.L = ctypes.CDLL(DLL); P, I, Cc, Z = ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_size_t
        for f, r, a in (("luaL_newstate", P, []), ("luaL_openlibs", None, [P]), ("luaL_loadbuffer", I, [P, Cc, Z, Cc]), ("lua_pcall", I, [P, I, I, I]), ("lua_tolstring", Cc, [P, I, P]), ("lua_settop", None, [P, I]),
                        ("lua_pushlstring", None, [P, Cc, Z]), ("lua_setfield", None, [P, I, Cc])): getattr(L, f).argtypes = a; getattr(L, f).restype = r
        self.E = L.luaL_newstate(); L.luaL_openlibs(self.E)
    def __call__(self, code, nom="morceau"):
        b = code.encode("utf-8"); L, E = self.L, self.E
        if L.luaL_loadbuffer(E, b, len(b), ("@" + nom).encode()) or L.lua_pcall(E, 0, 1, 0): raise RuntimeError(L.lua_tolstring(E, -1, None).decode("utf-8", "replace"))
        r = L.lua_tolstring(E, -1, None); L.lua_settop(E, 0); return r.decode() if r else None
    def chaine(self, nom, s):
        b = s.encode("utf-8"); self.L.lua_pushlstring(self.E, b, len(b)); self.L.lua_setfield(self.E, -10002, nom.encode())
mat = lambda M: "MAT{" + ",".join("%.12g" % x for x in np.asarray(M)[:3].ravel()) + "}"
vec = lambda v: "Vector3.new(%.12g,%.12g,%.12g)" % tuple(v)

def comparer(S, mod, dire, ok):
    lua = Lua(); lire = lambda p: open(p, encoding="utf-8").read(); T = S.T
    lua(CALE, "cale"); lua.chaine("SC", luau(lire(os.path.join(S.RACINE, "src", "ReplicatedStorage", "Couteaux.lua")))); lua.chaine("SA", lire(S.MODULE))
    i = T.index("\nlocal COURBES = {") + 1
    lua(luau(T[i:T.index("\n}\n", i) + 3].replace("local ", "", 1) + "\n".join(bloc(T, n) for n in ("poseCles", "valeurCles", "cadreBras"))) + "\nS = {} EPAULE_COUP, ANGLE_MIN_BRAS_COUP, POIGNET_COUP = %s, %g, 0" % (vec(S.EPAULE), S.ANGLE_MIN), "ArenaJeu")
    lua("MODULE('Couteaux', SC) MODULE('AnimsSwitchback', SA) M = require('Couteaux') M.FICHES.Switchback = { anims = 'AnimsSwitchback' }\n"
        "GESTES = { sortieCouteau = { bloque = %g, inspectApres = %g } } M.preparer(GESTES, { { duree = 0.78, piste = 1 }, { duree = 0.78, piste = 1 }, { duree = 0.80, piste = 1 } })\n" % (S.CLASSIC["sortieCouteau"]["bloque"], S.CLASSIC["sortieCouteau"]["inspectApres"]), "charge")
    sons = lua("local n, bad = 0, '' for nom, g in pairs(GESTES) do for _, s in ipairs(g.sons or {}) do n = n + 1 if not M.anims('Switchback').SONS[s[2]] then bad = bad .. s[2] end end end for r = 1, 9 do if not M.anims('Switchback').SONS[(M.anims('Switchback').sonKill(r))] then bad = bad .. r end end for _, s in ipairs(M.anims('Switchback').SWISH) do if not M.anims('Switchback').SONS[s] then bad = bad .. s end end return n .. ' ' .. (bad == '' and 'tous' or bad)")
    dire("  Le module se charge et passe dans Couteaux.preparer sans avertissement ; sons appelés par les gestes, SWISH et sonKill(1 à 9) : %s trouvés dans SONS : %s" % tuple(sons.split()))
    PIECES = [n for a in mod.ARTICULATIONS for n in a["pieces"]]; pire = {}; n = 0
    att = ", ".join("%s = %s" % (k, vec(v)) for k, v in S.attributs().items())
    for nom, (duree, _, ev) in S.scenes(mod).items():
        v = S.Vue(mod, S.attributs(), fondu_double=False); ev = sorted(ev, key=lambda e: e[0]); i = 0; refs = {}
        lua("vue = { couteau = M.anims('Switchback'), profil = 'Switchback', parts = {}, attributs = { %s }, rotModele = %s } REF = {}" % (att, mat(S.ROT)))
        b = v.brasD; k = int(round(duree * 60)); code, moi, quoi = [], [], []
        code.append("piece = { bras = { grip = %s, coude = %s, versCoude = %s, refRot = %s, longueur = %g }, loc = MAT{1,0,0,0,0,1,0,0,0,0,1,0} }" % (vec(b["grip"]), vec(b["coude"]), vec(b["vers"]), mat(np.c_[b["ref"], np.zeros(3)]), b["longueur"]))
        for q in range(k + 1):
            t = q / 60
            while i < len(ev) and ev[i][0] <= t + 1e-9:
                te, act, *arg = ev[i]; i += 1
                if act == "geste": v.geste(arg[0], te)
                elif act == "V": v.inspecter(te)
                elif act == "coup": v.dernier = -9; v.frapper(te, *arg)
                else: v.coupe(te)
            im = v.image(t); g, c = v.g, v.coup; e = []
            if g: refs[id(g)] = g; e.append("gesteRef = (function() local r = REF[%d] or {} REF[%d] = r r.def, r.nom, r.debut, r.annuleA = GESTES.%s, '%s', %.12g, %s return r end)()" % (id(g), id(g), g["nom"], g["nom"], g["debut"], "%.12g" % g["annule"] if g["annule"] is not None else "nil"))
            if c: refs[id(c)] = c; e.append("coupRef = %d, coupNum = %d, coupTemps = %.12g" % (id(c), v.numCoup, t - c["debut"]))
            code.append("do local ex = M.offsets(vue, { %s }, %.12g) %s end" % (", ".join(e), t, " ".join("SORT(ex.%s)" % p for p in PIECES))); moi += [im["ex"][p][:3].ravel() for p in PIECES]; quoi += ["pièces"] * 12 * len(PIECES)
            if c: code.append("NB((M.figureCoup(vue, M.coup(vue, %d), %d, %.12g)))" % (v.numCoup, id(c), t - c["debut"])); moi.append(np.array([im["flip"]])); quoi.append("flip")
            if g and g["d"].get("droite"):
                pg = max(0, (t - g["debut"]) / g["d"]["duree"]); code.append("SORT(poseCles(GESTES.%s.droite, %.12g))" % (g["nom"], pg)); moi.append(S.poseCles(g["d"]["droite"], pg)[:3].ravel()); quoi += ["main"] * 12
            if c:                                                # l'avant-bras : redressement du coup, haut stable
                po, st = v.actuel["poids"], v.actuel["stable"]; code.append("SORT(cadreBras(%s, piece, %.12g, 0, %.12g))" % (mat(im["R"]), po, st))
            else: code.append("SORT(cadreBras(%s, piece, 0, 0, 0))" % mat(im["R"]))
            moi.append(im["brasD"][:3].ravel()); quoi += ["bras"] * 12; n += 1
        for a in range(0, len(code), 100): lua("\n".join(code[a:a + 100]), nom)
        lui = np.array([float(x) for x in lua("return RENDRE()").split()]); m = np.concatenate(moi); assert len(lui) == len(m), (len(lui), len(m)); e = abs(lui - m)
        pire[nom] = e.max(); quoi = np.array(quoi); dire("  %-22s %3d images : écart maximal " % (nom, k + 1) + ", ".join("%s %.0e" % (x, e[quoi == x].max()) for x in ("pièces", "main", "bras", "flip") if (quoi == x).any()))
    dire("  " + ok(max(pire.values()) < 5e-4, "le simulateur et le vrai code ne sont pas d'accord") + " : places de toutes les pièces, main, flip des coups et avant-bras, vrai code face au simulateur, sur %d images (le second fondu d'ArenaJeu à part)" % n)


def charger(S):
    lua = Lua(); lire = lambda p: open(p, encoding="utf-8").read(); lua(CALE, "cale"); lua.chaine("SC", luau(lire(os.path.join(S.RACINE, "src", "ReplicatedStorage", "Couteaux.lua")))); lua.chaine("SA", lire(S.MODULE))
    lua("MODULE('Couteaux', SC) MODULE('AnimsSwitchback', SA) M = require('Couteaux') M.FICHES.Switchback = { anims = 'AnimsSwitchback' }\n"
        "GESTES = { sortieCouteau = { bloque = 0.16, inspectApres = 0.6 } } M.preparer(GESTES, { { duree = 0.78, piste = 1 }, { duree = 0.78, piste = 1 }, { duree = 0.80, piste = 1 } })", "charge"); return lua
def arcs(S, mod, ev, duree, ips=60, kills=(), serie=0, fige=0.0, lua=None):
    """rejoue une scène avec le vrai M.offsets et rend, par image, ce qui est allumé : [(t, [(4 points de contrôle, force 0 à 1, n° du faisceau)], grains émis, écritures)] ; kills = [(instant, rang)]"""
    lua = lua or charger(S); v = S.Vue(mod, S.attributs(), fondu_double=False); ev = sorted(ev, key=lambda e: e[0]); i = 0; refs = {}; R = []; att = ", ".join("%s = %s" % (k, vec(x)) for k, x in S.attributs().items()); der = S.MAIN @ S.ROT; kills = list(kills)
    lua("TOUT, FAITES, ECRITURES = {}, 0, 0 POIGNEE = { nom = 'Handle', p = { Size = { X = 0.0625 } } } vue = { couteau = M.anims('Switchback'), profil = 'Switchback', parts = { POIGNEE }, modele = {}, attributs = { %s }, rotModele = %s } REF = {}" % (att, mat(S.ROT)))
    LECTURE = """local o, grains = {}, 0 for _, x in ipairs(TOUT) do if x.classe == 'ParticleEmitter' then grains = grains + (x.emis or 0) elseif x.classe == 'Beam' then
        local n = (ORDRE or {})[x] if x.Enabled then local a, b = x.Attachment0.CFrame, x.Attachment1.CFrame local X0, X1 = V3(a.m[1], a.m[4], a.m[7]), V3(b.m[1], b.m[4], b.m[7]) local p, q = a.Position, b.Position
        local p1, p2 = p + X0 * x.CurveSize0, q - X1 * x.CurveSize1 local z = x.Transparency local m = 1 for _, c in ipairs(z[1]) do m = math.min(m, c[2]) end
        o[#o + 1] = table.concat({ p.X, p.Y, p.Z, p1.X, p1.Y, p1.Z, p2.X, p2.Y, p2.Z, q.X, q.Y, q.Z, 1 - m, x.Width0, x.Width1 }, ' ') end end end
        return grains .. ' ' .. ECRITURES .. ' ' .. FAITES .. ';' .. table.concat(o, ';')"""
    lua("V3 = Vector3.new")
    for q in range(int(round(duree * ips)) + 1):
        t = q / ips
        while i < len(ev) and ev[i][0] <= t + 1e-9:
            te, act, *arg = ev[i]; i += 1
            if act == "geste": v.geste(arg[0], te)
            elif act == "V": v.inspecter(te)
            elif act == "coup": v.dernier = -9; v.frapper(te, *arg)
            else: v.coupe(te)
        im = v.image(t); g, c = v.g, v.coup; e = ["serie = %d" % serie]
        if kills and t >= kills[0][0] - 1e-9: serie = kills[0][1]; lua("M.kill(vue, %d)" % kills.pop(0)[1]); e = ["serie = %d" % serie]
        if g: refs[id(g)] = g; e.append("gesteRef = (function() local r = REF[%d] or {} REF[%d] = r r.def, r.nom, r.debut, r.annuleA = GESTES.%s, '%s', %.12g, %s return r end)()" % (id(g), id(g), g["nom"], g["nom"], g["debut"], "%.12g" % g["annule"] if g["annule"] is not None else "nil"))
        if c: refs[id(c)] = c; e.append("coupRef = %d, coupNum = %d, coupTemps = %.12g" % (id(c), v.numCoup, t - c["debut"]))
        lua("POIGNEE.dernier = %s M.offsets(vue, { %s }, %.12g) if vue._couteau.arcsFaux then error('arcs en panne') end" % (mat(der), ", ".join(e), t)); der = im["W"] @ S.ROT
        a, *l = lua(LECTURE).split(";"); gr, ecr, faites = (int(x) for x in a.split()); R.append((t, [(np.array([float(x) for x in y.split()[:12]]).reshape(4, 3) * 4, float(y.split()[12]), [float(x) * 4 for x in y.split()[13:]]) for y in l if y], gr, ecr, faites, im))
    return R
