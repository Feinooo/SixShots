-- FAUX MOTEUR ROBLOX (Lua 5.1 / LuaJIT) : (celui du LAST TRAIN du couteau, complété) juste assez pour exécuter le VRAI AnimsSheriffBigCatch.lua et le VRAI OutilsPremium.lua hors de Studio.
-- (D'après docs/bundles/finishers/one_way_ticket/etude/moteur.lua.) Sévère exprès : propriété inconnue, .Unit d'un vecteur nul, NaN, nil : erreur. Lancé par banc.py.
local infini = math.huge
math.clamp = function(x, a, b) assert(a <= b, "math.clamp : min > max") return x < a and a or x > b and b or x end
math.round = function(x) return math.floor(x + 0.5) end
math.sign = function(x) return x > 0 and 1 or x < 0 and -1 or 0 end
table.find = function(t, v) for i, x in ipairs(t) do if x == v then return i end end end
table.clear = function(t) for k in pairs(t) do t[k] = nil end end
table.clone = function(t) local r = {} for k, v in pairs(t) do r[k] = v end return r end
local function fini(x) return x == x and x ~= infini and x ~= -infini end

---------------------------------------------------------------- types
local V, CF = {}, {}
local function v3(x, y, z)
	assert(type(x) == "number" and type(y) == "number" and type(z) == "number", "Vector3 : nombre attendu")
	assert(fini(x) and fini(y) and fini(z), "Vector3 : NaN ou infini")
	return setmetatable({ x = x, y = y, z = z }, V)
end
V.__type = "Vector3"
local mV = {
	Dot = function(a, b) return a.x * b.x + a.y * b.y + a.z * b.z end,
	Cross = function(a, b) return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x) end,
	Lerp = function(a, b, t) return v3(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t) end,
}
V.__index = function(a, k)
	if k == "X" then return rawget(a, "x") elseif k == "Y" then return rawget(a, "y") elseif k == "Z" then return rawget(a, "z") end
	if k == "Magnitude" then return math.sqrt(a.x ^ 2 + a.y ^ 2 + a.z ^ 2) end
	if k == "Unit" then
		local m = math.sqrt(a.x ^ 2 + a.y ^ 2 + a.z ^ 2)
		assert(m > 1e-9, ".Unit d'un vecteur nul")
		return v3(a.x / m, a.y / m, a.z / m)
	end
	return mV[k] or error("Vector3." .. tostring(k), 2)
end
V.__newindex = function() error("Vector3 en lecture seule", 2) end
V.__add = function(a, b) return v3(a.x + b.x, a.y + b.y, a.z + b.z) end
V.__sub = function(a, b) return v3(a.x - b.x, a.y - b.y, a.z - b.z) end
V.__unm = function(a) return v3(-a.x, -a.y, -a.z) end
V.__eq = function(a, b) return a.x == b.x and a.y == b.y and a.z == b.z end
V.__mul = function(a, b)
	if type(a) == "number" then return v3(a * b.x, a * b.y, a * b.z) end
	if type(b) == "number" then return v3(a.x * b, a.y * b, a.z * b) end
	assert(getmetatable(b) == V, "Vector3 * ?")
	return v3(a.x * b.x, a.y * b.y, a.z * b.z)
end
V.__div = function(a, b) return v3(a.x / b, a.y / b, a.z / b) end
Vector3 = { new = function(x, y, z) return v3(x or 0, y or 0, z or 0) end, xAxis = v3(1, 0, 0), yAxis = v3(0, 1, 0), zAxis = v3(0, 0, 1), zero = v3(0, 0, 0), one = v3(1, 1, 1) }
Vector2 = { new = function(x, y) return setmetatable({ X = x or 0, Y = y or 0 }, { __type = "Vector2" }) end }

-- m = { r00, r01, r02, r10... } (colonnes : droite, haut, arrière)
local function cf(p, m) return setmetatable({ p = p, m = m }, CF) end
local I = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }
CF.__type = "CFrame"
local function mm(a, b)
	local r = {}
	for i = 0, 2 do for j = 0, 2 do r[i * 3 + j + 1] = a[i * 3 + 1] * b[j + 1] + a[i * 3 + 2] * b[3 + j + 1] + a[i * 3 + 3] * b[6 + j + 1] end end
	return r
