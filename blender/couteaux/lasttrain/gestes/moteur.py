"""SIX SHOTS, LAST TRAIN : le vrai code du jeu, exécuté par une LuaJIT (lua51.dll d'OBS, simplement chargée). Le VRAI Couteaux.lua fait tourner le VRAI
AnimsLastTrain.lua, avec de petites imitations de ce que Roblox fournit (Vector3, CFrame, Color3, émetteurs de particules). simuler.py lui demande chaque image.
Rend aussi la vapeur : les appels à Emit sont notés, puis les particules sont rejouées ici avec les réglages de l'émetteur."""
import ctypes, math, os, re, random
import numpy as np
DLL = r"C:\Program Files\obs-studio\bin\64bit\lua51.dll"
S = None                                                        # (simuler, posé par lui-même)
CALE = r"""
local V, C = {}, {}
math.clamp = function(x, a, b) return x < a and a or x > b and b or x end
math.round = function(x) return math.floor(x + 0.5) end
math.sign = function(x) return x > 0 and 1 or x < 0 and -1 or 0 end
table.find = function(t, v) for i, x in ipairs(t) do if x == v then return i end end end
typeof = function(x) local m = getmetatable(x) return m == V and "Vector3" or type(x) end
table.clear = function(t) for k in pairs(t) do t[k] = nil end end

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
Vector3 = { new = function(x, y, z) return v3(x or 0, y or 0, z or 0) end, xAxis = v3(1,0,0), yAxis = v3(0,1,0), zAxis = v3(0,0,1), zero = v3(0,0,0), one = v3(1,1,1) }
Vector2 = { new = function(x, y) return { X = x, Y = y } end }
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
C.__add = function(a, v) return cf(a.p + v, a.m) end
local I = { 1,0,0,0,1,0,0,0,1 }
local function axe(u, a) local c, s = math.cos(a), math.sin(a) local k, x, y, z = 1 - c, u.X, u.Y, u.Z
	return cf(v3(0,0,0), { c+x*x*k, x*y*k-z*s, x*z*k+y*s, y*x*k+z*s, c+y*y*k, y*z*k-x*s, z*x*k-y*s, z*y*k+x*s, c+z*z*k }) end
CFrame = { new = function(x, y, z) if type(x) == "table" then return cf(x, I) end return cf(v3(x or 0, y or 0, z or 0), I) end, fromAxisAngle = axe,
	Angles = function(x, y, z) return axe(Vector3.xAxis, x) * axe(Vector3.yAxis, y) * axe(Vector3.zAxis, z) end,
	fromMatrix = function(p, x, y, z) z = z or x:Cross(y) return cf(p, { x.X,y.X,z.X, x.Y,y.Y,z.Y, x.Z,y.Z,z.Z }) end,
	lookAt = function(a, b, h) local z = (a - b).Unit local x = h:Cross(z).Unit local y = z:Cross(x) return cf(a, { x.X,y.X,z.X, x.Y,y.Y,z.Y, x.Z,y.Z,z.Z }) end }
function MAT(t) return cf(v3(t[4], t[8], t[12]), { t[1],t[2],t[3], t[5],t[6],t[7], t[9],t[10],t[11] }) end
local K = {} K.__index = K
K.Lerp = function(a, b, u) return Color3.new(a.R + (b.R - a.R) * u, a.G + (b.G - a.G) * u, a.B + (b.B - a.B) * u) end
K.__eq = function(a, b) return a.R == b.R and a.G == b.G and a.B == b.B end
Color3 = { new = function(r, g, b) return setmetatable({ R = r, G = g, B = b }, K) end }
Color3.fromRGB = function(r, g, b) return Color3.new(r / 255, g / 255, b / 255) end
NumberRange = { new = function(a, b) return { Min = a, Max = b or a } end }
NumberSequenceKeypoint = { new = function(t, v) return { t, v } end }
NumberSequence = { new = function(a, b) if type(a) == "number" then return { { 0, a }, { 1, b or a } } end return a end }
ColorSequence = { new = function(a, b) return { a, b or a } end }
Enum = setmetatable({}, { __index = function(_, k) return setmetatable({}, { __index = function(_, n) return k .. "." .. n end }) end })
local out = {}
function SORT(c) local m, p = c.m, c.p for _, x in ipairs({ m[1],m[2],m[3],p.X, m[4],m[5],m[6],p.Y, m[7],m[8],m[9],p.Z }) do out[#out+1] = string.format("%.12g", x) end end
function NB(x) out[#out+1] = string.format("%.12g", x) end
function MOT(x) out[#out+1] = x end
function RENDRE() local s = table.concat(out, " ") out = {} return s end
-- les objets : on compte les fabrications et on note les émissions
CREES, EMIS, TEMPS = 0, {}, 0
O = {} O.__index = O
function O:Emit(n) EMIS[#EMIS+1] = { e = self, n = n or 1, t = TEMPS, id = self.id } end
function O:Clear() EMIS[#EMIS+1] = { e = self, n = -1, t = TEMPS, id = self.id } end
function O:Destroy() end
function O:FindFirstChildOfClass(c) if self.Name == "Corps_Chassis" and c == "SurfaceAppearance" then self.sa = self.sa or { EmissiveStrength = 1 } return self.sa end end
Instance = { new = function(classe) CREES = CREES + 1 return setmetatable({ ClassName = classe, id = CREES }, O) end }
warn = function(...) error(table.concat({ ... }, " ")) end
CAM = { CFrame = CFrame.new(), FieldOfView = 80 }
workspace = { GetAttribute = function() return nil end, CurrentCamera = CAM }
script = {}
task = { spawn = function(f) end, defer = function(f) end }
local mods = {}
local RS = {} function RS:WaitForChild(n) return mods[n] and n or nil end RS.FindFirstChild = RS.WaitForChild function RS:PreloadAsync() end
game = { GetService = function(_, s) return RS end }
require = function(n) local m = mods[n] if type(m) == "function" then m = m() mods[n] = m end return m end
function MODULE(n, src) mods[n] = assert(loadstring(src, "@" .. n)) end
MODULE("CouleursSkins", "return { choisir = function(m) return m end, decoupe = function(n) return n end, pour = function() return Color3 end }")
VUES, REFS = {}, {}
function VUE(id, noms, att, rot)
	local v = { couteau = M.anims("LastTrain"), profil = "LastTrain", parts = {}, attributs = att, rotModele = rot, modele = { Name = "vue" } }
	for _, n in ipairs(noms) do v.parts[#v.parts+1] = { nom = n, role = "arme", o = rot, p = setmetatable({ Name = n, Size = Vector3.new(0.0625, 0.0625, 0.0625), Color = Color3.new(0, 0, 0) }, O) } end
	v.parts[#v.parts+1] = { nom = "Bras", role = "droite", o = rot, p = { Name = "Bras", Size = Vector3.one } }
	VUES[id] = v REFS[id] = {} VUES[id - 6] = nil REFS[id - 6] = nil
end
function IMG(id, t, W, fov, serie, gid, nom, debut, annule, cid, num, tc)
	local v, r = VUES[id], REFS[id] local g
	TEMPS, CAM.FieldOfView = t, fov
	if gid then g = r[gid] or {} r[gid] = g g.def, g.nom, g.debut, g.annuleA = GESTES[nom], nom, debut, annule end
	local avant = CREES
	local ex = M.offsets(v, { gesteRef = g, coupRef = cid, coupNum = num, coupTemps = tc, serie = serie, geste = g and nom }, t)
	local vus, n = {}, 0
	for _, a in ipairs(v.couteau.ARTICULATIONS) do NB(v._couteau.valeurs[a.nom]) end
	for _, p in ipairs(v.parts) do
		if p.role == "arme" then
			local c = ex[p.nom] p.dernier = c and W * c * p.o or W * p.o
			local k = c or "rien"
			if not vus[k] then n = n + 1 vus[k] = n vus[n] = c or CFrame.new() end
		end
	end
	NB(n) for i = 1, n do SORT(vus[i]) end
	for _, p in ipairs(v.parts) do if p.role == "arme" then NB(vus[ex[p.nom] or "rien"]) end end
	local f = v._couteau.pieces.Corps_Foyer local c = f and f.p.Color or Color3.new(0, 0, 0) NB(c.R * 255) NB(c.G * 255) NB(c.B * 255)
	if v._couteau.sorti and CREES > avant then error("des objets fabriques en cours de route : " .. (CREES - avant)) end
	v._couteau.sorti = true
	NB(#EMIS)
	for _, e in ipairs(EMIS) do NB(e.id) NB(e.n) if e.n > 0 then local p = e.e.Parent SORT(p.CFrame) local q = e.e
		NB(q.Lifetime.Min) NB(q.Lifetime.Max) NB(q.Speed.Min) NB(q.Speed.Max) NB(q.Drag or 0) NB(q.SpreadAngle and q.SpreadAngle.X or 0) NB(#q.Size) for _, k in ipairs(q.Size) do NB(k[1]) NB(k[2]) end
		NB(#q.Transparency) for _, k in ipairs(q.Transparency) do NB(k[1]) NB(k[2]) end NB(q.Color[1].R * 255) NB(q.Color[1].G * 255) NB(q.Color[1].B * 255) end end
	EMIS = {}
	local h = v._couteau.train.hotes or {} NB(#h) for _, x in ipairs(h) do NB(x.v.id) local q = x.p.CFrame.p NB(q.X) NB(q.Y) NB(q.Z) end
	return RENDRE()
end
"""
def luau(s): return re.sub(r"(?m)([\w.\[\]]+) ([+\-*/])= (.+?)(?= end\b|\s*--|$)", r"\1 = \1 \2 (\3)", s)
def bloc(T, nom):
    i = T.index("\nlocal function %s(" % nom) + 1; return T[i:T.index("\nend\n", i) + 5].replace("local function", "function", 1)
