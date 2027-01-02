-- (celui du Sheriff LAST TRAIN, docs/bundles/gestes/lasttrain/banc/jeu.lua ; ici chaque pièce a sa carte)
-- LA VUE EN MAIN DU JEU (boucle d'ArenaJeu.client.lua), réduite au Sheriff, autour du VRAI module. Les fonctions poseCles, majRessort, impulsion et
-- cadreBras ne sont pas recopiées : banc.py les prend dans ArenaJeu et les exécute (S_ARENA). Repère : caméra AVANT l'échelle de la vue (0,25).
camera = workspace.CurrentCamera
rawset(camera, "_p", { CFrame = CFrame.new(), FieldOfView = 80, ViewportSize = Vector2.new(1920, 1080) })
EPAULE_COUP, POIGNET_COUP, ANGLE_MIN_BRAS_COUP = Vector3.zero, 0, 0
assert(loadstring(S_ARENA, "@ArenaJeu"))()
local O, M = require(ReplicatedStorageO), require(ReplicatedStorageM)
ANIMS = M
local ECHELLE = 0.25
local HANCHE = CFrame.new(1.05, -1.25, -2.6) * CFrame.Angles(0.12, 0.24, 0.16)
local VISEE = CFrame.new(0, -LIGNE, -2.7)
local DOIGT = Vector3.new(0, 0.24, -0.33)
local function doux(x) return x * x * (3 - 2 * x) end
local function seg(p, a, b) return math.clamp((p - a) / (b - a), 0, 1) end

-- les émissions, pour rejouer les particules
EMISSIONS = {}
function EMETTRE(e, n)
	local p = e.Parent
	local cf = p:IsA("Attachment") and p.Parent.CFrame * p.CFrame or p.CFrame
	EMISSIONS[#EMISSIONS + 1] = { e = e, n = n, t = HORLOGE, cf = cf, bloque = e.LockedToPart }
end
function EFFACER(e) EMISSIONS[#EMISSIONS + 1] = { e = e, n = -1, t = HORLOGE } end

-- une vue neuve ; `serie` : les kills déjà faits. Chaque pièce a une orientation propre au hasard : le module ne doit rien en supposer
function VUE(serie, opt)
	opt = opt or {}
	local v = { modele = Instance.new("Model"), parts = {}, type = "Sheriff", attributs = ATTRIBUTS, debut = -999, chien = 0.42, chienCible = 0.42, axeChien = ATTRIBUTS.AxeChien,
		axeDetente = ATTRIBUTS.AxeDetente, axeGrue = ATTRIBUTS.AxeGrue, ressortD = { p = Vector3.zero, v = Vector3.zero, a = Vector3.zero, w = Vector3.zero },
		ressortArme = { p = Vector3.zero, v = Vector3.zero, a = Vector3.zero, w = Vector3.zero } }
	v.modele.Parent = camera
	local info = { pieces = {} }
	math.randomseed(opt.graine or 3)
	local function piece(nom, c, r)
		local x
		local p = Instance.new("MeshPart")
		p.Name, p.Size, p.Parent = nom, Vector3.new(0.0625, 0.0625, 0.0625), v.modele
		if nom ~= "Handle" then local a = Instance.new("SurfaceAppearance") a.EmissiveStrength = 0 a.Parent = p x = a end
		x = { p = p, sa = x, o = CFrame.new(c) * r, nom = nom, role = "arme", chien = nom:sub(1, 5) == "Chien", barillet = nom:sub(1, 8) == "Barillet", grue = nom:sub(1, 4) == "Grue" }
		x.repos = x.o
		v.parts[#v.parts + 1] = x
		info.pieces[nom] = x
	end
	piece("Handle", Vector3.zero, CFrame.new())
	for _, q in ipairs(PIECES) do piece(q[1], q[2], CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)) end
	return { vue = v, info = info, S = { serie = serie or 0, balles = opt.balles or 6, tir = 0, adsAlpha = opt.ads and 1 or 0, vise = opt.ads or false, killPunch = 0 }, n0 = #v.parts,
		bras = { grip = Vector3.new(0, -0.12, 0.14), coude = HANCHE * Vector3.new(0, -0.12, 0.14) + Vector3.new(0.9, -1.05, 1.5).Unit * 3.5, versCoude = Vector3.new(0.9, -1.05, 1.5).Unit * 3.5,
			refRot = HANCHE.Rotation, longueur = 4.8 } }
end

ACTIONS = {
	sortie = function(J, t) J.vue.debut, J.vue.chien, J.vue.chienCible = t, 0, 0 J.S.geste = { nom = M.SORTIE, def = M.GESTES[M.SORTIE], debut = t, faits = {} } end,
	tir = function(J, t)
		local S, v = J.S, J.vue
		if S.recharge then return end
		S.inspect, S.tir, v.chien, v.tirImpulsion, S.balles = nil, t, 0, true, math.max(0, S.balles - 1)
		v.chienCible = 0.42
		if S.geste and S.geste.def.annulable then S.geste.annuleA = S.geste.annuleA or t end
		local W = J.W or HANCHE
		local bout = W * BOUT
		M.tir(camera.CFrame * (bout * ECHELLE), Vector3.new(0, 0, -1), ECHELLE, workspace)
	end,
	kill = function(J, t) J.S.serie = J.S.serie + 1 J.S.killPunch = 1 M.kill(J.info, J.S.serie) assert(M.sonKill(J.S.serie, 0.8)) end,
	mort = function(J) J.S.serie = 0 end,
	recharge = function(J, t) J.S.inspect = nil J.S.recharge = t if J.S.geste and J.S.geste.def.annulable then J.S.geste.annuleA = J.S.geste.annuleA or t end end,
	inspect = function(J, t)
		if (J.S.geste or J.S.inspect) and J.pose then J.fondu = { debut = t } for k, x in pairs(J.pose) do J.fondu[k] = x end end
		J.S.geste = nil
		J.S.inspect = t
	end,
	attente = function(J, t, nom) J.S.geste = { nom = nom, def = assert(M.GESTES[nom]), debut = t, faits = {} } end,
	ads = function(J, t, oui) J.S.vise = oui if oui then J.S.inspect = nil end end,
	ranger = function(J) M.nettoyer(J.info) end,
}

-- une image (la suite des opérations d'ArenaJeu)
function IMAGE(J, t, dt)
	HORLOGE = t
	local S, v, info = J.S, J.vue, J.info
	local rien = CFrame.new()
	S.adsAlpha = S.adsAlpha + ((S.vise and 1 or 0) - S.adsAlpha) * math.min(1, dt * 14)
	if S.adsAlpha > 0.999 then S.adsAlpha = 1 elseif S.adsAlpha < 0.001 then S.adsAlpha = 0 end
	local ads = S.adsAlpha
	S.killPunch = math.max(0, S.killPunch - dt / 0.22)
	local kick = 4 * S.killPunch * (1 - S.killPunch)
	camera.FieldOfView = 80 * (1 - 0.28 * ads)
	local pisteD, special, tour, bascule, spin, pMain = rien, rien, nil, 0, 0, 0
	local g = S.geste
	if g then
		local pG = math.max((t - g.debut) / g.def.duree, 0)
		local poids = g.annuleA and 1 - math.clamp((t - g.annuleA) / 0.15, 0, 1) or 1
		if pG >= 1 or poids <= 0 then S.geste, g = nil, nil
		else
			pisteD = rien:Lerp(poseCles(g.def.droite, pG), poids)
			if g.def.cale and not g.faits.cale and pG >= g.def.cale then
				g.faits.cale = true
				impulsion(v.ressortD, Vector3.new(0, -0.45, 0.05), Vector3.new(-0.5, 0, 0), 1)
				impulsion(v.ressortArme, Vector3.zero, Vector3.new(-2.8, 0, 0), 1)
			end
			if g.def.chien and not g.faits.chien and pG >= g.def.chien then g.faits.chien = true v.chienCible = 0.42 end
		end
	end
	if S.recharge then
		local p = math.clamp((t - S.recharge) / 2, 0, 1)
		special, bascule, spin = M.recharge(p)
		if p >= 1 then S.recharge, S.balles = nil, 6 end
	elseif S.inspect then
		local def = M.GESTES[M.INSPECT]
		local p = (t - S.inspect) / def.duree
		if p >= 1 then S.inspect = nil
		else
			local main = math.sin(p * math.pi)
			special = poseCles(def.droite, p) * CFrame.Angles(math.sin(t * 7.3) * 0.012 * main, math.sin(t * 5.1) * 0.015 * main, math.sin(t * 6.2) * 0.01 * main)
			pMain = math.clamp(p / 0.08, 0, 1) * (1 - doux(seg(p, 0.84, 0.97)))
			local b, tr = def.barillet, def.tour
			spin = (1 - (1 - seg(p, b.debut, b.fin)) ^ 2) * math.pi * 2 * b.tours
			if tr and p > tr.debut and p < tr.fin then
				local u = (p - tr.debut) / (tr.fin - tr.debut)
				tour = CFrame.new(DOIGT) * CFrame.Angles(-math.pi * 2 * tr.tours * (1 - u * u * (3 - 2 * u)), 0, 0) * CFrame.new(-DOIGT)
			end
		end
	end
	local f = J.fondu
	local a = f and (t - f.debut) / 0.08 or 1
	if a >= 1 or not (g or S.inspect) then J.fondu, f = nil, nil
	else
		a = doux(math.max(a, 0))
		pisteD, special = f.pisteD:Lerp(pisteD, a), f.special:Lerp(special, a)
		if f.tour or tour then tour = (f.tour or rien):Lerp(tour or rien, a) end
		pMain = f.bras + (pMain - f.bras) * a
	end
	J.pose = { pisteD = pisteD, special = special, tour = tour, bras = pMain }
	local base = HANCHE:Lerp(VISEE, ads)
	local rue = CFrame.new(0, 0.03 * kick, 0.08 * kick) * CFrame.Angles(0.22 * kick * (1 - 0.6 * ads), 0, 0.08 * kick)
	if v.tirImpulsion then
		v.tirImpulsion = false
		local q = 1 - 0.52 * ads
		impulsion(v.ressortD, Vector3.new(0, 0.5, 3.2) * q, Vector3.new(2.6 * q, 0, 0.12), 1)
	end
	local impD, impA = majRessort(v.ressortD, 115, 13, dt), majRessort(v.ressortArme, 260, 18, dt)
	local R = base * impD * pisteD * rue * special
	local W = R * impA
	if tour then W = W * tour end
	J.W, J.R = W, R
	v.chien = v.chien + (v.chienCible - v.chien) * math.min(1, dt * 9)
	local chienCF = CFrame.new(v.axeChien) * CFrame.Angles(v.chien, 0, 0) * CFrame.new(-v.axeChien)
	local pivot
	if spin ~= 0 then pivot = CFrame.new(CENTRE) * CFrame.Angles(0, 0, spin) * CFrame.new(-CENTRE) end
	v.bascule = nil
	if bascule > 0 then
		v.bascule = CFrame.new(v.axeGrue) * CFrame.Angles(0, 0, bascule * math.rad(80)) * CFrame.new(-v.axeGrue)
		pivot = v.bascule * (pivot or rien)
	end
	local extras = M.offsets(info, v, { centre = CENTRE, tir = S.tir, sortie = v.debut, volume = 0.8, ads = ads, glisse = 0, vitesseH = 0, enAir = 0, atterrissage = 0, balles = S.balles, vitrine = false,
		recharge = S.recharge, rechargeDuree = 2, inspect = S.inspect, inspectDuree = M.GESTES[M.INSPECT].duree, serie = S.serie, geste = S.geste and S.geste.nom, gesteDebut = S.geste and S.geste.debut }, t)
	if f and f.extras then
		local x = doux(math.clamp((t - f.debut) / 0.08, 0, 1))
		local mel = table.clone(extras)
		for nom, c in pairs(f.extras) do mel[nom] = c:Lerp(extras[nom] or rien, x) end
		for nom, c in pairs(extras) do if f.extras[nom] == nil then mel[nom] = rien:Lerp(c, x) end end
		extras = mel
	end
	J.pose.extras = extras
	J.arme = {} -- la place de chaque pièce SUR l'arme (repère de l'outil), sans la main
	for _, p in ipairs(v.parts) do
		local c = rien
		if p.chien then c = c * chienCF end
		if pivot and p.barillet then c = c * pivot end
		if p.grue and v.bascule then c = c * v.bascule end
		if extras[p.nom] then c = c * extras[p.nom] end
		c = c * p.o
		J.arme[p.nom] = c
		local rel = W * c
		p.dernier = rel
		p.p.CFrame = camera.CFrame * CFrame.new(rel.Position * ECHELLE) * rel.Rotation
	end
	J.brasCF = cadreBras(R, { bras = J.bras, loc = rien, o = rien }, nil, pMain, 0)
	return extras
end

-- joue une scène : evts = { { instant, action, argument }, ... } ; suivre(J, t, n) après chaque image
function JOUER(opt, evts, duree, suivre)
	EMISSIONS, MESURES.sons, TWEENS = {}, {}, {}
	local T0, pas = opt.T0 or 100, opt.pas or 1 / 60
	M.sonAttenteA = nil
	HORLOGE = T0
	local J = VUE(opt.serie, opt)
	J.T0 = T0
	local i, n = 1, 0
	local avant = opt.avant or 0.1
	local t = -avant
	while t <= duree + 1e-6 do
		while evts[i] and evts[i][1] <= t + 1e-9 do
			HORLOGE = T0 + t
			ACTIONS[evts[i][2]](J, T0 + t, evts[i][3])
			i = i + 1
		end
		IMAGE(J, T0 + t, n == 0 and 1 / 60 or J.dt)
		if suivre then suivre(J, t, n) end
		n = n + 1
		J.dt = opt.pasHasard and pas * (0.5 + math.random() * 1.6) or pas
		t = t + J.dt
	end
	return J
end