end
local function mv(a, v) return v3(a[1] * v.x + a[2] * v.y + a[3] * v.z, a[4] * v.x + a[5] * v.y + a[6] * v.z, a[7] * v.x + a[8] * v.y + a[9] * v.z) end
local function tr(a) return { a[1], a[4], a[7], a[2], a[5], a[8], a[3], a[6], a[9] } end
local function quat(m)
	local t = m[1] + m[5] + m[9]
	local w, x, y, z
	if t > 0 then
		local s = math.sqrt(t + 1) * 2
		w, x, y, z = s / 4, (m[8] - m[6]) / s, (m[3] - m[7]) / s, (m[4] - m[2]) / s
	elseif m[1] > m[5] and m[1] > m[9] then
		local s = math.sqrt(1 + m[1] - m[5] - m[9]) * 2
		w, x, y, z = (m[8] - m[6]) / s, s / 4, (m[2] + m[4]) / s, (m[3] + m[7]) / s
	elseif m[5] > m[9] then
		local s = math.sqrt(1 + m[5] - m[1] - m[9]) * 2
		w, x, y, z = (m[3] - m[7]) / s, (m[2] + m[4]) / s, s / 4, (m[6] + m[8]) / s
	else
		local s = math.sqrt(1 + m[9] - m[1] - m[5]) * 2
		w, x, y, z = (m[4] - m[2]) / s, (m[3] + m[7]) / s, (m[6] + m[8]) / s, s / 4
	end
	return { w, x, y, z }
end
local function dequat(q)
	local w, x, y, z = q[1], q[2], q[3], q[4]
	return { 1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
		2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y) }
end
local mCF = {
	Inverse = function(a) local t = tr(a.m) return cf(-mv(t, a.p), t) end,
	VectorToWorldSpace = function(a, v) return mv(a.m, v) end,
	VectorToObjectSpace = function(a, v) return mv(tr(a.m), v) end,
	PointToWorldSpace = function(a, v) return mv(a.m, v) + a.p end,
	PointToObjectSpace = function(a, v) return mv(tr(a.m), v - a.p) end,
	Lerp = function(a, b, t)
		local q, r = quat(a.m), quat(b.m)
		local d = q[1] * r[1] + q[2] * r[2] + q[3] * r[3] + q[4] * r[4]
		if d < 0 then d = -d for i = 1, 4 do r[i] = -r[i] end end
		local k0, k1 = 1 - t, t
		if d < 0.9995 then
			local o = math.acos(d)
			k0, k1 = math.sin((1 - t) * o) / math.sin(o), math.sin(t * o) / math.sin(o)
		end
		local s, n = {}, 0
		for i = 1, 4 do s[i] = q[i] * k0 + r[i] * k1 n = n + s[i] ^ 2 end
		n = math.sqrt(n)
		for i = 1, 4 do s[i] = s[i] / n end
		return cf(a.p:Lerp(b.p, t), dequat(s))
	end,
}
mCF.ToObjectSpace = function(a, b) return a:Inverse() * b end
mCF.ToWorldSpace = function(a, b) return a * b end
CF.__index = function(a, k)
	local m = rawget(a, "m")
	if k == "Position" then return rawget(a, "p") elseif k == "X" then return a.p.x elseif k == "Y" then return a.p.y elseif k == "Z" then return a.p.z
	elseif k == "Rotation" then return cf(v3(0, 0, 0), m)
	elseif k == "RightVector" then return v3(m[1], m[4], m[7]) elseif k == "UpVector" then return v3(m[2], m[5], m[8])
	elseif k == "LookVector" then return v3(-m[3], -m[6], -m[9]) end
	return mCF[k] or error("CFrame." .. tostring(k), 2)
end
CF.__newindex = function() error("CFrame en lecture seule", 2) end
CF.__mul = function(a, b)
	assert(getmetatable(a) == CF, "? * CFrame")
	if getmetatable(b) == CF then return cf(mv(a.m, b.p) + a.p, mm(a.m, b.m)) end
	assert(getmetatable(b) == V, "CFrame * ?")
	return mv(a.m, b) + a.p
