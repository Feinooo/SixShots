-- LES PLANCHES : chaque geste joué à 120 i/s, photographié aux instants demandés -> images.json ; les angles de toutes les situations -> angles.json
local A = ANIMS
local images, angles, visees, bascules = {}, {}, {}, {}
local function planche(nom, opt, instants, agir, t0)
	PART = {}
	GRAINE(opt.graine or 11)
	local S = VUE(opt)
	S.surImage = function(S)
		local a = S.info.premium.angles
		angles[string.format("%.0f,%.0f", a[1] * 2, a[2] * 2)] = true
		if S.adsVu > 0.5 then visees[string.format("%.0f", a[1] * 2)] = true end
		if S.vue.bascule then bascules[#bascules + 1] = S end
	end
	local pas = 1 / 120
	for _ = 1, 40 do S.image(pas) end
	if opt.avant then opt.avant(S) for _ = 1, 30 do S.image(pas) end end
	local depart = HORLOGE
	local k = 1
	local fin = instants[#instants]
	while HORLOGE - depart < fin + 0.02 do
		local x = HORLOGE - depart
		agir(S, x)
		S.image(pas)
		while k <= #instants and HORLOGE - depart >= instants[k] - pas / 2 do
			images[#images + 1] = IMAGE_JSON(S, string.format("%s|%.3f", nom, instants[k]))
			k = k + 1
		end
	end
end
local function au_depart(f) return function(S, x) if x == 0 then f(S) end end end
for r = 0, 5 do planche("repos", { serie = r }, { 0.5 + r * 0.01 }, function() end) end
for r = 0, 5 do planche("repos_visee", { serie = r, avant = function(S) S.viser(true) end }, { 0.5 + r * 0.01 }, function() end) end
planche("sortie", {}, { 0.05, 0.17, 0.23, 0.29, 0.34, 0.385, 0.40, 0.44, 0.50, 0.56, 0.62, 0.80 }, au_depart(function(S) S.sortir() end))
planche("tir_hanche", {}, { 0.008, 0.025, 0.05, 0.083, 0.13, 0.20, 0.27, 0.40 }, au_depart(function(S) S.tirer() end))
planche("tir_visee", { avant = function(S) S.viser(true) end }, { 0.008, 0.025, 0.05, 0.083, 0.13, 0.20, 0.27, 0.40 }, au_depart(function(S) S.tirer() end))
planche("tir_visee_5", { serie = 5, avant = function(S) S.viser(true) end }, { 0.008, 0.025, 0.05, 0.083, 0.13, 0.20, 0.27, 0.40 }, au_depart(function(S) S.tirer() end))
planche("recharge", { avant = function(S) S.balles = 0 end }, { 0.05, 0.20, 0.30, 0.40, 0.50, 0.58, 0.68, 0.79, 0.95, 1.20, 1.34, 1.36, 1.44, 1.50, 1.58, 1.70, 1.85 }, au_depart(function(S) S.recharger() end))
planche("inspection", { serie = 1 }, { 0.40, 0.80, 1.05, 1.20, 1.54, 1.60, 1.66, 1.84, 1.95, 2.06, 2.24, 2.45, 2.70, 2.90, 3.05, 3.23, 3.50, 3.80, 3.97, 4.00, 4.03, 4.20, 4.30, 4.50 }, au_depart(function(S) S.inspecter() end))
planche("visite", {}, { 0.25, 0.37, 0.50, 0.61, 0.71, 0.81, 0.90, 0.95, 1.10, 1.20, 1.28, 1.45, 1.66, 1.74, 1.84, 2.00 }, au_depart(function(S) S.attendre(1) end))
planche("soleil", {}, { 0.10, 0.35, 0.60, 0.90, 1.05, 1.25, 1.60, 1.90 }, au_depart(function(S) S.attendre(2) end))
local function tuer(r) return au_depart(function(S) S.tirer() S.tuer(r) end) end
planche("kill_1", { serie = 0 }, { 0.025, 0.05, 0.10, 0.15, 0.20, 0.30, 0.45, 0.80 }, tuer(1))
planche("kill_3", { serie = 2 }, { 0.04, 0.07, 0.10, 0.13, 0.19, 0.27, 0.40, 0.80 }, tuer(3))
planche("kill_5", { serie = 4 }, { 0.04, 0.09, 0.16, 0.23, 0.30, 0.345, 0.38, 0.415, 0.47, 0.55, 0.70, 1.00 }, tuer(5))
planche("kill_5_visee", { serie = 4, avant = function(S) S.viser(true) end }, { 0.04, 0.09, 0.16, 0.23, 0.30, 0.36, 0.415, 0.60 }, tuer(5))
planche("vide", { avant = function(S) S.balles = 0 end }, { 0.02, 0.045, 0.065, 0.09, 0.115, 0.15, 0.20, 0.30 }, au_depart(function(S) S.tirer() end))
planche("coupee", {}, { 1.34, 1.37, 1.39, 1.41, 1.43, 1.45, 1.50, 1.60 }, function(S, x) if x == 0 then S.inspecter() end if x >= 1.35 and not S.f then S.f = true S.viser(true) end end)
local f = io.open(SORTIE_BANC .. "/images.json", "w") f:write("[" .. table.concat(images, ",\n") .. "]") f:close()
-- d'autres situations, pour les collisions seulement
local sac = images images = {}
for r = 1, 7 do planche("x", { serie = r - 1 }, { 2.5 }, tuer(r)) planche("x", { serie = r, graine = r * 7 }, { 2.4 }, function(S, x) if x >= (S.p or 0) and S.balles > 0 then S.p = x + 0.42 S.tirer() end end) end
planche("x", { serie = 5 }, { 30 }, function() end)
planche("x", { serie = 2 }, { 6 }, function(S, x) S.enAir = (x % 2 < 1) and 1 or 0 S.att = x % 2 > 1 and math.exp(-5 * (x % 1)) or 0 S.glisse = x > 4 and 1 or 0 end)
for q = 1, 12 do planche("x", { serie = 3 }, { q * 0.35 + 0.5 }, function(S, x) if x == 0 then S.inspecter() end if x > q * 0.35 and not S.f then S.f = true S.tirer() end end) end
local l = {} for k in pairs(angles) do l[#l + 1] = "[" .. k .. "]" end
local v = {} for k in pairs(visees) do v[#v + 1] = k end
f = io.open(SORTIE_BANC .. "/angles.json", "w") f:write('{"paires":[' .. table.concat(l, ",") .. '],"visee":[' .. table.concat(v, ",") .. "]}") f:close()
print(#sac .. " images, " .. #l .. " couples d'angles")