class Lua:
    def __init__(self):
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
nb = lambda x: "nil" if x is None else "%.12g" % x

LUA = None; NOMS = None; COMPTE = 0
def charger():
    """la LuaJIT, avec Couteaux.lua du jeu et le module livré"""
    global LUA
    if LUA: return LUA
    lire = lambda p: open(p, encoding="utf-8").read(); l = LUA = Lua(); l(CALE, "cale")
    l.chaine("SC", luau(lire(os.path.join(S.RACINE, "src", "ReplicatedStorage", "Couteaux.lua")))); l.chaine("SA", lire(S.MODULE))
    c = S.CLASSIC["sortieCouteau"]
    l("MODULE('Couteaux', SC) MODULE('AnimsLastTrain', SA) M = require('Couteaux') for k in pairs(M.FICHES) do M.FICHES[k] = nil end M.FICHES.LastTrain = { anims = 'AnimsLastTrain' }\n"
      "GESTES = { sortieCouteau = { bloque = %g, inspectApres = %g } } M.preparer(GESTES, { { duree = 0.78, piste = 1 }, { duree = 0.78, piste = 1 }, { duree = 0.80, piste = 1 } })\n" % (c["bloque"], c["inspectApres"]), "charge")
    return l
class vue:
    """une vue FPS dans la LuaJIT, menée par simuler.Vue"""
    def __init__(self, v, fov):
        global COMPTE, NOMS
        COMPTE += 1; self.n = COMPTE; self.v, self.fov = v, fov; self.lua = charger(); NOMS = NOMS or [*S.noms_pieces(), "Handle"]; self.noms = NOMS
        self.lua("VUE(%d, { %s }, { %s }, %s)" % (self.n, ", ".join('"%s"' % n for n in self.noms), ", ".join("%s = %s" % (k, vec(x)) for k, x in S.attributs().items()), mat(S.ROT)))
        self.P = []; self.foyer = (0, 0, 0); self.alea = random.Random(7); self.arts = self.lua("local o = {} for _, a in ipairs(M.anims('LastTrain').ARTICULATIONS) do o[#o+1] = a.nom end return table.concat(o, ' ')").split(); self.refs = {}
    def image(self, t, W):
        g, c = self.v.g, self.v.coup
        if g: self.refs[id(g["id"])] = g
        a = [self.n, "%.12g" % t, mat(W), self.fov, self.v.serie] + ([id(g["id"]), '"%s"' % g["nom"], nb(g["debut"]), nb(g["annule"])] if g else ["nil"] * 4)
        if c: self.refs[id(c["id"])] = c; a += [id(c["id"]), self.v.numCoup, "%.12g" % (t - c["debut"])]
        r = np.array([float(x) for x in self.lua("return IMG(%s)" % ", ".join(str(x) for x in a)).split()]); i = len(self.arts)
        val = dict(zip(self.arts, r[:i])); n = int(r[i]); i += 1; Ms = []
        for _ in range(n): Ms.append(np.vstack([r[i:i + 12].reshape(3, 4), [0, 0, 0, 1]])); i += 12
        ex = {k: Ms[int(j) - 1] for k, j in zip(self.noms, r[i:])}; i += len(self.noms); self.foyer = tuple(r[i:i + 3]); i += 3
        q = int(r[i]); i += 1
        for _ in range(q):
            ident, nn = int(r[i]), int(r[i + 1]); i += 2
            if nn < 0: self.P = [p for p in self.P if p["id"] != ident]; continue
            H = r[i:i + 12].reshape(3, 4); i += 12; vie, vit = r[i:i + 2], r[i + 2:i + 4]; drag, ouv = r[i + 4:i + 6]; i += 6; k = int(r[i]); i += 1; taille = r[i:i + 2 * k].reshape(k, 2); i += 2 * k
            k = int(r[i]); i += 1; tr = r[i:i + 2 * k].reshape(k, 2); i += 2 * k; coul = r[i:i + 3]; i += 3; A = self.alea
            for _ in range(nn):
                al, be = math.radians(A.uniform(-ouv, ouv)), math.radians(A.uniform(-ouv, ouv)); d = H[:, :3] @ np.array([math.sin(al), math.cos(al) * math.cos(be), math.sin(be)])
                self.P.append(dict(id=ident, t=t, d=d * 4 * A.uniform(*vit), vie=A.uniform(*vie), drag=drag, taille=taille, tr=tr, coul=coul, rot=A.uniform(0, 6.28), w=A.uniform(-.7, .7)))
        self.H = {int(r[i + 1 + 4 * j]): r[i + 2 + 4 * j:i + 5 + 4 * j] * 4 for j in range(int(r[i]))}
        return ex, val
    def particules(self, t):
        """ce qu'on voit de la vapeur à l'instant t (repère caméra, avant ECHELLE_VUE)"""
        o = []; self.P = [p for p in self.P if t - p["t"] < p["vie"]]
        for p in self.P:
            a = t - p["t"]; u = a / p["vie"]; k = p["drag"] * math.log(2); s = (1 - math.exp(-k * a)) / k if k > 0 else a
            o.append(dict(pos=self.H[p["id"]] + p["d"] * s, taille=4 * np.interp(u, p["taille"][:, 0], p["taille"][:, 1]), alpha=1 - np.interp(u, p["tr"][:, 0], p["tr"][:, 1]), couleur=p["coul"], rot=p["rot"] + p["w"] * a))
        return o
    def kill(self, rang): self.lua("local s, v, h = M.kill(VUES[%d], %d) assert(type(s) == 'string' and M.anims('LastTrain').SONS[s], 'son de kill')" % (self.n, rang))
    def nettoyer(self): self.lua("M.nettoyer(VUES[%d])" % self.n)