end
CF.__add = function(a, b) return cf(a.p + b, a.m) end
CF.__sub = function(a, b) return cf(a.p - b, a.m) end
local function deBase(p, x, y, z) return cf(p, { x.x, y.x, z.x, x.y, y.y, z.y, x.z, y.z, z.z }) end
local function axe(u, a)
	assert(math.abs(u.Magnitude - 1) < 1e-3, "fromAxisAngle : axe non unitaire")
	local c, s, k = math.cos(a), math.sin(a), 1 - math.cos(a)
	return cf(v3(0, 0, 0), { c + u.x * u.x * k, u.x * u.y * k - u.z * s, u.x * u.z * k + u.y * s, u.y * u.x * k + u.z * s, c + u.y * u.y * k, u.y * u.z * k - u.x * s,
		u.z * u.x * k - u.y * s, u.z * u.y * k + u.x * s, c + u.z * u.z * k })
end
CFrame = {
	new = function(x, y, z)
		if x == nil then return cf(v3(0, 0, 0), I) end
		if type(x) == "number" then return cf(v3(x, y, z), I) end
		assert(getmetatable(x) == V and y == nil, "CFrame.new(?)")
		return cf(x, I)
	end,
	Angles = function(x, y, z) return axe(Vector3.xAxis, x) * axe(Vector3.yAxis, y) * axe(Vector3.zAxis, z) end,
	fromAxisAngle = axe,
	fromMatrix = function(p, x, y, z)
		z = z or x:Cross(y)
		assert(math.abs(x.Magnitude - 1) < 2e-3 and math.abs(y.Magnitude - 1) < 2e-3 and math.abs(z.Magnitude - 1) < 2e-3 and math.abs(x:Dot(y)) < 2e-3
			and math.abs(x:Cross(y):Dot(z) - 1) < 5e-3, "CFrame.fromMatrix : base pas orthonormée directe")
		return deBase(p, x, y, z)
	end,
	lookAt = function(a, b, up)
		local l = (b - a).Unit
		local r = l:Cross(up or Vector3.yAxis)
		r = r.Magnitude < 1e-5 and Vector3.xAxis or r.Unit
		return deBase(a, r, r:Cross(l), -l)
	end,
	identity = cf(v3(0, 0, 0), I),
}
local C3 = { __type = "Color3" }
C3.__index = { Lerp = function(a, b, t) return Color3.new(a.R + (b.R - a.R) * t, a.G + (b.G - a.G) * t, a.B + (b.B - a.B) * t) end }
Color3 = { new = function(r, g, b) return setmetatable({ R = r or 0, G = g or 0, B = b or 0 }, C3) end }
Color3.fromRGB = function(r, g, b)
	return Color3.new(r / 255, g / 255, b / 255)
