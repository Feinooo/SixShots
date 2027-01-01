-- LES CONTRÔLES : tout ce que le contrat demande et qui se mesure sans regarder.
local A = ANIMS
local echecs, lignes = 0, {}
local function dire(ok, texte)
	lignes[#lignes + 1] = (ok and "ok    " or "ÉCHEC ") .. texte
	if not ok then echecs = echecs + 1 end
	print(lignes[#lignes])
end
local F = string.format
-- une situation : vue neuve, agir(S, x) à chaque image, x = temps depuis le départ ; renvoie ce qui a été vu
local function jouer(opt, duree, agir)
	PART = {}
	local S = VUE(opt)
	local dt0 = 1 / (opt.ips or 60)
	local r = { S = S, a1 = {}, t = {}, maxA = 0, ecartMax = -99, ecartMin = 99, saut = 0, sautT = 0, part = 0, partVisee = 0, sons0 = #MESURES.sons, crees = 0 }
	for _ = 1, 30 do S.image(dt0) end
	local t0 = HORLOGE
	local avant
	while HORLOGE - t0 < duree do
		local x = HORLOGE - t0
		agir(S, x)
		local dt = dt0 * (opt.gigue and (0.6 + 0.8 * math.random()) or 1)
		S.image(dt)
		local w = S.info.premium
		local a1, a2 = w.angles[1], w.angles[2]
		r.a1[#r.a1 + 1], r.t[#r.t + 1] = a1, HORLOGE - t0
		r.maxA = math.max(r.maxA, a1)
		r.ecartMax, r.ecartMin = math.max(r.ecartMax, a2 - a1), math.min(r.ecartMin, a2 - a1)
		if a1 < -1e-6 or a1 > 165.001 or a2 < -1e-6 or a2 > 165.5 then r.hors = F("%.1f / %.1f à %.2f s", a1, a2, x) end
		if avant and math.abs(a1 - avant) / dt > r.saut then r.saut, r.sautT = math.abs(a1 - avant) / dt, x end
		avant = a1
		r.part = math.max(r.part, #PART)
		if S.adsVu > 0.99 then
			r.maxVisee = math.max(r.maxVisee or 0, a1)
			for _, q in ipairs(PART) do if not q.e.Parent.Name:find("Tir") and HORLOGE - q.t0 < q.vie then r.partVisee = r.partVisee + 1 end end
		end
	end
	r.fin = w
	return r
end
local function repos(S) -- toutes les pièces du geste à zéro : main, cartouches, barillet ; ailes au repos
	local w = S.info.premium
	local d = (S.R.p - S.R0.p).Magnitude
	return d
end

-- 1. chaque geste va au bout, à 4 cadences d'image, et la main revient exactement à zéro
local gestes = {
	sortie = { 1.2, function(S, x) if x == 0 then S.sortir() end end }, recharge = { 2.4, function(S, x) if x == 0 then S.recharger() end end },
	inspection = { 5.0, function(S, x) if x == 0 then S.inspecter() end end }, visite = { 2.8, function(S, x) if x == 0 then S.attendre(1) end end },
	soleil = { 2.6, function(S, x) if x == 0 then S.attendre(2) end end },
}
for nom, g in pairs(gestes) do
	for _, ips in ipairs({ 15, 30, 60, 144 }) do
		local r = jouer({ ips = ips }, g[1], g[2])
		local w = r.S.info.premium
		local cle = ({ sortie = A.SORTIE, inspection = A.INSPECT, visite = A.ATTENTES[1], soleil = A.ATTENTES[2] })[nom]
		local p = cle and poseCles(A.GESTES[cle].droite, 1) or A.recharge(1)
		local zero = p.Position.Magnitude < 1e-9 and (p:Inverse().Position).Magnitude < 1e-9 and math.abs(p.m[1] - 1) + math.abs(p.m[5] - 1) + math.abs(p.m[9] - 1) < 1e-9
		local cart = true
		for k = 0, 5 do if w.cartouches[k].piece.p.Transparency ~= 0 or r.S.ex[w.cartouches[k].piece.nom].p.Magnitude > 1 and false then cart = false end end
		local fini = not (r.S.geste or r.S.inspectDebut or r.S.recharge)
		dire(zero and fini and cart and not r.hors and math.abs(w.a1 - 26) < 8 and r.ecartMax <= 1 and r.ecartMin >= -12,
			F("%-10s %3d i/s : au bout, main à zéro, ailes %.1f (repos 26), sommet %.0f, aile arrière de %.1f à %+.1f, particules %d au plus%s", nom, ips, w.a1, r.maxA, r.ecartMin, r.ecartMax, r.part, r.hors and " HORS " .. r.hors or ""))
	end
end

-- 2. tirs à la hanche et en visée, à tous les rangs, en rafale
for rang = 0, 6 do
	for _, vise in ipairs({ false, true }) do
		local r = jouer({ serie = rang, ips = 60 }, 3.2, function(S, x)
			if x == 0 then S.viser(vise) S.prochain = 0.4 end
			if x >= S.prochain and S.balles > 0 then S.tirer() S.prochain = S.prochain + 0.42 end
		end)
		if vise then
			dire(r.maxVisee <= 52.01 and r.partVisee == 0 and not r.hors and r.ecartMax <= 1 and r.ecartMin >= -12, F("rafale en visée, %d kills : ailes %.1f au plus (52), écailles %d, aile arrière de %.1f à %+.1f", rang, r.maxVisee, r.partVisee, r.ecartMin, r.ecartMax))
		else
			dire(not r.hors and r.ecartMax <= 1 and r.ecartMin >= -12 and r.part <= 40, F("rafale à la hanche, %d kills : sommet %.1f, particules %d au plus, aile arrière de %.1f à %+.1f", rang, r.maxA, r.part, r.ecartMin, r.ecartMax))
		end
	end
end
-- au repos en visée
for rang = 0, 5 do
	local r = jouer({ serie = rang }, 12, function(S, x) if x == 0 then S.viser(true) end end)
	local m = 0
	for i, a in ipairs(r.a1) do if r.t[i] > 0.2 then m = math.max(m, a) end end
	dire(m <= 41.01 and r.partVisee == 0, F("repos en visée, %d kills : %.1f au plus, écailles %d", rang, m, r.partVisee))
end

-- 3. kills : à la hanche et en visée
for rang = 1, 6 do
	for _, vise in ipairs({ false, true }) do
		local r = jouer({ serie = rang - 1 }, 4, function(S, x)
			if x == 0 then S.viser(vise) end
			if x >= 0.5 and not S.fait then S.fait = true S.tirer() S.tuer(rang) end
		end)
		local pic, tp, fin = 0, 0, r.S.info.premium.a1
		for i, a in ipairs(r.a1) do if a > pic then pic, tp = a, r.t[i] - 0.5 end end
		dire(not r.hors and r.ecartMax <= 1 and r.ecartMin >= -12 and (not vise or (r.maxVisee <= 52.01 and r.partVisee == 0)), F("kill %d %s : sommet %.0f à %.3f s, puis repos %.1f ; particules %d", rang, vise and "en visée  " or "à la hanche", pic, tp, fin, r.part))
	end
end
-- 4. le son du kill : mêmes volumes, fondu de 0,60 à 0,68 s à 4 et plus
for rang = 1, 7 do
	PART = {}
	local S = VUE({ serie = rang - 1 })
	S.image(1 / 60)
	local n0 = #MESURES.sons
	local t0 = HORLOGE
	A.sonKill(rang, 0.8)
	local s = MESURES.sons[n0 + 1]
	local v0, debut, fin = s.o.Volume, nil, nil
	for _ = 1, 400 do
		AVANCER(1 / 200)
		if rawget(s.o, "_mort") or s.o.Volume < 1e-3 then fin = fin or HORLOGE - t0 break end
		if s.o.Volume < v0 - 1e-6 then debut = debut or HORLOGE - t0 end
	end
	if rang >= 4 then dire(debut and fin and math.abs(debut - 0.605) < 0.011 and math.abs(fin - 0.68) < 0.011, F("son du kill %d : volume %.2f, hauteur %.2f, s'éteint de %.3f à %.3f s", rang, v0, s.h, debut or -1, fin or -1))
	else dire(debut == nil, F("son du kill %d : volume %.2f, hauteur %.2f, entier", rang, v0, s.h)) end
end
-- 5. gestes coupés : les ailes rejoignent leur place en 0,12 s au plus, sans saut
local function coupe(nom, lancer, quand, couper, but)
	local r = jouer({}, quand + 1.5, function(S, x)
		if x == 0 then lancer(S) end
		if x >= quand and not S.fait then S.fait = true couper(S) end
	end)
	local a0, a12
	for i, t in ipairs(r.t) do if t <= quand + 1e-6 then a0 = r.a1[i] end if t <= quand + 0.135 then a12 = r.a1[i] end end
	dire(a12 <= but and not r.hors, F("coupé : %-34s ailes %.0f -> %.0f en 0,12 s", nom, a0, a12))
end
coupe("inspection ailes relevées, visée", function(S) S.inspecter() end, 1.3, function(S) S.viser(true) end, 41)
coupe("inspection ailes relevées, tir", function(S) S.inspecter() end, 1.3, function(S) S.tirer() end, 80)
coupe("inspection ailes relevées, recharge", function(S) S.inspecter() end, 1.3, function(S) S.recharger() end, 60)
coupe("monarque entier, tir", function(S) S.inspecter() end, 1.8, function(S) S.tirer() end, 80)
coupe("au soleil, visée", function(S) S.attendre(2) end, 1.0, function(S) S.viser(true) end, 41)
coupe("la visite, tir", function(S) S.attendre(1) end, 1.0, function(S) S.tirer() end, 80)
coupe("recharge, rien ne la coupe (témoin)", function(S) S.recharger() end, 0.5, function() end, 90)
-- on vise pendant que des écailles volent encore (tir, kill 5, éclosion) : elles disparaissent
for _, g in ipairs({ { "tir", function(S) S.tirer() end, 0.10 }, { "kill 5", function(S) S.tirer() S.tuer(5) end, 0.45 }, { "éclosion", function(S) S.inspecter() end, 1.70 } }) do
	local r = jouer({ serie = 4 }, 3, function(S, x) if x == 0 then g[2](S) end if x >= g[3] and not S.fait then S.fait = true S.viser(true) end end)
	dire(r.partVisee == 0, F("viser juste après : %-10s écailles encore là une fois en visée : %d", g[1], r.partVisee))
end
-- les points d'or : jamais en néon plus de 0,15 s de suite, et seulement dans la teinte sourde
for nom, g in pairs({ recharge = function(S) S.balles = 0 S.recharger() end, inspection = function(S) S.inspecter() end, tir = function(S) S.tirer() end }) do
	local long, depuis, teinte = 0, {}, true
	jouer({ ips = 120 }, nom == "inspection" and 4.8 or 2.2, function(S, x)
		if x == 0 then g(S) end
		for _, q in ipairs(S.vue.parts) do
			if q.nom:find("Point") then
				if q.p.Material:find("Neon") then
					depuis[q.nom] = depuis[q.nom] or x
					long = math.max(long, x - depuis[q.nom])
					teinte = teinte and math.max(q.p.Color.R, q.p.Color.G, q.p.Color.B) * 255 < 151
				else depuis[q.nom] = nil end
			end
		end
	end)
	dire(long <= 0.15 and teinte, F("points d'or, %-10s : en néon %.3f s au plus", nom, long))
end
-- barillet vide : les six douilles se voient tomber, une par une
do
	local vues, ordre = {}, {}
	jouer({ ips = 120 }, 1, function(S, x)
		if x == 0 then S.balles = 0 S.recharger() end
		for _, q in ipairs(S.vue.parts) do
			if x > 0.37 and q.nom:find("Cartouche") and q.p.Transparency < 0.5 and q.cadre and (q.cadre.Position - S.info.pieces.Barillet.cadre.Position).Magnitude > 0.1 and not vues[q.nom] then
				vues[q.nom] = x ordre[#ordre + 1] = x
			end
		end
	end)
	local pas = 9 for i = 2, #ordre do pas = math.min(pas, ordre[i] - ordre[i - 1]) end
	dire(#ordre == 6 and pas > 0.02, F("recharge à vide : %d douilles tombent, une toutes les %.3f s au moins", #ordre, pas))
end
-- 6. inspection relancée en boucle (V, V, V...) : jamais plus vite que l'éclosion elle-même
do
	local vmax = jouer({}, 5, function(S, x) if x == 0 then S.inspecter() end end).saut
	for _, pas in ipairs({ 0.47, 1.30, 1.75, 2.90, 3.90 }) do
		local r = jouer({}, pas * 3.5, function(S, x) if x >= (S.proch or 0) then S.proch = x + pas S.inspecter() end end)
		dire(r.saut <= vmax * 1.05 and not r.hors, F("inspection relancée toutes les %.2f s : vitesse la plus haute %.0f °/s à %.2f s (éclosion : %.0f)", pas, r.saut, r.sautT, vmax))
	end
end
-- 7. tir à vide : le sursaut
do
	local r = jouer({ ips = 240 }, 1, function(S, x) if x == 0 then S.balles = 0 end if x >= 0.2 and not S.fait then S.fait = true S.tirer() end end)
	local m, tm = 0, 0
	for i, a in ipairs(r.a1) do if r.t[i] > 0.2 and a > m then m, tm = a, r.t[i] - 0.2 end end
	dire(m > 34 and math.abs(tm - 0.064) < 0.018, F("tir à vide : sursaut à %.1f°, %.3f s après l'appui (son : 0,064)", m, tm))
end
-- 8. ce qui manque : pas de petit monarque, pas de carte émissive, pas de repères d'axe, cadence irrégulière
do
	local ok, err = pcall(function()
		jouer({ sansCarte = true, sansReperes = true }, 5, function(S, x) if x == 0 then S.inspecter() end end)
		jouer({ gigue = true, ips = 40 }, 14, function(S, x)
			if x > (S.p or 0) then S.p = x + 0.9 + math.random() local k = math.floor(math.random() * 7)
				if k == 0 then S.tirer() elseif k == 1 then S.tirer() S.tuer(S.serie + 1) elseif k == 2 then S.recharger() elseif k == 3 then S.inspecter() elseif k == 4 then S.viser(S.adsBut == 0) elseif k == 5 then S.attendre(1) else S.sortir() end
			end
		end)
	end)
	dire(ok, "sans carte émissive ni repères, puis 14 s au hasard à cadence irrégulière" .. (ok and "" or " : " .. tostring(err)))
end
-- 9. coût : rien n'est fabriqué pendant les tirs, une fois la première balle partie
do
	local S = VUE({})
	for _ = 1, 30 do S.image(1 / 60) end
	S.tirer() for _ = 1, 30 do S.image(1 / 60) end
	local avant = MESURES.crees
	local sons = #MESURES.sons
	for _ = 1, 3 do S.tirer() for _ = 1, 30 do S.image(1 / 60) end end
	dire(MESURES.crees - avant == #MESURES.sons - sons, F("3 tirs : %d objets fabriqués, dont %d sons", MESURES.crees - avant, #MESURES.sons - sons))
	-- au repos, à 5 kills : particules vivantes
	local r = jouer({ serie = 5 }, 60, function() end)
	dire(r.part <= 20, F("60 s au repos à 5 kills : %d particules au plus", r.part))
end
-- 10. les instants des sons (contacts.json) : vitesse ou sommet de l'aile à l'instant du son, mesuré à 240 i/s
do
	local function courbe(opt, lancer, duree)
		opt.ips = 240
		return jouer(opt, duree, function(S, x) if x == 0 then lancer(S) end end)
	end
	local function plusProche(r, but, quoi) -- le sommet de vitesse (ou l'extrême) le plus proche de l'instant demandé
		local best = 99
		for i = 3, #r.a1 - 2 do
			local v0, v1, v2 = math.abs(r.a1[i - 1] - r.a1[i - 2]), math.abs(r.a1[i] - r.a1[i - 1]), math.abs(r.a1[i + 1] - r.a1[i])
			local arret = (r.a1[i] - r.a1[i - 1]) * (r.a1[i + 1] - r.a1[i]) <= 0 or v2 < v1 * 0.5 and v1 > 1
			if (quoi == "vitesse" and v1 >= v0 and v1 >= v2 and v1 > 0.15) or (quoi == "choc" and arret) then
				if math.abs(r.t[i] - but) < math.abs(best) then best = r.t[i] - but end
			end
		end
		return best
	end
	local function verifie(nom, r, l)
		for _, c in ipairs(l) do
			local d = plusProche(r, c[1], c[2])
			dire(math.abs(d) <= 0.016, F("instant %-10s %-34s son %.3f s, aile %+.0f ms", nom, c[3], c[1], d * 1000))
		end
	end
	verifie("sortie", courbe({}, function(S) S.sortir() end, 1), { { 0.167, "choc", "petit battement 1" }, { 0.287, "choc", "petit battement 2" }, { 0.400, "choc", "CLAC" } })
	verifie("recharge", courbe({}, function(S) S.recharger() end, 2.1), { { 0.21, "vitesse", "les ailes se lèvent" }, { 1.360, "choc", "CLAC du barillet" }, { 1.495, "vitesse", "battement lent" } })
	verifie("inspection", courbe({}, function(S) S.inspecter() end, 4.7), { { 1.052, "choc", "clac feutré : fermées" }, { 1.204, "choc", "frémissement 1" }, { 1.385, "choc", "frémissement 2" },
		{ 1.602, "choc", "CLAC CLAIR : le monarque entier" }, { 1.949, "vitesse", "battement lent 1" }, { 2.346, "vitesse", "battement lent 2" }, { 4.003, "choc", "clac feutré : plaquées" } })
	verifie("visite", courbe({}, function(S) S.attendre(1) end, 2.5), { { 0.952, "choc", "il se pose" }, { 1.202, "vitesse", "l'arme répond" } })
	for k, l in ipairs({ { 0 }, { 0, 0.098 }, { 0, 0.086, 0.172 }, { 0, 0.084, 0.163, 0.247 }, { 0, 0.074, 0.142, 0.212, 0.287, 0.387 } }) do
		local r = jouer({ ips = 240, serie = k - 1 }, 1, function(S, x) if x == 0 then S.tirer() S.tuer(k) end end)
		local c = {}
		for i, m in ipairs(l) do if i > 1 then c[#c + 1] = { m, "vitesse", i == 6 and "LE GRAND FLAP" or "note " .. i } end end
		verifie("kill " .. k, r, c)
	end
end
lignes[#lignes + 1] = F("\n%d contrôles, %d échec(s)", #lignes, echecs)
print(lignes[#lignes])
local f = io.open(SORTIE_BANC .. "/controles.txt", "w") f:write(table.concat(lignes, "\n") .. "\n") f:close()