def comparer(mod, dire, ok):
    """le simulateur (main, flip et roulé des coups, avant-bras) face aux fonctions du jeu, exécutées par la LuaJIT. Les pièces, elles, en viennent déjà."""
    lua = charger(); T = S.T; i = T.index("\nlocal COURBES = {") + 1
    lua(luau(T[i:T.index("\n}\n", i) + 3].replace("local ", "", 1) + "\n".join(bloc(T, n) for n in ("poseCles", "valeurCles", "cadreBras"))) + "\nEPAULE_COUP, ANGLE_MIN_BRAS_COUP, POIGNET_COUP = %s, %g, 0" % (vec(S.EPAULE), S.ANGLE_MIN), "ArenaJeu")
    sons = lua("local n, bad = 0, '' local A = M.anims('LastTrain') local function voir(x) n = n + 1 if not A.SONS[x] then bad = bad .. x end end for _, g in pairs(GESTES) do for _, s in ipairs(g.sons or {}) do voir(s[2]) end end for r = 1, 9 do voir((A.sonKill(r))) end for _, s in ipairs(A.SWISH) do voir(s) end return n .. ' ' .. (bad == '' and 'tous' or bad)")
    dire("  Le module se charge et passe dans Couteaux.preparer sans avertissement ; sons appelés par les gestes, SWISH et sonKill(1 à 9) : %s, %s trouvés dans SONS : %s" % (*sons.split(), ok(sons.endswith("tous"), "sons")))
    pire = 0; total = 0
    for nom, (duree, _, ev) in S.scenes(mod).items():
        e = {}; n = [0]
        def suivre(v, im, t):
            if n[0] == 0:
                b = v.brasD; lua("piece = { bras = { grip = %s, coude = %s, versCoude = %s, refRot = %s, longueur = %g }, loc = CFrame.new() } FIG = {}" % (vec(b["grip"]), vec(b["coude"]), vec(b["vers"]), mat(np.c_[b["ref"], np.zeros(3)]), b["longueur"]))
            n[0] += 1; g, c = v.g, v.coup; code, moi, quoi = [], [], []
            if c: code.append("do local f, r = M.figureCoup(FIG, M.coup(VUES[%d], %d), %d, %.12g) NB(f) NB(math.deg(r)) end" % (v.lua.n, v.numCoup, id(c["id"]), t - c["debut"])); moi += [im["flip"], im["roule"]]; quoi += ["flip"] * 2
            else: code.append("FIG = {}")
            if g:
                pg = max(0, (t - g["debut"]) / g["d"]["duree"]); code.append("SORT(poseCles(GESTES.%s.droite, %.12g))" % (g["nom"], pg)); moi += list(S.poseCles(g["d"]["droite"], pg)[:3].ravel()); quoi += ["main"] * 12
            a = v.actuel if c else dict(poids=0, stable=0); code.append("SORT(cadreBras(%s, piece, %.12g, 0, %.12g))" % (mat(im["R"]), a["poids"], a["stable"])); moi += list(im["brasD"][:3].ravel()); quoi += ["bras"] * 12
            lui = [float(x) for x in lua("\n".join(code) + " return RENDRE()").split()]; assert len(lui) == len(moi), (nom, len(lui), len(moi))
            for x, y, q in zip(lui, moi, quoi): e[q] = max(e.get(q, 0), abs(x - y))
        S.jouer(mod, ev, duree, suivre=suivre); pire = max(pire, *e.values()); total += n[0]
        dire("  %-28s %3d images : écart maximal %s" % (nom, n[0], ", ".join("%s %.0e" % x for x in sorted(e.items()))))
    dire("  " + ok(pire < 5e-4, "le simulateur et le vrai code ne sont pas d'accord") + " : main, flip et roulé des coups, avant-bras, sur %d images" % total)