end
local function typ(nom, t) return setmetatable(t, { __type = nom }) end
NumberRange = { new = function(a, ...) local b = a if select('#', ...) > 0 then b = ... end assert(type(a) == 'number' and type(b) == 'number' and fini(a) and fini(b), 'NumberRange : nombre attendu') assert(a <= b, "NumberRange : min > max") return typ("NumberRange", { Min = a, Max = b }) end }
NumberSequenceKeypoint = { new = function(t, v, e) return typ("NumberSequenceKeypoint", { Time = t, Value = v, Envelope = e or 0 }) end }
ColorSequenceKeypoint = { new = function(t, v) return typ("ColorSequenceKeypoint", { Time = t, Value = v }) end }
NumberSequence = { new = function(a, b)
	local k = a
	if type(a) == "number" then k = { NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(1, b or a) } end
	assert(#k >= 2 and #k <= 20 and k[1].Time == 0 and k[#k].Time == 1, "NumberSequence : doit aller de 0 à 1")
	for i = 1, #k do assert(fini(k[i].Value) and k[i].Value >= 0, "NumberSequence : valeur") end
	for i = 2, #k do assert(k[i].Time >= k[i - 1].Time, "NumberSequence : ordre") end
	return typ("NumberSequence", { Keypoints = k })
end }
ColorSequence = { new = function(a, b)
	assert(getmetatable(a) == C3, "ColorSequence")
	return typ("ColorSequence", { Keypoints = { ColorSequenceKeypoint.new(0, a), ColorSequenceKeypoint.new(1, b or a) } })
end }
function typeof(x)
	local m = getmetatable(x)
	if type(x) == "table" and type(m) == "table" and rawget(m, "__type") then return m.__type end
	return type(x)
end
-- les seules valeurs admises (noms relus dans la doc officielle)
local ENUMS = {
	Material = "Neon SmoothPlastic Plastic", SurfaceType = "Smooth", TextureMode = "Stretch Wrap Static", BulkMoveMode = "FireCFrameChanged FireAllEvents",
	NormalId = "Front Back Top Bottom Left Right", ParticleEmitterShape = "Box Sphere Cylinder Disc", ParticleEmitterShapeStyle = "Volume Surface", ParticleEmitterShapeInOut = "Outward Inward InAndOut",
	ParticleOrientation = "FacingCamera FacingCameraWorldUp VelocityParallel VelocityPerpendicular", ParticleFlipbookLayout = "None Grid2x2 Grid4x4 Grid8x8", ParticleFlipbookMode = "Loop OneShot PingPong Random", HighlightDepthMode = "Occluded AlwaysOnTop",
	RaycastFilterType = "Include Exclude", PartType = "Ball Block Cylinder", RollOffMode = "InverseTapered",
}
Enum = setmetatable({}, { __index = function(_, k)
	local l = ENUMS[k] or error("Enum." .. k, 2)
	return setmetatable({}, { __index = function(_, v)
		assert((" " .. l .. " "):find(" " .. v .. " ", 1, true), "Enum." .. k .. "." .. v .. " n'existe pas")
		return "Enum." .. k .. "." .. v
	end })
end })

---------------------------------------------------------------- objets
local BASE = { BasePart = { Anchored = false, CanCollide = true, CanQuery = true, CanTouch = true, CastShadow = true, Size = Vector3.one, CFrame = CFrame.new(),
	Color = Color3.new(1, 1, 1), Material = "Enum.Material.Plastic", Transparency = 0, Reflectance = 0, TopSurface = 0, BottomSurface = 0 } }
local CLASSES = {
	Folder = {}, Model = {}, ModuleScript = {}, Accessory = {}, Camera = { CFrame = CFrame.new(), FieldOfView = 80 }, Humanoid = { Health = 100 }, Shirt = {}, Pants = {}, SurfaceAppearance = { EmissiveStrength = 1 }, WrapLayer = {}, SpecialMesh = { Scale = Vector3.one, Offset = Vector3.zero, TextureId = "x" },
	Part = { BASE.BasePart, Shape = "Enum.PartType.Block" }, MeshPart = { BASE.BasePart, TextureID = "" },
	Attachment = { CFrame = CFrame.new(), Position = Vector3.zero, WorldPosition = Vector3.zero, WorldCFrame = CFrame.new() }, Decal = { Transparency = 0, Texture = "", Color3 = Color3.new(1, 1, 1), Face = "Enum.NormalId.Front" },
	Weld = { Part0 = false, Part1 = false, C0 = CFrame.new(), C1 = CFrame.new() }, Motor6D = { Part0 = false, Part1 = false, C0 = CFrame.new(), C1 = CFrame.new() },
	PointLight = { Color = Color3.new(1, 1, 1), Range = 8, Brightness = 1, Shadows = false },
	Highlight = { Adornee = false, FillColor = Color3.new(1, 0, 0), OutlineColor = Color3.new(1, 1, 1), FillTransparency = 0.5, OutlineTransparency = 0, DepthMode = "Enum.HighlightDepthMode.AlwaysOnTop" },
	Beam = { Attachment0 = false, Attachment1 = false, FaceCamera = false, Segments = 10, Texture = "", TextureMode = 0, TextureLength = 1, TextureSpeed = 1, Color = 0,
		LightEmission = 0, LightInfluence = 0, Transparency = 0, Enabled = true, CurveSize0 = 0, CurveSize1 = 0, Width0 = 1, Width1 = 1, ZOffset = 0 },
	Trail = { Attachment0 = false, Attachment1 = false, Lifetime = 2, MinLength = 0.1, FaceCamera = false, LightEmission = 0, LightInfluence = 0, Color = 0, Transparency = 0, WidthScale = 0, Enabled = true },
	ParticleEmitter = { Texture = "", Color = 0, LightEmission = 0, LightInfluence = 1, Lifetime = 0, Speed = 0, SpreadAngle = Vector2.new(0, 0), Drag = 0, Acceleration = Vector3.zero,
		Rotation = NumberRange.new(0), RotSpeed = NumberRange.new(0), Shape = "Enum.ParticleEmitterShape.Box", ShapeStyle = "Enum.ParticleEmitterShapeStyle.Volume", ShapeInOut = "Enum.ParticleEmitterShapeInOut.Outward", Size = 0, Transparency = 0,
		EmissionDirection = "Enum.NormalId.Top", LockedToPart = false, ZOffset = 0, Orientation = "Enum.ParticleOrientation.FacingCamera", Squash = 0, Enabled = true, Rate = 20, FlipbookLayout = 0, FlipbookMode = 0, FlipbookFramerate = NumberRange.new(1), FlipbookStartRandom = false },
	Sound = { SoundId = "", Volume = 0.5, PlaybackSpeed = 1, IsLoaded = true, TimeLength = 1, TimePosition = 0, RollOffMode = 0, RollOffMinDistance = 10, RollOffMaxDistance = 100 },
}
local obj = { __type = "Instance" }
local ORDRE = 0
local meth = {}
MESURES = { tailles = 0, blocs = 0, crees = 0, emis = 0, rayons = 0, bulk = 0, sons = {}, vivants = {} }
local function nouveau(classe)
	local d = CLASSES[classe] or error("Instance.new(" .. tostring(classe) .. ")", 3)
	ORDRE = ORDRE + 1
	local p = {}
	if d[1] then for k, v in pairs(d[1]) do p[k] = v end end
	for k, v in pairs(d) do if k ~= 1 then p[k] = v end end
	local o = setmetatable({ _c = classe, _p = p, _e = {}, _a = {}, _n = ORDRE, _nom = classe }, obj)
	MESURES.crees = MESURES.crees + 1
	MESURES.vivants[o] = true
	return o
end
local function estBase(c) return c == "Part" or c == "MeshPart" end
obj.__index = function(o, k)
	if meth[k] then return meth[k] end
	if k == "Name" then return rawget(o, "_nom") elseif k == "Parent" then return rawget(o, "_parent") elseif k == "ClassName" then return rawget(o, "_c") end
	local p = rawget(o, "_p")
	if k == "Position" and p.CFrame and rawget(o, "_c") ~= "Attachment" then return p.CFrame.Position end
	if k == "Position" then return p.CFrame.Position end
	if p[k] ~= nil then if p[k] == false and (k:find("Attachment") or k:find("Part%d")) then return nil end return p[k] end
	for _, e in ipairs(rawget(o, "_e")) do if e._nom == k then return e end end
	error(rawget(o, "_c") .. "." .. tostring(k) .. " n'existe pas", 2)
end
obj.__newindex = function(o, k, v)
	assert(not rawget(o, "_mort") or k == "Parent", "objet détruit")
	if k == "Name" then rawset(o, "_nom", v) return end
	if k == "Parent" then
		local a = rawget(o, "_parent")
		if a then for i, e in ipairs(a._e) do if e == o then table.remove(a._e, i) break end end end
		rawset(o, "_parent", v)
		if v then table.insert(v._e, o) end
		return
	end
	local p = rawget(o, "_p")
	assert(v ~= nil, rawget(o, "_c") .. "." .. k .. " = nil")
	if k == "WorldCFrame" then local q = o.Parent p.CFrame = (q and (q._c == "Part" or q._c == "MeshPart")) and q.CFrame:ToObjectSpace(v) or v return end
	if k == "Position" then p.CFrame = CFrame.new(v) * p.CFrame.Rotation return end
	assert(p[k] ~= nil, rawget(o, "_c") .. "." .. tostring(k) .. " n'existe pas")
	if type(v) == "number" then assert(fini(v), k .. " : NaN") end
	if k:find("Transparency") and type(v) == "number" then assert(v > -1e-6 and v < 1 + 1e-6, k .. " hors de 0..1 : " .. v) end
	if k == "CFrame" then assert(getmetatable(v) == CF, "CFrame attendu") end
	if k == "Size" and estBase(o._c) then assert(v.x >= 0.001 and v.y >= 0.001 and v.z >= 0.001, "taille trop petite") MESURES.tailles = MESURES.tailles + 1 end
	p[k] = v
end
function meth.IsA(o, c)
	local k = o._c
	return k == c or (c == "BasePart" and estBase(k)) or (c == "Light" and k == "PointLight")
end
function meth.GetChildren(o) local r = {} for i, e in ipairs(o._e) do r[i] = e end return r end
function meth.GetDescendants(o)
	local r = {}
	local function v(x) for _, e in ipairs(x._e) do r[#r + 1] = e v(e) end end
	v(o)
	return r
end
function meth.FindFirstChild(o, n, rec)
	for _, e in ipairs(rec and o:GetDescendants() or o._e) do if e._nom == n then return e end end
	return nil
end
function meth.FindFirstChildWhichIsA(o, c) for _, e in ipairs(o._e) do if e:IsA(c) then return e end end return nil end
meth.FindFirstChildOfClass = meth.FindFirstChildWhichIsA
function meth.WaitForChild(o, n) return o:FindFirstChild(n) end
function meth.GetAttribute(o, n) return o._a[n] end
function meth.SetAttribute(o, n, v) o._a[n] = v end
function meth.Destroy(o)
	for _, e in ipairs(o:GetChildren()) do e:Destroy() end
	o.Parent = nil
	rawset(o, "_mort", true)
	MESURES.vivants[o] = nil
end
function meth.Clone(o)
	local c = nouveau(o._c)
	for k, v in pairs(o._p) do c._p[k] = v end
	rawset(c, "_nom", o._nom)
	for _, e in ipairs(o._e) do e:Clone().Parent = c end
	return c
end
function meth.Emit(o, n) assert(o.Lifetime.Min > 0, "vie nulle") assert(o._c == "ParticleEmitter" and n == math.floor(n) and n >= 1) MESURES.emis = MESURES.emis + n EMETTRE(o, n) end
function meth.Clear(o) assert(o._c == "ParticleEmitter") EFFACER(o) end
function meth.Play(o) MESURES.sons[#MESURES.sons + 1] = { id = o.SoundId, t = HORLOGE, volume = o.Volume, vitesse = o.PlaybackSpeed } end
Instance = { new = function(c, parent) assert(parent == nil) return nouveau(c) end }

---------------------------------------------------------------- monde
workspace = nouveau("Folder") workspace.Name = "Workspace"
local cam = nouveau("Camera")
rawset(workspace, "_p", { CurrentCamera = cam, Terrain = nouveau("Folder") })
BOITES = {} -- { min, max } : les murs, sols, plafonds
function meth.Raycast(_, o, d, params)
	assert(params, "rayon sans filtre")
	MESURES.rayons = MESURES.rayons + 1
	if PANNE then PANNE = PANNE - 1 assert(PANNE > 0, "panne voulue") end
	local L, best, bn = d.Magnitude, nil, nil
	assert(L > 0, "rayon nul")
	for _, b in ipairs(BOITES) do
		local t0, t1, dans = 0, 1, true
		for _, k in ipairs({ "x", "y", "z" }) do
			local p, v, a, c = o[k == "x" and "X" or k == "y" and "Y" or "Z"], d[k == "x" and "X" or k == "y" and "Y" or "Z"], b[1][k == "x" and "X" or k == "y" and "Y" or "Z"], b[2][k == "x" and "X" or k == "y" and "Y" or "Z"]
			if p < a or p > c then dans = false end
			if math.abs(v) < 1e-9 then
				if p < a or p > c then t0, t1 = 1, 0 end
			else
				local u, w = (a - p) / v, (c - p) / v
				if u > w then u, w = w, u end
				t0, t1 = math.max(t0, u), math.min(t1, w)
			end
		end
		if not dans and t0 <= t1 and (not best or t0 < best) then best = t0 end
	end
	return best and { Position = o + d * best, Distance = L * best } or nil
end
function meth.Blockcast(_, c, taille, d, params)
	assert(params and getmetatable(c) == CF and getmetatable(taille) == V and getmetatable(d) == V, "Blockcast : arguments")
	assert(math.min(taille.x, taille.y, taille.z) > 0 and d.Magnitude > 0 and d.Magnitude <= 1024, "Blockcast : taille ou longueur")
	MESURES.blocs = MESURES.blocs + 1
	local A = { c.RightVector, c.UpVector, -c.LookVector }
	local D = { taille.x / 2, taille.y / 2, taille.z / 2 }
	local E = { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis }
	local axes = { A[1], A[2], A[3], E[1], E[2], E[3] }
	for i = 1, 3 do for j = 1, 3 do local x = A[i]:Cross(E[j]) if x.Magnitude > 1e-4 then axes[#axes + 1] = x.Unit end end end
	local best
	for _, b in ipairs(BOITES) do
		local m, h = (b[1] + b[2]) / 2, (b[2] - b[1]) / 2
		local t0, t1, dehors, rate = 0, 1, false, false
		for _, u in ipairs(axes) do
			local r = h.x * math.abs(u.x) + h.y * math.abs(u.y) + h.z * math.abs(u.z)
			for i = 1, 3 do r = r + D[i] * math.abs(A[i]:Dot(u)) end
			local g, v = (c.p - m):Dot(u), d:Dot(u)
			if math.abs(g) > r then dehors = true end
			if math.abs(v) < 1e-9 then
				if math.abs(g) > r then rate = true end
			else
				local a, z = (-r - g) / v, (r - g) / v
				if a > z then a, z = z, a end
				t0, t1 = math.max(t0, a), math.min(t1, z)
			end
		end
		if dehors and not rate and t0 <= t1 and (not best or t0 < best) then best = t0 end
	end
	return best and { Position = c.p + d * best, Distance = d.Magnitude * best } or nil
end
function meth.BulkMoveTo(_, p, c)
	assert(#p == #c, "BulkMoveTo : listes inégales")
	MESURES.bulk = math.max(MESURES.bulk, #p)
	local vus = {}
	for i, x in ipairs(p) do assert(x:IsA("BasePart") and x.Anchored and not vus[x], x.Name .. " : déplacé deux fois dans la même image") vus[x] = true x.CFrame = c[i] end
end
RaycastParams = { new = function() return {} end }

local services = {}
local function service(n, t) services[n] = setmetatable(t, { __index = function(_, k) error(n .. ":" .. tostring(k), 2) end, __type = "Instance" }) return services[n] end
local RS = nouveau("Folder")
services.ReplicatedStorage = RS
services.SoundService = nouveau("Folder")
local moi = nouveau("Folder")
service("Players", { LocalPlayer = moi, GetPlayers = function() return JOUEURS or {} end })
TWEENS = {}
service("TweenService", { Create = function(_, o, _, buts) return { Play = function() TWEENS[#TWEENS + 1] = { o = o, t = HORLOGE } for k in pairs(buts) do local _ = o[k] end end } end })
TweenInfo = { new = function(d) return { Time = d } end } service("HttpService", {})
service("ContentProvider", { PreloadAsync = function() end })
service("Debris", { AddItem = function() end })
service("Lighting", { GetSunDirection = function() return Vector3.yAxis end })
game = { GetService = function(_, n) return services[n] or error("service " .. n) end }
task = { spawn = function(f, ...) f(...) end, wait = function() end, delay = function() end, defer = function(f) f() end }
warn = print
HORLOGE = 0
local vraiClock = os.clock
os = { clock = function() return HORLOGE end }
VRAI_TEMPS = vraiClock

---------------------------------------------------------------- modules
local modules = {}
function MODULE(nom, source)
	local s = nouveau("ModuleScript") s.Name = nom s.Parent = RS
	modules[s] = source
	return s
end
function require(s)
	local m = modules[s]
	if type(m) == "string" then
		local f, err = loadstring(m, "@" .. s.Name)
		assert(f, err)
		m = setfenv(f, setmetatable({ script = s }, { __index = _G }))()
		modules[s] = m
	end
	return assert(m, "module absent")
end
